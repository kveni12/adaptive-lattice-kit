"""Friction test -> designer input. Reads data/tests/t8_friction.csv (force gauge) and data/tests/t8b_tilt.csv
(phone tilt test), both described in data/FRICTION_TEST.md, writes
data/mu_measured.json and one designer profile per material x condition in design_tool/profiles/.

mu = peak_N / (load_g * 9.81e-3) for the force gauge; mu = tan(angle_deg) for the tilt test, where each
surface counts with its smallest angle (the slipperiest try). Per material and condition the designer gets the LOWEST per-cap mean mu
(design for the most slippery cap the person owns); the spread is reported alongside.
Plain Python 3. Run: python3 design_tool/fit_mu.py
"""
import csv
import math
import json
import os
import statistics
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
SHEET = os.path.join(ROOT, "data", "tests", "t8_friction.csv")
TILT = os.path.join(ROOT, "data", "tests", "t8b_tilt.csv")
LOCK_MIN, DESIGN_MU = 0.13, 0.15   # lotion ring: lock rule 0.125, FEA force ratio 0.127-0.129 -> 0.13; 0.15 design value


def verdict(mu):
    if mu < LOCK_MIN:
        return "below 0.13: the lotion ring's lobes would slip"
    if mu < DESIGN_MU:
        return "0.13-0.15: locks with less margin than designed; rerun the designer"
    return "at least 0.15: the lotion design assumption holds"


def read(path):
    return list(csv.DictReader(open(path))) if os.path.exists(path) else []


def main():
    rows = [r for r in read(SHEET) if r.get("peak_N")]
    tilt = [r for r in read(TILT) if r.get("angle_deg")]
    if not rows and not tilt:
        print("no measurements yet in data/tests/t8_friction.csv or t8b_tilt.csv; see data/FRICTION_TEST.md")
        return
    per_cap = defaultdict(list)
    for r in rows:
        mu = float(r["peak_N"]) / (float(r["load_g"]) * 9.81e-3)
        per_cap[(r["material"], r["condition"], r["container_id"])].append(mu)
    smallest = {}
    for r in tilt:
        key = (r["material"], r["condition"], "tilt:" + r["surface"])
        mu = math.tan(math.radians(float(r["angle_deg"])))
        smallest[key] = min(mu, smallest.get(key, mu))
    for key, mu in smallest.items():
        per_cap[key].append(mu)
    out = defaultdict(dict)
    for (mat, cond, cid), v in sorted(per_cap.items()):
        out[f"{mat}_{cond}"][cid] = dict(mean=round(statistics.mean(v), 3), n=len(v),
                                        sd=round(statistics.stdev(v), 3) if len(v) > 1 else None)
    summary = {}
    for key, caps in out.items():
        worst = min(caps, key=lambda c: caps[c]["mean"])
        summary[key] = dict(mu_design=caps[worst]["mean"], worst_cap=worst,
                            mu_range=[min(c["mean"] for c in caps.values()), max(c["mean"] for c in caps.values())],
                            per_cap=caps)
    json.dump(summary, open(os.path.join(ROOT, "data", "mu_measured.json"), "w"), indent=1)
    import sys
    sys.path.insert(0, HERE)
    from opener_designer import default_profile
    os.makedirs(os.path.join(HERE, "profiles"), exist_ok=True)
    for key, s in summary.items():
        mat, cond = key.split("_", 1)
        prof = default_profile("lotion" if cond.startswith("lotion") else "dry")
        prof.update(name=f"test12_measured_{key}", mu=s["mu_design"])
        json.dump(prof, open(os.path.join(HERE, "profiles", f"test12_measured_{key}.json"), "w"), indent=1)
        line = f"{key:20} mu_design {s['mu_design']:.3f} (worst {s['worst_cap']}), range {s['mu_range']}"
        if cond.startswith("lotion") and mat == "PLA":
            line += "  -> " + verdict(s["mu_design"])
        print(line)


if __name__ == "__main__":
    main()
