"""FEA check of the toggle-lock clamp (design_families.py, option toggle_v30_p10_r5_L80).

    ../../fenicsx-sim/env/bin/python design_tool/toggle_fea.py     # -> data/toggle_fea.csv, out/toggle/, figures/toggle_fea.png

The hand model in design_families.py assumed the frame is rigid and checked it with one beam formula. This
models the frame (fixed V-jaw, C-back, rail, toggle ground post and twist lever) as one flat PLA part, 2D
plane stress, P2 elements, the same set-up as squeeze_opener.py. Frame coordinates: fixed jaw apex at x = 0,
clamp axis along x, the cap centre at x_c = R / sin(theta) with R = cap radius + 2 mm TPU pad.

Load cases, each solved per cap size (the contacts move along the flank as the cap size changes):
  clamp  the cap pushes each flank with N = P / (2 sin theta) along the contact normal; the toggle ground pin
         pushes back with P along +x. Gives frame compliance C_f (jaw-to-pin separation per newton) and the
         unit stress field.
  twist  the hand pushes the lever tip sideways with F = tau_d / L; the two flank contacts are held (the cap).
         All the torque goes through the fixed jaw, which is conservative for the jaw and lever root.
Stresses are superposed for the hand model's P and F at each cap, both twist directions, and checked against
30 MPa.

Setting window. After the toggle snaps over centre, the clamp force is P = k * delta, where delta is how far the
jaw setting overshoots the cap and k is the stiffness in series of frame, links and TPU pads. P must be at least
the grip needs (P_need) but low enough to snap over by hand (P_max = 22.2 N * ratio / (2 tan psi)). So the
thumbwheel must land inside (P_max - P_need) / k. The pads dominate k; they are a hand estimate (confined TPU
strip, contact width 2-6 mm), not part of the FEA.
"""
import csv
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import design_families as df  # noqa: E402

ROOT = df.ROOT
OUT = os.path.join(HERE, "out", "toggle")
E_PLA, NU_PLA = 3000.0, 0.36
SIGMA_ALLOW = 30.0
MESH_H = float(os.environ.get("MESH_H", 1.0))
APEX_RELIEF = float(os.environ.get("APEX_RELIEF", 2.5))  # mm radius; 0 = plain 1 mm fillet
GUSSET = float(os.environ.get("GUSSET", 6.0))      # mm; 0 = the plain frame from design_families.cad_toggle
PATCH_R = 1.5
PAD = 2.0                                       # TPU pad thickness on each flank, mm
E_TPU, NU_TPU = 26.0, 0.45                      # data/tpu_params.json (provisional, datasheet)
CONTACT_W = (2.0, 4.0, 6.0)                     # assumed contact width on the pad, mm (low, mid, high)

# frame outline (mm), sized so the largest cap's contacts sit on the flanks with room to spare
JAW_W = 40.0            # flank span across the clamp axis
JAW_BACK = -10.0        # back of the jaw block
BACK = (-30.0, -10.0)   # C-back x range
RAIL = (24.0, 44.0)     # rail y range: clears a 35 mm cap + pad (y 19.5) and the moving jaw
X_POST = (145.0, 160.0)
PIN = (152.0, 0.0, 2.0)  # ground pin x, y, radius
LEVER = (-110.0, 9.0)   # lever tip x, half-width; the twist lever runs from the C-back out to here


def option():
    return next(p for p in df.designs() if p["name"] == "toggle_v30_p10_r5_L80")


def contacts(theta, d):
    R = d / 2 + PAD
    s, c = math.sin(theta), math.cos(theta)
    xc = R / s
    pts = [(xc - R * s, R * c), (xc - R * s, -R * c)]          # feet of the perpendiculars on the two flanks
    normals = [(-s, c), (-s, -c)]                               # from the cap into the jaw
    return xc, pts, normals


