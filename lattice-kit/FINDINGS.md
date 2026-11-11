# Findings so far (phases 1–10)

Status as of 2026-11-07. Results use **sourced planning values and estimates** (no containers measured,
no TPU tensile test yet). Re-run the scripts once `data/containers.csv` and `data/tensile/` are filled.

## Update 2026-11-10: pivot, liner comparison, exclusion, lotion strap

No kit was printed and no container was measured. These four scripts use the CAD geometry, the unit-cell sweep, and the capability table.

**Pivot** (`sim/pivot_check.py`, `data/pivot_check.csv`). A push of the grip toward +Y can bear only on the **+Y** jaw. That pivot tightens the strap on every cap from 15 to 35 mm (22–25 mm of strap per radian). The −Y jaw is not a possible pivot for this push. If the handle were turned about −Y anyway, the strap loosens from 20 mm upward (−0.8 mm/rad at 20 mm, −12 mm/rad at 35 mm) and still tightens slightly at 15 and 18 mm. The path is `sim/clamp_geometry.py`, which `cad/strap_clamp.plan()` calls too. A filmed print is still the check that the strap was routed on the +Y face.

**Liner vs solid sleeve vs no liner** (`sim/liner_compare.py`, `data/liner_compare.csv`). At the same 188 N strap tension (15 × 2.5 mm at 5 MPa) the lattice and a solid TPU sleeve of the same wall slip at the same torque: 1.50 N·m dry / 0.64 N·m with lotion on a 15 mm cap. The cell shape does not add friction. No liner slips sooner (1.21 / 0.54 N·m) because the strap sits on a smaller radius. Handle wind-up is not reported: the unit-cell `G_tz` is in-plane shear, and wind-up needs the through-thickness modulus, which that sweep did not compute. On slip torque, the lattice is not an improvement over a solid sleeve.

**Exclusion** (`sim/exclusion.py`, `data/exclusion.csv`, `data/mu_sweep.csv`). For the 30 Silva women aged 56+ (mean of five bottles, dominant hand, best of two trials: 0.64–2.05 N·m), bare-hand exclusion at the planning torques runs from 0% at 0.40 N·m to 30% at 1.16 N·m. Nayak & Queiroga's healthy women 55–85 (mean 2.37, SD 0.79 N·m) exclude 0.6–6%. With the 70 mm handle the push is 5.7–16.6 N. Against the female index-pinch distribution (mean 40.4 N, SD 9.6 N, a stand-in because the capability table has no palm-push data) that push excludes under 1%, dry, on every cap. With lotion (μ 0.15) the 2.5 mm strap passes 5 MPa only through C04 (22 mm). From C05 upward the strap yields and the kit excludes everyone, strength aside. That yield line is thin: every cap of 24 mm and up still yields at μ 0.15 (C11 is 5.01 MPa), and at μ 0.16 at least one of them holds. `analyze_tests.py` now inverts this same capstan, scores lotion friction against 0.15, and writes a filled `t1_torque.csv` back into `containers.csv`.

**Lotion strap** (`sim/lotion_design.py`, `data/lotion_design.csv`). At μ 0.15 the mid band needs a **2.7 mm** TPU strap and the high band a **4.1 mm** strap, against 2.5 mm now. A ribbed bore, taken as +25% friction (the low end of the groove range already cited here, not a test of this liner), clears the mid band and none of the high band. A 15 mm nylon webbing checked at 400 N working tension clears both bands. The push at 70 mm still exceeds 22.2 N on the high estimates for C10 (23.4 N) and C11 (24.6 N). Those two need a longer handle. The strap change does not.

## Update 2026-11-07 (later): ANM inverse design of the liner

