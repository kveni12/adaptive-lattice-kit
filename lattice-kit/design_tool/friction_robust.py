"""How many caps a lotion ring can serve if it must grip down to a given friction. The ring grips while the real
friction is at least tan(alpha) = mu_design / 1.2 (lock rule with the 1.2 margin), so a ring meant to grip down to
mu_min is searched with mu_design = 1.2 * mu_min. Same search, caps, law and limits as search_lotion_h16.

    ../../../fenicsx-sim/env/bin/python friction_robust.py 0.10 [--save]   # writes data/study/robust_mu_0.100.json (+ out/robust_mu_0.100/design.json)
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import opener_designer as od  # noqa: E402
import study_search as ss  # noqa: E402

mu_min = float(sys.argv[1])
p = ss.profile()
p["mu"] = od.LOCK_MARGIN * mu_min
t = time.time()
d = od.design_search(p)
row = dict(mu_min=mu_min, mu_design=p["mu"], alpha_deg=round(math.degrees(math.atan(d["tan_alpha"])), 2),
           ro_mm=d["ro_mm"], served=d["served"], n_served=len(d["served"]),
           sets=[dict(n=s["n_lobes"], caps=s["members"], body_mm=s["lobe_h"]) for s in d["lobe_sets"]],
           push_N=d["push_N"], seconds=round(time.time() - t, 1))
json.dump(row, open(os.path.join(ss.OUT, f"robust_mu_{mu_min:.3f}.json"), "w"), indent=1)
if "--save" in sys.argv:                   # full design record, for sim/twist_grip/cam_fea_check.py
    out = os.path.join(HERE, "out", f"robust_mu_{mu_min:.3f}")
    os.makedirs(out, exist_ok=True)
    json.dump(d, open(os.path.join(out, "design.json"), "w"), indent=1, default=float)
print(json.dumps(row))
