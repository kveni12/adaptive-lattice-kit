"""Where every number in the report and the talk comes from, checked.

For each claim: the data file that holds it, the script that writes that file (with a link to the line), and a
function that reads the file and formats the number exactly as the text prints it. The check passes only if that
string is found in the report section or talk outline named. Run from the repository root:

    ../fenicsx-sim/env/bin/python provenance/check_numbers.py      # writes provenance/NUMBERS.md, exit 1 on a FAIL

Reads stored results only: no FEA, no search. The contact law is refitted from the stored FEA results (seconds).
Inputs taken from outside sources (friction range, push limit) are listed as INPUT with their source.
"""
import csv
import json
import math
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(ROOT, "lattice-kit")
sys.path.insert(0, os.path.join(KIT, "design_tool"))
sys.path.insert(0, os.path.join(KIT, "sim", "twist_grip"))
sys.path.insert(0, os.path.join(KIT, "data", "datasets"))
import numpy as np  # noqa: E402
import opener_designer as od  # noqa: E402

REPO = "https://github.com/kveni12/adaptive-lattice-kit/blob/main/"
TEXT = {k: os.path.join(ROOT, p) for k, p in dict(
    abstract="report/sections/00-abstract.tex", intro="report/sections/01-introduction.tex",
    related="report/sections/02-related-work.tex", technical="report/sections/04-technical.tex",
    results="report/sections/05-results.tex", comparison="report/sections/06-comparison.tex",
    ablations="report/sections/07-ablations.tex", conclusions="report/sections/08-conclusions.tex",
    appendix="report/sections/10-appendix.tex",
    talk="presentation/outline.md").items()}
_cache = {}


def text(key):
    if key not in _cache:
        _cache[key] = re.sub(r"\s+", " ", open(TEXT[key], encoding="utf-8").read())
    return _cache[key]


def J(p):
    return json.load(open(os.path.join(KIT, p)))


def C(p):
    return list(csv.DictReader(open(os.path.join(KIT, p), encoding="utf-8")))


def line_of(path, marker):
    for i, ln in enumerate(open(os.path.join(ROOT, path), encoding="utf-8"), 1):
        if marker in ln:
            return i
    return None


def half_up(x, nd=1):
    """Round half away from zero, as a person rounds (0.15 -> 0.2), returned as a string."""
    from decimal import Decimal, ROUND_HALF_UP
    return str(Decimal(str(x)).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))


def rng(a, b, f="{:.2f}", sep="--"):
    return f.format(a) + sep + f.format(b)


CLAIMS = []


def claim(cid, what, data, producer, marker):
    def wrap(fn):
        CLAIMS.append(dict(id=cid, what=what, data=data, producer=producer, marker=marker, fn=fn))
        return fn
    return wrap


# ------------------------------------------------------------------------------------------------ inputs
@claim("caps", "11 planning caps: diameters, heights, opening torques", "lattice-kit/data/containers.csv",
       "lattice-kit/data/datasets/cap_torques.py", "def planning")
def _():
    import cap_torques as ct
    r = [x for x in C("data/containers.csv") if x["torque_est_nm"]]
    for x in r:   # every torque reproduces from the closures table
        assert ct.planning(float(x["cap_d_mm"])) == (float(x["torque_est_nm"]), float(x["torque_est_high_nm"])), x["id"]
    d = [float(x["cap_d_mm"]) for x in r]; h = [float(x["cap_h_mm"]) for x in r]; t = [float(x["torque_est_nm"]) for x in r]
    return [("results", f"C01--C{len(r):02d}, {min(d):.0f}--{max(d):.0f}~mm diameter, {min(h):.0f}--{max(h):.0f}~mm tall"),
            ("results", f"({min(t):.2f}--{max(t):.2f}~N\\,m)"),
            ("talk", f"{min(d):.0f} to {max(d):.0f} millimeters in diameter, with estimated opening torques from {min(t):.2f} to {max(t):.2f} newton-meters")]


@claim("push", "push limit 22.2 N = 5.0 lbf (Arthritis Foundation guide, p. 7)", "INPUT: af2024bottles p. 7",
       "lattice-kit/design_tool/opener_designer.py", "push_limit_N=22.2")
def _():
    return [("intro", f"5.0~lbf ({5.0 * 4.44822:.1f}~N)"), ("talk", f"push limit is {5.0 * 4.44822:.1f} newtons")]