Method from the class ANM reproduction (Chen et al. 2014, `anm_reproduction/`), applied to the real 3D rhombic liner (`sim/anm_liner/`, `figures/anm_liner_*.png`, `cad/out/liner_anm.stl`):
- **Setup:** solid TPU, neo-Hookean (E 26 MPa, ν 0.45), 98,298 linear tets. Design case C01: 15 mm cap, 0.40 N·m × SF 1.5, μ 0.5, thick-liner capstan loads (T1 75 N, T2 24 N), V-jaw flank patches, and a least-work rigid-cap reaction. All six load resultants balance to 1e-12.
- **Result:** one ANM step gives the rest shape. The forward PK1 solve from it lands on the target to **7e-15 mm**. A control started from a wrong rest shape misses by 0.56 mm.
- **What to print** (rerun with 0.95 mm target struts so every strut stays printable): an **undersized bore of about 14.4 mm** (best-fit radius 7.21 mm instead of 7.5), small lobes at the jaw flanks (wall up to +0.43 mm), an outer-vs-bore pre-twist of up to 4.6°, and a slightly taller part. Shape change is 0.78 mm max. The thinnest strut in the printed shape is **0.83 mm** (median 0.94), above the 0.8 mm limit. File: `cad/out/liner_anm.stl`.
- **Naive vs designed:** under the prescribed cap pressure, the plain 15 mm liner opens up to 0.57 mm off the cap, while the designed one sits on it. With real contact, the strap pushes both liners onto the cap (no lift-off either way). The designed liner reaches the intended pressure (286 N of 286 N, versus 266 N) and needs about 3 N of friction to hold its shape, versus 154 N.
- **First run** (0.8 mm target struts, kept in `sim/anm_liner/v1_t0.8/`) gave a 14.2 mm bore but thinned struts to 0.69 mm, too thin to print.
- **On a 20 mm cap** (`sim/anm_liner/cap20.py`, `figures/anm_liner_cap20.png`; C03, 0.57 N·m × 1.5, dry): the same liner slips on with 93 N of squeeze, stays on the cap (0.7 % lift-off) and has **1.9× the friction torque it needs**. The plain liner gives 1.86×. About a third of the bore slips locally. Peak strain is 0.21 at the 99th percentile; 0.01 % of the volume exceeds the 0.3 design limit. The liner shortens to 13.4 mm.
- **Caveats:**
  - Under prescribed loads alone, the liner buckles at a fraction of the design load. Friction and the strap stabilize it, so watch printed struts under the jaw flanks for "rolling".
  - Only one design point (dry, at slip): the working load is 2/3 of it, and lotion roughly doubles it. The TPU values are untested, and the 20 mm check is dry only.
  - The thicker struts add about 17% liner volume (929 → 1083 mm³); `data/bom.csv` still uses the 0.8 mm liner.

## Update 2026-11-07: datasets, slip FEA, fabrication, test plan

**Datasets** (`data/datasets/`, see its README). All four pass the `validate-table` gate:
- **D1 closures** (161 rows): sourced cap torques. The planning removal torque is 0.40 N·m at 15 mm and 1.16 N·m at 35 mm (mid), up to 0.61–1.72 N·m (high).
- **D2 materials** (116 rows): the TPU strap working stress is **5 MPa**. TPU costs $43/kg and PLA $28/kg.
- **D3 friction** (40 rows): **no TPU-on-PP or lotion measurement exists anywhere**. The proxy design μ is 0.5 dry and 0.15 with lotion (as low as 0.05).
- **D4 capability** (141 rows): the weakest 5% of women 56+ produce only 0.61–0.85 N·m.

**Phase 7, clamp slip FEA** (`sim/clamp_fea.py`, `figures/clamp_fea_*.png`):
- Frictional contact converged in all 4 cases, with moment balance within 0.7% and a mesh-converged slip torque.
- The plain capstan formula **overpredicted the slip torque 1.3–2.3×**, because the soft liner puts the strap tension at a larger radius than the friction.
- A **thick-liner capstan**, exp(μφR/r), matches the FEA within 1–10%. `sim/clamp_calcs.py` now uses it.

**Re-sized clamp, using the D1–D3 inputs and the corrected model:**
- **Push with the 70 mm handle:** ≤ 16.6 N on all 12 containers at mid torque, under the 22.2 N palm limit. At high torque the 32–35 mm caps need 23–25 N.
- **Strap stress, lotion μ 0.15, mid torque:** 4.5–5.3 MPa, which is **at or just over the 5 MPa limit** on caps of 24 mm and up.
- **Strap stress, worst cases** (high torque, or μ 0.05): 6–21 MPa, well over the limit.
- **So the grip with lotion is now the critical design risk.** Next changes: a sewn nylon-webbing strap (or a 3.5 mm TPU strap), a ribbed liner bore to raise μ (Bobjer: grooves recover 25–50%), and a thinner liner (which raises R/r).

**Phase 9, fabrication** (`sim/fabrication.py` → `data/bom.csv`): **$1.92 of filament and about 3.4 h of print time** (an estimate; no slicer installed). Both are inside the < $5 and < 3.5 h targets, with little margin on time.

