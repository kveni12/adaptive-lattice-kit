"""Sizing the self-tightening strap clamp (strap-wrench style), one row per container.

The strap wraps the liner + cap through angle phi. Friction acts at the cap radius R_c but the
strap tension at r = R_c + liner + strap/2, so at slip (thick-liner capstan, checked by FEA)
    T1 / T2 = k = exp(mu * phi * R_c / r)          (tight / slack side)
and the torque carried by the strap is (T1 - T2) * r. Designing for SF * tau_open:
    T1 = SF * tau / R * k / (k - 1)
The strap presses the liner on the cap at p = T / (R * w) (belt on a drum), peaking at the tight end.

Reads ../data/containers.csv, writes ../data/clamp_calcs.csv. Plain Python 3, standard library.
Run: python3 sim/clamp_calcs.py [--high]
"""
import csv
import json
import math
import os
import sys

# --high: use the high planning torque (torque_est_high_nm) where nothing was measured
HIGH = "--high" in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

SF = 1.5
# strap wrap angle (deg) vs cap diameter (mm), from cad/strap_clamp.py plan()["wrap_table_deg"]
# at the defaults (fixed end leaves through the jaw apex)
WRAP = [(15, 204.5), (18, 216.2), (20, 223.4), (22, 230.2), (24, 236.6), (28, 247.8),
        (30, 252.7), (32, 257.2), (35, 263.1)]
# liner-on-cap friction, from data/datasets/friction_README.md (proxy data: no TPU-on-PP or lotion
# measurement exists): dry typical 0.5, lotion typical 0.15, lotion low 0.05 (stress case)
MU = {"dry": 0.5, "wet": 0.15, "wetlow": 0.05}
LINER = 3.0                   # liner wall, mm: strap radius = cap radius + liner
STRAP_W, STRAP_T = 15.0, 2.5  # strap width and thickness, mm
TPU = json.load(open(os.path.join(DATA, "tpu_params.json")))
E_TPU = TPU["E_small_strain_mpa"]
SIGMA_ALLOW = 5.0             # MPa, working stress for a printed TPU 95A strap loaded along its print
                              # lines: lowest in-plane break strength 23.7 MPa / 4 (data/datasets/materials_README.md)
F_PALM, F_PINCH = 22.2, 11.1  # N, Arthritis Foundation palm / multi-finger and pinch limits
L_HANDLE = [30, 50, 70]       # mm, handle grip distance from the cap axis


def wrap(d_mm):
    """Wrap angle in radians, linear between the CAD points (clamped at the ends)."""
    pts = WRAP
    if d_mm <= pts[0][0]:
        return math.radians(pts[0][1])
    for (d0, a0), (d1, a1) in zip(pts, pts[1:]):
        if d_mm <= d1:
            return math.radians(a0 + (a1 - a0) * (d_mm - d0) / (d1 - d0))
    return math.radians(pts[-1][1])


def calc(tau, d_mm):
    phi = wrap(d_mm)
    r_cap = d_mm / 2000
    r = r_cap + (LINER + STRAP_T / 2) / 1000   # strap tension acts at mid-strap, over the liner
    out = {"wrap_deg": math.degrees(phi)}
    for tag, mu in MU.items():
        # thick-liner capstan: friction acts at the cap radius, tension at r, so
        # dT/dtheta = mu T r_cap / r. Matches sim/clamp_fea.py slip torque within 1-9 %;
        # the plain exp(mu phi) overpredicted it by 1.3-2.3x.
        k = math.exp(mu * phi * r_cap / r)
        t1 = SF * tau / r * k / (k - 1)
        out[f"T1_{tag}_N"] = t1
        # pressure on the cap: the liner passes the strap's line load to a smaller radius
        out[f"p_cap_{tag}_kPa"] = t1 / (r_cap * STRAP_W / 1000) / 1e3
    sigma = out["T1_wet_N"] / (STRAP_W * STRAP_T)
    out["strap_stress_mpa"] = sigma
    out["strap_strain"] = sigma / E_TPU
    out["strap_stress_wetlow_mpa"] = out["T1_wetlow_N"] / (STRAP_W * STRAP_T)
    for L in L_HANDLE:
        out[f"F_push_L{L}_N"] = tau / (L / 1000)
    out["L_for_palm_mm"] = 1000 * tau / F_PALM
    return out


def main():
    rows = []
    with open(os.path.join(DATA, "containers.csv"), newline="") as f:
        for c in csv.DictReader(f):
            tau_txt = c["torque_open_nm"] or c["torque_est_high_nm" if HIGH else "torque_est_nm"]
            if not tau_txt:
                continue
            tau, d = float(tau_txt), float(c["cap_d_mm"])
            out = calc(tau, d)
            flags = []
            if out["strap_stress_mpa"] > SIGMA_ALLOW:
                flags.append(f"strap {out['strap_stress_mpa']:.1f} MPa > {SIGMA_ALLOW}")
            if out["strap_stress_wetlow_mpa"] > SIGMA_ALLOW:
                flags.append(f"mu 0.05: strap {out['strap_stress_wetlow_mpa']:.1f} MPa")
            if out["F_push_L70_N"] > F_PALM:
                flags.append(f"push at 70 mm {out['F_push_L70_N']:.0f} N > {F_PALM}")
            rows.append({"id": c["id"], "cap_d_mm": d, "tau_nm": tau,
                         **{k: round(v, 3) for k, v in out.items()},
                         "flag": "; ".join(flags) or "ok"})

    with open(os.path.join(DATA, "clamp_calcs_high.csv" if HIGH else "clamp_calcs.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    print(f"strap {STRAP_W:g} x {STRAP_T:g} mm TPU, SF {SF}; wrap angle from the CAD; jaw-contact "
          f"torque ignored (conservative)\n")
    print(f"{'id':4} {'d':>3} {'wrap':>4} {'tau':>5} {'T1 dry':>7} {'T1 wet':>7} {'T1 .05':>7} {'p dry':>6} {'p wet':>6} "
          f"{'strap':>6} {'eps':>5} {'F@30':>5} {'F@50':>5} {'F@70':>5} {'L22':>4}  flag")
    for r in rows:
        print(f"{r['id']:4} {r['cap_d_mm']:3.0f} {r['wrap_deg']:4.0f} {r['tau_nm']:5.2f} {r['T1_dry_N']:7.1f} {r['T1_wet_N']:7.1f} {r['T1_wetlow_N']:7.1f} "
              f"{r['p_cap_dry_kPa']:6.0f} {r['p_cap_wet_kPa']:6.0f} {r['strap_stress_mpa']:6.2f} "
              f"{100 * r['strap_strain']:4.0f}% {r['F_push_L30_N']:5.1f} {r['F_push_L50_N']:5.1f} "
              f"{r['F_push_L70_N']:5.1f} {r['L_for_palm_mm']:4.0f}  {r['flag']}")
    print("\nN, kPa, MPa. p = pressure the strap puts on the cap at the tight end (compare hand_calcs "
          "p_dry/p_wet: the clamp supplies it from the push itself).\nF@L = push at a handle grip "
          f"L mm from the axis; L22 = handle length (mm) that keeps the push at {F_PALM} N (palm limit).")


if __name__ == "__main__":
    main()
