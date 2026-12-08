"""Animated GIF of the camming ring opening the modelled 20 mm serum bottle (CAD animation, not a video).
Run with the fenicsx-sim env:

    ../../../fenicsx-sim/env/bin/python cam_ring_gif.py

Writes ../figures/camring_how_it_works.gif, or, given a designer output
(python cam_ring_gif.py ../design_tool/out/test12_dry/design.json), ../figures/camring_designed_<profile>.gif. Left: 3/4 view. Right: top view with the top plate hidden, so the
lobes show. Every part is tessellated once and then moved by a 4x4 matrix per frame.

Story (the motion is kinematic, chosen to read well, not simulated):
  1. the ring comes down over the cap; the lobes hang fully sprung in
  2. the cap meets the lobes' lead-in chamfer and swings them open until they sit on the cap
  3. the palm pushes the post counter-clockwise; ring and cap turn together and the cap rises off its
     thread. The turn is shown as 90 deg; the lobes really lock within 1 deg (sim/twist_grip).
"""
import math
import os

import numpy as np
import pyvista as pv
from PIL import Image

import cam_ring as cr
import stabilizer as stab_mod
from build_all import _polydata, _edges
from cam_ring_action import bottle, COLS, CAP_D, CAP_TOP

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.normpath(os.path.join(HERE, "..", "figures"))
W, H = 1400, 720
FPS = 15
LIFT = 30.0               # ring starts this far above its seated height
TURN = 90.0               # drawn turn, deg
RISE = 3.0                # cap rise over the drawn turn, mm (exaggerated)


def rotz(deg):
    a = math.radians(deg)
    m = np.eye(4)
    m[:2, :2] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
    return m


def trans(x, y, z):
    m = np.eye(4)
    m[:3, 3] = (x, y, z)
    return m


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def timeline():
    """List of (phase label, ring dz above seated, lobe open fraction 0..1, turn deg)."""
    fr = []
    hold = lambda n, *s: fr.extend([s] * n)
    L1, L2, L3 = "1  Drop it over the cap", "2  Push down: lobes open", "3  Push the post: lobes grip"
    hold(10, L1, LIFT, 0.0, 0.0)
    n = 22
    for i in range(n):
        fr.append((L1, LIFT * (1 - ease((i + 1) / n) * 0.55), 0.0, 0.0))
    z_touch = fr[-1][1]
    n = 18
    for i in range(n):
        t = ease((i + 1) / n)
        fr.append((L2, z_touch * (1 - t), t, 0.0))
    hold(10, L2, 0.0, 1.0, 0.0)
    n = 36
    for i in range(n):
        fr.append((L3, 0.0, 1.0, TURN * ease((i + 1) / n)))
    hold(18, L3, 0.0, 1.0, TURN)
    return fr


def params_from_design(path):
    """CamRingParams for the first lobe set of an opener_designer design.json."""
    import json
    d = json.load(open(path))
    s = d["lobe_sets"][0]
    p = cr.CamRingParams(n_lobes=d["n_lobes"], lobe_h=d["plate_gap_lobe_h"], body_h=s["lobe_h"],
                         alpha_deg=s["alpha_deg"], cap_min=s["band_mm"][0], cap_max=s["band_mm"][1],
                         lever_L=d["lever_L_mm"], post_r_pos=d["posts"]["post_r"],
                         n_posts=d["posts"]["n_posts"], plate_r=d["posts"]["plate_r"],
                         post_ang=90.0 + d["posts"]["post_ang"])   # designer angle is from the first pivot
    return p, f"camring_designed_{d['profile']}.gif"


