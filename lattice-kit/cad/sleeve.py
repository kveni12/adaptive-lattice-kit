r"""Adaptive lattice sleeve: a re-entrant lattice band with two torque wings.

build(params) -> cq.Workplane

The band is a tube (rest bore 14 mm, 3 mm wall, 15 mm tall) with a re-entrant
("bow-tie") honeycomb cut radially through the wall. The pattern is drawn in
the unrolled (s, z) plane at the bore radius r_ref = r_in, where s is arc
length. Every cut is a ruled loft between the same polygon placed at an inner
and an outer radius, scaled in s with the radius, so the cut walls are radial:
strut thickness t is the MINIMUM (at the bore) and grows toward the outside.

Cell skeleton (centerlines), one cell of pitch P = 2*pi*r_ref/n_theta:

        F ________________ D        F, D  top corners      (+-P/2, +hc)
         |\              /|         E     top V centre     (0, hc - d)
         |  \          /  |         A, C  bottom corners   (+-P/2, -hc)
         |    \      /    |         B     bottom V centre  (0, -hc + d)
         |      \  /      |
         |       E        |         d = (P/2) tan(theta)   (re-entrant depth)
         |       B        |
         |      /  \      |         Rows alternate by P/2 so the inclined ribs
         |    /      \    |         of neighbouring rows nest (uniform ribs);
         |  /          \  |         row pitch p_z = 2 hc - d.
        A|/______________\|C

Hoop stretch opens the inclined ribs (hinge-like bending, compliant). The top
and bottom edges of the band are the zig-zag of the end rows, not a solid rim,
so nothing stretch-dominated runs around the circumference. The optional
skew_deg shears the whole pattern (s += (z - z_mid) tan(skew)), which turns the
axial ribs into helices -- a chiral variant for the FEA sweep.

Torque path: each wing is a solid tab fused to a solid outer pad (annular
sector, one cell pitch wide) that is bonded to the lattice's outer skin, so
wing force enters the lattice through a whole cell column.

Printing: axis vertical, bore/pad/wing all vertical walls; the only downward
facing surfaces inside the holes are the inclined ribs, which plan() keeps at
>= 45 deg from horizontal (theta >= 45 deg). Support-free.

plan() is pure arithmetic (no kernel), following bracket_robust.py: it
resolves the derived geometry, checks printability, and returns notes.
"""

import json
import math
from dataclasses import dataclass, asdict, field

import cadquery as cq

MIN_STRUT = 0.8        # 2 perimeters of a 0.4 mm nozzle
MIN_HOLE = 0.8         # smallest opening worth printing
MAX_OVERHANG = 45.0    # deg from vertical, i.e. edges must be >= 45 deg from horizontal
FOOT = 0.4             # flat foot height left under the zig-zag cusps (bed contact)


class SleeveDesignError(ValueError):
    """Raised when the requested lattice cannot be built or printed."""


@dataclass
class SleeveParams:
    bore_d: float = 14.0       # rest inner bore (wall surface, ribs excluded)
    height: float = 15.0       # band height
    wall: float = 3.0          # radial wall thickness
    t: float = 0.8             # strut thickness at the bore (min), >= 0.8
    n_theta: int = 12          # cells around the circumference (even keeps wings symmetric)
    n_z: int = 2               # cell rows
    theta_deg: float = 50.0    # re-entrant rib angle from horizontal (>= 45 for no supports)
    skew_deg: float = 0.0      # chiral shear of the whole pattern (0 = achiral)
    r_w: float = 30.0          # wing tip radius from the axis
    wing_w: float = 5.0        # wing tangential thickness
    pad_t: float = 2.0         # radial thickness of the solid pad under each wing
    pad_cells: float = 1.0     # pad arc width in cell pitches
    bore_ribs: bool = True     # small axial grip ribs on the bore
    rib_h: float = 0.5         # rib protrusion into the bore
    rib_w: float = 0.8         # rib width (tangential)
    n_wings: int = 2

    def to_dict(self):
        return asdict(self)


# ----------------------------------------------------------------------
# plan: pure arithmetic
# ----------------------------------------------------------------------

