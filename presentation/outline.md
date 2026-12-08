---
title: A Cam-Ring Cap Opener Designed from a Person's List of Caps
members: Krishna Parvataneni, Kathleen Zhang
course: 6.4420 Computational Design and Fabrication
date: December 10, 2026
figure: figures/ring_search_lotion_h16_B_28_iso.png
---

## Motivation
items: motivation
seconds: 40
figure: figures/caps.png
text:
- **6 of 14** older women: package not opened
- Lotion on the cap: less friction
- Openers today: squeeze and turn at once
notes:
Small twist caps on serums, lotions and jars are hard to open with weak or painful hands. In Giordani's 2019 study, 6 of 14 older women could not open the hardest package within 60 seconds (giordani2019 p. 68). Lotion on the cap lowers friction. Today's aids are rubber pads or fixed jaws: the hand has to squeeze and turn at the same time, and a jaw fits one size. On the right are the 11 caps we design for, to scale: 15 to 35 mm, opening torque 0.4 to 1.2 N m. They are a planning set of typical sizes with torques interpolated from a closures dataset, not one person's measured shelf. Our opener is a ring of lobes: you push a lever, the lobes wedge onto the cap, and the push itself makes the grip.

## Problem statement: input and output
items: problem, input-output
seconds: 50
math: \max_{x \in X}\; \#\{\mathrm{caps\ served}\} \quad \mathrm{s.t.}\quad \mathrm{lock},\ \mathrm{no\ yield\ at}\ 1.5\,\tau,\ F_{push} \leq 22.2\,\mathrm{N}
flow:
- in: Caps: diameter, height, torque
- in: Friction, push limit
- box: Contact law + exhaustive search
- out: Ring: radius, lobe sets
- out: STEP parts, FEA check
notes:
Given a person's caps - diameter, height and opening torque - the friction between lobe and cap, and a push limit of 22.2 N at an 80 mm lever (Arthritis Foundation guide, under 5 lbf, af2024bottles p. 4), find the ring that serves the most caps. Served means the lobes lock, they do not yield at 1.5 times the opening torque, the parts fit on one plate pair and the lobes fit under the cap. Output: the ring radius, lobe sets with counts and heights, printable STEP parts and an FEA check of every served cap. Our test case: 11 caps, 15 to 35 mm, with lotion, friction 0.15. Ties are broken in order by fewest lobe sets, up to 1 mm spare height, then the smallest ring; the search is exhaustive, so there is no evaluation budget to set.

## State of the art
items: sota
seconds: 55
table:
| Prior work | Grip | Ours differs |
| Makers Making Change 2022 | Squeeze jaw | 0 of 11 caps |
| Wolniakowski, JIRS 2017 | Robot fingers | Friction lock |
| Park, Front. Bioeng. 2023 | Orthosis | Cap list input |
| Bonney, SIAM Rev. 1998 | Cam spiral | Around a cap |
notes:
The closest open design is the Makers Making Change Bottle Opener (mmc2022bottle): a printed C-shaped jaw you squeeze, five sizes. No published opener reports caps served on a cap set, so we scored it in our model: its design rationale predicts 0.29 mm of jaw closure per mm of squeeze, our 2D FEA gives 0.14, and closing its 1 mm clearance alone takes about 24 N of squeeze, so it serves none of our 11 caps. Wolniakowski et al. 2017 optimize robot gripper fingers for an object with dynamic grasp simulation; Park and Park 2023 personalize a printed hand orthosis for one stroke survivor. Like them we design for one person's objects, but our objects are a list of caps and the failure is contact yield of a printed lobe. The lobe shape comes from climbing cams (Jardine 1980 patent; Bonney et al. 1998 derive the log spiral): it locks when tan alpha is below the friction coefficient.

## Design representation: a ring of lobe sets
items: representation
seconds: 50
figure: figures/representation.png
notes:
One lobe is a log spiral about its pivot P on a circle of radius r_o. Its contact normal makes the same angle alpha with PC at every cap size, so the tangential-to-normal force ratio is tan alpha everywhere, and it locks if tan alpha is at most mu. We design at tan alpha = mu / 1.2: 7.1 degrees with lotion. So the angle is fixed by friction. A ring is then the pivot radius plus up to three lobe sets; each set serves a run of neighbouring caps with its own lobe count and height. Right: the three sets of the ring we found.

## Design space: 1.41 million rings
items: design-space
seconds: 45
figure: figures/gallery.png | Radius 28-38 mm, 1-3 sets, 3-6 lobes: 23.5 % feasible
notes:
Variables: pivot radius 28 to 38 mm in 0.5 mm steps; up to 3 sets, each a run of the caps sorted by size; 3 to 6 lobes per set; body height 6 to 16 mm. That is 1,413,720 raw designs. Constraints: lobe swing at most 130 degrees, lobes at least 1 mm apart on every cap, all sets' pivot holes at least 7.5 mm apart on one plate, posts clear of every set. 23.5 % of uniform samples are feasible. Here are 12 feasible ones drawn at random, with how many caps each serves with lotion: mostly 1 or 2.

## Design to performance: FEA and a contact law
items: mapping
seconds: 50
flow:
- in: Ring, cap
- box: 2D contact FEA (281 runs)
- box: Law f = k R_eff
- out: Lobe height needed
figure: figures/model_checks.png
notes:
The forward model is 2D plane-stress contact FEA in DOLFINx: a PLA lobe pinned at its pivot, a rigid cap, penalty contact with Coulomb friction. It gives lock or slip and the torque at first yield (40 MPa). Verified: mesh refinement within 1 %, three lobes meshed equal one lobe, T/N matches tan alpha to 0.4 %. One run takes 8 to 15 minutes, too slow to search. So we fit a line-contact law: force per mm at first yield = k times the effective radius of cap and lobe. Left: 281 FEA runs, 1.8 % rms error. Right: every lock test falls on the right side of tan alpha = mu.

