"""Strap-wrench clamp: a PLA handle and a TPU strap that wrap the liner on a cap.

    build_handle(params) -> cq.Workplane     (print flat: XY profile, Z up)
    build_strap(params)  -> cq.Workplane     (print flat: length X, width Y, thickness Z)
    plan(params)         -> dict             (pure arithmetic: positions, strap lengths, holes)
    assembly(params, cap_d) -> list of (name, shape)   placed around a dummy cap, for renders

Top view, use frame. The cap axis is at the origin for the REFERENCE cap
(ref_cap_d = 20 mm, liner wall 3 mm). The handle lies along +X.

            anchor (T-bar pocket + slot)
            |   ____________
      strap |  /  head      \\______________________________   ___
   .-------.| /  V-jaw                beam      [tunnel]    \\ /   \\
  (  cap   )<                                 pegs  ||      |  grip )  <- L from cap axis
   '-------'| \\                                     ||      \\ \\___/
      strap |  \\________________________________________/
            '--------> free leg runs along the -Y side into the tunnel

How it works (classic strap wrench):
  - The V-jaw (half-angle beta) bears directly on the liner. Any cap from 15 to
    35 mm (+ 2 x 3 mm liner) seats in the V at two lines of contact.
  - The strap's fixed end is a T-bar in a pocket in the head (+Y side, near the
    nose). From there the strap runs over the top of the cap, wraps around the
    far side and back under the cap (-Y). It then runs along the -Y side of the
    beam, through a tunnel in the beam near the grip, and back along the +Y face.
    There two blade pegs engage its adjustment holes. Moving the pegs to other
    holes sets the loop length.
  - Pushing the grip end toward +Y (counter-clockwise from above, the opening
    direction) pivots the handle about the jaw contact. The -Y leg is pulled
    tangentially at the bottom of the cap, so the push itself tightens the
    strap. The grip pressure scales with the push and no pre-tension is needed.

Printing (support-free): the handle prints on its flat side. The T-bar pocket and
the strap slot are open at the top. The tunnel through the beam is 2.8 mm
wide with a 45 deg peaked roof. The pegs are horizontal blades with 45 deg
pointed tops and bottoms. The strap prints flat. Its T-bar has a 45 deg roof
and its holes are vertical.
"""

import math
from dataclasses import dataclass, asdict

import cadquery as cq


@dataclass
class ClampParams:
    L_handle: float = 70.0     # grip-end centre to reference cap axis (30-70)
    ref_cap_d: float = 20.0    # cap the handle is laid out around
    cap_min: float = 15.0      # strap hole range covers caps cap_min..cap_max
    cap_max: float = 35.0
    liner_wall: float = 3.0
    # handle
    handle_t: float = 21.0     # handle thickness (Z when printing) = strap_w + 6
    beta_deg: float = 55.0     # V-jaw half-angle (flank to symmetry axis)
    flank_len: float = 18.0    # jaw flank length (contact for cap_max + liner + strap must fit)
    head_back: float = 3.0     # head height beyond the +Y jaw tip
    beam_w: float = 16.0       # beam depth in the push direction (Y)
    F_design: float = 25.0     # design push at the grip (N), for the beam stress estimate
    grip_d: float = 22.0       # grip paddle diameter (>= 15)
    peg_s: float = 5.0         # first peg, distance from the -Y jaw tip along the head face
    peg_w: float = 2.2         # blade peg thickness along the strap
    peg_h: float = 8.0         # blade peg height across the strap
    peg_len: float = 3.5       # how far the pegs stand off the beam face
    corner_r: float = 1.5      # vertical edge rounding
    # strap
    strap_w: float = 15.0
    strap_t: float = 2.5
    hole_pitch: float = 4.0
    hole_w: float = 2.6        # hole length along the strap (peg_w + 0.4)
    hole_h: float = 8.6        # hole length across the strap (peg_h + 0.6)
    bar: float = 5.0           # T-bar size (square base, 45 deg roof), at the fixed end
    tail: float = 10.0         # strap beyond the last hole
    clearance: float = 0.25

    def to_dict(self):
        return asdict(self)


def _p(params, kw):
    p = params or ClampParams()
    if kw:
        p = ClampParams(**{**asdict(p), **kw})
    return p


