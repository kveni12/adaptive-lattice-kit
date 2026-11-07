"""Hand calculations for the Adaptive Lattice Kit, one row per container.

Reads ../data/containers.csv, uses the measured opening torque where present and the
planning estimate otherwise, and writes ../data/hand_calcs.csv plus a printed table.

  bare pinch force   F_n    = tau / (mu_skin * r)          (proposal §4)
  assisted push      F_push = tau / r_w                    (proposal §4)
  no-slip pressure   p      = SF * tau / (mu * 2 pi r^2 h) (sleeve brief: T = mu p 2 pi r^2 h)
  sleeve hoop strain eps    = d / d_rest - 1

Plain Python 3, standard library only. Run: python3 sim/hand_calcs.py [--high]
"""
import csv
import math
import os
import sys

# --high: use the high planning torque (torque_est_high_nm) where nothing was measured
HIGH = "--high" in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

R_W = 0.030          # wing radius, m
MU_SKIN = 0.5        # finger-cap friction used in the proposal
MU_DRY, MU_WET = 0.5, 0.2   # sleeve-cap friction, dry and lotion-coated (brief's guess)
SF = 1.5             # slip safety factor (proposal: tau_crit >= 1.5 tau_open)
D_REST = 14.0        # sleeve rest bore, mm
F_LIMIT = 11.1       # N, accessibility threshold
MIN_REDUCTION = 0.60


def calc(tau, d_mm, h_mm):
    r = d_mm / 2000.0
    h = h_mm / 1000.0
    f_n = tau / (MU_SKIN * r)
    f_push = tau / R_W
    p = lambda mu: SF * tau / (mu * 2 * math.pi * r**2 * h)
    return {
        "F_bare_N": f_n,
        "F_push_N": f_push,
        "reduction": 1 - f_push / f_n,
        "p_dry_kPa": p(MU_DRY) / 1e3,
        "p_wet_kPa": p(MU_WET) / 1e3,
        "hoop_strain": d_mm / D_REST - 1,
        "r_w_needed_mm": 1000 * tau / F_LIMIT,
    }


def self_check():
    # proposal §4: r = 8 mm, tau = 0.30 N·m -> 75.0 N, 10.0 N, 86.7 %
    c = calc(0.30, 16.0, 15.0)
    assert abs(c["F_bare_N"] - 75.0) < 1e-6, c
    assert abs(c["F_push_N"] - 10.0) < 1e-6, c
    assert abs(c["reduction"] - 0.8667) < 1e-4, c
    print("self-check: 75.0 N bare, 10.0 N assisted, 86.7 % reduction (matches proposal)")


def main():
    self_check()
    rows = []
    with open(os.path.join(DATA, "containers.csv"), newline="") as f:
        for c in csv.DictReader(f):
            tau_txt = c["torque_open_nm"] or c["torque_est_high_nm" if HIGH else "torque_est_nm"]
            if not tau_txt:
                rows.append({"id": c["id"], "type": c["type"], "flag": "no twist closure: skipped"})
                continue
            tau = float(tau_txt)
            out = calc(tau, float(c["cap_d_mm"]), float(c["cap_h_mm"]))
            flags = []
            if out["F_push_N"] >= F_LIMIT:
                flags.append(f"push {out['F_push_N']:.1f} N >= {F_LIMIT} N")
            if out["reduction"] < MIN_REDUCTION:
                flags.append("reduction < 60 %")
            rows.append({
                "id": c["id"], "type": c["type"], "cap_d_mm": c["cap_d_mm"],
                "tau_nm": tau, "tau_source": "measured" if c["torque_open_nm"] else "estimate",
                **{k: round(v, 3) for k, v in out.items()},
                "flag": "; ".join(flags) or "ok",
            })

    fields = ["id", "type", "cap_d_mm", "tau_nm", "tau_source", "F_bare_N", "F_push_N",
              "reduction", "p_dry_kPa", "p_wet_kPa", "hoop_strain", "r_w_needed_mm", "flag"]
    with open(os.path.join(DATA, "hand_calcs_high.csv" if HIGH else "hand_calcs.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    print(f"\n{'id':4} {'d':>4} {'tau':>5} {'src':>8} {'F_bare':>7} {'F_push':>7} {'red':>5} "
          f"{'p_dry':>6} {'p_wet':>6} {'eps':>5} {'r_w?':>5}  flag")
    for r in rows:
        if "tau_nm" not in r:
            print(f"{r['id']:4} {'':>58}  {r['flag']}")
            continue
        print(f"{r['id']:4} {r['cap_d_mm']:>4} {r['tau_nm']:5.2f} {r['tau_source']:>8} "
              f"{r['F_bare_N']:7.1f} {r['F_push_N']:7.1f} {100*r['reduction']:4.0f}% "
              f"{r['p_dry_kPa']:6.0f} {r['p_wet_kPa']:6.0f} {100*r['hoop_strain']:4.0f}% "
              f"{r['r_w_needed_mm']:5.0f}  {r['flag']}")
    print(f"\nN, kPa (with SF {SF}), hoop strain from a {D_REST:.0f} mm bore; r_w? = wing radius (mm) "
          f"that keeps the push under {F_LIMIT} N.")
    print(f"With r_w = {1000*R_W:.0f} mm the push stays under {F_LIMIT} N only if tau < "
          f"{F_LIMIT*R_W:.2f} N·m.")


if __name__ == "__main__":
    main()
