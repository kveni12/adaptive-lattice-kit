"""Figures of the final report, drawn at their printed size from the project's data (blue = our method, grey =
baselines, black = reference values and the state of the art). Run from accessible-cosmetic-packaging/:

    ../fenicsx-sim/env/bin/python report/experiments/make_figures.py

Reads lattice-kit/data/study/*.json, lattice-kit/design_tool/out/*/{design,fea_check}.json, the FEA result files
in lattice-kit/sim/twist_grip/ and the contact law in opener_designer.py. Writes report/figures/*.pdf.
"""
import csv
import glob
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", ".."))
KIT = os.path.join(PROJ, "lattice-kit")
FIG = os.path.join(PROJ, "report", "figures")
sys.path.insert(0, os.path.join(PROJ, "..", ".claude", "skills", "final-report", "scripts"))
sys.path.insert(0, os.path.join(KIT, "design_tool"))
import reportfig  # noqa: E402
from reportfig import save, COLORS, GREYS  # noqa: E402
import opener_designer as od  # noqa: E402
import cam_geom as cg  # noqa: E402

BLUE, BLACK, LIGHT = COLORS["ours"], COLORS["sota"], COLORS["ours2"]
GREY = "#8C9198"          # baselines: a slightly cool grey, softer than the template's #7F7F7F
INK, INK2 = "#202124", "#5F6368"   # text and secondary text
CAPGREY = "#C4C8CD"       # caps in the geometry drawings
TINT = "#E4EEF7"          # light blue fill for our pipeline stages and the lock region


def figure(slot="full", **kw):
    """reportfig.figure with a lighter frame: pale axes and grid, grey tick labels, dark text."""
    import matplotlib
    if not os.environ.get("MPLBACKEND"):
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    reportfig.style()
    matplotlib.rcParams.update({
        "axes.edgecolor": "#B0B5BB", "axes.linewidth": 0.6, "axes.labelcolor": INK, "text.color": INK,
        "xtick.color": "#B0B5BB", "ytick.color": "#B0B5BB", "xtick.labelcolor": INK2, "ytick.labelcolor": INK2,
        "xtick.major.size": 2.5, "ytick.major.size": 2.5, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "grid.color": "#E3E5E8", "grid.alpha": 1.0, "grid.linewidth": 0.5, "axes.axisbelow": True,
        "axes.titleweight": "bold", "axes.titlecolor": INK, "legend.labelcolor": INK2,
    })
    return plt.subplots(figsize=reportfig.size(slot), **kw)
STUDY = os.path.join(KIT, "data", "study")
H16 = os.path.join(KIT, "design_tool", "out", "search_lotion_h16")


def lobe_patch(ax, L, pose, **kw):
    from matplotlib.patches import Polygon
    pts = L.to_world(cg.loop_points(L.outline), pose)
    ax.add_patch(Polygon(pts, closed=True, **kw))


def draw_set(ax, alpha_deg, band, n, ro, cap_d, color=BLUE, pivots=True):
    from matplotlib.patches import Circle
    od.set_ro(ro)
    L = cg.Lobe(math.radians(alpha_deg), R_lo=band[0] / 2, R_hi=band[1] / 2, ro=ro)
    ax.add_patch(Circle((0, 0), cap_d / 2, color=CAPGREY, lw=0))
    ax.add_patch(Circle((0, 0), ro, fill=False, ls=(0, (1.5, 2)), lw=0.6, color="#A9AEB4"))
    for i in range(n):
        pose = L.pose(cap_d / 2, math.pi / 2 + 2 * math.pi * i / n)
        lobe_patch(ax, L, pose, facecolor=color, edgecolor="white", lw=0.4)
        if pivots:
            ax.add_patch(Circle(pose["P"], 1.5, color="white", lw=0))
    return L


