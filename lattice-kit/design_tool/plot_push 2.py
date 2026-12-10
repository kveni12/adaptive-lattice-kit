"""Slide figure: predicted palm push for each of the 11 twist tasks (dry design), against the 22.2 N guide."""
import csv
import json
import os

import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "out", "test12_dry", "design.json")))
ids = sorted(d["push_N"])
v = [d["push_N"][k] for k in ids]
# short cap names as in the written update's Figure 2 (pump = twist lock, flip-top = its screw-on base)
NAMES = ["Serum\ndropper", "Serum\ndropper", "Dropper\ncap", "Lotion\npump", "Lotion\npump", "Serum\nscrew",
         "Lotion\nscrew", "Flip-top\nbase", "Serum\nscrew", "Jar\nlid", "Jar\nlid"]
dia = {r["id"]: r["cap_d_mm"] for r in csv.DictReader(open(os.path.join(HERE, "..", "data", "containers.csv")))}
fig, ax = plt.subplots(figsize=(8, 5.2), dpi=200)
ax.plot(range(len(ids)), v, color="#0670AE", lw=2.5, marker="o", ms=8)
for i, y in enumerate(v):
    ax.text(i, y + 0.8, f"{y:.1f}", ha="center", fontsize=11)
ax.axhline(d["push_limit_N"], color="#B45309", ls="--", lw=1.5)
ax.text(0, d["push_limit_N"] + 0.6, "22.2 N palm-push guide", color="#B45309", fontsize=12)
ax.set_xticks(range(len(ids)))
ax.set_xticklabels([f"{k[1:]}\n{n}\n{dia[k]} mm" for k, n in zip(ids, NAMES)], fontsize=8.5)
ax.set_ylabel("predicted push (N)", fontsize=13)
ax.set_ylim(0, 26)
ax.tick_params(axis="y", labelsize=12)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "..", "figures", "push_per_task.png"), facecolor="white")
