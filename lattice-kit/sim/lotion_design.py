"""Resize the strap for the lotion case (mu 0.15), which the 2.5 mm TPU strap fails.

Three changes, each recomputed with the same thick-liner capstan as clamp_calcs.py:

  current     15 x 2.5 mm printed TPU, mu 0.15
  thicker     15 mm TPU, thickness raised until every planning cap is at or under 5 MPa
  ribbed      same 2.5 mm strap, mu raised 25% (the low end of the groove recovery
              cited in FINDINGS; not a measurement of this liner)
  webbing     15 mm nylon webbing. The nylon itself is not the fuse: a 400 N
              working tension is used so the PLA anchor stays the limit.
              400 N is about a 5/8 inch webbing's break strength divided by 10.

Writes ../data/lotion_design.csv. Plain Python 3.
Run: python3 sim/lotion_design.py
"""
import csv
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clamp_calcs import F_PALM, SIGMA_ALLOW, STRAP_W, wrap  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(DATA, "lotion_design.csv")

MU_LOTION = 0.15
MU_RIB = MU_LOTION * 1.25          # +25% from a ribbed bore
WEBBING_N = 400.0                  # working tension, N
LINER = 3.0
SF = 1.5


def t1(tau, d_mm, mu, strap_t):
    phi = wrap(d_mm)
    r_cap = d_mm / 2000.0
    r = r_cap + (LINER + strap_t / 2) / 1000.0
    k = math.exp(mu * phi * r_cap / r)
    return SF * tau / r * k / (k - 1)


def load_containers():
    rows = []
    with open(os.path.join(DATA, "containers.csv"), newline="") as f:
        for c in csv.DictReader(f):
            if c["torque_est_nm"]:
                rows.append((c["id"], float(c["cap_d_mm"]), float(c["torque_est_nm"]),
                             float(c["torque_est_high_nm"])))
    return rows


def min_thickness(containers, mu):
    """Smallest 0.1 mm step that keeps mid-torque lotion stress <= 5 MPa on every cap."""
    for tenths in range(25, 81):
        strap_t = tenths / 10.0
        if all(t1(tau, d, mu, strap_t) / (STRAP_W * strap_t) <= SIGMA_ALLOW + 1e-9
               for _i, d, tau, _hi in containers):
            return strap_t
    return None


def main():
    containers = load_containers()
    thick = min_thickness(containers, MU_LOTION)
    if thick is None:
        raise SystemExit("no TPU thickness up to 8 mm passes the lotion case")

    designs = [
        ("current_tpu", 2.5, MU_LOTION, SIGMA_ALLOW * STRAP_W * 2.5),
        ("thicker_tpu", thick, MU_LOTION, SIGMA_ALLOW * STRAP_W * thick),
        ("ribbed_bore", 2.5, MU_RIB, SIGMA_ALLOW * STRAP_W * 2.5),
        ("nylon_webbing", 1.2, MU_LOTION, WEBBING_N),
    ]
    # webbing thickness is nominal; the check is tension, not TPU stress
    rows = []
    for name, strap_t, mu, limit_n in designs:
        for cid, d, tau, tau_hi in containers:
            for band, torque in (("mid", tau), ("high", tau_hi)):
                force_t = t1(torque, d, mu, strap_t if name != "nylon_webbing" else 1.2)
                stress = force_t / (STRAP_W * strap_t) if name != "nylon_webbing" else ""
                push = torque / 0.070
                if name == "nylon_webbing":
                    holds = force_t <= limit_n
                else:
                    holds = stress <= SIGMA_ALLOW
                rows.append({
                    "design": name,
                    "band": band,
                    "id": cid,
                    "cap_d_mm": d,
                    "tau_nm": torque,
                    "mu": mu,
                    "strap_t_mm": strap_t,
                    "T1_N": round(force_t, 1),
                    "stress_mpa": "" if stress == "" else round(stress, 2),
                    "limit": round(limit_n, 1) if name == "nylon_webbing" else SIGMA_ALLOW,
                    "holds": "yes" if holds else "no",
                    "F_push_70mm_N": round(push, 2),
                    "push_under_22.2N": "yes" if push <= F_PALM else "no",
                })

    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    thick_high = None
    for tenths in range(25, 121):
        strap_t = tenths / 10.0
        if all(t1(hi, d, MU_LOTION, strap_t) / (STRAP_W * strap_t) <= SIGMA_ALLOW + 1e-9
               for _i, d, _tau, hi in containers):
            thick_high = strap_t
            break
    print(f"TPU thickness that just passes every mid-torque cap at mu {MU_LOTION}: {thick:.1f} mm "
          f"(was 2.5 mm). The high band needs {thick_high:.1f} mm.")
    print(f"Ribbed bore uses mu {MU_RIB:.3f} (+25%, low end of the groove range in FINDINGS).")
    print(f"Nylon webbing is checked at {WEBBING_N:.0f} N working tension, not at 5 MPa.\n")
    print(f"{'design':<16} {'band':<5} {'pass strap':>10} {'pass push':>10} {'worst T1':>8} {'worst cap'}")
    for name, strap_t, mu, limit_n in designs:
        for band in ("mid", "high"):
            subset = [r for r in rows if r["design"] == name and r["band"] == band]
            n_hold = sum(r["holds"] == "yes" for r in subset)
            n_push = sum(r["push_under_22.2N"] == "yes" for r in subset)
            worst = max(subset, key=lambda r: r["T1_N"])
            print(f"{name:<16} {band:<5} {n_hold:>4}/{len(subset):<5} {n_push:>4}/{len(subset):<5} "
                  f"{worst['T1_N']:8.0f} {worst['id']} {worst['cap_d_mm']:.0f} mm")
    print("\nThe push at 70 mm does not depend on the strap. High-torque caps can still")
    print(f"ask for more than {F_PALM} N. The strap change only removes the lotion yield.")


if __name__ == "__main__":
    main()
