---
title: A Cam-Ring Cap Opener Designed from a Person's List of Caps
members: Krishna Parvataneni, Kathleen Zhang
course: 6.4420 / 6.8420 Computational Design and Fabrication
date: December 10, 2026
figure: figures/ring_search_lotion_h16_B_28_iso.png
---

## Motivation: lotion makes small caps hard to open
items: motivation
seconds: 40
figure: figures/caps.png
text:
- **6 of 14** older women: package not opened
- Lotion on the cap: less friction
- Openers today: squeeze and turn at once
notes:
(Krishna) Small twist caps on serums, lotions and jars are hard to open with weak or painful hands. In Giordani's 2019 study, 6 of 14 older women gave up on the hardest package (giordani2019 pp. 68-69). Lotion on the cap lowers friction. Today's aids are rubber pads or fixed jaws: the hand has to squeeze and turn at the same time, and a jaw fits one size. On the right are the 11 caps we design for, to scale: 15 to 35 mm, opening torque 0.40 to 1.16 N m. They are a planning set of typical sizes with torques interpolated from a closures dataset, not one person's measured shelf. Our opener is a ring of lobes: you push a lever, the lobes wedge onto the cap, and the push itself makes the grip.

## Problem statement: input and output
items: problem, input-output
seconds: 50
math: \max_{x \in X}\; \#\{\mathrm{caps\ served}\} \quad \mathrm{s.t.}\quad \mathrm{lock},\ \mathrm{no\ yield\ at}\ 1.5\,\tau,\ F_{push} \leq 22.2\,\mathrm{N},\ \mathrm{parts\ fit}
flow:
- in: Caps: diameter, height
- in: Fixed: torque from diameter, friction, push limit
- box: Contact law + exhaustive search
- out: Ring: radius, lobe sets
- out: STEP parts, FEA check
notes:
(Krishna) The input is a person's caps: diameter and height. The rest is fixed, not guessed by the user: opening torque is estimated from diameter with a supplier's torque table; friction is 0.15 with lotion, from published polymer data; and a push limit of 22.2 N at an 80 mm lever is the Arthritis Foundation's under 5 lbf (af2024bottles p. 7). We find the ring that serves the most caps: the lobes lock, do not yield at 1.5 times the opening torque, and the parts fit. Output: ring radius, lobe sets, STEP parts and an FEA check of every served cap. Our test case: 11 caps, 15 to 35 mm, with lotion, friction 0.15.

## State of the art: no opener grips by itself
items: sota
seconds: 55
table:
| Prior work | Grip | Our 11 caps |
| Makers Making Change 2022 | Squeeze jaw | 0 served |
| Wolniakowski, JIRS 2017 | Robot fingers | Not a cap tool |
| Park, Front. Bioeng. 2023 | Orthosis | Not a cap tool |
| Bonney, SIAM Rev. 1998 | Cam spiral | Gives lock rule |
notes:
(Krishna) The closest open design is the Makers Making Change Bottle Opener (mmc2022bottle): a printed C-shaped jaw you squeeze, five sizes. No published opener reports caps served, so we scored it in our model: closing its 1 mm clearance alone takes about 23 N of squeeze, so it serves none of our 11 caps. Wolniakowski et al. 2017 optimize robot gripper fingers for an object with dynamic grasp simulation; Park and Park 2023 personalize a printed hand orthosis to each user, tested with ten stroke survivors. Like them we design for one person's objects, but our objects are a list of caps and the failure is contact yield of a printed lobe. The lobe shape comes from climbing cams (Jardine 1980 patent: constant contact angle; Bonney et al. 1998 derive the log spiral): it locks when tan alpha is below the friction coefficient.

## Design representation: a ring of lobe sets
items: representation
seconds: 50
figure: figures/representation.png
notes:
(Krishna) One lobe is a log spiral about its pivot P on a circle of radius r_o. Its contact normal makes the same angle alpha with PC at every cap size, so the tangential-to-normal force ratio is tan alpha everywhere, and it locks if tan alpha is at most mu. We design at tan alpha = mu / 1.2: 7.1 degrees with lotion. So the angle is fixed by friction. A ring is then the pivot radius plus up to three lobe sets; each set serves a run of neighbouring caps with its own lobe count and height. Right: the three sets of the ring we found.

