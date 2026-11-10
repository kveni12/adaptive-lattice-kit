"""Shared pieces for the ANM liner design (run with /usr/bin/python3: numpy + scipy).

Units: mm, N, MPa (N/mm^2), N*mm.

- load_mesh():  mesh.npz from make_mesh.py
- capstan():    design-case strap tension T(theta) (thick-liner capstan, as sim/clamp_calcs.py)
- build_loads(): nodal force vector in the TARGET (deformed) configuration
- make_model(): anm.Model with a 3-2-1 dof-level pin set instead of whole-node fixing
- bore_metrics(): radial gap of the bore vs the cap circle (pinned frame and best rigid fit)
"""
import json, math, os, sys
import numpy as np
import scipy.sparse as sp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import anm  # noqa: E402  (copy of anm_reproduction/work/anm.py, unchanged)
import scipy.sparse.linalg as spla


def _factorize_colamd(A):
    """SuperLU with COLAMD ordering: on this 3D lattice mesh MMD_AT_PLUS_A (the anm.py default) takes
    ~200 s per factorization, COLAMD ~4 s. Same solver, only the fill-reducing ordering differs."""
    return spla.splu(A.tocsc(), permc_spec="COLAMD").solve


anm.factorize = _factorize_colamd

KIT = os.path.normpath(os.path.join(HERE, "..", ".."))
TPU = json.load(open(os.path.join(KIT, "data", "tpu_params.json")))
E_TPU = TPU["E_small_strain_mpa"]          # 26 MPa
NU = 0.45                                  # brief: 0.45 (near-incompressible locks linear tets)

# ---- design case (C01, SF 1.5, dry mu)
SF, MU = 1.5, 0.5
TAU_C01 = 0.40e3                           # N*mm, containers.csv C01 planning torque
STRAP_W, STRAP_T, LINER = 15.0, 2.5, 3.0
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
from clamp_geometry import cap_path  # noqa: E402  same path as cad/strap_clamp.plan
WRAP_DEG = {d: round(cap_path(d)[1], 1) for d in (15, 18, 20)}
JAW_CONTACT_DEG = 35.0                     # V-jaw (cad/strap_clamp.py beta = 55 deg) touches a round liner at
                                           # +-(90 - beta) = +-35 deg from the jaw axis (+X)
JAW_HALF_DEG = 12.0                        # half-width of each flank contact patch (assumption, ~4.4 mm of arc)


def load_mesh(path=os.path.join(HERE, "mesh.npz")):
    d = np.load(path)
    return {k: d[k] for k in d.files}


def capstan(R, tau=SF * TAU_C01, mu=MU, wrap_deg=None):
    """Thick-liner capstan at slip: T1/T2 = exp(mu phi R/r), (T1 - T2) r = tau, r = R + liner + strap/2.
    Wrap arc centred on -X (handle/jaw on +X), as in sim/clamp_fea.py: slack end at ta = pi - phi/2,
    tight end at tb = pi + phi/2, T(theta) = T2 exp(mu R/r (theta - ta))."""
    D = 2 * R
    phi = math.radians(wrap_deg if wrap_deg is not None else WRAP_DEG[int(round(D))])
    r = R + LINER + STRAP_T / 2
    k = math.exp(mu * phi * R / r)
    T1 = tau / r * k / (k - 1); T2 = T1 / k
    ta, tb = math.pi - phi / 2, math.pi + phi / 2
    return dict(R=R, r=r, r_out=R + LINER, phi=phi, k=k, T1=T1, T2=T2, ta=ta, tb=tb, mu=mu, tau=tau, w=STRAP_W)


def T_of(c, th):
    """Strap tension at polar angle th (radians, any branch); 0 outside the wrap."""
    s = np.mod(th - c["ta"], 2 * np.pi)
    on = s <= c["phi"]
    return np.where(on, c["T2"] * np.exp(c["mu"] * c["R"] / c["r"] * s), 0.0), on


