"""Printable sled for the friction test (data/FRICTION_TEST.md). Run with the fenicsx-sim env:

    ../../fenicsx-sim/env/bin/python design_tool/friction_pad.py

Writes design_tool/out/friction_pad.stl / .step. Print one in PLA and one in TPU 95A, flat as exported.

The block is 30 mm long (X, the sliding direction) x 12 mm (Y) x 15 mm tall (Z, as printed). The test face is
the side wall at y = 0: like the cam lobe's working edge, it is a vertical printed wall whose perimeters run
along the sliding direction. In the test the block lies on that face across the top of a cap lying on its
side, with the cap axis along the block's Z, so it touches the cap along a 15 mm line, as a lobe does.
A 3 mm vertical hole near one end takes the string to the force gauge; a 4 mm square, 4 mm deep pocket in the
opposite side face (the top, in the test) centres the weight over the contact.
"""
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cad"))
from build_all import check, export  # noqa: E402
import build_all  # noqa: E402

L, Wd, H = 30.0, 12.0, 15.0


def build():
    b = cq.Workplane("XY").box(L, Wd, H, centered=(True, False, False))
    b = b.edges("|Z").fillet(1.0)
    hook = cq.Workplane("XY").center(L / 2 - 4.0, Wd / 2).circle(1.5).extrude(H)          # string to the gauge
    loop = cq.Workplane("XZ").workplane(offset=-Wd).center(0, H / 2).rect(4.0, 4.0).extrude(4.0)   # weight
    return b.cut(hook).cut(loop)


if __name__ == "__main__":
    build_all.OUT = os.path.join(HERE, "out")
    os.makedirs(build_all.OUT, exist_ok=True)
    wp = build()
    check("friction_pad", wp)
    print(export("friction_pad", wp))
