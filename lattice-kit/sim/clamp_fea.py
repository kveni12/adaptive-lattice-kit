"""FEA tier 2: strap + lattice liner on a rigid cap, frictional contact, rotated to slip (DOLFINx).

Checks the hand capstan model in clamp_calcs.py (T1/T2 = exp(mu*phi), tau = (T1 - T2) * r).

Model (top view, 2D plane stress, out-of-plane thickness W = strap width 15 mm; mm, N, MPa)
  - Rigid cap: circle of radius R at the origin, analytic (not meshed). Normal contact is a
    penalty on the inner liner face, p = kn * <-u_r>; friction is regularized Coulomb on the
    slip s = u_theta - beta * R relative to the cap:  t_t = -mu * p * s / sqrt(s^2 + eps^2).
    Kinematics are linearized (gap and slip use the reference r/theta directions), which is
    consistent with the small-strain material model and exact for an infinitesimal rotation.
  - Liner: full ring R..R+3, homogenized lattice, orthotropic in the polar frame, nu = 0:
    E_theta, G_r_theta from unitcell_sweep.csv (default cell n_theta 12, n_z 2, t 0.8; the sweep
    gives G_theta_z, used here for G_r_theta: assumption), E_r = rel_density * E_TPU (struts run
    straight through the wall).
  - Strap: linear-elastic TPU (E 26 MPa, nu 0.45), 2.5 mm thick, wrapped over phi(R) from the
    clamp_calcs WRAP table, plus two straight tangent tails. The strap is meshed together with
    the liner (shared nodes = tied, no strap-liner slip).
  - Loading (displacement control, chosen because it runs THROUGH slip instead of dying at it):
    the tight-end tail face is clamped (the handle), the slack-end tail carries a dead tension
    T2, and the rigid cap is rotated by a prescribed angle beta (opposite to the opening sense,
    which is the same relative motion as turning the handle on a held cap). The tight-end
    reaction T1 and the cap friction torque grow with |beta| until the whole liner slides: the
    plateau of the cap torque is the slip torque.
  - T2 for each case is the slack-side tension clamp_calcs implies at SF = 1 for the reference
    container (C01 0.30 N*m on the 15 mm cap, C11 1.10 N*m on the 35 mm cap), so the capstan
    model predicts slip exactly at that container's opening torque.

Run:  ../../../fenicsx-sim/env/bin/python sim/clamp_fea.py        (about a minute)
Writes sim/clamp_fea_results.json, figures/clamp_fea_pressure.png, figures/clamp_fea_deformed.png
"""
import csv
import json
import math
import os
import time

import gmsh
import numpy as np
import ufl
from mpi4py import MPI
from petsc4py import PETSc
from dolfinx import fem, io, mesh as dmesh
from dolfinx.fem.petsc import NonlinearProblem
from dolfinx.nls.petsc import NewtonSolver

import clamp_calcs as cc

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "..", "figures")

W = cc.STRAP_W           # 15 mm, plane-stress thickness
TS = cc.STRAP_T          # 2.5 mm strap thickness
LW = cc.LINER            # 3 mm liner wall
L_TAIL = 12.0            # straight strap tail length beyond each tangent point, mm
E_S, NU_S = cc.TPU["E_small_strain_mpa"], cc.TPU["nu_small_strain"]

# homogenized liner (default cell) from the tier-1 sweep
with open(os.path.join(HERE, "unitcell_sweep.csv"), newline="") as f:
    _cell = next(r for r in csv.DictReader(f)
                 if (int(r["n_theta"]), int(r["n_z"]), float(r["t_mm"])) == (12, 2, 0.8))
E_TH = float(_cell["E_theta_mpa"])
G_RT = float(_cell["G_tz_mpa"])
E_R = float(_cell["rel_density"]) * E_S
PEAK_PER_HOOP = float(_cell["peak_strain_per_hoop_strain"])
PEAK_PER_SHEAR = float(_cell["peak_strain_per_shear_strain"])

