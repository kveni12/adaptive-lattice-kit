"""Rigid-link screen for a twist-to-grip spoke ring (run with /usr/bin/python3).

    /usr/bin/python3 linkage_screen.py      -> linkage_screen.csv

Top view. An outer rim of radius ro (turned by the hand or handle) carries straight spokes of length L.
Each spoke ends in a pad that touches a cap of radius R. Treating a spoke as a two-force member, the pad
pushes on the cap along the spoke, so the ratio of tangential to normal force at the pad is tan(alpha),
alpha = angle between the spoke and the cap's radial direction. The pad cannot slip when tan(alpha) <= mu:
the harder the rim is turned, the harder the pad presses (self-locking, as in a sprag clutch). For each
geometry this finds the range of cap diameters that lock, dry (mu 0.5) and with lotion (mu 0.15).
"""
import csv, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
MU = {"dry": 0.5, "lotion": 0.15}


def alpha_deg(ro, L, R):
    """Spoke angle from the radial at the pad, or None if the spoke cannot reach a cap of radius R."""
    c = (R * R + ro * ro - L * L) / (2 * R * ro)          # cos(phi), phi = angular offset rim pivot -> pad
    if not -1 <= c <= 1:
        return None
    phi = math.acos(c)
    return math.degrees(math.atan2(ro * math.sin(phi), ro * math.cos(phi) - R))


def lock_window(ro, L, mu, d_lo=10.0, d_hi=40.0, step=0.1):
    lim = math.degrees(math.atan(mu))
    ds = [d_lo + i * step for i in range(int((d_hi - d_lo) / step) + 1)]
    ok = [d for d in ds if (a := alpha_deg(ro, L, d / 2)) is not None and 0 <= a <= lim]
    return (min(ok), max(ok)) if ok else (None, None)


rows = []
for ro in range(15, 41):                 # rim radius, mm (outer diameter 30-80 mm)
    for L10 in range(20, 400, 5):        # spoke length 2-40 mm
        L = L10 / 10
        if L >= ro:
            continue
        row = dict(ro_mm=ro, L_mm=L)
        for k, mu in MU.items():
            lo, hi = lock_window(ro, L, mu)
            row[f"{k}_dmin"] = lo
            row[f"{k}_dmax"] = hi
            row[f"{k}_span_mm"] = round(hi - lo, 1) if lo is not None else 0.0
        rows.append(row)
with open(os.path.join(HERE, "linkage_screen.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)

for k in MU:
    best = max(rows, key=lambda r: r[f"{k}_span_mm"])
    print(f"{k:6s} mu {MU[k]}: lock limit alpha <= {math.degrees(math.atan(MU[k])):.1f} deg; widest window "
          f"{best[f'{k}_dmin']:.1f}-{best[f'{k}_dmax']:.1f} mm cap (span {best[f'{k}_span_mm']} mm) at "
          f"ro {best['ro_mm']} mm, L {best['L_mm']} mm")
# how many rings would cover 15-35 mm, using the best design per band
for k in MU:
    d, bands = 15.0, []
    while d < 35.0:
        cands = [r for r in rows if r[f"{k}_dmin"] is not None and r[f"{k}_dmin"] <= d + 1e-9 and r[f"{k}_dmax"] > d
                 and r["ro_mm"] <= 30]
        if not cands:
            bands.append((d, None)); break
        b = max(cands, key=lambda r: r[f"{k}_dmax"])
        bands.append((round(d, 1), round(b[f"{k}_dmax"], 1), b["ro_mm"], b["L_mm"]))
        d = b[f"{k}_dmax"]
    print(f"{k}: rings needed for 15-35 mm with rim diameter <= 60 mm: {len(bands)} -> {bands}")
