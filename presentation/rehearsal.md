# Rehearsal sheet (10 min slot, planned 9:40; finish by 9:30 in rehearsal)

Speakers: Krishna slides 1-6, Kathleen slides 7-13 (swap if you prefer; hand off after slide 6 or 9).

| # | Slide | Speaker | s | Clock | Points |
|---|---|---|---|---|---|
| 1 | Title | K.P. | 10 | 0:10 | names, project |
| 2 | Motivation | K.P. | 40 | 0:50 | 6 of 14 older women failed (Giordani p. 68); lotion lowers friction; today's aids make the hand squeeze and turn |
| 3 | Problem, input and output | K.P. | 50 | 1:40 | caps (d, h, torque), mu, 22.2 N push (AF guide); max caps served s.t. lock, no yield at 1.5x, fit; output ring + STEP + FEA |
| 4 | State of the art | K.P. | 55 | 2:35 | MMC jaw serves 0 (24 N just to close 1 mm gap); grippers/orthoses designed per object/person; cam spiral from climbing |
| 5 | Representation | K.P. | 50 | 3:25 | log spiral: constant alpha, locks if tan alpha <= mu; alpha fixed by mu; ring = r_o + up to 3 sets |
| 6 | Design space | K.P. | 45 | 4:10 | 1,413,720 raw; 23.5 % feasible; constraints: swing, gaps, hole pitch 7.5 mm; random rings serve 1-4 |
| 7 | Design to performance | K.Z. | 50 | 5:00 | 2D contact FEA, verified (mesh <1 %, T/N 0.2438 vs 0.2447); law f = k R_eff, 281 runs, 1.8 % rms |
| 8 | Objectives | K.Z. | 40 | 5:40 | N = 1.5 tau / (n R tan alpha) -> height; lexicographic: caps, sets, spare, size; C04/C05 can't fit |
| 9 | Inverse design | K.Z. | 50 | 6:30 | enumerate, two exact prunings; 6,397 candidates in 66 s; 3D overlap check |
| 10 | Results | K.Z. | 55 | 7:25 | r_o 38, 4/5/6 lobes, 7 of 11, push 9-21.7 N; FEA 7/7 lock, 1.16-1.23x; law within 2 % |
| 11 | Random + robustness | K.Z. | 40 | 8:05 | random median 5, max 6, never 7; margins survive +-20 %; friction 0.12 slips |
| 12 | Comparison | K.Z. | 55 | 9:00 | MMC, pad 0; rules 3; BO/LLM 4 buildable; GP S6 7 with 32 FEA; ours 7 with 0 FEA |
| 13 | Conclusions + future | K.Z. | 40 | 9:40 | not printed yet; measure friction; print + test; TPU face |

## Likely questions
1. **Has anything been printed?** No. All results are 2D FEA and a sensitivity study; first test is lotion friction on PLA, then the ring with a torque gauge. (Backup: none; slide 11.)
2. **Why exhaustive search, not BO?** The law costs microseconds and the space is discrete; enumeration is exact in 66 s. BO and the LLM on FEA reached 4 buildable caps. (Slide 12.)
3. **How do you know the law transfers?** Fitted to 281 runs, 1.8 % rms; the final ring's 7 FEA checks were within 2 %. (Slide 7, 10.)
4. **Why 1.5x torque and 1.1 margin?** 1.5x covers torque scatter; 1.1 covers the -6.8 % penalty sensitivity. Without the margin the search picks rings that serve 0. (Backup: Ablations.)
5. **What if friction is lower?** Below 0.125 the lobes slip; nothing else in the sensitivity study breaks it. (Slide 11.)
6. **Why not all 11 caps?** C04/C05 are 10 mm pump locks needing >10 mm of lobe; C01, C06 need a 4th set. Dry, all 11. (Slide 8.)
7. **Is 2D enough?** It omits bending along the height and print layers; mesh and 3-lobe checks agree, 3D is future work. (Backup: FEA verification.)
8. **Where do torques come from?** Planning values interpolated by diameter from a closures dataset; +-20 % and the high estimate keep margins >= 1.17. (Slide 11.)
9. **Is the MMC comparison fair?** It was made for drink bottles and needs no design step; we scored it in our own 2D model with the same limits. (Slide 12.)
10. **What did the ablations show?** Fixed r_o 32: 6 caps; 2 sets: 6; law without curvature: picks a ring that really serves 1. (Backup: Ablations.)

## Coverage
motivation 2; problem 3; input-output 3; sota 4; representation 5; design-space 6; mapping 7; objectives 8; inverse-design 9 (pseudocode); results 10-11; comparison 12; conclusions 13; future-work 13.