def main():
    import sys
    if len(sys.argv) > 1:                      # a design from design_tool/opener_designer.py
        p, gif_name = params_from_design(sys.argv[1])
    else:
        p, gif_name = cr.CamRingParams(), "camring_how_it_works.gif"
    L = cr.lobe_geom(p)
    cap, glass = bottle()
    stab = stab_mod.build().translate((0, 0, -85 - 3))
    parts = {"glass": (glass, COLS["bottle"]), "stab": (stab, COLS["stabilizer"]), "cap": (cap, COLS["cap"]),
             "top": (cr.build_top(p), COLS["top"]), "bottom": (cr.build_bottom(p), COLS["bottom"]),
             "lobe": (cr.build_lobe(p), COLS["lobe"])}
    diag = 250.0
    mesh = {}
    for k, (w, col) in parts.items():
        s = w.val() if len(w.vals()) == 1 else __import__("cadquery").Compound.makeCompound(w.vals())
        mesh[k] = (_polydata(s, diag * 3e-4), _edges(s, diag), col)

    # palm-push arrow: a short straight arrow tangent at the post, built here (cheaper than a CAD sweep)
    a = math.radians(p.lever_ang)
    post = np.array([p.lever_L * math.cos(a), p.lever_L * math.sin(a), 16.0])   # above the post, so it shows
    tang = np.array([-math.sin(a), math.cos(a), 0.0])
    push_arrow = pv.Arrow(start=post - tang * 40, direction=tang, scale=48.0,
                          tip_length=0.35, tip_radius=0.12, shaft_radius=0.045)

    pl = pv.Plotter(off_screen=True, window_size=(W, H), shape=(1, 2), border=False, lighting="none")
    actors = {0: {}, 1: {}}
    lobe_names = [f"lobe{i}" for i in range(p.n_lobes)]
    for view in (0, 1):
        pl.subplot(0, view)
        pl.set_background("white")
        names = ["glass", "stab", "cap", "top", "bottom"] + lobe_names
        if view == 1:
            names = ["cap", "bottom"] + lobe_names
        for name in names:
            poly, ed, col = mesh["lobe" if name.startswith("lobe") else name]
            act = pl.add_mesh(poly, color=col, smooth_shading=True, split_sharp_edges=True, feature_angle=35,
                              specular=0.3, specular_power=25, ambient=0.25, diffuse=0.75)
            acts = [act]
            if ed is not None:
                acts.append(pl.add_mesh(ed, color="#3a3f47", line_width=1.0))
            actors[view][name] = acts
        if view == 0:
            actors[0]["push"] = [pl.add_mesh(push_arrow, color=COLS["arrow"], ambient=0.4)]
        c = np.array([0.0, 0.0, -25.0 if view == 0 else 0.0])
        if view == 0:
            az, el = math.radians(-120.0), math.radians(30.0)
            eye = c + 900 * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
            pl.camera_position = [tuple(eye), tuple(c), (0, 0, 1)]
            pl.enable_parallel_projection()
            pl.camera.parallel_scale = 95.0
        else:
            pl.camera_position = [(0, 0, 900), (0, 0, 0), (0, 1, 0)]
            pl.enable_parallel_projection()
            pl.camera.parallel_scale = 62.0
    pl.add_light(pv.Light(light_type="headlight", intensity=0.7))     # lights belong to every subplot: add once
    pl.add_light(pv.Light(position=(-300, -300, 600), focal_point=(0, 0, -25), intensity=0.35))
    pl.subplot(0, 1)
    pl.add_text("Top view, top plate hidden", position=(0.03, 0.03), viewport=True, font_size=11, color="#5B6472")
    pl.subplot(0, 0)
    label = pl.add_text(" ", position=(0.03, 0.93), viewport=True, font_size=13, color="#0B0F19")

    poses_in = [L.pose(p.cap_min / 2, phi) for phi in cr.pivots(p)]
    poses_on = [L.pose(CAP_D / 2, phi) for phi in cr.pivots(p)]
    z_lobe = -cr.gap(p) + p.clr
    frames = []
    for text, dz, opened, turn in timeline():
        z_ring = CAP_TOP + dz
        R = rotz(turn)
        rise = RISE * turn / TURN
        ring = R @ trans(0, 0, rise) @ trans(0, 0, z_ring)
        mats = {"glass": np.eye(4), "stab": np.eye(4), "cap": R @ trans(0, 0, rise),
                "top": ring, "bottom": ring, "push": ring}
        for i, name in enumerate(lobe_names):
            P = poses_on[i]["P"]
            beta = (1 - opened) * poses_in[i]["beta"] + opened * poses_on[i]["beta"]
            mats[name] = ring @ trans(P[0], P[1], z_lobe) @ rotz(math.degrees(beta))
        for view in (0, 1):
            for name, acts in actors[view].items():
                for act in acts:
                    act.user_matrix = mats[name]
        actors[0]["push"][0].SetVisibility(turn > 0 or text.startswith("3"))
        label.SetInput(text)
        pl.render()
        frames.append(Image.fromarray(pl.screenshot(return_img=True)).convert("RGB"))
    pl.close()

    out = os.path.join(FIG, gif_name)
    pal = frames[len(frames) // 2].quantize(colors=128, method=Image.Quantize.MEDIANCUT)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    q[0].save(out, save_all=True, append_images=q[1:], duration=int(1000 / FPS), loop=0, optimize=True)
    print(out, len(frames), "frames", round(os.path.getsize(out) / 1e6, 2), "MB")


if __name__ == "__main__":
    main()
