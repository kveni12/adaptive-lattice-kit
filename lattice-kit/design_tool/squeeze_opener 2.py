"""Parametric squeeze-and-twist opener, starting from the Makers Making Change Bottle Opener.

    ../../fenicsx-sim/env/bin/python design_tool/squeeze_opener.py validate   # rebuild MMC 30/40, compare to their STEP
    ../../fenicsx-sim/env/bin/python design_tool/squeeze_opener.py sweep      # parameter sweeps -> data/squeeze_sweep.csv
    ../../fenicsx-sim/env/bin/python design_tool/squeeze_opener.py poc        # proof-of-concept designs -> STEP/STL + table

Base design: github.com/makersmakingchange/Bottle-Opener (CC BY-SA 4.0, Neil Squire / Makers Making Change),
files in data/mmc_bottle_opener/. Derived geometry written here is shared under the same licence.

The MMC opener is one flat PLA part: a handle loop, a C-shaped body and a toothed jaw. You lay it on the cap,
squeeze the handle loop toward the lower tail (the C bends and the jaw closes on the cap), then turn it.
Their five sizes keep the handle and change only the jaw (Design Rationale V1.0, p. 2-3). So the parameters
here are the jaw and the parts that set leverage and stiffness:

  jaw        "U": round toothed back sized to one cap (MMC);  "V": straight toothed flanks meeting at an apex,
             so caps of different diameters seat at different depths (one print, many sizes)
  cap_d      U: cap diameter the back is sized for          clear   radial gap tooth tip -> cap (MMC F02)
  x_cap      U: cap centre distance from the handle origin  (lever; MMC 40: 70 mm)
  half_angle V, Vr: flank half-angle (deg)                  x_apex  V: apex position (lever and flank length)
             "Vr": reversed V, narrow at the mouth and widening toward the back, closed by a back wall at
             x_back; bigger caps seat farther from the handle, so the lever grows with the torque they need
  face       "teeth": PLA ridges (MMC);  "tpu": a TPU lining on the flanks (higher friction, no interlock)
  w_back, w_up, w_lo   wall widths behind the cap and along the upper / lower flank (stiffness, strength)
  t          part thickness                                 tooth_p, tooth_h   ridge pitch and depth

How a design is scored (per cap, from data/containers.csv):
  1. 2D plane-stress FEA of the part (no teeth, DOLFINx P2) gives compliances: jaw closure per unit squeeze
     (C_ch), jaw opening per unit contact force (C_cc), handle closure (C_hh) and unit stress fields.
  2. Contact force once the gap g is closed: N = (C_ch F_s - g) / C_cc  (g = 2 clear for U, 0 for V).
  3. Turning torque the grip holds: tau = 2 mu_eff N r. Ribbed caps: teeth must ride over the ribs,
     mu_eff = tan(gamma + atan mu), gamma = atan(2 tooth_h / tooth_p). Smooth caps: mu_eff = mu (PLA on PP).
  4. Required squeeze for tau_d = 1.5 tau_open; push = tau_d / (cap centre -> handle centre distance).
  5. Served if it fits, squeeze <= 22.2 N, push <= 22.2 N, peak von Mises <= SIGMA_ALLOW and the handle does
     not bottom out.
"""
import csv
import hashlib
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(HERE, "out", "squeeze")
CACHE = os.path.join(OUT, "fea_cache.json")

E_PLA, NU_PLA = 3000.0, 0.36     # MPa; printed PLA, in-plane (solid 3.5 GPa, ~85 % for perimeters + infill)
SIGMA_ALLOW = 30.0               # MPa; printed PLA in-plane yield ~45-60 MPa, SF ~1.5-2
LIMIT_N = 22.2                   # Arthritis Foundation multi-finger / palm guide, used for squeeze and push
SF_TORQUE = 1.5
MESH_H = 0.9                     # mm
PATCH_R, PATCH_MERGE = 1.5, 3.4  # contact load patch radius; seats closer than this share a patch, mm

MMC40 = dict(name="mmc40", jaw="U", cap_d=40.0, clear=0.5, x_cap=70.0, half_angle=12.0, x_apex=110.0,
             x_mouth=8.0, y_mouth_up=12.5, y_mouth_lo=-10.5, w_back=10.0, w_up=19.0, w_lo=12.9, t=8.0,
             tooth_p=2.2, tooth_h=1.0, x_back=100.0, face="teeth")
# handle loop, the same on every MMC size (y relative to a 12.5 mm upper mouth): outer ellipse and window
HANDLE = dict(cx=-2.0, cy=37.0, a=47.0, b=25.0, wcx=-1.0, wcy=42.5, wa=42.5, wb=14.5)
TAIL_TOP = [(-12.0, -13.0), (-27.0, -20.5), (-35.0, -25.5)]   # finger rest, left of the lower mouth (y rel. -10.5)