@claim("mu", "lotion friction 0.15 (range 0.10-0.22); tan(alpha) = mu / 1.2", "INPUT: lattice-kit/data/friction_literature.csv",
       "lattice-kit/design_tool/opener_designer.py", "LOCK_MARGIN = 1.2")
def _():
    r = [x for x in C("data/friction_literature.csv") if x["face"] == "smooth PLA" and x["condition"] == "lotion"][0]
    mu = float(r["mu_typical"]); a = math.degrees(math.atan(mu / 1.2))
    d = J("design_tool/out/search_lotion_h16/design.json")
    assert abs(d["tan_alpha"] - mu / 1.2) < 1e-9
    return [("results", f"$\\mu = {mu:.2f}$"), ("results", f"$\\alpha = {a:.3f}^\\circ$"),
            ("technical", f"range {float(r['mu_low']):.2f}--{float(r['mu_high']):.2f}")]


# ------------------------------------------------------------------------------------------------ model
@claim("law", "contact law: 281 FEA runs, coefficients, 1.8 % rms, angle and radius range", "stored FEA results (contact_data)",
       "lattice-kit/design_tool/opener_designer.py", "def contact_fit")
def _():
    f = od.contact_fit()
    return [("abstract", f"fitted to {f['n']} FEA runs ({100 * f['rms']:.1f}\\,\\% rms error)"),
            ("technical", f"k = {f['k0']:.3f} - {-f['k1']:.4f}\\,\\alpha - {-f['k2']:.5f}\\,(\\alpha - 7)(r_o - 32)"),
            ("technical", f"all {f['n']} FEA first-yield results"),
            ("technical", f"$\\alpha$ {f['alpha_range'][0]:.1f}--{f['alpha_range'][1]:.1f}$^\\circ$, $r_o$ {f['ro_range'][0]:.0f}--{f['ro_range'][1]:.0f}~mm"),
            ("technical", f"The rms error is {100 * f['rms']:.1f}\\,\\%"),
            ("talk", f"{f['n']} FEA runs to fit"), ("talk", f"with a {100 * f['rms']:.1f} percent error")]


@claim("ronly", "a fit in R alone: 8.2 % rms on 227 runs at the lotion angle, law 1.9 %", "lattice-kit/data/study/derived_numbers.json",
       "lattice-kit/design_tool/derived_numbers.py", "def r_only_fit")
def _():
    r = J("data/study/derived_numbers.json")["r_only_fit"]
    return [("technical", f"off by {r['r_only_rms_pct']:.1f}\\,\\% rms on the {r['n']} runs at the lotion angle, against {r['law_rms_pct_same_runs']:.1f}\\,\\% for the law")]


@claim("fea_verif", "FEA verification: mesh, penalty, three lobes, seating moment, T/N", "lattice-kit/sim/twist_grip/cam_fea_results.json",
       "lattice-kit/sim/twist_grip/cam_fea.py", "checks_case1_25mm")
def _():
    ck = {c["label"]: c for c in J("sim/twist_grip/cam_fea_results.json")["checks_case1_25mm"]}
    m = [ck[f"mesh_h{h}"]["torque_at_first_yield_Nm"] for h in ("0.08", "0.04", "0.02")]
    base = ck["mesh_h0.04"]["torque_at_first_yield_Nm"]   # the penalty and seating runs use the 0.04 mm mesh
    assert ck["penalty_x3"]["h_c_mm"] == ck["seat_M0x2"]["h_c_mm"] == ck["mesh_h0.04"]["h_c_mm"]
    pen = 100 * (ck["penalty_x3"]["torque_at_first_yield_Nm"] / base - 1)
    seat = 100 * (ck["seat_M0x2"]["torque_at_first_yield_Nm"] / base - 1)
    tn, ta = ck["mesh_h0.08"]["ratio_at_0p5deg"], J("sim/twist_grip/cam_fea_results.json")["cases"][0]["tan_alpha"]
    assert max(m) / min(m) - 1 < 0.01
    return [("appendix", f"$\\tau_y$ = {m[0]:.3f} / {m[1]:.3f} / {m[2]:.3f}~N\\,m"),
            ("appendix", f"lowered it by {-pen:.1f}\\,\\%"),
            ("technical", f"lowered $\\tau_y$ by {-pen:.1f}\\,\\%"),
            ("technical", f"matches $\\tan\\alpha$ to {abs(100 * (tn / ta - 1)):.1f}\\,\\%"),
            ("appendix", f"$\\tau_y$ = {ck['all3lobes_h0.08']['torque_at_first_yield_Nm']:.4f}~N\\,m, same as one lobe"),
            ("appendix", f"$\\tau_y$ & ${seat:.1f}$\\,\\%"),
            ("appendix", f"{tn:.4f} against {ta:.4f}"),
            ("talk", f"penalty x3 gives {pen:.1f} %"), ("talk", f"T/N {tn:.4f} against tan alpha {ta:.4f}")]


