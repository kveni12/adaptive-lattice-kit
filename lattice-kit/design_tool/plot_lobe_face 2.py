"""Slide figure from data/lobe_face_study.csv: caps opened (of 11) by lobe face, at low / typical / high
published friction, dry and with lotion. A grid of counts: each result is a threshold (locks or not), so
there is no smooth range to draw. Run with the conda env (matplotlib).
"""
import csv
import os

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
SHOW = [("PLA lobes, designed for typical dry PLA", "Plain PLA lobes"),
        ("TPU tread, designed for worst-case dry TPU", "TPU tread"),
        ("Grooved TPU tread, designed for worst-case dry TPU", "Grooved TPU tread")]
COLS = [(c, l) for c in ("dry", "lotion") for l in ("low", "typical", "high")]
rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "lobe_face_study.csv"))))
get = lambda d, c, l: int(next(r["caps_opened"] for r in rows if r["design"] == d and r["condition"] == c
                               and r["mu_level"] == l))
M = [[get(d, c, l) for c, l in COLS] for d, _ in SHOW]

cmap = LinearSegmentedColormap.from_list("b", ["#F9FAFB", "#0670AE"])
fig, ax = plt.subplots(figsize=(9, 3.9), dpi=200)
ax.imshow(M, cmap=cmap, vmin=0, vmax=11, aspect="auto")
for i, row in enumerate(M):
    for j, v in enumerate(row):
        ax.text(j, i, str(v), ha="center", va="center", fontsize=20, fontweight="bold",
                color="white" if v >= 7 else "#111827")
ax.set_yticks(range(len(SHOW)))
ax.set_yticklabels([s[1] for s in SHOW], fontsize=15)
ax.set_xticks(range(len(COLS)))
ax.set_xticklabels([l for _, l in COLS], fontsize=12, color="#4B5563")
ax.tick_params(length=0)
ax.xaxis.tick_top()
for x, lab in ((1, "Dry caps"), (4, "Caps with lotion")):
    ax.text(x, -0.95, lab, ha="center", va="bottom", fontsize=15, fontweight="bold")
ax.axvline(2.5, color="white", lw=6)
for i in range(len(SHOW) - 1):
    ax.axhline(i + 0.5, color="white", lw=3)
for s in ax.spines.values():
    s.set_visible(False)
ax.set_xlabel("published friction for that material: low / typical / high", fontsize=12, color="#4B5563")
fig.tight_layout()
fig.savefig(os.path.join(ROOT, "figures", "lobe_face_study.png"), facecolor="white")
