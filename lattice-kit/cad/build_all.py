"""Build the three kit parts with defaults, check, export, render, report mass.

    python build_all.py

  cad/out/<part>.step, <part>.stl     exact B-rep + print mesh
  cad/sleeve_params.json              sleeve defaults + derived lattice geometry (FEA input)
  ../figures/cad_<part>.png           renders (+ sleeve close-up, unrolled pattern)
  cad/out/summary.json                volumes, masses, checks

Rendering: the reference folder's breprender.py needs numba, which this env
does not have, so this uses pyvista offscreen with the same recipe: per-face
tessellation (hard edges kept), grey glossy shading, and the true B-rep edges
drawn on top as dark lines, Z-up camera at azim 40 / elev 25.

As in export_bracket.py, the cached triangulation is cleared (BRepTools.Clean_s)
before each tessellation so the STL tolerance is actually applied.
"""

import json
import math
import os
import sys
import time

import numpy as np
import cadquery as cq
from cadquery import exporters
from OCP.BRepTools import BRepTools

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import sleeve as sleeve_mod                      # noqa: E402
import stabilizer as stab_mod                    # noqa: E402
import pump_topper as topper_mod                 # noqa: E402

OUT = os.path.join(HERE, "out")
FIG = os.path.normpath(os.path.join(HERE, "..", "figures"))

RHO = {"TPU": 1.21, "PLA": 1.24}                 # g/cm^3
STL_TOL = (0.02, 0.1)                            # linear (mm), angular (rad)
SHELL_T = 1.2                                    # ~3 perimeters / top-bottom skin for the infill estimate


# ----------------------------------------------------------------------
# checks / export
# ----------------------------------------------------------------------

def check(name, wp, expect_single=True):
    vals = wp.solids().vals()
    s = wp.val()
    ok_valid = all(v.isValid() for v in vals)
    ok_single = (len(vals) == 1) if expect_single else True
    print(f"  [{name}] valid={ok_valid}  solids={len(vals)}"
          f"{'' if ok_single else '  <-- expected 1'}")
    if not (ok_valid and ok_single):
        raise RuntimeError(f"{name}: geometry check failed")
    return s


def export(name, wp):
    os.makedirs(OUT, exist_ok=True)
    step = os.path.join(OUT, f"{name}.step")
    stl = os.path.join(OUT, f"{name}.stl")
    exporters.export(wp, step)
    BRepTools.Clean_s(wp.val().wrapped)
    exporters.export(wp, stl, tolerance=STL_TOL[0], angularTolerance=STL_TOL[1])
    return step, stl


def mass_report(name, s, material, infill=None):
    V = s.Volume()                               # mm^3
    A = s.Area()                                 # mm^2
    m100 = V / 1000 * RHO[material]
    row = dict(part=name, material=material, volume_mm3=round(V, 1),
               area_mm2=round(A, 1), mass_g_solid=round(m100, 2))
    if infill is not None:
        v_shell = min(V, A * SHELL_T)            # conservative: SHELL_T of skin under all area
        m_inf = (v_shell + infill * (V - v_shell)) / 1000 * RHO[material]
        row[f"mass_g_{int(infill * 100)}pct_infill_est"] = round(m_inf, 2)
    return row


# ----------------------------------------------------------------------
# rendering (pyvista offscreen)
# ----------------------------------------------------------------------

def _polydata(shape, tol):
    import pyvista as pv
    BRepTools.Clean_s(shape.wrapped)
    verts, tris = shape.tessellate(tol, 0.2)
    V = np.asarray([v.toTuple() for v in verts], dtype=float)
    F = np.hstack([np.full((len(tris), 1), 3), np.asarray(tris)]).ravel()
    return pv.PolyData(V, F)


def _edges(shape, diag):
    import pyvista as pv
    pts, lines, off = [], [], 0
    for e in shape.Edges():
        try:
            L = e.Length()
        except Exception:
            continue
        if L < 1e-6:
            continue
        n = int(np.clip(L / diag * 300, 2, 200))
        try:
            P = np.array([e.positionAt(t).toTuple() for t in np.linspace(0, 1, n + 1)])
        except Exception:
            continue
        pts.append(P)
        lines.append(np.r_[len(P), np.arange(off, off + len(P))])
        off += len(P)
    if not pts:
        return None
    return pv.PolyData(np.vstack(pts), lines=np.hstack(lines))