# ----------------------------------------------------------------------------------------- 1 pipeline
def fig_pipeline():
    from matplotlib.patches import FancyBboxPatch
    fig, ax = figure((6.5, 1.75))
    ax.set_axis_off()
    boxes = [("Inputs", "caps $(d_i, h_i, \\tau_i)$\nfriction $\\mu$\npush limit", "io", "1"),
             ("Design $\\mathbf{x}$", "ring radius $r_o$\nlobe sets, lobes\nbody heights", "m", "4.1, 4.2"),
             ("Contact law", "$f = k\\,R_{\\mathrm{eff}}$\nfitted to\n281 FEA runs", "m", "4.3"),
             ("Search", "exhaustive:\nmost caps,\nthen spare", "m", "4.5"),
             ("CAD + checks", "STEP parts\nFEA per cap\n3D overlaps", "m", "4.3, 5"),
             ("Output", "printable ring\ncaps served\npush per cap", "io", "")]
    w, gap = 0.148, 0.022
    for k, (head, txt, kind, sec) in enumerate(boxes):
        x = k * (w + gap)
        ax.add_patch(FancyBboxPatch((x, 0.14), w, 0.74, boxstyle="round,pad=0.004,rounding_size=0.025",
                                    fc=("#F1F3F4" if kind == "io" else TINT), ec="none", transform=ax.transAxes))
        if kind != "io":   # a blue rule across the top marks our method's stages
            ax.plot([x + 0.012, x + w - 0.012], [0.86, 0.86], color=BLUE, lw=1.6, transform=ax.transAxes,
                    solid_capstyle="round")
        ax.text(x + w / 2, 0.75, head, ha="center", va="center", fontsize=8.5, weight="bold",
                color=(INK if kind == "io" else BLUE), transform=ax.transAxes)
        ax.text(x + w / 2, 0.42, txt, ha="center", va="center", fontsize=8, linespacing=1.25, color=INK2,
                transform=ax.transAxes)
        if sec:
            ax.text(x + w / 2, 0.02, f"Sec. {sec}", ha="center", va="bottom", fontsize=7.5, color=GREY,
                    transform=ax.transAxes)
        if k < len(boxes) - 1:
            ax.annotate("", xy=(x + w + gap - 0.002, 0.51), xytext=(x + w + 0.002, 0.51), xycoords="axes fraction",
                        arrowprops=dict(arrowstyle="-|>,head_length=0.35,head_width=0.2", color=INK2, lw=0.9))
    save(fig, os.path.join(FIG, "pipeline.pdf"))