# ---------------------------------------------------------------------------- geometry (2D, mm)

def _tangent(M, C, R, upper):
    d = math.dist(M, C)
    base = math.atan2(M[1] - C[1], M[0] - C[0])
    da = math.acos(R / d)
    cands = [(C[0] + R * math.cos(base + s * da), C[1] + R * math.sin(base + s * da)) for s in (1, -1)]
    return max(cands, key=lambda p: p[1]) if upper else min(cands, key=lambda p: p[1])


def layout(p):
    """Key points of the jaw: mouth, contact line, where the cap seats and outward (into-wall) normals."""
    p = dict(p)
    ta = math.tan(math.radians(p["half_angle"]))
    if p["jaw"] == "V":
        p["y_mouth_up"] = (p["x_apex"] - p["x_mouth"]) * ta
    if p["jaw"] in ("V", "Vr"):
        p["y_mouth_lo"] = -p["y_mouth_up"]
    Mu, Ml = (p["x_mouth"], p["y_mouth_up"]), (p["x_mouth"], p["y_mouth_lo"])
    L = dict(p=p, Mu=Mu, Ml=Ml)
    if p["jaw"] == "U":
        C, R = (p["x_cap"], 0.0), p["cap_d"] / 2 + p["clear"]
        L.update(C=C, R=R, Tu=_tangent(Mu, C, R, True), Tl=_tangent(Ml, C, R, False))
    elif p["jaw"] == "V":
        L.update(A=(p["x_apex"], 0.0))
    else:
        yb = p["y_mouth_up"] + (p["x_back"] - p["x_mouth"]) * ta
        L.update(Eu=(p["x_back"], yb), El=(p["x_back"], -yb), xv=p["x_mouth"] - p["y_mouth_up"] / ta)
    dh = p["y_mouth_up"] - 12.5                                  # handle and tail follow the mouth
    L["handle"] = dict(HANDLE, cy=HANDLE["cy"] + dh, wcy=HANDLE["wcy"] + dh)
    L["tail_dy"] = p["y_mouth_lo"] + 10.5
    return L


def seat(L, d):
    """Where a cap of diameter d touches the jaw: centre, upper/lower contact points and their wall normals.
    None if it does not fit."""
    p = L["p"]
    if p["jaw"] == "U":
        if d > 2 * L["R"] + 1e-9:
            return None
        C = L["C"]
        cu, cl = (C[0], C[1] + L["R"]), (C[0], C[1] - L["R"])      # top and bottom of the back arc
        return dict(c=C, up=cu, lo=cl, nu=(0.0, 1.0), nl=(0.0, -1.0), gap=2 * L["R"] - d)
    phi = math.radians(p["half_angle"])
    if p["jaw"] == "Vr":
        s = (d / 2) / math.tan(phi)                                # from the virtual apex left of the mouth
        up = (L["xv"] + s * math.cos(phi), s * math.sin(phi))
        xc = L["xv"] + (d / 2) / math.sin(phi)
        if up[0] < p["x_mouth"] + 3.0 or xc + d / 2 > p["x_back"] - 0.5:
            return None
        return dict(c=(xc, 0.0), up=up, lo=(up[0], -up[1]), nu=(-math.sin(phi), math.cos(phi)),
                    nl=(-math.sin(phi), -math.cos(phi)), gap=0.0)
    s = (d / 2) / math.tan(phi)                                    # distance from apex along the flank
    xa = p["x_apex"]
    up = (xa - s * math.cos(phi), s * math.sin(phi))
    if up[0] < p["x_mouth"] + 3.0 or s < 2.0:
        return None
    lo = (up[0], -up[1])
    return dict(c=(xa - (d / 2) / math.sin(phi), 0.0), up=up, lo=lo,
                nu=(math.sin(phi), math.cos(phi)), nl=(math.sin(phi), -math.cos(phi)), gap=0.0)


