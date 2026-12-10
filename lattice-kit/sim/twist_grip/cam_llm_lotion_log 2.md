# LLM propose-and-critique log (lotion cam ring)

## Round 1

**Critique of what came before.** The sizing-rule ring serves 4 of 11 with lotion, and all 4 come from the large-cap set (5 lobes, 12.3 mm). The small-cap set (15-24 mm) is the whole problem: at a 32 mm pivot circle only 3 lobes fit without overlapping, so each lobe carries 5/3 of the load and needs 20.6-22.3 mm of height on caps that allow 9-15 mm. The lobe angle is already at the lock limit, so there is nothing to gain there. Two levers are left: (1) a smaller pivot circle so a 4th lobe fits on small caps, and (2) splitting the caps into three sets, because a smaller pivot circle makes each lobe swing further and one set can no longer span 28-35 mm. Checking geometry by hand: ro 26 pushes the large set past 130 deg of swing; ro 30 loses the 4th lobe on small caps. ro 27-27.5 with splits at 20.5 and 29 mm is the window. The hand rule then predicts 8 caps (C02 C03 | C06 C07 C08 | C09 C10 C11), with C01 short by only 0.4 mm and C04/C05 (10 mm tall pump-locks) out of reach. The hand rule was calibrated at ro 32, and the dry search found that a smaller pivot circle lowers the force a lobe carries before yield, so the main risk is that the FEA takes back some of these caps.

- **Design 2**: alpha 7.125, ro 27, t_band 6, w_web 5.5, d1 20.5, d2 29. *Why:* Core hypothesis: smallest pivot circle that keeps the large set under 130 deg swing, three sets so 4/5/6 lobes fit. Web 5.5 mm because the dry search found a wider web raises the yield force per mm.
- **Design 3**: alpha 7.125, ro 27.5, t_band 8, w_web 6, d1 20.5, d2 29. *Why:* Same sets, maximum web and band. If the smaller ring costs strength, this is the most material I can put back; C01 is only 0.4 mm short, so a ~3 % gain in yield force would add it.
- **Design 4**: alpha 7.125, ro 27, t_band 4, w_web 3, d1 20.5, d2 29. *Why:* Deliberate contrast with design 1: thinnest web and band at the same pivot circle and sets. Tells me whether web width still matters at the 7 deg lotion angle before I spend more runs on it.

(18 FEA runs, 2852 s)

## Round 2

**Critique of what came before.** Round 1 FEA refuted the core bet. Shrinking the pivot circle to 27 mm did let 4 lobes fit on 15-20 mm caps, but the FEA yield force per mm dropped well below the hand rule: about 0.89-0.91 of it on small caps and only 0.75-0.78 at R 17.5 (vs 0.96 at ro 32), i.e. the penalty grows as the cap radius approaches the pivot circle (R/ro > ~0.55). So C01-C03 still need 15.7-17.2 mm (limit 15) and the big caps lost margin; best is 4 caps (design 3), no better than the baseline. Maximum band and web (design 3) bought only ~3 %, and the thinnest (design 4) cost ~7 % only on the smallest caps, so band/web are second-order; I keep them at 8/6. Changes: (1) give up on C01-C04 (and C05, limit 9 mm, unreachable at any setting) by dumping them into a sacrificial set 1 (d1 23), and spend the other two sets on the six caps that can be won, C06-C11; (2) move ro back up to 31, the largest pivot circle at which 5 lobes still fit on 24 mm caps (at ro 32 only 4 fit) while keeping R/ro near 0.55 so the large-cap penalty is small; (3) give the large caps a narrow set so 6 lobes fit. A hand rule corrected with the round-1 FEA ratios predicts 6 caps for both splits below, but with C10 (12 mm tall, 32 mm wide) right at its 11 mm limit, so the FEA at R 16-17.5 decides it.

- **Design 5**: alpha 7.125, ro 31, t_band 8, w_web 6, d1 23, d2 31. *Why:* Main bet: sets 24-30 mm (5 lobes, C06-C09) and 32-35 mm (6 lobes, C10 C11). Narrowest large-cap set, so the 6-lobe set is built for just two caps; tests whether C10 makes its 11 mm limit at ro 31.
- **Design 6**: alpha 7.125, ro 31, t_band 8, w_web 6, d1 23, d2 29. *Why:* Same ring, C09 moved into the 6-lobe set (24-28 mm with 5 lobes, 30-35 mm with 6). Tests whether a wider large-cap band costs yield force per mm, which tells me how to split the big caps.
- **Design 7**: alpha 7.125, ro 30, t_band 8, w_web 6, d1 16.5, d2 26. *Why:* Different allocation: C01 alone gets its own very narrow set, where 5 lobes fit at ro 30 (predicted 13.5 mm vs 15 limit), and 28-35 mm gets 6 lobes. Tests whether a single-cap set rescues a small cap; the 18-24 mm set is sacrificed.