# ----------------------------------------------------------------------------------------- 2 representation
def fig_representation():
    from matplotlib.patches import Circle, Arc
    d = json.load(open(os.path.join(H16, "design.json")))
    fig, axs = figure((6.5, 2.75), ncols=4, gridspec_kw=dict(width_ratios=[1.7, 1, 1, 1]))
    # left: one lobe with its geometry
    ax = axs[0]
    ro, a = d["ro_mm"], d["lobe_sets"][1]["alpha_deg"]
    s = d["lobe_sets"][1]
    L = draw_set(ax, a, s["band_mm"], 1, ro, 28.0, pivots=False)
    pose = L.pose(14.0, math.pi / 2)
    P, C = pose["P"], pose["C"]
    ax.plot([0, P[0]], [0, P[1]], color=BLACK, lw=0.7)
    ax.plot([P[0], C[0]], [P[1], C[1]], color=BLACK, lw=0.7, ls="--")
    ax.plot([0, C[0] * 1.35], [0, C[1] * 1.35], color=GREY, lw=0.6)
    ax.plot(*P, "o", color=BLACK, ms=3)
    ax.plot(*C, "o", color=BLACK, ms=3)
    arr = dict(arrowstyle="-", color=INK2, lw=0.5)
    ax.annotate("pivot P", xy=P, xytext=(-34, P[1] + 4), fontsize=8, ha="left", va="center", arrowprops=arr)
    ax.annotate("$D$", xy=C + (P - C) * 0.55, xytext=(-34, P[1] * 0.68), fontsize=9, ha="left", va="center",
                arrowprops=arr)
    ax.annotate("$r_o$", xy=P * 0.2, xytext=(-34, 4), fontsize=9, ha="left", va="center", arrowprops=arr)
    ax.annotate("contact C\nnormal at $\\alpha$ to PC", xy=C, xytext=(16, C[1] - 6), fontsize=8, ha="left",
                va="center", arrowprops=arr)
    ax.text(0, -8, "cap\nradius $R$", fontsize=8, ha="center", va="center", color="white", linespacing=1.0)
    ax.set_title("One lobe (log spiral)", fontsize=9)
    ax.set_xlim(-35, 40)
    ax.set_ylim(-16, 46)
    # right: the three sets of the 16 mm lotion ring, each on its middle served cap
    caps = {c["id"]: c["cap_d_mm"] for c in od.default_profile("lotion")["containers"]}
    for ax, s in zip(axs[1:], d["lobe_sets"]):
        cap = caps[s["served"][len(s["served"]) // 2]]
        draw_set(ax, s["alpha_deg"], s["band_mm"], s["n_lobes"], ro, cap)
        ax.add_patch(Circle((0, 0), d["posts"]["plate_r"], fill=False, lw=0.6, color=GREY))
        ax.set_title(f"Set {s['set']}: {s['n_lobes']} lobes", fontsize=9)
        ax.text(0, -60, f"{s['lobe_h']} mm tall\n{cap:g} mm cap", ha="center", va="top", fontsize=8,
                color=INK2, linespacing=1.2)
        ax.set_xlim(-53, 53)
        ax.set_ylim(-80, 53)
    for ax in axs:
        ax.set_aspect("equal")
        ax.set_axis_off()
    save(fig, os.path.join(FIG, "representation.pdf"))


# ----------------------------------------------------------------------------------------- 3 design space gallery
def fig_gallery():
    sys.path.insert(0, os.path.join(KIT, "design_tool"))
    import study_search as ss
    prof = ss.profile()
    sc = ss.Scorer(prof)
    rng = np.random.default_rng(7)
    picks = []
    while len(picks) < 12:
        ro, runs = ss.random_design(rng, sc.nc)
        srv = sc.score(ro, runs)
        if srv > 0:
            picks.append((ro, runs, srv))
    picks.sort(key=lambda p: -p[2])   # most caps first
    fig, axs = figure((6.5, 5.2), ncols=4, nrows=3)
    for ax, (ro, runs, srv) in zip(axs.ravel(), picks):
        i, j, n = runs[0]
        band = (sc.caps[i]["cap_d_mm"] - od.CAP_TOL, sc.caps[j]["cap_d_mm"] + od.CAP_TOL)
        draw_set(ax, sc.adeg, band, n, ro, sc.caps[i]["cap_d_mm"], pivots=False)
        ax.set_xlim(-46, 46)
        ax.set_ylim(-46, 46)
        ax.set_aspect("equal")
        ax.set_axis_off()
        ax.set_title(f"serves {srv} cap{'s' if srv > 1 else ''}", fontsize=9, pad=1)
        ax.text(0, -49, f"$r_o$ {ro:g} mm, {len(runs)} set{'s' if len(runs) > 1 else ''}", ha="center", va="top",
                fontsize=8, color=INK2)
        ax.set_ylim(-58, 46)
    save(fig, os.path.join(FIG, "gallery.pdf"))


# ----------------------------------------------------------------------------------------- 4 forward model checks
def fig_model_checks():
    fit = od.contact_fit()
    pts = od.contact_data()
    fea = np.array([p[3] for p in pts])
    law = np.array([od.k_contact(fit, a, ro) * od.r_eff(R, math.radians(a), ro) for a, R, ro, _ in pts])
    alpha = np.array([p[0] for p in pts])
    fig, axs = figure((6.5, 2.5), ncols=2)
    ax = axs[0]
    lo, hi = 0, max(fea.max(), law.max()) * 1.05
    ax.plot([lo, hi], [lo, hi], color=BLACK, lw=0.8)
    ax.fill_between([lo, hi], [lo * 0.95, hi * 0.95], [lo * 1.05, hi * 1.05], color=GREY, alpha=0.15, lw=0)
    for lab, m, c in (("lotion ($\\alpha \\approx 7^\\circ$)", alpha < 10, BLUE), ("dry and others", alpha >= 10, GREY)):
        ax.plot(law[m], fea[m], "o", ms=2.5, color=c, alpha=0.75, label=lab)
    ax.set_xlabel("contact law $k\\,R_{\\mathrm{eff}}$ (N/mm)")
    ax.set_ylabel("FEA first yield $f$ (N/mm)")
    ax.set_title(f"{fit['n']} FEA runs, rms error {100 * fit['rms']:.1f} %; band $\\pm$5 %", fontsize=8)
    ax.legend(loc="upper left")
    # lock rule: FEA outcomes in (tan alpha, mu)
    ax = axs[1]
    rows = []
    tw = os.path.join(KIT, "sim", "twist_grip")
    for fn in ("cam_fea_results.json", "cam_fea_design_results.json", "cam_fea_design_v2_results.json"):
        res = json.load(open(os.path.join(tw, fn)))
        for c in res["cases"]:
            ta = c.get("tan_alpha") or math.tan(math.radians(c["alpha_deg"]))
            rows.append((ta, c["mu"], c["outcome"]))
    for fn in glob.glob(os.path.join(KIT, "design_tool", "out", "*", "fea_check.json")):
        for c in json.load(open(fn))["cases"]:
            rows.append((math.tan(math.radians(c["alpha"])), c["mu"], c["outcome"]))
    rows = sorted(set((round(a, 4), round(m, 3), o) for a, m, o in rows))
    x = np.linspace(0, 0.62, 10)
    ax.fill_between(x, x, 0.6, color=TINT, lw=0, zorder=0)
    ax.text(0.03, 0.47, "locks", fontsize=8.5, color=BLUE, weight="bold")
    ax.text(0.45, 0.06, "slips", fontsize=8.5, color=GREY, weight="bold")
    ax.plot(x, x, color=BLACK, lw=0.8, ls="--", label="$\\tan\\alpha = \\mu$")
    for o, mk, c in (("lock", "o", BLUE), ("slip", "x", GREY)):
        sel = [(a, m) for a, m, oo in rows if oo == o]
        if sel:
            ax.plot(*zip(*sel), mk, color=c, ms=5, mew=1.2, label=f"FEA: {o}", ls="none")
    ax.set_xlabel("$\\tan\\alpha$ of the lobe")
    ax.set_ylabel("friction $\\mu$")
    ax.set_title("lock rule: locks if $\\tan\\alpha \\leq \\mu$", fontsize=8)
    ax.set_xlim(0, 0.62)
    ax.set_ylim(0, 0.55)
    ax.legend(loc="center right", bbox_to_anchor=(1.0, 0.4))
    save(fig, os.path.join(FIG, "model_checks.pdf"))
    return fit


# ----------------------------------------------------------------------------------------- 5 objective/constraints
def fig_constraints():
    d = json.load(open(os.path.join(H16, "design.json")))
    prof = od.default_profile("lotion")
    caps = sorted(prof["containers"], key=lambda c: (c["cap_d_mm"], c["id"]))
    tan_a = d["tan_alpha"]
    od.set_ro(d["ro_mm"])
    f_y = od.contact_limit(math.degrees(math.atan(tan_a)), d["ro_mm"])
    set_of = {i: s for s in d["lobe_sets"] for i in s["members"]}
    fig, ax = figure("full")
    xs = np.arange(len(caps))
    for k, c in enumerate(caps):
        lim = min(16.0, c["cap_h_mm"] - 1.0)
        ax.plot([k - 0.35, k + 0.35], [lim, lim], color=BLACK, lw=1.4)
        T = od.SF_TORQUE * c["torque_Nm"]
        if c["id"] in set_of:
            s = set_of[c["id"]]
            need = T * 1000 / (s["n_lobes"] * c["cap_d_mm"] / 2 * tan_a) / f_y(c["cap_d_mm"] / 2) + od.LEAD_IN
            ax.bar(k, need, width=0.5, color=BLUE)
            ax.plot([k - 0.3, k + 0.3], [s["lobe_h"]] * 2, color=LIGHT, lw=2.2)
        else:
            need = T * 1000 / (6 * c["cap_d_mm"] / 2 * tan_a) / f_y(c["cap_d_mm"] / 2) + od.LEAD_IN
            ax.bar(k, need, width=0.5, color=GREY, alpha=0.6)
    ax.set_xticks(xs, [f"{c['id']}\n{c['cap_d_mm']:g} mm" for c in caps], fontsize=8)
    ax.set_ylabel("lobe body height (mm)")
    ax.set_ylim(0, 18.5)
    ax.set_yticks([0, 4, 8, 12, 16])
    ax.grid(axis="x", visible=False)
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=BLUE, label="needed, served cap (its set's lobe count)"),
                       Patch(color=GREY, alpha=0.6, label="cap in no set (height it would need with 6 lobes)"),
                       Line2D([], [], color=LIGHT, lw=2.2, label="body built"),
                       Line2D([], [], color=BLACK, lw=1.4, label="limit: cap height $-$ 1 mm, at most 16 mm")],
              loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, fontsize=8, handlelength=1.4)
    save(fig, os.path.join(FIG, "constraints.pdf"))