def plan(p: SleeveParams = None, **kw):
    """Resolve derived lattice geometry and check it. Returns a dict."""
    p = p or SleeveParams()
    if kw:
        p = SleeveParams(**{**asdict(p), **kw})
    notes = []

    if p.t < MIN_STRUT:
        raise SleeveDesignError(f"strut t={p.t} < {MIN_STRUT} mm (0.4 mm nozzle needs 2 lines)")
    if p.theta_deg < 90 - MAX_OVERHANG:
        raise SleeveDesignError(
            f"theta={p.theta_deg} deg: the downward-facing inclined ribs would overhang "
            f"more than {MAX_OVERHANG} deg. Use theta >= {90 - MAX_OVERHANG:g}.")
    if p.n_theta % 2:
        notes.append("n_theta is odd: the second wing pad will not sit on the same rib type")

    r_in = p.bore_d / 2
    r_out = r_in + p.wall
    r_ref = r_in
    P = 2 * math.pi * r_ref / p.n_theta
    th = math.radians(p.theta_deg)
    d = (P / 2) * math.tan(th)
    o = (p.t / 2) / math.cos(th)            # vertical offset of an inclined rib face
    # band height = n_z p_z + d + 2 o - 2 FOOT  ->  solve for p_z
    p_z = (p.height - d - 2 * o + 2 * FOOT) / p.n_z
    hc = (p_z + d) / 2
    hole_gap = 2 * (hc - d - o)             # clear height of a hole at its centre
    hole_w = P - p.t                        # clear width at the bore
    if p_z <= 0 or hole_gap < MIN_HOLE:
        raise SleeveDesignError(
            f"cells too short: hole clear height {hole_gap:.2f} mm < {MIN_HOLE} "
            f"(reduce n_z or theta, or increase n_theta)")
    if hole_w < MIN_HOLE:
        raise SleeveDesignError(f"cells too narrow: hole width {hole_w:.2f} mm (reduce n_theta)")

    # chiral shear: the steeper inclined edge gets shallower; check it
    sk = math.tan(math.radians(p.skew_deg))
    slopes = [abs(math.tan(th) / (1 + math.tan(th) * sk)),
              abs(math.tan(th) / (1 - math.tan(th) * sk)) if abs(1 - math.tan(th) * sk) > 1e-9 else 1e9]
    min_edge_deg = math.degrees(math.atan(min(slopes)))
    if abs(p.skew_deg) > MAX_OVERHANG or min_edge_deg < 90 - MAX_OVERHANG - 1e-6:
        raise SleeveDesignError(
            f"skew={p.skew_deg} deg makes an inclined rib only {min_edge_deg:.1f} deg from horizontal")

    tip_r = p.wing_w / 2
    if p.r_w - tip_r <= r_out + p.pad_t:
        raise SleeveDesignError("r_w too small for the wing to clear the pad")

    z0 = -hc - o + FOOT                      # band bottom, row 0 centred at z = 0
    z1 = (p.n_z - 1) * p_z + hc + o - FOOT   # band top
    return dict(
        params=asdict(p), notes=notes,
        r_in=r_in, r_out=r_out, r_ref=r_ref, pitch_s=P, d=d, o=o, p_z=p_z, hc=hc,
        hole_gap=hole_gap, hole_w_bore=hole_w, hole_w_outer=hole_w * r_out / r_in,
        strut_t_outer=p.t * r_out / r_in, min_edge_deg=min_edge_deg,
        z0=z0, z1=z1, band_h=z1 - z0, skew_tan=sk,
        pad_span_deg=360.0 / p.n_theta * p.pad_cells,
        wing_angles_deg=[180.0 / p.n_theta + k * 360.0 / p.n_wings for k in range(p.n_wings)],
    )


# ----------------------------------------------------------------------
# 2D pattern in the unrolled (s, z) plane at r_ref
# ----------------------------------------------------------------------

def _line_isect(p1, d1, p2, d2):
    den = d1[0] * d2[1] - d1[1] * d2[0]
    t = ((p2[0] - p1[0]) * d2[1] - (p2[1] - p1[1]) * d2[0]) / den
    return (p1[0] + t * d1[0], p1[1] + t * d1[1])