def _saw(A, B, n_in, pitch, depth):
    """Points from A to B with triangular notches of `depth` cut along n_in (into the wall)."""
    L = math.dist(A, B)
    u = ((B[0] - A[0]) / L, (B[1] - A[1]) / L)
    k = max(int(L // pitch), 1)
    pts = []
    for i in range(k):
        s0 = i * L / k
        pts.append((A[0] + u[0] * s0, A[1] + u[1] * s0))
        sm = s0 + 0.5 * L / k
        pts.append((A[0] + u[0] * sm + n_in[0] * depth, A[1] + u[1] * sm + n_in[1] * depth))
    return pts


def _cavity_pts(L, teeth):
    p = L["p"]
    h = p["tooth_h"] if teeth else 0.0
    Mu, Ml = L["Mu"], L["Ml"]
    pts = []
    if p["jaw"] == "U":
        C, R, Tu, Tl = L["C"], L["R"], L["Tu"], L["Tl"]
        nu = _unit_normal(Mu, Tu, up=True)
        nl = _unit_normal(Ml, Tl, up=False)
        pts += _saw(Mu, Tu, nu, p["tooth_p"], h) if teeth else [Mu]
        a0 = math.atan2(Tu[1] - C[1], Tu[0] - C[0])
        a1 = math.atan2(Tl[1] - C[1], Tl[0] - C[0])
        if a1 > a0:
            a1 -= 2 * math.pi
        n = max(int(abs(a0 - a1) * R / p["tooth_p"]), 8)
        for i in range(2 * n + 1):
            a = a0 + (a1 - a0) * i / (2 * n)
            r = R + (h if (teeth and i % 2 == 1) else 0.0)
            pts.append((C[0] + r * math.cos(a), C[1] + r * math.sin(a)))
        low = _saw(Tl, Ml, nl, p["tooth_p"], h) if teeth else [Tl]
        pts += low[1:] if teeth else []
        pts.append(Ml)
    elif p["jaw"] == "Vr":
        Eu, El = L["Eu"], L["El"]
        pts += _saw(Mu, Eu, _unit_normal(Mu, Eu, up=True), p["tooth_p"], h) if teeth else [Mu]
        pts += [Eu, El]
        low = _saw(El, Ml, _unit_normal(Ml, El, up=False), p["tooth_p"], h) if teeth else []
        pts += low[1:]
        pts.append(Ml)
    else:
        A = L["A"]
        nu = _unit_normal(Mu, A, up=True)
        nl = _unit_normal(Ml, A, up=False)
        pts += _saw(Mu, A, nu, p["tooth_p"], h) if teeth else [Mu]
        pts.append(A)
        low = _saw(A, Ml, nl, p["tooth_p"], h) if teeth else []
        pts += low[1:]
        pts.append(Ml)
    pts += [(-90.0, Ml[1]), (-90.0, Mu[1])]
    return pts


def _unit_normal(A, B, up):
    dx, dy = B[0] - A[0], B[1] - A[1]
    n = (-dy, dx) if up else (dy, -dx)
    m = math.hypot(*n)
    return (n[0] / m, n[1] / m)


def _band(A, B, n, w, ext=4.0):
    L = math.dist(A, B)
    u = ((B[0] - A[0]) / L, (B[1] - A[1]) / L)
    B2 = (B[0] + u[0] * ext, B[1] + u[1] * ext)
    return [A, B2, (B2[0] + n[0] * w, B2[1] + n[1] * w), (A[0] + n[0] * w, A[1] + n[1] * w)]


def _bezier(P0, P1, P2, n=16):
    return [((1 - t) ** 2 * P0[0] + 2 * (1 - t) * t * P1[0] + t ** 2 * P2[0],
             (1 - t) ** 2 * P0[1] + 2 * (1 - t) * t * P1[1] + t ** 2 * P2[1]) for t in np.linspace(0, 1, n)]


def solid(p, teeth=True):
    """CadQuery solid of the opener (XY plane, extruded t in +Z). Built as: handle loop + upper sweep into
    the back + back wall + flank bands + finger-rest tail, minus the window and the (toothed) jaw cavity."""
    import cadquery as cq
    L = layout(p)
    p = L["p"]
    t = p["t"]
    hd = L["handle"]
    ex = lambda pts: cq.Workplane("XY").polyline(pts).close().extrude(t)
    body = cq.Workplane("XY").center(hd["cx"], hd["cy"]).ellipse(hd["a"], hd["b"]).extrude(t)
    Mu, Ml = L["Mu"], L["Ml"]
    if p["jaw"] == "U":
        Cb, Rb = L["C"], L["R"] + p["w_back"]
        Eu, El = L["Tu"], L["Tl"]
    elif p["jaw"] == "V":
        Cb, Rb = L["A"], p["w_back"] * 1.4
        Eu = El = L["A"]
    else:
        Eu, El = L["Eu"], L["El"]
        Cb, Rb = (p["x_back"], 0.0), None
    if Rb is not None:
        body = body.union(cq.Workplane("XY").center(*Cb).circle(Rb).extrude(t))
        P3 = (Cb[0] + Rb * math.cos(math.radians(50)), Cb[1] + Rb * math.sin(math.radians(50)))
    else:                                                             # Vr: straight back wall
        xb, yb = p["x_back"], Eu[1]
        P3 = (xb + p["w_back"], yb + 0.6 * p["w_up"])
        body = body.union(ex([(xb - 2.0, yb + p["w_up"]), P3, (xb + p["w_back"], -yb - 0.6 * p["w_lo"]),
                              (xb - 2.0, -yb - p["w_lo"])]))
    # upper sweep: from the handle's upper right to the top of the back wall
    P1 = (hd["cx"] + hd["a"] * math.cos(math.radians(35)), hd["cy"] + hd["b"] * math.sin(math.radians(35)))
    mid = ((P1[0] + P3[0]) / 2, (P1[1] + P3[1]) / 2)
    nrm = _unit_normal(P1, P3, up=True)
    sweep = _bezier(P1, (mid[0] + 20 * nrm[0], mid[1] + 20 * nrm[1]), P3)
    body = body.union(ex([Mu] + sweep + [Cb]))
    nu, nl = _unit_normal(Mu, Eu, True), _unit_normal(Ml, El, False)
    body = body.union(ex(_band(Mu, Eu, nu, p["w_up"])))
    body = body.union(ex(_band(Ml, El, nl, p["w_lo"])))
    # finger-rest tail: a w_lo band under the lower mouth, curving down to the tip
    dy = L["tail_dy"]
    top = [Ml] + [(x, y + dy) for x, y in TAIL_TOP]
    yb = Ml[1] - p["w_lo"]                                            # nearly flat underside, as MMC
    bot = [(Ml[0], yb), (-15.0, yb - 0.3), (-30.0, yb - 2.0)]
    tip = top[-1]
    tail = [(Ml[0] + 15.0, Ml[1])] + top + [(tip[0] + 2.0, tip[1] - 2.0)] + bot[::-1] + [(Ml[0] + 15.0, yb)]
    body = body.union(ex(tail))
    win = cq.Workplane("XY").center(hd["wcx"], hd["wcy"]).ellipse(hd["wa"], hd["wb"]).extrude(t)
    body = body.cut(win)
    body = body.cut(ex(_cavity_pts(L, teeth)))
    body = body.clean()
    if len(body.solids().vals()) != 1:
        raise ValueError(f"{p['name']}: geometry splits into {len(body.solids().vals())} pieces")
    return body


def export_cad(p, outdir):
    import cadquery as cq
    os.makedirs(outdir, exist_ok=True)
    s = solid(p, teeth=True)
    cq.exporters.export(s, os.path.join(outdir, f"{p['name']}.step"))
    cq.exporters.export(s, os.path.join(outdir, f"{p['name']}.stl"), tolerance=0.05, angularTolerance=0.1)
    return s.val().Volume()


# ---------------------------------------------------------------------------- FEA (plane stress, linear)

def _key(p, ds):
    keys = ["jaw", "cap_d", "clear", "x_cap", "half_angle", "x_apex", "x_back", "x_mouth", "y_mouth_up",
            "y_mouth_lo", "w_back", "w_up", "w_lo", "t"]
    return hashlib.md5(json.dumps([[p[k] for k in keys], list(ds), MESH_H, E_PLA]).encode()).hexdigest()[:16]


def fea(p, diameters, cache=True):
    """Compliances and peak stresses for squeeze (handle) and contact loads at each cap seat.

    Returns {"C_hh", "grip": {...}, "seats": {d: {"C_ch", "C_cc", "C_hc", "vm": [...]}}} with compliances in
    mm/N (part thickness included). Superposed von Mises is checked in evaluate() from the stored stress
    components at a set of sample cells."""
    ds = sorted({float(d) for d in diameters if seat(layout(p), d) is not None})
    k = _key(p, ds)
    db = json.load(open(CACHE)) if (cache and os.path.exists(CACHE)) else {}
    if k in db:
        return db[k]
    res = _run_fea(p, ds)
    if cache:
        os.makedirs(OUT, exist_ok=True)
        db = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
        db[k] = res
        json.dump(db, open(CACHE, "w"))
    return res


def _mesh(p, tmp):
    import cadquery as cq
    import gmsh
    from mpi4py import MPI
    from dolfinx import io
    face = solid(p, teeth=False).faces(">Z").val()
    cq.exporters.export(cq.Workplane().add(face), tmp)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("opener")
    gmsh.model.occ.importShapes(tmp)
    gmsh.model.occ.synchronize()
    surfs = [s for d, s in gmsh.model.getEntities(2)]
    gmsh.model.addPhysicalGroup(2, surfs, 1)
    gmsh.option.setNumber("Mesh.MeshSizeMax", MESH_H)
    gmsh.option.setNumber("Mesh.MeshSizeMin", MESH_H / 3)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.model.mesh.generate(2)
    msh, _, _ = io.gmshio.model_to_mesh(gmsh.model, MPI.COMM_SELF, 0, gdim=2)
    gmsh.finalize()
    return msh


def _run_fea(p, ds):
    import ufl
    from dolfinx import fem, mesh as dmesh
    from dolfinx.fem.petsc import LinearProblem
    from petsc4py import PETSc

    L = layout(p)
    t = p["t"]
    os.makedirs(OUT, exist_ok=True)
    msh = _mesh(p, os.path.join(OUT, "_face.step"))
    fdim = msh.topology.dim - 1
    msh.topology.create_connectivity(fdim, msh.topology.dim)
    bf = dmesh.exterior_facet_indices(msh.topology)
    mid = dmesh.compute_midpoints(msh, fdim, bf)[:, :2]

    hd = L["handle"]
    top_y = hd["cy"] + hd["b"]
    sel = {}
    sel["h_top"] = bf[(np.abs(mid[:, 0] - hd["cx"]) < 14) & (mid[:, 1] > top_y - 2.5)]
    dy = L["tail_dy"]
    ybot = lambda xx: np.full_like(xx, L["Ml"][1] - p["w_lo"] - 0.3)
    sel["h_bot"] = bf[(mid[:, 0] > -24) & (mid[:, 0] < -4) & (mid[:, 1] < ybot(mid[:, 0]) + 1.0)]
    # contact patches: caps whose contact points are within PATCH_MERGE share one patch (U jaw: all do)
    patch_of, centres = {}, []
    for d in ds:
        s = seat(L, d)
        hit = [i for i, c in enumerate(centres) if math.dist(c, s["up"]) < PATCH_MERGE]
        if hit:
            patch_of[d] = hit[0]
            continue
        patch_of[d] = len(centres)
        centres.append(s["up"])
        for side in ("up", "lo"):
            P = np.array(s[side])
            near = np.linalg.norm(mid - P, axis=1) < PATCH_R
            hlf = mid[:, 1] > 0 if side == "up" else mid[:, 1] < 0
            sel[f"p{patch_of[d]}_{side}"] = bf[near & hlf]
    names = list(sel)
    idx, tags = [], []
    for i, n in enumerate(names):
        if len(sel[n]) == 0:
            raise RuntimeError(f"no boundary facets for load patch {n}")
        idx.append(sel[n])
        tags.append(np.full(len(sel[n]), i + 1, dtype=np.int32))
    idx, tags = np.concatenate(idx), np.concatenate(tags)
    if len(np.unique(idx)) != len(idx):
        raise RuntimeError("load patches overlap")
    o = np.argsort(idx)
    ds_ = ufl.Measure("ds", domain=msh, subdomain_data=dmesh.meshtags(msh, fdim, idx[o].astype(np.int32), tags[o]))
    one = fem.Constant(msh, PETSc.ScalarType(1.0))
    meas = {n: ds_(i + 1) for i, n in enumerate(names)}
    plen = {n: fem.assemble_scalar(fem.form(one * meas[n])) for n in names}

    V = fem.functionspace(msh, ("Lagrange", 2, (2,)))
    u, v = ufl.TrialFunction(V), ufl.TestFunction(V)
    E, nu = E_PLA, NU_PLA
    mu_, lam = E / (2 * (1 + nu)), E * nu / (1 - nu ** 2)            # plane stress
    eps = lambda w: ufl.sym(ufl.grad(w))
    sig = lambda w: 2 * mu_ * eps(w) + lam * ufl.tr(eps(w)) * ufl.Identity(2)
    k_s = fem.Constant(msh, PETSc.ScalarType(1e-7 * E))              # weak spring: removes rigid-body modes
    a = ufl.inner(sig(u), eps(v)) * ufl.dx + k_s * ufl.inner(u, v) * ufl.dx

    def solve(loads):
        """loads: {patch: (dir, force N)}; traction = F / (t * patch length)."""
        Lf = 0
        for n, (dvec, F) in loads.items():
            g = fem.Constant(msh, PETSc.ScalarType((dvec[0] * F / (t * plen[n]), dvec[1] * F / (t * plen[n]))))
            Lf = Lf + ufl.inner(g, v) * meas[n]
        prob = LinearProblem(a, Lf, petsc_options={"ksp_type": "preonly", "pc_type": "lu",
                                                   "pc_factor_mat_solver_type": "mumps"})
        return prob.solve()

    def avg(uh, n, dvec):
        dv = fem.Constant(msh, PETSc.ScalarType(dvec))
        return fem.assemble_scalar(fem.form(ufl.inner(uh, dv) * meas[n])) / plen[n]

    W = fem.functionspace(msh, ("DG", 0, (3,)))

    def stress(uh):
        s = sig(uh)
        e = fem.Expression(ufl.as_vector([s[0, 0], s[1, 1], s[0, 1]]), W.element.interpolation_points())
        f = fem.Function(W)
        f.interpolate(e)
        return f.x.array.reshape(-1, 3).copy()

    def vm(s):
        return np.sqrt(s[:, 0] ** 2 - s[:, 0] * s[:, 1] + s[:, 1] ** 2 + 3 * s[:, 2] ** 2)

    down, upv = (0.0, -1.0), (0.0, 1.0)
    uh = solve({"h_top": (down, 1.0), "h_bot": (upv, 1.0)})
    C_hh = avg(uh, "h_top", down) + avg(uh, "h_bot", upv)
    sH = stress(uh)
    seats = {}
    sC_all = {}
    by_patch = {}
    for d in ds:
        s = seat(L, d)
        k = patch_of[d]
        if k not in by_patch:
            nu_, nl_ = s["nu"], s["nl"]
            inw = lambda n: (-n[0], -n[1])
            up, lo = f"p{k}_up", f"p{k}_lo"
            C_ch = avg(uh, up, inw(nu_)) + avg(uh, lo, inw(nl_))     # jaw closure per unit squeeze
            uc = solve({up: (nu_, 1.0), lo: (nl_, 1.0)})              # cap pushes the walls apart
            C_cc = avg(uc, up, nu_) + avg(uc, lo, nl_)               # opening per unit contact force
            C_hc = avg(uc, "h_top", down) + avg(uc, "h_bot", upv)     # handle closure (negative)
            by_patch[k] = (dict(C_ch=C_ch, C_cc=C_cc, C_hc=C_hc), stress(uc))
        seats[str(d)] = by_patch[k][0]
        sC_all[d] = by_patch[k][1]
    # keep stress only where it can matter: top 400 cells of each unit field
    pick = set(np.argsort(vm(sH))[-400:].tolist())
    for d in ds:
        pick |= set(np.argsort(vm(sC_all[d]))[-400:].tolist())
    pick = np.array(sorted(pick))
    res = dict(C_hh=C_hh, n_cells=int(len(sH)), n_dofs=int(V.dofmap.index_map.size_global * 2),
               sH=sH[pick].tolist(), seats=seats, sC={str(d): sC_all[d][pick].tolist() for d in ds},
               vm_unit_h=float(vm(sH).max()))
    return res


# ---------------------------------------------------------------------------- evaluation

def friction():
    out = {}
    for r in csv.DictReader(open(os.path.join(ROOT, "data", "friction_literature.csv"))):
        out[(r["face"], r["condition"])] = tuple(float(r[k]) for k in ("mu_low", "mu_typical", "mu_high"))
    return out


def caps():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "containers.csv"))))
    return [dict(id=r["id"], d=float(r["cap_d_mm"]), h=float(r["cap_h_mm"]), surface=r["surface"],
                 tau=float(r["torque_est_nm"])) for r in rows if r["torque_est_nm"]]