# ----------------------------------------------------------------------------------------- 6 convergence
def fig_convergence():
    r = json.load(open(os.path.join(STUDY, "random_baseline.json")))
    ab = json.load(open(os.path.join(STUDY, "ablations.json")))["rows"]
    full = next(x for x in ab if x["variant"] == "full search")
    fig, ax = figure("full")
    b = np.array(r["budgets"])
    ax.fill_between(b, r["min"], r["max"], color=GREY, alpha=0.12, lw=0, step="post", label="random: min to max")
    ax.fill_between(b, r["p25"], r["p75"], color=GREY, alpha=0.3, lw=0, step="post", label="random: 25th-75th pct.")
    ax.step(b, r["median"], where="post", color=GREY, lw=1.6, label=f"random sampling, median of {r['seeds']} seeds")
    rules = next(x for x in ab if x["variant"].startswith("sizing rules"))
    ax.axhline(len(rules["served"]), color=GREY, ls=":", lw=1.2, label="sizing rules (greedy)")
    ax.plot([full["candidates"]], [full["served_full_law"]], "o", color=BLUE, ms=6,
            label=f"exhaustive search ({full['candidates']} candidates)")
    ax.set_xscale("log")
    ax.set_xlabel("designs evaluated (contact law)")
    ax.set_ylabel("caps served with lotion (of 11)")
    ax.set_ylim(0, 9.6)
    ax.set_yticks(range(0, 9))
    ax.legend(loc="upper left", ncol=2, fontsize=8, handlelength=1.6, columnspacing=1.2)
    save(fig, os.path.join(FIG, "convergence.pdf"))
    return r


