"""Figure: the line-contact law the designer uses, against every FEA first-yield result on record.
Left: f (N per mm of lobe per lobe) vs R_eff = 1/(1/R + 1/D), coloured by camming angle, with k(alpha) * R_eff.
Right: k = f / R_eff per angle group and the linear fit.   python3 plot_contact_law.py -> figures/contact_law.png"""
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
    ax.plot(x, (F["k0"] + F["k1"] * a) * x, color=plt.cm.viridis((a - 6) / 17), lw=1)
ax.set_xlabel("effective contact radius R_eff (mm)")
ax.set_ylabel("force per lobe per mm at first yield (N/mm)")
ax.set_title(f"{len(pts)} FEA runs, ring radius 28-38 mm: f = k(alpha) R_eff, rms {100 * F['rms']:.1f} %", fontsize=10)
fig.colorbar(sc, ax=ax, label="camming angle (deg)")
g = np.array(F["groups"])
bx.scatter(g[:, 0], g[:, 1], s=20 + 2 * np.sqrt(g[:, 2]), color="#2a6fdb")
aa = np.linspace(6, 23, 10)
bx.plot(aa, F["k0"] + F["k1"] * aa, color="0.3", lw=1)
for a, k, n in g:
    bx.annotate(f"n={int(n)}", (a, k), textcoords="offset points", xytext=(5, 4), fontsize=8)
bx.set_xlabel("camming angle (deg)")
bx.set_ylabel("k = f / R_eff (N/mm^2)")
bx.set_title(f"k = {F['k0']:.3f} - {-F['k1']:.4f} x angle", fontsize=10)
fig.tight_layout()
out = os.path.join(HERE, "..", "..", "figures", "contact_law.png")
fig.savefig(out, dpi=130)
print(os.path.normpath(out))