def grip_span(L):
    hd = L["handle"]
    return (hd["cy"] + hd["b"]) - (L["Ml"][1] - L["p"]["w_lo"])     # handle top to tail underside


def evaluate(p, cs=None, mu=None, condition="dry"):
    """Per-cap squeeze, push and stress for design p. mu: PLA-on-cap friction (default typical)."""
    cs = cs or caps()
    fr = friction()
    if mu is None:
        mu = fr[("smooth PLA", condition)][1]
    mu_tpu = fr[("TPU tread", condition)][1]
    L = layout(p)
    r = fea(p, [c["d"] for c in cs])
    gamma = math.atan(2 * p["tooth_h"] / p["tooth_p"])
    hd = L["handle"]
    gap_h = L["Mu"][1] - L["Ml"][1]                                    # handle / tail gap at the mouth
    sH = np.array(r["sH"])
    rows = []
    for c in cs:
        s = seat(L, c["d"])
        row = dict(design=p["name"], cap=c["id"], d=c["d"], surface=c["surface"], tau_open=c["tau"])
        if s is None or str(float(c["d"])) not in r["seats"]:
            rows.append(dict(row, fits=False, served=False, why="does not fit"))
            continue
        k = r["seats"][str(float(c["d"]))]
        if p.get("face", "teeth") == "tpu":
            mu_eff = mu_tpu
        else:
            mu_eff = math.tan(gamma + math.atan(mu)) if c["surface"] == "ribbed" else mu
        tau_d = SF_TORQUE * c["tau"]
        rad = c["d"] / 2000.0                                          # m
        N = tau_d / (2 * mu_eff * rad)                                 # N per contact
        Fs = (s["gap"] + k["C_cc"] * N) / k["C_ch"]
        lever = math.dist(s["c"], (hd["cx"], hd["cy"])) / 1000.0
        push = tau_d / lever
        sig = Fs * sH - N * np.array(r["sC"][str(float(c["d"]))])
        vmax = float(np.sqrt(sig[:, 0] ** 2 - sig[:, 0] * sig[:, 1] + sig[:, 1] ** 2 + 3 * sig[:, 2] ** 2).max())
        travel = r["C_hh"] * Fs + k["C_hc"] * N                          # handle closure, mm
        why = []
        if Fs > LIMIT_N:
            why.append("squeeze")
        if push > LIMIT_N:
            why.append("push")
        if vmax > SIGMA_ALLOW:
            why.append("stress")
        if travel > gap_h - 2.0:
            why.append("bottoms out")
        rows.append(dict(row, fits=True, mu_eff=round(mu_eff, 3), N_contact=round(N, 1), squeeze_N=round(Fs, 1),
                         push_N=round(push, 1), lever_mm=round(lever * 1000, 1), vm_MPa=round(vmax, 1),
                         handle_travel_mm=round(travel, 2), served=not why, why=" ".join(why)))
    return rows, r