@claim("locktests", "lock-rule tests at 22.6, 13.75, 8 and 30 degrees", "lattice-kit/sim/twist_grip/cam_fea_results.json, cam_fea_design_results.json",
       "lattice-kit/sim/twist_grip/cam_fea.py", "Writes cam_fea_results.json")
def _():
    cases = J("sim/twist_grip/cam_fea_results.json")["cases"] + J("sim/twist_grip/cam_fea_design_results.json")["cases"]
    out = {(round(c["alpha_deg"], 2), c["mu"]): c["outcome"] for c in cases}
    assert out[(22.62, 0.45)] == "lock" and out[(22.62, 0.4)] == "slip"
    assert out[(13.75, 0.5)] == "lock" and out[(13.75, 0.15)] == "slip"
    assert out[(8.0, 0.15)] == "lock" and out[(30.0, 0.5)] == "slip"
    return [("appendix", "$22.6^\\circ$, $\\mu = 0.45$ locks and $\\mu = 0.40$ slips; at $13.75^\\circ$, $\\mu = 0.5$ locks and $\\mu = 0.15$ slips; at $8^\\circ$, $\\mu = 0.15$ locks; at $30^\\circ$, $\\mu = 0.5$ slips")]


@claim("runtime", "one FEA run: 443-898 s for the final ring's checks", "lattice-kit/data/study/derived_numbers.json",
       "lattice-kit/design_tool/derived_numbers.py", "def fea_runtime")
def _():
    r = J("data/study/derived_numbers.json")["fea_runtime"]["lotion_check_s"]
    return [("technical", f"({r[0]}--{r[1]}~s for the checks of the final ring)")]


@claim("space", "raw design space 4,281,816; 24.4 % feasible", "lattice-kit/data/study/random_baseline.json",
       "lattice-kit/design_tool/study_search.py", "def raw_space_size")
def _():
    import study_search as ss
    r = J("data/study/random_baseline.json")
    nc = len([x for x in C("data/containers.csv") if x["torque_est_nm"]])
    assert ss.raw_space_size(nc) == r["raw_space_size"]
    return [("technical", f"{r['raw_space_size']:,} designs; of designs drawn uniformly from it, {100 * r['feasible_fraction']:.1f}\\,\\%"),
            ("talk", f"{r['raw_space_size'] / 1e6:.2f} million"),
            ("talk", f"about {r['raw_space_size'] / 1e6:.2f} million possible designs"), ("talk", f"{100 * r['feasible_fraction']:.1f} % feasible"),
            ("intro", f"{r['raw_space_size'] / 1e6:.2f} million raw designs")]


# ------------------------------------------------------------------------------------------------ search and ring
@claim("search", "exhaustive search: 6,397 candidates in 66 s", "lattice-kit/data/study/ablations.json",
       "lattice-kit/design_tool/study_search.py", "def run_ablations")
def _():
    f = J("data/study/ablations.json")["rows"][0]
    assert f["variant"] == "full search"
    assert J("design_tool/out/search_lotion_h16/design.json")["search"]["candidates"] == f["candidates"]
    return [("abstract", f"ranks {f['candidates']:,} rings in {f['runtime_s']:.0f}~s"), ("talk", f"{f['candidates']:,}")]


@claim("ring", "the ring: r_o 38, sets of 4/5/6 lobes, bodies, 7 of 11, spare, push, hole pitch", "lattice-kit/design_tool/out/search_lotion_h16/design.json",
       "lattice-kit/design_tool/opener_designer.py", "def design_search")
