"""Baselines, ablations and a sim-to-real sensitivity study for the cam-ring search, all on the FEA-fitted
line-contact law (no new FEA). Writes data/study/*.json.

    PY=../../fenicsx-sim/env/bin/python
    $PY design_tool/study_search.py random      # random sampling of the raw design space, 20 seeds (~2 min)
    $PY design_tool/study_search.py ablate      # the search with one ingredient removed at a time (~10 min)
    $PY design_tool/study_search.py sensitivity # the built 16 mm lotion ring under friction/torque/strength/print errors

Problem (lotion, 16 mm lobes): over the pivot-circle radius ro, the lobe sets (contiguous runs of the 11 caps
sorted by diameter, up to 3 sets) and the lobes per set (3-6), maximise the caps served. A design is scored by
the same rules as opener_designer.design_search: lock (alpha from mu), first contact yield by the law with the
1.1 margin at 1.5x the opening torque, lobe clearance, swing <= 130 deg, one plate pair (pivot holes >= 7.5 mm
apart), body height between the load-bearing need + 1 mm lead-in and the shortest cap - 1 mm.
"""
import copy
import csv
import itertools
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import opener_designer as od  # noqa: E402
import cam_geom as cg  # noqa: E402

OUT = os.path.join(ROOT, "data", "study")
LOBE_LIMIT = 16.0


def profile(condition="lotion", h=LOBE_LIMIT):
    p = od.default_profile(condition)
    p["max_lobe_h_mm"] = h
    p["name"] = f"study_{condition}_h{h:g}"
    return p


def caps_of(prof):
    caps = []
    for c in prof["containers"]:
        T = c.get("torque_Nm") or od.torque_from_csv(c["cap_d_mm"])
        caps.append(dict(c, torque_Nm=T, T_design=od.SF_TORQUE * T))
    caps.sort(key=lambda c: (c["cap_d_mm"], c["id"]))
    return caps


# ------------------------------------------------------------------ scorer of one raw design

class Scorer:
    """caps served by a design (ro, [(i, j, n), ...]); 0 if any constraint fails. Sub-results are cached, so a
    random search pays only for the (ro, run, n) combinations it has not seen."""

    def __init__(self, prof):
        od.H_STD = prof.get("max_lobe_h_mm", 15.0)
        self.mu = prof.get("mu") or od.MU[prof["condition"]]
        self.tan_a = self.mu / od.LOCK_MARGIN
        self.alpha = math.atan(self.tan_a)
        self.adeg = math.degrees(self.alpha)
        self.caps = caps_of(prof)
        self.nc = len(self.caps)
        self.need, self.sets = {}, {}
        self.evals = 0

    def _need(self, ro):
        if ro not in self.need:
            od.set_ro(ro)
            f_y = od.contact_limit(self.adeg, ro)
            self.need[ro] = {n: {c["id"]: c["T_design"] * 1000 / (n * c["cap_d_mm"] / 2 * self.tan_a)
                                 / f_y(c["cap_d_mm"] / 2) for c in self.caps} for n in od.N_RANGE}
        return self.need[ro]

    def set_served(self, ro, i, j, n):
        k = (ro, i, j, n)
        if k not in self.sets:
            band = (self.caps[i]["cap_d_mm"] - od.CAP_TOL, self.caps[j]["cap_d_mm"] + od.CAP_TOL)
            od.set_ro(ro)
            if od.rotation_deg(band[0] / 2, band[1] / 2, self.tan_a) > od.MAX_ROT_DEG:
                self.sets[k] = None
            elif not od.lobe_gap_ok(self.alpha, band[0] / 2, band[1] / 2, n):
                self.sets[k] = None
            else:
                srv, lo, hi = od.set_window(self.caps[i:j + 1], self._need(ro)[n])
                self.sets[k] = (len(srv), hi - lo if srv else 0.0)
        return self.sets[k]

    def score(self, ro, runs):
        self.evals += 1
        ns = [n for *_, n in runs]
        if len(set(ns)) > 1 and od.hole_pitch(ns, ro) < od.MIN_HOLE_PITCH:
            return 0
        tot = 0
        for i, j, n in runs:
            s = self.set_served(ro, i, j, n)
            if s is None:
                return 0
            tot += s[0]
        return tot


def runs_count(nc, k):
    """Ways to pick k disjoint contiguous runs of nc sorted caps; runs may touch and caps may be left out."""
    return math.comb(nc + k, 2 * k)


def raw_space_size(nc, k_max=3, n_choices=4, n_ro=len(od.RO_GRID)):
    """Number of raw designs: ro values x (k disjoint contiguous runs of nc caps) x lobe counts."""
    return n_ro * sum(runs_count(nc, k) * n_choices ** k for k in range(1, k_max + 1))