KN = 500.0               # contact penalty, N/mm^3 (liner radial stiffness E_r/LW ~ 3)
EPS_REG = 1e-2           # friction regularization, mm of slip (< 1% of the slip at T1)
FIT = 1e-3               # liner "fitted" on the cap with 1 um interference so contact is active
                         # from the first iterate (adds < 1 kPa where the liner lifts off)

REF = {7.5: ("C01", 0.30), 17.5: ("C11", 1.10)}   # reference container per cap


def build_mesh(R, phi, h):
    """Liner ring + wrapped strap with tangent tails; returns mesh, cell tags, geometry dict."""
    ri, ro = R + LW, R + LW + TS
    ta, tb = math.pi - phi / 2, math.pi + phi / 2      # wrap arc centred on -X (handle on +X)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("clamp")
    occ = gmsh.model.occ
    liner = occ.cut([(2, occ.addDisk(0, 0, 0, ri, ri))], [(2, occ.addDisk(0, 0, 0, R, R))])[0]
    ann = occ.cut([(2, occ.addDisk(0, 0, 0, ro, ro))], [(2, occ.addDisk(0, 0, 0, ri, ri))])[0]
    n = 90
    rw = 2 * ro / math.cos(phi / n)
    pts = [occ.addPoint(0, 0, 0)] + [occ.addPoint(rw * math.cos(ta + phi * k / n),
                                                  rw * math.sin(ta + phi * k / n), 0)
                                     for k in range(n + 1)]
    lines = [occ.addLine(pts[k], pts[(k + 1) % len(pts)]) for k in range(len(pts))]
    wedge = occ.addPlaneSurface([occ.addCurveLoop(lines)])
    arc = occ.intersect(ann, [(2, wedge)])[0]

    def tail(th, sgn):
        er = np.array([math.cos(th), math.sin(th)])
        et = sgn * np.array([-math.sin(th), math.cos(th)])
        c = [ri * er, ro * er, ro * er + L_TAIL * et, ri * er + L_TAIL * et]
        p = [occ.addPoint(x, y, 0) for x, y in c]
        l = [occ.addLine(p[k], p[(k + 1) % 4]) for k in range(4)]
        return (2, occ.addPlaneSurface([occ.addCurveLoop(l)])), et

    t_tight, et_b = tail(tb, +1)
    t_slack, et_a = tail(ta, -1)
    strap = occ.fuse(arc, [t_tight, t_slack])[0]
    occ.fragment(liner, strap)
    occ.synchronize()
    lin, stp = [], []
    for d, s in gmsh.model.getEntities(2):
        cx, cy, _ = occ.getCenterOfMass(d, s)
        (lin if math.hypot(cx, cy) < 1e-3 * R else stp).append(s)
    gmsh.model.addPhysicalGroup(2, lin, 1)
    gmsh.model.addPhysicalGroup(2, stp, 2)
    gmsh.option.setNumber("Mesh.MeshSizeMax", h)
    gmsh.option.setNumber("Mesh.MeshSizeMin", h / 2)
    gmsh.model.mesh.generate(2)
    msh, ct, _ = io.gmshio.model_to_mesh(gmsh.model, MPI.COMM_SELF, 0, gdim=2)
    gmsh.finalize()
    geo = dict(R=R, phi=phi, ta=ta, tb=tb, et_tight=et_b, et_slack=et_a,
               er_tight=np.array([math.cos(tb), math.sin(tb)]),
               er_slack=np.array([math.cos(ta), math.sin(ta)]))
    return msh, ct, geo


def facets(msh, geo):
    R = geo["R"]
    fdim = msh.topology.dim - 1
    tol = 1e-6 * R

    def on_end(et, er):
        def m(x):
            a = et[0] * x[0] + et[1] * x[1]
            b = er[0] * x[0] + er[1] * x[1]
            return (a > L_TAIL - 1e-6) & (b > R + LW - 1e-6) & (b < R + LW + TS + 1e-6)
        return m

    inner = dmesh.locate_entities_boundary(msh, fdim, lambda x: np.abs(np.hypot(x[0], x[1]) - R) < 1e-4)
    tight = dmesh.locate_entities_boundary(msh, fdim, on_end(geo["et_tight"], geo["er_tight"]))
    slack = dmesh.locate_entities_boundary(msh, fdim, on_end(geo["et_slack"], geo["er_slack"]))
    assert len(inner) and len(tight) and len(slack), (len(inner), len(tight), len(slack))
    idx = np.concatenate([inner, tight, slack])
    val = np.concatenate([np.full(len(inner), 10), np.full(len(tight), 11), np.full(len(slack), 12)])
    o = np.argsort(idx)
    return dmesh.meshtags(msh, fdim, idx[o].astype(np.int32), val[o].astype(np.int32)), tight