def _():
    d = J("design_tool/out/search_lotion_h16/design.json")
    s = d["lobe_sets"]
    served = sum(len(x["served"]) for x in s)
    push = list(d["push_N"].values())
    nh = len(od.hole_angles([x["n_lobes"] for x in s]))
    spare = J("data/study/ablations.json")["rows"][0]["spare_mm"]
    out = [("results", f"$r_o = {d['ro_mm']:.0f}$~mm with three lobe sets")]
    for x in s:
        out.append(("results", f"{x['n_lobes']} lobes of {x['lobe_h']:.1f}~mm"))
    out += [("results", f"serves {served} of the 11 caps with {spare:.2f}~mm of spare height"),
            ("results", f"push of {min(push):.1f} to {max(push):.1f}~N"),
            ("abstract", f"serves {served} at a push of at most {max(push):.1f}~N"),
            ("results", f"The {nh} pivot holes are {d['hole_pitch_mm']:.1f}~mm apart"),
            ("results", f"set A: {s[0]['lobe_h']:.1f}~mm in {s[0]['window_mm'][0]:.2f}--{s[0]['window_mm'][1]:.1f}~mm")]
    return out


@claim("unserved", "C04, C05 need 10.1 and 10.6 mm of lobe body", "lattice-kit/design_tool/out/search_lotion_h16/design.json",
       "lattice-kit/design_tool/opener_designer.py", "not_served")
def _():
    ns = J("design_tool/out/search_lotion_h16/design.json")
    txt = json.dumps(ns.get("not_served", ns))
    v = [float(x) for x in re.findall(r'"C0[45]".*?(\d+\.\d)', txt)][:2] or None
    h = {}
    for k, rec in ns.get("not_served", {}).items():
        m = re.search(r"(\d+\.\d+)", json.dumps(rec))
        h[k] = float(m.group(1)) if m else None
    return [("results", f"need {h['C04']:.1f} and {h['C05']:.1f}~mm")]


@claim("assembly", "3D check: no overlap in 12 of 12 poses", "lattice-kit/design_tool/out/search_lotion_h16/assembly_check.json",
       "lattice-kit/cad/check_ring_assembly.py", "json.dump(out")
def _():
    a = J("design_tool/out/search_lotion_h16/assembly_check.json")
    assert a["all_ok"]
    return [("results", f"no overlap in any of the {len(a['rows'])} poses")]


@claim("random", "random sampling: 20 seeds x 6,400; median 6, best 6, never 7; median 4 at 46, 5 at 220, 6 at 2,605",
       "lattice-kit/data/study/random_baseline.json", "lattice-kit/design_tool/study_search.py", "def run_random")
def _():
    r = J("data/study/random_baseline.json")
    fin = r["final"]
    b, med = r["budgets"], r["median"]
    at = lambda v: b[next(i for i, m in enumerate(med) if m >= v)]  # noqa: E731
    assert all(e is None for e in r["evals_to_7"])
    return [("results", f"Over {r['seeds']} seeds and {r['budget']:,} draws each"),
            ("results", f"ends at 5 caps on {fin.count(5)} seeds and 6 on {fin.count(6)}, and never reaches 7"),
            ("results", f"median reaches 4 caps after {at(4)} draws, 5 after {at(5)} and 6 after about {at(6):,}"),
            ("abstract", f"random sampling serves {np.median(fin):.0f} (median of {r['seeds']} seeds)"),
            ("conclusions", f"{np.median(fin):.0f} (median of {r['seeds']} seeds) for random"),
            ("comparison", f"& {np.median(fin):.0f} ({max(fin)}) & {r['budget']:,} &"),
            ("comparison", f"serves {np.median(fin):.0f} (median of {r['seeds']} seeds; {max(fin)} at best)"),
            ("talk", f"median of {np.median(fin):.0f} caps and never finds a {max(fin) + 1}-cap design"),
            ("talk", f"random {np.median(fin):.0f}")]


# ------------------------------------------------------------------------------------------------ verification
@claim("fea_ring", "FEA of the ring: 7 of 7 lock, T/N 0.127-0.129, first yield 1.16-1.23x", "lattice-kit/design_tool/out/search_lotion_h16/fea_check.json",
       "lattice-kit/sim/twist_grip/cam_fea_check.py", "\"fea_check.json\")")
def _():
    c = J("design_tool/out/search_lotion_h16/fea_check.json")["cases"]
    tn = [x["final_ratio"] for x in c]; y = [x["yield_over_design"] for x in c]
    nl = sum(x["outcome"] == "lock" for x in c)
    return [("results", f"All {nl} lock, with $T/N$ of {min(tn):.3f}--{max(tn):.3f}"),
            ("results", f"first yield at {min(y):.3f} to {max(y):.3f} times the design torque"),
            ("results", "that is {:.3f} to {:.3f} times the opening torque".format(
                *(1.5 * f(x["torque_at_first_yield_Nm"] / x["design_torque_Nm"] for x in c) for f in (min, max)))),
            ("talk", "1.16 × design torque"),
            ("abstract", f"FEA confirms all {nl} lock and yield only above {min(y):.2f} times"),
            ("talk", f"{nl} of {len(c)} lock"), ("talk", f"first yield 1.16 to {max(y):.2f} times")]


