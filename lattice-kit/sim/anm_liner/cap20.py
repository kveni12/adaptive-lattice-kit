"""Off-design check: the liner designed for the 15 mm cap, on a 20 mm cap (C03) (run with /usr/bin/python3,
~30-40 min).

    /usr/bin/python3 cap20.py      -> cap20.json, cap20.npz

Two stages, both with unilateral penalty contact against a rigid cylinder at the origin (as contact_check.py):
  1. Fit: the cap radius grows from just inside the rest bore to 10 mm with no other load (the liner is
     slipped on). Small incremental stick springs on the bore damp the strut rolling modes during the ramp;
     they are removed at the end (fit_relaxed), so the fitted state is frictionless contact equilibrium.
  2. Load: C03 design case at slip (0.57 N*m x SF 1.5, mu 0.5, wrap 223.4 deg), built by common.build_loads on
     the FITTED geometry: strap pressure + shear, jaw flank patches, and the capstan cap FRICTION traction
     (the tangential part only). The cap normal reaction comes from contact. Stick springs (as verify.py),
     anchored at the fitted shape, keep the strut plates from rolling.
Supports: 6 single dofs on unloaded mid-wall nodes that allow free radial growth: x at theta = 90 and 270 deg,
y at 0 deg (in-plane rigid modes), z at three bottom nodes. The rest shape is first moved rigidly so its bore
centre is on the cap axis (the ANM rest shape, aligned to the target as in rest_shape.py).
Grip check: at each bore node the friction it must carry (prescribed capstan friction + stick spring) is
compared with mu x its contact normal force; globally, the friction torque available mu R sum(N) against the
required tau.
"""
import json, math, os, time
import numpy as np
import scipy.sparse as sp
import common
from common import (HERE, load_mesh, make_model, anm, stick_matrix, capstan, build_loads, bore_metrics, STICK_K)

KN = 200.0                                   # N/mm^3 contact penalty, as contact_check.py
R20 = 10.0
TAU_C03 = 0.57e3                             # N*mm, containers.csv C03 planning torque (20 mm cap)
WRAP20 = common.WRAP_DEG[20]
N_FIT, N_LOAD = int(os.environ.get("N_FIT", 30)), int(os.environ.get("N_LOAD", 10))

M = load_mesh(); RS = np.load(os.path.join(HERE, "rest_shape.npz"))
x = M["x"].ravel(); N = len(M["x"]); H = float(M["H"])
tri, tag = M["tri"], M["tag"]
P = M["x"][tri[tag == 1]]
Ab = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
wN = np.zeros(N); np.add.at(wN, tri[tag == 1].ravel(), np.repeat(Ab / 3, 3))
bn = np.where(wN > 0)[0]; wb = wN[bn]


def centred(X):
    """Move X rigidly in-plane so its bore best-fit circle is centred on the axis."""
    Q = X.reshape(-1, 3)[bn, :2]
    A = np.c_[2 * Q, np.ones(len(Q))]
    cx, cy, _ = np.linalg.lstsq(A, (Q ** 2).sum(1), rcond=None)[0]
    Y = X.reshape(-1, 3).copy(); Y[:, 0] -= cx; Y[:, 1] -= cy
    return Y.ravel()


def pick_supports(X):
    Xn = X.reshape(-1, 3)
    loaded = np.zeros(N, bool); loaded[np.unique(tri[tag > 0])] = True
    cand = np.where(~loaded)[0]
    r = np.hypot(Xn[cand, 0], Xn[cand, 1]); th = np.degrees(np.arctan2(Xn[cand, 1], Xn[cand, 0]))
    rin = np.hypot(*Xn[bn, :2].T).mean(); rm = rin + 1.5
    def near(th_deg, z):
        d = np.abs(np.angle(np.exp(1j * np.radians(th - th_deg)))) * rm
        return cand[np.argmin(np.hypot(d, r - rm) + np.abs(Xn[cand, 2] - z))]
    P90, P270, P0 = near(90, H / 2), near(270, H / 2), near(0, H / 2)
    Z = [near(a, 0.0) for a in (60, 180, 300)]
    dofs = [3 * P90, 3 * P270, 3 * P0 + 1] + [3 * k + 2 for k in Z]
    return np.array(dofs), dict(x_at_90=int(P90), x_at_270=int(P270), y_at_0=int(P0), z_bottom=[int(k) for k in Z])


