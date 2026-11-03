# Ideas for going beyond the state of the art in accessible makeup packaging

Six project ideas, each tied to a specific gap found in the corpus. Evidence is cited as `[doc-id]`; open it with
`python3 scripts/search.py --doc <id>`. The full analysis is in [BEYOND_SOTA.md](BEYOND_SOTA.md).

**Where the field stands today.** Accessible packaging is designed with checklists and single-number limits, such as "pump force under 13.3 N" `[arthritis-foundation-eou-components]`. It is tested with pass/fail user panels that stop at the first opening `[packaginginsights-full-use-cycle]`. Industry iterates by hand: Degree Inclusive went through 200+ physical prototypes `[degree-inclusive-packagingdigest]`. No one has applied computational design to cosmetic packaging, and no opening force has ever been published for a lipstick, mascara, compact or pump.

---

## 1. Exclusion curves instead of pass/fail

**Gap.** Today a design either passes a guideline or a 20-person panel, or it doesn't `[2019-yoxall-single-portion-packaging-and-the-use-of]`. The best engineering method designs for one fixed "weakest user" `[yoxall-2004-iapri-inclusive-design]`.

**Idea.** For any CAD design, predict *what percentage of each user group cannot use it*, and how that changes as you vary a parameter.
- Sample thousands of virtual users from published strength data:
  - older-adult torque, with a 5th percentile of 1.32 Nm for women `[2025-singh-ergonomic-redesign-of-pill-jars-reducing-hand]`;
  - grip strength in rheumatoid arthritis `[2016-gunay-relationship-between-patient-reported-and-objective-measure]`.
- Compare each user's ability with the force or torque the design demands.
- Plot an exclusion curve per group, e.g. "23% of women over 70 with arthritis can't open this jar; widening the cap 6 mm cuts that to 9%".

**Why it's new.** It joins physics and population data, which no existing tool does. The Cambridge exclusion calculator uses hand-rated demand levels and 1990s UK survey data, with no link to geometry `[cambridge-idtoolkit-pdf]`.

**Build.** CadQuery parametric cap and jar, a Python Monte Carlo sampler, and a sensitivity analysis showing which parameter matters most.

---

## 2. Grip that still works with oily fingers

**Gap.** Makeup users often have cream, oil or foundation on their fingers. Oily fingers can cut grip friction enough that older users can no longer open a pack `[shu-peel-friction-older]`. No design method models this.

**Idea.** Treat finger friction as uncertain (dry, damp, oily) and design cap textures that keep the needed opening torque low under all three conditions.
- Optimise knurl, rib or micro-texture geometry plus material (e.g. a soft-touch over-mould) for the *worst case*, not the average.
- Add a comfort check so grippy textures don't become painful on arthritic fingers `[arthritis-foundation-eou-bottles-bases]`.

**Why it's new.** Robust, contamination-aware closure design does not exist in the literature `[D_computational_methods]`.

**Build.** CadQuery textures and FEniCSx fingertip contact, optionally with a PINN surrogate for speed. Validate with printed caps on a torque rig, with clean vs lotion-coated fingers.

---

## 3. A tactile shade code that blind users can read on a lipstick

**Gap.** Blind users cannot tell makeup shades apart. Colour apps misread shimmer, and shade names like "whisper" carry no meaning `[gulati-2022-ocad-mrp]` `[rnib-small-changes-makeup]`. Existing tactile systems encode only product *type*, such as Kao's shampoo notches `[kao-shampoo-notches]`. Braille specs assume flat surfaces, but lipsticks are small curved cylinders `[2026-gao-text-based-tactile-graphics-generation-for-the-visually]`.

**Idea.** Generate a family of tactile codes, for example shape for lightness band, dot pattern for undertone and texture for finish. Optimise the family so every pair of shades feels as different as possible. Then wrap the code onto curved barrels so the dot spacing stays correct along the surface.
- Add an optional short braille label (e.g. "BRN"). The American Council of the Blind rejects symbols that replace braille `[acb-resolutions-braille-labeling]`.
- Publish it as an open parametric library, unlike trademarked brand-specific systems `[victorialand-cyrus-packagingeurope]`.