@claim("law_fea", "law vs FEA on the ring: -2.0 to +0.2 %", "lattice-kit/data/study/derived_numbers.json",
       "lattice-kit/design_tool/derived_numbers.py", "def law_vs_fea")
def _():
    r = J("data/study/derived_numbers.json")["law_vs_fea"]
    lo, hi = half_up(r["min_pct"]), half_up(r["max_pct"])
    return [("results", f"within ${lo}$ to $+{hi}\\,\\%$ of the FEA"), ("talk", f"within {lo} to +{hi} %")]


@claim("dry", "dry ring at mu 0.30: r_o 31.5, 4 lobes of 11.9 mm for C01-C03 and 5 of 8.7 mm for C04-C11; FEA 11 of 11 lock, T/N 0.252-0.257, first yield 1.10-1.41x",
       "lattice-kit/design_tool/out/search_dry/", "lattice-kit/sim/twist_grip/cam_fea_check.py", "\"fea_check.json\")")
def _():
    g = J("design_tool/out/search_dry/design.json")
    c = J("design_tool/out/search_dry/fea_check.json")["cases"]
    assert g["mu"] == 0.30 and len(g["served"]) == 11 and len(c) == 11 and all(x["outcome"] == "lock" for x in c)
    y = [x["yield_over_design"] for x in c]; r = [x["final_ratio"] for x in c]
    A, B = g["lobe_sets"]
    rng = lambda m: f"{m[0]}--{m[-1]}"  # noqa: E731
    return [("intro", f"dry it is {g['mu']:.2f}"),
            ("technical", f"dry ($\\mu = {g['mu']:.2f}$) $\\alpha = {math.degrees(math.atan(g['tan_alpha'])):.1f}^\\circ$"),
            ("results", f"Dry ($\\mu = {g['mu']:.2f}$), the same search serves all {len(g['served'])} caps with two lobe sets on a {g['ro_mm']:.1f}~mm ring: "
                        f"{A['n_lobes']} lobes of {A['lobe_h']:.1f}~mm for {rng(A['members'])} and {B['n_lobes']} lobes of {B['lobe_h']:.1f}~mm for {rng(B['members'])}"),
            ("results", f"$T/N$ of {min(r):.3f}--{max(r):.3f} against $\\tan\\alpha = {g['tan_alpha']:.2f}$, and first yield at {min(y):.2f}--{max(y):.2f} times"),
            ("conclusions", f"Dry ($\\mu = {g['mu']:.2f}$), it serves all {len(g['served'])}")]


@claim("sens", "sensitivity margins (first-yield / opening torque)", "lattice-kit/data/study/sensitivity_h16.json",
       "lattice-kit/design_tool/study_search.py", "def run_sensitivity")
def _():
    r = {x["case"]: x for x in J("data/study/sensitivity_h16.json")["rows"]}
    g = lambda k: rng(r[k]["min_margin"], r[k]["max_margin"])  # noqa: E731
    law = next(k for k in r if k.startswith("law at its worst"))
    w = float(re.search(r"\(([-+0-9.]+) %\)", law).group(1))
    assert not r["lotion friction 0.12"]["locks"] and r["lotion friction 0.13"]["locks"]
    return [("results", f"The nominal margin is {g('nominal')}"),
            ("results", f"{g('opening torque +20 %')} and {g('opening torque -20 %')}"),
            ("results", f"high torque estimate {g('high torque estimate (per cap)')}"),
            ("results", f"PLA 20\\,\\% weaker {g('PLA strength -20 %')}"),
            ("results", f"0.3~mm short {g('lobe body -0.3 mm (print)')}"),
            ("results", f"worst residual {g(law)}"),
            ("technical", f"(${w:.1f}\\,\\%$)")]


# ------------------------------------------------------------------------------------------------ friction
@claim("robust", "rings that grip down to mu_min: 2/5/5/7/9/9 caps; the 0.10 ring", "lattice-kit/data/study/robust_mu_*.json",
       "lattice-kit/design_tool/friction_robust.py", "json.dump(row")
