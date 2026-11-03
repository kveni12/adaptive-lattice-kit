"""Build the kit parts with defaults, check, export, render, report mass.

Parts: liner (rhombic lattice sleeve, no wings), winged sleeve variant, strap-clamp
handle + strap, body stabilizer, pump topper.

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
import strap_clamp as clamp_mod                   # noqa: E402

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
    """Render one shape, or a list of (shape, colour) pairs (assembly)."""
    import pyvista as pv
    pv.OFF_SCREEN = True
    items = wp if isinstance(wp, list) else [(wp, color)]
    shapes = [(w.val() if isinstance(w, cq.Workplane) and len(w.vals()) == 1 else
               cq.Compound.makeCompound(w.vals()) if isinstance(w, cq.Workplane) else w, col)
              for w, col in items]
    bb = cq.Compound.makeCompound([sh for sh, _ in shapes]).BoundingBox()
    c = np.array([(bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2])
    diag = bb.DiagonalLength

    pl = pv.Plotter(off_screen=True, window_size=size, lighting="none")
    pl.set_background("#f6f6f4")
    for shape, col in shapes:
        pl.add_mesh(_polydata(shape, diag * 3e-4), color=col, smooth_shading=True,
                    split_sharp_edges=True, feature_angle=35, specular=0.35, specular_power=25,
                    ambient=0.18, diffuse=0.8, pbr=False)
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
    """Unrolled lattice pattern at r_ref (mid-wall for rhombic, as in the FEA)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Rectangle
    pr = pl_["params"]
    circ = 2 * math.pi * pl_["r_ref"]
    if pl_["cell"] == "rhombic":
        holes, notches = sleeve_mod.rhombic_polygons(pl_, pl_["r_ref"])
        w, hz = pl_["pitch_s"], pl_["p_z"]
        skel = []
        for i in range(pr["n_theta"]):
            for j in range(pr["n_z"]):
                cx, cz = (i + 0.5) * w, (j + 0.5) * hz
                for x0, z0 in ((i * w, j * hz), ((i + 1) * w, j * hz),
                               (i * w, (j + 1) * hz), ((i + 1) * w, (j + 1) * hz)):
                    skel.append([(x0, z0), (cx, cz)])
        desc = (f"rhombic, n_theta={pr['n_theta']}, n_z={pr['n_z']}, t={pr['t']:g} mm, "
                f"strut {pl_['strut_angle_deg']:.1f} deg from hoop")
    else:
        pat = sleeve_mod.pattern(pl_)
        holes, notches = pat["holes"], pat["notches"]
        skel = [poly + [poly[0]] for poly in pat["skeleton"]]
        desc = (f"re-entrant, n_theta={pr['n_theta']}, n_z={pr['n_z']}, "
                f"theta={pr['theta_deg']:g} deg, t={pr['t']:g} mm")
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.add_patch(Rectangle((0, pl_["z0"]), circ, pl_["band_h"], color="#9aa3ad", zorder=0))
    for poly in holes + notches:
        for shift in (-circ, 0, circ):
            ax.add_patch(Polygon([(s_ + shift, z) for s_, z in poly], closed=True,
                                 facecolor="white", edgecolor="none", zorder=1))
    for poly in skel:
        ax.plot([q[0] for q in poly], [q[1] for q in poly], lw=0.5, color="#c0392b", zorder=2)
    ax.set_xlim(0, circ)
    ax.set_ylim(pl_["z0"] - 0.5, pl_["z1"] + 0.5)
    ax.set_aspect("equal")
    ax.set_xlabel(f"s = arc length at r = {pl_['r_ref']:.1f} mm")
    ax.set_ylabel("z (mm)")
    ax.set_title(f"Liner lattice, unrolled: {desc} (red = strut centrelines)", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def wing_tip_check(s, r_w):
    BRepTools.Clean_s(s.wrapped)
    verts, _ = s.tessellate(0.01, 0.05)
    r_max = max(math.hypot(v.x, v.y) for v in verts)
    ok = abs(r_max - r_w) < 0.05
    print(f"  [sleeve_winged] wing tip r = {r_max:.3f} mm; target r_w = {r_w}"
          f"  {'OK' if ok else '<-- MISMATCH'}")
    if not ok:
        raise RuntimeError("wing tip radius mismatch")
    return r_max


# ----------------------------------------------------------------------
# main
# ----------------------------------------------------------------------

def main():
    t_all = time.time()
    rows, checks, built = [], {}, {}

    def part(name, fn, material, infill=None):
        t0 = time.time()
        wp = fn()
        print(f"{name} built in {time.time() - t0:.1f} s")
        s_ = check(name, wp)
        checks[name] = dict(valid=True, single_solid=True)
        export(name, wp)
        rows.append(mass_report(name, s_, material, infill=infill))
        built[name] = wp
        return wp, s_

    # ---------------- liner (kit default: rhombic, no wings) ----------------
    sp = sleeve_mod.SleeveParams()
    pl_ = sleeve_mod.plan(sp)
    for n in pl_["notes"]:
        print(f"  note: {n}")
    liner, _ = part("liner", lambda: sleeve_mod.build(sp), "TPU")
    sleeve_mod.write_params(os.path.join(HERE, "sleeve_params.json"), sp)

    # winged sleeve: still buildable (stand-alone use without the strap)
    sw, s_w = part("sleeve_winged", lambda: sleeve_mod.build(sp, wings=True), "TPU")
    checks["sleeve_winged"]["wing_tip_r"] = round(wing_tip_check(s_w, sp.r_w), 3)

    # ---------------- strap clamp ----------------
    cp = clamp_mod.ClampParams()
    cpl = clamp_mod.plan(cp)
    handle, _ = part("handle", lambda: clamp_mod.build_handle(cp), "PLA", infill=0.20)
    strap, _ = part("strap", lambda: clamp_mod.build_strap(cp), "TPU")

    # ---------------- stabilizer, pump topper ----------------
    st, _ = part("stabilizer", stab_mod.build, "PLA", infill=0.20)
    tp, _ = part("pump_topper", topper_mod.build, "TPU")

    # ---------------- renders ----------------
    t0 = time.time()
    figs = []
    figs.append(render(liner, os.path.join(FIG, "cad_liner.png"), azim=-60, elev=30, zoom=1.0,
                       title="Lattice liner (TPU), rhombic cell, bore 14 mm"))
    rf = pl_["r_out"]
    figs.append(render(liner, os.path.join(FIG, "cad_liner_closeup.png"), azim=0, elev=10,
                       zoom=2.2, focus=(rf, 0, pl_["band_h"] / 2), title="Liner lattice close-up"))
    figs.append(render(sw, os.path.join(FIG, "cad_sleeve.png"), azim=-60, elev=32, zoom=0.95,
                       title="Winged sleeve variant (TPU), r_w = 30 mm"))
    figs.append(render(handle, os.path.join(FIG, "cad_handle.png"), azim=-55, elev=35,
                       title=f"Strap-clamp handle (PLA), L = {cp.L_handle:g} mm, print orientation"))
    figs.append(render(strap, os.path.join(FIG, "cad_strap.png"), azim=-70, elev=40, zoom=1.0,
                       title=f"Strap (TPU), {cp.strap_w:g} x {cp.strap_t:g} mm, "
                             f"{cpl['strap_len']:.0f} mm long, print flat"))
    # assembly: liner shown stretched to the 20 mm dummy cap (display only)
    cap_d = 20.0
    liner_fit = sleeve_mod.build(sp, bore_d=cap_d)
    asm = clamp_mod.assembly(cp, cap_d=cap_d, liner=liner_fit)
    cols = {"handle": "#d9a441", "strap": "#3f6fb5", "liner": "#7fb07a", "cap": "#c9c9cf"}
    figs.append(render([(w, cols[n]) for n, w in asm], os.path.join(FIG, "cad_assembly.png"),
                       azim=-120, elev=40, zoom=1.0,
                       title="Assembly: handle + strap + liner on a 20 mm dummy cap"))
    figs.append(render([(w, cols[n]) for n, w in asm], os.path.join(FIG, "cad_assembly_top.png"),
                       azim=-90, elev=89, zoom=1.0,
                       title="Assembly, top view (push the grip toward +Y = counter-clockwise to open)"))
    figs.append(render(st, os.path.join(FIG, "cad_stabilizer.png"), azim=-60, elev=30,
                       title="Body stabilizer (PLA), body_d = 35 mm"))
    figs.append(render(tp, os.path.join(FIG, "cad_pump_topper.png"), azim=40, elev=30,
                       title="Pump topper (TPU), print orientation"))
    tp_use = tp.rotate((0, 0, 0), (1, 0, 0), 180)
    figs.append(render(tp_use, os.path.join(FIG, "cad_pump_topper_use.png"), azim=40, elev=-25,
                       title="Pump topper, use orientation (from below)"))
    pat_png = os.path.join(FIG, "cad_liner_pattern.png")
    plot_pattern(pl_, pat_png)
    figs.append(pat_png)
    print(f"renders done in {time.time() - t0:.1f} s")

    # ---------------- report ----------------
    print("\npart            material  volume (mm^3)   mass solid (g)   mass 20% infill est (g)")
    for r in rows:
        inf = r.get("mass_g_20pct_infill_est")
        print(f"  {r['part']:14s} {r['material']:5s}  {r['volume_mm3']:12.1f}   {r['mass_g_solid']:12.2f}"
              f"   {'' if inf is None else f'{inf:12.2f}'}")
    kit = [r for r in rows if r["part"] != "sleeve_winged"]
    tot = sum(r.get("mass_g_20pct_infill_est", r["mass_g_solid"]) for r in kit)
    print(f"  kit total (liner, strap, handle, stabilizer, topper; TPU solid, PLA at 20%): {tot:.1f} g")
    print(f"\nstrap clamp: lever from cap axis {cpl['lever_from_cap_axis']} mm, "
          f"wrap {cpl['wrap_table_deg']} deg, self-tightening {cpl['tighten_mm_per_rad']} mm/rad, "
          f"beam stress {cpl['beam_stress_mpa']} MPa, {len(cpl['holes'])} holes")
    with open(os.path.join(OUT, "summary.json"), "w") as f:
        json.dump(dict(parts=rows, kit_total_g=round(tot, 1), checks=checks, figures=figs,
                       liner_derived={k: v for k, v in pl_.items() if isinstance(v, float)},
                       clamp={k: cpl[k] for k in ("lever_from_cap_axis", "wrap_table_deg",
                                                  "tighten_mm_per_rad",
                                                  "tighten_if_pivot_on_minus_y",
                                                  "beam_stress_mpa", "path_len", "strap_len",
                                                  "holes")},
                       note=("TPU parts assume 100% infill (typical for flexible parts); "
                             "PLA 20% estimate = 1.2 mm skin under all surface area + 20% of the core")),
                  f, indent=2, default=float)
    print("\nfigures:")
    for p in figs:
        print("  " + p)
    print(f"\ntotal time {time.time() - t_all:.1f} s")


if __name__ == "__main__":
    main()
