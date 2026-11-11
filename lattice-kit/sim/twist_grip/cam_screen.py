"""Log-spiral cam ring screen (run with /usr/bin/python3).

    /usr/bin/python3 cam_screen.py      -> cam_screen.csv

Top view. Cam lobes pivot on a rim of radius ro and touch a cap of radius R. A pivoted lobe pushes along
the line pivot -> contact, so it self-locks when that line makes an angle alpha <= atan(mu) with the cap's
radial direction. A log-spiral lobe r(theta) = r0 exp(theta tan(alpha)) keeps alpha constant for every
contact distance, which is how climbing cams hold in cracks of any width. With angle OCP = 180 - alpha:
  ro^2 = R^2 + D^2 + 2 R D cos(alpha)  ->  D(R) = -R cos(alpha) + sqrt(ro^2 - R^2 sin^2(alpha))
Covering caps R_min..R_max needs the lobe to sweep from D(R_max) to D(R_min):
  lobe rotation = ln(D(R_min) / D(R_max)) / tan(alpha)
Lobes must also fit: n lobes of size up to D_max around the rim without overlapping.
"""
import csv, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
R_MIN, R_MAX = 7.5, 17.5          # 15-35 mm caps


def D(ro, R, a):
    return -R * math.cos(a) + math.sqrt(ro * ro - (R * math.sin(a)) ** 2)


rows = []
for alpha_deg in (8.5, 10.0, 12.0, 13.75, 16.0, 20.0):
    a = math.radians(alpha_deg)
    for ro in range(22, 41, 2):
        dmin, dmax = D(ro, R_MAX, a), D(ro, R_MIN, a)
        rot = math.degrees(math.log(dmax / dmin) / math.tan(a))
        # angular room per lobe at the rim: lobe chord ~ D_max, keep 3 mm between lobes
        n_fit = int(2 * math.pi * ro // (dmax + 3))
        rows.append(dict(alpha_deg=alpha_deg, locks_for_mu_at_least=round(math.tan(a), 3), ro_mm=ro,
                         rim_od_mm=2 * ro + 6, D_min_mm=round(dmin, 1), D_max_mm=round(dmax, 1),
                         ratio=round(dmax / dmin, 2), lobe_rotation_deg=round(rot), lobes_that_fit=n_fit))
with open(os.path.join(HERE, "cam_screen.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(f"{'alpha':>6} {'mu>=':>5} {'ro':>3} {'OD':>3} {'Dmin':>5} {'Dmax':>5} {'ratio':>5} {'rot':>4} {'n':>2}")
for r in rows:
    if r["ro_mm"] in (24, 28, 32, 36):
        print(f"{r['alpha_deg']:6.2f} {r['locks_for_mu_at_least']:5.3f} {r['ro_mm']:3d} {r['rim_od_mm']:3d} "
              f"{r['D_min_mm']:5.1f} {r['D_max_mm']:5.1f} {r['ratio']:5.2f} {r['lobe_rotation_deg']:4d} {r['lobes_that_fit']:2d}")
