# Adaptive Lattice Kit: design, simulation and testing

Working folder for the kit described in `../proposal/` (lattice sleeve, body stabilizer, pump topper).
The phase-by-phase plan and the prompts that drive it are in `../proposal/PROJECT_PLAN.md`.

```
cad/       parametric CadQuery models -> STEP, STL, PNG renders
sim/       hand calculations, FEniCSx unit-cell sweep, sleeve-on-cap contact model, test analysis
data/      containers.csv, tensile tests, tpu_params.json, bom.csv, test results
figures/   plots and dashboard for the write-up
```

Python environment: reuse `../../fenicsx-sim/env` (DOLFINx 0.9, gmsh 4.15, CadQuery 2.7):

```bash
../../fenicsx-sim/env/bin/python ../../fenicsx-sim/verify_install.py
```