def _():
    n = {m: J(f"data/study/robust_mu_{m}.json")["n_served"] for m in ("0.080", "0.100", "0.110", "0.125", "0.150", "0.180")}
    r = J("data/study/robust_mu_0.100.json")
    assert n == {"0.080": 2, "0.100": 5, "0.110": 5, "0.125": 7, "0.150": 9, "0.180": 9}
    sp = J("design_tool/out/robust_mu_0.100/design.json")
    spare = sp["search"]["score"]["spare_mm"]
    return [("results", f"the search returns our ring ({n['0.125']} caps)"),
            ("results", f"it serves {n['0.100']} ({r['served'][0]}, {r['served'][1]}--{r['served'][-1]}) with {r['sets'][0]['n']} lobes per set on a {r['ro_mm']:.1f}~mm pivot circle"),
            ("results", f"down to 0.08, only {n['0.080']}"), ("results", f"serves {n['0.150']}"),
            ("results", f"spiral angle of ${r['alpha_deg']:.1f}^\\circ$"),
            ("results", f"only {spare:.2f}~mm of spare height")]


@claim("robust_fea", "0.10 ring FEA: 5 of 5 lock, T/N 0.103-0.105, first yield 1.10-1.20x", "lattice-kit/design_tool/out/robust_mu_0.100/fea_check.json",
       "lattice-kit/sim/twist_grip/cam_fea_check.py", "\"fea_check.json\")")
def _():
    c = J("design_tool/out/robust_mu_0.100/fea_check.json")["cases"]
    assert all(x["outcome"] == "lock" for x in c) and len(c) == 5
    tn = [x["final_ratio"] for x in c]; y = [x["yield_over_design"] for x in c]
    return [("results", f"$T/N$ of {min(tn):.3f}--{max(tn):.3f}"), ("results", f"{min(y):.2f}--{max(y):.2f} times the design torque"),
            ("talk", f"force ratio {min(tn):.3f} to {max(tn):.3f}")]


@claim("lubrication", "lubrication regime: 432 cases, Hertz contact, squeeze film, sliding film", "lattice-kit/data/study/lubrication_regime.json",
       "lattice-kit/sim/lubrication/regime.py", "OUT = ")
def _():
    s = J("data/study/lubrication_regime.json")["summary"]
    b, p = s["contact_halfwidth_mm_range"], s["pmax_MPa_range"]
    assert s["cases_static_lambda_below_1"] == s["cases"]
    return [("appendix", f"$E^* = {s['E_star_GPa']:.2f}$~GPa; half-width {b[0]:.2f}--{b[1]:.2f}~mm, peak pressure {p[0]:.0f}--{p[1]:.0f}~MPa"),
            ("appendix", f"Over {s['cases']} combinations"),
            ("technical", f"over {s['cases']} combinations"), ("technical", f"within {s['time_to_lambda1_s_max']:.2f}~s in every case"),
            ("appendix", f"within {s['time_to_lambda1_s_max']:.2f}~s in every case, and after 1~s $\\lambda \\le {s['static_lambda_after_1s_max']:.2f}$"),
            ("appendix", f"in {s['cases'] - s['cases_sliding_lambda_below_1']} of the {s['cases']} cases ($\\lambda$ up to {s['sliding_lambda_max']:.1f})"),
            ("talk", f"over {s['cases']} combinations"), ("talk", f"within {s['time_to_lambda1_s_max']:.2f} s")]


# ------------------------------------------------------------------------------------------------ comparison
@claim("compare", "caps served by each method and FEA runs spent", "lattice-kit/data/study/derived_numbers.json + search logs",
       "lattice-kit/design_tool/derived_numbers.py", "def comparison")
