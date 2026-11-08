# sim/anm_liner: ANM inverse shape design of the strap-wrench lattice liner

This folder applies the class's ANM inverse elastic shape design (Chen, Zheng, Xu, Zhou, SIGGRAPH 2014; reproduced in `anm_reproduction/`) to the rhombic TPU liner.

**Question.** What rest shape X must the liner be printed in so that, under its working strap load, it deforms into the CAD liner sitting exactly on a 15 mm cap all the way round?

Units are mm, N, MPa. Status 2026-11-07. TPU properties are PROVISIONAL datasheet values (`data/tpu_params.json`).

## Current run: target struts 0.95 mm (printable)

The first run (target struts 0.8 mm, the CAD default) thinned some struts to 0.69 mm in the rest shape, below the 0.8 mm two-perimeter limit. Its summaries are kept in `v1_t0.8/`; its STL is `cad/out/liner_anm_t0.8.stl`. The current outputs (all `.json`, `cad/out/liner_anm.stl`, `figures/anm_liner_*.png`) come from rerunning every step with `make_mesh.py 0.4 0.95`: 109,299 tets, 1083 mm³.

| | v1, t 0.8 | **current, t 0.95** |
|---|---|---|
| Rest strut width: min / 1st pct / median | 0.69 / 0.73 / 0.79 mm | **0.83 / 0.88 / 0.94 mm** |
| Rest bore best-fit diameter | 14.22 mm | **14.42 mm** |
| Rest wall | 2.97–3.51 mm | 2.99–3.43 mm |
| Shape change, max / RMS | 1.09 / 0.55 mm | 0.78 / 0.37 mm |
| Outer-vs-bore pre-twist | up to 6.4° | −4.6 to +2.1° |
| Forward check, max miss | 7e-15 mm | 3e-15 mm |
| Control from (X+x)/2, miss | 0.56 mm | 0.43 mm |
| Naive bore gap (prescribed, best-centred), max / RMS | 0.73 / 0.46 mm | 0.57 / 0.36 mm |
| Contact: cap normal force, naive / designed (design 286 N) | 268 / 285 N | 266 / 286 N |
| Contact: stick force needed, naive / designed | 157 / 3 N | 154 / 3 N |

## Off-design check: the same liner on a 20 mm cap (`cap20.py`, `figures/anm_liner_cap20.png`)

The 0.95 mm liner designed for 15 mm, slipped onto a rigid 20 mm cap by contact (cap radius ramped in 30 steps, frictionless at the end), then loaded with C03 at slip (0.57 N·m × 1.5, μ 0.5, wrap 223.4°; strap, jaw and capstan friction built on the fitted shape, cap normal from contact, stick springs anchored at the fitted shape). Supports are 6 single dofs that allow free radial growth; their reactions stay under 0.72 N, against 326 N of contact.

| | Designed (14.4 mm bore) | Plain (15 mm bore) |
|---|---|---|
| Fit squeeze, no strap | 93 N | 79 N |
| Bore hoop stretch | 39 % | 33 % |
| Height on the cap | 13.4 mm | 13.4 mm |
| Bore lift-off, loaded | 0.7 % of area | 0.1 % |
| Contact normal, loaded | 326 N | 319 N |
| Friction torque available μRΣN / required | **1.90×** | 1.86× |
| Bore nodes needing more than μN (local slip) | 39 % | 29 % |
| Strain, 99th pct / max | 0.21 / 0.37 | 0.18 / 0.32 |

- **The liner still grips a 20 mm cap.** It stays on the cap and has about 1.9× the friction torque it needs. Locally, a third of the bore would slip and shed friction to its neighbours. This model holds those nodes with stick springs, so read the margin as global, not as no-slip.
- **The designed bore costs little off-design.** It squeezes harder (93 vs 79 N) and strains slightly more than a plain liner. Strain above the 0.3 design limit sits in 0.01 % of the volume (single elements at strut joints). TPU 95A breaks well beyond that, but creep at those joints is worth watching.
- The liner shortens to 13.4 mm on a 20 mm cap: the rhombic lattice trades hoop stretch for height.
- Rerun: `/usr/bin/python3 cap20.py` (about 45 min with no sleep), then `/usr/bin/python3 cap20_figure.py`.

