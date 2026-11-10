"""Three-step "how it is used" renders on a modelled 20 mm serum bottle (CAD, not a photo). Same camera and
scale in every step. Run with the fenicsx-sim env:

    ../../../fenicsx-sim/env/bin/python action_renders.py

Writes ../figures/slide_action_step1.png .. slide_action_step3.png:
  1. the bottle stands in the body stabilizer
  2. the lattice liner is slipped onto the cap
  3. the strap is wrapped and the handle fitted; pushing the handle end turns the cap
The bottle (34 mm body, 20 mm cap) is a stand-in shape, not a scanned product.
"""
import cadquery as cq

import sleeve as sleeve_mod
import stabilizer as stab_mod
import strap_clamp as clamp_mod
from slide_renders import render

CAP_D = 20.0
HALF_MM = 78.0
COLS = {"handle": "#E9A23B", "strap": "#2F6FA8", "liner": "#8CC7A1", "cap": "#2B2F36",
        "bottle": "#DCE4EC", "stabilizer": "#C9CED6"}


def bottle():
    """Serum-style bottle in the clamp's frame: cap axis on z, strap band at z = 0..15."""
    cap = cq.Workplane("XY").workplane(offset=-6).circle(CAP_D / 2).extrude(22).faces(">Z").edges().fillet(1.5)
    neck = cq.Workplane("XY").workplane(offset=-10).circle(8).extrude(4)
    shoulder = (cq.Workplane("XY").workplane(offset=-20).circle(17)
                .workplane(offset=10).circle(8).loft())
    body = cq.Workplane("XY").workplane(offset=-85).circle(17).extrude(65).faces("<Z").edges().fillet(2)
    return cap, body.union(shoulder).union(neck)


cap, glass = bottle()
stab = stab_mod.build().translate((0, 0, -85 - 3))          # 3 mm floor: the bottle stands on it
liner = sleeve_mod.build(sleeve_mod.SleeveParams(), bore_d=CAP_D)
asm = dict(clamp_mod.assembly(clamp_mod.ClampParams(), cap_d=CAP_D, liner=liner))
base = [(glass, COLS["bottle"]), (cap, COLS["cap"]), (stab, COLS["stabilizer"])]
steps = [base,
         base + [(liner, COLS["liner"])],
         base + [(liner, COLS["liner"]), (asm["strap"], COLS["strap"]), (asm["handle"], COLS["handle"])]]
for i, items in enumerate(steps, 1):
    print(render(items, f"action_step{i}", half_mm=HALF_MM))