def contact(z, Rc):
    Z = z.reshape(-1, 3)[bn]
    r = np.hypot(Z[:, 0], Z[:, 1]); e = np.c_[Z[:, 0] / r, Z[:, 1] / r, 0 * r]
    pen = np.maximum(Rc - r, 0.0); act = pen > 0
    f = np.zeros((N, 3)); f[bn] = (KN * wb * pen)[:, None] * e
    rows, cols, vals = [], [], []
    for a in range(2):
        for b in range(2):
            v = KN * wb * (-e[:, a] * e[:, b] + pen / r * ((a == b) - e[:, a] * e[:, b]))
            rows.append(3 * bn[act] + a); cols.append(3 * bn[act] + b); vals.append(v[act])
    Jc = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(3 * N, 3 * N))
    return f.ravel(), Jc, pen


def newton(m, X, rest, z, g, Rc, kS, anchor, label, gnorm):
    fr = m.free
    kSff = kS[fr][:, fr] if kS is not None else None
    def F(q):
        fc, Jc, pen = contact(q, Rc)
        r_ = m.f_fwd(q, X, rest) + g + fc
        if kS is not None: r_ = r_ - kS @ (q - anchor)
        return r_, Jc
    r_, Jc = F(z)
    for it in range(25):
        res = np.linalg.norm(r_[fr]) / gnorm
        if res < 1e-10: break
        J = m.jac_fwd(z, X, free=True, rest=rest) + Jc[fr][:, fr]
        if kSff is not None: J = J - kSff
        d = anm.factorize(J.tocsc())(-r_[fr]); step = 1.0
        while True:
            zt = z.copy(); zt[fr] += step * d
            with np.errstate(all="ignore"):
                rt, Jct = F(zt)
            rn = np.linalg.norm(rt[fr]) / gnorm
            if np.isfinite(rn) and (rn < res or step < 1e-3): break
            if step < 1e-6: raise RuntimeError(f"{label}: line search failed")
            step *= 0.5
        z, r_, Jc = zt, rt, Jct
    return z, it, float(res)


def principal_strain(m, X, z):
    Dinv, _ = m.rest_geometry(X)
    ze = z.reshape(-1, 3)[m.tets]
    Ds = np.stack([ze[:, j] - ze[:, 0] for j in (1, 2, 3)], axis=-1)
    F = Ds @ Dinv
    lam = np.sqrt(np.linalg.eigvalsh(np.swapaxes(F, 1, 2) @ F))
    return lam[:, -1] - 1.0, lam[:, 0] - 1.0


