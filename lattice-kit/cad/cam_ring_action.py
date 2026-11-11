"""Three-step "how it is used" renders of the camming ring on the modelled 20 mm serum bottle (CAD, not a
photo). Same camera and scale as action_renders.py. Run with the fenicsx-sim env:

    ../../../fenicsx-sim/env/bin/python cam_ring_action.py

Writes ../figures/slide_camring_step1.png .. step3.png (3/4 view) and slide_camring_step1_top.png .. (top
view with the top plate hidden, so the lobes show):
  1. bottle in the stabilizer, ring held above it with the lobes sprung fully in (no cap yet)
  2. ring pushed down over the cap: the cap has pushed the lobes open until they sit on it
  3. ring twisted counter-clockwise (arrow): the lobes cam in, grip, and the cap turns and rises
The twist is drawn as 30 deg so it can be seen; the lobes lock within 1 deg (sim/twist_grip).
"""
import math

import cadquery as cq

import cam_ring as cr
import stabilizer as stab_mod
from slide_renders import render

CAP_D = 20.0
CAP_TOP = 16.0          # bottle frame: cap z = -6..16, as in action_renders.py
HALF_MM = 78.0
COLS = {"top": "#C9CED6", "bottom": "#AEB4BE", "lobe": "#E9A23B", "cap": "#2B2F36",
        "bottle": "#DCE4EC", "stabilizer": "#C9CED6", "arrow": "#C2410C"}


def bottle():
    cap = cq.Workplane("XY").workplane(offset=-6).circle(CAP_D / 2).extrude(22).faces(">Z").edges().fillet(1.5)
    neck = cq.Workplane("XY").workplane(offset=-10).circle(8).extrude(4)
    shoulder = (cq.Workplane("XY").workplane(offset=-20).circle(17)
                .workplane(offset=10).circle(8).loft())
    body = cq.Workplane("XY").workplane(offset=-85).circle(17).extrude(65).faces("<Z").edges().fillet(2)
    return cap, body.union(shoulder).union(neck)


def ring(p, pose_d, dz, turn_deg=0.0, show_top=True):
    """Ring with lobes posed for a cap of pose_d; its top plate underside at z = dz, turned about z."""
    out = []
    for name, w in cr.assembly(p, cap_d=pose_d):
        if name == "top" and not show_top:
            continue
        w = w.rotate((0, 0, 0), (0, 0, 1), turn_deg).translate((0, 0, dz))
        out.append((w, COLS["lobe"] if name.startswith("lobe") else COLS[name]))
    return out


def arrow(r, z, a0, sweep):
    """Curved arrow round the z axis at radius r, height z, from angle a0 sweeping CCW (top view)."""
    tube = (cq.Workplane("XZ").center(r, z).circle(1.6)
            .revolve(sweep, (-r, 0, 0), (-r, 1, 0)).rotate((0, 0, 0), (0, 0, 1), a0))
    a1 = math.radians(a0 + sweep)
    tip = cq.Vector(r * math.cos(a1), r * math.sin(a1), z)
    tan = cq.Vector(-math.sin(a1), math.cos(a1), 0)
    head = cq.Solid.makeCone(4.0, 0.0, 9.0, tip, tan)
    return tube.union(cq.Workplane("XY").add(head))


def main():
    p = cr.CamRingParams()
    cap, glass = bottle()
    stab = stab_mod.build().translate((0, 0, -85 - 3))
    base = [(glass, COLS["bottle"]), (stab, COLS["stabilizer"])]
    seated = CAP_TOP                       # top plate underside on the cap top
    steps = [
        base + [(cap, COLS["cap"])] + ring(p, p.cap_min, seated + 20.0),
        base + [(cap, COLS["cap"])] + ring(p, CAP_D, seated),
        base + [(cap.rotate((0, 0, 0), (0, 0, 1), 30).translate((0, 0, 2.0)), COLS["cap"])]
        + ring(p, CAP_D, seated + 2.0, 30.0)
        + [(arrow(p.plate_r + 8.0, seated + 2.0 + p.plate_t + 6.0, 200.0, 110.0), COLS["arrow"])],
    ]
    for i, items in enumerate(steps, 1):
        print(render(items, f"camring_step{i}", half_mm=HALF_MM))
    # top views, top plate hidden, so the lobes show: sprung in / seated on the cap / twisted
    tops = [ring(p, p.cap_min, 0.0, show_top=False),
            [(cap, COLS["cap"])] + ring(p, CAP_D, seated, show_top=False),
            [(cap.rotate((0, 0, 0), (0, 0, 1), 30), COLS["cap"])] + ring(p, CAP_D, seated, 30.0, show_top=False)
            + [(arrow(p.plate_r + 8.0, seated + 6.0, 200.0, 110.0), COLS["arrow"])]]
    for i, items in enumerate(tops, 1):
        print(render(items, f"camring_step{i}_top", elev=89.9, half_mm=HALF_MM))


if __name__ == "__main__":
    main()
