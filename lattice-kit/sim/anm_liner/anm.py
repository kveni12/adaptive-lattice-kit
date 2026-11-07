"""Reimplementation of Chen, Zheng, Xu, Zhou (SIGGRAPH 2014),
'An Asymptotic Numerical Method for Inverse Elastic Shape Design'.

Inverse problem: given target (deformed) shape x and gravity g, find rest shape X with
    f(x, X) + g = 0,  f from the neo-Hookean model (paper eq. 3-4, Cauchy form eq. 15).

ANM: track (X(a), lambda(a)) of f(x,X) + lambda*g = 0 from (x, 0) to lambda = 1 with order-n
power series (eq. 6). Non-polynomial terms are handled with auxiliary series recurrences
(the paper's 'quadratic recast', sec. 4.2.2): F = G^-1, u = det G, J = u^-1, s = J^(-5/3) = u^(5/3),
b = F F^T, Ic = tr b.  Each order-k coefficient is affine in X_k, so A X_k + f_nl(k) + lambda_k g = 0.

The forward problem (rest shape X given, find the sagged shape x) uses the same ANM driver with a
second series engine in the PK1 form (sec. 5.3): F = Ds Dm^-1 is linear in x, with auxiliary series
Fi = F^-1, J = det F, C = F^T F, Ci = C^-1, p = J^(-2/3).

Speed: forces are assembled with a precomputed sparse sum matrix, Jacobians are analytic and filled
into a precomputed sparsity pattern, and all linear solves go through factorize() (pypardiso if it is
installed, otherwise SciPy's SuperLU).
"""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spla, time
from scipy.optimize import brentq

try:
    import pypardiso
    SOLVER = "pypardiso"
except ImportError:                       # e.g. Apple Silicon: no MKL, so no pypardiso
    pypardiso = None
    SOLVER = "superlu"

def factorize(A):
    """Factor sparse A once; returns solve(b). pypardiso when available, else SuperLU."""
    if pypardiso is not None:
        return pypardiso.factorized(A.tocsr())
    return spla.splu(A.tocsc(), permc_spec="MMD_AT_PLUS_A").solve

def spsolve(A, b): return factorize(A)(b)

# ---------------------------------------------------------------- mesh / model
def load_tetgen(base):
    nodes = np.loadtxt(base + ".node", skiprows=1, comments="#")[:, 1:4]
    tets = np.loadtxt(base + ".ele", skiprows=1, comments="#", dtype=int)[:, 1:5]
    faces = np.loadtxt(base + ".face", skiprows=1, comments="#", dtype=int)[:, 1:4]
    return nodes, tets, faces

# dDm/dXe for the 12 element dofs (node-major: j = 3*node + comp): Dm = [X1-X0, X2-X0, X3-X0]
_E = np.zeros((12, 3, 3))
for _a in range(4):
    for _c in range(3):
        if _a == 0: _E[_c, _c, :] = -1.0
        else: _E[3 * _a + _c, _c, _a - 1] = 1.0
_I3 = np.eye(3)
_tr = lambda A: np.trace(A, axis1=-2, axis2=-1)
_T = lambda A: np.swapaxes(A, -1, -2)

