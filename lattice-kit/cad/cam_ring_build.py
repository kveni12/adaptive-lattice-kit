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
from build_all import check, export, RHO               # noqa: E402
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
        summary["parts"][name] = dict(count=n, volume_mm3=round(s.Volume(), 1),
                                      mass_g_solid_each=round(s.Volume() / 1000 * RHO["PLA"], 1),
                                      bbox_mm=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)])
    summary["mass_g_solid_total"] = round(sum(v["mass_g_solid_each"] * v["count"]
                                              for v in summary["parts"].values()), 1)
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