(17 FEA runs, 2827 s)

## Round 3

**Critique of what came before.** Round 2 FEA confirmed the reallocation: giving up C01-C05 and raising the pivot circle to 31 mm lifted the yield force per mm back to 0.93-0.99 of the hand rule (R 17.5: 14.0 N/mm vs 11.3 at ro 27), and both splits (designs 5 and 6) serve 6 caps, C06-C11, with C10 at 10.6 mm against its 11 mm limit. Where C09 sits made no difference to f. Design 7 (ro 30, C01 alone in a 5-lobe set, 18-24 mm with 4 lobes, 28-35 mm with 6) served 5 but was the most informative: C01 alone works (13.2 vs 15 mm), C10 missed by 0.1 mm (11.1 vs 11) and C02 by 0.1 mm (15.1 vs 15), C03 by 0.4 mm. That layout is the only route past 6 caps (C01 + C02/C03 + C07-C11), since C04/C05 (9 mm limit) and C06 in a 4-lobe set (16 mm) are out of reach. The R 17.5 f fell from 14.0 at ro 31 to 13.4 at ro 30, so a slightly larger ring should recover C10; geometry allows 6 lobes on 28-35 mm caps only for ro 30.0-30.35 (below 30 the swing passes 130 deg, above 30.35 the 28 mm caps crowd to 5 lobes). So round 3 moves to ro 30.3 and tests the one remaining material lever (web width alone, since round 1 changed band and web together).

- **Design 8**: alpha 7.125, ro 30.3, t_band 8, w_web 6, d1 16.5, d2 26. *Why:* Design 7's layout at the top of the 6-lobe window. Tests whether the larger ring brings C10 under 11 mm (giving C01 + C07-C11 = 6) and how close C02/C03 get to 15 mm, the path to 7-8.
- **Design 9**: alpha 7.125, ro 30.3, t_band 8, w_web 6, d1 21, d2 26. *Why:* Same ring, C01 traded for C06: sets 15-20 (sacrificial), 22-24 with 5 lobes, 28-35 with 6. Tests whether the small ring can match design 5's six caps, which tells me whether C01 or C06 is the cheaper sixth cap.
- **Design 10**: alpha 7.125, ro 30.3, t_band 8, w_web 3, d1 16.5, d2 26. *Why:* Same as the first design with the thinnest web but full band. Separates web from band: if the 4-lobe 18-24 mm set loses f, web width is the lever for the last 1-3 % on C02/C03; if not, it is the band.

(16 FEA runs, 2684 s)

## Round 4

**Critique of what came before.** Round 3 FEA: moving design 7's layout from ro 30.0 to 30.3 (design 8) raised f at R 17.5 from 13.38 to 13.54 and at R 9 from 11.69 to 11.79, enough to bring C10 in (10.9 vs 11 mm) and C02 in (14.9 vs 15): 7 of 11, the best so far (C01 | C02 | C07-C11). C03 is now the only cap within reach and misses by 0.2 mm (15.2 vs 15, about 1.3 % of f at R 10). The C06-for-C01 trade (design 9) gives 6, so the small-cap layout is the right one. Halving the web (design 10) cost 1.7 % at R 9 and nothing elsewhere, which dropped C02: the web matters only for the 4-lobe 18-24 mm set. I checked the remaining levers with the geometry check: no ring above ro 30.35 keeps 6 lobes on 28 mm caps, a lower alpha does not widen that window and costs more in tan(alpha) than the hand rule gains in f, and band and web are at their upper bounds. Eight caps (adding C03) is the ceiling for this cap list, since C04/C05 (9 mm limit) are out and C06 cannot join a 4-lobe set. Round 4 therefore squeezes the last fraction of a percent and maps how robust the 7-cap design is.

- **Design 11**: alpha 7.125, ro 30.35, t_band 8, w_web 6, d1 16.5, d2 26. *Why:* Top edge of the 6-lobe window. f rose about 0.3 % per 0.1 mm of ro at R 9 in round 3; tests whether the last 0.05 mm plus any nonlinearity closes C03's 1.3 % gap (8 caps), and keeps the 7.
- **Design 12**: alpha 7.125, ro 30.35, t_band 8, w_web 4.5, d1 16.5, d2 26. *Why:* Same ring, mid web. Round 3 only bracketed web 3 and 6; tests whether f at R 9-12 is monotone in web width or peaks in between (a wider web also stiffens the lobe, shifting where it yields).
- **Design 13**: alpha 7.125, ro 30.15, t_band 8, w_web 6, d1 16.5, d2 26. *Why:* Middle of the ro window. Tests how robust the 7-cap design is to ring size: C10 and C02 each sit 0.1 mm from their limits, so this shows whether a printed ring a bit small still serves 7.

(15 FEA runs, 2467 s)

