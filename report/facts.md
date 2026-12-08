# Facts for the report and the talk

Paths are relative to `accessible-cosmetic-packaging/`. LK = `lattice-kit/`.

## Motivation
- 6 of 14 older women (42.85 %) could not open the hardest cosmetic package (package 01) in Giordani's test; packages 02 and 03: all opened. `related-work/papers/giordani2019.pdf` p. 68 (sec. 4.4.3).
- Push limit 22.2 N: Arthritis Foundation Bottles & Bases guide asks for less than 5.0 lbf for multi-finger or palm operation. `af2024bottles.pdf` p. 4.

## Problem
Given a person's caps (diameter d_i, height h_i, opening torque tau_i), the friction mu between lobe and cap and a push limit F_max, find the cam ring (pivot-circle radius r_o, up to 3 lobe sets, lobes per set, body heights) that serves the most caps, subject to lock, no PLA yield at 1.5x opening torque (with 1.1 contact margin), lobe clearance, swing <= 130 deg, one plate pair with holes >= 7.5 mm apart, body <= cap height - 1 mm and <= 16 mm, push <= 22.2 N at an 80 mm lever.

## Inputs (LK/data/containers.csv)
11 twist caps C01-C11, 15-35 mm diameter, 10-22 mm tall, planning opening torque 0.40-1.16 N m (mid), 0.61-1.72 (high), from the closures dataset (LK/data/datasets/closures.csv; interpolated by diameter). mu lotion 0.15 (range 0.10-0.22), dry 0.5: literature proxies, no direct test (LK/data/friction_literature.csv).

## Representation and design space (LK/design_tool/opener_designer.py, study_search.py)
- alpha = atan(mu/1.2): lotion 7.125 deg, tan 0.125; dry 22.6 deg.
- r_o in 28-38 mm step 0.5 (21 values); sets = contiguous runs of caps sorted by diameter, <= 3 sets, caps may be left out; 3-6 lobes per set; body height in the window.
- Raw space 1,413,720 designs; 23.5 % feasible under uniform sampling (random_baseline.json).
- Exhaustive search ranks 6,397 candidates in 66 s (ablations.json).

## Mapping
- Contact FEA: DOLFINx 0.9 + gmsh, 2D plane stress, PLA E 2900 MPa, nu 0.35, yield 40 MPa, penalty contact 1e5, regularized Coulomb (eps 5e-4), rigid cap, about 5-15 min per case (443-898 s for the final ring's checks; derived_numbers.json).
- Verification: mesh 0.08/0.04/0.02 mm -> 1.573/1.563/1.576 N m; penalty x3 -> -6.8 %; all 3 lobes = one lobe (1.5731); seating moment x2 -> -0.4 %; T/N 0.2438 vs tan alpha 0.2447. Lock tests: 22.6 deg mu 0.45 lock, 0.40 slip; 13.75 deg mu 0.5 lock; 30 deg slip; 8 deg mu 0.15 lock.
- Law f = k R_eff, R_eff = 1/(1/R + 1/D), k = 2.125 - 0.0416 alpha - 0.00052 (alpha - 7)(r_o - 32) N/mm^2, fitted to 281 FEA runs, 1.8 % rms (LK/DESIGN_HISTORY.md rows 13-14). Fit in R alone: 8 % rms.

## Result (LK/design_tool/out/search_lotion_h16/)
- r_o 38 mm. A: C02,C03, 4 lobes, 15.4 mm. B: C07-C09, 5 lobes, 12.8 mm. C: C10,C11, 6 lobes, 10.4 mm. Spare 0.99 mm. Push 9-21.7 N at 80 mm.
- FEA (fea_check.json): 7 of 7 lock; first yield 1.16-1.23x design torque; law vs FEA -2.0 to +0.2 % (derived_numbers.json).
- 3D check (assembly_check.json): 12 of 12 poses clear.
- Dry: earlier search ring (out/search_dry, r_o 37, one set of 4 lobes of 8.7 mm) 11 of 11, FEA 1.15-1.38x; dry_ro28 ring FEA 1.25-1.42x.

## Baselines and comparison
- Sizing rules: 3. BO 141 FEA: 6 as run, 4 buildable. LLM 70 FEA: 7 as run, 4 buildable. GP screen S6 (32 FEA + 32,248 GP screens): 7. Exhaustive: 7, 0 FEA at search time.
- MMC opener 0/11; rubber pad 0/11; toggle clamp 11/11 lotion (closed form + 2D FEA, needs per-container jaw setting).
- Random search (20 seeds, 6400 evals): see LK/data/study/random_baseline.json.

## Ablations (LK/data/study/ablations.json): see table in 07-ablations.tex.

## Sim-to-real (LK/data/study/sensitivity_h16.json)
Margin = first-yield torque / opening torque. Nominal 1.73-1.85. mu 0.12: slips (0/7). mu 0.13, 0.20: as nominal. Torque +20 %: 1.44-1.54; -20 %: 2.16-2.31; high estimate: 1.17-1.24. PLA -20 %: 1.39-1.48; -10 %: 1.56-1.66. Body -0.3 mm: 1.70-1.79; +0.3: 1.77-1.90. Law at worst residual (-9.3 %, computed in study_search.py): 1.57-1.67. Nothing has been printed or measured.