# ----------------------------------------------------------------------------------------- 7 comparison
def comparison_values():
    """Caps served with lotion and FEA runs spent, read from the result files (derived_numbers.py writes
    derived_numbers.json; the FEA run counts are the rows of the search logs)."""
    import csv
    c = json.load(open(os.path.join(STUDY, "derived_numbers.json")))["comparison"]
    tw = os.path.join(os.path.dirname(STUDY), "..", "sim", "twist_grip")
    runs = {k: sum(1 for _ in csv.DictReader(open(os.path.join(tw, f))))
            for k, f in (("BO on FEA", "cam_bo_lotion_evals.csv"), ("LLM on FEA", "cam_llm_lotion_evals.csv"),
                         ("GP screen", "cam_lotion_sets_evals.csv"))}
    return c, runs


def fig_comparison():
    rnd = json.load(open(os.path.join(STUDY, "random_baseline.json")))
    c, runs = comparison_values()
    rows = [  # (label, caps served with lotion, FEA runs spent searching, kind)
        ("MMC Bottle\nOpener\n(published)", c["MMC opener"], 0, "sota"),
        ("rubber-pad\ngripper", c["rubber pad"], 0, "base"),
        ("sizing rules", c["sizing rules"], 0, "base"),
        (f"random\nsampling\n({rnd["budget"]})", float(np.median(rnd["final"])), 0, "base"),
        ("BO\non FEA\n(buildable)", c["BO on FEA"], runs["BO on FEA"], "base"),
        ("LLM loop\non FEA\n(buildable)", c["LLM on FEA"], runs["LLM on FEA"], "base"),
        ("GP screen\n+ FEA\n(S6 ring)", c["GP screen"], runs["GP screen"], "ours2"),
        ("exhaustive\nsearch on\ncontact law", c["ours: exhaustive"], 0, "ours"),
    ]
    col = dict(sota=BLACK, base=GREY, ours=BLUE, ours2=LIGHT)
    fig, ax = figure((6.5, 3.0))
    y = np.arange(len(rows))[::-1]
    ax.barh(y, [r[1] for r in rows], color=[col[r[3]] for r in rows], height=0.62)
    for yy, r in zip(y, rows):
        lab = f"{r[1]:g}"
        if r[0].startswith("random") and max(rnd["final"]) != r[1]:
            lab += f" (max {max(rnd['final'])})"           # median of the seeds; show the best only when it differs
        if r[2]:
            lab += f",  {r[2]} FEA runs"
        ax.text(r[1] + 0.1, yy, lab, va="center", fontsize=9, weight="bold" if r[3] == "ours" else "normal")
    ax.set_yticks(y, [r[0].replace("\n", " ") for r in rows], fontsize=9)
    ax.tick_params(axis="y", length=0)
    ax.get_yticklabels()[-1].set_weight("bold")
    ax.set_xlabel("caps served with lotion (of 11)")
    ax.set_xlim(0, 11)
    ax.grid(axis="y", visible=False)
    save(fig, os.path.join(FIG, "comparison.pdf"))


