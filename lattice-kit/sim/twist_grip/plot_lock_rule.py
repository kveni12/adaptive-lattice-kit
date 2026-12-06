"""Slide figure: every cam FEA run against the lock rule tan(alpha) <= mu."""
import json
import math
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt

HERE = Path(__file__).parent
runs = json.load(open(HERE / "cam_fea_results.json"))["cases"]
runs += json.load(open(HERE / "cam_fea_design_results.json"))["cases"]

pts = Counter((r["mu"], round(math.tan(math.radians(r["alpha_deg"])), 4), r["outcome"]) for r in runs)
agree = sum(r["outcome"] == r["theory"] for r in runs)

fig, ax = plt.subplots(figsize=(8, 6.4), dpi=200)
ax.fill_between([0, 0.62], [0, 0.62], 0, color="#EAF4FB")
ax.plot([0, 0.62], [0, 0.62], color="#0B0F19", lw=1.5)
ax.text(0.56, 0.14, "should grip\n(tan α ≤ μ)", color="#0670AE", fontsize=15, ha="right")
ax.text(0.03, 0.585, "should slip", color="#C2410C", fontsize=15)
for (mu, ta, out), n in pts.items():
    if out == "lock":
        ax.scatter(mu, ta, s=170, color="#0670AE", zorder=3)
    else:
        ax.scatter(mu, ta, s=170, marker="X", color="#C2410C", zorder=3)
    if n > 1:
        ax.annotate(f"×{n}", (mu, ta), xytext=(10, -14), textcoords="offset points", fontsize=12, color="#4A5568")
ax.annotate("our designed cams", (0.45, 0.4167), xytext=(0.2, 0.47), fontsize=13, color="#0B0F19",
            arrowprops=dict(arrowstyle="-", color="#5B6472"))
ax.set_xlim(0, 0.62)
ax.set_ylim(0, 0.62)
ax.set_xlabel("friction between cam and cap, μ", fontsize=16)
ax.set_ylabel("cam angle, tan α", fontsize=16)
ax.tick_params(labelsize=13)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.scatter([], [], s=120, color="#0670AE", label="gripped in simulation")
ax.scatter([], [], s=120, marker="X", color="#C2410C", label="slipped in simulation")
ax.legend(loc="upper left", bbox_to_anchor=(0, 0.91), fontsize=13, frameon=False)
ax.set_title(f"All {len(runs)} simulations matched the prediction" if agree == len(runs) else f"{agree}/{len(runs)} simulations matched", fontsize=16, loc="left")
fig.tight_layout()
fig.savefig(HERE.parent.parent / "figures" / "cam_lock_rule.png", facecolor="white")
print(agree, len(runs))