class Model:
    def __init__(self, x, tets, E, nu, rho, fixed_mask, grav=9.81):
        D = lambda P, T: np.stack([P[T[:, j]] - P[T[:, 0]] for j in (1, 2, 3)], axis=-1)
        Ds = D(x, tets)
        neg = np.linalg.det(Ds) < 0                      # orient all tets positively
        tets = tets.copy(); tets[neg, 2], tets[neg, 3] = tets[neg, 3].copy(), tets[neg, 2].copy()
        self.D = D
        self.x, self.tets, self.N, self.T = x, tets, len(x), len(tets)
        self.Ds = D(x, tets); self.DsInv = np.linalg.inv(self.Ds)
        self.v = np.linalg.det(self.Ds) / 6.0            # deformed (target) volumes
        self.mu = E / (2 * (1 + nu)); self.kappa = E / (3 * (1 - 2 * nu))
        # precomputed sparse sums replace np.add.at
        T4 = 4 * self.T
        nodesum = sp.csr_matrix((np.ones(T4), (tets.ravel(), np.arange(T4))), shape=(self.N, T4))
        m = nodesum @ np.repeat(rho * self.v / 4, 4)
        self.g = np.zeros((self.N, 3)); self.g[:, 2] = -m * grav
        self.g = self.g.ravel()
        self.fixed = np.repeat(fixed_mask, 3)
        self.free = np.where(~self.fixed)[0]
        # element dof map + COO pattern
        self.edof = (3 * tets[:, :, None] + np.arange(3)).reshape(self.T, 12)
        self.rows = np.repeat(self.edof, 12, axis=1).ravel()
        self.cols = np.tile(self.edof, (1, 12)).ravel()
        self.Asm = sp.csr_matrix((np.ones(12 * self.T), (self.edof.ravel(), np.arange(12 * self.T))),
                                 shape=(3 * self.N, 12 * self.T))
        # fixed CSR patterns for the full and the free-free Jacobian: element entry -> nonzero slot
        red = -np.ones(3 * self.N, dtype=np.int64); red[self.free] = np.arange(len(self.free))
        self._pat = {False: self._pattern(self.rows, self.cols, 3 * self.N, None),
                     True: self._pattern(red[self.rows], red[self.cols], len(self.free),
                                         (red[self.rows] >= 0) & (red[self.cols] >= 0))}

    @staticmethod
    def _pattern(r, c, n, keep):
        if keep is not None: r, c = r[keep], c[keep]
        key, slot = np.unique(r.astype(np.int64) * n + c, return_inverse=True)
        indptr = np.searchsorted(key // n, np.arange(n + 1))
        return dict(keep=keep, slot=slot.ravel(), nnz=len(key), indices=(key % n).astype(np.int32),
                    indptr=indptr.astype(np.int32), n=n)

    def _assemble_K(self, Ke, free):
        p = self._pat[free]; vals = Ke.ravel()
        if p["keep"] is not None: vals = vals[p["keep"]]
        data = np.bincount(p["slot"], weights=vals, minlength=p["nnz"])
        return sp.csr_matrix((data, p["indices"], p["indptr"]), shape=(p["n"], p["n"]))

    # ---- assemble per-tet nodal forces (T,4,3) -> global
    def assemble(self, fe):          # fe: (T,4,3)
        return self.Asm @ fe.reshape(-1)

    # ---------------- inverse-form force: Cauchy stress in the (fixed) deformed config
    def sigma_from_G(self, G):
        F = np.linalg.inv(G)
        J = 1.0 / np.linalg.det(G)
        b = F @ np.swapaxes(F, -1, -2)
        Ic = np.trace(b, axis1=-2, axis2=-1)
        I = np.eye(3)
        return (self.mu * J[..., None, None] ** (-5 / 3) * (b - Ic[..., None, None] / 3 * I)
                + self.kappa * (J - 1)[..., None, None] * I)

    def elem_force_from_sigma(self, sig, DsInv=None, v=None):
        DsInv = self.DsInv if DsInv is None else DsInv; v = self.v if v is None else v
        fb = -v[..., None, None] * sig @ np.swapaxes(DsInv, -1, -2)   # columns: nodes 1..3
        fe = np.concatenate([-fb.sum(-1, keepdims=True), fb], axis=-1)  # (T,3,4)
        return np.swapaxes(fe, -1, -2)                                  # (T,4,3)

    def Xe(self, X): return X.reshape(-1, 3)[self.tets]                 # (T,4,3)
    def G_of(self, Xe, DsInv=None):
        DsInv = self.DsInv if DsInv is None else DsInv
        Dm = np.stack([Xe[:, j] - Xe[:, 0] for j in (1, 2, 3)], axis=-1)
        return Dm @ DsInv

    def f_inv(self, X):
        return self.assemble(self.elem_force_from_sigma(self.sigma_from_G(self.G_of(self.Xe(X)))))

    @staticmethod
    def _Ke_from_dfb(dfb):
        """dfb: (T,12,3,3) derivative of the node-1..3 force columns per input dof -> Ke (T,12,12)."""
        dfe = np.concatenate([-dfb.sum(-1, keepdims=True), dfb], axis=-1)   # (T,12 in,3,4)
        return np.swapaxes(dfe, -1, -2).reshape(len(dfb), 12, 12).transpose(0, 2, 1)

    def jac_inv(self, X, free=False):
        """dF/dX, analytic. Full 3N x 3N (free=False) or the free-free block (free=True), CSR."""
        G = self.G_of(self.Xe(X))
        F = np.linalg.inv(G); J = 1.0 / np.linalg.det(G); s = J ** (-5 / 3)
        b = F @ _T(F); Ic = _tr(b); dev = b - Ic[:, None, None] / 3 * _I3
        dG = np.einsum("jab,tbc->tjac", _E, self.DsInv)                 # (T,12,3,3)
        trFdG = np.einsum("tik,tjki->tj", F, dG)
        dF = -np.einsum("tik,tjkl,tlm->tjim", F, dG, F)
        db = dF @ _T(F)[:, None]; db = db + _T(db)
        dJ = -J[:, None] * trFdG; ds = (5 / 3) * s[:, None] * trFdG
        dsig = self.mu * (ds[..., None, None] * dev[:, None] + s[:, None, None, None] * (db - _tr(db)[..., None, None] / 3 * _I3)) \
               + self.kappa * dJ[..., None, None] * _I3
        dfb = -self.v[:, None, None, None] * dsig @ _T(self.DsInv)[:, None]
        return self._assemble_K(self._Ke_from_dfb(dfb), free)

    def jac_inv_cs(self, X, h=1e-30):
        """Reference: dF/dX by complex step (the original implementation), full CSC."""
        Xe = self.Xe(X).reshape(self.T, 12)
        Ke = np.empty((self.T, 12, 12))
        for j in range(12):
            Xc = Xe.astype(complex); Xc[:, j] += 1j * h
            fe = self.elem_force_from_sigma(self.sigma_from_G(self.G_of(Xc.reshape(self.T, 4, 3))))
            Ke[:, :, j] = fe.reshape(self.T, 12).imag / h
        return sp.csc_matrix((Ke.ravel(), (self.rows, self.cols)), shape=(3 * self.N, 3 * self.N))

    # ---------------- forward-form force (independent): first Piola-Kirchhoff in rest config
    def rest_geometry(self, X):
        Xe = self.Xe(X)
        Dm = np.stack([Xe[:, j] - Xe[:, 0] for j in (1, 2, 3)], axis=-1)
        return np.linalg.inv(Dm), np.linalg.det(Dm) / 6

    def S_of_F(self, F):
        C = np.swapaxes(F, -1, -2) @ F
        Ci = np.linalg.inv(C); J = np.linalg.det(F); Ic = np.trace(C, axis1=-2, axis2=-1)
        I = np.eye(3); Jn = J[..., None, None]
        return (self.mu * Jn ** (-2 / 3) * I - self.mu / 3 * Jn ** (-2 / 3) * Ic[..., None, None] * Ci
                + self.kappa * (Jn - 1) * Jn * Ci)                                  # paper eq. (4)

    def elem_f_fwd(self, xe, Xe, rest=None):
        if rest is None:
            Dm = np.stack([Xe[:, j] - Xe[:, 0] for j in (1, 2, 3)], axis=-1)
            DmInv = np.linalg.inv(Dm); V = np.linalg.det(Dm) / 6
        else: DmInv, V = rest
        Ds = np.stack([xe[:, j] - xe[:, 0] for j in (1, 2, 3)], axis=-1)
        F = Ds @ DmInv
        P = F @ self.S_of_F(F)
        fb = -V[..., None, None] * P @ np.swapaxes(DmInv, -1, -2)
        fe = np.concatenate([-fb.sum(-1, keepdims=True), fb], axis=-1)
        return np.swapaxes(fe, -1, -2)

    def f_fwd(self, xdef, X, rest=None):
        return self.assemble(self.elem_f_fwd(self.Xe(xdef), self.Xe(X), rest))

    def jac_fwd(self, xdef, X, free=False, rest=None):
        """d f_fwd / d x, analytic. Full (free=False) or free-free block (free=True), CSR."""
        DmInv, V = self.rest_geometry(X) if rest is None else rest
        xe = self.Xe(xdef)
        Ds = np.stack([xe[:, j] - xe[:, 0] for j in (1, 2, 3)], axis=-1)
        F = Ds @ DmInv; Fi = np.linalg.inv(F); J = np.linalg.det(F)
        C = _T(F) @ F; Ci = np.linalg.inv(C); Ic = _tr(C); p = J ** (-2 / 3)
        S = self.mu * p[:, None, None] * (_I3 - Ic[:, None, None] / 3 * Ci) + self.kappa * ((J - 1) * J)[:, None, None] * Ci
        dF = np.einsum("jab,tbc->tjac", _E, DmInv)                      # (T,12,3,3)
        tr = np.einsum("tik,tjki->tj", Fi, dF)                          # tr(F^-1 dF)
        dJ = J[:, None] * tr; dp = -(2 / 3) * p[:, None] * tr
        dC = _T(F)[:, None] @ dF; dC = dC + _T(dC); dIc = _tr(dC)
        dCi = -Ci[:, None] @ dC @ Ci[:, None]
        dS = self.mu * (dp[..., None, None] * (_I3 - Ic[:, None, None, None] / 3 * Ci[:, None])
                        - p[:, None, None, None] * (dIc[..., None, None] / 3 * Ci[:, None] + Ic[:, None, None, None] / 3 * dCi)) \
             + self.kappa * (((2 * J - 1)[:, None] * dJ)[..., None, None] * Ci[:, None] + ((J - 1) * J)[:, None, None, None] * dCi)
        dP = dF @ S[:, None] + F[:, None] @ dS
        dfb = -V[:, None, None, None] * dP @ _T(DmInv)[:, None]
        return self._assemble_K(self._Ke_from_dfb(dfb), free)

    def jac_fwd_cs(self, xdef, X, h=1e-30):
        """Reference: d f_fwd / d x by complex step (the original implementation), full CSC."""
        xe = self.Xe(xdef).reshape(self.T, 12); Xe = self.Xe(X)
        Ke = np.empty((self.T, 12, 12))
        for j in range(12):
            xc = xe.astype(complex); xc[:, j] += 1j * h
            Ke[:, :, j] = self.elem_f_fwd(xc.reshape(self.T, 4, 3), Xe).reshape(self.T, 12).imag / h
        return sp.csc_matrix((Ke.ravel(), (self.rows, self.cols)), shape=(3 * self.N, 3 * self.N))

# ---------------------------------------------------------------- Taylor (ANM) series engines
def _put(lst, k, val):
    if len(lst) > k: lst[k] = val
    else: lst.append(val)

def _pow(u, y, p, k):   # k-th coeff of y = u^p (u0 != 0)
    acc = sum(((p + 1) * j - k) * u[j] * y[k - j] for j in range(1, k + 1))
    return acc / (k * u[0])

class Series:
    """Inverse problem: order-k coefficients of all auxiliary variables per tet."""
    def __init__(self, m, X0):
        self.m = m
        G0 = m.G_of(m.Xe(X0))
        F0 = np.linalg.inv(G0); u0 = np.linalg.det(G0)
        self.G, self.F, self.u, self.w = [G0], [F0], [u0], []
        self.J, self.s = [1 / u0], [u0 ** (5 / 3)]
        self.b = [F0 @ np.swapaxes(F0, -1, -2)]
        self.Ic = [np.trace(self.b[0], axis1=-2, axis2=-1)]
        self.sig = [self._sigma(0)]

    _pow = staticmethod(_pow)

    def _sigma(self, k):
        I = np.eye(3); mu, ka = self.m.mu, self.m.kappa
        dev = lambda i: self.b[i] - self.Ic[i][..., None, None] / 3 * I
        t = sum(self.s[j][..., None, None] * dev(k - j) for j in range(k + 1))
        Jk = self.J[k] - (1.0 if k == 0 else 0.0)
        return mu * t + ka * Jk[..., None, None] * I

    def set_order(self, k, Xk):
        """Compute k-th coefficients given X_k (full 3N vector). Overwrites index k."""
        m = self.m
        _put(self.G, k, m.G_of(m.Xe(Xk)))
        _put(self.F, k, -self.F[0] @ sum(self.G[j] @ self.F[k - j] for j in range(1, k + 1)))
        # w_{k-1} = sum_{i=0}^{k-1} (k-i) tr(F_i G_{k-i}),  u_k = (1/k) sum_{i=0}^{k-1} u_i w_{k-1-i}
        _put(self.w, k - 1, sum((k - i) * np.einsum("tij,tji->t", self.F[i], self.G[k - i]) for i in range(k)))
        _put(self.u, k, sum(self.u[i] * self.w[k - 1 - i] for i in range(k)) / k)
        _put(self.J, k, _pow(self.u, self.J, -1.0, k))
        _put(self.s, k, _pow(self.u, self.s, 5 / 3, k))
        _put(self.b, k, sum(self.F[j] @ np.swapaxes(self.F[k - j], -1, -2) for j in range(k + 1)))
        _put(self.Ic, k, np.trace(self.b[k], axis1=-2, axis2=-1))
        _put(self.sig, k, self._sigma(k))
        return m.assemble(m.elem_force_from_sigma(self.sig[k]))   # f_k (full)

class ForwardSeries:
    """Forward problem (rest shape X fixed, unknown x), PK1 form:
    F = Ds(x) Dm^-1 (linear in x), Fi = F^-1, J = det F, C = F^T F, Ci = C^-1, Ic = tr C,
    p = J^(-2/3), q = p Ic, r = J^2 - J,  S = mu (p I - q Ci / 3) + kappa r Ci,  P = F S."""
    def __init__(self, m, x0, rest):
        self.m = m; self.DmInv, self.V = rest
        F0 = self._F(x0); Fi0 = np.linalg.inv(F0); J0 = np.linalg.det(F0)
        C0 = _T(F0) @ F0
        self.F, self.Fi, self.u, self.w = [F0], [Fi0], [J0], []
        self.C, self.Ci, self.Ic = [C0], [np.linalg.inv(C0)], [_tr(C0)]
        self.p = [J0 ** (-2 / 3)]; self.q = [self.p[0] * self.Ic[0]]; self.r = [J0 * J0 - J0]
        self.S = [self._S(0)]

    def _F(self, xk):
        xe = self.m.Xe(xk)
        return np.stack([xe[:, j] - xe[:, 0] for j in (1, 2, 3)], axis=-1) @ self.DmInv

    def _S(self, k):
        mu, ka = self.m.mu, self.m.kappa
        cq = sum((mu * (-self.q[a] / 3) + ka * self.r[a])[:, None, None] * self.Ci[k - a] for a in range(k + 1))
        return mu * self.p[k][:, None, None] * _I3 + cq

    def set_order(self, k, xk):
        _put(self.F, k, self._F(xk))
        _put(self.Fi, k, -self.Fi[0] @ sum(self.F[j] @ self.Fi[k - j] for j in range(1, k + 1)))
        _put(self.w, k - 1, sum((k - i) * np.einsum("tij,tji->t", self.Fi[i], self.F[k - i]) for i in range(k)))
        _put(self.u, k, sum(self.u[i] * self.w[k - 1 - i] for i in range(k)) / k)
        _put(self.C, k, sum(_T(self.F[j]) @ self.F[k - j] for j in range(k + 1)))
        _put(self.Ci, k, -self.Ci[0] @ sum(self.C[j] @ self.Ci[k - j] for j in range(1, k + 1)))
        _put(self.Ic, k, _tr(self.C[k]))
        _put(self.p, k, _pow(self.u, self.p, -2 / 3, k))
        _put(self.q, k, sum(self.p[a] * self.Ic[k - a] for a in range(k + 1)))
        _put(self.r, k, sum(self.u[a] * self.u[k - a] for a in range(k + 1)) - self.u[k])
        _put(self.S, k, self._S(k))
        P = sum(self.F[j] @ self.S[k - j] for j in range(k + 1))
        fb = -self.V[:, None, None] * P @ _T(self.DmInv)
        fe = np.concatenate([-fb.sum(-1, keepdims=True), fb], axis=-1)
        return self.m.assemble(np.swapaxes(fe, -1, -2))

# ---------------------------------------------------------------- solvers
def _newton(m, z, lam, resid, jac, tol, maxit, log=None, line_search=False):
    fr = m.free; gn = np.linalg.norm(m.g[fr])
    for it in range(maxit):
        r = (resid(z) + lam * m.g)[fr]
        res = np.linalg.norm(r) / gn
        if log is not None: log.append(res)
        if res < tol: return z, it, res
        d = factorize(jac(z))(-r)
        step = 1.0
        while True:
            zt = z.copy(); zt[fr] += step * d
            if not line_search: break
            with np.errstate(all="ignore"):
                rn = np.linalg.norm((resid(zt) + lam * m.g)[fr]) / gn
            if (np.isfinite(rn) and rn < res) or step < 1e-4: break
            step *= 0.5
        z = zt
    return z, maxit, res

def newton_inverse(m, X, lam, tol=1e-10, maxit=20, lu=None, log=None):
    X, it, res = _newton(m, X, lam, m.f_inv, lambda z: m.jac_inv(z, free=True), tol, maxit, log)
    return X, it, res, None

def _anm(m, z0, lam0, lam_end, jac, make_series, resid, jac_newton, n, eps, verbose, label, ref, newton_tol=1e-10):
    """Generic ANM path following of resid(z) + lambda g = 0 from (z0, lam0) to lambda = lam_end."""
    fr = m.free; nf = len(fr)
    prev = None; t0 = time.time(); steps = []; path = []
    gfree = m.g[fr]; gn = np.linalg.norm(gfree)
    full = lambda xf: (lambda z: (z.__setitem__(fr, xf), z)[1])(np.zeros(3 * m.N))
    while True:
        solve = factorize(jac(z0))
        S = make_series(z0)
        y1 = solve(-gfree)
        v = np.concatenate([y1, [1.0]]); v /= np.linalg.norm(v)
        if prev is not None and v @ prev < 0: v = -v
        Zs = [None, v[:nf]]; ls = [lam0, v[nf]]
        S.set_order(1, full(Zs[1]))
        for k in range(2, n + 1):
            fnl = S.set_order(k, np.zeros(3 * m.N))[fr]            # terms not involving Z_k
            y2 = solve(-fnl)
            lk = -(Zs[1] @ y2) / (Zs[1] @ y1 + ls[1])
            Zk = y2 + lk * y1
            Zs.append(Zk); ls.append(lk)
            S.set_order(k, full(Zk))
        ar = (eps * np.linalg.norm(Zs[1]) / np.linalg.norm(Zs[n])) ** (1 / (n - 1))
        lam_of = lambda a: sum(ls[k] * a ** k for k in range(1, n + 1)) + lam0
        Z_of = lambda a: z0[fr] + sum(Zs[k] * a ** k for k in range(1, n + 1))
        for a in np.linspace(0, ar, 25):                           # sample the branch (Fig. 3 style)
            Za = z0.copy(); Za[fr] = Z_of(a); path.append((len(steps), lam_of(a), np.linalg.norm(Za - ref)))
        grid = np.linspace(0, ar, 400); vals = np.array([lam_of(a) for a in grid]) - lam_end
        hit = np.where(np.sign(vals[:-1]) != np.sign(vals[1:]))[0]
        done = len(hit) > 0
        a_star = brentq(lambda a: lam_of(a) - lam_end, grid[hit[0]], grid[hit[0] + 1]) if done else ar
        z1 = z0.copy(); z1[fr] = Z_of(a_star); lam1 = lam_end if done else lam_of(a_star)
        pred = np.linalg.norm((resid(z1) + lam1 * m.g)[fr]) / gn
        z1, nit, res = _newton(m, z1, lam1, resid, jac_newton, newton_tol, 20)
        steps.append(dict(a=a_star, lam=lam1, pred_res=pred, newton=nit, res=res, t=time.time() - t0))
        if verbose:
            print(f"  ANM {label} step {len(steps)}: a_r={ar:.3e} lambda={lam1:.4f} "
                  f"series residual={pred:.2e} -> Newton x{nit} residual={res:.2e}  t={time.time()-t0:.1f}s", flush=True)
        prev = np.concatenate([Zs[1], [ls[1]]])
        z0, lam0 = z1, lam1
        if done: break
    return z0, steps, path, time.time() - t0

def anm_inverse(m, n=20, eps=1e-6, verbose=True):
    jac = lambda X: m.jac_inv(X, free=True)
    return _anm(m, m.x.ravel().copy(), 0.0, 1.0, jac, lambda X0: Series(m, X0), m.f_inv, jac,
                n, eps, verbose, "inverse", m.x.ravel())

def anm_forward(m, X, lam_end=1.0, n=20, eps=1e-6, verbose=False, x0=None, lam0=0.0, tol=1e-10):
    """Sagged shape of rest shape X under lam_end * gravity, by ANM (sec. 5.3).
    Starts from the unloaded state (x = X, lambda = 0) unless (x0, lam0) is given."""
    rest = m.rest_geometry(X)
    resid = lambda x: m.f_fwd(x, X, rest)
    jac = lambda x: m.jac_fwd(x, X, free=True, rest=rest)
    z0 = X.copy() if x0 is None else x0.copy()
    return _anm(m, z0, lam0, lam_end, jac, lambda x: ForwardSeries(m, x, rest), resid, jac,
                n, eps, verbose, "forward", X, newton_tol=tol)

def forward_static(m, X, nload=10, tol=1e-10, maxit=30, verbose=False):
    """Static equilibrium of rest shape X under full gravity (PK1 form), solved by ANM.
    nload and maxit are kept for compatibility; ANM picks its own steps."""
    xs, steps, _, T = anm_forward(m, X, 1.0, verbose=verbose, tol=tol)
    gn = np.linalg.norm(m.g[m.free])
    res = np.linalg.norm((m.f_fwd(xs, X) + m.g)[m.free]) / gn
    return xs, res

def forward_newton(m, X, nload=10, tol=1e-10, maxit=30, verbose=False):
    """The original load-stepped Newton forward solve with line search (for comparison)."""
    rest = m.rest_geometry(X); xs = X.copy()
    resid = lambda x: m.f_fwd(x, X, rest); jac = lambda x: m.jac_fwd(x, X, free=True, rest=rest)
    for lam in np.linspace(0, 1, nload + 1)[1:]:
        xs, it, res = _newton(m, xs, lam, resid, jac, tol, maxit, line_search=True)
        if verbose: print(f"   load {lam:.1f}: residual {res:.2e}")
    return xs, res