**Phase 10, testing** (`data/TEST_PROTOCOL.md`, `sim/analyze_tests.py`): tests T0–T6 with blank sheets in `data/tests/`. The analysis was checked on synthetic data (it recovers μ 0.45 to within 0.02). **First tests: T0 (which jaw the handle pivots on) and T3 (μ with lotion).**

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
  - **Strap-wrench handle** (PLA, about 16.6 g at 20% infill): **L_handle 70 mm**, beam 16 mm deep, designed for a 25 N push.
  - **Strap** (TPU, **15 × 2.5 × 155 mm**, 6.1 g): T-bar anchor and 21 adjustment holes, covering 15–35 mm caps.
  - **Stabilizer and pump topper**, unchanged.
  - The winged sleeve still builds (`sleeve_winged`) for comparison.
- **Total: about 54.5 g**, with PLA parts at 20% infill. Every part is a valid single solid and support-free.
- Rebuild: `cd cad && ../../../fenicsx-sim/env/bin/python build_all.py` (about 40 s).
- **Strap route:** the fixed end leaves through a slot in the jaw apex and runs out along the +Y jaw face. It goes around the cap and over the −Y jaw tip to two locking pegs.
- **Wrap angle:** 204° at 15 mm (was 126°), 223° at 20 mm, 263° at 35 mm.
- **Take-up:** 22–25 mm of strap per radian of handle swing (was 10–14).
- **Beam stress at 25 N:** 1.0 MPa at the root and 5.1 MPa at the tail tunnel.
- **Biggest open risk:** self-tightening assumes the handle pivots on the **+Y** jaw contact. If it pivots on −Y, the strap loosens on caps of 20 mm and up. `plan()` reports this as `tighten_if_pivot_on_minus_y`. **Bench-test this first** on a printed kit.

## 5b. Strap clamp sizing (`sim/clamp_calcs.py` → `data/clamp_calcs.csv`)
- **Model:** capstan law at slip, T1/T2 = exp(μφ), using each cap's wrap angle from the CAD. SF is 1.5, and torque carried at the jaw contact is ignored (conservative).
- **Grip comes from the push itself.** Tight-side tension is 34–144 N dry and 53–219 N with lotion. That presses the cap at **191–973 kPa**, well above the 65–460 kPa the passive sleeve needed and couldn't deliver.
- **Strap stress** is 1.4–5.8 MPa, under the 8 MPa working limit for printed TPU with margin on every container. Strap stretch is at most 22%, on the 30 mm, 1.54 N·m cap.
- **Push force:** with the 70 mm handle, **every container passes the 22.2 N palm limit**; the worst is 22.0 N on the 1.54 N·m cap. Every cap up to 0.58 N·m also passes the 11.1 N pinch limit.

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
- **First bench test:** confirm which jaw contact the handle pivots on (§5).
- **Phases 8–12:** optimize, slice and cost, physical tests, figures, write-up.

## Update 2026-11-10: twist-to-grip camming ring (`sim/twist_grip/`, `cad/cam_ring.py`)

**Analytic screen**
- **Straight spoke rings:** each ring self-locks over only about 2 mm of cap diameter (0.2 mm with lotion). Ruled out.
- **Log-spiral cam lobes:** these hold the camming angle constant across sizes. At α = 13.75° one ring covers caps from 15 to 35 mm, and it locks for μ ≥ 0.245.

**FEA** (2D plane stress, PLA lobes, rigid cap, regularized Coulomb friction; 10 runs)

| Case | 15 mm cap | 25 mm cap | 35 mm cap |
|---|---|---|---|
| Dry, α 13.75° | locks | locks | locks |
| Lotion, μ 0.15 | slips | slips | slips |
| α 30° control | slips | slips | slips |
| Steeper α 8° lobe, lotion | not run | locks (1 lobe covers 20–30 mm caps) | not run |

- **Force check:** T/N at the contact = 0.243–0.245, against tan α = 0.245.
- **First yield:** it occurs at the contact at 0.76, 1.56 and 2.35 N·m on the 15, 25 and 35 mm caps. That is about 1.3× the design torque (1.5 × the planning torque). The lobe bodies yield only at 7–18 N·m.

**CAD (`cad/cam_ring.py`)**
- **Parts:** 3 lobes on M3 pins between two 82 mm annular plates; 64 g solid PLA.
- **Clearances:** checked for every pose from 15 to 35 mm (posts ≥ 7 mm clear, lobes ≥ 9 mm apart).

**Open issues:** lobe tails overhang the plate on large caps; hand force at the rim needs a lever or palm pad; lotion needs a second lobe set or grippy pads. Nothing is printed yet.
