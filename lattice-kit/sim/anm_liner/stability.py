"""Why the forward checks need stick springs: linearized buckling of the naive liner under the design
loads (run with /usr/bin/python3, ~5 min).

    /usr/bin/python3 stability.py        -> stability.json

For each support model: K0 u = g (linear), K_g = dK/dlambda along u (finite difference of the analytic
tangent), then the smallest positive lambda with (K0 + lambda K_g) phi = 0 via Arnoldi on K0^-1 K_g.
"""
import json, os
import numpy as np
import scipy.sparse as sp, scipy.sparse.linalg as spla
from common import HERE, load_mesh, make_model, anm, capstan, stick_matrix, STICK_K, T_of

M = load_mesh(); L = np.load(os.path.join(HERE, "loads.npz")); c = capstan(float(M["R_in"]))
x = M["x"]; n = 3 * len(x)

def rigid_rows():
    C = np.zeros((6, n)); xc = x - x.mean(0)
    C[0, 0::3] = 1; C[1, 1::3] = 1; C[2, 2::3] = 1
    C[3, 1::3] = -xc[:, 2]; C[3, 2::3] = xc[:, 1]
    C[4, 0::3] = xc[:, 2]; C[4, 2::3] = -xc[:, 0]
    C[5, 0::3] = -xc[:, 1]; C[5, 1::3] = xc[:, 0]
    return sp.csr_matrix(C / np.linalg.norm(C, axis=1)[:, None])

def bore_radial():
    tri, tag = M["tri"], M["tag"]
    P = x[tri[tag == 1]]; A = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
    w = np.zeros(len(x)); np.add.at(w, tri[tag == 1].ravel(), np.repeat(A / 3, 3)); bn = np.where(w > 0)[0]
    er = np.c_[x[bn, 0], x[bn, 1], 0 * bn] / np.hypot(x[bn, 0], x[bn, 1])[:, None]
    r = []; cc = []; v = []
    for a in range(3):
        for b in range(3):
            r.append(3 * bn + a); cc.append(3 * bn + b); v.append(w[bn] * er[:, a] * er[:, b])
    return sp.csr_matrix((np.concatenate(v), (np.concatenate(r), np.concatenate(cc))), shape=(n, n))

def lam_cr(m, extra=None, rigid=False):
    X = m.x.ravel(); fr = m.free
    J0 = m.jac_fwd(X, X, free=True)
    Jk = J0 if extra is None else (J0 - extra[fr][:, fr])
    if rigid:
        Cf = rigid_rows()[:, fr]; A = sp.bmat([[Jk, Cf.T], [Cf, None]]).tocsc()
        sA = anm.factorize(A); nf = len(fr)
        solve = lambda b: sA(np.concatenate([b, np.zeros(6)]))[:nf]
    else:
        solve = anm.factorize(Jk.tocsc())
    u = np.zeros(n); u[fr] = solve(-m.g[fr])
    Kg = -(m.jac_fwd(X + 1e-4 * u, X, free=True) - J0) / 1e-4
    op = spla.LinearOperator((len(fr), len(fr)), matvec=lambda v: solve(Kg @ v))
    vals = spla.eigs(op, k=3, which="LR", tol=1e-6, maxiter=3000, return_eigenvectors=False)
    lam = 1 / vals.real
    return float(np.sort(lam[lam > 0])[0]), float(np.abs(u).max())

res = {}
S = stick_matrix(M, c)
m_pin = make_model(M, L["f"], L["pins"]); m_free = make_model(M, L["f"], np.array([], dtype=int))
cases = [("3-2-1 pins only (as the inverse solve)", m_pin, None, False),
         ("all 6 rigid modes constrained (mean motion), no pins", m_free, None, True),
         ("rigid modes + bore radial springs 100 N/mm^3 (bilateral cap)", m_free, 100 * bore_radial(), True),
         (f"3-2-1 pins + stick springs k={STICK_K:g} N/mm^3 (bore contact + strap/jaw, tangential+axial)", m_pin, STICK_K * S, False)]
for name, m, extra, rigid in cases:
    lc, um = lam_cr(m, extra, rigid)
    res[name] = dict(lambda_cr=lc, linear_max_u_mm=um)
    print(f"{name:95s} lambda_cr = {lc:.3f}   (linear max|u| {um:.2f} mm)", flush=True)
json.dump(res, open(os.path.join(HERE, "stability.json"), "w"), indent=1)