def _face_quad(x, tri):
    """3-point edge-midpoint rule on linear triangles: points (F,3,3), nodal weights (F,3 pts,3 nodes)."""
    P = x[tri]
    A = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
    mids = np.stack([(P[:, 0] + P[:, 1]) / 2, (P[:, 1] + P[:, 2]) / 2, (P[:, 2] + P[:, 0]) / 2], axis=1)
    # N_i at midpoint q: 1/2 for the two end nodes of edge q
    Nq = np.array([[.5, .5, 0], [0, .5, .5], [.5, 0, .5]])
    return A, mids, Nq


def _scatter(N, tri, A, Nq, trac):
    """trac (F,3q,3) traction per unit (actual) area -> nodal forces (N,3)."""
    f = np.zeros((N, 3))
    fe = (A[:, None, None] / 3) * np.einsum("qi,fqc->fic", Nq, trac)   # (F,3 nodes,3)
    for c in range(3):
        np.add.at(f[:, c], tri.ravel(), fe[:, :, c].ravel())
    return f


def cos_patch(dth, half):
    return np.where(np.abs(dth) < half, np.cos(0.5 * np.pi * dth / half), 0.0)


def build_loads(M, c, solve_K=None, jaw_half_deg=JAW_HALF_DEG, hat_deg=4.0, jaw_zone_deg=15.0, smooth_w=0.05,
                verbose=True):
    """Nodal loads on the target configuration. Returns (f (N,3), info dict, parts dict).

    Nominal tractions (per unit area of the full cylinder; divided by the solid area fraction of that
    surface so the force per d(theta) is exact; the lattice holes carry nothing):
      strap, outer wrap:  p_o = T/(r_out w) inward, t_o = mu T R/(r_out^2 w) toward the tight end
                          (moment r dT per d(theta) = the strap's torque (T1-T2) r; Lame torsion profile,
                          tau_r_theta ~ 1/rho^2, so the wall carries the torque without hoop stress)
      jaw,  outer:        two radial cosine patches at the V-jaw flank contacts (+-35 deg), magnitudes
                          solved so the jaw force = -(strap net force)  (handle equilibrium, user push neglected)
      cap,  bore:         capstan at slip on the wrap, p_i = T/(R w) outward with friction mu p_i toward the
                          slack end, PLUS a correction sum_k a_k h_k(theta) of radial hat functions (on the wrap
                          they carry their friction mu*h_k; under the jaw flanks they are frictionless, as
                          clamp_calcs ignores jaw torque). The a_k are the least-work (Menabrea) reaction:
                          they minimise the liner's linear complementary energy f^T K^-1 f subject to
                          in-plane equilibrium (Fx, Fy, Mz = 0) -- the reaction a bilateral rigid cap would give
                          in the linear limit. Without it, the capstan + patch reaction leaves ~13 N of
                          unbalanced shear at the wrap ends, and the liner ring (no hoop members, ring bending
                          stiffness ~0) answers with ~20 mm linear ring bending. solve_K(F) must return K^-1 F
                          (free dofs handled by the caller); with solve_K=None the plain capstan + flank patch
                          reaction is used instead.
    Finally the 6 discrete resultants are removed exactly by a least-norm nodal correction on the bore."""
    x, tri, tag = M["x"], M["tri"], M["tag"]
    N = len(x); R, ro, H, w = c["R"], c["r_out"], float(M["H"]), c["w"]
    A, mids, Nq = _face_quad(x, tri)
    th = np.arctan2(mids[..., 1], mids[..., 0])
    er = np.stack([np.cos(th), np.sin(th), 0 * th], -1); et = np.stack([-np.sin(th), np.cos(th), 0 * th], -1)
    inn, out = tag == 1, tag == 2
    phi_in = A[inn].sum() / (2 * np.pi * R * H); phi_out = A[out].sum() / (2 * np.pi * ro * H)
    T, on = T_of(c, th)
    zero = np.zeros_like(mids)
    tr_s = np.where(out[:, None, None], (-(T / (ro * w))[..., None] * er
                                          + (c["mu"] * T * R / (ro ** 2 * w))[..., None] * et) / phi_out, zero)
    tr_c = np.where(inn[:, None, None], ((T / (R * w))[..., None] * er
                                         - (c["mu"] * T / (R * w))[..., None] * et) / phi_in, zero)
    f_s = _scatter(N, tri, A, Nq, tr_s); f_c = _scatter(N, tri, A, Nq, tr_c)
    F_s, F_c = f_s.sum(0), f_c.sum(0)
    half = math.radians(jaw_half_deg)
    moment_z = lambda ff: np.cross(x, ff).sum(0)[2]

    def flank_patches(surf, phi_s, sign):
        f1s, nodes = [], []
        for th0 in (math.radians(JAW_CONTACT_DEG), -math.radians(JAW_CONTACT_DEG)):
            shape = cos_patch(np.angle(np.exp(1j * (th - th0))), half)
            tr = np.where(surf[:, None, None], (sign * shape)[..., None] * er / phi_s, zero)
            f1s.append(_scatter(N, tri, A, Nq, tr))            # unit nominal peak pressure
            nodes.append(np.unique(tri[surf & np.any(shape > 0, axis=1)]))
        return f1s, nodes

    def solve2(f1s, target):
        mags = np.linalg.solve(np.array([f1.sum(0)[:2] for f1 in f1s]).T, target[:2])
        assert np.all(mags > 0), f"patch needs a pull: {mags}"
        return mags

    fj1, _ = flank_patches(out, phi_out, -1)
    pJ = solve2(fj1, -F_s)
    f_j = pJ[0] * fj1[0] + pJ[1] * fj1[1]
    # --- cap reaction
    th_hat = []                                            # (centre, on_wrap)
    nw = int(math.ceil(math.degrees(c["phi"]) / hat_deg))
    for k in range(nw + 1):
        th_hat.append((c["ta"] + c["phi"] * k / nw, True))
    for sgn in (1, -1):
        nj = int(round(2 * jaw_zone_deg / hat_deg))
        for k in range(nj + 1):
            th_hat.append((sgn * math.radians(JAW_CONTACT_DEG - jaw_zone_deg + 2 * jaw_zone_deg * k / nj), False))
    dh = math.radians(hat_deg)
    Bk, hat_rows = [], []
    for th0, wrap in th_hat:
        d = np.angle(np.exp(1j * (th - th0)))
        hshape = np.clip(1 - np.abs(d) / dh, 0, None)
        if wrap:   # the wrap hats only live inside the wrap (no friction-carrying pressure outside the strap)
            hshape = hshape * on
        trac = hshape[..., None] * (er - (c["mu"] * et if wrap else 0 * et)) / phi_in
        Bk.append(_scatter(N, tri, A, Nq, np.where(inn[:, None, None], trac, zero)).ravel())
    Bk = np.array(Bk).T                                    # (3N, nb)
    f0 = (f_s + f_j + f_c).ravel()

    def inplane(v):
        V = v.reshape(-1, 3)
        return np.array([V[:, 0].sum(), V[:, 1].sum(), moment_z(V)])
    Cm = np.array([inplane(Bk[:, j]) for j in range(Bk.shape[1])]).T     # (3, nb)
    c0 = inplane(f0)
    if solve_K is not None:
        KB = solve_K(Bk); Kf = solve_K(f0[:, None])[:, 0]
        Q = Bk.T @ KB; q = Bk.T @ Kf
        Q = 0.5 * (Q + Q.T)
        nb = Bk.shape[1]
        # smoothness (second differences along each hat chain) so the reaction does not chase the
        # strut pattern cell by cell; weight smooth_w relative to the mean diagonal of Q
        chains = [[i for i, (_, wr) in enumerate(th_hat) if wr]]
        nw1 = len(chains[0]); nj1 = (nb - nw1) // 2
        chains += [list(range(nw1, nw1 + nj1)), list(range(nw1 + nj1, nb))]
        Drows = []
        for ch in chains:
            for i in range(1, len(ch) - 1):
                r_ = np.zeros(nb); r_[ch[i - 1]] = 1; r_[ch[i]] = -2; r_[ch[i + 1]] = 1; Drows.append(r_)
        D = np.array(Drows)
        Wd = smooth_w * np.trace(Q) / nb * (D.T @ D)
        # bounds: total nominal cap pressure >= 0 at every hat node (hats are a linear interpolation basis)
        Tc = np.array([T_of(c, np.array([t0]))[0][0] for t0, _ in th_hat])
        lb = np.array([-(Tc[i] / (R * w)) if wr else 0.0 for i, (_, wr) in enumerate(th_hat)])
        from scipy.optimize import minimize
        Hm = Q + Wd
        obj = lambda a_: (a_ @ Hm @ a_ + 2 * q @ a_, 2 * (Hm @ a_) + 2 * q)
        cons = dict(type="eq", fun=lambda a_: Cm @ a_ + c0, jac=lambda a_: Cm)
        # start from the unconstrained KKT solution (clipped)
        KKT = np.block([[Hm, Cm.T], [Cm, np.zeros((3, 3))]])
        a_start = np.linalg.solve(KKT, np.concatenate([-q, -c0]))[:nb]
        resq = minimize(obj, np.maximum(a_start, lb), jac=True, constraints=[cons],
                        bounds=list(zip(lb, [None] * nb)), method="SLSQP",
                        options=dict(maxiter=500, ftol=1e-14))
        a = resq.x
        lw_info = dict(qp_success=bool(resq.success), qp_msg=str(resq.message), n_hat=int(nb),
                       hat_deg=hat_deg, jaw_zone_deg=jaw_zone_deg, smooth_w=smooth_w,
                       eq_residual=float(np.abs(Cm @ a + c0).max()),
                       compliance_Nmm=float(a @ Q @ a + 2 * q @ a + f0 @ Kf),
                       compliance_unconstrained_unsmoothed_Nmm=None)
        a_free = np.linalg.solve(np.block([[Q, Cm.T], [Cm, np.zeros((3, 3))]]), np.concatenate([-q, -c0]))[:nb]
        lw_info["compliance_unconstrained_unsmoothed_Nmm"] = float(a_free @ Q @ a_free + 2 * q @ a_free + f0 @ Kf)
        lw_info["compliance_no_correction_Nmm"] = float(f0 @ Kf)
    else:
        # plain variant: cap-under-jaw flank patches carry the remaining in-plane force (no Mz change)
        fc1, _ = flank_patches(inn, phi_in, +1)
        pC = solve2(fc1, -(F_s + F_c + f_j.sum(0)))
        a = None
    if a is not None:
        f_cap_corr = (Bk @ a).reshape(-1, 3)
    else:
        f_cap_corr = pC[0] * fc1[0] + pC[1] * fc1[1]
    f = f_s + f_j + f_c + f_cap_corr
    # exact discrete balance: least-norm correction over the bore nodes (6 resultants)
    def resultants(ff):
        return np.concatenate([ff.sum(0), np.cross(x, ff).sum(0)])
    res0 = resultants(f)
    pn = np.unique(tri[inn])
    B6 = np.zeros((6, 3 * len(pn)))
    for ax in range(3):
        e = np.zeros(3); e[ax] = 1
        B6[ax, ax::3] = 1.0
        B6[3:, ax::3] = np.cross(x[pn], e).T
    lam = np.linalg.solve(B6 @ B6.T, -res0)
    df = (B6.T @ lam).reshape(-1, 3)
    f[pn] += df
    res1 = resultants(f)
    # nominal cap pressure profile p(theta) on a fine grid (radial part; friction = mu p on the wrap)
    tg = np.linspace(-np.pi, np.pi, 1441)
    Tg, ong = T_of(c, tg)
    p_cap = Tg / (R * w)
    p_corr = np.zeros_like(tg)
    if a is not None:
        for (th0, wrap), ak in zip(th_hat, a):
            hh = np.clip(1 - np.abs(np.angle(np.exp(1j * (tg - th0)))) / dh, 0, None)
            p_corr += ak * hh * (ong if wrap else 1)
    else:
        for th0, pk in zip((math.radians(JAW_CONTACT_DEG), -math.radians(JAW_CONTACT_DEG)), pC):
            p_corr += pk * cos_patch(np.angle(np.exp(1j * (tg - th0))), half)
    F_cap = (f_c + f_cap_corr).sum(0)
    info = dict(
        reaction="least_work" if a is not None else "capstan+flank_patches",
        T1_N=c["T1"], T2_N=c["T2"], k=c["k"], r_strap_mm=c["r"], wrap_deg=math.degrees(c["phi"]),
        tau_Nmm=c["tau"], solid_area_fraction_bore=phi_in, solid_area_fraction_outer=phi_out,
        p_out_peak_nominal_MPa=c["T1"] / (ro * w), p_in_capstan_peak_nominal_MPa=c["T1"] / (R * w),
        strap_force_N=F_s.tolist(), strap_moment_Nmm=moment_z(f_s),
        jaw_force_N=f_j.sum(0).tolist(), jaw_moment_Nmm=moment_z(f_j), jaw_contact_deg=[JAW_CONTACT_DEG, -JAW_CONTACT_DEG],
        jaw_half_deg=jaw_half_deg, jaw_peak_nominal_MPa=pJ.tolist(),
        cap_capstan_force_N=F_c.tolist(), cap_capstan_moment_Nmm=moment_z(f_c),
        cap_correction_force_N=f_cap_corr.sum(0).tolist(), cap_correction_moment_Nmm=moment_z(f_cap_corr),
        cap_total_force_N=F_cap.tolist(), cap_total_moment_Nmm=moment_z(f_c + f_cap_corr),
        cap_p_nominal_min_MPa=float((p_cap + p_corr)[(p_cap + p_corr) != 0].min()) if np.any(p_cap + p_corr) else 0.0,
        imbalance_before_cleanup=res0.tolist(), cleanup_max_nodal_N=float(np.abs(df).max()),
        imbalance_after=res1.tolist(), total_load_norm_N=float(np.linalg.norm(f)))
    dfN = np.zeros_like(f); dfN[pn] = df
    parts = dict(f_strap=f_s, f_jaw=f_j, f_cap=f_c + f_cap_corr + dfN, p_grid_theta=tg, p_cap_capstan=p_cap,
                 p_cap_corr=p_corr)
    if solve_K is not None:
        info["least_work"] = lw_info
        if verbose:
            print("  least-work QP:", {k: v for k, v in lw_info.items()})
    if verbose:
        print(f"capstan: T1 {c['T1']:.2f} N  T2 {c['T2']:.2f} N  k {c['k']:.4f}  r {c['r']:.2f} mm  "
              f"wrap {math.degrees(c['phi']):.1f} deg  tau {c['tau']:.0f} N*mm")
        print(f"  solid area fraction: bore {phi_in:.3f}, outer {phi_out:.3f}")
        pr = lambda n, F, Mz: print(f"  {n:22s} F = ({F[0]:9.3f}, {F[1]:9.3f}, {F[2]:8.1e}) N   Mz = {Mz:9.3f} N*mm")
        pr("strap (outer, wrap)", F_s, moment_z(f_s))
        pr("jaw flanks (outer)", f_j.sum(0), moment_z(f_j))
        pr("cap capstan (bore)", F_c, moment_z(f_c))
        pr("cap correction (bore)", f_cap_corr.sum(0), moment_z(f_cap_corr))
        pr("sum", f.sum(0), moment_z(f))
        print(f"  jaw flank peaks (+35, -35 deg): {pJ[0]:.3f}, {pJ[1]:.3f} MPa nominal;  cap nominal pressure "
              f"min/max {(p_cap + p_corr).min():.3f} / {(p_cap + p_corr).max():.3f} MPa")
        print(f"  discrete imbalance before cleanup: F {np.abs(res0[:3]).max():.2e} N, M {np.abs(res0[3:]).max():.2e} N*mm; "
              f"cleanup max {np.abs(df).max():.2e} N/node; after: F {np.abs(res1[:3]).max():.1e} M {np.abs(res1[3:]).max():.1e}")
    return f, info, parts


