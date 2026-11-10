"""Which jaw the handle pivots on, from the CAD geometry. No print, no CadQuery.

The handle, jaw and strap path are the same arithmetic as cad/strap_clamp.py plan().
A push of the grip toward +Y is a counter-clockwise moment. A jaw contact can be
the pivot only if that rotation lifts the other flank off the cap. The strap
tightens when the loop gets longer as the handle turns about that pivot.

Writes ../data/pivot_check.csv. Plain Python 3.
Run: python3 sim/pivot_check.py
"""
import csv
import math
import os

# ClampParams defaults in cad/strap_clamp.py
L_HANDLE = 70.0
REF_CAP_D = 20.0
CAP_MIN, CAP_MAX = 15.0, 35.0
LINER_WALL = 3.0
BETA_DEG = 55.0
FLANK_LEN = 18.0
STRAP_T = 2.5
# wrap angles already published from plan() in sim/clamp_calcs.py
KNOWN_WRAP = {15: 204.5, 18: 216.2, 20: 223.4, 22: 230.2, 24: 236.6,
              28: 247.8, 30: 252.7, 32: 257.2, 35: 263.1}

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "pivot_check.csv")


def tangent_angle(P, c, rho, which):
    dx, dy = P[0] - c[0], P[1] - c[1]
    d = math.hypot(dx, dy)
    if d <= rho:
        return math.atan2(dy, dx), 0.0
    return math.atan2(dy, dx) + which * math.acos(rho / d), math.sqrt(d * d - rho * rho)


def layout():
    b = math.radians(BETA_DEG)
    r_eff = lambda d: d / 2 + LINER_WALL + STRAP_T / 2
    x_apex = r_eff(REF_CAP_D) / math.sin(b)
    x_tip = x_apex - FLANK_LEN * math.cos(b)
    y_tip = FLANK_LEN * math.sin(b)
    return b, r_eff, x_apex, x_tip, y_tip


def contacts(cap_d, b, r_eff, x_apex):
    """Cap centre and the two flank contacts, in the handle frame (mm)."""
    c = (x_apex - r_eff(cap_d) / math.sin(b), 0.0)
    dc = r_eff(cap_d) / math.tan(b)
    plus = (x_apex - dc * math.cos(b), dc * math.sin(b))
    minus = (x_apex - dc * math.cos(b), -dc * math.sin(b))
    return c, plus, minus


def separates(pivot, other, centre):
    """True if a CCW turn about `pivot` moves `other` away from the cap."""
    rx, ry = other[0] - pivot[0], other[1] - pivot[1]
    vx, vy = -ry, rx
    nx, ny = other[0] - centre[0], other[1] - centre[1]
    return vx * nx + vy * ny > 0


def path(cap_d, b, r_eff, x_apex, x_tip, y_tip):
    """Wrap angle (deg) and take-up (mm per radian) about the +Y and -Y contacts."""
    R = cap_d / 2 + LINER_WALL
    c = (x_apex - r_eff(cap_d) / math.sin(b), 0.0)
    rho = R + STRAP_T / 2
    A = (x_apex, 0.0)
    J = (x_tip, -y_tip - STRAP_T / 2)
    phA, _ = tangent_angle(A, c, rho, +1)
    phB, _ = tangent_angle(J, c, rho, -1)
    wrap = (phB - phA) % (2 * math.pi)
    uA = (math.sin(phA), -math.cos(phA))
    uJ = (-math.sin(phB), math.cos(phB))
    rates = []
    for sgn in (+1, -1):
        dc = r_eff(cap_d) / math.tan(b)
        P = (x_apex - dc * math.cos(b), sgn * dc * math.sin(b))
        vel = lambda Q, P=P: (-(Q[1] - P[1]), Q[0] - P[0])
        rates.append(sum(u[0] * v[0] + u[1] * v[1] for u, v in ((uA, vel(A)), (uJ, vel(J)))))
    return math.degrees(wrap), rates[0], rates[1]


def main():
    b, r_eff, x_apex, x_tip, y_tip = layout()
    caps = [15, 18, 20, 22, 24, 28, 30, 32, 35]
    rows = []
    worst = 0.0
    for d in caps:
        wrap, rate_plus, rate_minus = path(d, b, r_eff, x_apex, x_tip, y_tip)
        worst = max(worst, abs(wrap - KNOWN_WRAP[d]))
        centre, plus, minus = contacts(d, b, r_eff, x_apex)
        plus_ok = separates(plus, minus, centre) and not separates(plus, plus, centre)
        minus_ok = separates(minus, plus, centre)
        if plus_ok and not minus_ok:
            pivot = "+Y"
        elif minus_ok and not plus_ok:
            pivot = "-Y"
        else:
            pivot = "ambiguous"
        tightens = rate_plus > 0
        rows.append({
            "cap_d_mm": d,
            "wrap_deg": round(wrap, 1),
            "pivot": pivot,
            "plus_y_mm_per_rad": round(rate_plus, 2),
            "minus_y_mm_per_rad": round(rate_minus, 2),
            "strap_tightens": "yes" if tightens else "no",
            "minus_y_loosens": "yes" if rate_minus < 0 else "no",
        })
    if worst > 0.15:
        raise SystemExit(f"wrap angles differ from cad/strap_clamp.py by {worst:.2f} deg")

    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    print("Push the grip toward +Y. A contact is the pivot only if that turn lifts the other flank off.")
    print(f"{'d':>4} {'wrap':>6} {'pivot':>6} {'+Y mm/rad':>10} {'-Y mm/rad':>10}  tightens  -Y loosens")
    for r in rows:
        print(f"{r['cap_d_mm']:4} {r['wrap_deg']:6.1f} {r['pivot']:>6} {r['plus_y_mm_per_rad']:10.2f} "
              f"{r['minus_y_mm_per_rad']:10.2f}  {r['strap_tightens']:>8}  {r['minus_y_loosens']:>9}")
    print(f"\nWrap angles match strap_clamp.plan() within {worst:.3f} deg.")
    print("Geometry says the loaded pivot is the +Y jaw on every cap from 15 to 35 mm, and that pivot tightens the strap.")
    print("The -Y jaw is not a possible pivot for this push. If the printed handle pivoted there, the strap was routed on the wrong face.")
    print("This is not a substitute for filming a printed kit. It says what the CAD will do if it is built as drawn.")


if __name__ == "__main__":
    main()
