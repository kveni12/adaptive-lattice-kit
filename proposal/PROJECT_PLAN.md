# Adaptive Lattice Kit: project plan + prompt list

## Context
The proposal (Parvataneni & Zhang, "Adaptive Lattice Kit") describes a 3D-printed, 3-piece kit (TPU lattice sleeve with 30 mm wings, PLA/TPU body stabilizer, pump topper) that lets people with limited grip open cosmetic containers of 15–35 mm. It is checked with FEniCSx/Gmsh FEA and tested on 12 real containers against these targets: ≥60% force reduction, <11.1 N, μ_eff ≥ 0.40 when wet, >200 cycles, <$5, <3.5 h print.

A lot of groundwork is already in the folder and should be reused, not rebuilt:
- `accessible-cosmetic-packaging/`: literature knowledge base (`scripts/search.py`, `catalog/knowledge.db`), analyses A–D, `analysis/opening_torque_dataset.csv`, `data/silva-pet-torque/opening_torque_tidy.csv`
- `accessible-cosmetic-packaging/proposal/simulation_brief.md`: the sim-pick brief (two FEA tiers, hand estimates, traps)
- `fenicsx-sim/env`: a working conda env (DOLFINx 0.9, gmsh 4.15, CadQuery 2.7) and a CAD→mesh→solve pipeline you can copy (`mesh_bracket.py`, `solve_bracket.py`, `convergence.py`)
- `design with cad - cadquery/`: CadQuery patterns and STL/STEP export
- `Skills/make-a-viz`, `Skills/validate-table`: for result tables and figures

New work goes in **`accessible-cosmetic-packaging/lattice-kit/`** (cad/, sim/, data/, figures/).

## Problems in the PDF to fix first
1. **The objective doesn't depend on the design.** `F_push = τ / r_w` changes only with the wing radius, so "min F_push(p) over lattice params" has nothing to optimize. Suggested fix: maximize the slip-torque margin τ_crit/τ_open (or minimize the force to slide the sleeve on), subject to τ_crit ≥ 1.5 τ_open at the *largest* cap in range, ε_max ≤ ε_yield, and wing twist ≤ X°.
2. **The cost numbers don't add up.** 40 g TPU × $22/kg + 25 g PLA × $16/kg = $0.88 + $0.40 = **$1.28 for the whole kit**, not per sleeve. "$3.28 for the kit" doesn't follow from this, so recompute it after slicing.
3. **Two print-time targets:** §3 says <3.2 h and §6 says <3.5 h. Pick one.
4. **One sleeve for 15–35 mm is a 2.3× range in diameter.** The sim brief found that a plain stretch fit only covers about 1.6–1.7× per size. The chiral lattice has to supply that compliance through geometry (hinge rotation), not material strain, so peak strut strain is the key check. Keep 2 size bands as a fallback.
5. Grip uses the **smallest** cap (least squeeze); strain/fit uses the **largest**. Report both ends.

## Phases (each has a prompt to paste)

### 0. Setup
> In `accessible-cosmetic-packaging/`, create a `lattice-kit/` folder with `cad/`, `sim/`, `data/`, `figures/` and a README. Use the existing conda env at `../fenicsx-sim/env` (run its `verify_install.py` first). Don't create a new env.

### 1. Check the claims in the motivation section
> Using `accessible-cosmetic-packaging/scripts/search.py` and the knowledge base, find the source passages behind these numbers in my proposal: 42.85% of older women can't open a jar, the 11.1 N threshold, 50–75 N pinch force, and $12–45 opener prices. Write `lattice-kit/data/claims_check.md` with each claim, the quote/page, and whether it holds. Flag any claim with no source.

### 2. Container survey (12 containers)
> Make `lattice-kit/data/containers.csv` with these columns: id, product, type (serum/lotion/compact/dropper), cap diameter, cap height, closure type (thread/friction/pump), surface (smooth/ribbed/tapered), measured opening torque (N·m), and pump actuation force (N). Fill in what you can from `analysis/opening_torque_dataset.csv` and the Silva PET data, and leave the measured fields blank for me. Then run validate-table on it.
*(You measure: calipers + a torque gauge or a luggage scale on a lever arm.)*

### 3. Hand calculations
> Write `lattice-kit/sim/hand_calcs.py`. For each container in containers.csv, compute bare pinch force F_n = τ/(μr), assisted push F_push = τ/r_w for r_w = 30 mm, % reduction, required contact pressure for no slip (dry μ=0.5, lotion μ=0.2), and sleeve hoop strain from a rest bore of 14 mm. Output a table and flag any container that misses the <11.1 N or ≥60% targets.

