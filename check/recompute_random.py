"""Recompute the random-baseline and raw-space numbers quoted in the report and talk."""
import json, math, statistics
r = json.load(open("lattice-kit/data/study/random_baseline.json"))
f = r["final"]
print("median", statistics.median(f), "max", max(f), "5s", f.count(5), "6s", f.count(6), "any 7", any(e for e in r["evals_to_7"]))
first = lambda v: next(b for b, m in zip(r["budgets"], r["median"]) if m >= v)
print("median reaches 4/5/6 at", first(4), first(5), first(6))
print("raw", 21 * sum(math.comb(11 + k, 2 * k) * 4 ** k for k in (1, 2, 3)), r["raw_space_size"], "feasible", r["feasible_fraction"])
print("mmc gaps", 41 - 35, 41 - 15)
