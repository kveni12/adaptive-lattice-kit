"""Post-process contact_check.npz: stick-spring forces (bore vs strap/jaw) and the contact normal
force pattern vs the design (least-work) cap reaction.
    /usr/bin/python3 contact_post.py   -> adds 'post' to contact_check.json"""
import json, os
import numpy as np
from common import HERE, load_mesh, capstan, stick_matrix, STICK_K, MU
M = load_mesh(); C = np.load(os.path.join(HERE, "contact_check.npz")); CJ = json.load(open(os.path.join(HERE, "contact_check.json")))
L = np.load(os.path.join(HERE, "loads.npz"))
c = capstan(float(M["R_in"])); x = M["x"].ravel(); tri, tag = M["tri"], M["tag"]
S = (STICK_K * stick_matrix(M, c)).tocsr()
bore = np.unique(tri[tag == 1]); outer = np.unique(tri[tag == 2])
P = M["x"][tri[tag == 1]]; A = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
wN = np.zeros(len(M["x"])); np.add.at(wN, tri[tag == 1].ravel(), np.repeat(A / 3, 3)); bn = np.where(wN > 0)[0]
fcap = L["f_cap"].reshape(-1, 3)
er = M["x"][bn].copy(); er[:, 2] = 0; er /= np.linalg.norm(er, axis=1)[:, None]
fn_presc = np.einsum("ij,ij->i", fcap[bn], er)
th = np.degrees(np.arctan2(M["x"][bn, 1], M["x"][bn, 0]))
post = {}
for lab in ("designed", "naive"):
    z = C[lab]; fs = -(S @ (z - x)).reshape(-1, 3)
    pen = C[lab + "_pen"]; fn = 200.0 * wN[bn] * pen
    ft_b = np.linalg.norm(fs[bn], axis=1)
    fric_presc = np.linalg.norm(fcap[bn] - fn_presc[:, None] * er, axis=1)
    # extra tangential demand at the bore vs remaining friction capacity mu*fn - |prescribed friction|
    tot_t = np.linalg.norm(fs[bn] + (fcap[bn] - fn_presc[:, None] * er), axis=1)
    over = tot_t > MU * fn + 1e-9
    def sect(a, b):
        s = (th >= a) & (th < b); return float(fn[s].sum())
    post[lab] = dict(stick_force_bore_N=float(ft_b.sum()), stick_force_outer_N=float(np.linalg.norm(fs[outer], axis=1).sum()),
                     contact_normal_total_N=float(fn.sum()), prescribed_normal_total_N=float(fn_presc.sum()),
                     contact_normal_free_arcs_N=sect(-77.75, -50) + sect(-20, 20) + sect(50, 77.75),
                     contact_normal_jaw_zones_N=sect(20, 50) + sect(-50, -20),
                     contact_normal_rms_diff_vs_design_N_per_node=float(np.sqrt(np.mean((fn - fn_presc) ** 2))),
                     contact_area_frac=float(np.sum(wN[bn] * (pen > 0)) / wN[bn].sum()))
    print(lab, {k: round(v, 3) for k, v in post[lab].items()})
print("prescribed normal on free arcs:", float(fn_presc[((th > -77.75) & (th < -50)) | ((th > -20) & (th < 20)) | ((th > 50) & (th < 77.75))].sum()))
CJ["post"] = post
json.dump(CJ, open(os.path.join(HERE, "contact_check.json"), "w"), indent=1)
