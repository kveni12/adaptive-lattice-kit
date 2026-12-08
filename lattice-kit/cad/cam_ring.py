"""Camming ring: three log-spiral PLA lobes on M3 pins between two annular plates.

    build_lobe(params)      -> cq.Workplane   (print flat, 15 mm tall)
    build_top(params)       -> cq.Workplane   (top plate + 3 spacer posts; print plate-down, posts up)
    build_bottom(params)    -> cq.Workplane   (bottom plate with nut pockets; print flat)
    plan(params)            -> dict           (pure arithmetic: lobe range, clearances, envelope)
    assembly(params, cap_d) -> list of (name, shape)   lobes posed on a cap, for renders

Top view, use frame: cap axis at the origin, pivots on a circle ro = 32 mm at 90, 210, 330 deg.
The lobe outline is cam_geom.Lobe, the same shape the FEA checked (../sim/twist_grip/cam_fea.py):
log spiral r = r0 exp(-theta tan alpha), alpha = 13.75 deg, built for caps of 15-35 mm.

How it is used:
  1. Push the ring straight down over the cap. The chamfer on the lower spiral edge lets the cap
     push the lobes open against their light springs.
  2. Twist the ring counter-clockwise (opening direction). The lobes are two-force members at the
     camming angle, so the cap squeezes harder the harder you twist (tan alpha <= mu, dry).
  3. Twist back a little and the lobes release; lift off.

Springs: each lobe needs a light seating moment (FEA used 5 N mm; up to ~50 N mm is harmless).
The hub has a counterbore and a leg slot for a small torsion spring round the pin (~0.4-0.5 mm
wire, 5.5 mm OD); the other leg goes in a hole in the top plate. An elastic band works as a stand-in.

Both plates are annular (bore 38 mm), so dropper bulbs pass through.

Lever: the top plate carries an arm to a 24 mm palm post 80 mm from the cap axis, so the user pushes
the post sideways with the palm (as with the strap clamp's handle) instead of gripping the rim. At the
design torques that push is 7.5 / 15.5 / 21.8 N on 15 / 25 / 35 mm caps, under the 22.2 N palm guide.
The arm, rib and post all hang below the plate's top face, clear of the lobe sweep.
"""

import math
import os
import sys
from dataclasses import dataclass, asdict

import numpy as np
import cadquery as cq

_TG = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sim", "twist_grip"))
if _TG not in sys.path:
    sys.path.insert(0, _TG)
import cam_geom as cg  # noqa: E402


@dataclass
class CamRingParams:
    alpha_deg: float = 13.75    # camming angle; locks dry for mu >= tan(alpha) = 0.245
    cap_min: float = 15.0
    cap_max: float = 35.0
    n_lobes: int = 3
    extra_ns: tuple = ()        # other lobe sets' counts: their pivot holes are drilled too (one plate pair for all)
    n_posts: int = 0            # spacer posts, evenly spaced; 0 = one per pivot of n_lobes
    lobe_h: float = 15.0        # lobe thickness = FEA width W (sets the plate gap)
    body_h: float = 0.0         # working body height if thinner than lobe_h (0: same); the hub stays lobe_h
    lead_in: float = 1.0        # 45 deg chamfer on the lower edge of the lobe; carries no load (the designer
                                # sizes load-bearing height + lead_in). Was 2.0 before the lotion search.
    clr: float = 0.3            # axial clearance each side of a lobe
    plate_t: float = 4.0
    plate_r: float = 41.0       # plate outer radius (covers pins + posts)
    bore_d: float = 38.0        # plate bore: caps up to 35 mm plus clearance
    pin_d: float = 3.2          # M3 clearance in the plates (lobe hole is cam_geom R_PIN = 1.5)
    nut_af: float = 5.6         # M3 nut pocket across flats
    nut_h: float = 2.6
    post_r_pos: float = 34.0    # spacer posts: radius and angle offset found clear of every lobe pose
    post_ang: float = 37.0      #   (deg from +x, absolute, repeated every 360/n_posts; opener_designer's
                                #   place_posts measures from the first pivot at 90 deg, so it passes 90 + its angle)
    post_d: float = 8.0
    spring_cb_d: float = 6.0    # torsion spring counterbore in the lobe hub
    spring_cb_h: float = 3.0
    spring_leg_d: float = 1.2   # spring leg hole in the top plate
    n_scallop: int = 12         # finger scallops on the plate rim
    scallop_r: float = 5.0
    # palm lever: push the grip post sideways (counter-clockwise) instead of gripping the rim
    lever_L: float = 80.0       # grip post centre to cap axis
    lever_ang: float = 120.0    # deg; between two scallops
    lever_w: float = 30.0       # arm width in the plate plane (plate thickness there)
    rib_w: float = 16.0         # downward rib, only outside the lobe sweep
    rib_h: float = 12.0
    rib_r0: float = 57.0        # rib starts here (lobe tails reach r = 53.4)
    grip_d: float = 24.0        # palm post, as the strap clamp's >= 15 mm paddle
    grip_h: float = 28.0        # post length below the plate's top face
    F_palm: float = 22.2        # Arthritis Foundation palm-press guide, N

    def to_dict(self):
        return asdict(self)


