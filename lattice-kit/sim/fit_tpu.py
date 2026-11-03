"""Mooney-Rivlin / neo-Hookean parameters for printed TPU 95A -> ../data/tpu_params.json.

With tensile data: put one or more CSVs in ../data/tensile/ with columns
`strain` (engineering, mm/mm) and `stress_mpa` (engineering). Incompressible uniaxial
tension gives nominal stress
    P = 2 (lam - lam^-2) (C10 + C01 / lam),    lam = 1 + strain
which is linear in C10, C01, so this is ordinary least squares (no SciPy needed).

Without data: writes PROVISIONAL values from a typical TPU 95A datasheet modulus
(E ~ 26 MPa) -> mu0 = E/3, C10 + C01 = mu0/2. Replace with your own test.

Run: python3 sim/fit_tpu.py
"""
import csv
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(DATA, "tpu_params.json")

E_DATASHEET = 26.0      # MPa, typical TPU 95A filament datasheet value (check yours)
STRAIN_LIMIT = 0.30     # design limit for strut strain (fatigue over >200 cycles); provisional


def load_tensile():
    pts = []
    for path in sorted(glob.glob(os.path.join(DATA, "tensile", "*.csv"))):
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                e, s = float(r["strain"]), float(r["stress_mpa"])
                if 0 < e <= 1.0:          # fit the range the lattice will see
                    pts.append((1 + e, s))
    return pts


def fit(pts, with_c01=True):
    # columns a = 2(lam - lam^-2), b = a / lam; solve normal equations
    saa = sab = sbb = say = sby = 0.0
    for lam, p in pts:
        a = 2 * (lam - lam**-2)
        b = a / lam if with_c01 else 0.0
        saa += a * a; sab += a * b; sbb += b * b; say += a * p; sby += b * p
    if not with_c01:
        return say / saa, 0.0
    det = saa * sbb - sab * sab
    return (say * sbb - sby * sab) / det, (saa * sby - sab * say) / det


def rms(pts, c10, c01):
    err = [(2 * (l - l**-2) * (c10 + c01 / l) - p) ** 2 for l, p in pts]
    return (sum(err) / len(err)) ** 0.5


def main():
    pts = load_tensile()
    if pts:
        c10, c01 = fit(pts)
        nh, _ = fit(pts, with_c01=False)
        params = {
            "status": "fitted",
            "n_points": len(pts),
            "mooney_rivlin": {"C10_mpa": c10, "C01_mpa": c01, "rms_mpa": rms(pts, c10, c01)},
            "neo_hookean": {"C10_mpa": nh, "mu_mpa": 2 * nh, "rms_mpa": rms(pts, nh, 0.0)},
        }
    else:
        mu0 = E_DATASHEET / 3
        params = {
            "status": "PROVISIONAL (no tensile data in data/tensile/): datasheet E, replace with a test",
            "E_mpa": E_DATASHEET,
            "mooney_rivlin": {"C10_mpa": 0.8 * mu0 / 2, "C01_mpa": 0.2 * mu0 / 2,
                              "note": "C10:C01 = 4:1 split is an assumption"},
            "neo_hookean": {"C10_mpa": mu0 / 2, "mu_mpa": mu0},
        }
    params["nu_small_strain"] = 0.45      # nearly incompressible; FEA uses this for the linear tier
    params["E_small_strain_mpa"] = 6 * (params["mooney_rivlin"]["C10_mpa"] + params["mooney_rivlin"]["C01_mpa"])
    params["strain_limit"] = STRAIN_LIMIT
    params["density_g_cm3"] = 1.21
    with open(OUT, "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))


if __name__ == "__main__":
    main()
