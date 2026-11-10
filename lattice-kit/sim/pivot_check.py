"""Which jaw the handle pivots on, from the shared jaw geometry. No print, no CadQuery.

cap_path() is the same function cad/strap_clamp.plan() uses. A push of the grip
toward +Y is a counter-clockwise moment. A jaw contact can be the pivot only if
that rotation lifts the other flank off the cap. The strap tightens when the
loop gets longer as the handle turns about that pivot.

Writes ../data/pivot_check.csv. Plain Python 3.
Run: python3 sim/pivot_check.py
"""
import csv
import os

from clamp_geometry import CHECK_CAPS, cap_path, separates

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "pivot_check.csv")


def main():
    rows = []
    for d in CHECK_CAPS:
        _length, wrap, rates, centre, plus, minus = cap_path(d)
        rate_plus, rate_minus = rates
        plus_ok = separates(plus, minus, centre) and not separates(plus, plus, centre)
        minus_ok = separates(minus, plus, centre)
        if plus_ok and not minus_ok:
            pivot = "+Y"
        elif minus_ok and not plus_ok:
            pivot = "-Y"
        else:
            pivot = "ambiguous"
        rows.append({
            "cap_d_mm": d,
            "wrap_deg": round(wrap, 1),
            "pivot": pivot,
            "plus_y_mm_per_rad": round(rate_plus, 2),
            "minus_y_mm_per_rad": round(rate_minus, 2),
            "strap_tightens": "yes" if rate_plus > 0 else "no",
            "minus_y_loosens": "yes" if rate_minus < 0 else "no",
        })
    if any(r["pivot"] != "+Y" or r["strap_tightens"] != "yes" for r in rows):
        raise SystemExit("the shared jaw geometry no longer self-tightens on the +Y contact")

    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    print("Push the grip toward +Y. A contact is the pivot only if that turn lifts the other flank off.")
    print(f"{'d':>4} {'wrap':>6} {'pivot':>6} {'+Y mm/rad':>10} {'-Y mm/rad':>10}  tightens  -Y loosens")
    for r in rows:
        print(f"{r['cap_d_mm']:4} {r['wrap_deg']:6.1f} {r['pivot']:>6} {r['plus_y_mm_per_rad']:10.2f} "
              f"{r['minus_y_mm_per_rad']:10.2f}  {r['strap_tightens']:>8}  {r['minus_y_loosens']:>9}")
    print("\nWrap angles and take-up come from sim/clamp_geometry.py, which cad/strap_clamp.plan() also calls.")
    print("Geometry says the loaded pivot is the +Y jaw on every cap from 15 to 35 mm, and that pivot tightens the strap.")
    print("The -Y jaw is not a possible pivot for this push. If a printed handle pivoted there, the strap was routed on the wrong face.")


if __name__ == "__main__":
    main()
