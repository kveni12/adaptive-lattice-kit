---
title: A Cam-Ring Cap Opener Designed from a Person's List of Caps
members: Krishna Parvataneni, Kathleen Zhang
course: 6.4420 / 6.8420 Computational Design and Fabrication
date: December 10, 2026
figure: figures/ring_search_lotion_h16_B_28_iso.png
title_notes: (Krishna) Hi everyone, I'm Krishna. Kathleen and I built a computational design tool that takes a person's cosmetic caps and automatically designs a custom opener: a ring of pivoting cam lobes.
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
(Krishna) Small twist caps on serums, lotions and jars can be difficult to open, especially for people with weak or painful hands. In a 2019 study by Giordani, 6 out of 14 older women gave up opening the most difficult package. Lotion makes this even harder because it reduces friction. Most existing openers are rubber pads or fixed jaws, which still require you to squeeze and twist at the same time. On the right are our 11 representative caps, 15 to 35 millimeters in diameter, with estimated opening torques from 0.40 to 1.16 newton-meters. Our design works differently: you push a lever, which makes the lobes wedge against the cap. The harder you push, the tighter they grip.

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
(Krishna) The input is just the person's caps: each cap's diameter and height. Everything else is fixed, not guessed by the user. Each cap's opening torque is estimated from its diameter with a supplier's capping torque table. The friction between lobe and cap is 0.15 with lotion, from published data on printed and lubricated polymers. The push limit is 22.2 newtons at an 80-millimeter lever, the Arthritis Foundation's guideline of under 5 pounds. Our goal is one ring that serves as many caps as possible. A cap is served if the lobes lock without slipping, do not yield at 1.5 times its opening torque, stay within the push limit, and physically fit. The output is a printable CAD model and a simulation check of every served cap. We test on all 11 caps with lotion, at a friction of 0.15.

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
(Krishna) We couldn't find a published opener that does this. The closest open-source design is the Makers Making Change bottle opener, which uses a C-shaped jaw you squeeze. In our model, just closing its 1-millimeter gap takes about 23 newtons, already above our limit, so it serves none of our caps. Instead, we take inspiration from rock-climbing cams, which use a logarithmic spiral to wedge into cracks and create a self-locking grip.

## Design representation: a ring of lobe sets
items: representation
seconds: 50
figure: figures/representation.png
notes:
(Krishna) Each lobe pivots around a point P and has a logarithmic spiral surface. This curve keeps the same contact angle, alpha, across different cap sizes. That angle decides whether the lobe locks or slips: it locks if the tangent of alpha is at most the friction coefficient. With a 1.2 safety factor and the lotion friction of 0.15, the contact angle is about 7.1 degrees. That leaves two main design choices: the pivot radius, and up to three lobe sets, each with its own lobe count and height. Our final design uses 4, 5 and 6 lobes.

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
(Krishna) We explore pivot radii from 28 to 38 millimeters in half-millimeter steps, one to three lobe sets, 3 to 6 lobes per set, and body heights from 6 to 16 millimeters. That gives about 4.28 million possible designs. We enforce physical constraints on lobe rotation, spacing, pivot holes and spacer posts. Only 24.4 percent of randomly sampled designs pass these checks.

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
(Krishna) To evaluate a design, we need to know whether each lobe locks and how much load it carries before it permanently deforms. We use finite element analysis, or FEA, to simulate a PLA lobe pressing on a rigid cap, with friction. But each run takes 5 to 15 minutes, too slow for searching thousands of designs. So we used 281 FEA runs to fit a faster contact law based on Hertz line contact: it predicts how much load a lobe can carry from the curvature of the lobe and the cap. It matches the FEA with a 1.8 percent error, and takes microseconds instead of minutes.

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
(Krishna) We use this contact law to compute how tall each lobe must be to withstand 1.5 times the cap's opening torque. We also add a 1-millimeter chamfer to guide the cap into place, and a 10 percent safety margin. A cap is served if the lobe height fits under the cap and within our 16-millimeter limit. On the right, blue caps are served and grey caps are not. Some caps don't have enough height, and others would need more lobe sets than one plate can hold.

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
(Kathleen) Now that we can evaluate designs quickly, we need the best combination. Since most variables are discrete, we use exhaustive search rather than a complicated optimizer. We try cap groupings and lobe counts, then combine up to three groups, making sure everything fits on one plate, and we skip combinations that cannot work. The search evaluates 6,397 candidates in 66 seconds on a laptop. The winning design is then turned into 3D CAD and checked for collisions.

## Results: 7 of 11 caps, checked by FEA
items: results
seconds: 55
figure: figures/ring_search_lotion_h16_B_28_top.png | Set B, 5 lobes, 28 mm cap: 1 of 3 sets
text:
- 7 of 11 caps, push ≤ 21.7 N
- FEA: 7 of 7 lock
- Yield at ≥ 1.16 × design torque
notes:
(Kathleen) Our final design has a 38-millimeter pivot radius and three lobe sets with 4, 5 and 6 lobes, for the smaller, middle and larger caps. With lotion, it serves 7 of our 11 caps, with 0.99 millimeters of spare height. The push ranges from 9 to 21.7 newtons, below our 22.2-newton limit. All 12 lobe poses pass the 3D collision checks. We also ran the full FEA on all 7 served caps: every one locks, the lobes first yield at 1.16 to 1.23 times the design torque, and the contact law is within 2 percent of the FEA.

## Results: random search and robustness
items: results
seconds: 40
figure: figures/convergence.png | Random search, 20 seeds
figure: figures/sensitivity.png | Margin when inputs change
notes:
(Kathleen) We compared our method against random search over 20 random seeds. Random search reaches a median of 6 caps and never finds a 7-cap design. We also tested our assumptions: with opening torques 20 percent higher, PLA 20 percent weaker, or lobes 0.3 millimeters short from printing, all 7 caps still pass. Friction is our biggest limitation. At 0.13 the design still works, but at 0.12 the lobes slip. So measuring the friction between lotion and printed PLA is an important next step.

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
(Kathleen) Here's how our approach compares with other methods, using the same caps and limits. The existing opener and a rubber pad serve zero caps. Our original sizing rules serve 3, and random search serves 6. Bayesian optimization and an LLM-based approach each serve 4. A Gaussian process screening method reaches 7, but needs 32 FEA runs. Our exhaustive search finds the same 7-cap result without running FEA during the search. This shows the value of a well-defined design space with a fast, physics-based model.

## Conclusions and future work
items: conclusions, future-work
seconds: 40
figure: figures/ring_search_lotion_h16_B_28_iso.png | Set B on a 28 mm cap: 1 of 3 sets
text:
- 7 of 11 caps with lotion
- Needs friction ≥ 0.13 (FEA; 0.125 rule)
- Next: measure friction, print, test
notes:
(Kathleen) To wrap up, we built a tool that designs a printable cap opener in about a minute. With lotion, it serves 7 of 11 caps, compared with 3 for our original sizing rules and 6 for random search, and all 7 are confirmed by full FEA. Our biggest limitations: we haven't printed or tested the design yet, and our friction value comes from published data, not a measurement. Next we will measure lotion friction on printed PLA, print and test the opener with a torque gauge, and explore a flexible TPU gripping surface. Thank you! We're happy to take questions.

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