The tables further down are from v1. The conclusions are unchanged; the thicker struts make the liner stiffer, so the corrections are smaller. `stability.json` (buckling factors) was not rerun and is still from v1. `rest_shape.py` prints RuntimeWarnings from the macOS Accelerate matmul; the arrays are finite and the numbers are unaffected.

## Results at a glance

| | Naive: print the target, load it | Designed: print the ANM rest shape, load it |
|---|---|---|
| Bore max radial gap to the 15 mm circle (best-centred), prescribed cap pressure | **0.73 mm** | **6e-9 mm** (mesh nodes on the CAD circle) |
| Bore RMS gap | 0.46 mm | ~0 |
| Bore area / arc lifting off > 0.05 mm | 100 % / 100 % | 0 % |
| Max penetration | 0 (0.02 mm in the pinned frame) | 0 |
| Forward-solve miss vs target (PK1 form) | n/a | **7e-15 mm** max (mean 3e-15) |
| Contact check (penalty rigid cap): bore max gap / max penetration | 0.039 / 0.030 mm | 0.005 / 0.021 mm (penalty) |
| Contact check: max deviation from the target liner | **0.45 mm** | **0.021 mm** |
| Contact check: tangential stick force needed (bore + strap/jaw) | **92 + 65 N** | **1.8 + 1.1 N** |
| Contact check: cap normal force vs the design reaction | 267.8 N (−6 %), RMS 0.031 N/node off | 285.4 N (−0.1 %), RMS 0.004 N/node off |

**Read the two rows together.** With the cap pressure prescribed, the naive liner's bore opens 0.3–0.73 mm off the cap. With a real (penalty) rigid cap, the strap simply pushes the naive bore back onto the cap: gap ≤ 0.04 mm, so no lift-off > 0.05 mm anywhere. The naive liner still pays for it:
- The liner is 0.45 mm off the intended shape.
- It carries 6 % less and differently distributed cap pressure.
- It needs about 157 N of stick traction (friction on the bore, shear against the strap/jaw) that the designed liner does not need.
- At slip that stick reserve is not available, so the naive liner's grip pattern departs from the capstan design.

The designed liner reproduces the design reaction almost exactly without any stick forces. The free-arc lift-off seen in the 2D homogenized FEA (`clamp_fea.py`) did **not** reproduce in this 3D solid model under the least-work loads, in either liner.

ANM inverse solve:
- **1 ANM step** (order 20) reached λ = 1, the same behaviour as the cactus in the paper.
- Time: 14.8 s, plus a 5.7 s Newton polish, on 1 core with SuperLU.
- Residual |f_inv + g|/|g|: 5.7e-12 at the end of the series, **7.2e-13** after the polish.
- Pin reactions: 4e-14 N.

Rest shape:
- **0 inverted tets.** Volume ratio rest/target is 0.92 to 1.10.
- **Struts thin to 0.69 mm minimum** (1st percentile 0.73 mm, median 0.79 mm). That is **below the 0.8 mm two-perimeter limit.**
- Shape change after removing rigid motion: 1.09 mm max, 0.55 mm RMS.

Figures:
- `../../figures/anm_liner_result.png`
- `../../figures/anm_liner_convergence.png`

The rest shape is in `../../cad/out/liner_anm.stl`.

## What the rest shape looks like (instructions CAD can follow)

All angles are measured from the jaw axis (+X, the V-jaw apex). The strap wrap runs from the slack end at 77.75° through 180° to the tight end at 282.25°. The two V-jaw flank contacts are at ±35°. The rest shape is rigidly aligned to the target. Bore centre offset (−0.20, −0.17) mm.

