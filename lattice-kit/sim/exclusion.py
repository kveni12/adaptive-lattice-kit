"""Exclusion curves for the strap clamp, from the capability table.

Two different questions, kept separate:

1. Bare hand, torque. Share of Silva 2012 women aged 56+ whose dominant-hand
   opening torque (mean of the five bottle models, best of two trials) is
   below the container's opening torque. Also the Nayak & Queiroga 2004
   normal distribution for healthy women 55-85 (mean 2.37 N·m, SD 0.79).

2. Kit, palm push. The handle turns that torque into a force, F = tau / 70 mm.
   The capability table has no palm-push distribution. The stand-in is the
   Nayak & Queiroga female index-pinch distribution (mean 40.39 N, 5th
   percentile 24.53 N), which is a lower bound on a palm push. Dry and lotion
   do not change F. They change whether the TPU strap can carry the tension
   before it passes 5 MPa. If it cannot, the mechanism excludes everyone,
   however strong their hand is.

Writes ../data/exclusion.csv and ../data/mu_sweep.csv. Plain Python 3.
Run: python3 sim/exclusion.py
"""
import csv
import math
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clamp_calcs import F_PALM, MU, SIGMA_ALLOW, STRAP_T, STRAP_W, calc, t1_for  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
SILVA = os.path.join(ROOT, "data", "silva-pet-torque", "opening_torque_tidy.csv")
OUT = os.path.join(DATA, "exclusion.csv")
SWEEP_OUT = os.path.join(DATA, "mu_sweep.csv")
YIELD_FROM_MM = 24.0

# Nayak & Queiroga 2004, women 55-85, as recorded in analysis/A_biomechanics_openability.md
# and analysis/opening_torque_dataset.csv (nq-women: mean 2.37, SD 0.79).
NQ_TORQUE_MEAN, NQ_TORQUE_SD = 2.37, 0.79
# Index pinch, same source: female mean 40.39 N, P5 24.53 N.
PINCH_MEAN, PINCH_P5 = 40.39, 24.53
PINCH_SD = (PINCH_MEAN - PINCH_P5) / 1.6448536269514722
HANDLE = 70  # mm, the built handle


def norm_cdf(x, mean, sd):
    return 0.5 * (1.0 + math.erf((x - mean) / (sd * math.sqrt(2.0))))


def silva_women_56():
    """One torque per woman: mean across bottle models of the best dominant-hand trial."""
    best = defaultdict(float)
    sex, age = {}, {}
    with open(SILVA, newline="") as f:
        for r in csv.DictReader(f):
            if r["dominant_hand_used"] == "no":
                continue
            key = (r["participant"], r["model"])
            best[key] = max(best[key], float(r["torque_nm"]))
            sex[r["participant"]] = r["sex"]
            age[r["participant"]] = r["age_group"]
    by_person = defaultdict(list)
    for (pid, _model), torque in best.items():
        if sex[pid] == "F" and age[pid] == "56+":
            by_person[pid].append(torque)
    return [sum(vs) / len(vs) for vs in by_person.values()]


def share_below(values, limit):
    return sum(v < limit for v in values) / len(values)


def opening_torque(row):
    """Measured opening torque when present, otherwise the planning estimate."""
    if row.get("torque_open_nm"):
        return float(row["torque_open_nm"]), "measured"
    if row.get("torque_est_nm"):
        return float(row["torque_est_nm"]), "planning"
    return None, ""


def strap_holds(tau, d_mm, mu):
    stress = t1_for(tau, d_mm, mu) / (STRAP_W * STRAP_T)
    return stress, stress <= SIGMA_ALLOW


def mu_sweep(containers):
    """Stress at each friction from 0.05 to 0.50, and the highest mu that still yields from 24 mm up."""
    rows = []
    mus = [i / 100 for i in range(5, 51, 5)]
    for mu in mus:
        for cid, d, tau in containers:
            stress, holds = strap_holds(tau, d, mu)
            rows.append({
                "mu": f"{mu:.2f}",
                "id": cid,
                "cap_d_mm": d,
                "tau_nm": tau,
                "stress_mpa": round(stress, 2),
                "holds": "yes" if holds else "no",
                "at_or_above_24mm": "yes" if d >= YIELD_FROM_MM else "no",
            })
    highest = None
    for step in range(5, 51):
        mu = step / 100
        large = [(d, tau) for _cid, d, tau in containers if d >= YIELD_FROM_MM]
        if large and all(not strap_holds(tau, d, mu)[1] for d, tau in large):
            highest = mu
    return rows, highest


