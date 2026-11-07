"""Step 4: verify the ANM rest shape and compare with the naive liner (run with /usr/bin/python3).

    /usr/bin/python3 verify.py       -> verify.npz, verify.json   (~5-10 min)

1. Independent equilibrium check: the PK1 (forward-form) force of the rest shape X evaluated at the
   target x, |f_fwd(x, X) + g| / |g|  (anm.py's f_fwd shares no code path with the inverse f_inv).
2. Forward solve from X (anm.ForwardSeries, PK1 form): ANM path following lambda 0 -> 1. Under purely
   prescribed (dead) loads the free lattice liner loses stability far below the design load (see
   stability.py: lambda_cr = 0.02 with the 3-2-1 pins, 0.08 even with all rigid modes constrained), so
   the path is followed with tangential/axial stick springs on the cap contact and the strap/jaw contact
   (common.forward_stick, k = 10 N/mm^3) whose anchors move from X to the target with lambda. They exert
   zero force at the end only if the end state is the target. The springs are then removed and Newton
   (prescribed loads only, PK1 form) is run from that state: the final error |x_fwd - x| is the check.
   Control: the same protocol from a wrong rest shape (X + x)/2 must miss the target.
3. Naive liner (rest = target): same loads, same stick springs (anchors fixed: stick where placed; radial
   free). Bore gap vs the 15 mm circle; also the spring-free Newton equilibrium from there, if it exists.
"""
import json, os, time
import numpy as np
from common import (HERE, load_mesh, make_model, anm, stick_matrix, forward_stick, capstan, bore_metrics, STICK_K)

M = load_mesh(); L = np.load(os.path.join(HERE, "loads.npz")); RA = np.load(os.path.join(HERE, "anm_result.npz"))
m = make_model(M, L["f"], L["pins"]); c = capstan(float(M["R_in"]))
x = m.x.ravel(); X = RA["X"]; fr = m.free; gn = np.linalg.norm(m.g[fr])
out = {}
r1 = np.linalg.norm((m.f_fwd(x, X) + m.g)[fr]) / gn
r1_naive = np.linalg.norm((m.f_fwd(x, x) + m.g)[fr]) / gn
print(f"[1] PK1 residual of X at the target: {r1:.2e}  (naive X = x: {r1_naive:.2e})", flush=True)
out["pk1_residual_at_target"] = r1; out["pk1_residual_at_target_naive"] = r1_naive
S = stick_matrix(M, c)

def polish(z, X_):
    rest = m.rest_geometry(X_)
    log = []
    z2, it, res = anm._newton(m, z.copy(), 1.0, lambda q: m.f_fwd(q, X_, rest),
                              lambda q: m.jac_fwd(q, X_, free=True, rest=rest), 1e-12, 15, log=log)
    return z2, it, res, log

# ---- designed
t = time.time()
xs, steps_s, path_s, Ts, fsp = forward_stick(m, X, S)
e_stick = np.linalg.norm((xs - x).reshape(-1, 3), axis=1)
print(f"[2] forward+stick from X: {len(steps_s)} ANM steps, {Ts:.0f}s; max |x_fwd - x| {e_stick.max():.2e} mm; "
      f"max nodal spring force {np.abs(fsp).max():.2e} N", flush=True)
xs2, it2, res2, log2 = polish(xs, X)
e = np.linalg.norm((xs2 - x).reshape(-1, 3), axis=1)
react_s = -(m.f_fwd(xs2, X) + m.g)[L["pins"]]
print(f"    springs removed, Newton x{it2}: residual {res2:.2e}; max |x_fwd - x| {e.max():.2e} mm, mean {e.mean():.2e} mm; "
      f"pin reactions max {np.abs(react_s).max():.1e} N", flush=True)
out.update(forward_steps=steps_s, forward_time_s=Ts, forward_err_with_springs_max_mm=float(e_stick.max()),
           forward_spring_force_max_N=float(np.abs(fsp).max()), forward_polish_its=it2, forward_polish_res=res2,
           forward_polish_log=log2, forward_err_max_mm=float(e.max()), forward_err_mean_mm=float(e.mean()),
           forward_pin_reactions_N=react_s.tolist(), stick_k_N_per_mm3=STICK_K)
met_s, prof_s = bore_metrics(xs2, M, c["R"])
out["designed_bore"] = met_s

# ---- control: the guided protocol must NOT rescue a wrong rest shape. Halfway rest shape (X + x)/2:
Xc = 0.5 * (X + x)
xc_, st_c, _, Tc, fspc = forward_stick(m, Xc, S, verbose=False)
ec = np.linalg.norm((xc_ - x).reshape(-1, 3), axis=1)
print(f"    control, wrong rest shape (X + x)/2 with the same guided springs: max miss {ec.max():.3f} mm, "
      f"max nodal spring force {np.abs(fspc).max():.3f} N  (springs do not force the target)", flush=True)
out.update(control_halfway_miss_max_mm=float(ec.max()), control_halfway_spring_force_max_N=float(np.abs(fspc).max()))

# ---- naive
xn, steps_n, path_n, Tn, fspn = forward_stick(m, x.copy(), S)
met_n, prof_n = bore_metrics(xn, M, c["R"])
Fsp = fspn.reshape(-1, 3)
print(f"[3] naive (rest = target) + stick: {len(steps_n)} ANM steps, {Tn:.0f}s; max |x_n - x| "
      f"{np.linalg.norm((xn - x).reshape(-1, 3), axis=1).max():.3f} mm; stick springs carry |f| sum "
      f"{np.linalg.norm(Fsp, axis=1).sum():.1f} N (applied loads sum {np.linalg.norm(m.g.reshape(-1,3), axis=1).sum():.1f} N)", flush=True)
for k_, v in met_n.items():
    print(f"    naive bore [{k_}]: {v}")
out.update(naive_steps=steps_n, naive_time_s=Tn, naive_bore=met_n,
           naive_spring_force_sum_N=float(np.linalg.norm(Fsp, axis=1).sum()),
           applied_load_sum_N=float(np.linalg.norm(m.g.reshape(-1, 3), axis=1).sum()))
try:
    xn2, itn, resn, logn = polish(xn, x.copy())
except RuntimeError as err:          # singular tangent: no spring-free equilibrium nearby
    xn2, itn, resn = None, -1, float('nan'); print('    naive pure Newton failed:', err)
ok = bool(np.isfinite(resn) and resn < 1e-8)
print(f"    naive, springs removed, Newton x{itn}: residual {resn:.1e} ({'converged' if ok else 'no equilibrium found'})", flush=True)
out["naive_pure_newton_residual"] = resn
if ok:
    met_n2, prof_n2 = bore_metrics(xn2, M, c["R"]); out["naive_pure_bore"] = met_n2
    print(f"    naive pure-load bore: {met_n2}")
else:
    xn2 = None
np.savez(os.path.join(HERE, "verify.npz"), xs=xs2, xn=xn, xn_pure=xn2 if xn2 is not None else np.zeros(0),
         path_s=np.array(path_s), path_n=np.array(path_n),
         bore_theta=prof_n["theta"], bore_z=prof_n["z"], gap_naive=prof_n["g"], gap_naive_fit=prof_n["g_fit"],
         gap_designed=prof_s["g"])
json.dump(out, open(os.path.join(HERE, "verify.json"), "w"), indent=1, default=float)