# ----------------------------------------------------------------------
# plan: layout + strap path lengths (pure arithmetic)
# ----------------------------------------------------------------------

def _tangent_angle(P, c, rho, which):
    """Angle (about c) of the tangent point from external point P; which=+1 CCW side, -1 CW."""
    dx, dy = P[0] - c[0], P[1] - c[1]
    d = math.hypot(dx, dy)
    if d <= rho:
        # large cap: the jaw tip sits inside the strap's wrap radius, so the strap leaves the
        # liner right at the tip (no free span)
        return math.atan2(dy, dx), 0.0
    return math.atan2(dy, dx) + which * math.acos(rho / d), math.sqrt(d * d - rho * rho)


def plan(params: ClampParams = None, **kw):
    p = _p(params, kw)
    if not 30.0 <= p.L_handle <= 70.0:
        raise ValueError("L_handle must be 30-70 mm")
    if p.grip_d < 15.0:
        raise ValueError("grip_d must be >= 15 mm (palm-friendly)")
    if p.handle_t < p.strap_w + 5.0:
        raise ValueError("handle_t must be >= strap_w + 5 (tunnel needs a floor and a roof)")
    b = math.radians(p.beta_deg)
    st = p.strap_t
    # the +Y flank bears on the strap, the -Y flank on the liner: seat on the mean radius
    R_eff = lambda d: d / 2 + p.liner_wall + st / 2
    if p.flank_len < (p.cap_max / 2 + p.liner_wall + st) / math.tan(b) + 1.0:
        raise ValueError("jaw flanks too short for cap_max")

    x_apex = R_eff(p.ref_cap_d) / math.sin(b)        # V apex; ref cap axis at the origin
    x_tip = x_apex - p.flank_len * math.cos(b)
    y_tip = p.flank_len * math.sin(b)
    zs0 = (p.handle_t - p.strap_w) / 2               # strap bottom in handle Z
    # anchor: the fixed end leaves through a slot AT THE V APEX and runs out along the +Y
    # flank (the flank presses it on the liner); its T-bar sits in a pocket behind the apex
    y_slot = -st / 2                                 # strap centred on the axis in the slot
    x_bar = x_apex + 4.0
    y_top = y_tip + p.head_back
    x_head_end = x_bar + p.bar + 3.0
    x_beam = x_head_end + 5.0
    # free end: from the bottom of the cap, over the -Y jaw tip, along the head's lower face
    # (two blade pegs), then the tail tucks through a tunnel in the beam
    J0 = (x_tip, -y_tip)
    F1 = (x_beam, -p.beam_w / 2)
    face_len = math.dist(J0, F1)
    face_dir = ((F1[0] - J0[0]) / face_len, (F1[1] - J0[1]) / face_len)
    pegs_s = [p.peg_s, p.peg_s + 2 * p.hole_pitch]
    if pegs_s[1] + p.peg_w / 2 + 1.0 > face_len:
        raise ValueError("head lower face too short for two pegs: reduce hole_pitch or peg_s")
    tunnel_x = x_beam + 3.0

    def path(cap_d):
        """Strap centreline length (T-bar face -> peg 1), wrap angle, take-up per radian."""
        R = cap_d / 2 + p.liner_wall
        c = (x_apex - R_eff(cap_d) / math.sin(b), 0.0)
        rho = R + st / 2
        A = (x_apex, 0.0)                            # strap leaves the apex slot
        J = (x_tip, -y_tip - st / 2)                 # -Y jaw tip, strap rides over it
        phA, lA = _tangent_angle(A, c, rho, +1)      # along the +Y flank onto the liner
        phB, lB = _tangent_angle(J, c, rho, -1)
        wrap = (phB - phA) % (2 * math.pi)           # CCW: +Y flank, top, far side, bottom
        seg = [x_bar - x_apex, lA, rho * wrap, lB, pegs_s[0]]
        # self-tightening: handle turns CCW (grip pushed +Y) about a jaw contact P;
        # dL/dtheta > 0 means the attachments pull the loop open (strap tightens)
        uA = (math.sin(phA), -math.cos(phA))         # leg direction from the cap toward A
        uJ = (-math.sin(phB), math.cos(phB))         # leg direction from the cap toward J
        rates = []
        for sgn in (+1, -1):                         # pivot on the +Y or the -Y contact
            dc = R_eff(cap_d) / math.tan(b)
            P = (x_apex - dc * math.cos(b), sgn * dc * math.sin(b))
            vel = lambda Q: (-(Q[1] - P[1]), Q[0] - P[0])
            rates.append(sum(u[0] * v[0] + u[1] * v[1] for u, v in ((uA, vel(A)), (uJ, vel(J)))))
        return sum(seg), math.degrees(wrap), rates

    caps = [p.cap_min, 18, p.ref_cap_d, 22, 24, 28, 30, 32, p.cap_max]
    table = {d: path(d) for d in caps}
    for d, (_, _, (k_up, _)) in table.items():
        if k_up <= 0:
            raise ValueError(f"layout does not self-tighten at {d} mm (check anchor position)")
    L_min, L_max = table[p.cap_min][0], table[p.cap_max][0]
    n0 = math.floor(L_min / p.hole_pitch) - 1
    n1 = math.ceil(L_max / p.hole_pitch) + 1 + 2
    holes = [k * p.hole_pitch for k in range(n0, n1 + 1)]
    strap_len = holes[-1] + p.hole_w / 2 + p.tail

    # beam bending (push F_design at the grip centre, in Y): sigma = M / (h * w^2 / 6)
    F = p.F_design
    w = p.beam_w
    tw = st + 0.8
    h_tunnel = (zs0 - 0.3) + (p.handle_t - (zs0 + p.strap_w + 0.3 + tw / 2))
    sig_root = F * (p.L_handle - x_beam) / (p.handle_t * w * w / 6)
    sig_tunnel = F * (p.L_handle - tunnel_x) / (h_tunnel * w * w / 6)
    key = lambda d: "cap_min" if d == p.cap_min else "cap_max" if d == p.cap_max else (
        "ref" if d == p.ref_cap_d else f"{d:g}")
    return dict(
        params=asdict(p), x_apex=x_apex, x_tip=x_tip, y_tip=y_tip, y_slot=y_slot, x_bar=x_bar,
        y_top=y_top, x_head_end=x_head_end, x_beam=x_beam, tunnel_x=tunnel_x, pegs_s=pegs_s,
        face_J=J0, face_dir=face_dir, face_len=face_len, zs0=zs0,
        path_len={key(d): round(v[0], 2) for d, v in table.items()},
        wrap_deg={key(d): round(v[1], 1) for d, v in table.items()},
        wrap_table_deg={f"{d:g}": round(v[1], 1) for d, v in table.items()},
        tighten_mm_per_rad={key(d): round(v[2][0], 2) for d, v in table.items()},
        tighten_if_pivot_on_minus_y={key(d): round(v[2][1], 2) for d, v in table.items()},
        lever_from_cap_axis={key(d): round(p.L_handle - (x_apex - R_eff(d) / math.sin(b)), 2)
                             for d in (p.cap_min, p.ref_cap_d, p.cap_max)},
        beam_stress_mpa={"F_N": F, "root": round(sig_root, 2), "at_tail_tunnel": round(sig_tunnel, 2)},
        holes=holes, strap_len=strap_len,
    )


