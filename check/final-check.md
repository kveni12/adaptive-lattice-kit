# Final check: talk (presentation/deck.pptx) and report (report/main.pdf), Dec 8

## Verdict
Ready to submit as is: both mechanical checks are clean and all 13 items are covered in both documents. The three
things that would cost the most: (1) nothing was fabricated or measured in a fabrication course, and the one input
the design is fragile to (lotion friction) is an estimate; (2) the caps are a planning list with interpolated
torques, while the title says "a person's own caps"; (3) the built ring's design file records an older contact-law
fit than the one the report describes.

## What to fix, most costly first
1. **WEAK — sim-to-real has no measurement** (report 4.6 and 5; talk slides 11 and 13). The sensitivity study shows
   the ring slips below mu = 0.125, and 0.15 is a literature proxy (`lattice-kit/data/friction_literature.csv`).
   Fix: measure lotion friction on a printed PLA coupon (tilt a cap or a bottle on a lotioned PLA plate and record
   the slip angle; mu = tan of the angle, 5 repeats). Add one row to the sensitivity figure and one sentence to 4.6.
   If there is time, print set B and the plates and try it on C07–C09 with lotion. Effort: friction test about
   1 hour; a print about half a day.
2. **WEAK — "a person's own caps" vs planning caps** (title; report 1 and 5; `containers.csv`, status `planning`,
   with no product names and torques interpolated by diameter). Fix: either measure the 11 caps' diameter and height
   and give the torque source honestly in the Setup paragraph, or change the claim to "a person's list of caps"
   and say the list is a planning set. Effort: 15 minutes for the wording; about 1 hour to measure real caps and
   rerun the search (1 minute).
3. **INCORRECT (minor) — law version of the built ring.** `design_tool/out/search_lotion_h16/design.json` (Dec 6)
   records the 252-run fit (k0 2.1274, no r_o term). The report says the search uses the 281-run fit with the
   r_o term. The ablation rerun with the 281-run law picks the same ring (r_o 38, 4/5/6 lobes, spare 0.99 mm,
   `data/study/ablations.json`), so no result changes. Fix: rerun `opener_designer.py` for that profile to refresh
   design.json, or add one sentence. Effort: 5 minutes.
4. **WEAK — motivation visual** (slide 2). It shows our ring, not the problem. Fix: a photo of the caps or jars
   in a hand with lotion, or of a current opener. Effort: 15 minutes.
5. **WEAK — design space on the talk** (slide 6). The gallery has no variables or ranges on the slide (only in the
   notes). Fix: add a 4-row table (r_o 28–38 mm; up to 3 sets; 3–6 lobes; body 6–16 mm) or a one-line label
   "1.41 M raw, 23.5 % feasible" above the gallery. Effort: 10 minutes.
6. **WEAK — state of the art has no published number on the metric** (slide 4; report 2.1). The only opener
   compared (MMC) is scored in our own model, and Wolniakowski and Park are not openers. Fix: on slide 4, put the
   MMC opener's 0/11 and its design-rationale 0.29 mm/mm vs our FEA 0.14; in 6, say clearly that no published
   opener reports caps served. Effort: 15 minutes.
7. **WEAK — figure legibility** (report Fig. 2 left panel; slide 5). The labels "r_o", "contact C, angle alpha" and
   the D line overlap. Fix: move the labels off the lobe in `make_figures.py fig_representation`. Effort: 20 minutes.
8. **WEAK — the talk's problem formula has no budget** (slide 3). Fix: add "lexicographic: caps, sets, spare,
   size" to the notes or the formula, matching report Eq. 9. Effort: 5 minutes.

## Required items
| Item | Talk | Report |
|---|---|---|
| Motivation | WEAK: slide 2, number given (6 of 14), visual is our ring | OK: 1, Giordani p. 68, AF p. 4 |
| Problem statement | OK: slide 3 formula; budget not stated | OK: 1 and Eq. 9 |
| Input and output | OK: slide 3 flow | WEAK: 1, caps are planning values (fix 2) |
| State of the art | WEAK: slide 4, 4 publications, no published metric (fix 6) | OK: 2.1, all downloaded, differences stated |
| Representation | OK: slide 5 | OK: 4.1, Eq. 1–4, Fig. 2 |
| Design space | WEAK: slide 6, gallery only (fix 5) | OK: 4.2, Table 1, 23.5 % feasible, Fig. 3 |
| Design to performance | OK: slide 7, flow + 281-run check | OK: 4.3, verification numbers |
| Performance objectives | OK: slide 8 | OK: 4.4, Eq. 7–8 |
| Inverse design | OK: slide 9 pseudocode | OK: 4.5, Algorithm 1 |
| Results | OK: slides 10–11, FEA 7/7, 20 seeds | OK: 5, Figs. 5–8 |
| Comparison | OK: slide 12, same scoring | OK: 6, loss to toggle clamp stated |
| Conclusions | OK: slide 13 | OK: 8, limitations stated |
| Future work | OK: slide 13 | OK: 9 |

## Rules
| Rule | Result |
|---|---|
| Talk time | pass: 580 s planned (9:40) |
| Fonts, bullets, colors | pass: check_deck 0 FAIL 0 WARN |
| Pseudocode in talk | pass: slide 9 |
| Publications on SOTA slide | pass: 4 |
| Items in order, named in titles | pass |
| Report sections and order | pass: check_report 0 FAIL 0 WARN |
| Abstract | pass: 146 words |
| Algorithm environment | pass: Algorithm 1 |
| Citations downloaded | pass: 17 of 17 (sources.py) |
| Builds, no missing marks | pass |

