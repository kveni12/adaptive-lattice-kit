"""Pump topper: a broad palm pad that presses onto a pump actuator.

build(params) -> cq.Workplane

Modelled in PRINT orientation: the flat palm face is on the bed (z = 0) and
the socket points up. In use it is flipped, the socket goes down over the
actuator and the palm presses the >= 40 mm pad.

  - palm plate: disc, flat face down, 45 deg chamfer on the bed edge
  - socket: boss with a bore slightly under the actuator diameter (TPU press
    fit), a 45 deg entry chamfer and a small 45/45 snap bead just inside the
    rim, and a full-depth slot for the pump's side spout
  - a 45 deg conical gusset where the boss meets the plate
  - radial stiffening ribs (vertical walls with a sloping top) so the TPU
    plate does not just fold around the socket

Every downward-facing surface is a 45 deg chamfer or the bead's 45 deg lower
face, so it prints without supports.
"""

import math
from dataclasses import dataclass, asdict

import cadquery as cq


@dataclass
class TopperParams:
    act_d: float = 12.0        # actuator diameter (10-14)
    act_h: float = 8.0         # actuator height
    interference: float = 0.2  # bore = act_d - interference (TPU press fit)
    palm_d: float = 45.0       # palm pad diameter (>= 40)
    plate_t: float = 3.0       # pad thickness
    socket_wall: float = 2.4   # socket wall
    socket_depth: float = 0.0  # 0 -> act_h - 1
    bead: float = 0.4          # snap bead protrusion (0 = plain press fit)
    spout_w: float = 5.0       # side slot for the spout (0 = none)
    n_ribs: int = 6
    rib_t: float = 1.6
    gusset: float = 2.0        # 45 deg cone at the boss root

    def to_dict(self):
        return asdict(self)


def build(params: TopperParams = None, **kw):
    p = params or TopperParams()
    if kw:
        p = TopperParams(**{**asdict(p), **kw})
    if p.palm_d < 40.0:
        raise ValueError("palm_d must be >= 40 mm (palm press surface)")

    depth = p.socket_depth or (p.act_h - 1.0)
    r_bore = (p.act_d - p.interference) / 2
    r_boss = r_bore + p.socket_wall
    R = p.palm_d / 2
    T = p.plate_t
    top = T + depth

    plate = (cq.Workplane("XY").circle(R).extrude(T)
             .faces("<Z").edges().chamfer(0.6))
    boss = cq.Workplane("XY").workplane(offset=T - 0.01).circle(r_boss).extrude(depth + 0.01)
    body = plate.union(boss)

    # 45 deg gusset cone at the root
    g = cq.Solid.makeCone(r_boss + p.gusset, r_boss - 0.01, p.gusset + 0.01,
                          cq.Vector(0, 0, T - 0.01))
    body = body.union(cq.Workplane().add(g))

    # radial ribs: vertical walls, top slopes from boss top-ish down to the rim
    rib_top = T + 0.75 * depth
    rib_end = R - 2.0
    for k in range(p.n_ribs):
        ang = 180.0 / p.n_ribs + k * 360.0 / p.n_ribs     # keeps the spout slot (0 deg) clear
        prof = (cq.Workplane("XZ")
                .polyline([(r_boss - 0.5, T - 0.01), (rib_end, T - 0.01),
                           (rib_end, T + 0.8), (r_boss - 0.5, rib_top)]).close()
                .extrude(p.rib_t / 2, both=True))
        body = body.union(prof.rotate((0, 0, 0), (0, 0, 1), ang))

    # bore (blind, from the top), entry chamfer
    bore = cq.Workplane("XY").workplane(offset=T).circle(r_bore).extrude(depth + 1)
    body = body.cut(bore)
    ch = min(0.8, p.socket_wall / 2)
    cone = cq.Solid.makeCone(r_bore, r_bore + ch + 0.5, ch + 0.5,
                             cq.Vector(0, 0, top - ch))
    body = body.cut(cq.Workplane().add(cone))

    # snap bead: 45/45 triangular ring just below the entry chamfer
    if p.bead > 0:
        b = p.bead
        zb = top - ch - 0.3 - b        # bead centre height
        ring = (cq.Workplane("XZ")
                .polyline([(r_bore + 0.05, zb - b), (r_bore - b, zb), (r_bore + 0.05, zb + b)])
                .close().revolve(360, (0, 0, 0), (0, 1, 0)))
        body = body.union(ring)

    # spout slot: full socket depth on +X, through boss wall, gusset and ribs nearby
    if p.spout_w > 0:
        L = r_boss + p.gusset + 1.0
        slot = (cq.Workplane("XY").workplane(offset=T)
                .center(L / 2, 0).rect(L, p.spout_w).extrude(depth + 1))
        body = body.cut(slot)
    return body.clean()


if __name__ == "__main__":
    m = build()
    s = m.val()
    print(f"topper: valid={s.isValid()} solids={len(m.solids().vals())} vol={s.Volume():.1f} mm^3")
