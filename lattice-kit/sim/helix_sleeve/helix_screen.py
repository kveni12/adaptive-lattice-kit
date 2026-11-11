"""Screen: can a helical-strut sleeve grip a cap by capstan (band-brake) action when its top collar is turned?

Concept: one or more flat struts wrap the cap as helices. Their top ends are fixed to a collar the user turns
(with a lever); their bottom ends are free. A light elastic pre-squeeze (from soft hoop links in the lattice)
presses every strut on the cap with pressure p0. Turning the collar pulls the strut tops; friction along the
wrap holds them, like a rope round a capstan.

Mechanics (Euler-Eytelwein with a base pressure, strut of contact width b, wrap angle theta, cap radius r):
    dT/dphi = mu (T + p0 b r)      (tension T along the wrap, phi from the free tail, T(0) = 0)
    T_top   = p0 b r (exp(mu theta) - 1)
    torque capacity  C = n r T_top = n p0 b r^2 (exp(mu theta) - 1)
With no pre-squeeze (p0 = 0) the capacity is ZERO: a free tail carries no tension, so the capstan has nothing
to multiply. So the screen asks what p0 is needed, and compares it with what a lattice that still slips over
15-35 mm caps can give (0.2-17 kPa on a 15 mm cap, FINDINGS section 6).

Geometry: struts have fixed length, set by k0 turns on the 15 mm cap. On a larger cap the same strut makes
fewer turns, k = k0 * 15 / d (the helix unwinds instead of stretching; that is how one sleeve fits every
size). The n struts are interleaved, so on the 15 mm cap they need n * k0 * (b + gap) of cap height.

Strut stretch: at the design torque the tension is T_top at the top and decays over a length ~ r / mu, so the
collar winds up by about psi = T_top / (mu E A) radians before the cap turns, and the peak strain is
T_top / (E A). Checked for TPU 95A (E = 26 MPa in tpu_params.json; datasheets 8-67 MPa) and for a thin stiff
band (nylon, E ~ 1.5 GPa), whose thickness is capped by bending round the smallest cap: t <= 2 r eps_y.

Plain Python 3. Run: python3 sim/helix_sleeve/helix_screen.py
"""
import csv
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))

MU = {"dry": 0.5, "lotion": 0.15}
SF = 1.5                      # design torque = 1.5 x planning torque, as in the clamp and cam FEA
B = 3.0                       # strut contact width along the cap axis, mm
GAP = 0.6                     # axial gap between neighbouring strut wraps, mm
H_DESIGN = 12.0               # cap height the sleeve is laid out for, mm (C04/C05/C12 are 8-10 mm)
P0_LATTICE_KPA = 17.0         # best pre-squeeze of a lattice that still fits 15-35 mm (FINDINGS s.6)
DON_LIMIT_N = 10.0            # axial push to slide the sleeve on, kept below a gentle push
TPU = dict(E=26.0, t=1.2, strain_limit=0.30)          # MPa, mm
NYLON = dict(E=1500.0, eps_y=0.04)                     # MPa; bending limit sets thickness
D_MIN = 15.0


def containers():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "containers.csv"))))
    out = []
    for r in rows:
        if r["torque_est_nm"]:
            out.append(dict(id=r["id"], d=float(r["cap_d_mm"]), h=float(r["cap_h_mm"]),
                            T=SF * float(r["torque_est_nm"])))
    return out


def evaluate(n, k0, c, mu_key):
    mu = MU[mu_key]
    r = c["d"] / 2
    k = k0 * D_MIN / c["d"]
    theta = 2 * math.pi * k
    amp = math.exp(mu * theta) - 1
    T_Nmm = c["T"] * 1000
    p0 = T_Nmm / (n * B * r * r * amp)                     # MPa
    T_top = T_Nmm / (n * r)                                # N
    L = 2 * math.pi * (D_MIN / 2) * k0                     # strut length, mm
    don = MU["dry"] * p0 * n * B * L                       # N, sliding the sleeve on at pressure p0
    A_tpu = B * TPU["t"]
    t_ny = 2 * (D_MIN / 2) * NYLON["eps_y"]
    A_ny = B * t_ny
    return dict(n=n, k0=k0, cap=c["id"], d=c["d"], cap_h=c["h"], mu=mu_key, turns=round(k, 2),
                capstan_x=round(amp + 1, 1), p0_needed_kpa=round(p0 * 1000, 2),
                p0_ok=p0 * 1000 <= P0_LATTICE_KPA, don_N=round(don, 2), T_top_N=round(T_top, 1),
                tpu_strain=round(T_top / (TPU["E"] * A_tpu), 2),
                tpu_windup_deg=round(math.degrees(T_top / (mu * TPU["E"] * A_tpu)), 0),
                nylon_t_mm=round(t_ny, 2), nylon_windup_deg=round(math.degrees(T_top / (mu * NYLON["E"] * A_ny)), 1),
                fits_height=n * k0 * (B + GAP) <= min(H_DESIGN, c["h"]) + 1e-9 if c["d"] == D_MIN else
                n * k * (B + GAP) <= c["h"] + 1e-9)


def main():
    cs = containers()
    designs = [(n, k0) for n in (1, 2, 3) for k0 in (1.0, 1.5, 2.0, 2.5, 3.0, 3.3)
               if n * k0 * (B + GAP) <= H_DESIGN + 1e-9]
    rows = [evaluate(n, k0, c, m) for n, k0 in designs for c in cs for m in MU]
    out = os.path.join(HERE, "helix_screen.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    summary = []
    for n, k0 in designs:
        for m in MU:
            sub = [r for r in rows if r["n"] == n and r["k0"] == k0 and r["mu"] == m]
            worst = max(sub, key=lambda r: r["p0_needed_kpa"])
            summary.append(dict(n=n, k0=k0, mu=m, worst_cap=worst["cap"], worst_p0_kpa=worst["p0_needed_kpa"],
                                all_caps_ok=all(r["p0_ok"] for r in sub),
                                caps_ok=sum(r["p0_ok"] for r in sub), n_caps=len(sub),
                                max_T_top_N=max(r["T_top_N"] for r in sub),
                                max_tpu_strain=max(r["tpu_strain"] for r in sub),
                                max_tpu_windup_deg=max(r["tpu_windup_deg"] for r in sub),
                                max_nylon_windup_deg=max(r["nylon_windup_deg"] for r in sub)))
    json.dump(dict(inputs=dict(MU=MU, SF=SF, B=B, GAP=GAP, H_DESIGN=H_DESIGN, P0_LATTICE_KPA=P0_LATTICE_KPA,
                               TPU=TPU, NYLON=NYLON), summary=summary),
              open(os.path.join(HERE, "helix_screen_summary.json"), "w"), indent=1)
    print(f"{'n':>2} {'k0':>4} {'mu':>6} {'caps ok':>8} {'worst':>6} {'p0 need kPa':>11} {'T_top N':>8} "
          f"{'TPU strain':>10} {'TPU windup':>10} {'nylon windup':>12}")
    for s in summary:
        print(f"{s['n']:>2} {s['k0']:>4} {s['mu']:>6} {s['caps_ok']:>3}/{s['n_caps']:<4} {s['worst_cap']:>6} "
              f"{s['worst_p0_kpa']:>11.2f} {s['max_T_top_N']:>8.1f} {s['max_tpu_strain']:>10.2f} "
              f"{s['max_tpu_windup_deg']:>9.0f}° {s['max_nylon_windup_deg']:>11.1f}°")


if __name__ == "__main__":
    main()
