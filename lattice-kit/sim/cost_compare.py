"""Cost and print time of the designed ring vs the baseline openers -> data/cost_compare.csv.

Our parts: volumes from the designer's own STEP files (design_tool/out/<profile>/), masses and print
times with the same method as fabrication.py (no slicer installed: volume / effective extrusion rate +
per-plate overhead; slice to confirm). The optional TPU tread is a 1 mm skin on each lobe's contact
face, estimated from the lobe's face length and height.

Baselines: the Makers Making Change bottle opener's own BOM (github.com/makersmakingchange/Bottle-Opener,
Documentation/Bottle_Opener_BOM_V1.0.csv: 36-39 g PLA and 224-241 min per size, 5 sizes named 30-50 mm)
and retail prices in data/baseline_prices.csv. Which of our caps each baseline can open is decided in
sim/coverage_compare.py, not here.

Run with the conda env (needs CadQuery): ../fenicsx-sim/env/bin/python lattice-kit/sim/cost_compare.py
"""
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "cad"))
sys.path.insert(0, os.path.join(ROOT, "sim", "twist_grip"))
sys.path.insert(0, HERE)
import cadquery as cq                                   # noqa: E402
import cam_geom as cg                                   # noqa: E402
import fabrication as fab                               # noqa: E402
from build_all import mass_report                       # noqa: E402

INFILL = {"top": 0.3, "bottom": 0.3, "lobe": 1.0}        # as cam_ring_build.py
TREAD_T = 1.0                                           # mm of TPU on the lobe contact face
MMC = dict(sizes_mm=[30, 35, 40, 45, 50], mass_g=[37, 36, 36, 38, 39], print_min=[227, 224, 226, 231, 241])


def ring_parts(profile):
    d = json.load(open(os.path.join(ROOT, "design_tool", "out", profile, "design.json")))
    out = os.path.join(ROOT, "design_tool", "out", profile)
    rows = []
    for name in ("top", "bottom"):
        s = cq.importers.importStep(os.path.join(out, f"{name}.step")).val()
        r = mass_report(name, s, "PLA", infill=INFILL[name])
        rows.append(dict(part=name, material="PLA", count=1, mass_g=r[f"mass_g_{int(INFILL[name] * 100)}pct_infill_est"]))
    for st in d["lobe_sets"]:
        s = cq.importers.importStep(os.path.join(out, f"lobe_{st['set']}.step")).val()
        r = mass_report("lobe", s, "PLA", infill=1.0)
        rows.append(dict(part=f"lobe_{st['set']}", material="PLA", count=d["n_lobes"], mass_g=r["mass_g_100pct_infill_est"]))
    return d, rows


def tread_mass(d):
    """TPU skin on the contact face: face length from the lobe's log-spiral edge, times lobe height."""
    g = 0.0
    for st in d["lobe_sets"]:
        L = cg.Lobe(math.radians(st["alpha_deg"]), st["band_mm"][0] / 2, st["band_mm"][1] / 2)
        face = cg.loop_points(L.outline)
        # contact face = the spiral part of the outline; bounded above by the whole outline perimeter / 2
        per = sum(math.dist(face[i], face[i + 1]) for i in range(len(face) - 1))
        g += d["n_lobes"] * (per / 2) * st["lobe_h"] * TREAD_T / 1000 * fab.DENSITY["TPU"]
    return g


def mmc_rate():
    """Effective extrusion rate of the MMC opener's sliced BOM, mm^3/s: a like-for-like print-time check."""
    v = [m / fab.DENSITY["PLA"] * 1000 / (t * 60) for m, t in zip(MMC["mass_g"], MMC["print_min"])]
    return sum(v) / len(v)


def totals(rows, price, plates):
    g = sum(r["mass_g"] * r["count"] for r in rows)
    h = sum(r["mass_g"] * r["count"] / fab.DENSITY[r["material"]] * 1000 / fab.RATE[r["material"]] / 3600
            for r in rows) + fab.OVERHEAD_H * plates
    usd = sum(r["mass_g"] * r["count"] * fab.WASTE / 1000 * price[r["material"]] for r in rows)
    return round(g, 1), round(h, 2), round(usd, 2)


def main(profile="test12_dry"):
    price, src = fab.prices()
    d, rows = ring_parts(profile)
    out = []
    rate = mmc_rate()
    at_mmc = lambda g: round(g / fab.DENSITY["PLA"] * 1000 / rate / 3600, 1)
    g, h, usd = totals(rows, price, plates=1)
    out.append(dict(device="Designed ring, PLA lobes", prints=1, mass_g=g, print_h=h, print_h_at_mmc_rate=at_mmc(g), material_usd=usd,
                    source="our CAD volumes; time and cost estimated, not sliced"))
    tg = round(tread_mass(d), 1)
    rows_t = rows + [dict(part="tread", material="TPU", count=1, mass_g=tg)]
    g, h, usd = totals(rows_t, price, plates=2)
    out.append(dict(device="Designed ring, TPU-tread lobes", prints=1, mass_g=g, print_h=h, print_h_at_mmc_rate=at_mmc(g), material_usd=usd,
                    source=f"as above + {tg} g TPU tread (1 mm skin, upper-bound face length); 2nd plate"))
    pla = price["PLA"]
    for sz, m, mins in zip(MMC["sizes_mm"], MMC["mass_g"], MMC["print_min"]):
        out.append(dict(device=f"Makers Making Change opener, {sz} mm", prints=1, mass_g=m,
                        print_h=round(mins / 60, 2), print_h_at_mmc_rate=round(mins / 60, 1), material_usd=round(m * fab.WASTE / 1000 * pla, 2),
                        source="MMC BOM (mass, time); our PLA price"))
    bp = os.path.join(ROOT, "data", "baseline_prices.csv")
    if os.path.exists(bp):
        for r in csv.DictReader(open(bp)):
            out.append(dict(device=r["item"], prints=0, mass_g="", print_h="", material_usd="",
                            retail_usd=r["price_usd"], source=r["url"]))
    keys = ["device", "prints", "mass_g", "print_h", "print_h_at_mmc_rate", "material_usd", "retail_usd", "source"]
    with open(os.path.join(ROOT, "data", "cost_compare.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows([{k: r.get(k, "") for k in keys} for r in out])
    print(f"MMC sliced effective rate {rate:.2f} mm3/s vs our assumed {fab.RATE['PLA']} mm3/s")
    print(f"filament PLA ${price['PLA']}/kg ({src['PLA']}), TPU ${price['TPU']}/kg ({src['TPU']})")
    for r in out:
        print({k: r.get(k, "") for k in keys if k != "source"})


if __name__ == "__main__":
    main(*sys.argv[1:])
