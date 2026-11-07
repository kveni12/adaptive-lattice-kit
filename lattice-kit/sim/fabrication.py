"""Phase 9: print-time and cost estimate per part -> ../data/bom.csv.

No slicer is installed, so print time is estimated from the part volumes in
../cad/out/summary.json at an effective extrusion rate per material (mm^3/s, including
travel and retraction), plus a fixed per-print overhead (heat-up, first layer, purge).
Slice the STLs (PrusaSlicer/Bambu Studio, 0.4 mm nozzle, 0.2 mm layers) to replace these;
record the slicer numbers in data/tests/t6_print.csv.

Filament price: the median USD/kg from data/datasets/materials.csv when it exists,
otherwise the proposal's $22/kg TPU and $16/kg PLA.
Plain Python 3. Run: python3 sim/fabrication.py
"""
import csv
import json
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
KIT = ["liner", "strap", "handle", "stabilizer", "pump_topper"]
RATE = {"TPU": 2.0, "PLA": 6.0}      # mm^3/s effective; TPU 95A prints slowly (~20-30 mm/s)
OVERHEAD_H = 0.15                     # per plate
PRICE_FALLBACK = {"TPU": 22.0, "PLA": 16.0}
DENSITY = {"TPU": 1.21, "PLA": 1.24}
WASTE = 1.10                          # supports-free, but purge, skirt and failed starts


def prices():
    path = os.path.join(ROOT, "data", "datasets", "materials.csv")
    out, src = dict(PRICE_FALLBACK), {m: "proposal" for m in PRICE_FALLBACK}
    if os.path.exists(path):
        with open(path, newline="") as f:
            rows = list(csv.DictReader(f))
        for m in out:
            vals = [float(r["value"]) for r in rows if r.get("material") == m and r.get("property") == "price_per_kg"
                    and (m != "TPU" or r.get("shore_hardness", "").startswith("95"))]
            if vals:
                out[m], src[m] = statistics.median(vals), f"median of {len(vals)} listings (materials.csv)"
    return out, src


def main():
    summary = json.load(open(os.path.join(ROOT, "cad", "out", "summary.json")))
    parts = {p["part"]: p for p in summary["parts"]}
    price, src = prices()
    rows = []
    for name in KIT:
        p = parts[name]
        mat = p["material"]
        mass = p.get("mass_g_20pct_infill_est") or p["mass_g_solid"]
        vol = mass / DENSITY[mat] * 1000          # mm^3 actually extruded
        hours = vol / RATE[mat] / 3600
        cost = mass * WASTE / 1000 * price[mat]
        rows.append({"part": name, "material": mat, "infill": "20 %" if "mass_g_20pct_infill_est" in p else "100 %",
                     "mass_g": round(mass, 1), "print_h_est": round(hours, 2), "cost_usd": round(cost, 2)})
    total_h = sum(r["print_h_est"] for r in rows) + OVERHEAD_H * 2   # two plates: TPU, PLA
    total_cost = sum(r["cost_usd"] for r in rows)
    total_g = sum(r["mass_g"] for r in rows)
    rows.append({"part": "TOTAL (2 plates)", "material": "", "infill": "", "mass_g": round(total_g, 1),
                 "print_h_est": round(total_h, 2), "cost_usd": round(total_cost, 2)})
    with open(os.path.join(ROOT, "data", "bom.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    print(f"filament: TPU ${price['TPU']:.2f}/kg ({src['TPU']}), PLA ${price['PLA']:.2f}/kg ({src['PLA']})")
    print(f"rates: TPU {RATE['TPU']} mm3/s, PLA {RATE['PLA']} mm3/s effective (estimates; slice to confirm)\n")
    print(f"{'part':18} {'mat':4} {'infill':6} {'g':>6} {'h':>6} {'$':>6}")
    for r in rows:
        print(f"{r['part']:18} {r['material']:4} {r['infill']:6} {r['mass_g']:6.1f} {r['print_h_est']:6.2f} {r['cost_usd']:6.2f}")
    print(f"\ntargets: material < $5.00 -> {'PASS' if total_cost < 5 else 'FAIL'}; "
          f"print < 3.5 h -> {'PASS' if total_h < 3.5 else 'FAIL'} (estimate)")


if __name__ == "__main__":
    main()