def main():
    people = silva_women_56()
    if len(people) != 30:
        raise SystemExit(f"expected 30 women aged 56+, found {len(people)}")

    rows = []
    with open(os.path.join(DATA, "containers.csv"), newline="") as f:
        containers = list(csv.DictReader(f))
    sized = []
    for c in containers:
        tau, source = opening_torque(c)
        if tau is None:
            continue
        d = float(c["cap_d_mm"])
        sized.append((c["id"], d, tau))
        out = calc(tau, d)
        force = out["F_push_L70_N"]
        holds_dry = out["strap_stress_dry_mpa"] <= SIGMA_ALLOW
        holds_wet = out["strap_stress_mpa"] <= SIGMA_ALLOW
        pinch_ex = norm_cdf(force, PINCH_MEAN, PINCH_SD)
        rows.append({
            "id": c["id"],
            "cap_d_mm": d,
            "tau_nm": tau,
            "tau_source": source,
            "F_push_70mm_N": round(force, 2),
            "over_22.2N": "yes" if force > F_PALM else "no",
            "silva56_women_excluded": round(share_below(people, tau), 3),
            "nayak_women_excluded": round(norm_cdf(tau, NQ_TORQUE_MEAN, NQ_TORQUE_SD), 3),
            "kit_pinch_excluded_if_strap_holds": round(pinch_ex, 3),
            "strap_holds_dry": "yes" if holds_dry else "no",
            "strap_holds_lotion": "yes" if holds_wet else "no",
            "kit_excluded_dry": round(pinch_ex if holds_dry else 1.0, 3),
            "kit_excluded_lotion": round(pinch_ex if holds_wet else 1.0, 3),
            "n_silva": len(people),
        })

    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    sweep_rows, mu_yield = mu_sweep(sized)
    with open(SWEEP_OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sweep_rows[0]))
        w.writeheader()
        w.writerows(sweep_rows)

    print(f"Silva women 56+: n={len(people)}, "
          f"mean {sum(people)/len(people):.2f} N·m, "
          f"min {min(people):.2f}, max {max(people):.2f}")
    print(f"Pinch stand-in: mean {PINCH_MEAN} N, SD {PINCH_SD:.2f} N (from P5 {PINCH_P5} N).")
    print(f"Handle {HANDLE} mm. Palm checklist limit {F_PALM} N is not the curve.\n")
    print(f"{'id':4} {'tau':>5} {'F70':>6} {'bare Silva':>10} {'bare Nayak':>10} "
          f"{'kit dry':>8} {'kit lotion':>10}  strap lotion")
    for r in rows:
        print(f"{r['id']:4} {r['tau_nm']:5.2f} {r['F_push_70mm_N']:6.1f} "
              f"{100*r['silva56_women_excluded']:9.0f}% {100*r['nayak_women_excluded']:9.1f}% "
              f"{100*r['kit_excluded_dry']:7.1f}% {100*r['kit_excluded_lotion']:9.1f}%  "
              f"{r['strap_holds_lotion']}")
    print("\nBare-hand columns are the share who cannot produce that torque.")
    print(f"Kit columns are the share who cannot produce the handle push, or 100% if the "
          f"{STRAP_W:g} x {STRAP_T:g} mm TPU strap exceeds {SIGMA_ALLOW:g} MPa before the cap opens.")
    print(f"Lotion exclusion uses mu {MU['wet']}. The push itself does not change with friction.")
    if mu_yield is None:
        print(f"No friction from 0.05 to 0.50 makes every cap of {YIELD_FROM_MM:g} mm and up yield.")
    else:
        print(f"Every cap of {YIELD_FROM_MM:g} mm and up still yields for mu up to {mu_yield:.2f} "
              f"({SIGMA_ALLOW:g} MPa, safety factor 1.5). Above that, at least one of those caps holds.")
    print(f"Per-cap stresses are in {os.path.basename(SWEEP_OUT)}.")


if __name__ == "__main__":
    main()
