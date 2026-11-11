"""Camming-ring FEA: do log-spiral PLA lobes on rim pivots self-lock on a rigid cap? (DOLFINx 0.9 + gmsh)

Theory under test (cam_screen.py): a lobe on a frictionless pin, touching the cap at one place, is a
two-force member, so its contact force points along pivot -> contact, at the camming angle alpha from
the cap normal: T/N = tan(alpha). If tan(alpha) <= mu the contact sticks and the grip grows with the
twist without limit (lock); if tan(alpha) > mu it cannot stick and the lobe slides.

Model (top view, 2D plane stress, thickness W = 15 mm; mm, N, MPa, N*mm)
  - Cap: rigid circle radius R at the origin, analytic. Normal contact is a penalty on the lobe
    boundary with the exact gap g = |X + u| - R (pressure p = KN <-g>, along (X+u)/|X+u|). Friction
    is regularized Coulomb on the tangential slip s:  t_t = -mu p s / sqrt(s^2 + EPS^2), as in
    ../clamp_fea.py. Sticking = |s| of order EPS (mobilized friction |t_t|/(mu p) < 1); sliding =
    |s| >> EPS (|t_t| -> mu p).
  - Twist: the rim (pivots) turns CCW by psi about the cap axis while the cap is held. It is solved
    in the rim frame: pivots fixed, cap turned by -psi. A rigid circle turned about its own centre
    has the same surface, so only the slip changes: s = (u - u_seat).e_theta + psi R. This is the
    same relative motion as moving the pivots round the cap, without large rigid rotations in a
    small-strain model.
  - Lobes: cam_geom.Lobe, PLA linear elastic E 2900 MPa, nu 0.35, yield 40 MPa (materials.csv: XY
    moduli 2160-3430 MPa, XY yield/break 39-52 MPa, Z (interlayer) break 33-40 MPa). Working edge is
    the log spiral r = r0 exp(-theta tan alpha); 6 mm band behind it, 4 mm flank webs and spoke,
    rounded corners, R_PIN 1.5 mm pin hole.
  - Pin: rigid, fixed (rim frame). The hole edge follows the pin radially (bilateral penalty, zero
    clearance) and is free tangentially, so the lobe turns freely on its pin. A very weak torsion
    spring K_ROT (tangential penalty on the hole) removes the rigid-rotation singularity before
    contact; its moment is reported.
  - Seating preload: a lobe that only touches the cap carries no force, and with no force there is
    no friction, so a twist would just slide the cap under it (that is why climbing cams have trigger
    springs). Each lobe is first pushed onto the cap by a dead moment M0 about its pin (a light
    torsion spring), with friction off. Slip is measured from this seated state.
  - Lobes interact only through the rigid cap, so each is an independent problem: by default one
    lobe is meshed and its loads are multiplied by n (checked once with all n lobes meshed).
  - Load: psi ramps CCW in geometric steps. Each step records cap torque, total normal force,
    T/N and mobilized friction per contact, sliding fraction, peak von Mises (anywhere and away from
    the contact), pin and spring reactions, and the moment balance cap torque = pin moments.

Run:  ../../../../fenicsx-sim/env/bin/python cam_fea.py   (from sim/twist_grip; about 40 min)
Writes cam_fea_results.json, cam_fea_history.csv, ../../figures/cam_ring_geometry.png,
../../figures/cam_ring_fea.png
"""
import csv
import json
import math
import os
import sys
import time

import gmsh
import numpy as np
import ufl
from mpi4py import MPI
from petsc4py import PETSc
from dolfinx import fem, io, mesh as dmesh
import dolfinx.fem.petsc as fem_petsc

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cam_geom as cg  # noqa: E402

FIG = os.path.join(HERE, "..", "..", "figures")

W = 15.0                 # plane-stress thickness, mm
E_PLA, NU_PLA, SY_PLA = 2900.0, 0.35, 40.0
N_LOBES = 3
KN = 1.0e5               # cap contact penalty, N/mm^3 (1 um penetration = 100 MPa)
KN_PIN = 1.0e5           # pin radial tie penalty, N/mm^3
K_ROT = 10.0             # weak torsion spring on the pin, N*mm/rad
M0 = 5.0                 # seating moment per lobe, N*mm (light torsion spring)
G_SM = 1.0e-5           # contact smoothing, mm (p = 0.5 MPa at zero gap, < 0.03 MPa at 0.1 um gap)
EPS = 5.0e-4             # friction regularization, mm of slip
PSI_MAX = math.radians(1.0)
PSI_MAX_LOCK = math.radians(6.0)   # lock cases continue until yield is passed, up to this
PSI0, PSI_GROW = 2.0e-6, 1.4      # first twist step (rad) and geometric growth of the steps
DPSI_MAX = math.radians(0.06)      # largest twist step
STOP_AWAY = 1.05                   # lock runs stop once the stress away from the contact passes yield
DEBUG = False
NEWTON_ATOL, NEWTON_MAX_IT = 1e-6, 30   # residual norm (N) and iteration cap
MAX_ITS_ACCEPT = 25                # a step needing more Newton iterations is retried smaller
H_C, H_FAR, H_PIN = 0.04, 0.8, 0.25
SLIDE_S = 3.0            # a contact point is "sliding" if |s| > SLIDE_S * EPS (|t_t| > 0.95 mu p)

# design torques (containers.csv, mid planning torque x 1.5); 25 mm interpolated 24->28 mm
DESIGN = {7.5: ("C01 15 mm", 0.40), 12.5: ("C05/C07 interp. 25 mm", 0.79 + 0.25 * (0.93 - 0.79)),
          17.5: ("C11 35 mm", 1.16)}
SF = 1.5


