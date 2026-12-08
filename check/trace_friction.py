"""Recompute the friction-simulation and friction-robust numbers quoted in report 4.6 and 5 and slide 17."""
import glob, json, math
s = json.load(open("lattice-kit/data/study/lubrication_regime.json"))["summary"]
print("cases", s["cases"], "E*", round(s["E_star_GPa"], 2), "b", [round(x, 2) for x in s["contact_halfwidth_mm_range"]],
      "p", [round(x) for x in s["pmax_MPa_range"]], "t(lambda=1) max", round(s["time_to_lambda1_s_max"], 2),
      "lambda after 1 s max", round(s["static_lambda_after_1s_max"], 2), "below 1:", s["cases_static_lambda_below_1"])
for f in sorted(glob.glob("lattice-kit/data/study/robust_mu_*.json")):
    r = json.load(open(f)); print("mu_min", r["mu_min"], "caps", r["n_served"], "alpha", r["alpha_deg"], "ro", r["ro_mm"], r["served"])
c = json.load(open("lattice-kit/design_tool/out/robust_mu_0.100/fea_check.json"))["cases"]
print("0.10 ring FEA: lock", sum(k["outcome"] == "lock" for k in c), "/", len(c),
      "T/N", round(min(k["final_ratio"] for k in c), 3), "-", round(max(k["final_ratio"] for k in c), 3),
      "yield/design", round(min(k["yield_over_design"] for k in c), 2), "-", round(max(k["yield_over_design"] for k in c), 2))
