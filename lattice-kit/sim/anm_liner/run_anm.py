"""Step 3: inverse elastic shape design by ANM (Chen et al. 2014), then a Newton polish.

    /usr/bin/python3 run_anm.py        -> anm_result.npz, anm_result.json

Unknown: the rest shape X. Given: the target (deformed) liner x (CAD, 15 mm bore) and the design
loads g on x (loads.npz). Solve f_inv(x, X) + lambda g = 0 (Cauchy form, deformed config fixed) from
(X = x, lambda = 0) to lambda = 1 with order-20 Taylor series steps (anm.anm_inverse), each corrected
by Newton, then polish with Newton at lambda = 1 to a 1e-12 relative residual.
"""
import json, os, time
import numpy as np
from common import HERE, load_mesh, make_model, anm

M = load_mesh(); L = np.load(os.path.join(HERE, "loads.npz"))
m = make_model(M, L["f"], L["pins"])
print(f"model: {m.N} nodes, {m.T} tets, {len(m.free)} free dofs; E {m.mu*2*1.45:.1f} MPa nu 0.45; "
      f"|g| {np.linalg.norm(m.g):.2f} N, sum|g| {np.abs(m.g).sum():.1f} N")
t0 = time.time()
X, steps, path, T = anm.anm_inverse(m, n=20, eps=1e-6)
log = []
t1 = time.time()
X, it, res, _ = anm.newton_inverse(m, X, 1.0, tol=1e-12, maxit=10, log=log)
t_pol = time.time() - t1
gn = np.linalg.norm(m.g[m.free])
r_full = m.f_inv(X) + m.g
res_final = np.linalg.norm(r_full[m.free]) / gn
react = -r_full[L["pins"]]                       # pin reactions (force the pins exert) at lambda = 1
d = np.linalg.norm((X - m.x.ravel()).reshape(-1, 3), axis=1)
Xr = X.reshape(-1, 3)
vol = np.linalg.det(np.stack([Xr[m.tets[:, j]] - Xr[m.tets[:, 0]] for j in (1, 2, 3)], -1)) / 6
print(f"ANM: {len(steps)} steps, {T:.1f}s; polish {it} Newton its ({t_pol:.1f}s) -> residual {res_final:.2e}; "
      f"max |X - x| {d.max():.3f} mm; pin reactions max {np.abs(react).max():.2e} N; "
      f"min rest tet volume {vol.min():.3e} (inverted {np.sum(vol <= 0)})")
np.savez(os.path.join(HERE, "anm_result.npz"), X=X, x=m.x.ravel(), tets=m.tets,
         path=np.array(path), polish_log=np.array(log))
json.dump(dict(n_order=20, eps=1e-6, steps=steps, anm_time_s=T, polish_its=it, polish_time_s=t_pol,
               polish_log=log, residual_final=res_final, pin_reactions_N=react.tolist(),
               max_disp_rest_vs_target_mm=float(d.max()), rest_min_tet_volume_mm3=float(vol.min()),
               rest_inverted_tets=int(np.sum(vol <= 0)), solver="SuperLU (COLAMD)",
               total_time_s=time.time() - t0),
          open(os.path.join(HERE, "anm_result.json"), "w"), indent=1, default=float)