1. **The bore is undersized everywhere except under the jaw flanks.** The best-fit rest bore radius is 7.11 mm, a diameter of 14.2 mm, against 15 mm on the cap. The squeeze between strap and cap compresses the struts radially, and through ν (struts at 58° to the hoop) this opens the bore by about 0.3–0.6 mm. So the liner must be printed small and be opened onto the cap by the strap. The default 14 mm bore in `cad/sleeve.py` was close by luck. Bore radius by region:

   | Region | Angle | Rest bore radius (mm) |
   |---|---|---|
   | Free arcs, slack side | 60–100° | 6.93–6.95 (−0.55) |
   | Mid-wrap | 155° | 7.23 (−0.27) |
   | Approaching the tight end | 245–275° | 7.03–7.06 (−0.45) |
   | Tight end to −35° flank | 300–335° | 7.14–7.17 (−0.35) |
   | Free arc between the jaw flanks | ~0° | 6.93 (−0.57) |

2. **Two outward lobes at the jaw flanks (±35°).** There the bore radius is ≈ 7.45, almost the full 7.5, and the wall is **3.5 mm thick (+0.5 mm)**: the outer surface bulges 0.46 mm out. The jaw crushes this extra material flat. The −35° lobe is smaller, with the wall +0.4 mm instead of +0.5 mm (that flank carries less: peak 1.27 vs 1.61 MPa nominal).
   - Under the flanks the bore also bows **inward by ~0.2 mm at mid-height** (7.34 mid vs 7.55 at the top and bottom edges).
   - Elsewhere the bore is uniform over the height to within ~0.05 mm.
3. **Wall thickness** is 3.0 mm on the free arcs. It rises to 3.03–3.07 mm along the wrap, peaking mid-wrap to 2/3 of the way to the tight end, where the strap pressure is highest.
4. **Pre-twist.** On the wrap, the outer surface is rotated **3.2–3.8° (0.6–0.7 mm at r_out) toward the slack end** relative to the bore, growing to **6.4° (1.2 mm) at the tight end**. The strap's shear drags it back by that much under load. On the free arcs the twist is −1° to +2.4°.
5. The rest liner is 15.39 mm tall (+0.39 mm). The squeeze shortens it axially through ν.
6. **Out-of-roundness harmonics:** n = 2, 3, 4 ≈ 0.07 / 0.13 / 0.12 mm. Max−min of the angle-binned bore radius is 0.67 mm.

**Printability:**
- No inverted tets.
- Self-approach proxy: 0 surface-node pairs closer than 0.3 mm that were more than 1.2 mm apart on the target.
- The lattice openings stay open.
- **Problem: strut width drops to 0.69–0.73 mm** in the tilted struts near the jaw lobes and the tight end. For a 0.4 mm nozzle, thicken those struts to 0.8 mm. That changes the stiffness, so re-run the design. Or accept 0.7 mm struts with a 0.35 mm line width.

## Formulation

- **Body.** The actual 3D rhombic lattice, not homogenized: `cad/sleeve.py` with `bore_d=15`, defaults otherwise (wall 3, height 15, n_θ 12, n_z 2, t 0.8, rhombic, no wings). Volume 929.1 mm³.
  - Meshed with gmsh into 98,298 linear tets and 29,185 nodes (h = 0.4 mm).
  - A line across a 0.8 mm strut crosses 4 to 9 tets (mean 6.7), so there are at least 2 layers.
  - Material: isotropic compressible neo-Hookean, as in `anm.py` (paper eq. 3–4). E = 26 MPa, **ν = 0.45** (μ = 8.97, κ = 86.7 MPa).
- **Inverse problem** (paper eq. 15, Cauchy form on the fixed deformed mesh). Solve f_inv(x, X) + λ g = 0 for X, from (X = x, λ = 0) to λ = 1.
  - `anm.anm_inverse`: Taylor series of order 20, ε = 1e-6, quadratic recast, Newton correction at each step.
  - Then a Newton polish to 1e-12.
  - `anm.py` is an unchanged copy of `anm_reproduction/work/anm.py` (analytic Jacobians, sparse assembly). One change: the solver uses SuperLU with **COLAMD** ordering, not MMD_AT_PLUS_A. On this mesh that cuts a factorization from 206 s to 4 s; the solver is otherwise identical.
