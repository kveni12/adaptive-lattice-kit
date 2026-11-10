"""Renders of the three kit tools for slides: same camera direction and scale (the pump topper is seen from below so its spokes show) (parallel projection), transparent
background, tightly cropped, no titles. Run with the fenicsx-sim env (CadQuery + pyvista):

    ../../../fenicsx-sim/env/bin/python slide_renders.py

Writes ../figures/slide_<tool>.png and ../figures/slide_renders.json (pixels per mm, crop sizes in mm), so
the images can be placed side by side at true relative size.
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
import sleeve as sleeve_mod                      # noqa: E402
import stabilizer as stab_mod                    # noqa: E402
import pump_topper as topper_mod                 # noqa: E402
import strap_clamp as clamp_mod                  # noqa: E402
from build_all import _polydata, _edges          # noqa: E402

WIN = 1600                 # px, square window
HALF_MM = 60.0             # parallel scale: half the window height in mm (same for every tool)
AZIM, ELEV = -120.0, 35.0
PX_PER_MM = WIN / (2 * HALF_MM)


def render(items, name, elev=ELEV, half_mm=HALF_MM):
    import pyvista as pv
    from PIL import Image
    pv.OFF_SCREEN = True
    shapes = [(w.val() if isinstance(w, cq.Workplane) and len(w.vals()) == 1 else
               cq.Compound.makeCompound(w.vals()) if isinstance(w, cq.Workplane) else w, col)
              for w, col in items]
    bb = cq.Compound.makeCompound([s for s, _ in shapes]).BoundingBox()
    c = np.array([(bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2])
    diag = bb.DiagonalLength
    pl = pv.Plotter(off_screen=True, window_size=(WIN, WIN), lighting="none")
    for shape, col in shapes:
        pl.add_mesh(_polydata(shape, diag * 3e-4), color=col, smooth_shading=True, split_sharp_edges=True,
                    feature_angle=35, specular=0.3, specular_power=25, ambient=0.25, diffuse=0.75)
        ed = _edges(shape, diag)
        if ed is not None:
            pl.add_mesh(ed, color="#3a3f47", line_width=1.0)
    pl.add_light(pv.Light(light_type="headlight", intensity=0.7))
    pl.add_light(pv.Light(position=tuple(c + diag * np.array([-1, -1, 2])), focal_point=tuple(c), intensity=0.35))
    az, el = math.radians(AZIM), math.radians(elev)
    eye = c + 4 * diag * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    pl.camera_position = [tuple(eye), tuple(c), (0, 0, 1)]
    pl.enable_parallel_projection()
    pl.camera.parallel_scale = half_mm
    path = os.path.join(FIG, f"slide_{name}.png")
    pl.screenshot(path, transparent_background=True)
    pl.close()
    im = Image.open(path)
    box = im.getchannel("A").getbbox()
    pad = 12
    box = (max(box[0] - pad, 0), max(box[1] - pad, 0), min(box[2] + pad, WIN), min(box[3] + pad, WIN))
    im = im.crop(box)
    im.save(path)
    return dict(file=os.path.basename(path), elev=elev, w_px=im.width, h_px=im.height,
                w_mm=round(im.width * 2 * half_mm / WIN, 1), h_mm=round(im.height * 2 * half_mm / WIN, 1))


def main():
    cp = clamp_mod.ClampParams()
    sp = sleeve_mod.SleeveParams()
    cap_d = 20.0
    asm = clamp_mod.assembly(cp, cap_d=cap_d, liner=sleeve_mod.build(sp, bore_d=cap_d))
    cols = {"handle": "#E9A23B", "strap": "#2F6FA8", "liner": "#8CC7A1", "cap": "#D3D6DB"}
    out = dict(px_per_mm=PX_PER_MM, azim=AZIM, elev=ELEV, tools={})
    out["tools"]["clamp"] = render([(w, cols[n]) for n, w in asm], "clamp")
    out["tools"]["pump_topper"] = render([(topper_mod.build().rotate((0, 0, 0), (1, 0, 0), 180), "#C9CED6")], "pump_topper", elev=-30.0)
    out["tools"]["stabilizer"] = render([(stab_mod.build(), "#C9CED6")], "stabilizer")
    json.dump(out, open(os.path.join(FIG, "slide_renders.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
