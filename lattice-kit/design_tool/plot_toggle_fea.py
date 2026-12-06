"""Figure: toggle-clamp frame FEA. Left, von Mises in the worst case; right, peak stress per cap, dry and with
lotion, against the 30 MPa limit.  -> figures/toggle_fea.png.  Run after toggle_fea.py."""
import csv
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(HERE, "out", "toggle")
DRY, LOTION = "#2a78d6", "#eb6834"
INK, MUTED = "#1f2937", "#6b7280"

z = np.load(os.path.join(OUT, "worst_field.npz"))
info = json.load(open(os.path.join(OUT, "fea.json")))
rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "toggle_fea.csv"))))

fig, (a, b) = plt.subplots(1, 2, figsize=(15, 5.4), dpi=150, gridspec_kw=dict(width_ratios=[1.55, 1]))
tri = mtri.Triangulation(z["x"][:, 0], z["x"][:, 1], z["cells"])
im = a.tripcolor(tri, facecolors=z["vm"], cmap="Blues", vmin=0, vmax=30, rasterized=True)
w = info["worst"]
r = w["d"] / 2 + 2.0
xc = r / np.sin(np.radians(30))
a.add_patch(plt.Circle((xc, 0), w["d"] / 2, fill=False, ls="--", color=MUTED, lw=1))
a.text(xc, 0, f"{w['d']:.0f} mm cap", ha="center", va="center", fontsize=9, color=MUTED)
a.set_aspect("equal")
a.axis("off")
a.set_title(f"Frame von Mises (MPa), worst case: {w['cap']} with lotion\nclamp {w['clamp_N']:.0f} N + lever push {w['push_N']:.1f} N",
            fontsize=11, color=INK, loc="left")
cb = fig.colorbar(im, ax=a, fraction=0.025, pad=0.01)
cb.outline.set_visible(False)
cb.ax.tick_params(colors=MUTED, length=0)

caps = [x["cap"] for x in rows if x["condition"] == "dry"]
y = np.arange(len(caps))
for cond, col, off in (("dry", DRY, 0.2), ("lotion", LOTION, -0.2)):
    v = [float(x["vm_peak_MPa"]) for x in rows if x["condition"] == cond]
    b.barh(y + off, v, 0.38, color=col, label="Dry" if cond == "dry" else "With lotion")
b.axvline(30, color=INK, lw=1)
b.text(29.7, -0.9, "30 MPa limit", fontsize=9, color=INK, ha="right", va="center")
b.set_yticks(y)
b.set_yticklabels([f"{c} {float(x['d']):.0f} mm" for c, x in zip(caps, rows)], fontsize=9, color=INK)
b.invert_yaxis()
b.set_xlabel("Peak von Mises in the frame (MPa)", fontsize=10, color=MUTED)
b.grid(axis="x", color="#e5e7eb", lw=0.8)
b.set_axisbelow(True)
for s in ("top", "right", "left"):
    b.spines[s].set_visible(False)
b.spines["bottom"].set_color("#d1d5db")
b.tick_params(colors=MUTED, length=0)
b.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2, frameon=False, fontsize=10)
fig.tight_layout()
path = os.path.join(ROOT, "figures", "toggle_fea.png")
fig.savefig(path, bbox_inches="tight", facecolor="white")
print(path)