def run_case(R, mu, h=0.5, n_beta=20, verbose=True):
    D = 2 * R
    phi = cc.wrap(D)
    cid, tau_ref = REF[R]
    k = math.exp(mu * phi)
    r_cc = (R + LW) / 1000                                # clamp_calcs lever (m)
    T1_cc = tau_ref / r_cc * k / (k - 1)                  # SF = 1
    T2 = T1_cc / k

    msh, ct, geo = build_mesh(R, phi, h)
    ft, tight_facets = facets(msh, geo)
    V = fem.functionspace(msh, ("Lagrange", 2, (2,)))
    u, v, du = fem.Function(V), ufl.TestFunction(V), ufl.TrialFunction(V)
    x = ufl.SpatialCoordinate(msh)
    r = ufl.sqrt(x[0] ** 2 + x[1] ** 2)
    er = ufl.as_vector([x[0] / r, x[1] / r])
    et = ufl.as_vector([-x[1] / r, x[0] / r])
    eps = lambda w: ufl.sym(ufl.grad(w))

    def sig_liner(w):
        e = eps(w)
        err, ett, ert = ufl.dot(er, e * er), ufl.dot(et, e * et), ufl.dot(er, e * et)
        return (E_R * err * ufl.outer(er, er) + E_TH * ett * ufl.outer(et, et)
                + 2 * G_RT * ert * (ufl.outer(er, et) + ufl.outer(et, er)))

    mu_s = E_S / (2 * (1 + NU_S))
    lam_s = 2 * mu_s * NU_S / (1 - NU_S)
    sig_strap = lambda w: 2 * mu_s * eps(w) + lam_s * ufl.tr(eps(w)) * ufl.Identity(2)

    dx = ufl.Measure("dx", domain=msh, subdomain_data=ct)
    ds = ufl.Measure("ds", domain=msh, subdomain_data=ft)
    beta = fem.Constant(msh, PETSc.ScalarType(0.0))
    T2c = fem.Constant(msh, PETSc.ScalarType(0.0))
    mu_c = fem.Constant(msh, PETSc.ScalarType(mu))
    ur, ut = ufl.dot(u, er), ufl.dot(u, et)
    p_n = ufl.conditional(ufl.lt(ur, FIT), KN * (FIT - ur), 0.0)
    s = ut - beta * R
    t_t = -mu_c * p_n * s / ufl.sqrt(s ** 2 + EPS_REG ** 2)
    trac2 = T2c / (W * TS) * ufl.as_vector(geo["et_slack"])    # et_slack points out along the slack tail
    F = (ufl.inner(sig_liner(u), eps(v)) * dx(1) + ufl.inner(sig_strap(u), eps(v)) * dx(2)
         - ufl.dot(p_n * er + t_t * et, v) * ds(10) - ufl.dot(trac2, v) * ds(12))
    clamp_dofs = fem.locate_dofs_topological(V, 1, tight_facets)
    bc = fem.dirichletbc(np.zeros(2), clamp_dofs, V)
    problem = NonlinearProblem(F, u, bcs=[bc], J=ufl.derivative(F, u, du))
    solver = NewtonSolver(MPI.COMM_SELF, problem)
    solver.convergence_criterion = "residual"
    solver.rtol, solver.atol, solver.max_it = 1e-9, 1e-9, 60
    solver.error_on_nonconvergence = False
    ksp = solver.krylov_solver
    ksp.setType("preonly"); ksp.getPC().setType("lu"); ksp.getPC().setFactorSolverType("mumps")

    # reaction "probe" functions on the clamped dofs: tangent direction and rigid rotation
    Xd = V.tabulate_dof_coordinates()[:, :2]
    w_f, w_m = fem.Function(V), fem.Function(V)
    w_f.x.array.reshape(-1, 2)[clamp_dofs] = geo["et_tight"]
    w_m.x.array.reshape(-1, 2)[clamp_dofs] = np.c_[-Xd[clamp_dofs, 1], Xd[clamp_dofs, 0]]
    F_wf, F_wm = fem.form(ufl.replace(F, {v: w_f})), fem.form(ufl.replace(F, {v: w_m}))
    M_cap_f = fem.form(-W * R * t_t * ds(10))                 # friction torque on the cap
    M_cap_cap_f = fem.form(W * mu_c * p_n * R * ds(10))        # Coulomb capacity int mu p R^2 dth
    M_T2_f = fem.form(W * (x[0] * trac2[1] - x[1] * trac2[0]) * ds(12))
    N_f = fem.form(W * p_n * ds(10))
    sc = lambda f: fem.assemble_scalar(f)

    # slip estimate to size the rotation steps: strap stretch + liner shear at T1
    d_est = T1_cc * phi * (R + LW + TS / 2) / (E_S * W * TS) + mu * T1_cc / (R * W) * LW / G_RT
    beta_max = 3.0 * d_est / R

    def newton(update):
        u0 = u.x.array.copy()
        update()
        n, ok = solver.solve(u)
        if not ok:
            u.x.array[:] = u0
        return n, ok

    hist = []
    n, ok = newton(lambda: None)                               # 0) settle the fit
    if not ok:
        raise RuntimeError("fit step failed")
    T, dT = 0.0, T2 / 4                                        # 1) pull the slack end to T2
    while T < T2 - 1e-12:
        T_try = min(T + dT, T2)
        T2c.value = T_try
        n, ok = newton(lambda: None)
        if ok:
            T = T_try
        else:
            T2c.value = T
            dT /= 2
            if dT < T2 / 256:
                raise RuntimeError("pretension step failed")
    b, db, fails = 0.0, beta_max / n_beta, 0
    db0 = db
    while b < beta_max - 1e-12 and fails < 8:                  # 2) rotate the cap
        b_try = min(b + db, beta_max)
        beta.value = -b_try
        n, ok = newton(lambda: None)
        if not ok:
            beta.value = -b
            db /= 2; fails += 1
            continue
        b = b_try
        db, fails = min(2 * db, db0), 0
        M_cap = sc(M_cap_f)
        T1 = W * sc(F_wf)
        M_handle = W * sc(F_wm) + sc(M_T2_f)                   # net moment of strap-end loads
        hist.append(dict(beta_rad=b, newton_its=n, T1_N=T1, T2_N=T2, M_cap_Nmm=M_cap,
                         M_handle_Nmm=M_handle, M_capacity_Nmm=sc(M_cap_cap_f),
                         normal_force_N=sc(N_f),
                         moment_err_pct=100 * abs(M_handle - M_cap) / max(abs(M_cap), 1e-12)))
        if verbose:
            hh = hist[-1]
            print(f"   beta {math.degrees(b):6.2f} deg  its {n:2}  T1 {T1:7.2f} N  M_cap {M_cap:7.1f} N*mm"
                  f"  capacity {hh['M_capacity_Nmm']:7.1f}  bal err {hh['moment_err_pct']:.2e}%", flush=True)

    # slip: cap torque plateau (increment per step < 1% of the mean increment so far)
    Ms = np.array([hh["M_cap_Nmm"] for hh in hist])
    dM = np.diff(Ms)
    plateau = bool(len(dM) > 3 and dM[-1] < 0.01 * Ms[-1] / len(Ms))
    i_slip = int(np.argmax(dM < 0.01 * Ms[-1] / len(Ms)) + 1) if plateau else len(Ms) - 1
    last = hist[-1]

    # fields at the final (slipping) state
    pts = V.tabulate_dof_coordinates()[:, :2]
    idx_in = fem.locate_dofs_topological(V, 1, ft.find(10))
    uin = u.x.array.reshape(-1, 2)[idx_in]
    xin = pts[idx_in]
    th = np.mod(np.arctan2(xin[:, 1], xin[:, 0]), 2 * np.pi)
    urv = (uin * xin).sum(1) / np.hypot(xin[:, 0], xin[:, 1])
    utv = (uin[:, 1] * xin[:, 0] - uin[:, 0] * xin[:, 1]) / np.hypot(xin[:, 0], xin[:, 1])
    pv = KN * np.maximum(FIT - urv, 0)
    o = np.argsort(th)
    th, pv, utv = th[o], pv[o], utv[o]

    Q = fem.functionspace(msh, ("DG", 1))
    def peak(expr, tag):
        """max and 99th percentile of |expr| over the DG1 dofs of one material (the max sits at
        the strap/liner separation corners, a stress singularity, so the p99 is also kept)."""
        q = fem.Function(Q)
        q.interpolate(fem.Expression(expr, Q.element.interpolation_points()))
        cells = ct.find(tag)
        a = np.abs(q.x.array[np.unique(Q.dofmap.list[cells].ravel())])
        return float(a.max()), float(np.percentile(a, 99))
    e = eps(u)
    c_, d_ = (e[0, 0] + e[1, 1]) / 2, ufl.sqrt(((e[0, 0] - e[1, 1]) / 2) ** 2 + e[0, 1] ** 2)
    e1, e2 = c_ + d_, c_ - d_
    eps_strap, eps_strap99 = peak(e1, 2)
    eps_liner, eps_liner99 = peak(ufl.max_value(abs(e1), abs(e2)), 1)
    e_tt, e_tt99 = peak(ufl.dot(et, e * et), 1)
    g_rt, g_rt99 = peak(2 * ufl.dot(er, e * et), 1)
    strut = max(PEAK_PER_HOOP * e_tt99, PEAK_PER_SHEAR * g_rt99)

    r_s = R + LW + TS / 2
    ratio = last["T1_N"] / T2
    k_thick = math.exp(mu * phi * R / (R + LW + TS / 2))   # friction at R, tension at r_s
    res = dict(
        R_mm=R, cap_d_mm=D, mu=mu, wrap_deg=math.degrees(phi), container=cid, tau_ref_Nm=tau_ref,
        h_mm=h, n_cells=msh.topology.index_map(2).size_local, n_dofs=V.dofmap.index_map.size_local * 2,
        T2_N=T2, T1_capstan_N=T1_cc, slipped=plateau, slip_step=i_slip + 1, n_steps=len(hist),
        beta_slip_deg=math.degrees(hist[i_slip]["beta_rad"]),
        T1_fea_N=last["T1_N"], T1_over_T2_fea=ratio, exp_mu_phi=k,
        exp_mu_phi_thick=k_thick, mu_eff_fea=math.log(ratio) / phi if ratio > 0 else float("nan"),
        tau_slip_fea_Nm=last["M_cap_Nmm"] / 1000,
        tau_capstan_cc_Nm=tau_ref,                                  # (T1-T2)(R+3), clamp_calcs
        tau_capstan_R_Nm=T2 * (k - 1) * R / 1000,                   # (T1-T2) R, as in the brief
        tau_capstan_rs_Nm=T2 * (k - 1) * r_s / 1000,               # tension acts at the strap centreline
        tau_capstan_thick_Nm=T2 * (k_thick - 1) * r_s / 1000,
        friction_capacity_Nm=last["M_capacity_Nmm"] / 1000,
        p_peak_fea_kPa=1e3 * pv.max(), p_peak_capstan_kPa=1e3 * T1_cc / (R * W),
        p_peak_capstan_fea_T1_kPa=1e3 * last["T1_N"] / (R * W),
        eps_strap_peak=eps_strap, eps_strap_p99=eps_strap99, eps_strap_capstan=T1_cc / (W * TS) / E_S,
        eps_liner_peak_homog=eps_liner, eps_liner_p99_homog=eps_liner99, eps_liner_hoop_peak=e_tt,
        eps_liner_hoop_p99=e_tt99, gamma_liner_rt_peak=g_rt, gamma_liner_rt_p99=g_rt99,
        eps_strut_est=strut,
        moment_err_pct_max=max(hh["moment_err_pct"] for hh in hist),
        history=hist,
        p_theta=dict(theta_deg=np.degrees(th).tolist(), p_kPa=(1e3 * pv).tolist(),
                     u_t_mm=utv.tolist()),
        geo=dict(ta_deg=math.degrees(geo["ta"]), tb_deg=math.degrees(geo["tb"])),
    )
    res["_plot"] = (msh, u, ct)
    return res