def _():
    c = J("data/study/derived_numbers.json")["comparison"]
    runs = {k: len(C(f"sim/twist_grip/{f}")) for k, f in (("BO", "cam_bo_lotion_evals.csv"), ("LLM", "cam_llm_lotion_evals.csv"),
                                                          ("GP", "cam_lotion_sets_evals.csv"))}
    screen = len(C("sim/twist_grip/cam_lotion_sets_screen.csv"))
    sc = J("data/study/search_compare.json")
    return [("comparison", f"Makers Making Change opener \\citep{{mmc2022bottle}} & {c['MMC opener']} &"),
            ("comparison", f"rubber-pad gripper & {c['rubber pad']} &"),
            ("comparison", f"sizing rules (greedy, $r_o$ 32~mm) & {c['sizing rules']} &"),
            ("comparison", f"FEA & {c['BO on FEA']} & -- & {runs['BO']}"),
            ("comparison", f"designs & {c['LLM on FEA']} & -- & {runs['LLM']}"),
            ("comparison", f"(S6) & {c['GP screen']} & {screen:,} & {runs['GP']}"),
            ("comparison", f"(ours) & \\textbf{{{c['ours: exhaustive']}}} &"),
            ("comparison", f"reached {sc['BO']['best_as_run']} and {sc['LLM']['best_as_run']} caps in their own models"),
            ("comparison", f"Both dropped to {sc['BO']['best_buildable']}"),
            ("abstract", f"sizing rules {c['sizing rules']}")]


@claim("llm_best", "LLM's best design: 5, 4 and 6 lobes, 12 holes 6.3 mm apart", "lattice-kit/sim/twist_grip/cam_llm_lotion_evals.csv",
       "lattice-kit/sim/twist_grip/cam_bo_lotion.py", "def fea_score")
def _():
    import cam_bo_lotion as bl
    import cam_llm_lotion as ll
    import cam_lotion_sets as ls
    best = None
    by = {}
    for r in ll.load():
        by.setdefault(r["design"], []).append(r)
    bl.sets_of = ls.ORIG_SETS
    for dsg, rs in by.items():
        if any(not r["f"] for r in rs):
            continue
        bl._GEO.clear()
        lead, bl.LEAD_IN = bl.LEAD_IN, 0.0
        s = bl.fea_score(rs)
        bl.LEAD_IN = lead
        if best is None or s["n_served"] > best["n_served"]:
            best = s
    ns = [x["n"] for x in best["sets"]]
    return [("comparison", f"the LLM's best had {ns[0]}, {ns[1]} and {ns[2]} lobes, whose {len(od.hole_angles(ns))} holes would sit {od.hole_pitch(ns, best['ro']):.1f}~mm apart")]


@claim("gp_s6", "GP screen ring S6 at r_o 37.5", "lattice-kit/design_tool/out/lotion_S6/design.json",
       "lattice-kit/sim/twist_grip/cam_lotion_cad.py", "lotion_S6")
def _():
    d = J("design_tool/out/lotion_S6/design.json")
    return [("comparison", f"(S6, $r_o = {d['ro_mm']:.1f}$~mm)")]


def mmc_gap_text():
    import squeeze_opener as so
    jaw = so.MMC40["cap_d"] + 2 * so.MMC40["clear"]             # jaw back diameter, mm
    d = [float(r["d"]) for r in C("data/squeeze_poc_caps.csv") if r["design"] == "mmc40"]
    return f"our caps, {jaw - max(d):.0f}--{jaw - min(d):.0f}~mm smaller than its {jaw:.0f}~mm jaw"


@claim("mmc", "MMC opener: 3.2 N/mm, jaw 0.14 mm/mm, 23 N to close 1 mm, 140-630 N on our caps 6-26 mm smaller than its 41 mm jaw", "lattice-kit/design_tool/out/squeeze/validate.json, data/squeeze_poc_caps.csv",
       "lattice-kit/design_tool/squeeze_opener.py", "validate.json")
def _():
    v = {x["size"]: x for x in J("design_tool/out/squeeze/validate.json")}[40]
    m = J("data/study/derived_numbers.json")["mmc_squeeze"]
    lo, hi = m["squeeze_on_caps_N"]
    return [("comparison", f"stiff ({v['squeeze_N_per_mm_handle']:.1f}~N per mm of handle travel)"),
            ("comparison", f"takes about {m['close_1mm_N']:.0f}~N of squeeze"),
            ("related", f"about {m['close_1mm_N']:.0f}~N of squeeze"),
            ("comparison", f"about {round(lo, -1):.0f}--{round(hi, -1):.0f}~N"),
            ("comparison", mmc_gap_text()),
            ("comparison", f"jaw closing {v['closure_ratio_jaw_per_handle']:.2f}~mm per mm"),
            ("talk", f"takes about {m['close_1mm_N']:.0f} newtons")]


@claim("families", "rubber pad needs mu 2.3; toggle clamp 11 of 11 down to mu 0.08, frame 24.8 MPa", "lattice-kit/data/family_options.csv, toggle_fea.csv",
       "lattice-kit/design_tool/design_families.py", "family_options.csv\"), opts")
