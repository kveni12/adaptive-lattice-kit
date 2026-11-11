"""Side-by-side test: strap clamp + liner vs cam ring (data/SIDE_BY_SIDE_TEST.md).

Reads data/tests/t9_compare.csv, prints a per-device, per-condition summary and the verdict, and writes
data/compare_results.json. Plain Python 3. Run: python3 sim/compare_tests.py
"""
import csv
import json
import os
import statistics
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
SHEET = os.path.join(ROOT, "data", "tests", "t9_compare.csv")
PALM_N = 22.2
DEVICES = ("strap", "cam")
CONDS = ("dry", "lotion")


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 2) if xs else None


def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def summarize(rows):
    by = defaultdict(list)
    for r in rows:
        by[(r["device"], r["condition"])].append(r)
    out = {}
    for dev in DEVICES:
        for cond in CONDS:
            rs = by.get((dev, cond), [])
            if not rs:
                continue
            pairs = defaultdict(list)
            for r in rs:
                pairs[r["container_id"]].append(r)
            opened_all = sorted(c for c, v in pairs.items() if all(x["opened"] == "yes" for x in v))
            pushes = [num(r["peak_N"]) for r in rs if r["opened"] == "yes"]
            over = sum(1 for p in pushes if p is not None and p > PALM_N)
            dents = sorted({r["container_id"] for r in rs if r.get("cap_marks") == "dent"})
            out[f"{dev}_{cond}"] = dict(
                containers=len(pairs), opened_every_rep=len(opened_all), failed=sorted(set(pairs) - set(opened_all)),
                median_push_N=med(pushes), pushes_over_palm=over, slips=sum(r["slipped"] == "yes" for r in rs),
                median_fit_s=med([num(r["fit_s"]) for r in rs]), median_remove_s=med([num(r["remove_s"]) for r in rs]),
                dented=dents, median_ease=med([num(r["ease_1to5"]) for r in rs]),
                passes=(len(opened_all) == len(pairs) and over == 0 and not dents))
    return out


def verdict(s):
    lot = {d: s.get(f"{d}_lotion", {}).get("passes", False) for d in DEVICES}
    dry = {d: s.get(f"{d}_dry", {}).get("passes", False) for d in DEVICES}
    if lot["strap"] != lot["cam"]:
        w = "strap" if lot["strap"] else "cam"
        return w, "rule 2: only this device passes lotion"
    cands = [d for d in DEVICES if dry[d]]
    if not cands:
        return None, "neither device passes dry: no winner; see failed containers"
    if len(cands) == 1:
        return cands[0], "rule 3: lotion tied, only this device passes dry"
    fit = {d: s[f"{d}_dry"]["median_fit_s"] for d in cands}
    w = min(cands, key=lambda d: fit[d] if fit[d] is not None else 1e9)
    return w, f"rule 3: lotion tied ({'both pass' if lot['strap'] else 'both fail'}), lower median fit time dry " \
              f"({fit['strap']} s strap vs {fit['cam']} s cam)"


def main():
    rows = [r for r in csv.DictReader(open(SHEET)) if r.get("device")]
    if not rows:
        print(f"no rows yet in {os.path.relpath(SHEET, ROOT)}; see data/SIDE_BY_SIDE_TEST.md")
        return
    s = summarize(rows)
    print(f"{'device/cond':14} {'opened':>7} {'push med':>8} {'>22.2N':>6} {'slips':>5} {'fit s':>6} "
          f"{'remove s':>8} {'dents':>5} {'ease':>4} {'pass':>5}")
    for k, v in s.items():
        print(f"{k:14} {v['opened_every_rep']:>3}/{v['containers']:<3} {str(v['median_push_N']):>8} "
              f"{v['pushes_over_palm']:>6} {v['slips']:>5} {str(v['median_fit_s']):>6} {str(v['median_remove_s']):>8} "
              f"{len(v['dented']):>5} {str(v['median_ease']):>4} {str(v['passes']):>5}"
              + (f"   failed: {', '.join(v['failed'])}" if v["failed"] else ""))
    w, why = verdict(s)
    print(f"\nverdict: {w or 'none'} ({why})")
    json.dump(dict(summary=s, winner=w, reason=why), open(os.path.join(ROOT, "data", "compare_results.json"), "w"),
              indent=1)


if __name__ == "__main__":
    main()
