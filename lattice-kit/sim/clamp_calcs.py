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

from clamp_geometry import cap_path

# --high: use the high planning torque (torque_est_high_nm) where nothing was measured
HIGH = "--high" in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

SF = 1.5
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


class _Jaw:
    """Defaults from ClampParams, with strap thickness and liner wall overridable."""

    def __init__(self, strap_t=STRAP_T, liner=LINER):
        self.strap_t = strap_t
        self.liner_wall = liner
        self.strap_w = STRAP_W


def wrap(d_mm, strap_t=None, liner=None):
    """Wrap angle in radians, from the same path as cad/strap_clamp.plan()."""
    _length, wrap_deg, _rates, _c, _plus, _minus = cap_path(
        d_mm, _Jaw(STRAP_T if strap_t is None else strap_t, LINER if liner is None else liner))
    return math.radians(wrap_deg)


def radii(d_mm, strap_t=None, liner=None):
    """Cap radius and the radius at which strap tension acts, in metres."""
    st = STRAP_T if strap_t is None else strap_t
    ln = LINER if liner is None else liner
    r_cap = d_mm / 2000.0
    r = r_cap + (ln + st / 2) / 1000.0
    return r_cap, r


def t1_for(tau, d_mm, mu, strap_t=None, liner=None, sf=SF):
    """Tight-side tension (N) for SF * tau, thick-liner capstan."""
    phi = wrap(d_mm, strap_t, liner)
    r_cap, r = radii(d_mm, strap_t, liner)
    k = math.exp(mu * phi * r_cap / r)
    return sf * tau / r * k / (k - 1)


def mu_from_slip(d_mm, slack_n, torque_nm, strap_t=None, liner=None):
    """Friction implied by a belt test. tau = (T1 - T2) * r and T1/T2 = exp(mu * phi * R_cap / r)."""
    phi = wrap(d_mm, strap_t, liner)
    r_cap, r = radii(d_mm, strap_t, liner)
    t1 = slack_n + torque_nm / r
    if slack_n <= 0 or t1 <= slack_n:
        raise ValueError("slack tension and slip torque must be positive")
    return math.log(t1 / slack_n) * r / (phi * r_cap)


def slip_torque(slack_n, d_mm, mu, strap_t=None, liner=None):
    """Torque (N·m) at slip for a known slack tension. Inverse of mu_from_slip."""
    phi = wrap(d_mm, strap_t, liner)
    r_cap, r = radii(d_mm, strap_t, liner)
    k = math.exp(mu * phi * r_cap / r)
    return slack_n * (k - 1) * r


def calc(tau, d_mm):
    phi = wrap(d_mm)
    r_cap, _r = radii(d_mm)
    out = {"wrap_deg": math.degrees(phi)}
    for tag, mu in MU.items():
        # thick-liner capstan: friction acts at the cap radius, tension at r, so
        # dT/dtheta = mu T r_cap / r. Matches sim/clamp_fea.py slip torque within 1-9 %;
        # the plain exp(mu phi) overpredicted it by 1.3-2.3x.
        t1 = t1_for(tau, d_mm, mu)
        out[f"T1_{tag}_N"] = t1
        # pressure on the cap: the liner passes the strap's line load to a smaller radius
        out[f"p_cap_{tag}_kPa"] = t1 / (r_cap * STRAP_W / 1000) / 1e3
    sigma = out["T1_wet_N"] / (STRAP_W * STRAP_T)
    out["strap_stress_mpa"] = sigma
    out["strap_stress_dry_mpa"] = out["T1_dry_N"] / (STRAP_W * STRAP_T)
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