def pick_pins(M, c):
    """3-2-1 pins on the slack-end side, just inside the wrap (supported, lightly loaded), at mid-wall on
    nodes that carry no load (cut walls / interior), so pinning drops no applied force:
    A (theta ~ ta + 12 deg, low z): x, y, z;  B (same theta, high z): x, y;  C (theta ~ ta + 30 deg, mid z): one
    in-plane component (the one most perpendicular to C - A) -> removes the 6 rigid modes, nothing more."""
    x, tri, tag = M["x"], M["tri"], M["tag"]
    H = float(M["H"])
    loaded = np.zeros(len(x), bool); loaded[np.unique(tri[tag > 0])] = True
    cand = np.where(~loaded)[0]                    # nodes on no loaded face (cut walls / interior)
    rm = 0.5 * (c["R"] + c["r_out"])
    def near(th_deg, z):
        p = np.array([rm * math.cos(math.radians(th_deg)), rm * math.sin(math.radians(th_deg)), z])
        return cand[np.argmin(np.linalg.norm(x[cand] - p, axis=1))]
    ta = math.degrees(c["ta"])
    A = near(ta + 12, 0.2 * H); B = near(ta + 12, 0.8 * H); C = near(ta + 30, 0.5 * H)
    d = x[C] - x[A]
    comp = 0 if abs(d[1]) > abs(d[0]) else 1       # rotation about z through A moves C along (-dy, dx)
    dofs = [3 * A, 3 * A + 1, 3 * A + 2, 3 * B, 3 * B + 1, 3 * C + comp]
    return np.array(dofs), dict(A=int(A), B=int(B), C=int(C), C_comp="xy"[comp])