def fmt_table(rows):
    hdr = (f"{'cap':>4} {'mu':>4} {'wrap':>5} {'T2':>6} {'T1fea':>6} {'T1/T2':>6} {'e^mphi':>6} "
           f"{'tauFEA':>7} {'tauCC':>6} {'tauRs':>6} {'tauThk':>6} {'pFEA':>6} {'pCap':>6} "
           f"{'eStrap':>6} {'eLin':>6} {'eStrut':>6} {'slip':>4} {'bal%':>8}")
    out = [hdr]
    for r in rows:
        out.append(f"{r['cap_d_mm']:4.0f} {r['mu']:4.1f} {r['wrap_deg']:5.1f} {r['T2_N']:6.2f} "
                   f"{r['T1_fea_N']:6.1f} {r['T1_over_T2_fea']:6.2f} {r['exp_mu_phi']:6.2f} "
                   f"{r['tau_slip_fea_Nm']:7.3f} {r['tau_capstan_cc_Nm']:6.3f} {r['tau_capstan_rs_Nm']:6.3f} "
                   f"{r['tau_capstan_thick_Nm']:6.3f} {r['p_peak_fea_kPa']:6.0f} {r['p_peak_capstan_kPa']:6.0f} "
                   f"{100 * r['eps_strap_peak']:5.1f}% {100 * r['eps_liner_p99_homog']:5.1f}% "
                   f"{100 * r['eps_strut_est']:5.1f}% {'yes' if r['slipped'] else 'NO':>4} "
                   f"{r['moment_err_pct_max']:8.1e}")
    return "\n".join(out)