def frame_face(theta):
    import cadquery as cq
    k = (JAW_W / 2) / math.tan(theta)
    jaw = cq.Workplane("XY").polyline([(0, 0), (k, JAW_W / 2), (JAW_BACK, JAW_W / 2), (JAW_BACK, -JAW_W / 2),
                                       (k, -JAW_W / 2)]).close().extrude(1)
    rect = lambda x0, x1, y0, y1: cq.Workplane("XY").center((x0 + x1) / 2, (y0 + y1) / 2).rect(x1 - x0, y1 - y0).extrude(1)
    back = rect(BACK[0], BACK[1] + 1, -JAW_W / 2, RAIL[1])
    rail = rect(BACK[0], X_POST[1], RAIL[0], RAIL[1])
    post = rect(*X_POST, -10.0, RAIL[0] + 1)
    lever = rect(LEVER[0], BACK[0] + 1, -LEVER[1], LEVER[1])
    body = jaw.union(back).union(rail).union(post).union(lever)
    g = GUSSET                                                  # 45 deg gussets in the two inside rail corners
    for (x, y), sx in (((X_POST[0], RAIL[0]), -1), ((BACK[1], RAIL[0]), 1)):
        if g:
            body = body.union(cq.Workplane("XY").polyline([(x - sx, y + 1), (x + sx * g, y + 1), (x + sx * g, y),
                                                           (x, y - g), (x - sx, y - g)]).close().extrude(1))
    body = body.cut(cq.Workplane("XY").center(PIN[0], PIN[1]).circle(PIN[2]).extrude(1))
    body = body.edges("|Z").fillet(1.0)
    if APEX_RELIEF:                                             # round relief at the V apex (the cap never reaches it)
        body = body.cut(cq.Workplane("XY").circle(APEX_RELIEF).extrude(1))
    return body.faces("<Z").val()


def mesh(theta, tmp):
    import cadquery as cq
    import gmsh
    from mpi4py import MPI
    from dolfinx import io
    cq.exporters.export(cq.Workplane().add(frame_face(theta)), tmp)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("toggle")
    gmsh.model.occ.importShapes(tmp)
    gmsh.model.occ.synchronize()
    gmsh.model.addPhysicalGroup(2, [s for _, s in gmsh.model.getEntities(2)], 1)
    gmsh.option.setNumber("Mesh.MeshSizeMax", MESH_H)
    gmsh.option.setNumber("Mesh.MeshSizeMin", MESH_H / 4)
    gmsh.model.mesh.field.add("Distance", 1)
    pts = [gmsh.model.occ.addPoint(0, 0, 0)]
    gmsh.model.occ.synchronize()
    gmsh.model.mesh.field.setNumbers(1, "CurvesList", [c for _, c in gmsh.model.getEntities(1)])
    gmsh.model.mesh.field.add("Threshold", 2)
    gmsh.model.mesh.field.setNumber(2, "InField", 1)
    gmsh.model.mesh.field.setNumber(2, "SizeMin", MESH_H / 3)
    gmsh.model.mesh.field.setNumber(2, "SizeMax", MESH_H)
    gmsh.model.mesh.field.setNumber(2, "DistMin", 0.5)
    gmsh.model.mesh.field.setNumber(2, "DistMax", 4.0)
    gmsh.model.mesh.field.setAsBackgroundMesh(2)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.model.mesh.generate(2)
    msh, _, _ = io.gmshio.model_to_mesh(gmsh.model, MPI.COMM_SELF, 0, gdim=2)
    gmsh.finalize()
    del pts
    return msh