**Why it's new.** It solves an unsolved problem (shade identification) on an unaddressed geometry (small curved parts).

**Build.** L-systems or shape grammars for the code family, CadQuery for curved placement, and resin printing, the best printed-braille process found so far `[jicc-2025-braille-printing]`. Validate with a blindfolded identification test, measuring time and errors.

---

## 4. A grammar that invents easier opening mechanisms

**Gap.** Existing work tunes the dimensions of one fixed closure type. Yet the *type* of mechanism matters most: requiring a squeeze and a twist at the same time raised finger-joint stress about 2.5× for only about 30% more force `[lsdyna-inclusive-design-2007]`. Guidelines say to use at most ¼ turn and at most 2 movements `[pac-nz-arthritis-guidelines]`.

**Idea.** Write a design grammar of closure building blocks (lever, wing, flip-top hinge, push-button, magnetic cap, quarter-turn bayonet, twist-up, slide). Tag every rule with what it demands of the user: force, rotation, one or two hands, simultaneous actions, and whether it gives a click or other confirmation. Search the grammar for mechanisms that minimise exclusion (idea 1). Where child resistance is needed, tune it to separate adults from children `[2024-berels-quantifying-removal-torque-for-application-in-a]`.

**Why it's new.** It searches mechanism *topology* for accessibility instead of only tuning parameters.

**Build.** A robot or shape grammar plus graph search, from the course. Score each mechanism with the exclusion model.

---

## 5. One-handed use: make it stand, make it stay

**Gap.** People with one usable hand report that containers tip, slide or spin while they pump or open them `[newmobility-cosmetic-hacks]` `[degree-inclusive-packagingdigest]`. Stability is mentioned often but never measured or designed for `[C_cosmetics_industry_users]`.

**Idea.** Optimise the internal mass distribution, base footprint and friction pads of pump bottles and compacts. The goal is that pressing or opening with one hand never tips or slides the container, across a range of pressing forces and table surfaces. For compacts, design the lid so it opens one-handed against the table.

**Why it's new.** It brings the "make it stand" optimisation from the course to an accessibility problem no one has quantified.

**Build.** The make-it-stand code with an added force at the pump head. Validate with a simple tip and slide test rig across forces.

---

## 6. The first opening-force dataset for makeup (the safest contribution)

**Gap.** There are no published measurements of the force or torque needed to use common cosmetic formats `[A_biomechanics_openability]`. All the cosmetic studies record only whether users succeeded, not forces `[giordani-udesc-cosmetic-older-women]` `[2024-fullmer-exploring-beauty-product-accessibility-for-individuals-wi]`.

**Idea.** Measure 20–30 everyday products:
- lipstick cap pull-off and twist-up torque;
- mascara cap torque and wand pull-out force;
- compact latch force;
- pump and dropper squeeze force;
- jar lid torque.

Compare each against the published limits (13.3 N press, 22.2 N pull, ~1.1 N·m twist) `[pac-nz-arthritis-guidelines]` and against weaker users' strength. Release the data openly.

**Why it matters.**
- It is new, cheap and certain to produce a result.
- It shows which everyday products already exclude people.
- It calibrates ideas 1, 2 and 5, so their simulations match reality, which most of the field never checks.

**Build.** A luggage scale or force gauge plus a torque screwdriver or simple printed torque rig. Needs no human participants, so no ethics approval.

---

## How the ideas fit together

```
          6. measured forces ─────────────► calibrate
                                               │
 4. mechanism grammar ─┐                       ▼
 2. oily-finger grip ──┼──► design ──► 1. exclusion curves ──► best designs ──► print & test
 3. tactile shade code ┤                       ▲
 5. one-handed stability┘                      │
                                     user groups (arthritis, one-handed,
                                     blind, older adults)
```

**Suggested course-project combination:** ideas **6 + 1 + 2**, plus **3 or 5** as a showcase.
1. Measure the real products.
2. Build the exclusion model.
3. Optimise a cap that works with oily fingers.
4. Print the best designs and check prediction against measurement.

That combination gives a concrete claim: *the first physics-based, population-level, contamination-robust design method for cosmetic closures, validated against measured forces*.