- **Rigid modes.** Minimal 3-2-1 pins on unloaded mid-wall nodes just inside the slack end of the wrap (θ ≈ 90° and 108°):
  - A fixes x, y, z.
  - B, 12 mm above A, fixes x and y.
  - C fixes y.
  - No applied load falls on a pinned dof. Reactions are 4e-14 N in the inverse solve and 2e-14 N in the forward check.
- **Loads** are applied on the target configuration as nodal forces (`common.build_loads`).
  - Nominal tractions are divided by the solid area fraction of each surface, so the force per dθ is exact: bore 0.409, outer 0.328.
  - A least-norm nodal clean-up (≤ 5e-6 N per node) removes the last 0.1 N·mm of discretization imbalance. All 6 resultants are then below 1e-12.
  - The design case is container C01: τ = 0.40 N·m × SF 1.5 = 600 N·mm, μ = 0.5, φ = WRAP(15) = 204.5°. R = 7.5, r_out = 10.5, r = R + 3 + 1.25 = 11.75, w = 15.
  - Thick-liner capstan: k = T1/T2 = exp(μφR/r) = 3.124. **T1 = 75.11 N, T2 = 24.04 N.** T(θ) = T2 exp(μ(R/r)(θ − θ_slack)).

| Load group | Where | Traction | Resultant F (N) | M_z (N·mm) |
|---|---|---|---|---|
| Strap | outer, wrap | p_o = T/(r_out w) inward (peak 0.477 MPa nominal); shear t_o = μTR/(r_out² w) toward the tight end (moment r dT per dθ; Lamé torsion profile, τ ∝ 1/ρ²) | (+98.31, +8.02) | +602.6 |
| Jaw (V-flanks) | outer, two cosine patches at ±35° (β = 55° V-jaw tangent points), half-width 12° | radial; magnitudes solved so F_jaw = −F_strap (handle equilibrium, user push neglected); peaks 1.61 / 1.27 MPa nominal | (−98.31, −8.02) | 0 |
| Cap, capstan part | bore, wrap | p_i = T/(R w) outward (peak 0.668 MPa), friction μ p_i toward the slack end | (−103.80, +3.81) | −604.2 |
| Cap, least-work correction | bore, wrap + ±(35 ± 15)° under the flanks | radial hats every 4° (friction μ·hat on the wrap, frictionless under the jaw), solved by least work | (+103.80, −3.81) | +1.6 |
| **Sum** | | | **(0, 0, 0)** | **0** |

So the cap carries a pure torque of −602.6 N·mm and no net force. The jaw transfers no torque, as `clamp_calcs.py` assumes; this is conservative. The free arcs (77.75°→47° and −47°→−77.75°, and between the flanks) carry no load.

**Why "least work" (a change from the brief).** The brief's capstan reaction with a jaw patch "carrying whatever balances the rest" fails here:
- The pure capstan reaction plus jaw patches leaves about 13 N of unbalanced shear at the wrap ends. That is the Lamé torsion's radial shear force, which has to stop at each end of the wrap.
- The liner has no hoop members, so its ring-bending stiffness is nearly zero.
- In a linear solve, that imbalance bends the ring by **29 mm** (14 mm after removing rigid motion), and the inverse problem then returns a meaningless X.

The fix keeps the capstan friction law and the torque. It adds the radial cap-pressure correction that minimizes the liner's complementary energy fᵀK⁻¹f, subject to in-plane equilibrium and p ≥ 0 at every hat node.
- This is Menabrea's least-work principle: the reaction a bilateral rigid cap would supply in the linear limit.
- A light second-difference smoothing (5 % of mean diag Q) stops the solution chasing individual struts. It raises the compliance from 107.3 to 112.2 N·mm. The plain capstan + flank reaction gives 315.
- Cap nominal pressure stays between 0 and 1.83 MPa.

## Verification (`verify.py`, `stability.py`)