def plots(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.tri as mtri

    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), sharey=False)
    for ax, R in zip(axs, [7.5, 17.5]):
        for r, c in zip([q for q in rows if q["R_mm"] == R and q["h_mm"] == 0.5], ["C0", "C3"]):
            th = np.array(r["p_theta"]["theta_deg"]); p = np.array(r["p_theta"]["p_kPa"])
            ta = r["geo"]["ta_deg"]
            a = th - ta
            ax.plot(a, p, ".", ms=2.5, color=c, label=f"FEA mu={r['mu']}")
            aa = np.linspace(0, r["wrap_deg"], 200)
            T2 = r["T2_N"]
            ax.plot(aa, 1e3 * T2 * np.exp(r["mu"] * np.radians(aa)) / (R * W), "-", color=c, lw=1.2,
                    label=f"capstan T2 e^(mu th)/(R w), mu={r['mu']}")
            ax.plot(aa, 1e3 * T2 * np.exp(r["mu"] * np.radians(aa) * R / (R + LW + TS / 2)) / (R * W), "--",
                    color=c, lw=1.0, label=f"thick-liner capstan, mu={r['mu']}")
        ax.set_xlim(-30, 300)
        ax.axvline(0, color="k", lw=0.5); ax.axvline(cc.math.degrees(cc.wrap(2 * R)), color="k", lw=0.5)
        ax.set_xlabel("angle from slack-end tangent point (deg)")
        ax.set_ylabel("cap contact pressure at slip (kPa)")
        ax.set_title(f"{2 * R:.0f} mm cap (wrap {math.degrees(cc.wrap(2 * R)):.0f} deg)")
        ax.legend(fontsize=7, frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "clamp_fea_pressure.png"), dpi=160)
    plt.close(fig)

    fig, axs = plt.subplots(1, 2, figsize=(11, 5.2))
    for ax, R in zip(axs, [7.5, 17.5]):
        r = next(q for q in rows if q["R_mm"] == R and q["mu"] == 0.5 and q["h_mm"] == 0.5)
        msh, u, ct = r["_plot"]
        V1 = fem.functionspace(msh, ("Lagrange", 1, (2,)))
        u1 = fem.Function(V1); u1.interpolate(u)
        X = V1.tabulate_dof_coordinates()[:, :2]
        cells = V1.dofmap.list
        Ug = u1.x.array.reshape(-1, 2)
        Xd = X + Ug
        tri = mtri.Triangulation(Xd[:, 0], Xd[:, 1], cells)
        mag = np.hypot(Ug[:, 0], Ug[:, 1])
        tp = ax.tripcolor(tri, mag, shading="gouraud", cmap="viridis")
        ax.triplot(mtri.Triangulation(X[:, 0], X[:, 1], cells), lw=0.15, color="w", alpha=0.25)
        ax.add_patch(plt.Circle((0, 0), R, fill=False, color="r", lw=1.2, ls="--"))
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(f"{2 * R:.0f} mm cap, mu 0.5, end of run (sliding), true scale\n"
                     f"cap turned {math.degrees(r['history'][-1]['beta_rad']):.0f} deg CW; tight tail "
                     f"clamped (lower right), T2 on upper tail", fontsize=9)
        fig.colorbar(tp, ax=ax, shrink=0.7, label="|u| (mm)")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "clamp_fea_deformed.png"), dpi=160)
    plt.close(fig)