## Design space: 4.28 million rings
items: design-space
seconds: 45
figure: figures/gallery.png
text:
- Radius 28 to 38 mm
- 1 to 3 sets, 3 to 6 lobes
- Body height 6 to 16 mm
- 4.28 M rings, 24.4 % feasible
notes:
(Krishna) Variables: pivot radius 28 to 38 mm in 0.5 mm steps; up to 3 sets, each a run of the caps sorted by size; 3 to 6 lobes per set; body height 6 to 16 mm. That is 4,281,816 raw designs. Constraints: lobe swing at most 130 degrees, lobes at least 1 mm apart on every cap, all sets' pivot holes at least 7.5 mm apart on one plate, posts clear of every set. 24.4 % of uniform samples are feasible. Here are 12 feasible ones drawn at random, with how many caps each serves with lotion: mostly 1 or 2.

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
(Krishna) The forward model is 2D plane-stress contact FEA in DOLFINx: a PLA lobe pinned at its pivot, a rigid cap, penalty contact with Coulomb friction. It gives lock or slip and the torque at first yield (40 MPa). Verified: mesh refinement within 1 %, three lobes meshed equal one lobe, T/N matches tan alpha to 0.4 %. One run takes 5 to 15 minutes, too slow to search. So we fit a line-contact law: force per mm at first yield = k times the effective radius of cap and lobe. Left: 281 FEA runs, 1.8 % rms error. Right: every lock test falls on the right side of tan alpha = mu.

## Performance objectives: caps served
items: objectives
seconds: 40
figure: figures/constraints_slide.png
text:
- Maximize caps served
- Lock: tan α ≤ μ
- No yield at 1.5 × torque
- Push ≤ 22.2 N
notes:
(Krishna) Each lobe must carry N = 1.5 tau / (n R tan alpha). The law turns that into a lobe height. A cap is served if that height plus the 1 mm lead-in fits under the cap height minus 1 mm and under 16 mm. Objective, in order: most caps served, then fewest sets, then up to 1 mm spare height, then smallest ring. This plot is the final ring: blue bars are served caps, each under its black limit. C04 and C05 are 10 mm pump locks: even 6 lobes need more than the 9 mm they leave. C01 and C06 fit by height but would each need a set of their own, and a ring holds at most three sets on one plate.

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
(Kathleen) Most variables are discrete, there are no gradients and the law takes microseconds, so we enumerate. Two prunings keep it exact: stop adding lobes at the first count that collides, and keep a run only if its end caps are served. For lotion it ranks 6,397 candidates in 66 seconds on a laptop. Why search beats the sizing rules: the rules size each cap's lobes on their own and then group them greedily, giving 3 caps; the search chooses the ring radius, the grouping and the lobe counts together, so a larger ring lets more caps share a set: 7 caps. Then it builds the CAD and checks every lobe pose in 3D for overlaps with lobes, plates, posts and cap.

## Results: 7 of 11 caps, checked by FEA
items: results
seconds: 55
figure: figures/ring_search_lotion_h16_B_28_top.png | Set B, 5 lobes, 28 mm cap: 1 of 3 sets
text:
- 7 of 11 caps, push ≤ 21.7 N
- FEA: 7 of 7 lock
- Yield at ≥ 1.16 × design torque
notes:
(Kathleen) The ring: pivot radius 38 mm; set A, 4 lobes of 15.4 mm for the 18 and 20 mm caps; set B, 5 lobes for 28 to 30 mm; set C, 6 lobes for 32 and 35 mm; the picture shows set B on the 28 mm cap. Together the three sets serve 7 of 11 with lotion, 0.99 mm spare height, push 9 to 21.7 N. We re-ran the contact FEA on every served cap: all 7 lock, first yield at 1.16 to 1.23 times design torque, law within 2 %.

## Results: random search and robustness
items: results
seconds: 40
figure: figures/convergence.png | Random search, 20 seeds
figure: figures/sensitivity.png | Margin when inputs change
notes:
(Kathleen) Left: random sampling with the same budget, 20 seeds: median 6 caps, never 7. Right: sensitivity of the margin, first-yield over opening torque. Torque plus or minus 20 %, PLA 20 % weaker, 0.3 mm print error: every case still opens all 7 without yield. Friction is the cliff: at 0.13 nothing changes, at 0.12 every lobe slips.

## Comparison: same caps, same limits
items: comparison
seconds: 55
figure: figures/comparison_slide.png
text:
- Sizing rules 3, random 6
- BO, LLM on FEA: 4
- GP screen: 7, 32 FEA runs
- Ours: 7, no FEA in search
notes:
(Kathleen) Same caps, same limits, same scoring. The MMC opener and a rubber pad serve none: the hand must squeeze hard enough for friction to carry the torque, and lotion cuts friction. Our earlier sizing rules serve 3. Bayesian optimization and an LLM proposer on the FEA reached 6 and 7 in their own models but 4 once the parts had to fit one plate and the lead-in was not load-bearing. A GP screen with those rules found a 7-cap ring with 32 FEA runs. The exhaustive search finds the same layout with no FEA at search time: the gain came from the right design space and a physical law, not a cleverer optimizer.

