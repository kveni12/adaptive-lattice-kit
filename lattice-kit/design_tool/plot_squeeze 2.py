"""Figure: the squeeze-opener proofs of concept (outline + where each cap seats) and which caps each serves.
-> figures/squeeze_pocs.png.  Run after `squeeze_opener.py sweep` and `poc`."""
import csv
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import squeeze_opener as so  # noqa: E402

ROOT = so.ROOT
pocs = json.load(open(os.path.join(so.OUT, "poc", "pocs.json")))["pocs"]
designs = so._all_designs()
designs["mmc40"] = dict(so.MMC40)
rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "squeeze_poc_caps.csv"))))
caps = so.caps()

show, seen = [], set()                     # baseline + the best single print of each jaw type
for n in pocs:
    j = designs[n]["jaw"] if n != "mmc40" else "mmc"
    if j not in seen and not n.startswith("U"):
        show.append(n)
        seen.add(j)
fig = plt.figure(figsize=(16, 9), dpi=150)
gs = fig.add_gridspec(2, len(show), height_ratios=[1.25, 1])
for i, n in enumerate(show):
    ax = fig.add_subplot(gs[0, i])
    p = designs[n]
    f = so.solid(p, teeth=True).faces(">Z").val()
    for e in f.Edges():
        pts = np.array([[q.x, q.y] for q in [e.positionAt(t) for t in np.linspace(0, 1, 30)]])
        ax.plot(pts[:, 0], pts[:, 1], color="#374151", lw=0.8)
    L = so.layout(p)
    for c in caps:
        s = so.seat(L, c["d"])
        if s:
            ax.add_patch(plt.Circle(s["c"], c["d"] / 2, fill=False, color="#0670AE", lw=0.6, alpha=0.6))
    ax.set_aspect("equal")
    ax.axis("off")
    title = {"mmc40": "MMC 40, rebuilt (baseline)"}.get(n, n)
    ax.set_title(title, fontsize=12)

ax = fig.add_subplot(gs[1, :])
labels = []
grid = []
for n in show:
    for face in ("teeth", "tpu"):
        for cond in ("dry", "lotion"):
            sel = {r["cap"]: r for r in rows if r["design"] == n and r["face"] == face and r["condition"] == cond}
            grid.append([1 if sel.get(c["id"], {}).get("served") == "True" else
                         (0.45 if sel.get(c["id"], {}).get("fits") == "True" else 0) for c in caps])
            labels.append(f"{n}  ({'PLA teeth' if face == 'teeth' else 'TPU lining'}, {cond})")
grid = np.array(grid)
ax.imshow(grid, cmap=matplotlib.colors.ListedColormap(["#F3F4F6", "#FCD34D", "#0670AE"]), aspect="auto",
          vmin=0, vmax=1)
ax.set_yticks(range(len(labels)))
ax.set_yticklabels(labels, fontsize=8)
ax.set_xticks(range(len(caps)))
ax.set_xticklabels([f"{c['id']}\n{c['d']:g} mm\n{c['surface']}" for c in caps], fontsize=8)
for k in range(len(labels)):
    ax.text(len(caps) + 0.2, k, f"{int((grid[k] == 1).sum())}/11", va="center", fontsize=8)
ax.set_title("Caps served (blue), fits but over a limit (yellow), does not fit (grey): squeeze and push "
             "<= 22.2 N, stress <= 30 MPa", fontsize=10)
fig.tight_layout()
fig.savefig(os.path.join(ROOT, "figures", "squeeze_pocs.png"), facecolor="white")