def main():
    t0 = time.perf_counter()
    print(f"liner (n_theta 12, n_z 2, t 0.8): E_theta {E_TH:.3f}  E_r {E_R:.2f}  G_rtheta {G_RT:.3f} MPa; "
          f"strap TPU E {E_S:g} MPa; kn {KN} N/mm^3, eps_reg {EPS_REG} mm")
    rows = []
    for R in [7.5, 17.5]:
        for mu in [0.5, 0.2]:
            print(f"case cap {2 * R:.0f} mm, mu {mu}:")
            rows.append(run_case(R, mu))
    print("mesh refinement: cap 15 mm, mu 0.5, h 0.25")
    fine = run_case(7.5, 0.5, h=0.25)
    rows.append(fine)
    coarse = rows[0]
    conv = {k: 100 * (coarse[k] / fine[k] - 1) for k in
            ["tau_slip_fea_Nm", "T1_fea_N", "p_peak_fea_kPa", "eps_strap_peak", "eps_strap_p99",
              "eps_liner_peak_homog", "eps_liner_p99_homog"]}

    plots(rows)
    print("\n" + fmt_table(rows))
    print("\ncap mm; T N; tau N*m; p kPa (peak cap pressure at slip); eStrap = peak max-principal strain "
          "in the strap; eLin = 99th-pct |principal| homogenized liner strain (max in JSON); eStrut = local strut estimate via tier-1 factors.\n"
          "tauCC = capstan (T1-T2)(R+3) at SF 1 (= reference container torque, clamp_calcs lever);"
          " tauRs = same with the strap-centreline lever R+4.25 (the FEA's lever);\n"
          "tauThk = thick-liner capstan e^(mu phi R/(R+4.25)), lever R+4.25. bal% = max |M_handle - M_cap| / M_cap.")
    print("mesh change h 0.5 vs 0.25 (%): " + ", ".join(f"{k} {v:+.2f}" for k, v in conv.items()))
    out = {"model": __doc__.split("Run:")[0].strip(),
           "params": dict(E_theta=E_TH, E_r=E_R, G_rtheta=G_RT, E_strap=E_S, nu_strap=NU_S, kn=KN,
                          eps_reg=EPS_REG, L_tail=L_TAIL, W=W, strap_t=TS, liner=LW),
           "mesh_refinement_pct_coarse_vs_fine": conv,
           "cases": [{k: v for k, v in r.items() if k != "_plot"} for r in rows]}
    json.dump(out, open(os.path.join(HERE, "clamp_fea_results.json"), "w"), indent=1)
    print(f"wrote sim/clamp_fea_results.json, figures/clamp_fea_pressure.png, "
          f"figures/clamp_fea_deformed.png ({time.perf_counter() - t0:.0f} s)")


if __name__ == "__main__":
    main()