def render(wp, path, azim=40.0, elev=25.0, zoom=1.0, focus=None, size=(1400, 1050),
           color="#b9bec6", edges=True, title=None):
    import pyvista as pv
    pv.OFF_SCREEN = True
    shape = wp.val() if isinstance(wp, cq.Workplane) else wp
    bb = shape.BoundingBox()
    c = np.array([(bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2])
    diag = bb.DiagonalLength
    mesh = _polydata(shape, diag * 3e-4)

    pl = pv.Plotter(off_screen=True, window_size=size, lighting="none")
    pl.set_background("#f6f6f4")
    pl.add_mesh(mesh, color=color, smooth_shading=True, split_sharp_edges=True,
                feature_angle=35, specular=0.35, specular_power=25, ambient=0.18,
                diffuse=0.8, pbr=False)
    if edges:
        ed = _edges(shape, diag)
        if ed is not None:
            pl.add_mesh(ed, color="#2a2d33", line_width=1.2)
    # key light near the camera + dim fill (same idea as breprender)
    pl.add_light(pv.Light(light_type="headlight", intensity=0.75))
    pl.add_light(pv.Light(position=(c[0] - diag, c[1] - diag, c[2] + 2 * diag),
                          focal_point=tuple(c), intensity=0.35))
    f = np.array(focus) if focus is not None else c
    az, el = math.radians(azim), math.radians(elev)
    dist = (diag / 2) / math.tan(math.radians(30) / 2) * 0.78 / zoom
    eye = f + dist * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    pl.camera_position = [tuple(eye), tuple(f), (0, 0, 1)]
    pl.camera.view_angle = 30
    if title:
        pl.add_text(title, position="upper_left", font_size=11, color="#33363c")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pl.screenshot(path)
    pl.close()
    return path


def plot_pattern(pl_, path):
    """Unrolled lattice pattern at the bore radius (what the FEA unit cell uses)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Rectangle
    pat = sleeve_mod.pattern(pl_)
    circ = 2 * math.pi * pl_["r_ref"]
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.add_patch(Rectangle((0, pl_["z0"]), circ, pl_["band_h"], color="#9aa3ad", zorder=0))
    for key, col in (("holes", "white"), ("notches", "white")):
        for poly in pat[key]:
            for shift in (-circ, 0, circ):
                ax.add_patch(Polygon([(s + shift, z) for s, z in poly], closed=True,
                                     facecolor=col, edgecolor="none", zorder=1))
    for poly in pat["skeleton"]:
        xs = [s for s, _ in poly] + [poly[0][0]]
        zs = [z for _, z in poly] + [poly[0][1]]
        ax.plot(xs, zs, lw=0.5, color="#c0392b", zorder=2)
    ax.set_xlim(0, circ)
    ax.set_ylim(pl_["z0"] - 0.5, pl_["z1"] + 0.5)
    ax.set_aspect("equal")
    ax.set_xlabel("s = arc length at bore (mm)")
    ax.set_ylabel("z (mm)")
    pr = pl_["params"]
    ax.set_title(f"Sleeve lattice, unrolled at r = {pl_['r_ref']:.1f} mm: n_theta={pr['n_theta']}, "
                 f"n_z={pr['n_z']}, theta={pr['theta_deg']:g} deg, t={pr['t']:g} mm "
                 f"(red = rib centrelines)", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


# ----------------------------------------------------------------------
# main
# ----------------------------------------------------------------------

def main():
    t_all = time.time()
    rows, checks = [], {}

    # ---------------- sleeve ----------------
    t0 = time.time()
    sp = sleeve_mod.SleeveParams()
    pl_ = sleeve_mod.plan(sp)
    sl = sleeve_mod.build(sp)
    print(f"sleeve built in {time.time() - t0:.1f} s")
    s = check("sleeve", sl)
    # wing tip radius: farthest point of the solid from the Z axis
    BRepTools.Clean_s(s.wrapped)
    verts, _ = s.tessellate(0.01, 0.05)
    r_max = max(math.hypot(v.x, v.y) for v in verts)
    bb = s.BoundingBox()
    r_bb = max(abs(bb.xmin), abs(bb.xmax), abs(bb.ymin), abs(bb.ymax))
    tip_ok = abs(r_max - sp.r_w) < 0.05
    print(f"  [sleeve] wing tip r = {r_max:.3f} mm (bbox {r_bb:.3f}); target r_w = {sp.r_w}"
          f"  {'OK' if tip_ok else '<-- MISMATCH'}")
    if not tip_ok:
        raise RuntimeError("wing tip radius mismatch")
    checks["sleeve"] = dict(valid=True, single_solid=True, wing_tip_r=round(r_max, 3))
    for n in pl_["notes"]:
        print(f"  note: {n}")
    export("sleeve", sl)
    rows.append(mass_report("sleeve", s, "TPU"))
    sleeve_mod.write_params(os.path.join(HERE, "sleeve_params.json"), sp)

    # ---------------- stabilizer ----------------
    t0 = time.time()
    st = stab_mod.build()
    print(f"stabilizer built in {time.time() - t0:.1f} s")
    s2 = check("stabilizer", st)
    checks["stabilizer"] = dict(valid=True, single_solid=True)
    export("stabilizer", st)
    rows.append(mass_report("stabilizer", s2, "PLA", infill=0.20))

    # ---------------- pump topper ----------------
    t0 = time.time()
    tp = topper_mod.build()
    print(f"pump_topper built in {time.time() - t0:.1f} s")
    s3 = check("pump_topper", tp)
    checks["pump_topper"] = dict(valid=True, single_solid=True)
    export("pump_topper", tp)
    rows.append(mass_report("pump_topper", s3, "TPU"))

    # ---------------- renders ----------------
    t0 = time.time()
    figs = []
    figs.append(render(sl, os.path.join(FIG, "cad_sleeve.png"), azim=-60, elev=32, zoom=0.95,
                       title="Lattice sleeve (TPU), r_w = 30 mm"))
    # close-up on the lattice, looking at the band between the wings
    phi = math.radians(90 + 180 / sp.n_theta)
    rf = pl_["r_out"]
    focus = (rf * math.cos(phi), rf * math.sin(phi), (pl_["z0"] + pl_["z1"]) / 2)
    figs.append(render(sl, os.path.join(FIG, "cad_sleeve_closeup.png"), azim=90, elev=12,
                       zoom=3.2, focus=focus, title="Sleeve lattice close-up"))
    figs.append(render(st, os.path.join(FIG, "cad_stabilizer.png"), azim=-60, elev=30,
                       title="Body stabilizer (PLA), body_d = 35 mm"))
    figs.append(render(tp, os.path.join(FIG, "cad_pump_topper.png"), azim=40, elev=30,
                       title="Pump topper (TPU), print orientation"))
    tp_use = tp.rotate((0, 0, 0), (1, 0, 0), 180)
    figs.append(render(tp_use, os.path.join(FIG, "cad_pump_topper_use.png"), azim=40, elev=-25,
                       title="Pump topper, use orientation (from below)"))
    pat_png = os.path.join(FIG, "cad_sleeve_pattern.png")
    plot_pattern(pl_, pat_png)
    figs.append(pat_png)
    print(f"renders done in {time.time() - t0:.1f} s")

    # ---------------- report ----------------
    print("\npart          material  volume (mm^3)   mass solid (g)   mass 20% infill est (g)")
    for r in rows:
        inf = r.get("mass_g_20pct_infill_est")
        print(f"  {r['part']:12s} {r['material']:5s}  {r['volume_mm3']:12.1f}   {r['mass_g_solid']:12.2f}"
              f"   {'' if inf is None else f'{inf:12.2f}'}")
    tot = sum(r.get("mass_g_20pct_infill_est", r["mass_g_solid"]) for r in rows)
    print(f"  kit total (TPU solid, PLA at 20%): {tot:.1f} g")
    with open(os.path.join(OUT, "summary.json"), "w") as f:
        json.dump(dict(parts=rows, checks=checks, figures=figs,
                       sleeve_derived={k: pl_[k] for k in
                                       ("pitch_s", "p_z", "hc", "d", "hole_gap", "hole_w_bore",
                                        "strut_t_outer", "band_h")},
                       note=("TPU parts assume 100% infill (typical for flexible lattices); "
                             "PLA 20% estimate = 1.2 mm skin under all surface area + 20% of the core")),
                  f, indent=2)
    print("\nfigures:")
    for p in figs:
        print("  " + p)
    print(f"\ntotal time {time.time() - t_all:.1f} s")


if __name__ == "__main__":
    main()
