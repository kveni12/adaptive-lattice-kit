"""Friction test -> designer input. Reads data/tests/t8_friction.csv (data/FRICTION_TEST.md), writes
data/mu_measured.json and one designer profile per material x condition in design_tool/profiles/.

mu = peak_N / (load_g * 9.81e-3). Per material and condition the designer gets the LOWEST per-cap mean mu
(design for the most slippery cap the person owns); the spread is reported alongside.
Plain Python 3. Run: python3 design_tool/fit_mu.py
"""
import csv
import json
import os
import statistics
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
SHEET = os.path.join(ROOT, "data", "tests", "t8_friction.csv")


def main():
    rows = [r for r in csv.DictReader(open(SHEET)) if r.get("peak_N")]
    if not rows:
        print(f"no measurements yet in {os.path.relpath(SHEET, ROOT)}; see data/FRICTION_TEST.md")
        return
    per_cap = defaultdict(list)
    for r in rows:
        mu = float(r["peak_N"]) / (float(r["load_g"]) * 9.81e-3)
        per_cap[(r["material"], r["condition"], r["container_id"])].append(mu)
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
        print(f"{key:20} mu_design {s['mu_design']:.3f} (worst {s['worst_cap']}), range {s['mu_range']}")


if __name__ == "__main__":
    main()