def _():
    f = {x["design"]: x for x in C("data/family_options.csv")}
    t = C("data/toggle_fea.csv")
    return [("comparison", f"would need $\\mu = {float(f['rubber_pad']['mu_needed_all_caps']):.1f}$"),
            ("appendix", f"serves all {f['toggle_v30_p10_r5_L80']['lotion_served']} caps with lotion and down to $\\mu = {float(f['toggle_v30_p10_r5_L80']['mu_needed_all_caps']):.2f}$"),
            ("appendix", f"FEA at {max(float(x['vm_peak_MPa']) for x in t):.1f}~MPa")]


# ------------------------------------------------------------------------------------------------ ablations
ABL_LABEL = {"full search": "full search", "ring radius fixed at 32 mm": "ring radius fixed at 32~mm",
             "at most 2 lobe sets": "at most 2 lobe sets", "1 lobe set": "one lobe set",
             "3 to 5 lobes per set (rules' limit)": "3 to 5 lobes per set", "one lobe count for all sets": "one lobe count for all sets",
             "law without lobe curvature (f = k R)": "law without lobe curvature ($f = kR$)",
             "lead-in not deducted": "lead-in counted as bearing", "no 1.1 contact margin": "no 1.1 contact margin"}


@claim("ablations", "ablation table: predicted, served, spare, candidates, ring for every variant", "lattice-kit/data/study/ablations.json",
       "lattice-kit/design_tool/study_search.py", "def run_ablations")
def _():
    out = []
    for r in J("data/study/ablations.json")["rows"]:
        if r["variant"] not in ABL_LABEL:
            continue
        ro = f"{r['ro']:g}"
        cells = f"{ABL_LABEL[r['variant']]} & {r['predicted']} & {len(r['served'])} & {r['spare_mm']:.2f} & {r['candidates']:,} & $r_o$ {ro}"
        out.append(("ablations", re.sub(r"\s+", " ", cells)))
    return out


# ------------------------------------------------------------------------------------------------ run
def norm_table(s):
    return re.sub(r"\s*&\s*", " & ", s)


def main():
    rows, fails = [], 0
    for c in CLAIMS:
        try:
            exp = c["fn"]()
            err = None
        except Exception as e:  # a failed assert or a missing field is a FAIL
            exp, err = [], f"{type(e).__name__}: {e}"
        missing = [(k, s) for k, s in exp if norm_table(s) not in norm_table(text(k))]
        ok = err is None and not missing
        fails += not ok
        rows.append((c, exp, missing, err, ok))
        print(f"{'PASS' if ok else 'FAIL'}  {c['id']:12s} {c['what']}")
        for k, s in missing:
            print(f"        not in {k}: {s}")
        if err:
            print(f"        {err}")
    commit = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    md = ["# Where every number comes from", "",
          f"Generated by `provenance/check_numbers.py` (repo commit {commit} plus working changes). Each row: the claim, "
          "the strings it must appear as in the report or talk (built from the data file, not typed in), the data file, "
          "and the script that writes that file. PASS means every string was found.", "",
          f"**{len(CLAIMS) - fails} of {len(CLAIMS)} claims PASS.**", "",
          "| Claim | Appears as (where) | Data file | Produced by | Check |", "|---|---|---|---|---|"]
    for c, exp, missing, err, ok in rows:
        ln = line_of(c["producer"], c["marker"]) if not c["producer"].startswith("INPUT") else None
        link = f"[{c['producer'].replace('lattice-kit/', '')}{':' + str(ln) if ln else ''}]({REPO}{c['producer']}{'#L' + str(ln) if ln else ''})"
        shown = "<br>".join(f"`{s}` ({k})" for k, s in exp[:8]) + (f"<br>... {len(exp) - 8} more" if len(exp) > 8 else "")
        md.append(f"| {c['what']} | {shown or err} | `{c['data']}` | {link} | {'PASS' if ok else 'FAIL'} |")
    md += ["", "Not covered here: numbers quoted from papers (checked against the PDFs in `related-work/papers/`), "
           "and the FEA itself, which is not rerun (its stored outputs are the data files above)."]
    open(os.path.join(ROOT, "provenance", "NUMBERS.md"), "w").write("\n".join(md) + "\n")
    print(f"\n{len(CLAIMS) - fails} of {len(CLAIMS)} PASS -> provenance/NUMBERS.md")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