# ----------------------------------------------------------------------
# handle
# ----------------------------------------------------------------------

def _pentagon(x0, y0, size, clr, direction=+1):
    """T-bar section (square base + 45 deg roof) as a 2D polygon in the handle XY plane.

    The strap leaves the bar at (x0, y0..y0+t) heading -X; the bar extends to +X,
    and its roof points to +Y (direction=+1).
    """
    s = size
    pts = [(x0 - clr, y0 - clr), (x0 + s + clr, y0 - clr), (x0 + s + clr, y0 + s / 2),
           (x0 + s / 2, y0 + s + clr * 1.414), (x0 - clr, y0 + s / 2)]
    return pts


def build_handle(params: ClampParams = None, **kw):
    p = _p(params, kw)
    pl = plan(p)
    T = p.handle_t
    hw = p.beam_w / 2
    prof = [
        (pl["x_apex"], 0.0),
        (pl["x_tip"], -pl["y_tip"]),
        (pl["x_beam"], -hw),
        (p.L_handle, -hw),
        (p.L_handle, hw),
        (pl["x_beam"], hw),
        (pl["x_head_end"], pl["y_top"]),
        (pl["x_tip"], pl["y_top"]),
        (pl["x_tip"], pl["y_tip"]),
    ]
    body = cq.Workplane("XY").polyline(prof).close().extrude(T)
    grip = cq.Workplane("XY").center(p.L_handle, 0).circle(p.grip_d / 2).extrude(T)
    body = body.union(grip)
    if p.corner_r > 0:
        try:
            body = body.edges("|Z").fillet(p.corner_r)
        except Exception:
            pass                                      # sharp corners are still printable

    zs0 = pl["zs0"]
    # anchor: slot in from the V apex (open top, floor at strap bottom) + T-bar pocket behind it
    pent = _pentagon(pl["x_bar"], pl["y_slot"], p.bar, p.clearance)
    pocket = cq.Workplane("XY").workplane(offset=zs0).polyline(pent).close().extrude(T)
    x0s = pl["x_apex"] - 3.0
    slot = (cq.Workplane("XY").workplane(offset=zs0)
            .center((x0s + pl["x_bar"] + 0.5) / 2, pl["y_slot"] + p.strap_t / 2)
            .rect(pl["x_bar"] + 0.5 - x0s, p.strap_t + 2 * p.clearance).extrude(T))
    body = body.cut(pocket).cut(slot)

    # tunnel through the beam along Y: 2.8 wide, strap_w + 0.6 tall, 45 deg peaked roof
    tw = p.strap_t + 0.8
    z_lo = zs0 - 0.3
    z_hi = zs0 + p.strap_w + 0.3
    tun = (cq.Workplane("XZ")
           .polyline([(pl["tunnel_x"] - tw / 2, z_lo), (pl["tunnel_x"] + tw / 2, z_lo),
                      (pl["tunnel_x"] + tw / 2, z_hi), (pl["tunnel_x"], z_hi + tw / 2),
                      (pl["tunnel_x"] - tw / 2, z_hi)]).close()
           .extrude(p.grip_d, both=True))
    body = body.cut(tun)

    # blade pegs on the head's lower face (horizontal, 45 deg pointed top and bottom)
    zc = zs0 + p.strap_w / 2
    hh, ww = p.peg_h / 2, p.peg_w / 2
    sec = [(-ww, zc - hh + ww), (0, zc - hh), (ww, zc - hh + ww),
           (ww, zc + hh - ww), (0, zc + hh), (-ww, zc + hh - ww)]
    ang = math.degrees(math.atan2(pl["face_dir"][1], pl["face_dir"][0]))
    for sp in pl["pegs_s"]:
        peg = (cq.Workplane("XZ").polyline(sec).close().extrude(p.peg_len + 1.0)   # along -Y
               .translate((0, 1.0, 0))                                            # 1 mm embedded
               .rotate((0, 0, 0), (0, 0, 1), ang)
               .translate((pl["face_J"][0] + pl["face_dir"][0] * sp,
                           pl["face_J"][1] + pl["face_dir"][1] * sp, 0)))
        body = body.union(peg)
    return body.clean()


