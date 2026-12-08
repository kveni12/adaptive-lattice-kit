"""Numbers the report and talk quote that are derived from stored results rather than printed by a search or an
FEA script. Reads only files already on disk (no FEA). Writes data/study/derived_numbers.json.

  law_vs_fea      the contact law's first-yield torque against the FEA check of the lotion ring, per cap
  r_only_fit      rms error of a fit of f in R alone (the earlier rules' form) on the runs at the lotion angle
  fea_runtime     wall time of one contact-FEA run (lotion check; all stored runs)
  mmc_squeeze     squeeze to close the MMC opener's 1 mm jaw clearance; squeeze it needs on our caps
  comparison      caps served with lotion by every method in the comparison figure
"""
import csv
import glob
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import opener_designer as od  # noqa: E402

OUT = os.path.join(ROOT, "data", "study", "derived_numbers.json")
LOTION = os.path.join(HERE, "out", "search_lotion_h16")


def law_vs_fea():
    fit = od.contact_fit()
    rows = []
    for c in json.load(open(os.path.join(LOTION, "fea_check.json")))["cases"]:
        a = math.radians(c["alpha"])
        f_law = od.k_contact(fit, c["alpha"], c["ro"]) * od.r_eff(c["R"], a, c["ro"])
        T_law = f_law * c["W"] * c["n"] * c["R"] * math.tan(a) / 1000
        rows.append(dict(id=c["id"], T_fea=round(c["torque_at_first_yield_Nm"], 4), T_law=round(T_law, 4),
                         law_over_fea_pct=round(100 * (T_law / c["torque_at_first_yield_Nm"] - 1), 2)))
    e = [r["law_over_fea_pct"] for r in rows]
    return dict(n_fit=fit["n"], min_pct=min(e), max_pct=max(e), cases=rows)


def r_only_fit():
    fit = od.contact_fit()
    a0 = 7.0      # the 0.5-degree group of the lotion ring (7.13 deg)
    pts = [(R, f) for a, R, ro, f in od.contact_data() if round(a * 2) / 2 == a0]
    R = np.array([p[0] for p in pts]); f = np.array([p[1] for p in pts])
    c = np.polyfit(R, f, 1)
    rel = np.polyval(c, R) / f - 1
    law = np.array([od.k_contact(fit, a, ro) * od.r_eff(Rr, math.radians(a), ro) / ff - 1
                    for a, Rr, ro, ff in od.contact_data() if round(a * 2) / 2 == a0])
    return dict(angle_group=a0, n=len(pts), r_only_rms_pct=round(100 * float(np.sqrt(np.mean(rel ** 2))), 1),
                law_rms_pct_same_runs=round(100 * float(np.sqrt(np.mean(law ** 2))), 1))


def fea_runtime():
    lot = [c["runtime_s"] for c in json.load(open(os.path.join(LOTION, "fea_check.json")))["cases"]]
    allr = []
    for fn in glob.glob(os.path.join(HERE, "out", "*", "fea_check.json")):
        allr += [c["runtime_s"] for c in json.load(open(fn))["cases"] if c.get("runtime_s")]
    for fn in glob.glob(os.path.join(ROOT, "sim", "twist_grip", "*_evals.csv")):
        for r in csv.DictReader(open(fn)):
            if r.get("runtime_s"):
                allr.append(float(r["runtime_s"]))
    return dict(lotion_check_s=[round(min(lot)), round(max(lot))], all_stored_s=[round(min(allr)), round(max(allr))],
                n_all=len(allr))


def mmc_squeeze():
    v = {d["size"]: d for d in json.load(open(os.path.join(HERE, "out", "squeeze", "validate.json")))}[40]
    close_N = v["squeeze_N_per_mm_handle"] * 1.0 / v["closure_ratio_jaw_per_handle"]   # 1 mm of jaw travel
    sq = [float(r["squeeze_N"]) for r in csv.DictReader(open(os.path.join(ROOT, "data", "squeeze_poc_caps.csv")))
          if r["design"] == "mmc40" and r["squeeze_N"]]
    served = sum(r["served"] == "True" for r in csv.DictReader(open(os.path.join(ROOT, "data", "squeeze_poc_caps.csv")))
                 if r["design"] == "mmc40" and r["condition"] == "lotion")
    return dict(close_1mm_N=round(close_N, 1), squeeze_on_caps_N=[round(min(sq)), round(max(sq))],
                served_lotion=served)


def comparison():
    abl = {r["variant"]: r for r in json.load(open(os.path.join(ROOT, "data", "study", "ablations.json")))["rows"]}
    fam = {r["family"]: r for r in csv.DictReader(open(os.path.join(ROOT, "data", "family_options.csv")))}
    sc = json.load(open(os.path.join(ROOT, "data", "study", "search_compare.json")))
    rnd = json.load(open(os.path.join(ROOT, "data", "study", "random_baseline.json")))
    return {"MMC opener": mmc_squeeze()["served_lotion"],
            "rubber pad": int(fam["rubber_pad"]["lotion_served"]),
            "sizing rules": len(abl["sizing rules (greedy, ro 32)"]["served"]),
            "BO on FEA": sc["BO"]["best_buildable"], "LLM on FEA": sc["LLM"]["best_buildable"],
            "GP screen": sc["hybrid"]["best_buildable"],
            "ours: exhaustive": len(abl["full search"]["served"])}


if __name__ == "__main__":
    res = dict(law_vs_fea=law_vs_fea(), r_only_fit=r_only_fit(), fea_runtime=fea_runtime(),
               mmc_squeeze=mmc_squeeze(), comparison=comparison())
    json.dump(res, open(OUT, "w"), indent=1)
    for k, v in res.items():
        print(k, {kk: vv for kk, vv in v.items() if kk != "cases"} if isinstance(v, dict) else v)
