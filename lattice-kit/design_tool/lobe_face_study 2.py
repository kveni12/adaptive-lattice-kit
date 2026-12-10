"""Which lobe face lets one ring open the most caps, dry and with lotion?  -> data/lobe_face_study.csv

Faces compared (all on the same PLA lobe body, so the FEA contact limit still applies):
  smooth PLA      locks if tan(alpha) <= mu(PLA on cap)
  TPU tread       locks if tan(alpha) <= mu(TPU on cap); a 1 mm skin, so the PLA body sets the strength
  grooved         on a ribbed cap the grooves bear on the rib flanks, so the lobe locks if
                  alpha <= beta + atan(mu), beta = rib flank angle from the cap radius (wedge on a flank);
                  on a smooth cap grooves are counted as the plain face (no drainage benefit claimed)

Each design is the designer's output for the friction it is told to expect (DESIGNS below). It is then
checked at the low / typical / high published friction (data/friction_literature.csv), dry and with lotion:
a cap opens if the designer serves it (lobe strength, height, lever) and the lobe locks at that friction.

Run: python3 design_tool/lobe_face_study.py
"""
import copy
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import opener_designer as od  # noqa: E402

BETA_DEG = 30.0      # rib flank angle from the cap radius, assumed typical knurl (lower = more conservative)


def friction():
    """{(face, condition): (low, typical, high)} from data/friction_literature.csv."""
    out = {}
    for r in csv.DictReader(open(os.path.join(ROOT, "data", "friction_literature.csv"))):
        out[(r["face"], r["condition"])] = tuple(float(r[k]) for k in ("mu_low", "mu_typical", "mu_high"))
    return out


def caps():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "containers.csv"))))
    return [r for r in rows if r["torque_est_nm"]]          # the 11 screw/dropper/pump-lock caps


def locks(face, tan_a, mu, surface):
    a = math.atan(tan_a)
    if face.startswith("grooved") and surface == "ribbed":
        return a <= math.radians(BETA_DEG) + math.atan(mu)
    return tan_a <= mu


# (name, lobe face, friction table row, design mu = the friction the designer is told to expect)
DESIGNS = [
    ("PLA lobes, designed for typical dry PLA", "PLA", "smooth PLA", ("dry", 1)),
    ("PLA lobes, designed for worst-case dry PLA", "PLA", "smooth PLA", ("dry", 0)),
    ("TPU tread, designed for worst-case dry TPU", "TPU", "TPU tread", ("dry", 0)),
    ("Grooved TPU tread, designed for worst-case dry TPU", "grooved TPU", "TPU tread", ("dry", 0)),
    ("TPU tread, designed for typical lotion TPU", "TPU", "TPU tread", ("lotion", 1)),
]


def main():
    F = friction()
    cs = caps()
    rows = []
    for name, face, row, (dcond, dk) in DESIGNS:
        mu_d = F[(row, dcond)][dk]
        p = od.default_profile("dry")
        p["mu"], p["name"] = mu_d, name
        try:
            d = od.design(p)
            served, tan_a = set(d["served"]), d["tan_alpha"]
            info = (f"{len(d['lobe_sets'])} lobe set(s), {d['n_lobes']} lobes, alpha "
                    f"{d['lobe_sets'][0]['alpha_deg']} deg, lever {d['lever_L_mm']} mm")
        except Exception as e:                           # geometry out of range at very low mu
            served, tan_a, info = set(), mu_d / od.LOCK_MARGIN, f"no design: {type(e).__name__}"
        for cond in ("dry", "lotion"):
            for k, lvl in enumerate(("low", "typical", "high")):
                mu = F[(row, cond)][k]
                ok = [c["id"] for c in cs if c["id"] in served and locks(face, tan_a, mu, c["surface"])]
                rows.append(dict(design=name, face=face, design_mu=mu_d, tan_alpha=round(tan_a, 4), condition=cond,
                                 mu_level=lvl, mu=mu, caps_opened=len(ok), of=len(cs), which=" ".join(ok),
                                 designer_served=len(served), note=info))
    keys = ["design", "face", "design_mu", "tan_alpha", "condition", "mu_level", "mu", "caps_opened", "of",
            "which", "designer_served", "note"]
    with open(os.path.join(ROOT, "data", "lobe_face_study.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    print(f"rib flank beta {BETA_DEG} deg (assumed); ribbed caps: "
          + " ".join(c["id"] for c in cs if c["surface"] == "ribbed"))
    last = None
    for r in rows:
        if r["design"] != last:
            print(f"\n{r['design']}  (design mu {r['design_mu']}, tan a {r['tan_alpha']}; {r['note']}; "
                  f"designer serves {r['designer_served']}/11)")
            last = r["design"]
        print(f"   {r['condition']:6} {r['mu_level']:7} mu {r['mu']:.2f}: opens {r['caps_opened']:2d}/11  {r['which']}")


if __name__ == "__main__":
    main()