class PinnedModel(anm.Model):
    """anm.Model with a dof-level fixed set (the reproduction fixed whole nodes)."""
    def __init__(self, x, tets, E, nu, fixed_dofs, load):
        super().__init__(x, tets, E, nu, rho=0.0, fixed_mask=np.zeros(len(x), bool))
        self.fixed = np.zeros(3 * self.N, bool); self.fixed[fixed_dofs] = True
        self.free = np.where(~self.fixed)[0]
        red = -np.ones(3 * self.N, dtype=np.int64); red[self.free] = np.arange(len(self.free))
        self._pat[True] = self._pattern(red[self.rows], red[self.cols], len(self.free),
                                        (red[self.rows] >= 0) & (red[self.cols] >= 0))
        self.g = np.asarray(load, float).ravel().copy()      # external nodal force (the 'g' of anm.py)


def make_model(M, f, pins):
    return PinnedModel(M["x"], M["tets"], E_TPU, NU, pins, f)


def bore_metrics(xd, M, R, lift_tol=0.05, nbins=360):
    """Radial gap g = r - R of the deformed bore nodes. Pinned frame, and after the best in-plane rigid
    fit (x, y translation + rotation about z do not change r; only translation matters: least squares
    on g ~ g0 - (dx cos th + dy sin th))."""
    x0, tri, tag = M["x"], M["tri"], M["tag"]
    bore = np.unique(tri[tag == 1])
    # nodal area weights on the bore (in the target configuration)
    P = x0[tri[tag == 1]]
    A = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
    wN = np.zeros(len(x0)); np.add.at(wN, tri[tag == 1].ravel(), np.repeat(A / 3, 3))
    wb = wN[bore] / wN[bore].sum()
    th0 = np.arctan2(x0[bore, 1], x0[bore, 0])
    out = {}
    def stats(P, label):
        g = np.hypot(P[:, 0], P[:, 1]) - R
        bins = np.minimum(((np.mod(th0, 2 * np.pi)) / (2 * np.pi) * nbins).astype(int), nbins - 1)
        gmax = np.full(nbins, -np.inf); np.maximum.at(gmax, bins, g)
        out[label] = dict(max_gap_mm=float(g.max()), rms_gap_mm=float(np.sqrt(np.sum(wb * g ** 2))),
                          max_abs_mm=float(np.abs(g).max()),
                          liftoff_area_frac=float(np.sum(wb * (g > lift_tol))),
                          liftoff_arc_frac=float(np.mean(gmax[np.isfinite(gmax)] > lift_tol)),
                          max_penetration_mm=float(max(0.0, -g.min())))
        return g
    P = xd.reshape(-1, 3)[bore]
    g = stats(P, "pinned_frame")
    # best translation (dx, dy) minimising the area-weighted sum of squared radial gaps (Gauss-Newton)
    t = np.zeros(2)
    for _ in range(20):
        Q = P[:, :2] - t
        rr = np.hypot(Q[:, 0], Q[:, 1]); gg = rr - R
        Jm = -Q / rr[:, None]
        Wt = wb[:, None]
        dt = np.linalg.lstsq(np.sqrt(Wt) * Jm, -np.sqrt(wb) * gg, rcond=None)[0]
        t += dt
        if np.linalg.norm(dt) < 1e-12: break
    Pf = P.copy(); Pf[:, :2] -= t
    gf = stats(Pf, "best_fit")
    out["best_fit"]["shift_mm"] = t.tolist()
    return out, dict(theta=th0, z=x0[bore, 2], g=g, g_fit=gf, nodes=bore)