def run(p, ds):
    import ufl
    from dolfinx import fem, mesh as dmesh
    from dolfinx.fem.petsc import LinearProblem
    from petsc4py import PETSc

    theta = math.radians(p["theta"])
    t = p["t"]
    os.makedirs(OUT, exist_ok=True)
    msh = mesh(theta, os.path.join(OUT, "_face.step"))
    fdim = 1
    msh.topology.create_connectivity(fdim, 2)
    bf = dmesh.exterior_facet_indices(msh.topology)
    mid = dmesh.compute_midpoints(msh, fdim, bf)[:, :2]

    sel = {"pin": bf[(np.hypot(mid[:, 0] - PIN[0], mid[:, 1] - PIN[1]) < PIN[2] + 0.3) & (mid[:, 0] > PIN[0])],
           "tip": bf[mid[:, 0] < LEVER[0] + 0.3]}
    geo = {}
    for d in ds:
        xc, pts, nrm = contacts(theta, d)
        geo[d] = (xc, pts, nrm)
        for i, P in enumerate(pts):
            near = np.linalg.norm(mid - np.array(P), axis=1) < PATCH_R
            sel[f"c{d}_{i}"] = bf[near & ((mid[:, 1] > 0) if i == 0 else (mid[:, 1] < 0))]
    names = list(sel)
    for n in names:
        if len(sel[n]) == 0:
            raise RuntimeError(f"no boundary facets for {n}")
    # contact patches of neighbouring cap sizes may share facets: tag each case's facets on its own
    V = fem.functionspace(msh, ("Lagrange", 2, (2,)))
    u, v = ufl.TrialFunction(V), ufl.TestFunction(V)
    mu_, lam = E_PLA / (2 * (1 + NU_PLA)), E_PLA * NU_PLA / (1 - NU_PLA ** 2)
    eps = lambda w: ufl.sym(ufl.grad(w))
    sig = lambda w: 2 * mu_ * eps(w) + lam * ufl.tr(eps(w)) * ufl.Identity(2)
    W = fem.functionspace(msh, ("DG", 0, (3,)))
    one = fem.Constant(msh, PETSc.ScalarType(1.0))

    def measure(groups):
        idx = np.concatenate([sel[g] for g in groups])
        tags = np.concatenate([np.full(len(sel[g]), i + 1, dtype=np.int32) for i, g in enumerate(groups)])
        idx, first = np.unique(idx, return_index=True)
        ds_ = ufl.Measure("ds", domain=msh, subdomain_data=dmesh.meshtags(msh, fdim, idx.astype(np.int32), tags[first]))
        m = {g: ds_(i + 1) for i, g in enumerate(groups)}
        return m, {g: fem.assemble_scalar(fem.form(one * m[g])) for g in groups}

    def solve(loads, meas, plen, k_s=1e-7, fixed=()):
        a = ufl.inner(sig(u), eps(v)) * ufl.dx + fem.Constant(msh, PETSc.ScalarType(k_s * E_PLA)) * ufl.inner(u, v) * ufl.dx
        Lf = 0
        for n, (dvec, F) in loads.items():
            g = fem.Constant(msh, PETSc.ScalarType((dvec[0] * F / (t * plen[n]), dvec[1] * F / (t * plen[n]))))
            Lf = Lf + ufl.inner(g, v) * meas[n]
        bcs = []
        for n in fixed:
            dofs = fem.locate_dofs_topological(V, fdim, sel[n])
            bcs.append(fem.dirichletbc(np.zeros(2, dtype=PETSc.ScalarType), dofs, V))
        return LinearProblem(a, Lf, bcs=bcs, petsc_options={"ksp_type": "preonly", "pc_type": "lu",
                                                            "pc_factor_mat_solver_type": "mumps"}).solve()

    def avg(uh, n, dvec, meas, plen):
        dv = fem.Constant(msh, PETSc.ScalarType(dvec))
        return fem.assemble_scalar(fem.form(ufl.inner(uh, dv) * meas[n])) / plen[n]

    def stress(uh):
        s = sig(uh)
        f = fem.Function(W)
        f.interpolate(fem.Expression(ufl.as_vector([s[0, 0], s[1, 1], s[0, 1]]), W.element.interpolation_points()))
        return f.x.array.reshape(-1, 3).copy()

    out = {"cells": None, "cases": {}}
    for d in ds:
        xc, pts, nrm = geo[d]
        c0, c1 = f"c{d}_0", f"c{d}_1"
        meas, plen = measure([c0, c1, "pin", "tip"])
        Nn = 1 / (2 * math.sin(theta))                             # per flank, for P = 1 N
        uc = solve({c0: (nrm[0], Nn), c1: (nrm[1], Nn), "pin": ((1.0, 0.0), 1.0)}, meas, plen)
        C_f = avg(uc, "pin", (1.0, 0.0), meas, plen) - 0.5 * (avg(uc, c0, (1.0, 0.0), meas, plen) +
                                                             avg(uc, c1, (1.0, 0.0), meas, plen))
        ut = solve({"tip": ((0.0, 1.0), 1.0)}, meas, plen, k_s=0.0, fixed=(c0, c1))
        out["cases"][d] = dict(xc=xc, C_f=C_f, sP=stress(uc), sT=stress(ut),
                               tip_defl=avg(ut, "tip", (0.0, 1.0), meas, plen))
    x = msh.geometry.x[:, :2]
    cells = msh.geometry.dofmap[:, :3]
    out["mesh"] = dict(x=x, cells=cells, n_cells=int(len(cells)), n_dofs=int(V.dofmap.index_map.size_global * 2))
    return out


def vm(s):
    return np.sqrt(s[:, 0] ** 2 - s[:, 0] * s[:, 1] + s[:, 1] ** 2 + 3 * s[:, 2] ** 2)


