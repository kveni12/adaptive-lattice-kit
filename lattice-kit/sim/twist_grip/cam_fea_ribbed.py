"""Contact FEA: do grooved lobes that mesh with a cap's vertical ribs still lock at lotion-low friction?

Same model as cam_fea.py (plane stress PLA lobe on a pin, rigid cap, penalty contact, regularized Coulomb
friction, twist applied as the cap turning by -psi in the rim frame), with the round cap replaced by a
ribbed one and, optionally, the lobe's contact face grooved to fit the ribs.

Ribbed cap (ASSUMED knurl, typical of ribbed screw caps; not measured): crest radius R0 = 12.5 mm (25 mm
cap), sinusoidal ribs, depth 0.4 mm, N = 52 ribs (pitch 1.51 mm at the crest). In the cap frame
    R(theta) = R0 - (d/2) (1 - cos(N (theta - theta0))),   theta0 = polar angle of the seated contact.
The steepest flank tilts the surface normal by beta = atan((d/2) N / R0) = 39.8 deg from the cap radial.
In the rim frame the cap has turned by -psi, so the surface is r = R(phi + psi). Contact uses
f = r - R(phi + psi): normal n = grad f / |grad f| (grad f = e_r - R'/r e_theta), gap = f / |grad f|,
friction along the surface tangent t = e_z x n on the slip of the lobe point relative to the cap surface,
    s = (r - r_seat)(e_r . t) + r (dphi_lobe + psi)(e_theta . t).

Grooved lobe: the designer's lobe (alpha 22.62 deg, band 14.5-35.5 mm, 8 mm tall, 4 lobes) posed on the
crest circle, its spiral face replaced by min(spiral, rib surface + 5 um) wherever the spiral comes within
the rib depth of the cap, so 3-4 teeth sit in the cap's valleys (molded fit, as a TPU-free printed PLA
lobe with matching grooves). Smooth lobe: the plain spiral, touching the rib crests.

Wedge prediction: a tooth bearing on a flank tilted beta from the radial transmits up to
T / N_radial = tan(beta + atan(mu)) before it slides, so the lobe locks if alpha <= beta + atan(mu)
(22.6 <= 39.8 + 5.7 deg at mu 0.10). On rib crests (smooth lobe) the normal is radial: slip if tan(alpha) > mu.

Cases (mu 0.10, lotion-like; 25 mm cap):
  1 smooth lobe, smooth cap      (cam_fea.run_case, the original model)
  1b smooth lobe, smooth cap     (this file's model with d = 0, a consistency check against case 1)
  2 smooth lobe, ribbed cap
  3 grooved lobe, ribbed cap
  4 grooved lobe, ribbed cap, mu 0.5 (dry check)
Run (fenicsx-sim env):  ../../../fenicsx-sim/env/bin/python cam_fea_ribbed.py
Writes cam_fea_ribbed_results.json, cam_fea_ribbed_history.csv, figures/cam_ribbed_fea.png.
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
import cam_fea as cf  # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
FIG = os.path.join(ROOT, "figures")
D = json.load(open(os.path.join(ROOT, "design_tool", "out", "test12_dry", "design.json")))
S = D["lobe_sets"][0]
ALPHA = S["alpha_deg"]
RANGE = (S["band_mm"][0] / 2, S["band_mm"][1] / 2)
cf.W = S["lobe_h"]
cf.N_LOBES = S["n_lobes"]

R0 = 12.5              # crest radius, mm
DEPTH = 0.4            # rib depth, mm (assumed)
N_RIB = 52             # ribs round the cap (pitch 2 pi R0 / N = 1.51 mm)
CLEAR = 0.005          # tooth-to-valley clearance of the molded grooves, mm
H_T = 0.04             # mesh size along the toothed face
MU_LOTION = 0.10
PSI_MAX = math.radians(1.5)


def beta_deg(depth=DEPTH, n=N_RIB, r0=R0):
    return math.degrees(math.atan(0.5 * depth * n / r0))


def rib_R(theta, theta0, depth=DEPTH):
    return R0 - 0.5 * depth * (1 - np.cos(N_RIB * (theta - theta0)))


def grooved_face(pts, C, theta0, depth):
    """Spiral polyline (world) -> grooved where it comes within the rib depth of the cap."""
    s = cg._arclen(pts)
    sc = s[np.argmin(np.hypot(*(pts - C).T))]
    # dense near the contact, coarse elsewhere
    fine = np.abs(s - sc) < 6.0
    si = np.unique(np.r_[s[~fine], np.arange(sc - 6.0, sc + 6.0, 0.015)])
    si = si[(si >= 0) & (si <= s[-1])]
    p = np.c_[np.interp(si, s, pts[:, 0]), np.interp(si, s, pts[:, 1])]
    r = np.hypot(*p.T)
    th = np.arctan2(p[:, 1], p[:, 0])
    # teeth only where the spiral is within the rib depth of the crest circle, tapering to none at that
    # depth (full depth at the contact), so the face stays a spiral away from the ribs
    wgt = np.clip(1 - (r - R0) / depth, 0, 1)
    rn = r - wgt * np.maximum(0.0, r - (rib_R(th, theta0, depth) + CLEAR))
    out = np.c_[rn * np.cos(th), rn * np.sin(th)]
    teeth = (wgt > 0) & (r - rn > 1e-3)
    return out, out[teeth]


def build_mesh(lobe, R, grooved, depth):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("camrib")
    occ = gmsh.model.occ
    ps = lobe.pose(R, math.pi / 2)
    theta0 = math.atan2(ps["C"][1], ps["C"][0])
    outline, wins = lobe.world_loops(ps)
    tooth_pts = np.zeros((0, 2))
    if grooved:
        kind, p = outline[0]
        assert kind == "curve"
        newp, tooth_pts = grooved_face(p, ps["C"], theta0, depth)
        outline = [("curve", newp)] + outline[1:]
    loops = [cf._curve_loop(occ, outline)] + [cf._curve_loop(occ, w) for w in wins]
    loops.append(occ.addCurveLoop([occ.addCircle(ps["P"][0], ps["P"][1], 0, cg.R_PIN)]))
    surf = occ.addPlaneSurface(loops)
    occ.synchronize()
    gmsh.model.addPhysicalGroup(2, [surf], 1)
    f = gmsh.model.mesh.field
    fields = []

    def ball(cx, cy, r, v, th):
        b = f.add("Ball")
        f.setNumber(b, "Radius", r); f.setNumber(b, "Thickness", th)
        f.setNumber(b, "VIn", v); f.setNumber(b, "VOut", cf.H_FAR)
        f.setNumber(b, "XCenter", cx); f.setNumber(b, "YCenter", cy); f.setNumber(b, "ZCenter", 0)
        fields.append(b)

    C = ps["C"]
    if grooved or depth > 0:
        # fine strip along the face over +-4.5 mm round the contact
        sp = cg.loop_points([outline[0]])
        sp = sp[np.hypot(*(sp - C).T) < 4.5]
        for q in sp[:: max(1, len(sp) // 120)]:
            ball(q[0], q[1], 0.35, H_T, 0.3)
        ball(C[0], C[1], 5.0, 0.15, 1.5)
    else:
        for r, v, th in [(0.35, cf.H_C, 0.3), (1.2, 3 * cf.H_C, 1.0)]:
            ball(C[0], C[1], r, v, th)
    ball(C[0], C[1], 3.0 if not grooved else 7.0, 0.25, 2.0)
    ball(ps["P"][0], ps["P"][1], cg.R_PIN + 0.8, cf.H_PIN, 1.5)
    mn = f.add("Min")
    f.setNumbers(mn, "FieldsList", fields)
    f.setAsBackgroundMesh(mn)
    for k, v in [("Mesh.MeshSizeExtendFromBoundary", 0), ("Mesh.MeshSizeFromPoints", 0),
                 ("Mesh.MeshSizeFromCurvature", 0), ("Mesh.MeshSizeMax", cf.H_FAR), ("Mesh.Algorithm", 6)]:
        gmsh.option.setNumber(k, v)
    gmsh.model.mesh.generate(2)
    msh, ct, _ = io.gmshio.model_to_mesh(gmsh.model, MPI.COMM_SELF, 0, gdim=2)
    gmsh.finalize()
    return msh, [ps], theta0, tooth_pts


def run_ribbed(mu, depth, grooved, label, psi_max=PSI_MAX, verbose=True):
    t0 = time.perf_counter()
    alpha = math.radians(ALPHA)
    lobe = cg.Lobe(alpha, *RANGE)
    msh, poses, theta0, tooth_pts = build_mesh(lobe, R0, grooved, depth)
    ps = poses[0]
    fdim = 1
    msh.topology.create_connectivity(fdim, 2)
    bf = dmesh.exterior_facet_indices(msh.topology)
    mid = dmesh.compute_midpoints(msh, fdim, bf)[:, :2]
    tags = np.zeros(len(bf), np.int32)
    d = np.hypot(*(mid - ps["P"]).T)
    tags[d < cg.R_PIN + 1e-3] = 100
    near_cap = np.hypot(*mid.T) < R0 + 2.0
    tags[(d >= cg.R_PIN + 1e-3) & near_cap] = 200
    tags[(d >= cg.R_PIN + 1e-3) & ~near_cap] = 300
    o = np.argsort(bf)
    ft = dmesh.meshtags(msh, fdim, bf[o].astype(np.int32), tags[o])

    V = fem.functionspace(msh, ("Lagrange", 2, (2,)))
    u, v, du = fem.Function(V), ufl.TestFunction(V), ufl.TrialFunction(V)
    u_seat = fem.Function(V)
    X = ufl.SpatialCoordinate(msh)
    sc = lambda val: fem.Constant(msh, PETSc.ScalarType(val))
    psi, mu_c, m0_c = sc(0.0), sc(0.0), sc(0.0)
    G = cf.E_PLA / (2 * (1 + cf.NU_PLA))
    lam = cf.E_PLA * cf.NU_PLA / (1 - cf.NU_PLA ** 2)
    I2 = ufl.Identity(2)
    Fdef = I2 + ufl.grad(u)
    Egl = 0.5 * (Fdef.T * Fdef - I2)
    S2 = lam * ufl.tr(Egl) * I2 + 2 * G * Egl
    P1 = Fdef * S2
    sig = P1 * Fdef.T / ufl.det(Fdef)

    xx = X + u
    rr = ufl.sqrt(ufl.dot(xx, xx))
    er = xx / rr
    et = ufl.as_vector([-xx[1] / rr, xx[0] / rr])
    phi = ufl.atan2(xx[1], xx[0])
    arg = N_RIB * (phi + psi - theta0)
    Rcap = R0 - 0.5 * depth * (1 - ufl.cos(arg))
    dR = -0.5 * depth * N_RIB * ufl.sin(arg)                        # dR/dtheta
    gnorm = ufl.sqrt(1 + (dR / rr) ** 2)
    n = (er - (dR / rr) * et) / gnorm                                # outward cap normal at the lobe point
    t = ufl.as_vector([-n[1], n[0]])
    gap = (rr - Rcap) / gnorm
    p_n = 0.5 * cf.KN * (-gap + ufl.sqrt(gap ** 2 + cf.G_SM ** 2))
    cross = lambda a, b: a[0] * b[1] - a[1] * b[0]
    turn = lambda w: ufl.atan2(cross(X, X + w), ufl.dot(X, X + w))
    r_seat = ufl.sqrt(ufl.dot(X + u_seat, X + u_seat))
    s = (rr - r_seat) * ufl.dot(er, t) + rr * (turn(u) - turn(u_seat) + psi) * ufl.dot(et, t)
    t_t = -mu_c * p_n * s / ufl.sqrt(s ** 2 + cf.EPS ** 2)
    trac_c = p_n * n + t_t * t

    ds = ufl.Measure("ds", domain=msh, subdomain_data=ft)
    dx = ufl.Measure("dx", domain=msh)
    W = cf.W
    Fres = W * ufl.inner(P1, ufl.grad(v)) * dx
    k_t = cf.K_ROT / (W * 2 * math.pi * cg.R_PIN ** 3)
    P = ufl.as_vector([sc(ps["P"][0]), sc(ps["P"][1])])
    dX = X + u - P
    nh = (X - P) / ufl.sqrt(ufl.dot(X - P, X - P))
    th = ufl.as_vector([-nh[1], nh[0]])
    tau0 = m0_c / (W * 2 * math.pi * cg.R_PIN ** 2)
    t_pin = -cf.KN_PIN * ufl.dot(u, nh) * nh - k_t * ufl.dot(u, th) * th + tau0 * th
    Fres += -W * ufl.dot(t_pin, v) * ds(100) - W * ufl.dot(trac_c, v) * ds(200)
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

    dc = ds(200)
    forms = dict(
        N=fem.form(W * p_n * dc),
        Tabs=fem.form(W * abs(t_t) * dc),
        Frad=fem.form(W * ufl.dot(trac_c, er) * dc),                     # = radial force pressing the cap, inward +
        Ftan=fem.form(W * ufl.dot(trac_c, et) * dc),
        Mcap=fem.form(-W * cross(xx, trac_c) * dc),
        Mcap_cap=fem.form(W * mu_c * p_n * rr * dc),
        Mpin_O=fem.form(W * cross(xx, t_pin) * ds(100)),
        Mpin_P=fem.form(W * cross(dX, t_pin) * ds(100)),
        len_c=fem.form(ufl.conditional(ufl.lt(gap, 0), 1.0, 0.0) * dc),
    )
    A = lambda fm: float(fem.assemble_scalar(fm))
    Q = fem.functionspace(msh, ("DG", 1))
    vm_expr = fem.Expression(ufl.sqrt(sig[0, 0] ** 2 - sig[0, 0] * sig[1, 1] + sig[1, 1] ** 2
                                      + 3 * sig[0, 1] ** 2), Q.element.interpolation_points())
    vm = fem.Function(Q)
    Xq = Q.tabulate_dof_coordinates()[:, :2]
    d_contact = np.hypot(*(Xq - ps["C"]).T)
    near_face = np.hypot(*Xq.T) < R0 + 1.0                            # within ~1 mm of the cap: contact zone
    away = (d_contact > 1.5) & ~near_face

    def newton_pass(max_it, search):
        r = resid()
        for it in range(1, max_it + 1):
            if r < cf.NEWTON_ATOL:
                return it - 1, True
            Jm.zeroEntries()
            fem_petsc.assemble_matrix(Jm, J_form)
            Jm.assemble()
            bvec.scale(-1.0)
            ksp.solve(bvec, dvec)
            dd = dvec.array.copy()
            ub = u.x.array.copy()
            lm = 1.0
            while True:
                u.x.array[:] = ub + lm * dd
                r_new = resid()
                if not search or r_new < (1 - 1e-4 * lm) * r or lm < 1.0 / 16:
                    break
                lm *= 0.5
            if not np.isfinite(r_new):
                return it, False
            r = r_new
        return max_it, r < cf.NEWTON_ATOL

    def newton(search_first=True):
        u0 = u.x.array.copy()
        k, ok = newton_pass(cf.NEWTON_MAX_IT, search_first)
        if not ok:
            u.x.array[:] = u0
            k2, ok = newton_pass(cf.NEWTON_MAX_IT, not search_first)
            k += k2
        if not ok:
            u.x.array[:] = u0
        return k, ok

    scale = cf.N_LOBES

    def record(step_psi, its):
        vm.interpolate(vm_expr)
        a = vm.x.array
        imax = int(np.argmax(a))
        ia = np.where(away)[0][np.argmax(a[away])]
        Nn, Tabs, Fr, Ft = A(forms["N"]), A(forms["Tabs"]), A(forms["Frad"]), A(forms["Ftan"])
        Mcap, Mpin = A(forms["Mcap"]), A(forms["Mpin_O"])
        muv = float(mu_c.value)
        return dict(case=label, psi_rad=step_psi, psi_deg=math.degrees(step_psi), newton_its=its,
                    torque_Nm=scale * Mcap / 1000, normal_total_N=scale * Nn,
                    radial_total_N=scale * Fr, tangential_total_N=scale * Ft,
                    ratio_T_over_N=abs(Ft) / Fr if Fr > 0 else float("nan"),       # cap-frame T / N_radial
                    mobilized_friction=Tabs / (muv * Nn) if Nn > 0 and muv > 0 else float("nan"),
                    capacity_muRN_Nm=scale * A(forms["Mcap_cap"]) / 1000,
                    balance_err_pct=100 * abs(Mpin - Mcap) / max(abs(Mcap), 1e-9),
                    spring_moment_Nmm=A(forms["Mpin_P"]), contact_len_mm=A(forms["len_c"]),
                    vm_max=float(a[imax]), vm_max_at_contact_dist_mm=float(d_contact[imax]),
                    vm_max_away=float(a[ia]))

    for fr in [0.001, 0.01, 0.05, 0.2, 0.5, 1.0]:
        m0_c.value = fr * cf.M0
        k, ok = newton(search_first=False)
        if not ok:
            raise RuntimeError(f"{label}: seating failed at {fr}")
    hist = [record(0.0, k)]
    u_seat.x.array[:] = u.x.array
    mu_c.value = mu

    design = cf.SF * cf.DESIGN[12.5][1]
    snap = None
    p, dp, fails, rejected = 0.0, cf.PSI0, 0, 0
    while p < psi_max - 1e-15 and fails < 10:
        p_try = min(p + dp, psi_max)
        psi.value = p_try
        u_prev = u.x.array.copy()
        k, ok = newton()
        rec = record(p_try, k) if ok else None
        if ok and k > cf.MAX_ITS_ACCEPT:
            ok = False
        if ok and len(hist) > 2:
            a_, b_ = hist[-2], hist[-1]
            rate = (b_["torque_Nm"] - a_["torque_Nm"]) / max(b_["psi_rad"] - a_["psi_rad"], 1e-15)
            if rec["torque_Nm"] - b_["torque_Nm"] > 5 * max(rate, 0) * (p_try - p) + 0.01:
                ok = False
        if not ok:
            if verbose:
                print(f"   reject psi {math.degrees(p_try):.4f} deg (its {k})", flush=True)
            u.x.array[:] = u_prev
            psi.value = p
            dp /= 3; fails += 1; rejected += 1
            continue
        p, fails = p_try, 0
        dp = min(dp * cf.PSI_GROW, cf.DPSI_MAX)
        hist.append(rec)
        if snap is None and rec["torque_Nm"] >= design:
            snap = dict(u=u.x.array.copy(), vm=vm.x.array.copy(), psi_deg=rec["psi_deg"],
                        torque_Nm=rec["torque_Nm"])
        if verbose and len(hist) % 10 == 0:
            print(f"   psi {rec['psi_deg']:7.4f} its {k:2d} torque {rec['torque_Nm']:8.4f} Nr {rec['radial_total_N']:8.2f} "
                  f"T/N {rec['ratio_T_over_N']:.4f} mob {rec['mobilized_friction']:.3f} vm {rec['vm_max']:6.1f}/"
                  f"{rec['vm_max_away']:6.1f} bal {rec['balance_err_pct']:.1e}%", flush=True)
        if rec["torque_Nm"] > 2.5 * design and rec["vm_max_away"] > cf.SY_PLA:
            break
    if snap is None:
        snap = dict(u=u.x.array.copy(), vm=vm.x.array.copy(), psi_deg=hist[-1]["psi_deg"],
                    torque_Nm=hist[-1]["torque_Nm"])
    tw = hist[1:]
    last, half = tw[-1], tw[len(tw) // 2]
    rising = last["torque_Nm"] > 1.5 * half["torque_Nm"]
    sliding = last["mobilized_friction"] > 0.97
    beta = beta_deg(depth) if depth > 0 else 0.0
    wedge = ("lock" if ALPHA <= beta + math.degrees(math.atan(mu)) else "slip") if grooved else \
        ("lock" if math.tan(alpha) <= mu else "slip")
    t_y, _ = cf._interp_at(hist, "vm_max", cf.SY_PLA, "torque_Nm")
    vm_des, _ = cf._interp_at(hist, "torque_Nm", design, "vm_max")
    res = dict(label=label, mu=mu, rib_depth_mm=depth, n_ribs=N_RIB if depth > 0 else 0,
               grooved=grooved, alpha_deg=ALPHA, tan_alpha=math.tan(alpha), beta_flank_deg=beta,
               # lock = torque keeps rising past the design torque. (Mobilized friction is not used: on rib
               # flanks the local contact may slide along the flank while the tooth still carries the load.)
               wedge_prediction=wedge,
               outcome="lock" if (rising and max(h["torque_Nm"] for h in tw) >= design) else "slip",
               flank_sliding_at_end=sliding,
               final_psi_deg=last["psi_deg"], final_torque_Nm=last["torque_Nm"],
               max_torque_Nm=max(h["torque_Nm"] for h in tw), design_torque_Nm=design,
               reached_design=max(h["torque_Nm"] for h in tw) >= design,
               final_ratio_T_over_Nradial=last["ratio_T_over_N"], final_mobilized=last["mobilized_friction"],
               torque_at_first_yield_Nm=t_y, vm_at_design=vm_des, final_vm_max=last["vm_max"],
               final_vm_max_dist_from_contact_mm=last["vm_max_at_contact_dist_mm"],
               final_vm_away=last["vm_max_away"],
               max_balance_err_pct=max(h["balance_err_pct"] for h in tw if abs(h["torque_Nm"]) > 1e-4)
               if any(abs(h["torque_Nm"]) > 1e-4 for h in tw) else None,
               n_cells=msh.topology.index_map(2).size_local, n_dofs=2 * V.dofmap.index_map.size_local,
               rejected_steps=rejected, unconverged_end=fails >= 10,
               runtime_s=time.perf_counter() - t0, history=hist)
    res["_plot"] = (msh, u, vm, ps, snap, theta0, depth, V)
    return res


def run_smooth_reference(mu, label):
    r = cf.run_case(ALPHA, mu, R0, label=label, lobe_range=RANGE, psi_max=PSI_MAX, verbose=False)
    tw = r["history"][1:]
    design = cf.SF * cf.DESIGN[12.5][1]
    return dict(label=label, mu=mu, rib_depth_mm=0.0, n_ribs=0, grooved=False, alpha_deg=ALPHA,
                tan_alpha=math.tan(math.radians(ALPHA)), beta_flank_deg=0.0,
                wedge_prediction=r["theory"], outcome=r["outcome"], final_psi_deg=r["final_psi_deg"],
                final_torque_Nm=r["final_torque_Nm"], max_torque_Nm=max(h["torque_Nm"] for h in tw),
                design_torque_Nm=design, reached_design=max(h["torque_Nm"] for h in tw) >= design,
                final_ratio_T_over_Nradial=r["final_ratio"], final_mobilized=r["final_mobilized"],
                torque_at_first_yield_Nm=r["torque_at_first_yield_Nm"], vm_at_design=r["vm_at_design"],
                final_vm_max=r["final_vm_max"], final_vm_away=r["final_vm_away"],
                max_balance_err_pct=r["max_balance_err_pct"], n_dofs=r["n_dofs"],
                rejected_steps=r["rejected_steps"], runtime_s=r["runtime_s"], history=r["history"])


def plot(rows, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.tri as mtri
    fig = plt.figure(figsize=(15, 9.5), dpi=150)
    ax1 = fig.add_subplot(2, 2, 1); ax2 = fig.add_subplot(2, 2, 2)
    col = {"1": "#6B7280", "1b": "#9CA3AF", "2": "#C2410C", "3": "#0670AE", "4": "#16A34A"}
    design = cf.SF * cf.DESIGN[12.5][1]
    for r in rows:
        key = r["label"].split("_")[0].replace("case", "")
        h = r["history"][1:]
        ps_ = [q["psi_deg"] for q in h]
        name = r["label"]
        ax1.plot(ps_, [q["torque_Nm"] for q in h], color=col.get(key, "k"), lw=2,
                 ls="--" if key == "1b" else "-", label=f"{name}: {r['outcome']}")
        ax2.plot(ps_, [q["ratio_T_over_N"] for q in h], color=col.get(key, "k"), lw=2,
                 ls="--" if key == "1b" else "-", label=name)
    ax1.axhline(design, color="k", lw=1, ls=":")
    ax1.text(0.02, design * 1.05, f"design torque {design:.2f} N m (1.5 x opening, 25 mm cap)", fontsize=9)
    ax1.set_yscale("symlog", linthresh=0.01)
    ax1.set_xlabel("ring twist psi (deg)"); ax1.set_ylabel("torque on cap, 4 lobes (N m)")
    ax1.set_title("Torque vs twist (alpha 22.6 deg lobes, 25 mm cap)")
    ax1.legend(fontsize=8)
    ax2.axhline(math.tan(math.radians(ALPHA)), color="k", lw=1, ls=":")
    ax2.text(0.02, math.tan(math.radians(ALPHA)) + 0.01, "tan alpha 0.417 (needed to lock)", fontsize=9)
    ax2.axhline(MU_LOTION, color="#C2410C", lw=1, ls=":")
    ax2.text(0.02, MU_LOTION + 0.01, "mu 0.10", fontsize=9, color="#C2410C")
    ax2.set_ylim(0, 0.7)
    ax2.set_xlabel("ring twist psi (deg)"); ax2.set_ylabel("cap tangential / radial force")
    ax2.set_title("Grip ratio: smooth contact is capped at mu; teeth reach tan alpha")
    ax2.legend(fontsize=8)
    for k, r in enumerate([q for q in rows if q.get("grooved")][:1] + [q for q in rows if q["label"].startswith("case2")][:1]):
        if "_plot" not in r:
            continue
        msh, u, vm, ps, snap, theta0, depth, V = r["_plot"]
        ax = fig.add_subplot(2, 2, 3 + k)
        u.x.array[:] = snap["u"]; vm.x.array[:] = snap["vm"]
        Q1 = fem.functionspace(msh, ("Lagrange", 1))
        V1 = fem.functionspace(msh, ("Lagrange", 1, (2,)))
        vm1 = fem.Function(Q1); vm1.interpolate(vm)
        u1 = fem.Function(V1); u1.interpolate(u)
        xg = msh.geometry.x[:, :2]
        cells = msh.geometry.dofmap
        # map geometry nodes to P1 dofs (same coordinates for P1)
        xd = Q1.tabulate_dof_coordinates()[:, :2]
        idx = {tuple(np.round(q, 9)): i for i, q in enumerate(xd)}
        g2d = np.array([idx[tuple(np.round(q, 9))] for q in xg])
        uu = u1.x.array.reshape(-1, 2)[g2d]
        tri = mtri.Triangulation(xg[:, 0] + uu[:, 0], xg[:, 1] + uu[:, 1], cells[:, :3])
        C = ps["C"]
        tc = ax.tripcolor(tri, vm1.x.array[g2d], shading="gouraud", cmap="magma", vmin=0, vmax=cf.SY_PLA)
        ph = np.linspace(theta0 - 0.35, theta0 + 0.35, 2000)
        psi_s = math.radians(snap["psi_deg"])
        Rc = R0 - 0.5 * depth * (1 - np.cos(N_RIB * (ph + psi_s - theta0)))
        ax.fill(np.r_[Rc * np.cos(ph), 0], np.r_[Rc * np.sin(ph), 0], color="#D1D5DB", zorder=0)
        ax.plot(Rc * np.cos(ph), Rc * np.sin(ph), color="#0670AE", lw=1)
        ax.set_xlim(C[0] - 3.2, C[0] + 3.2); ax.set_ylim(C[1] - 2.2, C[1] + 2.2)
        ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"{r['label']} at psi {snap['psi_deg']:.3f} deg, torque {snap['torque_Nm']:.2f} N m\n"
                     "von Mises (MPa, clipped at PLA yield 40), true scale; grey = ribbed cap", fontsize=9)
        fig.colorbar(tc, ax=ax, fraction=0.04)
    fig.tight_layout()
    fig.savefig(path)


HKEYS = ["case", "psi_deg", "newton_its", "torque_Nm", "normal_total_N", "radial_total_N",
         "tangential_total_N", "ratio_T_over_N", "mobilized_friction", "vm_max", "vm_max_away", "balance_err_pct"]


def main():
    t0 = time.perf_counter()
    which = sys.argv[1:] or ["1", "1b", "2", "3", "4"]
    rows = []
    plan = {"1": lambda: run_smooth_reference(MU_LOTION, "case1_smooth_lobe_smooth_cap_mu0.10"),
            "1b": lambda: run_ribbed(MU_LOTION, 0.0, False, "case1b_same_this_model_mu0.10"),
            "2": lambda: run_ribbed(MU_LOTION, DEPTH, False, "case2_smooth_lobe_ribbed_cap_mu0.10"),
            "3": lambda: run_ribbed(MU_LOTION, DEPTH, True, "case3_grooved_lobe_ribbed_cap_mu0.10"),
            "4": lambda: run_ribbed(0.5, DEPTH, True, "case4_grooved_lobe_ribbed_cap_mu0.50")}
    for k in which:
        print(f"case {k}", flush=True)
        try:
            r = plan[k]()
        except Exception as e:  # report, keep going
            print(f"  FAILED: {e}", flush=True)
            rows.append(dict(label=f"case{k}", failed=str(e)))
            continue
        rows.append(r)
        print(f"  -> {r['outcome']} (prediction {r['wedge_prediction']}), max torque {r['max_torque_Nm']:.3f} "
              f"(design {r['design_torque_Nm']:.3f}), T/Nr {r['final_ratio_T_over_Nradial']:.3f}, "
              f"mob {r['final_mobilized']:.3f}, vm max {r['final_vm_max']:.1f}, yield at {r['torque_at_first_yield_Nm']}, "
              f"dofs {r['n_dofs']}, {r['runtime_s']:.0f} s, rejected {r['rejected_steps']}", flush=True)
    ok = [r for r in rows if "failed" not in r]
    tag = "" if not sys.argv[1:] else "_" + "_".join(which)
    with open(os.path.join(HERE, f"cam_fea_ribbed_history{tag}.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(HKEYS)
        for r in ok:
            for h in r["history"]:
                w.writerow([h.get("case", r["label"])] + [f"{h.get(k, float('nan')):.6g}" if isinstance(h.get(k), float)
                                                          else h.get(k) for k in HKEYS[1:]])
    out = dict(model=__doc__.split("Run")[0].strip(),
               params=dict(alpha_deg=ALPHA, lobe_band_mm=S["band_mm"], lobe_h_mm=cf.W, n_lobes=cf.N_LOBES,
                           cap_crest_d_mm=2 * R0, rib_depth_mm=DEPTH, n_ribs=N_RIB,
                           rib_pitch_mm=2 * math.pi * R0 / N_RIB, flank_beta_deg=beta_deg(), groove_clear_mm=CLEAR,
                           h_tooth_mm=H_T, kn=cf.KN, eps=cf.EPS, yield_MPa=cf.SY_PLA,
                           design_torque_Nm=cf.SF * cf.DESIGN[12.5][1], rib_geometry="assumed, not measured"),
               cases=[{k: v for k, v in r.items() if k not in ("_plot", "history")} for r in rows])
    json.dump(out, open(os.path.join(HERE, f"cam_fea_ribbed_results{tag}.json"), "w"), indent=1, default=float)
    if any("_plot" in r for r in ok):
        plot(ok, os.path.join(FIG, f"cam_ribbed_fea{tag}.png"))
    print(f"done {time.perf_counter() - t0:.0f} s")


if __name__ == "__main__":
    main()