## Performance objectives: caps served
items: objectives
seconds: 40
figure: figures/constraints.png
notes:
Each lobe must carry N = 1.5 tau / (n R tan alpha). The law turns that into a lobe height. A cap is served if that height plus the 1 mm lead-in fits under the cap height minus 1 mm and under 16 mm. Same as report Eq. 9: a lexicographic objective, no budget limit needed because the search is exhaustive (6,397 candidates). Objective, in order: most caps served, then fewest sets, then up to 1 mm spare height, then smallest ring. This plot is the final ring: blue bars are served caps under their black limits. C04 and C05 are 10 mm pump locks: even 6 lobes need more than the 9 mm they leave.

## Inverse design: exhaustive search
items: inverse-design
seconds: 50
pseudocode:
  Input: caps, friction mu, contact law
  alpha <- atan(mu / 1.2)
  for each ring radius r_o
    for each run of caps and lobe count
      keep it if lobes clear and both end caps fit
    combine up to 3 runs whose holes fit one plate
  rank by caps, sets, spare height, ring size
  Output: best ring, STEP parts, 3D overlap check
notes:
Most variables are discrete, there are no gradients and the law takes microseconds, so we enumerate. Two prunings keep it exact: stop adding lobes at the first count that collides, and keep a run only if its end caps are served. For lotion it ranks 6,397 candidates in 66 seconds on a laptop. Then it builds the CAD and checks every lobe pose in 3D for overlaps with lobes, plates, posts and cap.

## Results: 7 of 11 caps with lotion
items: results
seconds: 55
figure: figures/ring_search_lotion_h16_B_28_top.png | Set B: 5 lobes on the 28 mm cap
figure: figures/fea_check.png | FEA check: 7 of 7 lock
notes:
The ring: pivot radius 38 mm; set A, 4 lobes of 15.4 mm for the 18 and 20 mm caps; set B, 5 lobes for 28 to 30 mm; set C, 6 lobes for 32 and 35 mm. It serves 7 of 11 with lotion, 1 mm spare height, push 9 to 21.7 N. The 3D check passes all 12 poses. We re-ran the contact FEA on every served cap: all 7 lock, first yield at 1.16 to 1.23 times design torque, law within 2 %. Dry, the tool serves all 11.

## Results: random search and robustness
items: results
seconds: 40
figure: figures/convergence.png
figure: figures/sensitivity.png
notes:
Left: random sampling with the same budget, 20 seeds: median 5 caps, 6 at best, never 7. Right: sensitivity of the margin, first-yield over opening torque. Torque plus or minus 20 %, PLA 20 % weaker, 0.3 mm print error: every case still opens all 7 without yield. Friction is the cliff: at 0.13 nothing changes, at 0.12 every lobe slips. So the first thing to measure is lotion friction on printed PLA.

## Comparison to the state of the art
items: comparison
seconds: 55
figure: figures/comparison.png
notes:
Same caps, same limits, same scoring. The MMC opener and a rubber pad serve none: the hand must squeeze hard enough for friction to carry the torque, and lotion cuts friction. Our earlier sizing rules serve 3. Bayesian optimization and an LLM proposer on the FEA reached 6 and 7 in their own models but 4 once the parts had to fit one plate and the lead-in was not load-bearing. A GP screen with those rules found a 7-cap ring with 32 FEA runs. The exhaustive search finds the same layout with no FEA at search time: the gain came from the right design space and a physical law, not a cleverer optimizer.

## Conclusions and future work
items: conclusions, future-work
seconds: 40
figure: figures/ring_search_lotion_h16_B_28_iso.png
text:
- 7 of 11 caps with lotion, FEA-checked
- Measure lotion friction on PLA
- Print and test the ring
notes:
From a person's caps the tool designs a printable ring in about a minute; with lotion it serves 7 of 11 caps, against 3 for the rules and 5 for random search, and the FEA confirms all 7. Limits: nothing printed yet; friction 0.15 is an estimate and below 0.125 the lobes slip; C04 and C05 need another opener type. Next: measure lotion friction on printed PLA, print the ring and test C02, C03 and C07 to C11 with a torque gauge, and add a TPU face as a design variable.

# Backup

## Ablations
table:
| Variant | Caps served (full model) | Spare (mm) |
| Full search | 7 | 0.99 |
| Ring radius fixed at 32 mm | 6 | 0.05 |
| At most 2 lobe sets | 6 | 0.74 |
| Law without lobe curvature | 1 | 0.06 |
notes:
More rows in the report table: one set 4; one lobe count for all sets 6; 3 to 5 lobes 7 with 0.74 spare; lead-in counted as bearing 0; no 1.1 margin 0. The model ablations show the optimizer exploits any model error.

## FEA verification
text:
- Mesh refined twice: under 1 % change
- Penalty x3: −6.8 %
- T/N 0.2438 vs tan α 0.2447
notes:
Mesh 0.08 / 0.04 / 0.02 mm gave 1.573 / 1.563 / 1.576 N m; three lobes meshed equal one lobe (1.5731). From the FEA verification runs (DESIGN_HISTORY rows 6, 13, 14).