# ----------------------------------------------------------------------------------------- 8 FEA check of designed rings
def fig_fea_check():
    fig, ax = figure((3.15, 2.9))
    for name, lab, c, mk in (("search_lotion_h16", "lotion ring (ours, 16 mm)", BLUE, "o"),
                             ("search_dry", "dry ring, $r_o$ 37", GREY, "s"),
                             ("dry_ro28", "dry ring, $r_o$ 28", GREY, "^")):
        cs = json.load(open(os.path.join(KIT, "design_tool", "out", name, "fea_check.json")))["cases"]
        ax.plot([2 * k["R"] for k in cs], [k["yield_over_design"] for k in cs], mk, color=c,
                ms=5 if c == BLUE else 4, label=lab, mfc=c if c == BLUE else "none", mew=0.9, zorder=3)
    ax.axhline(1.0, color=BLACK, ls="--", lw=0.8)
    ax.text(14.5, 1.02, "design torque (1.5 x opening)", fontsize=8)
    ax.set_xlabel("cap diameter (mm)")
    ax.set_ylabel("FEA first yield / design torque")
    ax.set_ylim(0.95, 1.72)
    ax.set_yticks([1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6])
    ax.legend(loc="upper right", fontsize=8, handletextpad=0.3)
    save(fig, os.path.join(FIG, "fea_check.pdf"))