def build_mesh(lobe, R, n_mesh, h_c=H_C):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("cam")
    occ = gmsh.model.occ
    poses = [lobe.pose(R, math.pi / 2 + 2 * math.pi * i / N_LOBES) for i in range(n_mesh)]

    surfs = []
    for ps in poses:
        outline, wins = lobe.world_loops(ps)
        loops = [_curve_loop(occ, outline)]
        loops += [_curve_loop(occ, w) for w in wins]
        loops.append(occ.addCurveLoop([occ.addCircle(ps["P"][0], ps["P"][1], 0, cg.R_PIN)]))
        surfs.append(occ.addPlaneSurface(loops))
    occ.synchronize()
    for i, s in enumerate(surfs):
        gmsh.model.addPhysicalGroup(2, [s], i + 1)
    fields = []
    f = gmsh.model.mesh.field
    for ps in poses:
        for (cx, cy), r, v, th in [(ps["C"], 0.35, h_c, 0.3), (ps["C"], 1.2, 3 * h_c, 1.0),
                                   (ps["C"], 3.0, 0.25, 2.0), (ps["P"], cg.R_PIN + 0.8, H_PIN, 1.5)]:
            b = f.add("Ball")
            f.setNumber(b, "Radius", r); f.setNumber(b, "Thickness", th)
            f.setNumber(b, "VIn", v); f.setNumber(b, "VOut", H_FAR)
            f.setNumber(b, "XCenter", cx); f.setNumber(b, "YCenter", cy); f.setNumber(b, "ZCenter", 0)
            fields.append(b)
    mn = f.add("Min")
    f.setNumbers(mn, "FieldsList", fields)
    f.setAsBackgroundMesh(mn)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.option.setNumber("Mesh.MeshSizeMax", H_FAR)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.model.mesh.generate(2)
    msh, ct, _ = io.gmshio.model_to_mesh(gmsh.model, MPI.COMM_SELF, 0, gdim=2)
    gmsh.finalize()
    return msh, ct, poses


def _curve_loop(occ, rl):
    """OCC curve loop from a rounded loop [(kind, pts)], sharing end points between pieces."""
    first = None
    prev = None
    tags = []
    n = len(rl)
    for i, (kind, p) in enumerate(rl):
        pts = [prev] if prev is not None else [occ.addPoint(p[0][0], p[0][1], 0)]
        if first is None:
            first = pts[0]
        for q in p[1:-1]:
            pts.append(occ.addPoint(q[0], q[1], 0))
        pts.append(first if i == n - 1 else occ.addPoint(p[-1][0], p[-1][1], 0))
        prev = pts[-1]
        if kind == "bezier":
            tags.append(occ.addBezier(pts))
        elif len(pts) == 2:
            tags.append(occ.addLine(*pts))
        else:
            tags.append(occ.addSpline(pts))
    return occ.addCurveLoop(tags)


