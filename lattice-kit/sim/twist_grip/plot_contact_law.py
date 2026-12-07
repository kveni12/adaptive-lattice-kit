"""Figure: the line-contact law the designer uses, against every FEA first-yield result on record.
Left: f (N per mm of lobe per lobe) vs R_eff = 1/(1/R + 1/D), coloured by camming angle, with k * R_eff.
Right: k = f / R_eff per (angle, ring radius) group and the fit k(alpha, ro).   python3 plot_contact_law.py -> figures/contact_law.png"""
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "design_tool"))
import opener_designer as od  # noqa: E402

pts = np.array([(a, R, ro, f, od.r_eff(R, math.radians(a), ro)) for a, R, ro, f in od.contact_data()])
F = od.contact_fit()
fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 4.4))
sc = ax.scatter(pts[:, 4], pts[:, 3], c=pts[:, 0], cmap="viridis", s=14, vmin=6, vmax=23)
x = np.linspace(4, 9, 50)
for a in (7.125, 13.75, 22.62):
    ax.plot(x, od.k_contact(F, a, 32) * x, color=plt.cm.viridis((a - 6) / 17), lw=1)
ax.set_xlabel("effective contact radius R_eff (mm)")
ax.set_ylabel("force per lobe per mm at first yield (N/mm)")
ax.set_title(f"{len(pts)} FEA runs, ring radius 27-38 mm: f = k R_eff, rms {100 * F['rms']:.1f} %", fontsize=10)
fig.colorbar(sc, ax=ax, label="camming angle (deg)")
grp = {}
for a, R, ro, f, re in pts:
    grp.setdefault((round(a * 2) / 2, round(ro)), []).append(f / re)
g = np.array([(a, ro, np.mean(v), len(v)) for (a, ro), v in grp.items()])
sc2 = bx.scatter(g[:, 0], g[:, 2], c=g[:, 1], cmap="plasma", vmin=27, vmax=38, s=12 + 3 * np.sqrt(g[:, 3]))
aa = np.linspace(6, 23, 10)
for ro, ls in ((28, "--"), (32, "-"), (38, ":")):
    bx.plot(aa, [od.k_contact(F, a, ro) for a in aa], color=plt.cm.plasma((ro - 27) / 11), lw=1, ls=ls,
            label=f"ring radius {ro} mm")
bx.legend(fontsize=8, frameon=False)
fig.colorbar(sc2, ax=bx, label="ring radius (mm)")
bx.set_xlabel("camming angle (deg)")
bx.set_ylabel("k = f / R_eff (N/mm^2)")
bx.set_title(f"k = {F['k0']:.3f} - {-F['k1']:.4f} a - {-F['k2']:.5f} (a - 7)(ro - 32)", fontsize=10)
fig.tight_layout()
out = os.path.join(HERE, "..", "..", "figures", "contact_law.png")
fig.savefig(out, dpi=130)
print(os.path.normpath(out))