# ----------------------------------------------------------------------------------------- 9 sensitivity
SHORT = {  # sensitivity rows, shortened so they print at 8 pt
    "lotion friction 0.12": "friction 0.12", "lotion friction 0.13": "friction 0.13",
    "lotion friction 0.20": "friction 0.20", "opening torque +20 %": "torque +20 %",
    "opening torque -20 %": "torque \u221220 %", "high torque estimate (per cap)": "high torque",
    "PLA strength -20 %": "PLA \u221220 %", "PLA strength -10 %": "PLA \u221210 %",
    "lobe body -0.3 mm (print)": "body \u22120.3 mm", "lobe body +0.3 mm (print)": "body +0.3 mm",
}


def _law_label(case):
    """'law at its worst residual (-9.3 %)' -> 'law -9.3 %' (the value comes from study_search.py)."""
    return "law " + case.split("(")[1].rstrip(")").replace("-", "\u2212")


def short(case):
    return _law_label(case) if case.startswith("law at its worst residual") else SHORT.get(case, case)

def fig_sensitivity():
    s = json.load(open(os.path.join(STUDY, "sensitivity_h16.json")))["rows"]
    fig, ax = figure((3.15, 2.9))
    y = np.arange(len(s))[::-1]
    for yy, r in zip(y, s):
        if r["locks"]:
            ax.plot([r["min_margin"], r["max_margin"]], [yy, yy], color=BLUE if r["case"] == "nominal" else GREY,
                    lw=4, solid_capstyle="butt")
        else:
            ax.text(1.06, yy, "slips: no grip", va="center", fontsize=8, color=INK2, style="italic")
    ax.axvspan(0, 1.0, color="#F1F3F4", lw=0, zorder=0)
    ax.text(0.5, y[0] + 0.9, "yields", ha="center", va="center", fontsize=8, color=GREY)
    ax.axvline(1.0, color=BLACK, ls="--", lw=0.8)
    ax.axvline(1.5, color=BLACK, ls=":", lw=0.8)
    ax.set_ylim(y[-1] - 0.7, y[0] + 1.5)
    ax.set_yticks(y, [short(r["case"]) for r in s], fontsize=8)
    ax.set_xlabel("first-yield torque / opening torque")
    ax.set_xlim(0, 2.55)
    ax.set_xticks([0, 0.5, 1, 1.5, 2, 2.5])
    ax.grid(axis="y", visible=False)
    save(fig, os.path.join(FIG, "sensitivity.pdf"))


# ----------------------------------------------------------------------------------------- 10 friction-robust rings
def fig_friction_robust():
    rows = sorted((json.load(open(f)) for f in glob.glob(os.path.join(STUDY, "robust_mu_*.json"))),
                  key=lambda r: r["mu_min"])
    fig, ax = figure((3.15, 2.4))
    x = [r["mu_min"] for r in rows]
    y = [r["n_served"] for r in rows]
    ax.plot(x, y, "o-", color=GREY, ms=5)
    for r in rows:
        if abs(r["mu_min"] - 0.125) < 1e-9:
            ax.plot(r["mu_min"], r["n_served"], "o", color=BLUE, ms=7, zorder=3)
            ax.annotate("our ring", (r["mu_min"], r["n_served"]), xytext=(0.128, 3.2), fontsize=8, color=BLUE,
                        arrowprops=dict(arrowstyle="-", color=BLUE, lw=0.6))
    ax.axvspan(0.10, 0.22, color=GREY, alpha=0.12, lw=0)
    ax.text(0.103, 10.3, "literature range", fontsize=8, color=GREY)
    ax.set_xlabel("lowest friction the ring must grip at")
    ax.set_ylabel("caps served (of 11)")
    ax.set_ylim(0, 11.5)
    ax.set_xlim(0.07, 0.19)
    save(fig, os.path.join(FIG, "friction_robust.pdf"))


if __name__ == "__main__":
    os.makedirs(FIG, exist_ok=True)
    what = sys.argv[1:] or ["pipeline", "representation", "gallery", "model_checks", "constraints", "convergence",
                            "comparison", "fea_check", "sensitivity", "friction_robust"]
    for w in what:
        globals()["fig_" + w]()