## Conclusions and future work
items: conclusions, future-work
seconds: 40
figure: figures/ring_search_lotion_h16_B_28_iso.png | Set B on a 28 mm cap: 1 of 3 sets
text:
- 7 of 11 caps with lotion
- Needs friction ≥ 0.13 (FEA; 0.125 rule)
- Next: measure friction, print, test
notes:
(Kathleen) From a person's caps the tool designs a printable ring in about a minute; with lotion it serves 7 of 11 caps, against 3 for the rules and 6 for random search, and the FEA confirms all 7. Limits: nothing printed yet; friction 0.15 is an estimate, and below 0.13 by the FEA force ratio, 0.125 by the lock rule, the lobes slip; C04 and C05 need another opener type. Next: measure lotion friction on printed PLA, print the ring and test C02, C03 and C07 to C11 with a torque gauge, and add a TPU face as a design variable.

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

## FEA verification: all 7 served caps
figure: figures/fea_check.png
text:
- 7 of 7 lock
- First yield 1.16 to 1.23 × design torque
- Law within 2 %
- Mesh: under 1 % change
notes:
Every served cap re-run in the contact FEA with the ring's own geometry: all lock, first yield 1.16 to 1.23 times the design torque, the contact law within -2.0 to +0.2 %. Model checks: penalty x3 gives -6.8 % (why we size with a 1.1 margin); T/N 0.2438 against tan alpha 0.2447. Mesh 0.08 / 0.04 / 0.02 mm gave 1.573 / 1.563 / 1.576 N m; three lobes meshed equal one lobe (1.5731). From the FEA verification runs (DESIGN_HISTORY rows 6, 13, 14).

## Friction: what a simulation can tell us
figure: figures/friction_robust.png
text:
- Lock is static: no film
- Squeeze film < roughness in 0.46 s
- Boundary: 0.10 to 0.22 [Stoimenov; Ptak]
- Grip down to 0.105: 5 caps
notes:
A friction coefficient cannot be predicted for an unknown lotion on printed PLA without a measurement. What we can simulate is the regime. The lock is static, so no lotion is dragged into the contact. A Reynolds squeeze-film model of the Hertz contact, with the formulas from Hamrock's NASA lubrication text (1991), over 432 combinations of load, viscosity, speed and roughness, thins the film below the surface roughness within 0.46 s every time. So the grip is boundary friction, the regime of the published data behind our 0.10 to 0.22 range: printed PLA on steel, dry and oiled (Stoimenov et al. 2024), and polymer pairs, dry and lubricated (Ptak et al. 2023). Instead of betting on one value, we re-ran the search for rings that must grip down to a given friction: down to 0.10, the bottom of the range, it serves 5 caps, and the FEA confirms all 5 lock (force ratio 0.103 to 0.105, so it grips down to about 0.105) without yield; our ring grips down to 0.125 by the rule, about 0.13 by the same FEA measure, and serves 7.

## Limitations
text:
- Nothing printed or measured yet
- Friction 0.15 is an estimate
- Caps: a planning set, not one shelf
- C04, C05: pump locks, need another tool
notes:
Every number in the talk comes from the model and the FEA. Below friction of about 0.13 (0.125 by the lock rule) the lobes slip, so the measurement of lotion on printed PLA decides whether the ring works. The 11 caps are typical sizes with interpolated torques. The two pump locks leave 9 mm under the cap, less than even 6 lobes need.

## AI tools: what they did, how we checked
text:
- Claude Code: helped write, debug code
- An LLM proposer: a baseline, 4 caps
- Check: FEA re-run on all 7 caps
- Check: mesh, penalty, T/N tests
notes:
We used Claude Code to help write and debug the search, the FEA scripts, the CAD and the figures. An LLM that proposed designs from FEA results is one of our baselines, not our method. We checked the code with the FEA on every served cap, with mesh refinement, with a stiffer contact penalty, and by comparing the tangential-to-normal force ratio with tan alpha.

## References (1 of 3)
text:
- Giordani, MSc thesis, 2019
- Arthritis Foundation, guide, 2024
- Makers Making Change, 2022
- Wolniakowski et al., JIRS 2017
notes:
The works the talk cites; the full list of 21 is in the report.

## References (2 of 3)
text:
- Park and Park, Front. Bioeng. 2023
- Jardine, US Patent 4,184,657, 1980
- Bonney et al., SIAM Rev. 1998
- Plastic Bottle Corp., torque guide, n.d.
notes:
The works the talk cites; the full list of 21 is in the report.

## References (3 of 3)
text:
- Stoimenov et al., Tribol. Ind. 2024
- Ptak et al., Aviation 2023
- Hamrock, NASA RP-1255, 1991
notes:
The friction and lubrication sources behind the friction range and the regime simulation; all downloaded in related-work/papers.