# ---------------------------------------------------------------- stabilised forward solve
STICK_K = 10.0     # N/mm^3, tangential + axial stick stiffness (bore on the cap, outer under strap / jaw)


def stick_matrix(M, c, jaw_zone_deg=15.0):
    """S (3N x 3N, sparse): nodal-area-weighted projectors on the tangential (e_theta) and axial (e_z)
    directions at the target positions of
      - bore nodes in the cap contact region (the wrap + the zones under the jaw flanks): friction stick
      - outer nodes under the strap (wrap) and under the jaw flank patches: strap / jaw tie
    Radial directions are left free (they carry the prescribed pressures). Force = -k S (z - anchor)."""
    x, tri, tag = M["x"], M["tri"], M["tag"]
    N = len(x)
    thn = np.arctan2(x[:, 1], x[:, 0])
    on = T_of(c, thn)[1]
    jaw = np.abs(np.abs(np.degrees(thn)) - JAW_CONTACT_DEG)
    rows, cols, vals = [], [], []
    for tg, sel in ((1, on | (jaw < jaw_zone_deg)), (2, on | (jaw < JAW_HALF_DEG))):
        P = x[tri[tag == tg]]
        A = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
        wN = np.zeros(N); np.add.at(wN, tri[tag == tg].ravel(), np.repeat(A / 3, 3))
        bn = np.where((wN > 0) & sel)[0]
        et = np.c_[-np.sin(thn[bn]), np.cos(thn[bn]), 0 * bn]
        ez = np.tile([0, 0, 1.0], (len(bn), 1))
        for d in (et, ez):
            for a in range(3):
                for b in range(3):
                    rows.append(3 * bn + a); cols.append(3 * bn + b); vals.append(wN[bn] * d[:, a] * d[:, b])
    return sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(3 * N, 3 * N))