def offset_polygon(pts, dist):
    """Mitred inward offset of a CCW simple polygon by dist (no vanishing edges)."""
    n = len(pts)
    lines = []
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L                  # left normal = inward for CCW
        lines.append(((a[0] + nx * dist, a[1] + ny * dist), (dx, dy)))
    return [_line_isect(*lines[i - 1], *lines[i]) for i in range(n)]


def _shear(pts, pl, z_mid):
    k = pl["skew_tan"]
    return [(s + (z - z_mid) * k, z) for s, z in pts]


def pattern(pl):
    """All cut polygons in (s, z), s measured from theta=0 at r_ref.

    Returns dict(holes=[...], notches=[...], ribs=[...], skeleton=[...]),
    each a list of polygons (lists of (s, z)). Useful for the FEA unit cell.
    """
    P, d, hc, o, p_z = pl["pitch_s"], pl["d"], pl["hc"], pl["o"], pl["p_z"]
    t = pl["params"]["t"]
    n_t, n_z = pl["params"]["n_theta"], pl["params"]["n_z"]
    z_mid = (pl["z0"] + pl["z1"]) / 2
    holes, notches, ribs, skel = [], [], [], []

    for j in range(n_z):
        zc = j * p_z
        shift = (j % 2) * P / 2
        for i in range(n_t):
            sc = i * P + shift
            # CCW skeleton hexagon A B C D E F
            hexa = [(sc - P / 2, zc - hc), (sc, zc - hc + d), (sc + P / 2, zc - hc),
                    (sc + P / 2, zc + hc), (sc, zc + hc - d), (sc - P / 2, zc + hc)]
            skel.append(_shear(hexa, pl, z_mid))
            holes.append(_shear(offset_polygon(hexa, t / 2), pl, z_mid))
            # bore rib on this cell's left vertical rib
            rw = pl["params"]["rib_w"] / 2
            ribs.append(_shear([(sc - P / 2 - rw, zc - hc), (sc - P / 2 + rw, zc - hc),
                                (sc - P / 2 + rw, zc + hc), (sc - P / 2 - rw, zc + hc)], pl, z_mid))

    # edge notches: everything outside the end rows' zig-zag ribs.
    tanth = d / (P / 2)
    gap = min(0.1, 0.5 * FOOT / tanth)          # keeps neighbouring tools apart (in air)
    far = 3.0
    for edge in ("bottom", "top"):
        j = 0 if edge == "bottom" else n_z - 1
        zc = j * p_z
        shift = (j % 2) * P / 2
        for i in range(n_t):
            sc = i * P + shift
            xl, xr = sc - P / 2 + gap, sc + P / 2 - gap
            if edge == "bottom":
                zl = zc - hc - o + gap * tanth         # bottom rib face (offset down by o)
                poly = [(xl, pl["z0"] - far), (xr, pl["z0"] - far), (xr, zl),
                        (sc, zc - hc + d - o), (xl, zl)]
            else:
                zl = zc + hc + o - gap * tanth
                poly = [(xl, zl), (sc, zc + hc - d + o), (xr, zl),
                        (xr, pl["z1"] + far), (xl, pl["z1"] + far)]
            notches.append(_shear(poly, pl, z_mid))
    return dict(holes=holes, notches=notches, ribs=ribs, skeleton=skel)


# ----------------------------------------------------------------------
# 3D
# ----------------------------------------------------------------------

def _radial_prism(poly, r_ref, R1, R2):
    """Ruled loft of an (s, z) polygon between planes at radius R1 and R2.

    The polygon is centred on its mean angle; each vertex lies on the ray at
    angle s / r_ref, so all side faces are radial.
    """
    sc = sum(s for s, _ in poly) / len(poly)
    phi0 = sc / r_ref
    u = cq.Vector(math.cos(phi0), math.sin(phi0), 0)
    v = cq.Vector(-math.sin(phi0), math.cos(phi0), 0)
    wires = []
    for R in (R1, R2):
        pts = [u * R + v * (R * math.tan((s - sc) / r_ref)) + cq.Vector(0, 0, z) for s, z in poly]
        wires.append(cq.Wire.makePolygon(pts, close=True))
    return cq.Solid.makeLoft(wires, ruled=True)