def run(X, label):
    t0 = time.time()
    pins, pin_info = pick_supports(X)
    m = make_model(M, np.zeros_like(M["x"]), pins)
    rest = m.rest_geometry(X); fr = m.free
    rb = np.hypot(*X.reshape(-1, 3)[bn, :2].T)
    R0 = float(rb.min()) - 1e-3
    # ---- stage 1: fit. Incremental stick on the bore (tangential + axial, anchored at the previous step's
    # shape) damps the strut-plate rolling modes, which have ~no stiffness on a frictionless cap.
    Xn = X.reshape(-1, 3); thb = np.arctan2(Xn[bn, 1], Xn[bn, 0])
    rows, cols, vals = [], [], []
    for d in (np.c_[-np.sin(thb), np.cos(thb), 0 * thb], np.tile([0, 0, 1.0], (len(bn), 1))):
        for a in range(3):
            for b in range(3):
                rows.append(3 * bn + a); cols.append(3 * bn + b); vals.append(wb * d[:, a] * d[:, b])
    kS_fit = (STICK_K * sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                                      shape=(3 * N, 3 * N))).tocsr()
    z = X.copy(); gnorm_fit = KN * wb.sum() * (R20 - R0)
    fit_hist = []
    for s in np.linspace(0, 1, N_FIT + 1)[1:]:
        Rc = R0 + s * (R20 - R0)
        z_prev = z.copy()
        z, it, res = newton(m, X, rest, z, 0 * x, Rc, kS_fit, z_prev, label, gnorm_fit)
        fit_hist.append(dict(Rc=float(Rc), its=it, res=res,
                             stick_N=float(np.linalg.norm((kS_fit @ (z - z_prev)).reshape(-1, 3), axis=1).sum())))
        print(f"  [{label} fit] Rc {Rc:.3f}: Newton x{it}, residual {res:.1e}, step stick {fit_hist[-1]['stick_N']:.2f} N, "
              f"t={time.time()-t0:.0f}s", flush=True)
    try:
        z, it, res = newton(m, X, rest, z, 0 * x, R20, None, None, label, gnorm_fit)
        fit_relaxed = dict(its=it, res=res)
    except RuntimeError as err:
        fit_relaxed = dict(error=str(err))
    print(f"  [{label} fit] stick removed: {fit_relaxed}", flush=True)
    z_fit = z.copy()
    fc_fit, _, _ = contact(z_fit, R20)
    reac_fit = -(m.f_fwd(z_fit, X, rest) + fc_fit)[pins]
    e1_fit, e3_fit = principal_strain(m, X, z_fit)
    Zf = z_fit.reshape(-1, 3)
    outer = np.unique(tri[tag == 2])
    r_out_fit = float(np.hypot(*Zf[outer, :2].T).mean()); r_in_fit = float(np.hypot(*Zf[bn, :2].T).mean())
    H_fit = float(np.ptp(Zf[:, 2]))
    # ---- stage 2: C03 strap load on the fitted geometry
    common.LINER = r_out_fit - R20                       # strap sits on the actual fitted wall
    c = capstan(R20, tau=common.SF * TAU_C03, wrap_deg=WRAP20)
    common.LINER = 3.0
    Mf = dict(M); Mf["x"] = Zf; Mf["H"] = H_fit
    f_all, info, parts = build_loads(Mf, c, solve_K=None, verbose=False)
    fcap = parts["f_cap"].copy()
    th = np.arctan2(Zf[:, 1], Zf[:, 0])
    er = np.c_[np.cos(th), np.sin(th), 0 * th]
    fcap_t = fcap - np.einsum("ij,ij->i", fcap, er)[:, None] * er        # friction (tangential + axial) only
    g = (parts["f_strap"] + parts["f_jaw"] + fcap_t).ravel()
    S = stick_matrix(Mf, c); kS = (STICK_K * S).tocsr()
    gnorm = np.linalg.norm(g[fr]); load_hist = []
    for lam in np.linspace(0, 1, N_LOAD + 1)[1:]:
        z, it, res = newton(m, X, rest, z, lam * g, R20, kS, z_fit, label, gnorm)
        load_hist.append(dict(lam=float(lam), its=it, res=res))
        print(f"  [{label} load] lambda {lam:.1f}: Newton x{it}, residual {res:.1e}, t={time.time()-t0:.0f}s", flush=True)
    fc, _, pen = contact(z, R20)
    f_int = m.f_fwd(z, X, rest)
    fs = -(kS @ (z - z_fit))
    reac = -(f_int + g + fc + fs)[pins]
    e1, e3 = principal_strain(m, X, z)
    # grip: per bore node, friction carried = prescribed capstan friction + bore stick spring force
    Fn = np.linalg.norm(fc.reshape(-1, 3)[bn], axis=1)
    Ft = np.linalg.norm((fcap_t + fs.reshape(-1, 3))[bn], axis=1)
    demand = Ft > 1e-9
    over = demand & (Ft > common.MU * Fn + 1e-9)
    Zl = z.reshape(-1, 3)
    tau_avail = float(common.MU * np.sum(Fn * np.hypot(*Zl[bn, :2].T)))
    met, prof = bore_metrics(z, M, R20)
    on_outer = np.zeros(N, bool); on_outer[outer] = True
    out = dict(
        supports=pin_info,
        rest_bore_r_min_mm=float(rb.min()), rest_bore_r_mean_mm=float(rb.mean()),
        fit=dict(steps=fit_hist, relaxed_without_stick=fit_relaxed, contact_normal_total_N=float(np.linalg.norm(fc_fit.reshape(-1, 3), axis=1).sum()),
                 pin_reactions_N=reac_fit.tolist(),
                 bore_r_mean_mm=r_in_fit, outer_r_mean_mm=r_out_fit, wall_mm=r_out_fit - r_in_fit, height_mm=H_fit,
                 hoop_stretch_bore=r_in_fit / float(rb.mean()) - 1,
                 strain_max=float(e1_fit.max()), strain_p99=float(np.percentile(e1_fit, 99)),
                 strain_min=float(e3_fit.min())),
        load=dict(steps=load_hist, capstan=dict(T1=c["T1"], T2=c["T2"], r=c["r"], tau=c["tau"], wrap_deg=WRAP20),
                  bore=met, contact_normal_total_N=float(Fn.sum()), contact_area_frac=float(np.mean(pen > 0)),
                  max_penetration_mm=float(pen.max()),
                  stick_bore_N=float(np.linalg.norm(fs.reshape(-1, 3)[bn], axis=1).sum()),
                  stick_outer_N=float(np.linalg.norm(fs.reshape(-1, 3)[on_outer], axis=1).sum()),
                  pin_reactions_N=reac.tolist(),
                  friction_needed_N=float(Ft.sum()), friction_available_N=float(common.MU * Fn.sum()),
                  tau_required_Nmm=float(c["tau"]), tau_friction_available_Nmm=tau_avail,
                  grip_margin=tau_avail / float(c["tau"]),
                  nodes_over_mu_frac=float(over.sum() / max(demand.sum(), 1)),
                  strain_max=float(e1.max()), strain_p99=float(np.percentile(e1, 99)), strain_min=float(e3.min())),
        time_s=time.time() - t0)
    print(f"{label}: fit  contact {out['fit']['contact_normal_total_N']:.1f} N, bore r {r_in_fit:.3f}, wall "
          f"{out['fit']['wall_mm']:.3f}, H {H_fit:.2f}, strain max {e1_fit.max():.3f} p99 {np.percentile(e1_fit, 99):.3f}, "
          f"pin reactions max {np.abs(reac_fit).max():.2e} N", flush=True)
    print(f"{label}: load contact {Fn.sum():.1f} N, lift-off {met['best_fit']['liftoff_area_frac']:.3f}, "
          f"tau avail/req {tau_avail:.0f}/{c['tau']:.0f} N*mm, nodes over mu {out['load']['nodes_over_mu_frac']:.3f}, "
          f"stick bore/outer {out['load']['stick_bore_N']:.1f}/{out['load']['stick_outer_N']:.1f} N, "
          f"strain max {e1.max():.3f}, pins max {np.abs(reac).max():.2e} N", flush=True)
    return out, dict(z_fit=z_fit, z=z, gap=prof["g"], strain=e1, strain_fit=e1_fit, Fn=Fn, Ft=Ft)


X_des = centred(RS["Xa"].ravel())
results, arrays = {}, {}
for label, X in (("designed", X_des), ("naive", centred(x.copy()))):
    results[label], arr = run(X, label)
    arrays.update({f"{label}_{k}": v for k, v in arr.items()})
    arrays[f"{label}_X"] = X
results.update(k_n_N_per_mm3=KN, stick_k_N_per_mm3=STICK_K, cap_d_mm=2 * R20, tau_Nmm=common.SF * TAU_C03,
               mu=common.MU, strain_limit=json.load(open(os.path.join(common.KIT, "data", "tpu_params.json"))).get("strain_limit"))
np.savez(os.path.join(HERE, "cap20.npz"), bore_nodes=bn, **arrays)
json.dump(results, open(os.path.join(HERE, "cap20.json"), "w"), indent=1)
