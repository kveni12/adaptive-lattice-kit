"""Which lubrication regime holds the cam lobe on a lotion-covered cap? Plain Python 3 + numpy.

The lock is static: once a lobe wedges, lobe and cap do not slide, so there is no entrainment speed and no
hydrodynamic film. The only film is the lotion left between them, squeezed out by the lobe's normal force. We
compute (1) the Hertz line contact of a PLA lobe on a PP cap at the loads the design uses, (2) how fast the squeeze
film thins (Reynolds equation, flattened strip), and (3) the film a sliding lobe would drag in while it engages
(isoviscous-elastic EHL, the regime of soft polymer contacts). Each film is compared with the composite surface
roughness: lambda = h / sigma < 1 means the asperities touch and friction is set by the boundary films on them
(the lotion's fatty alcohols, acids, oils and silicones), not by the lotion's viscosity.

Inputs are ranges, swept as a grid; outputs go to ../../data/study/lubrication_regime.json.
    python3 sim/lubrication/regime.py
"""
import itertools
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "data", "study", "lubrication_regime.json"))

# materials (PLA lobe, PP cap)
E_PLA, NU_PLA = 2.9e9, 0.35          # as in the contact FEA
E_PP, NU_PP = 1.5e9, 0.42            # typical injection-moulded polypropylene
E_STAR = 1.0 / ((1 - NU_PLA ** 2) / E_PLA + (1 - NU_PP ** 2) / E_PP)   # contact modulus, Pa

# ranges swept (assumptions, stated in the report)
W_LINE = [2e3, 5e3, 1e4, 1.5e4]      # normal load per length, N/m (2-15 N/mm; the law's first yield is up to ~17 N/mm)
R_EFF = [6e-3, 9e-3, 12e-3]          # effective contact radius, m (the law's R_eff for the 15-35 mm caps)
ETA = [0.05, 0.5, 5.0, 20.0]         # lotion viscosity, Pa s (high-shear thin to low-shear thick, shear-thinning)
U = [1e-3, 5e-3, 2e-2]               # sliding speed while a lobe engages, m/s
SIGMA = [1e-6, 3e-6, 10e-6]          # composite rms roughness, m (moulded PP ~0.3-1 um; printed PLA wall 3-15 um)
H0 = 50e-6                           # initial lotion layer, m
T_HOLD = 1.0                         # a cap turn takes about a second


def hertz(w, R):
    b = math.sqrt(4 * w * R / (math.pi * E_STAR))          # half-width, m
    return b, 2 * w / (math.pi * b)                          # max pressure, Pa


def squeeze_time(w, b, eta, h):
    """Time for a flat strip of width 2b under load w per length to squeeze the film from H0 to h (Reynolds)."""
    return 4 * eta * b ** 3 / w * (1 / h ** 2 - 1 / H0 ** 2)


def squeeze_h(w, b, eta, t):
    return 1 / math.sqrt(w * t / (4 * eta * b ** 3) + 1 / H0 ** 2)


def ehl_film(w, R, eta, u):
    """Isoviscous-elastic line contact, minimum film: h = 2.8 R U^0.6 W^-0.2 (soft-EHL form; the constant is
    uncertain by about +-50 %, which does not change the conclusion)."""
    Ep = 2 * E_STAR
    return 2.8 * R * (eta * u / (Ep * R)) ** 0.6 * (w / (Ep * R)) ** -0.2


def main():
    rows = []
    for w, R, eta, u, s in itertools.product(W_LINE, R_EFF, ETA, U, SIGMA):
        b, pmax = hertz(w, R)
        h_hold = squeeze_h(w, b, eta, T_HOLD)
        rows.append(dict(w_N_per_mm=w / 1e3, R_mm=R * 1e3, eta=eta, u_mm_s=u * 1e3, sigma_um=s * 1e6,
                         b_mm=b * 1e3, pmax_MPa=pmax / 1e6,
                         t_to_lambda1_s=squeeze_time(w, b, eta, s),
                         lambda_static_after_1s=h_hold / s,
                         lambda_sliding=ehl_film(w, R, eta, u) / s))
    worst_static = max(rows, key=lambda r: r["lambda_static_after_1s"])
    worst_slide = max(rows, key=lambda r: r["lambda_sliding"])
    summary = dict(
        cases=len(rows), E_star_GPa=E_STAR / 1e9,
        pmax_MPa_range=[min(r["pmax_MPa"] for r in rows), max(r["pmax_MPa"] for r in rows)],
        contact_halfwidth_mm_range=[min(r["b_mm"] for r in rows), max(r["b_mm"] for r in rows)],
        static_lambda_after_1s_max=worst_static["lambda_static_after_1s"], static_worst_case=worst_static,
        time_to_lambda1_s_max=max(r["t_to_lambda1_s"] for r in rows),
        cases_static_lambda_below_1=sum(r["lambda_static_after_1s"] < 1 for r in rows),
        sliding_lambda_max=worst_slide["lambda_sliding"], sliding_worst_case=worst_slide,
        cases_sliding_lambda_below_1=sum(r["lambda_sliding"] < 1 for r in rows),
    )
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(dict(summary=summary, rows=rows), open(OUT, "w"), indent=1)
    print(f"{len(rows)} cases; E* = {E_STAR/1e9:.2f} GPa; contact half-width {summary['contact_halfwidth_mm_range'][0]:.2f}-"
          f"{summary['contact_halfwidth_mm_range'][1]:.2f} mm, max pressure {summary['pmax_MPa_range'][0]:.0f}-"
          f"{summary['pmax_MPa_range'][1]:.0f} MPa")
    print(f"static lock: film/roughness after 1 s at most {summary['static_lambda_after_1s_max']:.3f} "
          f"({summary['cases_static_lambda_below_1']}/{len(rows)} cases below 1); slowest squeeze to lambda=1: "
          f"{summary['time_to_lambda1_s_max']:.3f} s")
    print(f"sliding engagement: lambda at most {summary['sliding_lambda_max']:.3f} "
          f"({summary['cases_sliding_lambda_below_1']}/{len(rows)} cases below 1)")
    print("worst static case:", {k: round(v, 4) if isinstance(v, float) else v for k, v in worst_static.items()})


if __name__ == "__main__":
    main()
