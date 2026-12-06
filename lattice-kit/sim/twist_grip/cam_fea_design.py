"""Contact FEA of the opener designer's dry design, read from design_tool/out/test12_dry/design.json.
Same model as cam_fea.py (imported). W = load-bearing lobe height = lobe body - lead-in chamfer.

  v1 (cam_fea_design_results.json): alpha 22.62 deg, 3 lobes, 7.5 mm, no lead-in deducted.
  v2 (cam_fea_design_v2_results.json): 4 lobes, 9.0 mm body with a 1 mm lead-in, so W = 8.0 mm.

Result: lock/slip exactly as theory (mu 0.5 and 0.45 lock, 0.40 slips; T/N 0.415-0.417 vs tan alpha 0.417), but
the contact first yields at 0.82-0.92 x the design torque. The designer's contact limit was calibrated only
at 13.75 deg; steeper lobes yield at ~20 % less force per mm. It now uses both angles (contact_limit(alpha)).

Runs (fenicsx-sim env, about 30 min):
    ../../../fenicsx-sim/env/bin/python cam_fea_design.py
  - mu 0.5 on 15, 25, 35 mm caps: theory lock (tan alpha 0.417 < 0.5); torque at first yield vs design torque
  - mu 0.45 on 25 mm: lock, little margin (0.417 / 0.45 = 93 % of friction used)
  - mu 0.40 on 25 mm: theory slip (0.417 > 0.40): checks the boundary the friction test has to clear
Writes cam_fea_design_results.json.
"""
import json
import math
import os

import cam_fea as cf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
D = json.load(open(os.path.join(ROOT, "design_tool", "out", "test12_dry", "design.json")))
S = D["lobe_sets"][0]
LEAD_IN = D.get("lead_in_mm", 0.0)
cf.W = S["lobe_h"] - LEAD_IN
cf.N_LOBES = S["n_lobes"]
ALPHA = S["alpha_deg"]
RANGE = (S["band_mm"][0] / 2, S["band_mm"][1] / 2)
# design torques from the designer's own inputs (1.5 x is applied inside cam_fea via SF)
cf.DESIGN = {7.5: ("C01 15 mm", 0.40), 12.5: ("C05/C07 interp. 25 mm", 0.79 + 0.25 * (0.93 - 0.79)),
             17.5: ("C11 35 mm", 1.16)}


def main():
    plan = [(0.5, 7.5, "dry_15mm"), (0.5, 12.5, "dry_25mm"), (0.5, 17.5, "dry_35mm"),
            (0.45, 12.5, "mu0.45_25mm"), (0.40, 12.5, "mu0.40_25mm")]
    rows = []
    for mu, R, lab in plan:
        print(f"{lab}: alpha {ALPHA}, mu {mu}, cap {2 * R:.0f} mm, {cf.N_LOBES} lobes, W {cf.W}", flush=True)
        r = cf.run_case(ALPHA, mu, R, label=lab, lobe_range=RANGE, verbose=False)
        print(f"  -> {r['outcome']} (theory {r['theory']}), T/N {r['final_ratio']:.4f}, "
              f"first yield {r['torque_at_first_yield_Nm']}, design {r['design_torque_Nm']}, "
              f"{r['runtime_s']:.0f} s", flush=True)
        rows.append({k: v for k, v in r.items() if k not in ("_plot", "history")})
    json.dump(dict(design=dict(alpha_deg=ALPHA, n_lobes=cf.N_LOBES, lobe_body_h=S["lobe_h"], lead_in=LEAD_IN,
                               load_bearing_h=cf.W, band_mm=S["band_mm"]), cases=rows),
              open(os.path.join(HERE, "cam_fea_design_v2_results.json"), "w"), indent=1, default=float)
    print("\n" + cf.table(rows))


if __name__ == "__main__":
    main()