# ----------------------------------------------------------------------
# strap (print frame: length along +X from the T-bar, width Y, thickness Z)
# ----------------------------------------------------------------------

def build_strap(params: ClampParams = None, **kw):
    p = _p(params, kw)
    pl = plan(p)
    s, W, t = p.bar, p.strap_w, p.strap_t
    band = cq.Workplane("XY").center(pl["strap_len"] / 2, 0).rect(pl["strap_len"], W).extrude(t)
    # T-bar: square base + 45 deg roof, across the full width, at x in [-s, 0]
    bar = (cq.Workplane("XZ").polyline([(-s, 0), (0.01, 0), (0.01, s / 2), (-s / 2, s), (-s, s / 2)])
           .close().extrude(W / 2, both=True))
    strap = band.union(bar)
    # adjustment holes (stadium slots), vertical in print
    pts = [(x, 0) for x in pl["holes"]]
    holes = (cq.Workplane("XY").pushPoints(pts)
             .slot2D(p.hole_h, p.hole_w, angle=90).extrude(t * 3, both=True))
    strap = strap.cut(holes)
    # rounded tail
    strap = strap.edges("|Z").edges(">X").fillet(min(3.0, W / 2 - 0.1))
    return strap.clean()


# ----------------------------------------------------------------------
# assembly (display only)
# ----------------------------------------------------------------------

