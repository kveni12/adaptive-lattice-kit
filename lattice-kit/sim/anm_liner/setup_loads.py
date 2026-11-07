"""Step 2: design-case loads on the target liner + 3-2-1 pins (run with /usr/bin/python3).

    /usr/bin/python3 setup_loads.py            -> loads.npz, loads.json
Prints the force / moment balance of every load group, and the linear response (max |u|) of the
naive liner to the plain capstan reaction and to the least-work reaction (see common.build_loads).
"""
import json, os, math, time
import numpy as np
from common import HERE, load_mesh, capstan, build_loads, pick_pins, make_model, anm

M = load_mesh()
c = capstan(float(M["R_in"]))
pins, pin_info = pick_pins(M, c)
m = make_model(M, np.zeros_like(M["x"]), pins)
t0 = time.time()
J = m.jac_fwd(m.x.ravel(), m.x.ravel(), free=True)          # = -K at the target (unloaded) state
solveJ = anm.factorize(J)
print(f"K factorized in {time.time()-t0:.1f}s  ({len(m.free)} free dofs)")

def solve_K(F):                                                # K^-1 F, rows on all dofs, zero at the pins
    out = np.zeros_like(F)
    for j in range(F.shape[1]):
        out[m.free, j] = -solveJ(F[m.free, j])
    return out

def lin_report(f, label):
    u = solve_K(f.ravel()[:, None])[:, 0].reshape(-1, 3)
    comp = float(f.ravel() @ u.ravel())
    print(f"  linear response [{label}]: max|u| {np.abs(u).max():.3f} mm, compliance f.K^-1.f {comp:.3f} N*mm")
    return float(np.linalg.norm(u, axis=1).max()), comp

print("--- plain capstan reaction + cap patches under the jaw flanks")
f_plain, info_plain, _ = build_loads(M, c, solve_K=None)
u_plain, c_plain = lin_report(f_plain, "plain")
print("--- least-work cap reaction")
f, info, parts = build_loads(M, c, solve_K=solve_K)
u_lw, c_lw = lin_report(f, "least-work")
info.update(pins=pin_info, pin_dofs=pins.tolist(), load_at_pins_N=f.ravel()[pins].tolist(),
            mesh=dict(nodes=int(len(M["x"])), tets=int(len(M["tets"])), h_mm=float(M["h_mesh"])),
            linear_max_u_plain_mm=u_plain, linear_compliance_plain_Nmm=c_plain,
            linear_max_u_least_work_mm=u_lw, linear_compliance_least_work_Nmm=c_lw,
            plain_variant=info_plain)
print("pins:", pin_info, "load at pinned dofs:", np.round(f.ravel()[pins], 6))
np.savez(os.path.join(HERE, "loads.npz"), f=f, pins=pins, f_plain=f_plain, **parts)
json.dump(info, open(os.path.join(HERE, "loads.json"), "w"), indent=1)