def pad_stiffness(theta, b):
    """Clamp-axis stiffness of the four TPU pads (N/mm): each a confined strip b wide, t tall, PAD thick;
    two flanks per jaw act in parallel along their normals, the two jaws in series."""
    Ec = E_TPU * (1 - NU_TPU) / ((1 + NU_TPU) * (1 - 2 * NU_TPU))
    k1 = Ec * b * 10.0 / PAD
    k_jaw = 2 * k1 * math.sin(theta) ** 2
    return k_jaw / 2


def link_stiffness(p, l=24.0, w=7.0, h=4.0):
    """Two toggle links in series along the clamp axis (axial PLA bars, nearly straight)."""
    return 1 / (2 * l / (E_PLA * w * h) / math.cos(math.radians(p["psi"])) ** 2)


def main():
    p = option()
    cs = df.caps()
    ds = sorted({c["d"] for c in cs})
    res = run(p, ds)
    theta = math.radians(p["theta"])
    rows = []
    for cond in df.CONDITIONS:
        for c in cs:
            h = df.toggle(c, p, cond)
            case = res["cases"][c["d"]]
            P, F = h["clamp_N"], h["push_N"]
            peak = max(float(vm(P * case["sP"] + sgn * F * case["sT"]).max()) for sgn in (1, -1))
            P_max = df.LIMIT_N * p["ratio"] / (2 * math.tan(math.radians(p["psi"])))
            k_f = 1 / case["C_f"]
            k_l = link_stiffness(p)
            win = {}
            for b in CONTACT_W:
                k = 1 / (1 / k_f + 1 / k_l + 1 / pad_stiffness(theta, b))
                win[b] = (P_max - P) / k
            rows.append(dict(condition=cond, cap=c["id"], d=c["d"], clamp_N=P, push_N=F, squeeze_hand_N=h["squeeze_N"],
                             vm_peak_MPa=round(peak, 1), vm_hand_beam_MPa=h["frame_MPa"],
                             frame_k_N_per_mm=round(k_f, 0), link_k_N_per_mm=round(k_l, 0),
                             pad_k_N_per_mm=round(pad_stiffness(theta, CONTACT_W[1]), 0),
                             P_max_N=round(P_max, 1),
                             window_mm_low=round(win[CONTACT_W[2]], 3), window_mm_mid=round(win[CONTACT_W[1]], 3),
                             window_mm_high=round(win[CONTACT_W[0]], 3),
                             served=h["served"] and peak <= SIGMA_ALLOW and win[CONTACT_W[1]] > 0,
                             why=" ".join(filter(None, [h["why"], "stress" if peak > SIGMA_ALLOW else ""]))))
    if os.environ.get("NO_WRITE"):                              # convergence runs: print only
        print("max vm", max(r["vm_peak_MPa"] for r in rows), "k_f", rows[0]["frame_k_N_per_mm"], "cells", res["mesh"]["n_cells"])
        return
    df.write(os.path.join(ROOT, "data", "toggle_fea.csv"), rows)
    m = res["mesh"]
    worst = max((r for r in rows), key=lambda r: r["vm_peak_MPa"])
    case = res["cases"][worst["d"]]
    field = max((vm(worst["clamp_N"] * case["sP"] + s * worst["push_N"] * case["sT"]) for s in (1, -1)),
                key=lambda a: a.max())
    np.savez(os.path.join(OUT, "worst_field.npz"), x=m["x"], cells=m["cells"], vm=field)
    summary = dict(design=p["name"], gusset_mm=GUSSET, apex_relief_mm=APEX_RELIEF, n_cells=m["n_cells"], n_dofs=m["n_dofs"], mesh_h=MESH_H,
                   worst=worst, C_f_mm_per_N={str(d): res["cases"][d]["C_f"] for d in ds},
                   lever_tip_defl_mm_per_N={str(d): res["cases"][d]["tip_defl"] for d in ds})
    json.dump(summary, open(os.path.join(OUT, "fea.json"), "w"), indent=1, default=float)
    for r in rows:
        print(f"{r['condition']:6s} {r['cap']} d{r['d']:4.0f}  P {r['clamp_N']:6.1f} N  vm {r['vm_peak_MPa']:5.1f} MPa "
              f"(beam {r['vm_hand_beam_MPa']:4.1f})  k_f {r['frame_k_N_per_mm']:6.0f}  window {r['window_mm_low']:.3f}/"
              f"{r['window_mm_mid']:.3f}/{r['window_mm_high']:.3f} mm  {'OK' if r['served'] else r['why']}")


if __name__ == "__main__":
    main()
