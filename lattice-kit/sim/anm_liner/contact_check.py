"""Secondary check: replace the prescribed cap pressure by penalty contact with a rigid 15 mm cylinder
(run with /usr/bin/python3, ~10-20 min).

    /usr/bin/python3 contact_check.py      -> contact_check.json, contact_check.npz

Loads kept prescribed: strap (pressure + shear), jaw flanks, and the cap FRICTION traction (the
tangential part of the design cap reaction, at its target nodal values). The cap's NORMAL reaction is
now unknown: unilateral penalty contact on the bore nodes, p = k_n <R - r>, along the current radial
direction, so the cap can push wherever the bore touches (also on the free arc) and nowhere it lifts.
Same stick springs and 3-2-1 pins as verify.py. Load-stepped Newton (20 steps; the cap radius ramps from just inside the rest bore up to 7.5 mm
with the load, i.e. the liner is slipped on as the strap tightens) with a backtracking line
search, PK1 form. Compares the designed rest shape X and the naive liner (rest = target).
"""
import json, os, time
import numpy as np
import scipy.sparse as sp
from common import (HERE, load_mesh, make_model, anm, stick_matrix, capstan, bore_metrics, STICK_K)

KN = 200.0          # N/mm^3 contact penalty (nodal force = KN * nodal bore area * penetration)
M = load_mesh(); L = np.load(os.path.join(HERE, "loads.npz")); RA = np.load(os.path.join(HERE, "anm_result.npz"))
c = capstan(float(M["R_in"])); R = c["R"]
m = make_model(M, L["f"], L["pins"])
x = m.x.ravel(); N = m.N; fr = m.free
tri, tag = M["tri"], M["tag"]
P = M["x"][tri[tag == 1]]
Ab = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
wN = np.zeros(N); np.add.at(wN, tri[tag == 1].ravel(), np.repeat(Ab / 3, 3))
bn = np.where(wN > 0)[0]; wb = wN[bn]
# split the prescribed cap reaction into normal (removed) and tangential/axial (kept) nodal parts
fcap = L["f_cap"].reshape(-1, 3)
er0 = np.c_[M["x"][:, 0], M["x"][:, 1], 0 * M["x"][:, 0]] / np.hypot(M["x"][:, 0], M["x"][:, 1])[:, None]
fn = np.zeros_like(fcap); fn[bn] = (np.einsum("ij,ij->i", fcap[bn], er0[bn]))[:, None] * er0[bn]
g_contact = (L["f"].reshape(-1, 3) - fn).ravel()          # all loads except the cap normal pressure
S = stick_matrix(M, c); kS = (STICK_K * S).tocsr(); kSff = kS[fr][:, fr]


def contact(z, Rc=None):
    Rc = R if Rc is None else Rc
    Z = z.reshape(-1, 3)[bn]
    r = np.hypot(Z[:, 0], Z[:, 1]); e = np.c_[Z[:, 0] / r, Z[:, 1] / r, 0 * r]
    pen = np.maximum(Rc - r, 0.0); act = pen > 0
    f = np.zeros((N, 3)); f[bn] = (KN * wb * pen)[:, None] * e
    # Jacobian blocks d f / d z (in-plane): KN w [ -e e^T + pen/r (I2 - e e^T) ]
    rows, cols, vals = [], [], []
    for a in range(2):
        for b in range(2):
            v = KN * wb * (-e[:, a] * e[:, b] + pen / r * ((a == b) - e[:, a] * e[:, b]))
            rows.append(3 * bn[act] + a); cols.append(3 * bn[act] + b); vals.append(v[act])
    Jc = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(3 * N, 3 * N))
    return f.ravel(), Jc, pen


def solve(X, label, nstep=20):
    rest = m.rest_geometry(X)
    Xb = X.reshape(-1, 3)[bn]
    R0 = min(R, float(np.hypot(Xb[:, 0], Xb[:, 1]).min()) - 1e-3)   # cap grows from inside the rest bore:
                                                                      # the liner is slipped on while the strap tightens
    z = X.copy(); t0 = time.time(); hist = []
    gn = np.linalg.norm(g_contact[fr])
    for lam in np.linspace(0, 1, nstep + 1)[1:]:
        anchor = X + lam * (x - X)
        Rc = R0 + lam * (R - R0)
        def F(q):
            fc, Jc, pen = contact(q, Rc)
            return m.f_fwd(q, X, rest) + lam * g_contact + fc - kS @ (q - anchor), Jc
        r_, Jc = F(z)
        for it in range(30):
            res = np.linalg.norm(r_[fr]) / gn
            if res < 1e-10: break
            J = (m.jac_fwd(z, X, free=True, rest=rest) + Jc[fr][:, fr] - kSff).tocsc()
            d = anm.factorize(J)(-r_[fr]); step = 1.0
            while True:
                zt = z.copy(); zt[fr] += step * d
                with np.errstate(all="ignore"):
                    rt, Jct = F(zt)
                rn = np.linalg.norm(rt[fr]) / gn
                if np.isfinite(rn) and (rn < res or step < 1e-3): break
                if step < 1e-6: raise RuntimeError('line search failed')
                step *= 0.5
            z, r_, Jc = zt, rt, Jct
        hist.append(dict(lam=float(lam), its=it, res=float(res)))
        print(f"  [{label}] lambda {lam:.1f}: Newton x{it}, residual {res:.1e}, t={time.time()-t0:.0f}s", flush=True)
    fc, _, pen = contact(z)
    fs = -kS @ (z - x)
    return z, hist, fc, pen, fs


out = {}
res_np = {}
for label, X in (("designed", RA["X"]), ("naive", x.copy())):
    z, hist, fc, pen, fs = solve(X, label)
    met, prof = bore_metrics(z, M, R)
    e = np.linalg.norm((z - x).reshape(-1, 3), axis=1)
    Fc = fc.reshape(-1, 3)
    out[label] = dict(steps=hist, bore=met, max_dev_from_target_mm=float(e.max()),
                      contact_force_total_N=float(np.linalg.norm(Fc, axis=1).sum()),
                      prescribed_normal_force_total_N=float(np.linalg.norm(fn, axis=1).sum()),
                      max_penetration_mm=float(pen.max()), spring_force_sum_N=float(np.linalg.norm(fs.reshape(-1, 3), axis=1).sum()),
                      contact_arc_frac=float(np.mean(pen[np.argsort(np.arctan2(M['x'][bn,1], M['x'][bn,0]))] > 1e-6)))
    print(f"{label}: max |z - target| {e.max():.3f} mm; bore {met['best_fit']}; contact force sum {out[label]['contact_force_total_N']:.1f} N "
          f"(prescribed {out[label]['prescribed_normal_force_total_N']:.1f} N); spring force sum {out[label]['spring_force_sum_N']:.1f} N", flush=True)
    res_np[label] = z; res_np[label + "_gap"] = prof["g"]; res_np[label + "_pen"] = pen
out["k_n_N_per_mm3"] = KN; out["stick_k_N_per_mm3"] = STICK_K
np.savez(os.path.join(HERE, "contact_check.npz"), bore_theta=np.arctan2(M["x"][bn, 1], M["x"][bn, 0]), **res_np)
json.dump(out, open(os.path.join(HERE, "contact_check.json"), "w"), indent=1)