def summary(p, rows, r):
    L = layout(p)
    ok = [x for x in rows if x["served"]]
    fit = [x for x in rows if x["fits"]]
    return dict(design=p["name"], jaw=p["jaw"], served=len(ok), fits=len(fit), of=len(rows),
                which=" ".join(x["cap"] for x in ok),
                max_squeeze_N=max((x["squeeze_N"] for x in fit), default=None),
                max_push_N=max((x["push_N"] for x in fit), default=None),
                max_vm_MPa=max((x["vm_MPa"] for x in fit), default=None),
                grip_span_mm=round(grip_span(L), 1), squish_ratio=None)


# ---------------------------------------------------------------------------- commands

def cmd_validate():
    """Rebuild MMC 40 and 30 from the sketch dimensions; compare area/volume with their STEP files and the
    FEA closure ratio with their hand 'squish' calculation (y1/y2 = 5.27/18.2 = 0.29 for the 30)."""
    import cadquery as cq
    out = []
    for size, x_cap in ((40, 70.0), (30, 57.0)):
        p = dict(MMC40, name=f"mmc{size}_rebuilt", cap_d=float(size), x_cap=x_cap)
        if size == 30:
            p.update(y_mouth_up=11.5, y_mouth_lo=-9.5, w_back=5.0)
        ours = solid(p, teeth=True)
        theirs = cq.importers.importStep(os.path.join(ROOT, "data", "mmc_bottle_opener",
                                                      f"Bottle_Opener_{size}.step"))
        r = fea(p, [float(size)])
        k = r["seats"][str(float(size))]
        out.append(dict(size=size, our_volume_mm3=round(ours.val().Volume()), their_volume_mm3=round(theirs.val().Volume()),
                        our_length_mm=round(ours.val().BoundingBox().xlen, 1),
                        their_length_mm=round(theirs.val().BoundingBox().xlen, 1),
                        closure_ratio_jaw_per_handle=round(k["C_ch"] / r["C_hh"], 3),
                        reciprocity_C_ch_vs_minus_C_hc=round(k["C_ch"] / -k["C_hc"], 4),
                        squeeze_N_per_mm_handle=round(1 / r["C_hh"], 1)))
        export_cad(p, os.path.join(OUT, p["name"]))
    for o in out:
        print(o)
    json.dump(out, open(os.path.join(OUT, "validate.json"), "w"), indent=1)


