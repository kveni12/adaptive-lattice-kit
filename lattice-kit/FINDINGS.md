# Findings so far (phases 1–6)

Status as of 2026-11-03. All results below use **planning estimates** (no containers measured,
no TPU tensile test yet). Re-run the scripts once `data/containers.csv` and `data/tensile/` are filled.

## 1. Claims check (`data/claims_check.md`)
None of the proposal's motivation numbers is fully supported as written:
- **42.85%** is 6 of 14 women on the *hardest* jar (90–115 mm jars). Across all three jars it's 6/33 = 18%. It was a lab usability study, not a clinical trial.
- **11.1 N** appears nowhere in the sources. The Arthritis Foundation limits are about 13.3 N (3 lb) for pinch and 22.2 N (5 lb) for palm or multi-finger actions. A palm push on the wing should be compared against 22.2 N.
- **50–75 N**, **0.30 N·m**, **$12–45** and the kitchen-opener specs have no source. The 0.30 N·m cap torque is probably low: comparable small closures measure 0.46–0.6 N·m.
- References [1]–[5] need corrections (wrong authors and titles; the patent [3] is a makeup-tool holder). The fixes are at the end of `claims_check.md`.

## 3. Hand calculations (`sim/hand_calcs.py` → `data/hand_calcs.csv`)
- Reproduces the proposal: 75.0 N bare, 10.0 N assisted, 86.7% reduction (r = 8 mm, τ = 0.30 N·m).
- **With 30 mm wings, the push stays under 11.1 N only if τ < 0.33 N·m.** Every planning container at ≥ 0.58 N·m (C06–C11) needs 19–51 N. Options: target 22.2 N (palm, per the actual guideline), lengthen the wings (about 50–100 mm for 0.6–1.1 N·m), or both. The ≥ 60% reduction target passes everywhere (71–88%).
- To avoid slip with a safety factor of 1.5, the sleeve must press on the cap at **65–185 kPa dry and 160–460 kPa with lotion**.
- Hoop strain from a 14 mm bore runs from **7% (15 mm cap) to 150% (35 mm cap)**.

## 4. TPU parameters (`sim/fit_tpu.py` → `data/tpu_params.json`)
PROVISIONAL: datasheet E ≈ 26 MPa, Mooney-Rivlin C10 = 3.47 and C01 = 0.87 MPa (the 4:1 split is assumed). Put dogbone data in `data/tensile/*.csv` (columns `strain,stress_mpa`) and re-run. The least-squares fit was checked on synthetic data and recovers the exact parameters.

## 5. Parametric CAD (`cad/`, see `cad/README.md`; renders in `figures/cad_*.png`)
- **Kit after the clamp decision:**
  - **Rhombic lattice liner** (TPU, 1.1 g): n_θ 12, n_z 2, t 0.8, struts at 59° from the hoop direction. Same geometry as the FEA.
  - **Strap-wrench handle** (PLA, about 12 g at 20% infill, L_handle 50 mm).
  - **Strap** (TPU, 15 × 2 × 135 mm, 4.2 g): T-bar anchor and 20 adjustment holes, covering 15–35 mm caps.
  - **Stabilizer and pump topper**, unchanged.
  - The winged sleeve still builds (`sleeve_winged`) for comparison.
- **Total: about 48 g**, with PLA parts at 20% infill. Every part is a valid single solid and support-free.
- Rebuild: `cd cad && ../../../fenicsx-sim/env/bin/python build_all.py` (about 4 min, mostly rendering).
- **Self-tightening:** the handle pivots on its jaw. `plan()` checks that rotating the handle takes up strap (+10 to +14 mm per radian) and refuses layouts where it doesn't.
- **Weak spot:** the strap wraps only **126° on a 15 mm cap** (168° at 20 mm, 259° at 35 mm), because both strap ends attach near the jaw. Moving the anchor further back is the next change if small caps slip.

