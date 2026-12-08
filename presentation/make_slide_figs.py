"""Slide-size versions of the report figures, from the same data and plotting code
(report/experiments/make_figures.py). Each figure is drawn at its slide slot, with every font raised to at least
18 pt and lines and markers scaled. Run from accessible-cosmetic-packaging/:

    ../fenicsx-sim/env/bin/python presentation/make_slide_figs.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(PROJ, "report", "experiments"))
sys.path.insert(0, os.path.join(PROJ, "..", ".claude", "skills", "final-presentation", "scripts"))
import make_figures as mf  # noqa: E402
import slidefig  # noqa: E402

OUT = os.path.join(HERE, "figures")
SLOT = {  # figure -> slide slot (w, h) in inches
    "representation": (12.13, 5.0),
    "gallery": (7.18, 5.45),
    "model_checks": (12.13, 4.25),
    "constraints": (12.13, 5.45),
    "convergence": (5.92, 5.45),
    "comparison": (12.13, 5.45),
    "fea_check": (5.92, 5.45),
    "sensitivity": (5.92, 5.0),
    "friction_robust": (7.18, 5.45),
}
SHORT = {  # sensitivity rows, shortened for the slide
    "lotion friction 0.12": "friction 0.12", "lotion friction 0.13": "friction 0.13",
    "lotion friction 0.20": "friction 0.20", "opening torque +20 %": "torque +20 %",
    "opening torque -20 %": "torque −20 %", "high torque estimate (per cap)": "high torque",
    "PLA strength -20 %": "PLA −20 %", "PLA strength -10 %": "PLA −10 %",
    "lobe body -0.3 mm (print)": "body −0.3 mm", "lobe body +0.3 mm (print)": "body +0.3 mm",
}
_current = {}


def figure(size="full", **kw):
    w0 = size[0] if isinstance(size, tuple) else 3.15
    w, h = SLOT[_current["name"]]
    _current["s"] = w / w0
    import matplotlib.pyplot as plt
    slidefig.style()
    return plt.subplots(figsize=(w, h), **kw)


def save(fig, path):
    from matplotlib.text import Text
    s = _current["s"]
    name = _current["name"]
    for t in fig.findobj(Text):
        txt = t.get_text()
        if not txt:
            continue
        if name == "gallery" and txt.startswith("serves"):
            t.set_text(txt.split("\n")[0])
        if name == "representation" and txt.startswith("cap\nradius"):
            t.set_text("cap")
        if name == "sensitivity" and (txt in SHORT or txt.startswith("law at its worst residual")):
            t.set_text(mf.short(txt))
        t.set_fontsize(max(18, min(22, t.get_fontsize() * s)))
    for ln in fig.findobj(lambda a: hasattr(a, "set_markersize")):
        ln.set_markersize(max(ln.get_markersize() * s * 0.8, 6))
        ln.set_linewidth(min(12, ln.get_linewidth() * s * 0.8))
    for ax in fig.axes:
        if name == "sensitivity":
            ax.set_yticks(ax.get_yticks(), [mf.short(t.get_text()) for t in ax.get_yticklabels()],
                          fontsize=18)
            ax.set_xlabel("first-yield / opening torque")
            ax.set_xticks([0, 1, 1.5, 2])
        if name == "constraints":
            ax.set_xticks(ax.get_xticks(), [t.get_text().split("\n")[0] for t in ax.get_xticklabels()], fontsize=18)
            ax.legend(handles=ax.get_legend().legend_handles,
                      labels=["needed, served", "needed, in no set", "body built", "limit"],
                      loc="upper left", ncol=4, fontsize=18)
        if name == "convergence":
            ax.legend(loc="upper left", fontsize=18, labels=["random: min-max", "random: 25-75 %",
                      "random: median, 20 seeds", "sizing rules", "exhaustive search"])
            ax.set_ylim(0, 14.5)
            ax.set_yticks(range(0, 9))
    out = os.path.join(OUT, os.path.basename(path).replace(".pdf", ".png"))
    slidefig.save(fig, out)


def fig_caps():
    """The 11 caps to scale (side view), from lattice-kit/data/containers.csv: the problem the talk opens with."""
    import csv
    from matplotlib.patches import Rectangle
    rows = [r for r in csv.DictReader(open(os.path.join(mf.KIT, "data", "containers.csv"))) if r["torque_est_nm"]]
    fig, ax = slidefig.figure((5.4, 5.45))
    fig.set_constrained_layout(False)
    fig.subplots_adjust(0.01, 0.01, 0.99, 0.99)
    for row, (y0, sel) in enumerate(((88, rows[:4]), (44, rows[4:8]), (0, rows[8:]))):
        x = 0.0
        for r in sel:
            d, h = float(r["cap_d_mm"]), float(r["cap_h_mm"])
            ax.add_patch(Rectangle((x, y0), d, h, color=mf.GREY))
            ax.text(x + d / 2, y0 - 1.5, r["id"], ha="center", va="top", fontsize=18)
            ax.text(x + d / 2, y0 + h + 1, f"{float(r['torque_est_nm']):.2f}", ha="center", va="bottom", fontsize=18)
            x += d + 6
    ax.text(0, 122, "Caps to scale; opening torque (N m)", fontsize=18, va="bottom")
    ax.set_xlim(-2, 126)
    ax.set_ylim(-9, 130)
    ax.set_aspect("equal")
    ax.set_axis_off()
    slidefig.save(fig, os.path.join(OUT, "caps.png"))


def fig_comparison_slide():
    """Horizontal bars of caps served, for the half-width slot next to the bullets."""
    import json
    import numpy as np
    rnd = json.load(open(os.path.join(mf.STUDY, "random_baseline.json")))
    c, runs = mf.comparison_values()
    rows = [("MMC opener", c["MMC opener"], 0, mf.BLACK), ("rubber pad", c["rubber pad"], 0, mf.GREY),
            ("sizing rules", c["sizing rules"], 0, mf.GREY),
            ("random search", float(np.median(rnd["final"])), 0, mf.GREY),
            ("BO on FEA", c["BO on FEA"], runs["BO on FEA"], mf.GREY),
            ("LLM on FEA", c["LLM on FEA"], runs["LLM on FEA"], mf.GREY),
            ("GP screen", c["GP screen"], runs["GP screen"], mf.LIGHT),
            ("ours: exhaustive", c["ours: exhaustive"], 0, mf.BLUE)]
    fig, ax = slidefig.figure((7.18, 5.45))
    y = np.arange(len(rows))[::-1]
    ax.barh(y, [r[1] for r in rows], color=[r[3] for r in rows], height=0.62)
    for yy, r in zip(y, rows):
        lab = f"{r[1]:g}" + (f" ({r[2]} FEA)" if r[2] else "")
        ax.text(r[1] + 0.15, yy, lab, va="center", fontsize=18)
    ax.set_yticks(y, [r[0] for r in rows], fontsize=18)
    ax.set_xlabel("caps served with lotion (of 11)")
    ax.set_xlim(0, 11)
    ax.set_xticks([0, 3, 7, 11])
    slidefig.save(fig, os.path.join(OUT, "comparison_slide.png"))


def fig_constraints_slide():
    """Needed lobe height against the limit for each cap, horizontal, for the half-width slot."""
    import json
    import math
    import numpy as np
    od = mf.od
    d = json.load(open(os.path.join(mf.H16, "design.json")))
    caps = sorted(od.default_profile("lotion")["containers"], key=lambda c: (c["cap_d_mm"], c["id"]))
    tan_a = d["tan_alpha"]
    od.set_ro(d["ro_mm"])
    f_y = od.contact_limit(math.degrees(math.atan(tan_a)), d["ro_mm"])
    set_of = {i: s for s in d["lobe_sets"] for i in s["members"]}
    fig, ax = slidefig.figure((7.18, 5.45))
    y = np.arange(len(caps))[::-1]
    for yy, c in zip(y, caps):
        lim = min(16.0, c["cap_h_mm"] - 1.0)
        T = od.SF_TORQUE * c["torque_Nm"]
        n = set_of[c["id"]]["n_lobes"] if c["id"] in set_of else 6
        need = T * 1000 / (n * c["cap_d_mm"] / 2 * tan_a) / f_y(c["cap_d_mm"] / 2) + od.LEAD_IN
        ax.barh(yy, need, height=0.55, color=mf.BLUE if c["id"] in set_of else mf.GREY,
                alpha=1 if c["id"] in set_of else 0.6)
        ax.plot([lim, lim], [yy - 0.38, yy + 0.38], color=mf.BLACK, lw=3)
    ax.set_yticks(y, [f"{c['id']}  {c['cap_d_mm']:g} mm" for c in caps], fontsize=18)
    ax.set_xlabel("lobe height needed (mm)")
    ax.set_xlim(0, 22)
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=mf.BLUE, label="served"), Patch(color=mf.GREY, alpha=0.6, label="not served"),
                       Line2D([], [], color=mf.BLACK, lw=3, label="limit")], loc="lower right", fontsize=18)
    slidefig.save(fig, os.path.join(OUT, "constraints_slide.png"))


mf.figure, mf.save = figure, save
if __name__ == "__main__":
    if sys.argv[1:] == ["caps"]:
        fig_caps()
        sys.exit()
    if sys.argv[1:] == ["halves"]:
        fig_comparison_slide()
        fig_constraints_slide()
        sys.exit()
    for name in sys.argv[1:] or list(SLOT):
        _current["name"] = name
        getattr(mf, "fig_" + name)()