def write_rows(path, rows):
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def family():
    """The designs the sweep tries. U: one MMC-style print per cap size, handle fixed, cap centre moved as MMC
    does between sizes (57 mm at 30, 70 mm at 40). V and Vr: one print for every size."""
    out = []
    for d in (15, 18, 20, 22, 24, 28, 30, 32, 35):
        out.append(dict(MMC40, name=f"U{d}", cap_d=float(d), x_cap=round(57.0 + 1.3 * (d - 30), 1),
                        w_back=round(5.0 + 0.5 * (d - 30), 1) if d > 30 else 5.0))
    for ha in (8, 10, 12, 14):
        for xa in (100, 120):
            out.append(dict(MMC40, name=f"V{ha}_a{xa}", jaw="V", half_angle=float(ha), x_apex=float(xa), w_back=8.0))
    for ha in (6, 8, 10, 12):
        for ym in (6.0, 8.0):
            xv = MMC40["x_mouth"] - ym / math.tan(math.radians(ha))
            xb = math.ceil(xv + 17.5 / math.sin(math.radians(ha)) + 17.5 + 2.0)   # 35 mm cap just fits
            out.append(dict(MMC40, name=f"Vr{ha}_m{int(ym)}", jaw="Vr", half_angle=float(ha), y_mouth_up=ym,
                            x_back=float(xb), w_back=8.0))
    return out


