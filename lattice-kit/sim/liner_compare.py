"""Lattice liner vs a solid TPU sleeve vs no liner, on the same strap.

Slip torque at a given strap tension depends on friction, wrap and the radius
the tension acts at. The lattice and a solid sleeve of the same wall use the
same material against the cap, so they transmit the same torque.

Wind-up is not reported. The unit-cell sweep's G_tz is in-plane theta-z shear.
Handle wind-up is through-thickness shear, and that modulus was not computed.

mu values are the proxies in sim/clamp_calcs.py. Nothing here was measured.

Writes ../data/liner_compare.csv. Plain Python 3.
Run: python3 sim/liner_compare.py
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clamp_calcs import LINER, MU, SIGMA_ALLOW, STRAP_T, STRAP_W, t1_for  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(DATA, "liner_compare.csv")


def slip_nm(t1_n, d_mm, mu, liner_mm):
    """Torque at slip for a fixed tight-side tension. No extra safety factor.

    t1_for returns SF * tau / r * k / (k - 1), so tau = t1 * r * (k - 1) / k / SF
    is recovered by calling t1_for at sf=1 and inverting is unnecessary: slip at
    tension t1_n equals the torque whose unsfactored tight-side tension is t1_n.
    """
    # Solve tau from t1 = tau / r * k / (k - 1) by using sf=1 and tau=1 as a scale.
    per_nm = t1_for(1.0, d_mm, mu, strap_t=STRAP_T, liner=liner_mm, sf=1.0)
    return t1_n / per_nm


def main():
    t1_max = SIGMA_ALLOW * STRAP_W * STRAP_T
    builds = [("lattice", LINER), ("solid_tpu", LINER), ("no_liner", 0.0)]
    caps = [15, 20, 24, 35]
    rows = []
    for name, liner in builds:
        for d in caps:
            for tag, mu in MU.items():
                if tag == "wetlow":
                    continue
                rows.append({
                    "build": name,
                    "cap_d_mm": d,
                    "mu_case": tag,
                    "mu": mu,
                    "liner_mm": liner,
                    "T1_at_5MPa_N": round(t1_max, 1),
                    "slip_torque_nm": round(slip_nm(t1_max, d, mu, liner), 3),
                    "windup": "not computed; G_tz is the wrong modulus",
                })

    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    print(f"Strap limited to {t1_max:.0f} N ({STRAP_W:g} x {STRAP_T:g} mm at {SIGMA_ALLOW:g} MPa).")
    print(f"{'build':<12} {'d':>4} {'case':<5} {'slip Nm':>8}")
    for r in rows:
        print(f"{r['build']:<12} {r['cap_d_mm']:4} {r['mu_case']:<5} {r['slip_torque_nm']:8.3f}")
    print("\nLattice and solid sleeves slip at the same torque: both are TPU against the cap, same wall.")
    print("No wind-up angle is reported. G_tz from the unit-cell sweep is in-plane shear,")
    print("and handle wind-up needs the through-thickness modulus, which that sweep did not compute.")


if __name__ == "__main__":
    main()