def random_design(rng, nc):
    """One design drawn uniformly from the raw space (every ro, run layout and lobe count equally likely)."""
    w = np.array([runs_count(nc, k) * len(od.N_RANGE) ** k for k in range(1, od.MAX_SETS + 1)], float)
    k = int(rng.choice(np.arange(1, od.MAX_SETS + 1), p=w / w.sum()))
    s = sorted(rng.choice(nc + k, size=2 * k, replace=False))      # 2k of nc + k slots, then shift:
    runs = [(int(s[2 * q]) - q, int(s[2 * q + 1]) - q - 1, int(rng.choice(od.N_RANGE))) for q in range(k)]
    return float(rng.choice(od.RO_GRID)), runs


def run_random(seeds=20, budget=6400):    # 6400 >= the 6397 candidates the exhaustive search ranks
    prof = profile()
    sc = Scorer(prof)
    budgets = sorted({int(b) for b in np.unique(np.round(np.logspace(0, math.log10(budget), 40)))})
    curves = []
    t = time.time()
    for s in range(seeds):
        rng = np.random.default_rng(s)
        best, curve = 0, []
        for e in range(1, budget + 1):
            best = max(best, sc.score(*random_design(rng, sc.nc)))
            curve.append(best)
        curves.append(curve)
        print(f"  seed {s:2d}: best {best} caps after {budget} designs; first 7 at "
              f"{next((i + 1 for i, v in enumerate(curve) if v >= 7), None)}", flush=True)
    C = np.array(curves)
    feasible = np.mean([sc.score(*random_design(np.random.default_rng(1000 + i), sc.nc)) > 0 for i in range(5000)])
    out = dict(problem="lotion, 16 mm lobes, 11 caps", seeds=seeds, budget=budget,
               raw_space_size=raw_space_size(sc.nc), feasible_fraction=round(float(feasible), 3),
               budgets=budgets,
               median=[float(np.median(C[:, b - 1])) for b in budgets],
               p25=[float(np.percentile(C[:, b - 1], 25)) for b in budgets],
               p75=[float(np.percentile(C[:, b - 1], 75)) for b in budgets],
               min=[int(C[:, b - 1].min()) for b in budgets], max=[int(C[:, b - 1].max()) for b in budgets],
               final=[int(c[-1]) for c in curves],
               evals_to_7=[next((i + 1 for i, v in enumerate(c) if v >= 7), None) for c in curves],
               runtime_s=round(time.time() - t, 1))
    os.makedirs(OUT, exist_ok=True)
    json.dump(out, open(os.path.join(OUT, "random_baseline.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k not in ("budgets", "median", "p25", "p75", "min", "max")}))
    return out


# ------------------------------------------------------------------ ablations

def full_law_served(d, prof):
    """Caps of design d that the full law (with the 1.1 margin and the 1 mm lead-in) says its lobe bodies carry."""
    caps = {c["id"]: c for c in caps_of(prof)}
    tan_a = d["tan_alpha"]
    adeg = math.degrees(math.atan(tan_a))
    od.set_ro(d["ro_mm"])
    f_y = od.contact_limit(adeg, d["ro_mm"])
    ok = []
    for s in d["lobe_sets"]:
        for i in s["served"]:
            c = caps[i]
            h = c["T_design"] * 1000 / (s["n_lobes"] * c["cap_d_mm"] / 2 * tan_a) / f_y(c["cap_d_mm"] / 2)
            if h + od.LEAD_IN <= s["lobe_h"] + 0.01 and s["lobe_h"] <= c["cap_h_mm"] - 1.0 + 0.01:   # bodies are stored to 0.01 mm
                ok.append(i)
    return sorted(ok)


def summarize(d, prof, label, t):
    srv = full_law_served(d, prof)
    spare = min((s["window_mm"][1] - s["window_mm"][0]) for s in d["lobe_sets"]) if "window_mm" in d["lobe_sets"][0] else None
    r = dict(variant=label, ro=d["ro_mm"], sets=len(d["lobe_sets"]), lobes=d["lobe_counts"],
             predicted=len(d["served"]), served_full_law=len(srv), served=srv,
             spare_mm=round(spare, 2) if spare is not None else None,
             candidates=d.get("search", {}).get("candidates"), runtime_s=round(time.time() - t, 1))
    print(f"  {label:42s} ro {r['ro']:4.1f}  sets {r['sets']} {r['lobes']}  predicted {r['predicted']:2d}  "
          f"full law {r['served_full_law']:2d}  spare {r['spare_mm']}  ({r['runtime_s']} s)", flush=True)
    return r


def run_ablations():
    prof = profile()
    base = dict(N_RANGE=od.N_RANGE, MAX_SETS=od.MAX_SETS, MIN_HOLE_PITCH=od.MIN_HOLE_PITCH, LEAD_IN=od.LEAD_IN,
                CONTACT_SF=od.CONTACT_SF, r_eff=od.r_eff)
    rows = []

    def reset():
        for k, v in base.items():
            setattr(od, k, v)
        od._FIT = None

    variants = [
        ("full search", {}, None),
        ("ring radius fixed at 32 mm", {}, [32.0]),
        ("at most 2 lobe sets", dict(MAX_SETS=2), None),
        ("1 lobe set", dict(MAX_SETS=1), None),
        ("3 to 5 lobes per set (rules' limit)", dict(N_RANGE=(3, 4, 5)), None),
        ("one lobe count for all sets", dict(MIN_HOLE_PITCH=1e9), None),
        ("law without lobe curvature (f = k R)", dict(r_eff=lambda R, alpha, ro=None: R), None),
        ("lead-in not deducted", dict(LEAD_IN=0.0), None),
        ("no 1.1 contact margin", dict(CONTACT_SF=1.0), None),
    ]
    for label, patch, grid in variants:
        reset()
        for k, v in patch.items():
            setattr(od, k, v)
        t = time.time()
        d = od.design_search(copy.deepcopy(prof), ro_grid=grid if grid else od.RO_GRID)
        lead = od.LEAD_IN
        reset()                                   # judge every variant's ring by the full model
        r = summarize(d, prof, label, t)
        r["lead_in_designed"] = lead
        rows.append(r)
    t = time.time()
    rows.append(summarize(od.design_rules(copy.deepcopy(prof)), prof, "sizing rules (greedy, ro 32)", t))
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(problem="lotion, 16 mm lobes, 11 caps", rows=rows), open(os.path.join(OUT, "ablations.json"), "w"),
              indent=1)
    return rows


# ------------------------------------------------------------------ sim-to-real sensitivity of the built ring

def run_sensitivity(design_dir=os.path.join(HERE, "out", "search_lotion_h16")):
    """Margin to first yield at the cap's opening torque, T_yield / T_open, for every served cap of a built ring,
    from its FEA check (fea_check.json), scaled for one error at a time. The FEA first-yield torque scales with
    the yield force per mm (PLA strength, layer bonding) and with the load-bearing height (print error on the
    lobe body). The ring slips if tan(alpha) > mu_real (lock rule, confirmed by FEA)."""
    d = json.load(open(os.path.join(design_dir, "design.json")))
    fea = {c["id"]: c for c in json.load(open(os.path.join(design_dir, "fea_check.json")))["cases"]}
    high = {r["id"]: float(r["torque_est_high_nm"]) for r in csv.DictReader(open(os.path.join(ROOT, "data", "containers.csv")))
            if r["torque_est_high_nm"]}
    tan_a = d["tan_alpha"]
    cases = [("nominal", {}),
             ("lotion friction 0.12", dict(mu=0.12)), ("lotion friction 0.13", dict(mu=0.13)),
             ("lotion friction 0.20", dict(mu=0.20)),
             ("opening torque +20 %", dict(t=1.2)), ("opening torque -20 %", dict(t=0.8)),
             ("high torque estimate (per cap)", dict(t="high")),
             ("PLA strength -20 %", dict(s=0.8)), ("PLA strength -10 %", dict(s=0.9)),
             ("lobe body -0.3 mm (print)", dict(dh=-0.3)), ("lobe body +0.3 mm (print)", dict(dh=0.3)),
             ]
    # law error: the fit's worst residual among the FEA runs at this ring's angle (0.5 deg group), from the code
    fit = od.contact_fit()
    w = fit["by_angle"][round(math.degrees(math.atan(tan_a)) * 2) / 2]["worst"]
    cases.append((f"law at its worst residual ({100 * w:+.1f} %)", dict(s=1 + w)))
    rows = []
    for label, p in cases:
        mu = p.get("mu", d["mu"])
        locks = tan_a <= mu
        per = {}
        for i, c in fea.items():
            T_open = high[i] if p.get("t") == "high" else c["T_open"] * p.get("t", 1.0)
            Ty = c["torque_at_first_yield_Nm"] * p.get("s", 1.0) * (c["W"] + p.get("dh", 0.0)) / c["W"]
            per[i] = round(Ty / T_open, 2) if locks else 0.0
        m = list(per.values())
        rows.append(dict(case=label, locks=locks, min_margin=min(m), max_margin=max(m),
                         open_without_yield=sum(v >= 1.0 for v in m), meet_design_rule=sum(v >= 1.5 for v in m),
                         per_cap=per))
        print(f"  {label:36s} locks {str(locks):5s}  margin {min(m):.2f}-{max(m):.2f}  "
              f"opens without yield {rows[-1]['open_without_yield']}/{len(m)}  >=1.5: {rows[-1]['meet_design_rule']}/{len(m)}")
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(design=os.path.relpath(design_dir, ROOT), tan_alpha=tan_a, rows=rows),
              open(os.path.join(OUT, "sensitivity_h16.json"), "w"), indent=1)
    return rows


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("random", "all"):
        run_random()
    if what in ("sensitivity", "all"):
        run_sensitivity()
    if what in ("ablate", "all"):
        run_ablations()