def walls(base):
    """Second pass: thinner / thicker C walls on a chosen design (compliance vs strength)."""
    out = []
    for w_lo in (7.0, 9.0, 12.9):
        for w_back in (5.0, 8.0):
            out.append(dict(base, name=f"{base['name']}_lo{w_lo:g}_b{w_back:g}", w_lo=w_lo, w_back=w_back))
    return out


def score(p):
    """Served counts for teeth / TPU faces, dry / lotion (typical friction), and the effort numbers."""
    out = dict(design=p["name"], jaw=p["jaw"])
    for face in ("teeth", "tpu"):
        for cond in ("dry", "lotion"):
            q = dict(p, face=face)
            rows, r = evaluate(q, condition=cond)
            ok = [x for x in rows if x["served"]]
            out[f"{face}_{cond}"] = len(ok)
            out[f"{face}_{cond}_caps"] = " ".join(x["cap"] for x in ok)
            if face == "teeth" and cond == "dry":
                fit = [x for x in rows if x["fits"]]
                out["fits"] = len(fit)
                out["max_squeeze_N_served"] = max((x["squeeze_N"] for x in ok), default="")
                out["max_push_N_served"] = max((x["push_N"] for x in ok), default="")
    L = layout(p)
    vol = solid(p, teeth=True).val().Volume()
    out.update(grip_span_mm=round(grip_span(L), 1), volume_mm3=round(vol), mass_g_solid=round(vol * 1.24e-3, 1))
    return out