def run_case(alpha_deg, mu, R, h_c=H_C, n_mesh=1, kn=KN, lobe_range=(7.5, 17.5), m0=M0,
             psi_max=None, label="", verbose=True):
    t0 = time.perf_counter()
    alpha = math.radians(alpha_deg)
    lobe = cg.Lobe(alpha, *lobe_range)
    msh, ct, poses = build_mesh(lobe, R, n_mesh, h_c)
    fdim = 1
    msh.topology.create_connectivity(fdim, 2)
    bf = dmesh.exterior_facet_indices(msh.topology)
    mid = dmesh.compute_midpoints(msh, fdim, bf)[:, :2]
    tags = np.zeros(len(bf), np.int32)
    for i, ps in enumerate(poses):
        d = np.hypot(*(mid - ps["P"]).T)
        mine = d < 40.0
        if n_mesh > 1:
            dd = np.stack([np.hypot(*(mid - q["P"]).T) for q in poses])
            mine = dd.argmin(0) == i
        tags[mine & (d < cg.R_PIN + 1e-3)] = 100 + i
        near_cap = np.hypot(*mid.T) < R + 2.0                   # candidate contact facets only
        tags[mine & (d >= cg.R_PIN + 1e-3) & near_cap] = 200 + i
        tags[mine & (d >= cg.R_PIN + 1e-3) & ~near_cap] = 300 + i
    o = np.argsort(bf)
    ft = dmesh.meshtags(msh, fdim, bf[o].astype(np.int32), tags[o])

    V = fem.functionspace(msh, ("Lagrange", 2, (2,)))
    u, v, du = fem.Function(V), ufl.TestFunction(V), ufl.TrialFunction(V)
    u_seat = fem.Function(V)
    X = ufl.SpatialCoordinate(msh)
    sc = lambda val: fem.Constant(msh, PETSc.ScalarType(val))
    Rc, psi, mu_c, m0_c = sc(R), sc(0.0), sc(0.0), sc(0.0)
    G = E_PLA / (2 * (1 + NU_PLA))
    lam = E_PLA * NU_PLA / (1 - NU_PLA ** 2)                     # plane stress
    I2 = ufl.Identity(2)
    Fdef = I2 + ufl.grad(u)
    Egl = 0.5 * (Fdef.T * Fdef - I2)                               # Green-Lagrange strain
    S2 = lam * ufl.tr(Egl) * I2 + 2 * G * Egl                     # St Venant-Kirchhoff (linear PLA)
    P1 = Fdef * S2
    sig = P1 * Fdef.T / ufl.det(Fdef)                              # Cauchy stress

    # cap contact, all in the deformed configuration
    xx = X + u
    rr = ufl.sqrt(ufl.dot(xx, xx))
    nr = xx / rr
    et = ufl.as_vector([-xx[1] / rr, xx[0] / rr])
    gap = rr - Rc
    # C1-smoothed penalty ramp (avoids active-set chatter): p = kn (-g + sqrt(g^2 + G_SM^2)) / 2
    p_n = 0.5 * kn * (-gap + ufl.sqrt(gap ** 2 + G_SM ** 2))
    cross = lambda a, b: a[0] * b[1] - a[1] * b[0]
    turn = lambda w: ufl.atan2(cross(X, X + w), ufl.dot(X, X + w))   # polar-angle change of a point
    s = Rc * (turn(u) - turn(u_seat) + psi)                         # slip vs the cap surface (arc)
    t_t = -mu_c * p_n * s / ufl.sqrt(s ** 2 + EPS ** 2)
    trac_c = p_n * nr + t_t * et                                   # traction on the lobe

    ds = ufl.Measure("ds", domain=msh, subdomain_data=ft)
    dx = ufl.Measure("dx", domain=msh)
    Fres = W * ufl.inner(P1, ufl.grad(v)) * dx
    k_t = K_ROT / (W * 2 * math.pi * cg.R_PIN ** 3)              # tangential penalty -> K_ROT
    pin_terms = []
    for i, ps in enumerate(poses):
        P = ufl.as_vector([sc(ps["P"][0]), sc(ps["P"][1])])
        dX = X + u - P
        nh = (X - P) / ufl.sqrt(ufl.dot(X - P, X - P))               # from pin centre outward
        th = ufl.as_vector([-nh[1], nh[0]])
        tau0 = m0_c / (W * 2 * math.pi * cg.R_PIN ** 2)
        t_pin = -KN_PIN * ufl.dot(u, nh) * nh - k_t * ufl.dot(u, th) * th + tau0 * th
        pin_terms.append((P, dX, t_pin))
        Fres += -W * ufl.dot(t_pin, v) * ds(100 + i) - W * ufl.dot(trac_c, v) * ds(200 + i)
    F_form = fem.form(Fres)
    J_form = fem.form(ufl.derivative(Fres, u, du))
    Jm = fem_petsc.create_matrix(J_form)
    bvec = fem_petsc.create_vector(F_form)
    dvec = Jm.createVecRight()
    ksp = PETSc.KSP().create(MPI.COMM_SELF)
    ksp.setOperators(Jm)
    ksp.setType("preonly"); ksp.getPC().setType("lu"); ksp.getPC().setFactorSolverType("mumps")

    def resid():
        with bvec.localForm() as loc:
            loc.set(0.0)
        fem_petsc.assemble_vector(bvec, F_form)
        bvec.ghostUpdate(addv=PETSc.InsertMode.ADD, mode=PETSc.ScatterMode.REVERSE)
        return bvec.norm()

    forms = []
    for i, (P, dX, t_pin) in enumerate(pin_terms):
        dc = ds(200 + i)
        forms.append(dict(
            N=fem.form(W * p_n * dc),                                  # sum of pressure (normal) force
            T=fem.form(W * t_t * dc),                                  # tangential (on lobe, e_theta)
            Fx=fem.form(W * trac_c[0] * dc), Fy=fem.form(W * trac_c[1] * dc),
            Mcap=fem.form(-W * cross(xx, trac_c) * dc),                 # torque on cap about origin
            Mcap_cap=fem.form(W * mu_c * p_n * rr * dc),               # Coulomb capacity mu R N
            pxX=fem.form(W * p_n * xx[0] * dc), pxY=fem.form(W * p_n * xx[1] * dc),
            Mpin_O=fem.form(W * cross(xx, t_pin) * ds(100 + i)),        # pin moment on lobe about O
            Mpin_P=fem.form(W * cross(dX, t_pin) * ds(100 + i)),       # spring moment about pivot
            PFx=fem.form(W * t_pin[0] * ds(100 + i)), PFy=fem.form(W * t_pin[1] * ds(100 + i)),
            len_c=fem.form(ufl.conditional(ufl.lt(gap, 0), 1.0, 0.0) * dc),
            len_slide=fem.form(ufl.conditional(ufl.lt(gap, 0), 1.0, 0.0)
                               * ufl.conditional(ufl.gt(abs(s), SLIDE_S * EPS), 1.0, 0.0) * dc),
        ))
    A = lambda f: float(fem.assemble_scalar(f))

    Q = fem.functionspace(msh, ("DG", 1))
    S = sig
    vm_expr = fem.Expression(ufl.sqrt(S[0, 0] ** 2 - S[0, 0] * S[1, 1] + S[1, 1] ** 2 + 3 * S[0, 1] ** 2),
                             Q.element.interpolation_points())
    vm = fem.Function(Q)
    Xq = Q.tabulate_dof_coordinates()[:, :2]
    d_contact = np.min(np.stack([np.hypot(*(Xq - ps["C"]).T) for ps in poses]), 0)
    d_pin = np.min(np.stack([np.hypot(*(Xq - ps["P"]).T) for ps in poses]), 0)
    away = d_contact > 1.5

    def newton_pass(max_it, search):
        r = resid()
        for it in range(1, max_it + 1):
            if r < NEWTON_ATOL:
                return it - 1, True
            Jm.zeroEntries()
            fem_petsc.assemble_matrix(Jm, J_form)
            Jm.assemble()
            bvec.scale(-1.0)
            ksp.solve(bvec, dvec)
            d = dvec.array.copy()
            ub = u.x.array.copy()
            lam = 1.0
            while True:
                u.x.array[:] = ub + lam * d
                r_new = resid()
                if not search or r_new < (1 - 1e-4 * lam) * r or lam < 1.0 / 16:
                    break
                lam *= 0.5
            if not np.isfinite(r_new):
                return it, False
            r = r_new
            if DEBUG:
                print(f"      it {it} r {r:.3e} lam {lam}", flush=True)
        return max_it, r < NEWTON_ATOL

    def newton(search_first=True):
        """Newton with a backtracking line search on the residual norm (twist steps), or plain full
        steps (seating); if the first attempt fails, the other one is tried from the same start.
        Converged when the residual norm < NEWTON_ATOL (N)."""
        u0 = u.x.array.copy()
        n, ok = newton_pass(NEWTON_MAX_IT, search_first)
        if not ok:
            u.x.array[:] = u0
            n2, ok = newton_pass(NEWTON_MAX_IT, not search_first)
            n += n2
        if not ok:
            u.x.array[:] = u0
        return n, ok

    def record(step_psi, its):
        vm.interpolate(vm_expr)
        a = vm.x.array
        imax = int(np.argmax(a))
        ia = np.where(away)[0][np.argmax(a[away])]
        rec = dict(case=label, psi_rad=step_psi, psi_deg=math.degrees(step_psi), newton_its=its)
        per = []
        for i, fm in enumerate(forms):
            N, T = A(fm["N"]), A(fm["T"])
            Fx, Fy = A(fm["Fx"]), A(fm["Fy"])
            xc = np.array([A(fm["pxX"]), A(fm["pxY"])]) / max(N, 1e-30)
            # force on the cap = -(Fx, Fy); its angle from the cap inward normal at the centroid,
            # and from the line pivot -> contact centroid (0 for a two-force member)
            Fcap = -np.array([Fx, Fy])
            nin = -xc / max(np.linalg.norm(xc), 1e-30)
            PC = xc - poses[i]["P"]
            ang_n = math.degrees(math.atan2(cross(nin, Fcap), np.dot(nin, Fcap)))
            ang_PC = math.degrees(math.atan2(cross(PC, Fcap), np.dot(PC, Fcap)))
            ang_geo = math.degrees(math.atan2(cross(nin, PC), np.dot(nin, PC)))
            lc, lsl = A(fm["len_c"]), A(fm["len_slide"])
            per.append(dict(N=N, T=T, ratio=abs(T) / N if N > 0 else float("nan"),
                            mobilized=abs(T) / (float(mu_c.value) * N) if N > 0 and mu_c.value > 0 else float("nan"),
                            slide_frac=lsl / lc if lc > 0 else float("nan"), contact_len=lc,
                            Mcap=A(fm["Mcap"]), Mcap_capacity=A(fm["Mcap_cap"]),
                            Mpin_O=A(fm["Mpin_O"]), Mspring_P=A(fm["Mpin_P"]),
                            pin_force=float(np.hypot(A(fm["PFx"]), A(fm["PFy"]))),
                            force_angle_from_normal_deg=ang_n, force_angle_from_PC_deg=ang_PC,
                            geo_angle_PC_from_normal_deg=ang_geo))
        scale = N_LOBES / n_mesh
        Mcap = scale * sum(q["Mcap"] for q in per)
        Mpin = scale * sum(q["Mpin_O"] for q in per)
        q0 = per[0]
        rec.update(torque_Nm=Mcap / 1000, normal_total_N=scale * sum(q["N"] for q in per),
                   tangential_total_N=scale * sum(-q["T"] for q in per),
                   capacity_muRN_Nm=scale * sum(q["Mcap_capacity"] for q in per) / 1000,
                   pin_moment_Nm=Mpin / 1000,
                   balance_err_pct=100 * abs(Mpin - Mcap) / max(abs(Mcap), 1e-9),
                   ratio_T_over_N=q0["ratio"], ratio_all=[q["ratio"] for q in per],
                   mobilized_friction=q0["mobilized"], slide_frac=q0["slide_frac"],
                   contact_len_mm=q0["contact_len"],
                   force_angle_from_normal_deg=q0["force_angle_from_normal_deg"],
                   force_angle_from_PC_deg=q0["force_angle_from_PC_deg"],
                   geo_angle_deg=q0["geo_angle_PC_from_normal_deg"],
                   spring_moment_Nmm=q0["Mspring_P"], pin_force_N=q0["pin_force"],
                   vm_max=float(a[imax]), vm_max_at_contact_dist_mm=float(d_contact[imax]),
                   vm_max_at_pin_dist_mm=float(d_pin[imax]),
                   vm_max_away=float(a[ia]), vm_away_contact_dist_mm=float(d_contact[ia]),
                   vm_away_pin_dist_mm=float(d_pin[ia]))
        return rec

    # 1) seat the lobes: ramp M0, friction off
    for fr in [0.001, 0.01, 0.05, 0.2, 0.5, 1.0]:
        m0_c.value = fr * m0
        n, ok = newton(search_first=False)
        if not ok:
            raise RuntimeError(f"seating failed at {fr}")
    seat = record(0.0, n)
    u_seat.x.array[:] = u.x.array
    mu_c.value = mu

    # 2) twist
    hist = [seat]
    n_rejected = [0]
    snap = None
    snap_at = SF * DESIGN.get(R, ("", 1e9))[1]
    lock_like = math.tan(alpha) <= mu
    pmax = psi_max if psi_max is not None else (PSI_MAX_LOCK if lock_like else PSI_MAX)
    p, dp, fails = 0.0, PSI0, 0
    while p < pmax - 1e-15 and fails < 10:
        p_try = min(p + dp, pmax)
        psi.value = p_try
        u_prev = u.x.array.copy()
        n, ok = newton()
        rec = record(p_try, n) if ok else None
        if ok and snap is None and rec["torque_Nm"] >= snap_at:
            snap = dict(u=u.x.array.copy(), vm=vm.x.array.copy(), psi_deg=rec["psi_deg"],
                        torque_Nm=rec["torque_Nm"])
        if ok and n > MAX_ITS_ACCEPT:
            ok = False
        if ok and len(hist) > 2:
            # plausibility: the torque increment may not jump far above the last increment's rate
            a, b = hist[-2], hist[-1]
            rate = (b["torque_Nm"] - a["torque_Nm"]) / max(b["psi_rad"] - a["psi_rad"], 1e-15)
            jump = rec["torque_Nm"] - b["torque_Nm"]
            if jump > 5 * max(rate, 0) * (p_try - p) + 0.01:
                ok = False
        if not ok:
            if verbose:
                print(f"   reject psi {math.degrees(p_try):.4f} deg (its {n}, conv {rec is not None})", flush=True)
            u.x.array[:] = u_prev
            psi.value = p
            dp /= 3; fails += 1
            n_rejected[0] += 1
            continue
        p, fails = p_try, 0
        dp = min(dp * PSI_GROW, DPSI_MAX)
        hist.append(rec)
        if verbose and (len(hist) % 10 == 0 or rec["vm_max"] > SY_PLA):
            print(f"   psi {rec['psi_deg']:8.4f} deg its {n:2d} torque {rec['torque_Nm']:8.4f} N*m "
                  f"N {rec['normal_total_N']:8.2f} T/N {rec['ratio_T_over_N']:.4f} mob {rec['mobilized_friction']:.3f} "
                  f"slide {rec['slide_frac']:.2f} vm {rec['vm_max']:6.1f}/{rec['vm_max_away']:6.1f} "
                  f"bal {rec['balance_err_pct']:.1e}%", flush=True)
        if rec["vm_max_away"] > STOP_AWAY * SY_PLA and rec["vm_max"] > SY_PLA:
            break

    res = summarize(hist, alpha_deg, mu, R, h_c, n_mesh, kn, lobe, poses, m0)
    res.update(label=label, n_cells=msh.topology.index_map(2).size_local,
               n_dofs=2 * V.dofmap.index_map.size_local, runtime_s=time.perf_counter() - t0,
               lobe_range_R_mm=list(lobe_range), unconverged_end=fails >= 10,
               rejected_steps=n_rejected[0])
    res["_plot"] = (msh, u, vm, poses, snap)
    return res


