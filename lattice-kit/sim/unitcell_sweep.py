"""FEA tier 1: effective hoop and shear stiffness of the sleeve-wall lattice (DOLFINx, plane stress).

The sleeve wall is unrolled into a flat band (hoop x circumference C, axial y height H) and cut
into a rhombic lattice: struts of width t along +/-theta between vertices on a grid of
n_theta x n_z cells. Hoop stretch bends the struts (compliant); theta-z shear stretches them
(stiff), which is the anisotropy the proposal asks for.

No periodic-BC package (dolfinx_mpc) is installed, so each run is a full-band "test":
  hoop  : solid grip tabs at both hoop ends, pull one by delta; top/bottom edges free (as on the sleeve)
  shear : solid plates on top and bottom, slide the top plate by delta; hoop ends free
Stiffness from strain energy (displacement control, one moving grip): F = 2U / delta.

Units mm, N, MPa. Linear elastic (ranking only; tier 2 is hyperelastic).
Run with the fenicsx env:
  ../../../fenicsx-sim/env/bin/python sim/unitcell_sweep.py            # 60-case sweep
  ../../../fenicsx-sim/env/bin/python sim/unitcell_sweep.py --converge # mesh study on one case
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
from dolfinx import fem, io
from dolfinx.fem.petsc import LinearProblem

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
FIG = os.path.join(HERE, "..", "figures")

TPU = json.load(open(os.path.join(DATA, "tpu_params.json")))
E_S, NU = TPU["E_small_strain_mpa"], TPU["nu_small_strain"]

BORE = 14.0                 # rest inner diameter, mm
WALL = 3.0                  # radial wall depth (plane-stress thickness), mm
H = 15.0                    # sleeve height, mm
C = math.pi * (BORE + WALL)  # circumference at mid-wall, mm
GRIP = 2.0                  # grip tab / plate size, mm
DELTA = 0.01                # applied grip displacement, mm (linear: value only sets scale)


def build_mesh(n_theta, n_z, t, test, h_size):
    """Rhombic lattice band + grips for `test` ('hoop' or 'shear'); returns dolfinx mesh."""
    w, hz = C / n_theta, H / n_z
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("band")
    occ = gmsh.model.occ
    verts = [(i * w, j * hz) for i in range(n_theta + 1) for j in range(n_z + 1)]
    verts += [((i + 0.5) * w, (j + 0.5) * hz) for i in range(n_theta) for j in range(n_z)]
    parts = []
    for i in range(n_theta):
        for j in range(n_z):
            cx, cy = (i + 0.5) * w, (j + 0.5) * hz
            for (x0, y0) in [(i * w, j * hz), (i * w, (j + 1) * hz),
                             ((i + 1) * w, j * hz), ((i + 1) * w, (j + 1) * hz)]:
                L = math.hypot(cx - x0, cy - y0)
                r = occ.addRectangle(0, -t / 2, 0, L, t)
                occ.rotate([(2, r)], 0, 0, 0, 0, 0, 1, math.atan2(cy - y0, cx - x0))
                occ.translate([(2, r)], x0, y0, 0)
                parts.append((2, r))
    parts += [(2, occ.addDisk(x, y, 0, t / 2, t / 2)) for x, y in verts]
    lattice, _ = occ.fuse(parts[:1], parts[1:])
    box = occ.addRectangle(0, 0, 0, C, H)
    lattice, _ = occ.intersect(lattice, [(2, box)])
    if test == "hoop":
        grips = [occ.addRectangle(-GRIP, 0, 0, GRIP, H), occ.addRectangle(C, 0, 0, GRIP, H)]
    else:
        grips = [occ.addRectangle(0, -GRIP, 0, C, GRIP), occ.addRectangle(0, H, 0, C, GRIP)]
    body, _ = occ.fuse(lattice, [(2, g) for g in grips])
    occ.synchronize()
    gmsh.model.addPhysicalGroup(2, [s[1] for s in body], 1)
    gmsh.option.setNumber("Mesh.MeshSizeMax", h_size)
    gmsh.option.setNumber("Mesh.MeshSizeMin", h_size / 3)
    gmsh.option.setNumber("Mesh.ElementOrder", 1)
    gmsh.model.mesh.generate(2)
    msh, _, _ = io.gmshio.model_to_mesh(gmsh.model, MPI.COMM_SELF, 0, gdim=2)
    gmsh.finalize()
    return msh


def solve(msh, test):
    """Returns (stiffness N/mm per mm of wall depth, peak strain / applied strain, solid area)."""
    V = fem.functionspace(msh, ("Lagrange", 2, (2,)))
    mu = E_S / (2 * (1 + NU))
    lmbda = 2 * mu * NU / (1 - NU)          # plane stress
    eps = lambda w: ufl.sym(ufl.grad(w))
    sigma = lambda w: 2 * mu * eps(w) + lmbda * ufl.tr(eps(w)) * ufl.Identity(2)

    if test == "hoop":
        fixed = lambda x: x[0] < -GRIP + 1e-6
        moving = lambda x: x[0] > C + GRIP - 1e-6
        move, applied = np.array([DELTA, 0.0]), DELTA / C
    else:
        fixed = lambda x: x[1] < -GRIP + 1e-6
        moving = lambda x: x[1] > H + GRIP - 1e-6
        move, applied = np.array([DELTA, 0.0]), DELTA / H
    bcs = [fem.dirichletbc(np.zeros(2), fem.locate_dofs_geometrical(V, fixed), V),
           fem.dirichletbc(move, fem.locate_dofs_geometrical(V, moving), V)]

    u, v = ufl.TrialFunction(V), ufl.TestFunction(V)
    f0 = fem.Constant(msh, np.zeros(2))
    problem = LinearProblem(ufl.inner(sigma(u), eps(v)) * ufl.dx, ufl.dot(f0, v) * ufl.dx, bcs=bcs,
                            petsc_options={"ksp_type": "preonly", "pc_type": "lu",
                                           "pc_factor_mat_solver_type": "mumps"})
    uh = problem.solve()
    U = fem.assemble_scalar(fem.form(0.5 * ufl.inner(sigma(uh), eps(uh)) * ufl.dx))
    k = 2 * U / DELTA**2                    # N/mm per mm of depth

    # peak max-principal strain inside the lattice (grips excluded), per unit applied strain
    e = eps(uh)
    e1 = (e[0, 0] + e[1, 1]) / 2 + ufl.sqrt(((e[0, 0] - e[1, 1]) / 2) ** 2 + e[0, 1] ** 2)
    Q = fem.functionspace(msh, ("DG", 0))
    e1h = fem.Function(Q)
    e1h.interpolate(fem.Expression(e1, Q.element.interpolation_points()))
    mid = Q.tabulate_dof_coordinates()
    inside = (mid[:, 0] > 0.05) & (mid[:, 0] < C - 0.05) & (mid[:, 1] > 0.05) & (mid[:, 1] < H - 0.05)
    peak = float(e1h.x.array[inside].max()) / applied
    area = fem.assemble_scalar(fem.form(1.0 * ufl.dx(domain=msh)))
    return k, peak, area


def run_case(n_theta, n_z, t, mesh_div=3):
    h_size = t / mesh_div
    k_h, peak_h, area_h = solve(build_mesh(n_theta, n_z, t, "hoop", h_size), "hoop")
    k_s, peak_s, _ = solve(build_mesh(n_theta, n_z, t, "shear", h_size), "shear")
    E_theta = k_h * C / H                   # effective hoop modulus of the band, MPa
    G_tz = k_s * H / C                      # effective theta-z shear modulus, MPa
    rel_density = (area_h - 2 * GRIP * H) / (C * H)
    # thin-ring grip estimate on the smallest cap (15 mm): p = E_theta * WALL * eps / R
    eps15 = 15.0 / BORE - 1
    p15_kpa = 1e3 * E_theta * WALL * eps15 / 7.5
    return {
        "n_theta": n_theta, "n_z": n_z, "t_mm": t,
        "theta_deg": round(math.degrees(math.atan2(H / n_z / 2, C / n_theta / 2)), 1),
        "rel_density": round(rel_density, 3),
        "E_theta_mpa": E_theta, "G_tz_mpa": G_tz, "G_over_E": G_tz / E_theta,
        "E_theta_rel": E_theta / E_S, "G_tz_rel": G_tz / E_S,
        "p_grip_15mm_kpa": p15_kpa,
        "peak_strain_per_hoop_strain": peak_h, "peak_strain_per_shear_strain": peak_s,
    }


def converge():
    out = []
    for div in [2, 3, 4, 6]:
        t0 = time.perf_counter()
        r = run_case(12, 2, 0.8, mesh_div=div)
        r["mesh_div"], r["seconds"] = div, round(time.perf_counter() - t0, 1)
        out.append(r)
        print(f"div {div}: E_theta {r['E_theta_mpa']:.4f}  G_tz {r['G_tz_mpa']:.4f}  "
              f"peak/hoop {r['peak_strain_per_hoop_strain']:.1f}  ({r['seconds']} s)")
    ref = out[-1]
    for r in out:
        r["dE_pct"] = 100 * (r["E_theta_mpa"] / ref["E_theta_mpa"] - 1)
        r["dG_pct"] = 100 * (r["G_tz_mpa"] / ref["G_tz_mpa"] - 1)
    json.dump(out, open(os.path.join(HERE, "unitcell_convergence.json"), "w"), indent=2)
    print("change vs finest: " + ", ".join(f"div {r['mesh_div']}: E {r['dE_pct']:+.2f}% G {r['dG_pct']:+.2f}%"
                                           for r in out))


def sweep():
    rows = []
    cases = [(nt, nz, t) for nt in [8, 10, 12, 14, 16] for nz in [1, 2, 3, 4] for t in [0.6, 0.8, 1.0]]
    for i, (nt, nz, t) in enumerate(cases, 1):
        t0 = time.perf_counter()
        r = run_case(nt, nz, t)
        rows.append(r)
        print(f"[{i:2}/{len(cases)}] n_theta {nt:2} n_z {nz} t {t}: theta {r['theta_deg']:5.1f} deg  "
              f"E_theta {r['E_theta_mpa']:.3f}  G_tz {r['G_tz_mpa']:.3f}  G/E {r['G_over_E']:6.1f}  "
              f"p15 {r['p_grip_15mm_kpa']:6.1f} kPa  ({time.perf_counter() - t0:.1f} s)", flush=True)
    with open(os.path.join(HERE, "unitcell_sweep.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    plot(rows)


def plot(rows):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not available: skipped plot")
        return
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    for t, mk in zip([0.6, 0.8, 1.0], ["o", "s", "^"]):
        rs = [r for r in rows if r["t_mm"] == t]
        sc = ax.scatter([r["E_theta_mpa"] for r in rs], [r["G_tz_mpa"] for r in rs],
                        c=[r["theta_deg"] for r in rs], cmap="viridis", marker=mk,
                        vmin=25, vmax=80, label=f"t = {t} mm", edgecolors="k", linewidths=0.4)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("effective hoop modulus E_theta (MPa)  -> stiffer fit")
    ax.set_ylabel("effective shear modulus G_theta_z (MPa)  -> stiffer torque")
    ax.set_title("Sleeve-wall lattice: hoop compliance vs shear stiffness")
    fig.colorbar(sc, ax=ax, label="strut angle from hoop (deg)")
    ax.legend(frameon=False)
    fig.tight_layout()
    os.makedirs(FIG, exist_ok=True)
    fig.savefig(os.path.join(FIG, "unitcell_tradeoff.png"), dpi=160)
    print("wrote figures/unitcell_tradeoff.png")


if __name__ == "__main__":
    if "--converge" in sys.argv:
        converge()
    elif "--plot" in sys.argv:          # redraw from the saved sweep without re-solving
        with open(os.path.join(HERE, "unitcell_sweep.csv"), newline="") as f:
            plot([{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)])
    else:
        sweep()
