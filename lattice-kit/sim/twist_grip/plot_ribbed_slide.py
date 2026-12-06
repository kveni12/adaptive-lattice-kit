"""Slide figure from cam_fea_ribbed_history.csv: with lotion-level friction (mu 0.10), smooth lobes slip
and grooved lobes grip a ribbed cap. Torque on the cap vs ring twist, linear axes, design torque marked."""
import csv
import os

import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "cam_fea_ribbed_history.csv"))))
SHOW = [("case1_smooth_lobe_smooth_cap_mu0.10", "smooth lobe, smooth cap", "#9CA3AF", "-"),
        ("case2_smooth_lobe_ribbed_cap_mu0.10", "smooth lobe, ribbed cap", "#B45309", "--"),
        ("case3_grooved_lobe_ribbed_cap_mu0.10", "grooved lobe, ribbed cap", "#0670AE", "-")]
fig, ax = plt.subplots(figsize=(7.5, 5.6), dpi=200)
for case, lab, col, ls in SHOW:
    r = [q for q in rows if q["case"] == case]
    ax.plot([float(q["psi_deg"]) for q in r], [float(q["torque_Nm"]) for q in r], color=col, ls=ls, lw=3, label=lab)
ax.axhline(1.24, color="#111827", lw=1, ls=":")
ax.text(0.59, 1.3, "torque needed (25 mm cap, with margin)", ha="right", va="bottom", fontsize=12)
ax.set_xlim(0, 0.6)
ax.set_ylim(0, 3)
ax.set_xlabel("how far the ring has turned (degrees)", fontsize=14)
ax.set_ylabel("torque on the cap (N·m)", fontsize=14)
ax.tick_params(labelsize=12)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.legend(frameon=False, fontsize=13, loc="upper left")
ax.set_title("Caps with lotion (friction 0.10), 2D contact simulation", fontsize=13, loc="left", color="#4B5563")
fig.tight_layout()
fig.savefig(os.path.join(HERE, "..", "..", "figures", "ribbed_grip_slide.png"), facecolor="white")