def build_band(pl):
    """Lattice band only (no wings): tube + bore ribs - radial cuts."""
    pr = pl["params"]
    r_in, r_out, r_ref = pl["r_in"], pl["r_out"], pl["r_ref"]
    z0, z1 = pl["z0"], pl["z1"]
    pat = pattern(pl)

    tube = (cq.Workplane("XY").workplane(offset=z0)
            .circle(r_out).circle(r_in).extrude(z1 - z0))

    r_cut_in = r_in - 0.6
    if pr["bore_ribs"] and pr["rib_h"] > 0:
        r_cut_in = r_in - pr["rib_h"] - 0.6
        ribs = [_radial_prism(poly, r_ref, r_in - pr["rib_h"], r_in + 0.3) for poly in pat["ribs"]]
        # clip ribs to the band height
        clip = cq.Solid.makeCylinder(r_out, z1 - z0, cq.Vector(0, 0, z0))
        rib_c = cq.Compound.makeCompound(ribs).intersect(clip)
        tube = tube.union(cq.Workplane().add(rib_c))

    tools = [_radial_prism(poly, r_ref, r_cut_in, r_out + 0.5)
             for poly in pat["holes"] + pat["notches"]]
    return tube.cut(cq.Workplane().add(cq.Compound.makeCompound(tools)))


def build_wings(pl):
    pr = pl["params"]
    r_out, z0, H = pl["r_out"], pl["z0"], pl["band_h"]
    span = pl["pad_span_deg"]
    tip = pr["wing_w"] / 2
    x_tip = pr["r_w"] - tip
    solids = []
    for ang in pl["wing_angles_deg"]:
        outer = cq.Solid.makeCylinder(r_out + pr["pad_t"], H, cq.Vector(0, 0, z0),
                                      cq.Vector(0, 0, 1), span)
        inner = cq.Solid.makeCylinder(r_out - 0.2, H, cq.Vector(0, 0, z0))
        pad = cq.Workplane().add(outer).cut(cq.Workplane().add(inner))
        pad = pad.rotate((0, 0, 0), (0, 0, 1), -span / 2)          # centre the sector on +X
        x_root = r_out + pr["pad_t"] / 2
        wing = (cq.Workplane("XY").workplane(offset=z0)
                .center((x_root + x_tip) / 2, 0).rect(x_tip - x_root, pr["wing_w"]).extrude(H)
                .union(cq.Workplane("XY").workplane(offset=z0).center(x_tip, 0)
                       .circle(tip).extrude(H)))
        part = pad.union(wing).rotate((0, 0, 0), (0, 0, 1), ang)
        solids.append(part)
    out = solids[0]
    for s in solids[1:]:
        out = out.union(s)
    return out


def build(params: SleeveParams = None, **kw):
    """Full sleeve: lattice band + pads + wings, as one solid."""
    pl = plan(params, **kw)
    band = build_band(pl)
    return band.union(build_wings(pl)).clean()


def write_params(path, params: SleeveParams = None):
    """Defaults plus derived geometry, for the FEA step."""
    pl = plan(params)
    out = {k: v for k, v in pl.items() if k != "notes"}
    out["units"] = "mm, deg"
    out["notes"] = pl["notes"] + [
        "pattern is defined at r_ref = r_in (bore); s = arc length at r_ref",
        "cuts are radial: in-plane s-dimensions scale with r / r_ref through the wall",
        "theta_deg = re-entrant rib angle from the hoop (s) direction",
        "row j centred at z = j*p_z (before shear), shifted by (j%2)*pitch_s/2",
    ]
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    return out


if __name__ == "__main__":
    import time
    t0 = time.time()
    pl = plan()
    for k in ("pitch_s", "p_z", "hc", "d", "hole_gap", "hole_w_bore", "band_h"):
        print(f"  {k:12s} {pl[k]:.3f}")
    m = build()
    s = m.val()
    print(f"sleeve: valid={s.isValid()} solids={len(m.solids().vals())} "
          f"vol={s.Volume():.1f} mm^3  ({time.time() - t0:.1f} s)")