def _p(params, kw):
    p = params or CamRingParams()
    for k, v in kw.items():
        setattr(p, k, v)
    return p


def lobe_geom(p):
    return cg.Lobe(math.radians(p.alpha_deg), R_lo=p.cap_min / 2, R_hi=p.cap_max / 2, ro=cg.RO)


def pivots(p):
    return [math.pi / 2 + 2 * math.pi * i / p.n_lobes for i in range(p.n_lobes)]


def pivots_all(p):
    """Every pivot hole on the plates: the union of the patterns of all lobe sets (all start at 90 deg)."""
    angs = {round((2 * math.pi * i / n) % (2 * math.pi), 9) for n in {p.n_lobes, *p.extra_ns} for i in range(n)}
    return sorted(math.pi / 2 + a for a in angs)


def posts(p):
    k = p.n_posts or p.n_lobes
    return [math.radians(p.post_ang) + 2 * math.pi * i / k for i in range(k)]


def gap(p):
    return p.lobe_h + 2 * p.clr


def plan(params: CamRingParams = None, **kw):
    """Lobe range and clearances over the whole cap range (no CAD)."""
    from matplotlib.path import Path
    p = _p(params, kw)
    L = lobe_geom(p)
    out = cg.loop_points(L.outline)
    Rs = np.linspace(p.cap_min / 2, p.cap_max / 2, 41)
    env, post_clear, lobe_gap = 0.0, 1e9, 1e9
    for R in Rs:
        polys = [L.to_world(out, L.pose(R, phi)) for phi in pivots(p)]
        env = max(env, max(np.hypot(*q.T).max() for q in polys))
        for a in posts(p):
            c = p.post_r_pos * np.array([math.cos(a), math.sin(a)])
            if any(Path(q).contains_point(c) for q in polys):
                post_clear = -1.0
            else:
                post_clear = min(post_clear, min(np.hypot(*(q - c).T).min() for q in polys) - p.post_d / 2)
        c = cg.check_pose(L, R, n=p.n_lobes)
        lobe_gap = min(lobe_gap, c["lobe_lobe_gap"])
    return dict(
        tan_alpha=math.tan(L.alpha), lobe_rotation_deg=math.degrees(L.theta_span),
        D_contact_mm=(cg.D_contact(p.cap_min / 2, L.alpha), cg.D_contact(p.cap_max / 2, L.alpha)),
        lobe_envelope_r_mm=env, plate_od_mm=2 * p.plate_r,
        lobe_beyond_plate_mm=max(0.0, env - p.plate_r),
        post_clearance_mm=post_clear, min_lobe_lobe_gap_mm=lobe_gap,
        ring_height_mm=gap(p) + 2 * p.plate_t,
        rib_clearance_to_lobes_mm=p.rib_r0 - env,
        lever=lever_check(p),
    )