1. **Independent equilibrium check.** The PK1 (forward-form) force of X, evaluated at the target, gives |f_fwd(x, X) + g|/|g| = **7.2e-13**. For the naive X = x it is 1.0. `f_fwd` (first Piola–Kirchhoff, rest-configuration integration) shares no code with `f_inv` (Cauchy, deformed configuration).
2. **Forward solve from X.** This is a change from `verify.py` in the reproduction, made for a physical reason.
   - **Under purely prescribed (dead) loads, the free lattice liner is unstable well below the design load.** Linearized buckling factors from `stability.py`:

     | Support | λ_cr |
     |---|---|
     | 3-2-1 pins (rigid rotation about the cap axis driven by the compressive load virial) | 0.022 |
     | All 6 rigid modes constrained | 0.082 |
     | Plus bilateral radial cap springs, 100 N/mm³ | 0.33 |
     | 3-2-1 pins + tangential/axial stick springs, 10 N/mm³ (on bore contact and strap/jaw contact) | 0.99 (1.39 with all rigid modes constrained) |

     The critical modes are rigid rotation and **sway of the radial strut plates** (outer surface sliding over the bore under the squeeze). In the real clamp these are held by the strap/jaw contact and by the cap friction, which sticks at the working torque (0.4 N·m is below the 0.6 N·m slip design point).
   - So the forward path from X is followed with ANM (PK1 series, `anm.ForwardSeries`) **with stick springs (k = 10 N/mm³, tangential + axial only) whose anchors move from X to the target with λ.**
   - **One ANM step** reached λ = 1. The miss was 5.6e-12 mm, with 2e-12 N of spring force.
   - The springs were then **removed**, and Newton on the pure prescribed-load problem converged in 1 iteration: residual 7.3e-13, **max miss 7.0e-15 mm** (mean 2.9e-15).
   - **Control:** the same guided protocol from a wrong rest shape (X + x)/2 misses by 0.56 mm. The springs do not force the answer.
3. **Naive liner** (rest = target, the plain 15 mm-bore liner). Same loads, same stick springs; the anchors stay at the placement positions, so the bore sticks where it was placed and is radially free. One ANM step.
   - The bore **lifts off the 15 mm circle everywhere**, by 0.3–0.73 mm. After best centring: max 0.73, RMS 0.46 mm, 100 % of the area lifted > 0.05 mm, no penetration. In the pinned frame: max 1.12, RMS 0.57 mm, 91 % of the area, penetration 0.02 mm.
   - The worst lift is just past the tight end (0.66 mm at 280°) and near 310° (0.64 mm), between the tight end and the −35° flank. The least lift, 0.3 mm, is at 230° in the wrap.
   - The stick springs carry 140 N of the 596 N total applied |f|.
   - Removing them gives no spring-free equilibrium: the tangent is singular, which matches the stability result.

## Contact check (secondary, `contact_check.py`)

This replaces the prescribed cap NORMAL pressure with unilateral penalty contact on a rigid 15 mm cylinder: p = k_n⟨R − r⟩, k_n = 200 N/mm³, along the current radial direction, on every bore node. So the cap can push wherever the bore touches, including the free arcs, and nowhere it lifts.
- Kept as prescribed: strap, jaw, and cap friction tractions, plus the same stick springs and pins.
- The designed liner (rest bore ~7.1 mm) has to be slipped onto the cap. The cap radius ramps from just inside the rest bore up to 7.5 together with the load.
- Load-stepped Newton: 20 steps, 7–11 iterations per step, residual 1e-12 at each step. Designed 843 s, naive 372 s.

| | naive | designed |
|---|---|---|
| bore max gap / RMS (best-centred) | 0.039 / 0.011 mm | 0.005 / 0.007 mm |
| area lifted > 0.05 mm | 0 % | 0 % |
| max penetration (penalty, ≈ p/k_n) | 0.030 mm | 0.021 mm |
| max deviation from the target liner | 0.448 mm | 0.021 mm |
| cap normal force total (design reaction 285.7 N) | 267.8 N | 285.4 N |
| of which on the free arcs / under the jaw flanks | 10.3 / 111.3 N | 8.1 / 119.6 N |
| contact area fraction of the bore | 81 % | 85 % |
| stick-spring force, bore + strap/jaw | 91.8 + 64.9 N | 1.8 + 1.1 N |

