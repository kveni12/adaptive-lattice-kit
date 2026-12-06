"""Figure: every opener family, its best option, and how many of the 11 twist caps it serves dry and with lotion.
-> figures/design_families.png.  Run after `design_families.py sweep` and `cad`.

New families come from data/family_options.csv. The earlier ones are read from their own results:
cam ring (out/test12_dry and the lotion design), strap clamp (data/lotion_design.csv, nylon webbing, mid
torque; dry from data/clamp_calcs.csv) and the squeeze jaw (data/squeeze_sweep.csv, best design)."""
import csv
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
FIG = os.path.join(ROOT, "figures")
DRY, LOTION = "#2a78d6", "#eb6834"
INK, MUTED = "#1f2937", "#6b7280"


def existing():
    sq = list(csv.DictReader(open(os.path.join(ROOT, "data", "squeeze_sweep.csv"))))
    strap = [r for r in csv.DictReader(open(os.path.join(ROOT, "data", "lotion_design.csv")))
             if r["design"] == "nylon_webbing" and r["band"] == "mid"]
    dry = json.load(open(os.path.join(HERE, "out", "test12_dry", "design.json")))
    return [
        ("Cam ring", "self-tightening cams", sum(len(s["served"]) for s in dry["lobe_sets"]), 4, False),
        ("Strap clamp", "self-tightening strap", 11,
         sum(r["holds"] == "yes" and r["push_under_22.2N"] == "yes" for r in strap), False),
        ("Squeeze jaw (MMC)", "hand squeezes while turning", max(int(r["teeth_dry"]) for r in sq),
         max(int(r["teeth_lotion"]) for r in sq), False),
    ]


def new():
    names = {"toggle": ("Toggle-lock clamp", "squeeze once, it locks"), "cone": ("Cone", "press down and turn"),
             "rib_socket": ("Rib socket", "teeth mesh with cap ribs"),
             "rubber_pad": ("Rubber pad (baseline)", "hand pinches while turning")}
    out = []
    for r in csv.DictReader(open(os.path.join(ROOT, "data", "family_options.csv"))):
        if r["option"] == "best overall":
            n, how = names[r["family"]]
            out.append((n, how, int(r["dry_served"]), int(r["lotion_served"]), r["family"] != "rubber_pad"))
    return out


def main():
    rows = existing() + new()
    rows.sort(key=lambda r: (r[3], r[2]))
    fig = plt.figure(figsize=(14, 8), dpi=150)
    gs = fig.add_gridspec(2, 3, height_ratios=[0.75, 1.25], hspace=0.12, wspace=0.08)
    for i, (fam, title) in enumerate((("toggle", "Toggle-lock clamp"), ("cone", "Cone, two sizes"),
                                      ("rib_socket", "Rib socket, four steps"))):
        ax = fig.add_subplot(gs[0, i])
        ax.imshow(Image.open(os.path.join(FIG, f"slide_family_{fam}.png")))
        ax.set_title(title, fontsize=13, color=INK, loc="left")
        ax.axis("off")
    ax = fig.add_subplot(gs[1, :])
    y = range(len(rows))
    h = 0.36
    ax.barh([i + h / 2 + 0.02 for i in y], [r[2] for r in rows], h, color=DRY, label="Dry")
    ax.barh([i - h / 2 - 0.02 for i in y], [r[3] for r in rows], h, color=LOTION, label="With lotion")
    for i, r in enumerate(rows):
        ax.text(r[2] + 0.12, i + h / 2 + 0.02, str(r[2]), va="center", fontsize=10, color=INK)
        ax.text(r[3] + 0.12, i - h / 2 - 0.02, str(r[3]), va="center", fontsize=10, color=INK)
    ax.set_yticks(list(y))
    ax.set_yticklabels([f"{r[0]}{'  (new)' if r[4] else ''}\n{r[1]}" for r in rows], fontsize=10.5, color=INK)
    ax.set_xlim(0, 11.8)
    ax.set_xticks(range(0, 12))
    ax.set_xlabel("Twist caps served, of 11 (all hand forces ≤ 22.2 N)", fontsize=11, color=MUTED)
    ax.grid(axis="x", color="#e5e7eb", lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#d1d5db")
    ax.tick_params(colors=MUTED, length=0)
    ax.legend(loc="lower right", frameon=False, fontsize=11)
    path = os.path.join(FIG, "design_families.png")
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    print(path)


if __name__ == "__main__":
    main()
