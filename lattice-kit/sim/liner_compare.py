"""Lattice liner vs a solid TPU sleeve vs no liner, on the same strap.

Slip torque at a given strap tension depends on friction, wrap and the radius
the tension acts at. The lattice and a solid sleeve of the same wall use the
same material against the cap, so they transmit the same torque. What changes
is wind-up: how far the handle turns before the cap does.

G_tz of the design cell (n_theta 12, n_z 2, t 0.8 mm) is taken from
sim/unitcell_sweep.csv. Solid G is E / 2(1+nu) from data/tpu_params.json.
mu values are the same proxies as sim/clamp_calcs.py. Nothing here was measured.

Writes ../data/liner_compare.csv. Plain Python 3.
Run: python3 sim/liner_compare.py
"""
import csv
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clamp_calcs import LINER, MU, STRAP_T, STRAP_W, wrap  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
SWEEP = os.path.join(HERE, "unitcell_sweep.csv")
OUT = os.path.join(DATA, "liner_compare.csv")

# design cell, from FINDINGS and unitcell_sweep.csv
N_THETA, N_Z, T_STRUT = 12, 2, 0.8
HEIGHT = 15.0          # mm, liner height
SIGMA_ALLOW = 5.0      # MPa, same working stress as the TPU strap
NU = 0.45


def design_G_mpa():
    with open(SWEEP, newline="") as f:
        for row in csv.DictReader(f):
            if (int(row["n_theta"]), int(row["n_z"]), float(row["t_mm"])) == (N_THETA, N_Z, T_STRUT):
                return float(row["G_tz_mpa"])
    raise SystemExit("design cell not in unitcell_sweep.csv")


def slip_nm(t1_n, d_mm, mu, liner_mm):
    """Torque the strap can pass at tension t1, thick-liner capstan, no extra safety factor."""
    phi = wrap(d_mm)
    r_cap = d_mm / 2000.0
    r = r_cap + (liner_mm + STRAP_T / 2) / 1000.0
    k = math.exp(mu * phi * r_cap / r)
    return t1_n * r * (k - 1) / k


def liner_windup_deg(tau_nm, d_mm, g_mpa, liner_mm):
    """Relative rotation of the outer surface vs the bore, thin-wall shear.

    tau = G * gamma * R^2 * H * phi, and gamma = theta * R / wall,
    so theta = tau * wall / (G * R^3 * H * phi).
    """
    if liner_mm <= 0 or g_mpa <= 0:
        return 0.0
    phi = wrap(d_mm)
    R = (d_mm / 2 + liner_mm / 2) / 1000.0
    wall = liner_mm / 1000.0
    H = HEIGHT / 1000.0
    G = g_mpa * 1e6
    theta = tau_nm * wall / (G * R ** 3 * H * phi)
    return math.degrees(theta)


def main():
    tpu = json.load(open(os.path.join(DATA, "tpu_params.json")))
    e_mpa = tpu["E_small_strain_mpa"]
    g_solid = e_mpa / (2 * (1 + NU))
    g_lattice = design_G_mpa()
    t1_max = SIGMA_ALLOW * STRAP_W * STRAP_T          # N, at the working stress

    builds = [
        ("lattice", LINER, g_lattice),
        ("solid_tpu", LINER, g_solid),
        ("no_liner", 0.0, None),
    ]
    caps = [15, 20, 24, 35]
    rows = []
    for name, liner, g in builds:
        for d in caps:
            for tag, mu in MU.items():
                if tag == "wetlow":
                    continue
                tau = slip_nm(t1_max, d, mu, liner)
                wind = liner_windup_deg(tau, d, g, liner) if g else 0.0
                rows.append({
                    "build": name,
                    "cap_d_mm": d,
                    "mu_case": tag,
                    "mu": mu,
                    "liner_mm": liner,
                    "G_mpa": "" if g is None else round(g, 3),
                    "T1_at_5MPa_N": round(t1_max, 1),
                    "slip_torque_nm": round(tau, 3),
                    "liner_windup_deg": round(wind, 2),
                })

    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    print(f"Strap limited to {t1_max:.0f} N ({STRAP_W:g} x {STRAP_T:g} mm at {SIGMA_ALLOW:g} MPa).")
    print(f"Lattice G_tz {g_lattice:.2f} MPa (cell {N_THETA}/{N_Z}/t{T_STRUT}). "
          f"Solid TPU G {g_solid:.2f} MPa from E {e_mpa:g} MPa, nu {NU}.")
    print(f"{'build':<12} {'d':>4} {'case':<5} {'slip Nm':>8} {'wind-up deg':>12}")
    for r in rows:
        print(f"{r['build']:<12} {r['cap_d_mm']:4} {r['mu_case']:<5} {r['slip_torque_nm']:8.3f} {r['liner_windup_deg']:12.2f}")
    print("\nLattice and solid sleeves slip at the same torque: both are TPU against the cap, same wall.")
    print("The lattice winds up more, because its shear modulus is lower. It does not improve slip torque.")
    print("mu is still the unmeasured proxy (0.5 dry, 0.15 lotion). A ribbed bore would change slip; the cell shape does not.")


if __name__ == "__main__":
    main()