def _seg_box(P, Q, t, z0, h):
    L = math.dist(P, Q)
    ang = math.degrees(math.atan2(Q[1] - P[1], Q[0] - P[0]))
    return (cq.Workplane("XY").workplane(offset=z0).center(L / 2, 0).rect(L, t).extrude(h)
            .rotate((0, 0, 0), (0, 0, 1), ang).translate((P[0], P[1], 0)))


def assembly(params: ClampParams = None, cap_d=20.0, liner=None, **kw):
    """Handle + strap (wrapped, schematic) + liner around a dummy cap of cap_d.

    The handle is shifted so the strap sits on the liner's height; the cap axis is
    at the origin. Returns [(name, Workplane)].
    """
    p = _p(params, kw)
    pl = plan(p)
    b = math.radians(p.beta_deg)
    R = cap_d / 2 + p.liner_wall
    cx = pl["x_apex"] - (R + p.strap_t / 2) / math.sin(b)   # cap centre in the handle frame
    dz = -pl["zs0"]                                  # strap bottom -> z = 0
    handle = build_handle(p).translate((-cx, 0, dz))
    st, W = p.strap_t, p.strap_w
    rho = R + st / 2
    A = (pl["x_apex"] - cx, 0.0)
    J = (pl["x_tip"] - cx, -pl["y_tip"] - st / 2)
    E = (pl["tunnel_x"] - cx, -p.beam_w / 2 - st / 2)
    phA, _ = _tangent_angle(A, (0, 0), rho, +1)
    phB, _ = _tangent_angle(J, (0, 0), rho, -1)
    wrap = math.degrees((phB - phA) % (2 * math.pi))
    arc = cq.Workplane().add(cq.Solid.makeCylinder(R + st, W, cq.Vector(0, 0, 0),
                                                   cq.Vector(0, 0, 1), wrap))
    arc = arc.cut(cq.Workplane().add(cq.Solid.makeCylinder(R, W))).rotate((0, 0, 0), (0, 0, 1),
                                                                         math.degrees(phA))
    TA = (rho * math.cos(phA), rho * math.sin(phA))
    TB = (rho * math.cos(phB), rho * math.sin(phB))
    Xb = (pl["x_bar"] - cx, 0.0)
    Ex = (E[0], p.beam_w / 2 + st / 2)
    P1 = (Ex[0] + 6, Ex[1])
    F1 = (pl["x_beam"] - cx, -p.beam_w / 2 - st / 2)
    strap = arc
    for P, Q in [(Xb, A), (A, TA), (TB, J), (J, F1), (F1, E), (E, Ex), (Ex, P1)]:
        strap = strap.union(_seg_box(P, Q, st, 0, W))
    parts = [("handle", handle), ("strap", strap)]
    if liner is not None:
        parts.append(("liner", liner))
    cap = cq.Workplane("XY").workplane(offset=-4).circle(cap_d / 2).extrude(W + 6)
    parts.append(("cap", cap))
    return parts


if __name__ == "__main__":
    pl = plan()
    for k in ("path_len", "wrap_table_deg", "tighten_mm_per_rad", "tighten_if_pivot_on_minus_y", "beam_stress_mpa", "lever_from_cap_axis", "strap_len", "tunnel_x", "pegs_s", "face_len"):
        print(f"  {k:20s} {pl[k]}")
    print(f"  holes: {len(pl['holes'])} from {pl['holes'][0]:.1f} to {pl['holes'][-1]:.1f}")
    for name, fn in (("handle", build_handle), ("strap", build_strap)):
        m = fn()
        print(f"{name}: valid={m.val().isValid()} solids={len(m.solids().vals())} "
              f"vol={m.val().Volume():.1f} mm^3")