## 5b. Strap clamp sizing (`sim/clamp_calcs.py` → `data/clamp_calcs.csv`)
- **Model:** capstan law at slip, T1/T2 = exp(μφ), using each cap's wrap angle from the CAD. SF is 1.5, and torque carried at the jaw contact is ignored (conservative).
- **Grip comes from the push itself.** Tight-side tension is 36–149 N dry and 61–233 N with lotion. That presses the cap at **205–1070 kPa**, well above the 65–460 kPa the passive sleeve needed and couldn't deliver.
- **Strap stress** is 2.0–7.8 MPa, under the 8 MPa working limit for printed TPU, but with **no margin on the 28–30 mm, 1.1–1.5 N·m caps**. Strap stretch there is 24–30%, which adds handle travel before it grips. For high-torque caps, use a thicker strap (3 mm) or sew in nylon webbing.
- **Push force:** a 50 mm handle keeps the push at or below 22.2 N (the palm limit) on every container except the 28–30 mm caps (23–31 N). **A 70 mm handle passes all of them.** It also passes the pinch limit (11.1 N) for every cap up to 0.58 N·m.

## 6. Lattice FEA, tier 1 (`sim/unitcell_sweep.py` → `sim/unitcell_sweep.csv`, `figures/unitcell_tradeoff.png`)
- **Model:** the sleeve wall unrolled into a 53.4 × 15 mm band, cut into a **rhombic strut lattice**. Hoop stretch bends the struts (compliant); θz shear stretches them (stiff). 2D plane stress with P2 elements and gripped hoop and shear tests. No periodic BCs, because `dolfinx_mpc` isn't installed.
- **Mesh convergence:** 3 elements per strut width is within 1.7% of the finest mesh for E_θ and 0.25% for G_θz (target < 2%). Peak strut strain at the joints does *not* converge (sharp corners), so treat it as indicative only.
- **Sweep:** 60 cases (n_θ 8–16 × n_z 1–4 × t 0.6–1.0 mm). The strut angle sets the anisotropy: G/E is 13–83 for steep struts (n_z = 1) and below 1 for shallow ones (n_z = 4).
- **The main result is a conflict.** The lattices that are compliant enough to stretch to 35 mm (E_θ ≲ 0.1 MPa) press on a 15 mm cap at only **0.2–17 kPa**. That is about 10–1000× below the 141 kPa dry / 354 kPa lotion needed for C01. Only the stiffest, low-anisotropy cells (n_z = 4, t = 1.0) get near 100–134 kPa, and those cannot stretch 150%.
- **What this means for the design:** a passive stretch sleeve cannot both grip a 15 mm cap and fit a 35 mm one. This matches the simulation brief. **Decision (2026-11-03): add a self-tightening strap clamp (option 1); see §5 and §5b.** The options were:
  1. **Add an active clamp:** a strap or cam that tightens the lattice. The lattice then just conforms and carries torque, and the clamp supplies the pressure.
  2. **Split into 2 size bands** (about 15–23 mm and 23–35 mm), each with its own rest bore.
  3. **Raise friction** with internal ribs or a high-μ liner, which lowers the pressure needed. Lotion at μ = 0.2 is the hard case.

  Steep-strut cells (n_z = 1–2, high G/E) are the right lattice for options 1 and 2.
- **Optimization objective (proposal §5):** use "maximize slip margin τ_crit/τ_open at the smallest cap, subject to fitting the largest cap within the strain limit". The current "min F_push" doesn't depend on the lattice.

## Not done yet (needs your input or depends on the above)
- **Phase 2 measurements:** product names, cap torque, pump force (blank columns in `data/containers.csv`).
- **Phase 7, tier-2 model, now for the clamp:** the strap on the liner on a rigid cap, with Coulomb friction (μ 0.5 / 0.2) and the handle rotated until slip. Report slip torque, handle rotation (including strap stretch) and peak liner and strap strain at 15 and 35 mm. Then check it against one printed kit.
- **Next CAD change:** a 70 mm handle default and a longer wrap on small caps.
- **Phases 8–12:** optimize, slice and cost, physical tests, figures, write-up.