### 4. Material calibration (TPU 95A)
> I tensile-tested printed TPU 95A dogbones (data in `lattice-kit/data/tensile/`). Fit Mooney-Rivlin C10, C01 (and neo-Hookean for comparison), plot the fit against the data, and save the parameters to `lattice-kit/data/tpu_params.json`.
*(If you have no test data yet, ask it to use datasheet values and mark them provisional.)*

### 5. Parametric CAD (CadQuery)
> In `lattice-kit/cad/`, build parametric CadQuery models of: (a) a lattice sleeve: cylindrical chiral/re-entrant lattice with params [strut thickness t, cell width/height, chiral angle θ], inner bore 14 mm, height 15 mm, two wings to r_w = 30 mm, internal ribs; (b) a body stabilizer with a textured grip; (c) a pump topper that turns a fingertip press into a palm press. Make it support-free for FDM (overhangs ≤ 45°). Export STEP + STL and render PNGs like in `../../design with cad - cadquery/`.

### 6. FEA tier 1: unit-cell sweep
> Following `proposal/simulation_brief.md` tier 1 and the gmsh/DOLFINx patterns in `../fenicsx-sim/`, build a periodic unit-cell model of the sleeve lattice in FEniCSx. Apply unit hoop strain, θz shear and radial compression to get k_r, G_θz and their ratio. Sweep t, cell size and θ_chiral (~60 cells), check mesh convergence on one cell, and save results to `sim/unitcell_sweep.csv` with a plot.

### 7. FEA tier 2: sleeve on cap, with friction
> For the top 3 cells, build a hyperelastic (Mooney-Rivlin from tpu_params.json) sleeve slid onto rigid 15 mm and 35 mm cylinders, with Coulomb friction μ = 0.5 and 0.2. Ramp wing torque in small load steps until slip. Report slip torque, wing rotation and peak strain vs elongation limit, and check that reaction torque = applied torque. If frictional contact in FEniCSx stalls, tell me and set up the same case in FEBio.

### 8. Optimization (with the fixed objective)
> Using the sweep + tier-2 results, choose lattice params p that maximize the slip margin τ_crit/τ_open at 15 mm, subject to: fits 35 mm with peak strain ≤ ε_yield, τ_crit ≥ 1.5 τ_open, and wing twist ≤ 10°. A grid/surrogate search is enough. Explain the choice and update the CAD defaults.

### 9. Fabrication, cost, print time
> Slice the final 3 parts (PrusaSlicer/Bambu CLI, 0.4 mm nozzle). Record mass, print time and filament cost per part, and write `data/bom.csv` with the corrected kit cost. Check against <$5 and <3.5 h.

### 10. Physical testing
> Make a test protocol and data-sheet template for: (1) opening force with and without the kit on all 12 containers (force gauge on the wing at 30 mm); (2) wet grip with lotion, back-computing μ_eff; (3) 200 on/off cycles at 15 and 35 mm, measuring fit force every 25 cycles; (4) pump force with the topper. Then write `sim/analyze_tests.py` to compute % reduction, pass/fail per target, and FEA-vs-measured slip torque.

### 11. Figures/dashboard
> Run make-a-viz on `data/test_results.csv` + `sim/unitcell_sweep.csv`: force before/after per container against the 11.1 N line, the k_r vs G_θz trade-off with the chosen design marked, and FEA vs measured slip torque.

### 12. Write-up
> Update the proposal into the final paper. Fix the objective function, cost figures and print-time target. Replace targets with measured results, add CAD renders, FEA plots and the dashboard figures, and keep the references from claims_check.md.

## Order / dependencies
0 → 1, 2, 3 (in parallel) → 4 + 5 → 6 → 7 → 8 → 9 → 10 → 11 → 12. Print an early sleeve after step 5 so physical testing can start before the FEA is done.

## Verification
- hand_calcs reproduces the PDF's 75 N / 10 N / 86.7% for r = 8 mm, τ = 0.30 N·m
- Unit cell: mesh-converged (<2% change); tier-2 small-strain stiffness matches tier 1; reaction torque = applied torque
- FEA slip torque within ~30% of the measured value on one printed sleeve
- Every target in §6 has a measured pass/fail in the final table

After approval: save this plan as `accessible-cosmetic-packaging/proposal/PROJECT_PLAN.md` and run step 0.

## Update 2026-11-03: clamp decision
Phases 1–6 are done (see `lattice-kit/FINDINGS.md`). The tier-1 FEA showed a passive stretch sleeve can't both grip a 15 mm cap and fit a 35 mm one, so the kit now uses a **self-tightening strap clamp** (strap-wrench handle + TPU strap) over a rhombic lattice liner. Phase 7 becomes: strap + liner on a rigid cap with friction, rotate the handle until slip.
