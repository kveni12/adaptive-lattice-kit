# Simulation brief: Adaptive Lattice Kit (sim-pick)

Problem, from the proposal: a 3D-printed TPU lattice sleeve that is compliant around the circumference (to fit caps
of 12 to 60 mm) and stiff in torsion (so the wings drive the cap). The proposal plans a FEniCSx study of that
trade-off.

## Recommendation
**Use: nonlinear (hyperelastic) FEA in two tiers.** First, a small-strain FEniCSx study of a periodic unit cell to rank
cell geometries by stiffness anisotropy. Second, a large-deformation sleeve-on-cap model with frictional contact for the
3 to 5 best cells (confidence: medium). Also: FEBio for the second tier if writing frictional contact in FEniCSx
becomes the bottleneck. Hand estimate: **do it first.** It already shows that one sleeve cannot cover 12 to 60 mm.

## Why this one
- The metric is a stiffness ratio plus a slip limit. Both are solid mechanics, quasi-static, with no dynamics.
- TPU stretched by tens of percent is hyperelastic, so linear FEA is only good for ranking cells.
- Many cell variants and few finalists: a cheap tier for the sweep and an expensive tier for the winners.

## Hand estimate first
**Grip needed to avoid slip** (friction torque T = μ·p·2πr²h, cap height h = 15 mm assumed):

| Case | Required contact pressure p |
|---|---|
| 16 mm cap, 0.3 N·m, dry μ = 0.5 | **99 kPa** |
| 16 mm cap, 0.3 N·m, lotion μ = 0.2 (my guess) | **249 kPa** |
| 60 mm jar, 1.1 N·m, μ = 0.5 to 0.2 | **26 to 65 kPa** |

For the 16 mm cap, a 3 mm sleeve wall needs a hoop stress of about **0.33 to 0.82 MPa** (thin-wall formula, p·D/2t). D/t is about 6, so this is rough (Lamé or FEA would be needed to refine it).

**Strain range:** for a single sleeve with an 11 mm rest bore:
- A 12 mm cap stretches it **9%**, which produces almost no grip.
- A 60 mm jar stretches it **445%**, which is near or beyond typical TPU elongation at break (check the datasheet).

**Decision:** split the range into **3 size bands of about 1.6 to 1.7× each** (for example 12 to 20, 20 to 34 and 34 to 60 mm), or add an active clamp (strap or cam). Then run the simulation within one band.

**Lever:** the 25 mm wing needs **12 N** of push (the proposal's figure is confirmed), and 45 mm wings on a 60 mm jar at 1.1 N·m need 24 N.

## Setup brief
- **Solver and tool:**
  - FEniCSx: conda or Docker on macOS, check the current docs. https://fenicsproject.org · https://docs.fenicsproject.org/dolfinx/main/python/
  - FEBio: installer, MIT licence, free login needed. https://febio.org · https://help.febio.org/
- **Tier 1, unit cell:**
  - Periodic boundary conditions on one cell, linear elastic.
  - Apply unit hoop strain, unit shear strain and unit radial compression to get the effective hoop stiffness E_θ, the shear stiffness G_θz and their ratio.
  - Sweep strut angle, thickness and cell aspect.
- **Tier 2, full sleeve:**
  - Neo-Hookean TPU sleeve, slid over a rigid cylinder at the smallest and largest cap in the band.
  - Apply the torque at the wings in 10 to 20 load steps.
  - Use Coulomb friction μ = 0.5 and 0.2.
- **Starting values:**
  - Take the shear modulus from your own tensile test of printed TPU, not from Shore hardness. Printed lattices are also anisotropic.
  - Use quadratic elements with at least 3 through each strut.
- **Expected cost (rough, my estimate):** about 60 unit cells × 1 min ≈ 1 h, and 10 sleeve runs × 30 min ≈ 5 h. Both fit a laptop.
- **Verify:**
  - At small strain the sleeve model should match the unit-cell stiffness.
  - The reaction torque should equal the applied torque.
  - Compare the measured fit force and slip torque on one printed sleeve.
- **What to report:**
  - **Slip torque at the smallest cap in each band versus 0.3 to 1.1 N·m**, dry and with lotion.
  - The wing rotation at that torque, and peak strain versus the elongation limit.
- **Traps:**
  - "Fraction of torque reaching the cap" is not the right metric. In statics, all of the torque reaches the cap until the sleeve slips, so compliance only shows up as wind-up angle and wing bending. Measure slip torque and twist angle instead.
  - Self-contact of struts.
  - Newton failure at large strain: use smaller load steps.

## Not this
- One linear model of the whole sleeve: it misses grip, which is nonlinear contact.
- A rigid-body or soft-robot engine: speed over accuracy, and no stress.

## Derivatives
A few cell parameters and about 60 cheap runs make a parameter sweep enough. Use an adjoint (Firedrake) only if you move
to topology optimisation of the cell.

## Assumptions, and what would change my answer
- Cap height 15 mm, lotion μ about 0.2, and 0.3 N·m for small caps. A measured μ below 0.15 would favour a textured or clamped inner surface over more squeeze.
- If your torque measurements (evaluation step 1) all fall under about 0.3 N·m, the grip requirement roughly halves.
- If you insist on one size for 12 to 60 mm, the design problem becomes a clamp mechanism, not a lattice.

## Paste this to Claude to build the first model
```text
Using FEniCSx, build a periodic unit cell of a TPU lattice (strut angle, thickness and cell aspect as parameters),
linear elastic with E from my tensile test. Apply unit hoop strain, axial-hoop shear and radial compression,
report effective E_theta, G_theta_z and their ratio, and sweep 3 parameters over about 60 cells. Then, for the best 3,
build a neo-Hookean sleeve on a rigid 12 mm and 20 mm cylinder with Coulomb friction mu = 0.5 and 0.2, ramp wing torque
to slip, and report slip torque, wing rotation and peak strain against 0.3 N.m and a 99 to 249 kPa grip estimate.
```
