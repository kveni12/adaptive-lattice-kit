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

# Third check (Dec 8, after the restyle, the friction simulation and the pasted check's fixes)

## Verdict
Ready to submit. All checkers pass (deck 0 FAIL 0 WARN; report 0 FAIL 0 WARN; 17 of 17 sources local and matched).
One new inconsistency in how the friction threshold is quoted (5-10 minutes to fix). The physical measurement is
still missing, but it is now bounded: a ring that grips at the bottom of the literature range is designed and
FEA-checked.

## Still open or new, most costly first
1. **INCORRECT (minor), new: two definitions of "grips down to"** (report 4.6 item 1, 5 "Rings that grip at lower
   friction", Fig. 9 caption, 8, 9; slide 13 "Needs friction ≥ 0.125"; slide 17 "Grip down to 0.105"). The 7-cap
   ring is quoted by the lock rule (tan α = 0.125) while the 5-cap ring is quoted by its FEA force ratio (0.103-0.105).
   By the same FEA measure the 7-cap ring needs 0.127-0.129 (report 5, "Verification of the final design";
   `out/search_lotion_h16/fea_check.json`), which fits the sensitivity study (0.13 locks, 0.12 slips). Fix: quote
   both rings the same way, e.g. "0.125 by the lock rule, about 0.13 by the FEA" and "0.10 by the rule, about 0.105
   by the FEA". 10 minutes.
2. **WEAK, open since the first check: nothing measured.** Unchanged in kind, smaller in effect: report 4.6 now shows
   by simulation (432 cases) that the lock is boundary friction, and report 5 / slide 17 give a 5-cap ring that
   grips at the bottom of the range, FEA-checked on all 5 caps. Only a measurement would decide between the 7-cap
   and 5-cap rings; the report says so.

## Confirmed fixed (pasted check)
| # | Item | Evidence |
|---|---|---|
| 1 | source-level checks | check_report.py and sources.py pass on report/ and related-work/ |
| 2 | abstract | 142 words |
| 3 | references slides | slides 20-21 list the 7 works the talk cites (Park, Jardine US 4,184,657, AF 2024 added) |
| 4 | slide 16 | bullets: 7 of 7 lock; first yield 1.16-1.23 x; law within 2 %; mesh under 1 % |
| 5 | slide 3 formula | "parts fit" added to s.t. |
| 6 | course number | slide 1 "6.4420 / 6.8420" |

## Required items
| Item | Talk | Report |
|---|---|---|
| Motivation | OK (s2, 6 of 14, caps to scale) | OK (1, [8, p. 68]) |
| Problem statement | OK (s3 formula with all constraints) | OK (1; Eq. 9) |
| Input and output | OK (s3 flow) | OK (1, ranges and units) |
| State of the art | OK (s4, 4 publications, caps-served column) | OK (2; Table 3) |
| Design and representation | OK (s5) | OK (4.1, Eqs. 1-4, Fig. 2) |
| Design space | OK (s6, ranges, 1.41 M, 23.5 %, gallery) | OK (4.2, Eq. 5, Table 1 with types) |
| Design to performance | OK (s7, 281 runs, 1.8 %) | OK (4.3, Table 2 verification, Eq. 6) |
| Performance objectives | OK (s8) | OK (4.4, Eqs. 7-8) |
| Optimization | OK (s9 pseudocode) | OK (4.5, Algorithm 1; 3 on sizing rules vs search) |
| Results | OK (s10-11; 20 seeds; FEA 7 of 7) | OK (5; Figs. 5-9) |
| Comparison | OK (s12; rules, random, BO, LLM, GP screen) | OK (6; Table 3 with evaluations and FEA runs) |
| Conclusions | OK (s13) | OK (8, "does not support" list) — see fix 1 |
| Future work | OK (s13) | OK (9, tied to 8) |

## Rules
| Rule | Result |
|---|---|
| Talk time | 580 s planned; notes about 9:28 at 140 wpm (limit 10:00) |
| Smallest font, main slides | 20 pt in text; figures 18 pt or more |
| Items in titles, in order | all 13, slides 2-13 |
| Pseudocode | slide 9; Algorithm 1 |
| Report order and sections | all 10 sections and 6 technical subsections, in order |
| Abstract | 142 words |
| Build | 18 pages; no undefined references; no overfull lines; no \missing |
| Sources | 17 cited, 17 in BibTeX, 17 local and matched |

## Numbers
compare_numbers.py: nothing on the slides contradicts the report; the 22 near-misses are different quantities
(e.g. 22.2 N push vs 22.6° angle; 0.103 vs 0.105 are the two ends of one range). Recomputed with
`check/trace_friction.py` from `data/study/lubrication_regime.json`, `data/study/robust_mu_*.json` and
`out/robust_mu_0.100/fea_check.json`: 432 cases, E* 1.17 GPa, half-width 0.11-0.44 mm, pressure 8-31 MPa, slowest
squeeze to λ = 1 0.46 s, λ after 1 s ≤ 0.68, all 432 below 1; caps served 2 / 5 / 5 / 7 / 9 / 9 at 0.08 / 0.10 /
0.11 / 0.125 / 0.15 / 0.18; 0.10 ring α 5.71°, r_o 31.5, 5 of 5 lock, T/N 0.103-0.105, yield 1.10-1.20 x. All match
the report and slides.

## Not checked
The slides were drawn from the .pptx shapes, not by PowerPoint (scripted export fails here). Open the deck once in
PowerPoint before the talk to confirm text wrapping on slides 10 and 17.

## Fourth check (Dec 8): sources downloaded, citations and results audited

Loop: update -> rerun final-project-check -> fix -> rebuild, until clean. Final pass: deck 0 FAIL 0 WARN (notes 9:30), report 0 FAIL 0 WARN (18 pages, abstract 142 words), 21 of 21 cited works local and matching their PDFs, 0 overfull or undefined.

**Sources.** Four sources the text relied on were not downloaded or cited; now both: Stoimenov et al. 2024 and Ptak et al. 2023 (the 0.10-0.22 friction range), Hamrock 1991 NASA RP-1255 (Hertz, squeeze film ch. 13, film formulas chs. 21/23), Plastic Bottle Corp. torque guide (closures dataset). New related-work paragraph ties them to the design; deck has a third References slide.

**Citation audit** (every attributed claim opened in its PDF): no fabricated source. Fixed: AF 5 lbf is for linear force, page 7 not 4; Giordani "gave up" (pp. 68-69); Fullmer "a challenge", not "main barrier"; Park evaluated with ten survivors, not one; Jardine gives the constant angle, Bonney the log spiral; Hamrock line-contact wording; Fig. friction-robust caption; PBC undated; bib notes for preprint/arXiv copies; Park volume and article number.

**Results audit** (every number traced to a data file and the script that writes it): no fabricated result. Fixed:
- worst-residual case was typed in as -5.5 %; now computed in study_search.py (-9.3 %, margin 1.57-1.67);
- law vs FEA was quoted from the old law; now computed by design_tool/derived_numbers.py (-2.0 to +0.2 %);
- contact law silently grew to 286 runs when the held-out 0.10 ring was checked; held-out rings now excluded (281);
- comparison and convergence figures had typed-in bar values; now read from ablations.json, search_compare.json (written by cam_search_compare.py) and derived_numbers.json;
- design.json candidate count 6,509 was stale; search rerun gives 6,397;
- FEA run time, R-only fit (8.2 %), MMC 23 N and 140-630 N, seating -0.4 %, dry-ring wording, 0.10 ring's 0.09 mm spare, sliding film 37 of 432 cases: now stated as the files give them;
- facts.md claimed an FEA result for the dry rules ring that no file holds; removed.

Not rerun: FEA (stored outputs exist for every FEA claim), the random baseline (checked from its JSON and code).

## Fifth check (Dec 8): every number traced to code

`provenance/check_numbers.py` lists 27 claims covering every result number in the report and talk. For each it reads the data file, formats the number as the text prints it, and fails if the text differs; `provenance/NUMBERS.md` is the generated table, with links to the line of the script that writes each data file. Result: 27 of 27 PASS (a tampered copy of the text fails as it should). Every script and data file it names is tracked in the repo.

Found and fixed while building it: the cap torques in containers.csv had no code; `lattice-kit/data/datasets/cap_torques.py` now reproduces all 11 from the closures table (it uses the README's planning sizes; the guide's extra 30 mm row would raise C09 by 1-2 %, inside the ±20 % torque case). The report now says the torques come from one guide's table, not "eight guides".

Final pass: deck 0 FAIL 0 WARN, report 0 FAIL 0 WARN (18 pages), 21/21 sources local, provenance 27/27, cap torques 0 mismatches.

## Sixth check (Dec 8): reviewer notes on slides 2, 10 and 13

| where | issue | fix | status |
|---|---|---|---|
| Slide 2 figure and notes | C11 torque shown as 1.2 N m (1.5 x 1.2 / 0.08 = 22.5 N would exceed the 22.2 N limit); the data value is 1.157 | caps figure labels now two decimals (0.40 to 1.16); notes say 0.40 to 1.16 N m; provenance claim `caps` checks the two-decimal text | fixed |
| Slide 13 | "Needs friction >= 0.13" while the report gives 0.125 (lock rule) and 0.127 to 0.129 (FEA T/N) | bullet "Needs friction >= 0.13 (FEA; 0.125 rule)"; notes give both | fixed |
| Slides 10 and 13 | picture shows only set B, text reports the 3-set ring | label "Set B ...: 1 of 3 sets" over each picture; slide 10 notes say the picture is set B | fixed |

After the fixes: check_deck 0 FAIL, 0 WARN, notes 9:29; provenance 27 of 27 PASS. The "Next" bullets on slide 13 were merged into one to keep three lines of text; "Dry, the tool serves all 11", "The 3D check passes all 12 poses" and one sentence on slide 11 were cut from the notes for time. Slides were not rendered this time (Keynote did not answer AppleScript); the shapes on slides 2, 10 and 13 were checked in the .pptx instead. The report did not change.

## Seventh check (Dec 8): figure restyle

All ten report figures were restyled (lighter axes and grid, softer baseline grey, bold short titles; data, colours
by role and values unchanged). Layout fixes: convergence and constraints y-axes trimmed to the data, legends moved
off the data, FEA-check axis trimmed, lock and slip regions shaded in the lock-rule plot, the yield zone shaded in
the sensitivity plot, the gallery ordered by caps served. Two captions updated (gallery order, shaded lock region).
The slide versions were redrawn from the same code. After the change: report 18 pages, check_report 0 FAIL 0 WARN,
21 of 21 sources local, 0 overfull or undefined; deck 0 FAIL 0 WARN, notes 9:29; provenance 27 of 27 PASS.

## Eighth check (Dec 9): MMC gap wording and the raw design space

- **INCORRECT, fixed:** 06-comparison.tex said "a cap 3--6 mm smaller than the jaw needs about 140--630 N". The MMC jaw is 41 mm across (40 mm cap + 2 x 0.5 mm clearance) and our caps are 15--35 mm, so they are 6--26 mm smaller. The 140--630 N (143.5 N for C11 dry, 634.5 N for C01 with lotion, `data/squeeze_poc_caps.csv`) and the 23 N (3.2 / 0.138) were already right. The gap now comes from data in the `mmc` provenance claim.
- **INCORRECT, fixed:** `raw_space_size` and `random_design` (study_search.py) required at least one left-out cap between two lobe sets, so the space excluded rings whose sets serve neighbouring caps, including the built ring (B = C07--C09, C = C10--C11). Count is now C(11+k, 2k) x 4^k summed over k = 1..3, x 21 radii = **4,281,816** (checked by brute force), and the sampler draws uniformly from it (k weighted by its share, then a uniform run layout).
- Random baseline rerun (20 seeds x 6,400): feasible fraction 23.5 % -> **24.4 %**; final caps median 5 -> **6** (5 on 4 seeds, 6 on 16), still never 7; median reaches 4 at 46 draws, 5 at 220, 6 at about 2,605. Abstract, intro, technical, results, comparison table and text, conclusions, slides 5, 11, 12, 13 notes, convergence/comparison/gallery figures updated; derived_numbers.json regenerated (unchanged; it does not hold the random result).
- After: report 0 FAIL / 0 WARN (18 pages), deck 0 FAIL / 0 WARN, provenance 27/27 PASS.

## Ninth check (Dec 9): final check after the eighth-check fixes

**Verdict:** ready to submit. Both eighth-check fixes are confirmed, and no new FAIL, WARN or INCORRECT turned up.
Open: one nit (below). Not checked: slide images (Keynote not running, no LibreOffice).

**Fixes confirmed**
- Report p. 14: "our caps, 6--26~mm smaller than its 41~mm jaw, need about 140--630~N" (41 - 35 = 6, 41 - 15 = 26).
- Raw space 4,281,816 (p. 6, slide 6 notes) and "4.28 million" (p. 2, slide 6 title); 24.4 % feasible (p. 6, slide 6).
- Random baseline: median 6, best 6, 5 on 4 seeds and 6 on 16, never 7; the median reaches 4 / 5 / 6 at 46 / 220 / 2,605
  draws (p. 11). Recomputed from random_baseline.json by `check/recompute_random.py`: all match.
- Abstract, Table 3 ("6 (6)"), comparison text, conclusions, slide 12 bullet "random 6", slide 13 notes "6 for random
  search": all consistent. The convergence, comparison and gallery figures are regenerated from the new data.
- The gallery note "mostly 1 or 2" still holds (8 of 12 serve 1 cap, 2 serve 2, 2 serve 3).

**Nit (minutes):** Fig. 10 labels the random bar "6 (max 6)", which is redundant now that the median equals the best;
"6" alone, or "6 (20 seeds)", reads better. Optional.

**Rules:** report 18 pages, abstract 143 words, 0 FAIL / 0 WARN, 21/21 sources local; deck 0 FAIL / 0 WARN, notes
about 9:28; provenance 27/27 PASS. compare_numbers: every remaining pair is two distinct quantities (e.g. 6,397
candidates vs 6,400 draws; mesh values 1.573 / 1.563 / 1.576), and the unmatched values are derived or cited
(4.28 = 4,281,816 / 1e6; patent and report numbers).

## Tenth check (Dec 9): number consistency sweep

- Fixed the ninth-check nit: Fig. 10 now labels random sampling "6" (the "(max N)" note appears only when the best
  differs from the median); the caption says it is the median of 20 seeds of 6,400 draws.
- Sweep: `check/uncovered_numbers.py` lists every number in the report sections and talk outline that no provenance
  claim checks. Each one was traced by hand: inputs and parameters (22.2 N, 80 mm, 1.5, 1.1, 16 mm, 28-38 mm, PLA
  E and yield), repeats of checked values, citation facts (Giordani 6 of 14, AF 5.0 lbf, MMC 30-50 mm, PLA 0.30 dry),
  or values recomputed here: 12 pivot holes (union of 4/5/6-lobe patterns), 21 radii, alpha 7.125 / 22.6 deg,
  tan 13.75 deg = 0.2447, margins 1.16-1.23 x 1.5 = 1.73-1.85, sensitivity ranges (/1.2, /0.8, x0.8, x(1-0.093)),
  0.14 / 0.29 = about half, ablation rows (table, text and talk table against ablations.json). No disagreement found.
- Deck vs outline: same numbers, including the tables on slides 4 and 15.
- Fixed: REPRODUCE.md gave the random baseline as "about 2 min"; it takes about 5 min (297 s).
- After: report 18 pages 0 FAIL / 0 WARN; deck 0 FAIL / 0 WARN; provenance 27/27 PASS.

## Eleventh check (Dec 9): report trimmed toward the 6-10 page guidance

- The final-report skill suggests 6-10 pages plus references (no limit was announced). The main text went from
  16 pages to about 13; no content was deleted. Moved, with a summary left in the main text: the FEA verification
  table and lock tests (A.1), the friction-regime model (A.2), the gallery of feasible designs (A.3), the angled
  renders (A.4), the lobe-height-per-cap chart (A.5), the comparison chart (A.6, same numbers as Table 2) and the
  other opener types (A.7). Also: renders in one row, convergence and friction plots side by side, sim-to-real
  lists as prose, duplicated MMC detail cut from related work, per-section float barriers removed.
- Provenance now also reads the appendix; the main-text summaries (6.8 %, 0.4 %, 432 cases, 0.46 s) are checked too.
- After: report 20 pages (main text and references to p. 16, appendix pp. 17-20), 0 FAIL / 0 WARN, abstract 143
  words, 21/21 sources local, no overfull boxes or undefined references; deck 0 FAIL / 0 WARN; provenance 27/27.

## Twelfth check (Dec 9): dry friction from a published value

- The dry friction 0.5 had no published source for PLA (data/friction_literature.csv: dry smooth PLA 0.15-0.35,
  printed PLA on steel 0.20-0.30, Stoimenov et al. 2024). Now 0.30, the top of that range (MU in opener_designer.py).
- Reran the dry search (profiles/search_dry.json, 16 mm plate gap as for the lotion ring): r_o 31.5 mm, set A 4 lobes
  of 11.9 mm for C01-C03, set B 5 lobes of 8.7 mm for C04-C11; serves 11 of 11; 101,757 candidates.
- Contact FEA of all 11 caps: all lock, T/N 0.252-0.257 against tan alpha 0.25, first yield 1.10-1.41x design torque.
- The contact law is unchanged: the old mu 0.5 dry-ring runs are valid lobe-strength data and stay in the fit
  (moved to out/dry_mu050/); the new dry check is held out like the friction-robust ring. Coefficients and the
  1.8 % rms reproduce. The second old dry ring (r_o 28, mu 0.5) is dropped from the report and Fig. 6a.
- Report text (intro, 4.1, 5, 8), Fig. 6a, the slide FEA figure, provenance claim and REPRODUCE.md updated.
- After: report 20 pages 0 FAIL / 0 WARN; deck 0 FAIL / 0 WARN, notes 9:30; provenance 27/27 PASS.

## Thirteenth check (Dec 10): after the input/output wording and the dry rerun

**Verdict: ready.** No FAIL or WARN in the deck, report or sources; nothing open from earlier checks.

| Check | Result |
|---|---|
| Deck (check_deck, 10 min) | 22 slides (13 main, 9 backup); notes 9:30; 0 FAIL, 0 WARN |
| Report (check_report) | 20 pages; 9 sections in order; abstract 143 words; 10 equations, 1 algorithm, 16 figures; 0 FAIL, 0 WARN; no overfull boxes or undefined refs |
| Sources | 21 cited keys, all with BibTeX entries, all downloaded locally |
| Provenance | 27 of 27 claims match their data files (incl. the new dry claim) |
| Talk vs report numbers | 4 on slides not in report: Giordani pp. 68-69 and two reference IDs (patent, NASA RP number); expected |
| Numbers not in data | ranges' upper bounds read as negatives, paper/page IDs, PLA E 2900 MPa, DOLFINx 0.9: all false alarms, as before |

New since the twelfth check:
- Dry friction 0.30 traced to the source: Stoimenov et al. 2024, conclusion p. 104: dry PLA on steel 9 N static
  friction at 30 N load (mu 0.30), falling about to 0.20 at 70 N. Intro now cites p. 104.
- Dry text read on the rendered pages: intro (p. 2), alpha 14.0 deg (p. 5), dry ring 31.5 mm with sets A/B (p. 9),
  dry FEA 11/11 lock, T/N 0.252-0.257, yield 1.10-1.41x (p. 10), conclusions (p. 13). No leftover mu 0.5, r_o 37 or
  22.6 deg dry text outside the appendix lock-rule tests (which are angle/friction tests, still valid).
- Input/output: caps (d, h) are the only user input; torque from diameter (PBC table), friction from published data,
  push limit from the Arthritis Foundation, in the report intro and slide 3 notes.

Slide text fit (closes the item left open above): Keynote and PowerPoint are installed but did not answer
scripting (AppleEvent timeouts), so the deck still cannot be rendered to images here. Instead check/text_fit.py lays
out every text box on all 22 slides with Arial metrics: 0 overflow. Slide 3's "Fixed: torque from diameter, friction,
push limit" wraps to 2 lines, 48 pt of the box's 81 pt. Figures and layout were looked at in earlier checks and the
only slide content changed since is text on slide 3 and the backup FEA-check figure (rendered and read as PNG).

## Fourteenth check (Dec 10): reviewer's three rounding points

1. Results 5 said "1.16 to 1.23 times the design torque, so at 1.73 to 1.85 times the opening torque": the two-decimal
   ends do not multiply through (1.16 x 1.5 = 1.74). Raw ratios (first-yield torque / design torque, fea_check.json):
   1.1546-1.2304, x1.5 = 1.732-1.846. Now printed as "1.155 to 1.230 times the design torque (1.5 tau), that is 1.732
   to 1.846 times the opening torque"; provenance computes both from the raw torques.
2. Results slide (10) said "Yield at >= 1.16 x torque" next to the 1.5 x opening-torque rule. Now "x design torque",
   as on backup slide 16.
3. Slide 10 notes said "1 mm spare height"; the value is 0.99 mm (ablations.json; the objective caps credit at 1 mm).
   Fixed. Slide 17 said "< roughness in 0.5 s"; report and notes say 0.46 s. Slide now says 0.46 s.
After: report 20 pages 0 FAIL / 0 WARN; deck 0 FAIL / 0 WARN, notes 9:30; text fit 0 overflow; provenance 27/27.

## Fifteenth check (Dec 10): speaker notes rewritten from the team's draft

The team's spoken draft was put into the deck with every number corrected to the data:
- slide 2 torques 0.40-1.16 N m (draft 0.4-1.2); slide 3 inputs are diameter and height only, torque from diameter,
  friction 0.15 and push limit 22.2 N from published sources (draft listed torque and friction as user estimates);
- slide 6 raw space about 4.28 million (4,281,816) and 24.4 % feasible (draft 1.41 million, 23.5 %, from before the
  touching-runs fix);
- slides 11-13 random search median 6 (draft 5);
- slide 10 adds 0.99 mm spare and first yield 1.16-1.23 x design torque.
Kept as checked: 23 N (MMC), 7.1 deg, 281 runs, 1.8 %, 6,397 in 66 s, 9-21.7 N, 12 collision-free poses, 0.13 / 0.12,
BO 4, LLM 4, GP screen 7 with 32 FEA runs.
Title slide notes added by presentation/add_title_notes.py (build_deck.py has no title notes).
After: deck 0 FAIL / 0 WARN, notes 8:18; text fit 0 overflow; provenance 27/27 (talk fragments retargeted to the new
wording); compare_numbers: no talk number missing from the report other than two reference IDs.