So the benefit survives a contact model. The designed liner lands on the intended shape and the intended pressure distribution to about the penalty penetration, with no stick forces. The naive liner is held on the cap by friction and strap shear the design does not count on. But **neither liner lifts off under contact**, so "the naive liner gaps 0.7 mm" is true only for the prescribed-pressure idealization.

## Skipped

- **The 20 mm-cap scenario.** It needs a +33 % hoop stretch onto a larger cap, with contact and the larger wrap angle. That is a different, large-strain contact problem and was not run.
- **A rest shape with struts thickened to 0.8 mm** (re-design loop). Not done.
- **A mesh-convergence study of the bore metrics beyond one refinement.** One check at h = 0.34 (136,497 tets): shape change 1.12 vs 1.09 mm, bore fit radius 7.097 vs 7.110, wall 2.98–3.51 vs 2.97–3.51, minimum strut 0.684 vs 0.693 mm, 1 ANM step (21.8 s). These agree within about 3 %.

## Limitations (read before printing)

- **Linear tets at ν = 0.45** are a little stiff in bending: thin struts with only 2–4 layers. Absolute deformations are probably a few percent low.
- **The material is isotropic, PROVISIONAL TPU** (datasheet E). Printed TPU is anisotropic and rate-dependent, and the neo-Hookean model has no Mullins effect or creep. The real rest shape scales roughly with 1/E.
- **The loads are prescribed, not computed.** The contact check covers only the cap normal pressure.
  - The strap is a traction field, not a body.
  - The jaw is two cosine patches with assumed widths.
  - The cap reaction is a least-work choice among infinitely many admissible reactions. A different admissible choice gives a different X. The contact check shows how much this matters.
- **One design point only:** C01, 15 mm cap, μ = 0.5 dry, at the SF 1.5 slip design load.
  - At the working 0.40 N·m the strap tension is 2/3 of this, so the liner will not land exactly on the cap. It is exact only at this load.
  - With lotion (μ 0.15) the tensions are about 2× higher.
- **A single cap size.** The liner is meant to fit 15–35 mm caps. This design applies to the 15 mm cap only. The same rest shape on a 20 mm cap was not checked.
- **Path dependence and friction history** (stick-then-slip as the strap tightens) are not modelled. The forward checks use stick springs as stabilizers.
- **The real liner is unstable under purely prescribed loads.** It relies on friction and strap contact for stability. This is real physics worth checking on a printed part: watch for strut "rolling" under the jaw flanks.

## How to rerun

```bash
cd lattice-kit/sim/anm_liner
../../../../fenicsx-sim/env/bin/python make_mesh.py 0.4      # CAD (bore 15) -> liner_target.step, mesh.npz   (~10 s)
/usr/bin/python3 setup_loads.py                                # loads.npz/.json: capstan + least-work cap reaction (~2 min)
/usr/bin/python3 run_anm.py                                    # anm_result.npz/.json: ANM inverse + polish (~25 s)
/usr/bin/python3 verify.py                                     # verify.npz/.json: PK1 check, forward from X, control, naive (~4 min)
/usr/bin/python3 rest_shape.py                                 # rest_shape.json/.npz + ../../cad/out/liner_anm.stl
/usr/bin/python3 stability.py                                  # stability.json: buckling factors (~4 min)
/usr/bin/python3 contact_check.py                              # contact_check.json/.npz (~20 min)
/usr/bin/python3 contact_post.py                               # stick / contact-force breakdown -> contact_check.json
/usr/bin/python3 figures.py                                    # ../../figures/anm_liner_*.png
```

Files:
- `common.py`: mesh/loads/pins/model/metrics/stick springs.
- `anm.py`: the reproduction's solver, a copy.
- The rest are the step scripts listed above.
- Results are `.npz` (arrays) and `.json` (numbers). The `.npz` files are not in git (about 19 MB); rerun the steps above to regenerate them.
- `liner_anm.stl` is the rest surface after Kabsch alignment to the target frame, 49,350 triangles. It is a mesh, not a B-rep. To make a STEP, rebuild it in CAD from the description above.