def lever_check(p):
    """Palm push at the grip for each design torque (1.5 x planning torque, as in the FEA), and the arm
    root bending stress at the plate edge (plate-thick section, lever_w wide) at the palm guide force."""
    T = {"15 mm": 0.60, "25 mm": 1.2375, "35 mm": 1.74}
    push = {k: round(v / (p.lever_L / 1000), 1) for k, v in T.items()}
    M = p.F_palm * (p.lever_L - p.plate_r)
    sig = M / (p.lever_w * p.plate_t ** 2 / 6)
    return dict(push_N_at_design_torque=push, under_palm_guide=all(v <= p.F_palm for v in push.values()),
                root_stress_MPa_at_palm_guide=round(sig, 1))


# ----------------------------------------------------------------------
# parts
# ----------------------------------------------------------------------

def _poly(pts):
    """Closed polygon as a vertex list for polyline(): drops repeated vertices (piece junctions)."""
    out = []
    for q in np.asarray(pts, float):
        if not out or math.dist(out[-1], q) > 1e-3:
            out.append(tuple(map(float, q)))
    return out[:-1] if math.dist(out[0], out[-1]) < 1e-3 else out


def build_lobe(params: CamRingParams = None, **kw):
    """One lobe in its body frame: pivot at the origin, bottom face at z = 0 (cap entry side)."""
    p = _p(params, kw)
    L = lobe_geom(p)
    outline = _poly(cg.loop_points(L.outline))
    bh = p.body_h or p.lobe_h
    body = cq.Workplane("XY").polyline(outline).close().extrude(bh)
    body = body.cut(_lead_in_ring(outline, p))
    for w in L.windows:
        win = cq.Workplane("XY").polyline(_poly(cg.loop_points(w))).close().extrude(bh)
        body = body.cut(win)
    if bh < p.lobe_h:               # hub boss fills the plate gap so a thinner lobe cannot tilt on its pin
        body = body.union(cq.Workplane("XY").circle(cg.R_HUB).extrude(p.lobe_h))
    pin = cq.Workplane("XY").circle(cg.R_PIN).extrude(p.lobe_h)
    cb = cq.Workplane("XY").workplane(offset=p.lobe_h - p.spring_cb_h).circle(p.spring_cb_d / 2).extrude(p.spring_cb_h)
    # spring leg slot from the counterbore toward the spiral-end flank
    ang = math.degrees(L.tTb)
    slot = (cq.Workplane("XY").workplane(offset=p.lobe_h - p.spring_cb_h)
            .center(0, 0).rect(cg.R_HUB + 0.5, 1.0, centered=(False, True)).extrude(p.spring_cb_h)
            .rotate((0, 0, 0), (0, 0, 1), ang))
    return body.cut(pin).cut(cb).cut(slot)


def _lead_in_ring(outline, p):
    """Solid to remove for the 45 deg lead-in on the lower edge: the outline prism of height lead_in
    minus a ruled loft from the outline shrunk by lead_in (z = 0) to the full outline (z = lead_in)."""
    w_full = cq.Workplane("XY").polyline(outline).close().wires().val()
    w_in = w_full.offset2D(-p.lead_in, "intersection")[0]
    w_top = w_full.moved(cq.Location(cq.Vector(0, 0, p.lead_in)))
    keep = cq.Solid.makeLoft([w_in, w_top], True)
    prism = cq.Workplane("XY").polyline(outline).close().extrude(p.lead_in)
    return prism.cut(cq.Workplane("XY").add(keep))


def _plate(p, z0):
    r = p.plate_r
    plate = cq.Workplane("XY").workplane(offset=z0).circle(r).circle(p.bore_d / 2).extrude(p.plate_t)
    for i in range(p.n_scallop):
        a = 2 * math.pi * (i + 0.5) / p.n_scallop
        sc = (cq.Workplane("XY").workplane(offset=z0)
              .center(r * math.cos(a), r * math.sin(a)).circle(p.scallop_r).extrude(p.plate_t))
        plate = plate.cut(sc)
    return plate


def _holes(p, z0, h, d, pts):
    w = cq.Workplane("XY").workplane(offset=z0).pushPoints(pts).circle(d / 2).extrude(h)
    return w


