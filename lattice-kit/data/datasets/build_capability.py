"""D4 capability: how much opening torque people can produce -> capability.csv.

Two sources already in the repo, merged into one long table (one row per statistic):
  1. Silva PET data (accessible-cosmetic-packaging/data/silva-pet-torque/opening_torque_tidy.csv):
     180 participants x 5 bottle models x 2 hands x 2 trials. Per participant and model we take
     the best of the two trials with the dominant hand (both hands for the 'n/a' rows), then
     summarise by age group x sex x model: n, mean, P5, P50, P95.
  2. Literature rows with side == capability in analysis/opening_torque_dataset.csv.

Plain Python 3. Run: python3 lattice-kit/data/datasets/build_capability.py
"""
import csv
import os
import statistics
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
SILVA = "data/silva-pet-torque/opening_torque_tidy.csv"
LIT = "analysis/opening_torque_dataset.csv"
OUT = os.path.join(HERE, "capability.csv")
FIELDS = ["row_id", "population", "age_group", "sex", "n", "task", "cap_mm", "statistic",
          "value_nm", "source_id", "source_file", "source_locator", "notes"]


def pct(xs, p):
    """Percentile by linear interpolation (numpy 'linear' method)."""
    xs = sorted(xs)
    k = (len(xs) - 1) * p / 100
    lo = int(k)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def silva_rows():
    best = defaultdict(float)          # (participant, model) -> best dominant-hand trial
    meta = {}
    with open(os.path.join(ROOT, SILVA), newline="") as f:
        for r in csv.DictReader(f):
            if r["dominant_hand_used"] == "no":
                continue
            key = (r["participant"], r["model"])
            best[key] = max(best[key], float(r["torque_nm"]))
            meta[r["participant"]] = (r["age_group"], r["sex"])
    groups = defaultdict(list)
    for (pid, model), v in best.items():
        age, sex = meta[pid]
        groups[(age, sex, model)].append(v)
    rows = []
    for (age, sex, model), vs in sorted(groups.items()):
        stats = {"mean": statistics.mean(vs), "P5": pct(vs, 5), "P50": pct(vs, 50), "P95": pct(vs, 95)}
        for stat, v in stats.items():
            rows.append({
                "population": "Brazilian adults (Silva 2012 PET study)", "age_group": age, "sex": sex,
                "n": len(vs), "task": f"open PET soft-drink bottle model {model}", "cap_mm": "",
                "statistic": stat, "value_nm": round(v, 3),
                "source_id": "2012-silva-openability-of-soft-drinks-pet-packagings",
                "source_file": SILVA, "source_locator": f"model {model}, dominant hand, best of 2 trials",
                "notes": "derived by build_capability.py",
            })
    return rows


def literature_rows():
    rows = []
    with open(os.path.join(ROOT, LIT), newline="") as f:
        for r in csv.DictReader(f):
            if r["side"] != "capability":
                continue
            base = {"population": r["population"], "age_group": "", "sex": r["sex"], "n": "",
                    "task": r["label"], "cap_mm": r["cap_mm"], "source_id": r["source_id"],
                    "source_file": LIT, "source_locator": f"row id {r['id']}", "notes": r["note"]}
            rows.append({**base, "statistic": r["stat"], "value_nm": float(r["value_nm"])})
            if r["low_nm"]:
                rows.append({**base, "statistic": f"{r['stat']} low", "value_nm": float(r["low_nm"])})
                rows.append({**base, "statistic": f"{r['stat']} high", "value_nm": float(r["high_nm"])})
    return rows


def main():
    rows = silva_rows() + literature_rows()
    for i, r in enumerate(rows, 1):
        r["row_id"] = f"CAP{i:03d}"
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {OUT}: {len(rows)} rows")
    print("Silva, dominant hand, P5 by age group x sex (min over models):")
    p5 = defaultdict(list)
    for r in rows:
        if r["statistic"] == "P5" and r["age_group"]:
            p5[(r["age_group"], r["sex"])].append(r["value_nm"])
    for k, v in sorted(p5.items()):
        print(f"  {k[0]:6} {k[1]}: P5 {min(v):.2f}-{max(v):.2f} N·m")


if __name__ == "__main__":
    main()