def _rank(r, key="teeth_dry"):
    return (r[key], r["tpu_dry"], r["tpu_lotion"])


def cmd_sweep():
    rows = []
    for p in family():
        try:
            rows.append(score(p))
            print(rows[-1])
        except Exception as e:                                          # geometry out of range
            print(p["name"], "skipped:", e)
    best = {}
    for jaw in ("V", "Vr"):
        cand = [r for r in rows if r["jaw"] == jaw]
        if cand:
            best[jaw] = max(cand, key=_rank)["design"]
    byname = {p["name"]: p for p in family()}
    for jaw, name in best.items():
        for p in walls(byname[name]):
            try:
                rows.append(score(p))
                print(rows[-1])
            except Exception as e:
                print(p["name"], "skipped:", e)
    write_rows(os.path.join(ROOT, "data", "squeeze_sweep.csv"), rows)


def _all_designs():
    out = {p["name"]: p for p in family()}
    for base in list(out.values()):
        if base["jaw"] != "U":
            for p in walls(base):
                out[p["name"]] = p
    return out


def cmd_poc():
    """Proofs of concept: MMC 40 rebuilt (baseline), the fewest MMC-style U prints that cover the caps,
    and the best single-print V and Vr from the sweep. Exports STEP/STL and per-cap tables."""
    sweep = list(csv.DictReader(open(os.path.join(ROOT, "data", "squeeze_sweep.csv"))))
    for r in sweep:
        for k in ("teeth_dry", "tpu_dry", "tpu_lotion", "teeth_lotion"):
            r[k] = int(r[k])
    designs = _all_designs()
    # U: greedy cover of the dry caps the U family can serve with teeth
    us = [r for r in sweep if r["jaw"] == "U"]
    need = set().union(*[set(r["teeth_dry_caps"].split()) for r in us])
    pick, got = [], set()
    while need - got:
        r = max(us, key=lambda r: len(set(r["teeth_dry_caps"].split()) - got))
        if not set(r["teeth_dry_caps"].split()) - got:
            break
        pick.append(r["design"])
        got |= set(r["teeth_dry_caps"].split())
    pocs = [("mmc40", dict(MMC40))]
    pocs += [(n, designs[n]) for n in pick]
    for jaw in ("V", "Vr"):
        cand = [r for r in sweep if r["jaw"] == jaw]
        if cand:
            b = max(cand, key=_rank)
            pocs.append((b["design"], designs[b["design"]]))
            bt = max(cand, key=lambda r: _rank(r, "tpu_dry"))
            if bt["design"] != b["design"]:
                pocs.append((bt["design"], designs[bt["design"]]))
    rows = []
    for name, p in pocs:
        export_cad(p, os.path.join(OUT, "poc"))
        for face in ("teeth", "tpu"):
            for cond in ("dry", "lotion"):
                rr, _ = evaluate(dict(p, face=face), condition=cond)
                rows += [dict(x, face=face, condition=cond) for x in rr]
    write_rows(os.path.join(ROOT, "data", "squeeze_poc_caps.csv"), rows)
    json.dump(dict(u_set=pick, pocs=[n for n, _ in pocs]), open(os.path.join(OUT, "poc", "pocs.json"), "w"), indent=1)
    print("U prints needed:", pick, "cover", sorted(got))
    print("POCs:", [n for n, _ in pocs])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "validate"
    {"validate": cmd_validate, "sweep": cmd_sweep, "poc": cmd_poc}[cmd]()