def _pivot_pts(p):
    return [(cg.RO * math.cos(a), cg.RO * math.sin(a)) for a in pivots_all(p)]


def _post_pts(p):
    return [(p.post_r_pos * math.cos(a), p.post_r_pos * math.sin(a)) for a in posts(p)]


def build_top(params: CamRingParams = None, **kw):
    """Top plate (z = 0..plate_t) with posts hanging to z = -gap. Use frame; print it flipped."""
    p = _p(params, kw)
    top = _plate(p, 0.0)
    top = top.union(cq.Workplane("XY").workplane(offset=-gap(p)).pushPoints(_post_pts(p))
                    .circle(p.post_d / 2).extrude(gap(p)))
    top = top.cut(_holes(p, -gap(p), gap(p) + p.plate_t, 2.5, _post_pts(p)))     # M3 self-tap into posts
    top = top.cut(_holes(p, 0, p.plate_t, p.pin_d, _pivot_pts(p)))
    leg = [(cg.RO * math.cos(a) + 4.2 * math.cos(a + 1.2), cg.RO * math.sin(a) + 4.2 * math.sin(a + 1.2))
           for a in pivots_all(p)]
    top = top.cut(_holes(p, 0, p.plate_t, p.spring_leg_d, leg))
    return top.union(_lever(p))


def _lever(p):
    """Arm along +x (plate plane), rib and palm post below it, then turned to lever_ang. Everything grows
    downward from the plate's top face, so it prints with the plate on the bed."""
    x0 = p.bore_d / 2 + 2.0
    arm = cq.Workplane("XY").box(p.lever_L - x0, p.lever_w, p.plate_t, centered=(False, True, False)).translate((x0, 0, 0))
    arm = arm.edges("|Z").fillet(3.0)
    rib = (cq.Workplane("XY").box(p.lever_L - p.rib_r0, p.rib_w, p.rib_h, centered=(False, True, False))
           .translate((p.rib_r0, 0, -p.rib_h)))
    post = (cq.Workplane("XY").workplane(offset=p.plate_t - p.grip_h).center(p.lever_L, 0)
            .circle(p.grip_d / 2).extrude(p.grip_h).faces("<Z").edges().fillet(3.0))
    return arm.union(rib).union(post).rotate((0, 0, 0), (0, 0, 1), p.lever_ang)


def build_bottom(params: CamRingParams = None, **kw):
    """Bottom plate at z = -gap - plate_t .. -gap, nut pockets on its underside."""
    p = _p(params, kw)
    z0 = -gap(p) - p.plate_t
    bot = _plate(p, z0)
    bot = bot.cut(_holes(p, z0, p.plate_t, p.pin_d, _pivot_pts(p) + _post_pts(p)))
    nuts = (cq.Workplane("XY").workplane(offset=z0).pushPoints(_pivot_pts(p))
            .polygon(6, p.nut_af / math.cos(math.pi / 6)).extrude(p.nut_h))
    return bot.cut(nuts)


def assembly(params: CamRingParams = None, cap_d=20.0, **kw):
    """Lobes posed just touching a cap of diameter cap_d, between the plates (display only)."""
    p = _p(params, kw)
    L = lobe_geom(p)
    lobe = build_lobe(p)
    parts = [("top", build_top(p)), ("bottom", build_bottom(p))]
    for i, phi in enumerate(pivots(p)):
        ps = L.pose(cap_d / 2, phi)
        w = (lobe.rotate((0, 0, 0), (0, 0, 1), math.degrees(ps["beta"]))
             .translate((float(ps["P"][0]), float(ps["P"][1]), -gap(p) + p.clr)))
        parts.append((f"lobe{i}", w))
    return parts


if __name__ == "__main__":
    import json
    p = CamRingParams()
    print(json.dumps(plan(p), indent=1, default=float))
    for name, fn in [("lobe", build_lobe), ("top", build_top), ("bottom", build_bottom)]:
        s = fn(p)
        v = s.solids().vals()
        print(name, "valid", all(x.isValid() for x in v), "solids", len(v), "vol", round(s.val().Volume(), 1))