## Numbers
compare_numbers.py: no value differs between the talk and the report; the two "close" pairs are unrelated
quantities (6.4420 course number vs 6.5 mm; 22.2 N vs 22.6 deg). Recomputed: push 1.5 x 1.16 / 0.08 = 21.75 N
(shown 21.7); 1.5 x 0.48 / 0.08 = 9.0 N; random final median 5, max 6, 16 seeds at 5 (`random_baseline.json`);
first yield / design torque 1.155–1.23 (`fea_check.json`). Contact law: see fix 3.

## Not checked
- Whether the deck's text wraps correctly in PowerPoint: the deck could not be rendered (Keynote and PowerPoint
  scripting both failed); a shape-level render showed no overlaps of pictures. Page through it once.
- The FEA itself was not rerun.

## Status after fixes (Dec 8)
- 1 (friction measurement): open; needs a physical test.
- 2: title now "a Person's List of Caps"; report 1, 5 (Setup), 8 and the abstract say the caps are a planning set
  with interpolated torques; slide 2 notes say the same.
- 3: `search_lotion_h16/design.json` refreshed with the 281-run law: same layout and lobe counts; the built set A
  body (15.4 mm) is inside the new window 15.01-16.0 mm (the search would now centre it at 15.5). Report 5 says so.
- 4: slide 2 now shows the 11 caps to scale with their opening torques (`presentation/figures/caps.png`).
- 5: slide 6 gallery label gives the ranges and the 23.5 % feasible fraction.
- 6: slide 4 gives MMC's 0 of 11; notes and report 6 say no published opener reports caps served, and give
  0.29 vs 0.14 mm/mm.
- 7: Fig. 2 / slide 5 labels moved outside the lobe with leader lines.
- 8: slide 3 notes give the lexicographic order and why no budget is needed.
Checks rerun: report 0 FAIL 0 WARN (abstract 148 words), deck 0 FAIL 0 WARN (580 s), talk and report numbers agree.

# Second check (Dec 8, after fixes 2-8)

## Verdict
Ready to submit. Fixes 2-8 are confirmed in the files and on the slides; all checkers pass. One item from the first
check is still open (no physical measurement), and the review found two small new ones on the slides.

## Still open or new, most costly first
1. **WEAK, open: no measurement** (report 4.6, 5; slides 11, 13). Unchanged from fix 1: the design is fragile only
   to lotion friction (slips below 0.125), and 0.15 is a proxy. A tilt test (1 hour) is the single change that
   would most improve the sim-to-real and results grades.
2. **WEAK, new: the results slide hides the design** (slide 10, also 1 and 13). The angled render
   `ring_search_lotion_h16_B_28_iso.png` shows the top plate; only slivers of the lobes are visible, so the slide
   that reports the result does not show the lobe set. Fix: use `ring_search_lotion_h16_B_28_top.png` (top plate
   hidden, all 5 lobes on the 28 mm cap) on slide 10; keep the angled view on the title slide. 5 minutes.
3. **WEAK, new: the caps picture is small** (slide 2). `caps.png` is drawn for the 7.18 x 5.45 in slot but the
   caps fill only its middle third; the labels are 18 pt, the caps about 1 cm tall on the screen. Fix: crop the
   empty space above and below (ylim) or drop the 2-row layout to one row. 10 minutes.

## Confirmed fixed
| # | Check | Evidence |
|---|---|---|
| 2 | planning caps stated | title; abstract "a person's list of caps"; report 5 Setup; 8; slide 2 notes |
| 3 | law version | design.json `contact_law.fea_runs` 281, `contact_law_note`; report 5 sentence |
| 4 | motivation visual | slide 2 shows the 11 caps with torques |
| 5 | design space on slide | slide 6 label "Radius 28-38 mm, 1-3 sets, 3-6 lobes: 23.5 % feasible" |
| 6 | SOTA number | slide 4 "0 of 11 caps"; report 6 first sentence; notes 0.29 vs 0.14 |
| 7 | figure labels | Fig. 2 / slide 5 labels outside the lobe with leaders |
| 8 | objective order | slide 3 and 8 notes |

## Rules and numbers (rerun)
Deck: 0 FAIL 0 WARN, 580 s planned, notes about 9:22 at 140 wpm, smallest font 18 pt, all 13 items in titles,
pseudocode on slide 9 (indentation present, 3 levels). Report: 0 FAIL 0 WARN, 148-word abstract, 17 of 17 sources
local. compare_numbers.py: no quantity differs between talk and report (the 20 "close" pairs are different
quantities). Traced: FEA verification 1.573 / 1.563 / 1.576 N m, penalty x3 1.458 (-6.8 %), T/N 0.2438
(`sim/twist_grip/README.md`, checks table); random baseline median 5, max 6 on 4 of 20 seeds, feasible 0.235
(`data/study/random_baseline.json`).

## Not checked
The deck was not rendered by PowerPoint or Keynote (both failed to export from a script); slides were drawn from
the .pptx shapes with text wrapping and no text box overflowed. Open the deck once in PowerPoint before the talk.

## Status after the second check's fixes
- 2: slide 10 now shows `ring_search_lotion_h16_B_28_top.png` (all 5 lobes of set B on the 28 mm cap).
- 3: `caps.png` redrawn in 3 rows at 5.4 x 5.45 in; the caps are about twice as large.
- 1 (friction measurement) is still open. Deck rechecked: 0 FAIL 0 WARN, 580 s.
