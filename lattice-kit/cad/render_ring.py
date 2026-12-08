"""Render a built cam ring from its STEP files, lobes posed on a cap (report and slide figures; blue lobes, grey
plates and cap, white background).

    PY=../../fenicsx-sim/env/bin/python
    $PY cad/render_ring.py design_tool/out/search_lotion_h16 A 20      # set A on a 20 mm cap
    $PY cad/render_ring.py design_tool/out/search_lotion_h16 all       # every set on its mid cap, top views

Writes figures/ring_<design>_<set>_<cap>_{iso,top}.png.
"""
import json
import math
import os
import sys

import numpy as np
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.normpath(os.path.join(HERE, "..", "figures"))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "design_tool"))
import cam_ring as cr  # noqa: E402
import opener_designer as od  # noqa: E402
from build_all import _polydata, _edges  # noqa: E402

BLUE, PLATE, CAP, EDGE = "#0072B2", "#D5D8DC", "#8C9096", "#3A3F47"


def load(path):
    return cq.importers.importStep(path).val()


def posed_parts(outdir, set_id, cap_d):
    d = json.load(open(os.path.join(outdir, "design.json")))
    od.set_ro(d.get("ro_mm", od.RO_DEFAULT))
    clr = cr.CamRingParams().clr
    gap = d["plate_gap_lobe_h"] + 2 * clr
    s = next(x for x in d["lobe_sets"] if x["set"] == set_id)
    ps = cr.CamRingParams(n_lobes=s["n_lobes"], alpha_deg=s["alpha_deg"], cap_min=s["band_mm"][0],
                          cap_max=s["band_mm"][1], lobe_h=d["plate_gap_lobe_h"], body_h=s["lobe_h"])
    L = cr.lobe_geom(ps)
    lobe = load(os.path.join(outdir, f"lobe_{set_id}.step"))
    lobes = []
    for phi in cr.pivots(ps):
        pose = L.pose(cap_d / 2, phi)
        lobes.append(lobe.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), math.degrees(pose["beta"]))
                     .translate(cq.Vector(float(pose["P"][0]), float(pose["P"][1]), -gap + clr)))
    top = load(os.path.join(outdir, "top.step")).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)
    bottom = load(os.path.join(outdir, "bottom.step"))
    cap = cq.Solid.makeCylinder(cap_d / 2, gap + 30.0, cq.Vector(0, 0, -gap - 26.0))      # cap up through the ring
    bottle = cq.Solid.makeCylinder(cap_d / 2 + 7.0, 30.0, cq.Vector(0, 0, -gap - 56.0))   # shoulder of the bottle
    return d, s, top, bottom, lobes, cap.fuse(bottle)


def render(items, path, azim, elev, half_mm, win=1400):
    import pyvista as pv
    from PIL import Image
    pv.OFF_SCREEN = True
    pl = pv.Plotter(off_screen=True, window_size=(win, win))
    pl.set_background("white")
    allb = cq.Compound.makeCompound([s for s, _ in items]).BoundingBox()
    c = np.array([(allb.xmin + allb.xmax) / 2, (allb.ymin + allb.ymax) / 2, (allb.zmin + allb.zmax) / 2])
    for shape, col in items:
        pl.add_mesh(_polydata(shape, 0.02), color=col, smooth_shading=True, split_sharp_edges=True,
                    specular=0.15, ambient=0.25)
        ed = _edges(shape, 0.02)
        if ed is not None:
            pl.add_mesh(ed, color=EDGE, line_width=1.0)
    a, e = math.radians(azim), math.radians(elev)
    direction = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    pl.camera.position = tuple(c + 400 * direction)
    pl.camera.focal_point = tuple(c)
    pl.camera.up = (0, 0, 1) if elev < 89 else (0, 1, 0)
    pl.enable_parallel_projection()
    pl.camera.parallel_scale = half_mm
    img = pl.screenshot(None, return_img=True)
    pl.close()
    im = Image.fromarray(img).convert("RGB")
    arr = np.asarray(im).astype(int)
    mask = (np.abs(arr - 255).sum(axis=2) > 12)
    ys, xs = np.where(mask)
    pad = 12
    im = im.crop((max(0, xs.min() - pad), max(0, ys.min() - pad), min(im.width, xs.max() + pad),
                  min(im.height, ys.max() + pad)))
    im.save(path)
    print("wrote", path, im.size, flush=True)


def main():
    outdir = os.path.abspath(sys.argv[1])
    name = os.path.basename(outdir.rstrip("/"))
    d = json.load(open(os.path.join(outdir, "design.json")))
    sets = [x["set"] for x in d["lobe_sets"]] if sys.argv[2] == "all" else [sys.argv[2]]
    for sid in sets:
        s = next(x for x in d["lobe_sets"] if x["set"] == sid)
        caps = {c["id"]: c["cap_d_mm"] for c in od.default_profile(d["condition"])["containers"]}
        cap_d = float(sys.argv[3]) if len(sys.argv) > 3 else caps[s["served"][len(s["served"]) // 2]]
        d, s, top, bottom, lobes, cap = posed_parts(outdir, sid, cap_d)
        tag = f"ring_{name}_{sid}_{cap_d:g}"
        render([(top, PLATE), (bottom, PLATE), (cap, CAP)] + [(l, BLUE) for l in lobes],
               os.path.join(FIG, tag + "_iso.png"), azim=-120, elev=28, half_mm=95)
        render([(bottom, PLATE), (cap, CAP)] + [(l, BLUE) for l in lobes],
               os.path.join(FIG, tag + "_top.png"), azim=-90, elev=89.9, half_mm=58)


if __name__ == "__main__":
    main()
