"""Body stabilizer: a weighted cradle that holds a container upright on a table.

build(params) -> cq.Workplane

A cup with a bore sized to the container body (body_d + clearance), a wide flat
foot flange so it sits on the table and resists tipping while the other hand
turns the cap, vertical grip ribs around the outside, small internal crush ribs
that take up the clearance (PLA), a finger notch in the rim to lift the
container out, and a push-out hole in the floor.

Printing: foot down, axis vertical. The bore and the finger notch open upward,
all ribs are vertical, the flange top is chamfered (upward-facing). The only
downward-facing feature is a 45 deg chamfer on the bottom outer edge
(elephant-foot relief). Support-free.
"""

import math
from dataclasses import dataclass, asdict

import cadquery as cq


@dataclass
class StabilizerParams:
    body_d: float = 35.0       # container body diameter (20-50)
    clearance: float = 0.6     # diametral clearance before crush ribs
    wall: float = 3.0          # cup wall thickness
    cup_h: float = 28.0        # total height (foot bottom to rim)
    floor_t: float = 3.0       # floor thickness
    foot_extra: float = 14.0   # foot flange radius beyond the cup wall
    foot_h: float = 5.0        # flange height
    n_grip: int = 0            # outer grip ribs (0 -> auto, ~one per 6 mm of circumference)
    grip_d: float = 2.4        # grip rib diameter (half-round ribs)
    n_crush: int = 6           # internal crush ribs
    crush_h: float = 0.5       # crush rib protrusion (radial)
    notch_w: float = 14.0      # finger notch width in the rim
    notch_depth: float = 10.0  # finger notch depth from the rim
    push_hole_d: float = 0.0   # floor hole (0 -> auto, 0.35 body_d capped 14)

    def to_dict(self):
        return asdict(self)


def build(params: StabilizerParams = None, **kw):
    p = params or StabilizerParams()
    if kw:
        p = StabilizerParams(**{**asdict(p), **kw})
    if not 15.0 <= p.body_d <= 60.0:
        raise ValueError(f"body_d={p.body_d} outside the supported 15-60 mm range")

    r_bore = (p.body_d + p.clearance) / 2
    r_cup = r_bore + p.wall
    r_foot = r_cup + p.foot_extra
    H = p.cup_h

    cup = cq.Workplane("XY").circle(r_cup).extrude(H)
    foot = (cq.Workplane("XY").circle(r_foot).extrude(p.foot_h)
            .faces(">Z").edges().chamfer(min(2.0, p.foot_h - 1.0))   # upward-facing
            )
    body = foot.union(cup)
    # 45 deg relief on the bottom outer edge (downward-facing, 45 deg is OK)
    body = body.faces("<Z").edges().chamfer(0.6)

    # outer grip: half-round vertical ribs from the flange to near the rim
    n_grip = p.n_grip or max(12, int(round(2 * math.pi * r_cup / 6.0)))
    rib_z0, rib_h = p.foot_h - 0.5, H - p.foot_h - 1.5
    ribs = (cq.Workplane("XY").workplane(offset=rib_z0)
            .polarArray(r_cup, 0, 360, n_grip).circle(p.grip_d / 2).extrude(rib_h))
    body = body.union(ribs)

    # bore and floor
    bore = cq.Workplane("XY").workplane(offset=p.floor_t).circle(r_bore).extrude(H)
    body = body.cut(bore)

    # crush ribs inside: thin vertical bars, embedded 0.3 mm in the wall
    if p.n_crush and p.crush_h > 0:
        w = 1.2
        cr = (cq.Workplane("XY").workplane(offset=p.floor_t)
              .polarArray(r_bore + 0.3 - p.crush_h / 2, 0, 360, p.n_crush)
              .rect(p.crush_h + 0.6, w).extrude(H - p.floor_t - 2.0))
        body = body.union(cr)

    # finger notch: U slot down from the rim on -Y (rounded bottom, opens upward)
    nw = min(p.notch_w, 0.8 * p.body_d)
    nd = min(p.notch_depth, H - p.floor_t - 4.0)
    zc = H - nd + nw / 2
    L = r_foot + 2
    notch = cq.Workplane().add(cq.Solid.makeCylinder(nw / 2, L, cq.Vector(0, 0, zc),
                                                     cq.Vector(0, -1, 0)))
    notch = notch.union(cq.Workplane("XY").workplane(offset=zc)
                        .center(0, -L / 2).rect(nw, L).extrude(H - zc + 1))
    body = body.cut(notch)

    # push-out hole
    ph = p.push_hole_d or min(14.0, 0.35 * p.body_d)
    body = body.cut(cq.Workplane("XY").circle(ph / 2).extrude(p.floor_t * 3, both=True))
    return body.clean()


if __name__ == "__main__":
    m = build()
    s = m.val()
    print(f"stabilizer: valid={s.isValid()} solids={len(m.solids().vals())} vol={s.Volume():.1f} mm^3")
