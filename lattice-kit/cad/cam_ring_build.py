"""Build, check, export and render the camming ring. Run with the fenicsx-sim env:

    ../../../fenicsx-sim/env/bin/python cam_ring_build.py

Writes:
  out/cam_lobe.step|stl, out/cam_top.step|stl, out/cam_bottom.step|stl   (print orientation)
  out/cam_ring_summary.json                                             plan() numbers, volumes, masses
  ../figures/slide_camring_cap15|25|35.png   ring on 15 / 25 / 35 mm caps, same camera and scale
  ../figures/slide_camring_top15|35.png      top views with the top plate hidden, lobes visible
"""
import json
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cam_ring as cr                                  # noqa: E402
from build_all import check, export, mass_report      # noqa: E402

sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "sim")))
import fabrication as fab                              # noqa: E402

INFILL = {"cam_lobe": 1.0, "cam_top": 0.3, "cam_bottom": 0.3}   # lobes carry the contact load: print solid
from slide_renders import render                       # noqa: E402

COLS = {"top": "#C9CED6", "bottom": "#AEB4BE", "lobe": "#E9A23B", "cap": "#2B2F36", "bottle": "#DCE4EC"}
HALF_MM = 62.0


def cap_solid(d, p):
    z1 = 1.0
    z0 = -cr.gap(p) - p.plate_t - 8.0
    return cq.Workplane("XY").workplane(offset=z0).circle(d / 2).extrude(z1 - z0).faces(">Z").edges().fillet(1.5)


def items(p, cap_d, show_top=True):
    out = [(cap_solid(cap_d, p), COLS["cap"])]
    for name, w in cr.assembly(p, cap_d=cap_d):
        if name == "top" and not show_top:
            continue
        out.append((w, COLS["lobe"] if name.startswith("lobe") else COLS[name]))
    return out


def main():
    p = cr.CamRingParams()
    summary = dict(params=p.to_dict(), plan=cr.plan(p), parts={})
    lobe = cr.build_lobe(p)
    top = cr.build_top(p).rotate((0, 0, 0), (1, 0, 0), 180)          # plate on the bed, posts up
    bottom = cr.build_bottom(p)
    for name, wp, n in [("cam_lobe", lobe, p.n_lobes), ("cam_top", top, 1), ("cam_bottom", bottom, 1)]:
        s = check(name, wp)
        export(name, wp)
        bb = s.BoundingBox()
        row = mass_report(name, s, "PLA", infill=INFILL[name])
        m = row[f"mass_g_{int(INFILL[name] * 100)}pct_infill_est"]
        summary["parts"][name] = dict(count=n, infill=INFILL[name], mass_g_each=m,
                                      print_h_each_est=round(m / fab.DENSITY["PLA"] * 1000 / fab.RATE["PLA"] / 3600, 2),
                                      bbox_mm=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)])
    price, _ = fab.prices()
    g = sum(v["mass_g_each"] * v["count"] for v in summary["parts"].values())
    h = sum(v["print_h_each_est"] * v["count"] for v in summary["parts"].values()) + fab.OVERHEAD_H
    summary["print_estimate"] = dict(mass_g=round(g, 1), print_h=round(h, 2),
                                     filament_usd=round(g * fab.WASTE / 1000 * price["PLA"], 2),
                                     note="estimate from volume (no slicer installed); one plate, 0.2 mm layers")
    renders = {}
    for d in (15.0, 25.0, 35.0):
        renders[f"cap{d:.0f}"] = render(items(p, d), f"camring_cap{d:.0f}", half_mm=HALF_MM)
    for d in (15.0, 35.0):
        renders[f"top{d:.0f}"] = render(items(p, d, show_top=False), f"camring_top{d:.0f}", elev=89.9,
                                        half_mm=HALF_MM)
    summary["renders"] = renders
    json.dump(summary, open(os.path.join(HERE, "out", "cam_ring_summary.json"), "w"), indent=1, default=float)
    print(json.dumps(summary, indent=1, default=float))


if __name__ == "__main__":
    main()