def forward_stick(m, X, S, k=STICK_K, x_anchor_end=None, verbose=True, tol=1e-10):
    """Forward equilibrium of rest shape X under the design loads (PK1 form, anm.ForwardSeries), path-
    followed by ANM from (z = X, lambda = 0) to lambda = 1, with stick springs -k S (z - a(lambda)) whose
    anchors move a(lambda) = X + lambda (x_anchor_end - X) (default x_anchor_end = target x).
    For the naive liner (X = x) the anchors stay put (stick where placed). For the designed liner the
    springs carry zero force at lambda = 1 exactly when z = target, so they only stabilise the path.
    Returns z, steps, path, time, max spring force over the path end."""
    xa = m.x.ravel() if x_anchor_end is None else x_anchor_end
    rest = m.rest_geometry(X)
    fr = m.free
    kS = (k * S).tocsr()
    kSff = kS[fr][:, fr]
    g0 = m.g.copy()
    m.g = g0 + kS @ (xa - X)                                       # anchor motion enters as a load
    try:
        resid = lambda z: m.f_fwd(z, X, rest) - kS @ (z - X)
        jac = lambda z: (m.jac_fwd(z, X, free=True, rest=rest) - kSff).tocsr()
        z, steps, path, T = anm._anm(m, X.copy(), 0.0, 1.0, jac, lambda z0: anm.ForwardSeries(m, z0, rest),
                                     resid, jac, 20, 1e-6, verbose, "forward+stick", X, newton_tol=tol)
    finally:
        m.g = g0
    f_spring = -kS @ (z - xa)
    return z, steps, path, T, f_spring