def _interp_at(hist, key, target, ykey):
    """Linear interpolation of ykey where key first reaches target (None if never)."""
    for a, b in zip(hist[:-1], hist[1:]):
        if a[key] < target <= b[key]:
            f = (target - a[key]) / (b[key] - a[key])
            return a[ykey] + f * (b[ykey] - a[ykey]), a["psi_deg"] + f * (b["psi_deg"] - a["psi_deg"])
    return None, None


def summarize(hist, alpha_deg, mu, R, h_c, n_mesh, kn, lobe, poses, m0):
    tw = hist[1:]
    tq = np.array([h["torque_Nm"] for h in tw])
    alpha = math.radians(alpha_deg)
    # slip-plateau prediction from the seating spring (pin moment balance with the force at the
    # friction angle): N = M0 cos(phi)/(D sin(alpha - phi)), torque = n mu R N
    D = poses[0]["D"]
    phi = math.atan(mu)
    plateau_pred = (N_LOBES * mu * R * m0 * math.cos(phi) / (D * math.sin(alpha - phi)) / 1000
                    if alpha > phi else float("inf"))
    tq_yield, psi_yield = _interp_at(hist, "vm_max", SY_PLA, "torque_Nm")
    tq_yield_away, psi_yield_away = _interp_at(hist, "vm_max_away", SY_PLA, "torque_Nm")
    last = tw[-1]
    # lock / slip decision
    half = tw[len(tw) // 2]
    rising = last["torque_Nm"] > 1.5 * half["torque_Nm"]
    # whole-contact sliding = force-weighted mobilized friction at mu. (slide_frac uses a local
    # |s| > 3 EPS test, i.e. local |t|/(mu p) > 0.95; it flags patch-edge micro-slip and also flags
    # the stuck state of a case with tan(alpha)/mu > 0.95, e.g. case 4 at 0.94, so it is not used here)
    sliding = last["mobilized_friction"] > 0.97
    lock = (not sliding) and rising
    # ratio at the design torque and at first yield
    tag, tdes = DESIGN.get(R, ("", float("nan")))
    _, psi_des = _interp_at(hist, "torque_Nm", SF * tdes, "torque_Nm") if not math.isnan(tdes) else (None, None)
    ratio_des, _ = _interp_at(hist, "torque_Nm", SF * tdes, "ratio_T_over_N") if not math.isnan(tdes) else (None, None)
    vm_des, _ = _interp_at(hist, "torque_Nm", SF * tdes, "vm_max") if not math.isnan(tdes) else (None, None)
    vm_away_des, _ = _interp_at(hist, "torque_Nm", SF * tdes, "vm_max_away") if not math.isnan(tdes) else (None, None)
    ratio_y, _ = _interp_at(hist, "vm_max", SY_PLA, "ratio_T_over_N")
    k_lin = None
    if len(tw) > 3:
        pa = np.array([h["psi_rad"] for h in tw]); i2 = len(tw) // 2
        k_lin = (tq[-1] - tq[i2]) / (pa[-1] - pa[i2]) if pa[-1] > pa[i2] else None
    return dict(
        alpha_deg=alpha_deg, tan_alpha=math.tan(alpha), mu=mu, R_mm=R, cap_d_mm=2 * R, h_c_mm=h_c,
        n_lobes=N_LOBES, n_lobes_meshed=n_mesh, kn=kn, M0_Nmm=m0, D_mm=D,
        lobe_rotation_span_deg=math.degrees(lobe.theta_span),
        theory="lock" if math.tan(alpha) <= mu else "slip",
        outcome="lock" if lock else "slip",
        final_psi_deg=last["psi_deg"], final_torque_Nm=last["torque_Nm"],
        final_normal_N=last["normal_total_N"], final_ratio=last["ratio_T_over_N"],
        final_mobilized=last["mobilized_friction"], final_slide_frac=last["slide_frac"],
        final_vm_max=last["vm_max"], final_vm_away=last["vm_max_away"],
        final_capacity_muRN_Nm=last["capacity_muRN_Nm"],
        slip_plateau_pred_Nm=plateau_pred,
        torque_at_first_yield_Nm=tq_yield, psi_at_first_yield_deg=psi_yield,
        torque_at_yield_away_from_contact_Nm=tq_yield_away, psi_at_yield_away_deg=psi_yield_away,
        ratio_at_first_yield=ratio_y,
        design_container=tag, design_torque_Nm=SF * tdes if tdes == tdes else None,
        psi_at_design_deg=psi_des, ratio_at_design=ratio_des, vm_at_design=vm_des,
        vm_away_at_design=vm_away_des,
        torque_stiffness_Nm_per_rad=k_lin,
        max_balance_err_pct=max(h["balance_err_pct"] for h in tw if abs(h["torque_Nm"]) > 1e-6)
        if any(abs(h["torque_Nm"]) > 1e-6 for h in tw) else None,
        max_spring_moment_Nmm=max(abs(h["spring_moment_Nmm"]) for h in tw),
        history=hist)


# ----------------------------------------------------------------------------------------------
# figures
# ----------------------------------------------------------------------------------------------
def plot_geometry(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    lobe = cg.Lobe(math.radians(13.75))
    fig, axs = plt.subplots(1, 3, figsize=(15, 5.6))
    cols = ["#4C72B0", "#DD8452", "#55A868"]
    for ax, R in zip(axs, [7.5, 12.5, 17.5]):
        chk = cg.check_pose(lobe, R, N_LOBES)
        ax.add_patch(plt.Circle((0, 0), cg.RO, fill=False, ls="--", lw=0.8, color="0.4"))
        for i in range(N_LOBES):
            ps = lobe.pose(R, math.pi / 2 + 2 * math.pi * i / N_LOBES)
            o, ws = lobe.world_loops(ps)
            P = cg.loop_points(o)
            ax.fill(P[:, 0], P[:, 1], color=cols[i], alpha=0.55, lw=0)
            ax.plot(*np.vstack([P, P[:1]]).T, color=cols[i], lw=0.8)
            for wl in ws:
                Wp = cg.loop_points(wl)
                ax.fill(Wp[:, 0], Wp[:, 1], color="white", lw=0)
                ax.plot(*np.vstack([Wp, Wp[:1]]).T, color=cols[i], lw=0.6)
            ax.add_patch(plt.Circle(ps["P"], cg.R_PIN, color="k"))
            C, Pp = ps["C"], ps["P"]
            ax.plot(*np.c_[Pp, C], "k-", lw=0.8)
            ax.plot(*np.c_[C, C * 0.55], "r-", lw=0.8)
            ax.plot(*C, "ro", ms=3)
            if i == 0:
                ax.annotate(f"alpha {math.degrees(lobe.alpha):.2f} deg\nD {ps['D']:.1f} mm",
                            C, xytext=(C[0] + 9, C[1] + 2), fontsize=8, arrowprops=dict(arrowstyle="-", lw=0.5))
        ax.add_patch(plt.Circle((0, 0), R, color="0.85", ec="r", lw=1.2))
        ax.set_title(f"{2 * R:.0f} mm cap: lobe turned {chk['theta_c_deg']:.0f} deg from its 15 mm position\n"
                     f"lobe envelope radius {chk['max_radius']:.0f} mm, gap between lobes {chk['lobe_lobe_gap']:.1f} mm",
                     fontsize=9)
        ax.set_aspect("equal"); ax.set_xlim(-56, 56); ax.set_ylim(-56, 56)
        ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle("Camming ring, 3 PLA lobes on pins at ro = 32 mm (dashed), log-spiral edge alpha = 13.75 deg. "
                 "\nBlack line: pivot to contact (force line); red: cap radial. The ring turns CCW to open the cap.", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_fea(rows, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.tri as mtri
    main = [r for r in rows if r["label"].startswith("case")]
    fig = plt.figure(figsize=(16, 10.5))
    gs = fig.add_gridspec(2, 3)
    capcol = {7.5: "#4C72B0", 12.5: "#DD8452", 17.5: "#55A868"}
    ls = {"case1": "-", "case2": "--", "case3": ":", "case4": "-."}

    ax = fig.add_subplot(gs[0, 0])
    for r in [q for q in main if q["label"].startswith("case1")]:
        h = r["history"][1:]
        ax.plot([q["psi_deg"] for q in h], [q["torque_Nm"] for q in h], color=capcol[r["R_mm"]],
                label=f"{r['cap_d_mm']:.0f} mm cap")
        ax.axhline(r["design_torque_Nm"], color=capcol[r["R_mm"]], lw=0.7, ls="--")
        if r["psi_at_first_yield_deg"]:
            ax.plot(r["psi_at_first_yield_deg"], r["torque_at_first_yield_Nm"], "v", color=capcol[r["R_mm"]], ms=7)
        if r["psi_at_yield_away_deg"]:
            ax.plot(r["psi_at_yield_away_deg"], r["torque_at_yield_away_from_contact_Nm"], "s",
                    color=capcol[r["R_mm"]], ms=6)
    ax.set_xlabel("ring twist psi (deg)"); ax.set_ylabel("torque on cap (N m)")
    ax.set_title("Case 1, alpha 13.75, mu 0.5 (dry): LOCKS on all caps\n"
                 "dashed = 1.5 x design torque; v = first yield (contact), square = yield away from contact",
                 fontsize=9)
    ax.legend(fontsize=8, frameon=False); ax.set_xlim(left=0); ax.set_ylim(bottom=0)

    ax = fig.add_subplot(gs[0, 1])
    for r in main:
        h = r["history"][1:]
        c = r["label"].split("_")[0]
        ax.plot([q["psi_deg"] for q in h], [max(q["torque_Nm"], 1e-5) for q in h], ls=ls[c],
                color=capcol[r["R_mm"]], lw=1.2)
        if r["outcome"] == "slip" and np.isfinite(r["slip_plateau_pred_Nm"]):
            ax.plot([h[-1]["psi_deg"]], [r["slip_plateau_pred_Nm"]], "k_", ms=10)
    for c, name in [("case1", "1: a 13.75, mu 0.5"), ("case2", "2: a 13.75, mu 0.15"),
                    ("case3", "3: a 30, mu 0.5"), ("case4", "4: a 8, mu 0.15")]:
        ax.plot([], [], ls=ls[c], color="k", label=name)
    ax.set_yscale("log"); ax.set_xlim(0, 1.0); ax.set_ylim(1e-4, 20)
    ax.set_xlabel("ring twist psi (deg)"); ax.set_ylabel("torque on cap (N m, log)")
    ax.set_title("All cases (colour = cap). Slip cases plateau at the torque the 5 N mm\n"
                 "seating spring can hold (black tick = closed-form plateau)", fontsize=9)
    ax.legend(fontsize=8, frameon=False, loc="lower right")

    ax = fig.add_subplot(gs[0, 2])
    for r in main:
        h = r["history"][2:]
        c = r["label"].split("_")[0]
        ax.plot([q["psi_deg"] for q in h], [q["ratio_T_over_N"] for q in h], ls=ls[c], color=capcol[r["R_mm"]])
    for val, txt in [(math.tan(math.radians(13.75)), "tan 13.75"), (math.tan(math.radians(30)), "tan 30"),
                     (math.tan(math.radians(8)), "tan 8"), (0.5, "mu 0.5"), (0.15, "mu 0.15")]:
        ax.axhline(val, color="0.5", lw=0.6, ls="-" if txt.startswith("tan") else ":")
        ax.text(0.98, val, txt, fontsize=7, ha="right", va="bottom", color="0.3")
    ax.set_xscale("log"); ax.set_xlim(1e-4, 4); ax.set_ylim(0, 0.65)
    ax.set_xlabel("ring twist psi (deg, log)"); ax.set_ylabel("contact T / N")
    ax.set_title("Tangential / normal force at the contact. Lock: -> tan(alpha).\n"
                 "Slip: capped at mu (the contact slides)", fontsize=9)

    ax = fig.add_subplot(gs[1, 0])
    for r in main:
        h = r["history"][2:]
        c = r["label"].split("_")[0]
        ax.plot([q["psi_deg"] for q in h], [q["mobilized_friction"] for q in h], ls=ls[c], color=capcol[r["R_mm"]])
    ax.axhline(1.0, color="k", lw=0.6)
    ax.set_xscale("log"); ax.set_xlim(1e-4, 4); ax.set_ylim(0, 1.05)
    ax.set_xlabel("ring twist psi (deg, log)"); ax.set_ylabel("mobilized friction |T| / (mu N)")
    ax.set_title("1 = whole contact sliding. Lock cases settle at tan(alpha)/mu\n"
                 "(0.49 for case 1, 0.94 for case 4)", fontsize=9)

    ref = next((r for r in main if r["label"] == "case1_25mm"), main[0])
    msh, u, vm, poses, snap = ref["_plot"]
    for k, (ax, zoom) in enumerate([(fig.add_subplot(gs[1, 1]), False), (fig.add_subplot(gs[1, 2]), True)]):
        V1 = fem.functionspace(msh, ("Lagrange", 1, (2,)))
        Vs = fem.functionspace(msh, ("Lagrange", 1))
        uu = fem.Function(u.function_space)
        vmf = fem.Function(vm.function_space)
        if snap is not None:
            uu.x.array[:] = snap["u"]; vmf.x.array[:] = snap["vm"]
        else:
            uu.x.array[:] = u.x.array; vmf.x.array[:] = vm.x.array
        u1 = fem.Function(V1); u1.interpolate(uu)
        s1 = fem.Function(Vs); s1.interpolate(vmf)
        X = V1.tabulate_dof_coordinates()[:, :2]
        cells = V1.dofmap.list
        mag = 1.0 if zoom else 10.0
        Xd = X + mag * u1.x.array.reshape(-1, 2)
        tri = mtri.Triangulation(Xd[:, 0], Xd[:, 1], cells)
        tp = ax.tripcolor(tri, s1.x.array, shading="gouraud", cmap="magma", vmin=0, vmax=SY_PLA)
        ax.add_patch(plt.Circle((0, 0), ref["R_mm"], fill=False, color="c", lw=1.0))
        C = poses[0]["C"]
        if zoom:
            ax.set_xlim(C[0] - 1.2, C[0] + 1.2); ax.set_ylim(C[1] - 1.2, C[1] + 1.2)
            ax.triplot(mtri.Triangulation(X[:, 0], X[:, 1], cells), lw=0.1, color="w", alpha=0.3)
            ax.set_title(f"zoom on the contact (true scale), peak {float(snap['vm'].max() if snap else vm.x.array.max()):.0f} MPa: "
                         "Hertz-type contact stress", fontsize=9)
        else:
            ax.set_title(f"25 mm cap, case 1 at 1.5 x design torque ({snap['torque_Nm']:.2f} N m, "
                         f"psi {snap['psi_deg']:.2f} deg)\nvon Mises (MPa, clipped at yield 40), deformation x10",
                         fontsize=9)
            Pp = poses[0]["P"]
            ax.set_xlim(Pp[0] - 22, Pp[0] + 22); ax.set_ylim(Pp[1] - 26, Pp[1] + 12)
        ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
        fig.colorbar(tp, ax=ax, shrink=0.75, label="von Mises (MPa)")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ----------------------------------------------------------------------------------------------
# driver
# ----------------------------------------------------------------------------------------------
HKEYS = ["case", "psi_deg", "psi_rad", "newton_its", "torque_Nm", "normal_total_N", "tangential_total_N",
         "capacity_muRN_Nm", "pin_moment_Nm", "balance_err_pct", "ratio_T_over_N", "mobilized_friction",
         "slide_frac", "contact_len_mm", "force_angle_from_normal_deg", "force_angle_from_PC_deg",
         "geo_angle_deg", "spring_moment_Nmm", "pin_force_N", "vm_max", "vm_max_at_contact_dist_mm",
         "vm_max_at_pin_dist_mm", "vm_max_away", "vm_away_contact_dist_mm", "vm_away_pin_dist_mm"]


def at_psi(r, psi_deg, key):
    h = r["history"]
    for a, b in zip(h[:-1], h[1:]):
        if a["psi_deg"] <= psi_deg <= b["psi_deg"]:
            f = (psi_deg - a["psi_deg"]) / (b["psi_deg"] - a["psi_deg"])
            return a[key] + f * (b[key] - a[key])
    return None


def table(rows):
    out = [f"{'case':16} {'alpha':>5} {'mu':>4} {'cap':>3} {'theory':>6} {'FEA':>5} {'T/N@des':>7} "
           f"{'tan a':>5} {'mob':>5} {'slide':>5} {'tq_end':>7} {'plateau':>7} {'des':>5} {'psi@des':>7} "
           f"{'tq@yC':>6} {'tq@yA':>6} {'bal%':>7}"]
    f = lambda x, w, p: f"{x:{w}.{p}f}" if isinstance(x, (int, float)) and x is not None else f"{'-':>{w}}"
    for r in rows:
        out.append(f"{r['label']:16} {r['alpha_deg']:5.2f} {r['mu']:4.2f} {r['cap_d_mm']:3.0f} {r['theory']:>6} "
                   f"{r['outcome']:>5} {f(r['ratio_at_design'], 7, 4)} {r['tan_alpha']:5.3f} "
                   f"{r['final_mobilized']:5.3f} {r['final_slide_frac']:5.2f} {r['final_torque_Nm']:7.4f} "
                   f"{f(r['slip_plateau_pred_Nm'] if np.isfinite(r['slip_plateau_pred_Nm']) else None, 7, 4)} "
                   f"{f(r['design_torque_Nm'], 5, 2)} {f(r['psi_at_design_deg'], 7, 3)} "
                   f"{f(r['torque_at_first_yield_Nm'], 6, 2)} {f(r['torque_at_yield_away_from_contact_Nm'], 6, 2)} "
                   f"{r["max_balance_err_pct"] or 0:7.1e}")
    return "\n".join(out)


def main():
    t0 = time.perf_counter()
    rows = []
    caps = [(7.5, "15mm"), (12.5, "25mm"), (17.5, "35mm")]
    plan = []
    for R, tag in caps:
        plan.append(dict(alpha_deg=13.75, mu=0.5, R=R, label=f"case1_{tag}"))
        plan.append(dict(alpha_deg=13.75, mu=0.15, R=R, label=f"case2_{tag}"))
        plan.append(dict(alpha_deg=30.0, mu=0.5, R=R, label=f"case3_{tag}"))
    plan.append(dict(alpha_deg=8.0, mu=0.15, R=12.5, label="case4_25mm", lobe_range=(10.0, 15.0)))
    for p in plan:
        print(f"{p['label']}: alpha {p['alpha_deg']}, mu {p['mu']}, cap {2 * p['R']:.0f} mm", flush=True)
        rows.append(run_case(p["alpha_deg"], p["mu"], p["R"], label=p["label"],
                             lobe_range=p.get("lobe_range", (7.5, 17.5))))
        r = rows[-1]
        print(f"  -> {r['outcome']} (theory {r['theory']}), end torque {r['final_torque_Nm']:.4f} N m, "
              f"T/N {r['final_ratio']:.4f}, {r['runtime_s']:.0f} s, rejected steps {r['rejected_steps']}", flush=True)

    # checks on case 1, 25 mm cap
    checks = []
    PSI_CHK = 1.0
    for kw, lab in [(dict(h_c=0.08), "mesh_h0.08"), (dict(h_c=0.04), "mesh_h0.04"), (dict(h_c=0.02), "mesh_h0.02"),
                    (dict(kn=3 * KN), "penalty_x3"), (dict(n_mesh=N_LOBES, h_c=0.08), "all3lobes_h0.08"),
                    (dict(m0=2 * M0), "seat_M0x2")]:
        print(f"check {lab}", flush=True)
        r = run_case(13.75, 0.5, 12.5, psi_max=math.radians(PSI_CHK), label=lab, verbose=False, **kw)
        checks.append(r)
    r = run_case(13.75, 0.15, 12.5, m0=2 * M0, label="case2_25mm_M0x2", verbose=False)
    checks.append(r)
    conv = []
    for r in checks:
        conv.append(dict(label=r["label"], h_c_mm=r["h_c_mm"], kn=r["kn"], n_lobes_meshed=r["n_lobes_meshed"],
                         M0_Nmm=r["M0_Nmm"], n_dofs=r["n_dofs"], outcome=r["outcome"],
                         torque_at_0p5deg_Nm=at_psi(r, 0.5, "torque_Nm"),
                         vm_max_at_0p5deg=at_psi(r, 0.5, "vm_max"), vm_away_at_0p5deg=at_psi(r, 0.5, "vm_max_away"),
                         ratio_at_0p5deg=at_psi(r, 0.5, "ratio_T_over_N"),
                         torque_at_first_yield_Nm=r["torque_at_first_yield_Nm"],
                         psi_at_design_deg=r["psi_at_design_deg"], final_torque_Nm=r["final_torque_Nm"],
                         slip_plateau_pred_Nm=r["slip_plateau_pred_Nm"]))
    print("\n" + table(rows))
    print("\nchecks (case 1, 25 mm cap, values at psi 0.5 deg):")
    for c in conv:
        print("  " + ", ".join(f"{k} {v:.4g}" if isinstance(v, float) else f"{k} {v}" for k, v in c.items()))

    plot_geometry(os.path.join(FIG, "cam_ring_geometry.png"))
    plot_fea(rows, os.path.join(FIG, "cam_ring_fea.png"))
    with open(os.path.join(HERE, "cam_fea_history.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(HKEYS)
        for r in rows + checks:
            for h in r["history"]:
                w.writerow([h["case"]] + [f"{h[k]:.6g}" if isinstance(h[k], float) else h[k] for k in HKEYS[1:]])
    geo = [cg.check_pose(cg.Lobe(math.radians(13.75)), R, N_LOBES) for R, _ in caps]
    out = {"model": __doc__.split("Run:")[0].strip(),
           "params": dict(W=W, E=E_PLA, nu=NU_PLA, yield_MPa=SY_PLA, n_lobes=N_LOBES, ro=cg.RO, r_pin=cg.R_PIN,
                          r_hub=cg.R_HUB, band=cg.T_BAND, web=cg.W_WEB, kn=KN, kn_pin=KN_PIN, k_rot=K_ROT, M0=M0,
                          eps_friction=EPS, g_smooth=G_SM, h_contact=H_C, h_far=H_FAR, safety_factor=SF,
                          design_torques_Nm={str(2 * k): v[1] for k, v in DESIGN.items()}),
           "geometry_checks_alpha13.75": geo,
           "checks_case1_25mm": conv,
           "cases": [{k: v for k, v in r.items() if k not in ("_plot", "history")} for r in rows],
           "check_runs": [{k: v for k, v in r.items() if k not in ("_plot", "history")} for r in checks]}
    json.dump(out, open(os.path.join(HERE, "cam_fea_results.json"), "w"), indent=1, default=float)
    print(f"wrote cam_fea_results.json, cam_fea_history.csv, figures/cam_ring_geometry.png, "
          f"figures/cam_ring_fea.png ({time.perf_counter() - t0:.0f} s)")


if __name__ == "__main__":
    main()
