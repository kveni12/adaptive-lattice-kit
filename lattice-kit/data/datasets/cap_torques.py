"""Planning opening torques of the caps in data/containers.csv, from the closures dataset.

Method (closures_README.md, "Recommended planning removal torque vs cap diameter"):
  application range by cap size = the SPI/PBI table rows of the Plastic Bottle Corporation guide in closures.csv;
  mid removal  = 0.50 x application midpoint;  high removal = 0.60 x application high;
  each table value is rounded to 0.01 N m and only the README table's sizes are used (13, 15, 18, 20, 22, 24, 28,
  33, 38 mm); a cap whose diameter is not one of them is interpolated linearly between the two nearest sizes.
  Note: the PBC table also has a 30 mm row. Using it would give C09 1.02 / 1.56 N m instead of 1.01 / 1.53 and
  C10 a high value of 1.65 instead of 1.64 (1-2 %, inside the +-20 % torque case of the sensitivity study).

    python3 data/datasets/cap_torques.py            # check containers.csv against the method (exit 1 on mismatch)
    python3 data/datasets/cap_torques.py --write    # write torque_est_nm / torque_est_high_nm into containers.csv
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTAINERS = os.path.join(HERE, "..", "containers.csv")
README_SIZES = (13, 15, 18, 20, 22, 24, 28, 33, 38)   # sizes of the planning table in closures_README.md


def table():
    """{diameter_mm: (application low, application high)} in N m, from the PBC (SPI/PBI) rows."""
    t = {}
    for r in csv.DictReader(open(os.path.join(HERE, "closures.csv"), encoding="utf-8")):
        if r["quantity"] == "application_torque" and r["source_title"].startswith("Plastic Bottle Corporation"):
            t[float(r["closure_size_mm"])] = (float(r["value_low"]), float(r["value_high"]))
    return {k: v for k, v in sorted(t.items()) if k in README_SIZES}


def planning(d, t=None):
    """(mid, high) planning removal torque at cap diameter d, N m, rounded to 0.01 as in containers.csv."""
    t = t or table()
    # the README's planning table, rounded to 0.01 N m, is what the caps were interpolated from
    mid = {k: round(0.5 * (lo + hi) / 2 + 1e-9, 2) for k, (lo, hi) in t.items()}
    high = {k: round(0.6 * hi + 1e-9, 2) for k, (lo, hi) in t.items()}
    ks = list(t)
    if d <= ks[0]:
        a = b = ks[0]
    elif d >= ks[-1]:
        a = b = ks[-1]
    else:
        a = max(k for k in ks if k <= d)
        b = min(k for k in ks if k >= d)

    def lerp(v):
        return v[a] if a == b else v[a] + (v[b] - v[a]) * (d - a) / (b - a)
    return round(lerp(mid) + 1e-9, 2), round(lerp(high) + 1e-9, 2)


if __name__ == "__main__":
    t = table()
    rows = list(csv.DictReader(open(CONTAINERS, encoding="utf-8")))
    bad = 0
    for r in rows:
        if not r["torque_est_nm"]:
            continue
        mid, high = planning(float(r["cap_d_mm"]), t)
        ok = abs(mid - float(r["torque_est_nm"])) < 0.006 and abs(high - float(r["torque_est_high_nm"])) < 0.006
        bad += not ok
        print(f"{r['id']}  d {r['cap_d_mm']:>4} mm  mid {mid:.2f} (file {r['torque_est_nm']})  "
              f"high {high:.2f} (file {r['torque_est_high_nm']})  {'OK' if ok else 'MISMATCH'}")
        if "--write" in sys.argv:
            r["torque_est_nm"], r["torque_est_high_nm"] = f"{mid:.2f}", f"{high:.2f}"
    if "--write" in sys.argv:
        with open(CONTAINERS, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    print(f"{bad} mismatches")
    sys.exit(1 if bad and "--write" not in sys.argv else 0)
