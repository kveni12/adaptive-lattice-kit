"""Figure for cap20.py: the 15 mm-designed liner (and the plain liner) on a 20 mm cap under the C03 load.

    /usr/bin/python3 cap20_figure.py     -> ../../figures/anm_liner_cap20.png
"""
import json, os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import HERE
import common

d = np.load(os.path.join(HERE, "cap20.npz")); J = json.load(open(os.path.join(HERE, "cap20.json")))
M = np.load(os.path.join(HERE, "mesh.npz")); bn = d["bore_nodes"]
fig, axs = plt.subplots(1, 3, figsize=(18, 6), gridspec_kw=dict(width_ratios=[1, 1, 1.5]))
for ax, L in zip(axs[:2], ("designed", "naive")):
    X = d[f"{L}_X"].reshape(-1, 3); z = d[f"{L}_z"].reshape(-1, 3)
    ax.scatter(X[:, 0], X[:, 1], s=0.3, c="#cfcfcf", rasterized=True, label="printed (rest)")
    ax.scatter(z[:, 0], z[:, 1], s=0.3, c="#5b8fb9", rasterized=True, label="on the 20 mm cap, loaded")
    use = d[f"{L}_Ft"] / np.maximum(common.MU * d[f"{L}_Fn"], 1e-12)
    zb = z[bn]
    sc = ax.scatter(zb[:, 0], zb[:, 1], s=2, c=np.clip(use, 0, 2), cmap="RdYlGn_r", vmin=0, vmax=2, rasterized=True)
    t = np.linspace(0, 2 * np.pi, 400); ax.plot(10 * np.cos(t), 10 * np.sin(t), "k--", lw=0.8)
    lj = J[L]["load"]; fj = J[L]["fit"]
    ax.set_title(f"{L}: printed bore {2*J[L]['rest_bore_r_mean_mm']:.1f} mm\n"
                 f"fit squeeze {fj['contact_normal_total_N']:.0f} N, loaded {lj['contact_normal_total_N']:.0f} N\n"
                 f"lift-off {100*lj['bore']['best_fit']['liftoff_area_frac']:.1f}% of the bore", fontsize=10)
    ax.set_aspect("equal"); ax.axis("off")
cb = fig.colorbar(sc, ax=axs[:2], orientation="horizontal", shrink=0.6, pad=0.03, fraction=0.05)
cb.set_label("bore friction needed / (mu x contact force)   (> 1 = local slip)")
axs[0].legend(loc="lower left", fontsize=8, markerscale=12)
ax = axs[2]; ax.axis("off")
rows = [("Printed bore", lambda L: f"{2*J[L]['rest_bore_r_mean_mm']:.1f} mm"),
        ("Fit squeeze (no strap)", lambda L: f"{J[L]['fit']['contact_normal_total_N']:.0f} N"),
        ("Height on the cap", lambda L: f"{J[L]['fit']['height_mm']:.1f} mm"),
        ("Bore lift-off, loaded", lambda L: f"{100*J[L]['load']['bore']['best_fit']['liftoff_area_frac']:.1f} %"),
        ("Friction torque avail./req.", lambda L: f"{J[L]['load']['grip_margin']:.2f}x"),
        ("Bore nodes past mu (local slip)", lambda L: f"{100*J[L]['load']['nodes_over_mu_frac']:.0f} %"),
        ("Strain, 99th pct / max", lambda L: f"{J[L]['load']['strain_p99']:.2f} / {J[L]['load']['strain_max']:.2f}")]
tab = ax.table(cellText=[[f(L) for L in ("designed", "naive")] for _, f in rows], rowLabels=[r for r, _ in rows],
               colLabels=["designed", "plain"], cellLoc="center", bbox=[0.48, 0.1, 0.52, 0.8])
tab.auto_set_font_size(False); tab.set_fontsize(10)
ax.set_title(f"C03 at slip: {J['tau_Nmm']/1000:.3f} N*m (0.57 x 1.5), mu {J['mu']}", fontsize=10)
fig.suptitle("Off-design check: the liner designed for the 15 mm cap, slipped onto a 20 mm cap and loaded", fontsize=12)
out = os.path.join(common.KIT, "figures", "anm_liner_cap20.png")
fig.savefig(out, dpi=150, bbox_inches="tight"); print("wrote", out)
