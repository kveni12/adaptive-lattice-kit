---
id: analysis-beyond_sota
title: "Going beyond the state of the art: a computational design workflow for accessible makeup packaging"
category: analysis
year: "2026"
authors: "this project"
doi: ""
url: ""
status: saved
source_type: analysis
source_file: "../../analysis/BEYOND_SOTA.md"
mit_link: ""
topics: [cosmetics-beauty, gripping, torque, dispensing, opening, limb-difference, braille, friction-texture, arthritis-rheumatic, pump-dispenser, twisting, screw-cap-closure, jar, lipstick, parametric-design, older-adults, mascara-eyeliner, reading-information, compact-palette, blind, tremor-parkinsons, peeling-tearing, font-size, user-trial, grasp-simulation, applying, additive-manufacturing, exclusion-calculation, ISO-17480, recyclability, pharmaceutical, stroke-hemiplegia, reclosing, flip-top-hinge, dropper, tactile-marking, co-design, FDA-MoCRA, refill-reuse]
cites: []
cited_by: []
related: [analysis-d_computational_methods, analysis-a_biomechanics_openability, analysis-c_cosmetics_industry_users, analysis-b_sensory_labeling_regulation, delafuente-2006-msu-thesis, 2026-gao-text-based-tactile-graphics-generation-for-the-visually, 2017-wolniakowski-task-and-context-sensitive-gripper-design-learning, cambridge-countering-design-exclusion-linked-idtoolkit]
---
# Going beyond the state of the art: a computational design workflow for accessible makeup packaging

Synthesis of the four corpus analyses:
- [A: biomechanics and openability](A_biomechanics_openability.md)
- [B: sensory access, labelling and regulation](B_sensory_labeling_regulation.md)
- [C: cosmetics industry and users](C_cosmetics_industry_users.md)
- [D: computational methods](D_computational_methods.md)

Every factual claim traces to a corpus document `[doc-id]`. You can open any of them with
`python3 scripts/search.py --doc <id>`. Items marked **(proposal)** are new ideas, not findings.

---

## 1. The state of the art in one page

Five layers are needed to turn "accessible" into a designed object. Today each layer stops short:

| Layer | Where the SOTA is today | Where it stops |
|---|---|---|
| **Knowing users** | Healthy older-adult percentiles: female wrist torque P5 1.32 Nm, mean 2.37 Nm; index pinch P5 24.5 N `[2025-singh-ergonomic-redesign-of-pill-jars-reducing-hand]` (Nayak & Queiroga 2004). Small cosmetic studies: 33 older women opening skincare jars, 42.85% failed one jar `[giordani-udesc-cosmetic-older-women]`; 57 people with upper-limb disability on Rare Beauty products `[2024-fullmer-exploring-beauty-product-accessibility-for-individuals-wi]` | Data are old, small, mostly healthy and **static**. Older adults already use about 44.5% of max grip just to hold the lid `[isb-2009-jar-102]`. There is almost no data for RA, tremor, one-handed or blind users on cosmetics. **No force or torque has ever been published for any cosmetic format** (lipstick, mascara, compact, pump, dropper). |
| **Specifying demand** | Scalar guideline limits: ≤13.3 N pinch or actuation, ≤22.2 N to open (Arthritis Foundation, AF), and 1.1 N·m rotation "often exceeds" capability (Arthritis Australia) `[arthritis-foundation-eou-components]` `[pac-nz-arthritis-guidelines]`. Braille 0.5 mm high, 1.5 mm dot diameter, 2.4–2.5 mm dot pitch, 6 mm cell pitch; contrast ≥4.5:1 `[rnib-accessible-design-guide]` `[2026-gao-text-based-tactile-graphics-generation-for-the-visually]` | One number fits all. Limits ignore diameter, friction, grip type and one- vs two-handed use, although AF names exactly these as the drivers. Braille specs assume **flat** surfaces. No cosmetics-specific limit exists anywhere. |
| **Evaluating a design** | Pass/fail panels: ISO 17480 Annex D uses 20 older adults with a 1-minute limit `[2019-yoxall-single-portion-packaging-and-the-use-of]`; 16 CFR 1700.20 senior panel `[cfr-16-1700-20]`. The Cambridge exclusion audit uses ordinal ratings on 1996/97 UK survey data `[cambridge-idtoolkit-pdf]`. | Binary, slow and post-hoc. Panels **exclude disabled people** `[cfr-16-1700-20]`. There is no continuous, geometry-linked prediction of who is excluded. Testing stops at "first open"; reclosing, dosing, stability and recovery are never measured `[packaginginsights-full-use-cycle]`. |
| **Generating a design** | Industry uses co-design, disability-simulation workshops and many physical prototypes. Degree Inclusive went through 200+ printed prototypes `[degree-inclusive-packagingdigest]`; Aptar uses ethnography plus principles `[aptar-inclusive-whitepaper-2024]`. Research optimises grips with FE and topology optimisation `[2020-hokari-computational-method-to-optimize-design-of-gripping]` and synthesises grasps for robot or healthy hands `[2024-chen-bodex-scalable-and-efficient-robotic-dexterous-grasp]`. | **No computational work on any cosmetic mechanism.** The only packaging FE hand model is bone-only, has one geometry and was never placed in an optimiser `[lsdyna-inclusive-design-2007]`. Sheffield fixes the human at the "weakest user" and optimises deterministically `[yoxall-2004-iapri-inclusive-design]`. Every product is one fixed geometry. |
| **Making and validating** | Process comparisons for printed braille show resin beats FDM and SLS `[jicc-2025-braille-printing]`. Parametric assistive-device configurators are tested with 5–12 users `[gatech-parametric-assistive-tool]` `[2023-thorsen-a-parametric-3d-printed-assistive-device-for]` | Fabrication fidelity and durability (oil, water, abrasion) are uncharacterised. No simulation has been calibrated against a standard panel. Most studies have n=1–12 participants. |

**Four structural gaps the field has not crossed:**

1. **Physics and population are never joined.** No pipeline maps CAD geometry to Newton-metres of demand and then to the percentage of a population excluded.
2. **Accessibility is evaluated per action, never per task cycle.** The cycle is identify → grip → open → dose → apply → close → store/recover.
3. **Design is one-size-fits-all.** This conflicts with the evidence that each package excludes a *different* capability profile `[giordani-udesc-cosmetic-older-women]` and that preferences differ by impairment level `[2024-fullmer-…]`.
4. **Shade identification for blind users is unsolved.** No tactile system encodes *shade*. Kao, P&G and Victorialand encode only product *type* `[kao-shampoo-notches]` `[victorialand-cyrus-packagingeurope]`. The American Council of the Blind rejects symbol-only codes `[acb-resolutions-braille-labeling]`.

---

## 2. The core idea: make accessibility a computable, probabilistic, full-cycle objective tied to CAD (proposal)

**Thesis.** Replace "check against a guideline, then test a panel" with a closed loop. Generate parametric designs. Simulate the physical demand of every step of the makeup task cycle. Sample a population of simulated users with impairment-specific capabilities, including oily fingers and one-handed use. Compute an **exclusion curve**. Optimise geometry, mechanism and tactile coding against exclusion, material use and part count. Fabricate. Measure. Feed the measurements back to recalibrate the models.

```
             ┌──────────────── capability models (per phenotype) ────────────────┐
             │ torque/pinch/grip distributions · ROM limits · tremor amplitude   │
             │ one-handed flag · tactile acuity · vision · friction (dry/oily)   │
             └──────────────────────────────┬─────────────────────────────────────┘
                                            │ Monte Carlo users u ~ P(u)
 ┌─────────────┐   ┌────────────────────────▼───────────────────────────┐
 │ Design space│   │ Task-cycle evaluators (per step s of the routine)  │
 │ CadQuery θ  │──▶│ demand_s(θ): thread+liner FEniCSx · pump spring    │
 │ + mechanism │   │ magnet pull · peel · grasp feasibility (impaired   │
 │   grammar   │   │ hand) · tip/slide stability · tactile legibility   │
 │ + tactile   │   │ on curved surface · label x-height/contrast        │
 │   code      │   └────────────────────────┬───────────────────────────┘
 └─────▲───────┘                            │ P(fail_s | θ,u)
       │                     ┌──────────────▼──────────────┐
       │                     │ Exclusion E(θ) over cycle   │  + material mass
       │   optimiser         │ = P_u[∃ s: demand > ability]│  + part/mould count
       └─────────────────────┤ Pareto / k-variant coverage │  + aesthetics/brand
         (BO, CMA-ES,        └──────────────┬──────────────┘
          grammar search)                   │ best designs
                              ┌─────────────▼──────────────┐
                              │ Fabricate (process-        │
                              │ compensated) → instrumented│
                              │ rig + target-user panel    │
                              └─────────────┬──────────────┘
                                            │ measured forces, failures
                                            └──▶ recalibrate capability & demand models (Bayesian update)
```

**Why this goes beyond SOTA.**
- It turns the deterministic "weakest user" method `[yoxall-2004-iapri-inclusive-design]` into a probabilistic one.
- It turns the ordinal Cambridge audit `[cambridge-idtoolkit-pdf]` into a physics-based one tied to geometry.
- It turns pass/fail panels into **calibration data**, and opening-only testing into **full-cycle** evaluation.
- No document in the corpus (≈350 items, plus ≈780 screened abstracts) does any of these for packaging, let alone cosmetics `[D §1 breadth check]`.

---

## 3. Innovation ideas, ranked

Novelty is judged against the corpus. Feasibility is judged for a semester project using the course toolset: CadQuery, FEniCSx, PINNs, "make it stand", shape/robot grammars and L-systems.

| # | Idea | Gap it closes | Novelty | Feasibility | Course tools |
|---|---|---|---|---|---|
| **I1** | Probabilistic full-task-cycle exclusion objective | 1, 2 | ★★★ | ★★★ | Python, CadQuery |
| **I2** | Physics demand models for cosmetic mechanisms + contamination-aware friction | no cosmetic data; oily fingers | ★★★ | ★★★ | FEniCSx, CadQuery |
| **I3** | Generative tactile **shade** code on curved surfaces, with a braille layer | 4; curved tactile | ★★★ | ★★☆ | L-systems, CadQuery, printing |
| **I4** | Opening-mechanism grammar with demand annotations | simultaneous-action penalty; mechanism search | ★★★ | ★★☆ | shape / robot grammars |
| **I5** | One-handed stability optimisation for pumps and compacts | stability never measured | ★★☆ | ★★★ | make-it-stand |
| **I6** | k-variant coverage and retrofit adapters (mass customisation) | 3; sustainability; stigma | ★★★ | ★★☆ | clustering, CadQuery |
| **I7** | Impaired-hand grasp feasibility as a design constraint | grasp synthesis ignores human limits | ★★★ | ★☆☆ | MANO / differentiable grasp |
| **I8** | Graded-compliance applicators for tremor and weak pinch, with a PINN contact surrogate | precision application | ★★☆ | ★★☆ | FEniCSx, PINN |
| **I9** | Label layout solver: compliance + legibility + material-aware contrast | "easily legible" has no metric | ★★☆ | ★★★ | optimisation |
| **I10** | First cosmetic openability benchmark + sim-to-panel calibration | no data; no validation bridge | ★★★ | ★★★ | torque rig, printing |
| **I11** | Process-compensated tactile fabrication with durability loop | fidelity, durability | ★★☆ | ★★☆ | printing, metrology |
| **I12** | Sustainability as a co-objective (mass, mono-material, refill usability) | accessibility vs plastic conflict | ★★☆ | ★★★ | multi-objective |

### I1. Probabilistic full-task-cycle exclusion (the backbone)
- **What.** Model the routine as a task graph: identify, grip, open, dose, apply, close, store, recover `[aptar-inclusive-whitepaper-2024]` `[packaginginsights-full-use-cycle]`. For a design θ and a sampled user u, each step s has a demand d_s(θ) and an ability a_s(u, context). The objective is
  E(θ) = P_u[ ∃ s : d_s(θ) > a_s(u) ]
  reported as **exclusion curves per phenotype**, for example "% of women aged 70+ with RA who cannot complete the lipstick cycle one-handed".
- **Capability model.** Fit a Gaussian copula over published marginals:
  - Nayak & Queiroga percentiles `[2025-singh-…]`;
  - age-band torque and grip `[giordani-…]`;
  - RA grip median 16.7 kg and pinch `[2016-gunay-relationship-between-patient-reported-and-objective-measure]`;
  - thumb-width→torque r=0.63 `[hamza-2023-twisting-force]`;
  - a *usable fraction* of maximum to cover stabilisation load (older adults use about 44.5% of grip on the lid) `[isb-2009-jar-102]`.
- **Beyond SOTA.** This is a continuous, geometry-linked exclusion estimate, where today there is the deterministic weakest-user approach `[yoxall-2004-iapri-inclusive-design]` and ordinal ratings `[cambridge-idtoolkit-pdf]`. It is also the first evaluation that covers reclosing, dosing and recovery, not just first open.
- **Deliverable.** An `exclusion.py` library: designs in, curves out, with sensitivity analysis (Sobol indices showing which parameters drive exclusion, extending `[2006-yoxall-the-use-of-uncertainty-analysis-for-the]`).

### I2. Demand models for cosmetic mechanisms, including oily fingers
- **What.** Parametric demand functions for the formats no one has modelled:
  - screw jar: thread friction + liner compression in FEniCSx + pilfer band;
  - lipstick cap: interference-fit pull-off force;
  - twist-up lipstick: drive torque;
  - mascara: wand withdrawal through the wiper;
  - compact: hinge plus magnetic latch pull;
  - pump: spring force over the stroke;
  - dropper: bulb buckling force.
- **Key twist.** Treat finger–pack friction μ as an *uncertain, context-dependent* variable: dry vs cream- or oil-coated fingers. Oil can lower μ enough to prevent opening `[shu-peel-friction-older]`, and makeup users routinely have product on their hands. Optimise textures and over-mould materials for **robust** grip.
- **Novelty.** The corpus contains no cosmetic demand model and no contamination-aware openability model `[A §5 gaps 1, 5]` `[D gap 6]`.
- **Validation.** 3D-print the closures so they genuinely release, and measure them on a torque/force rig, Carse-style `[isb-2009-jar-102]`.

### I3. Generative tactile shade code on curved surfaces, plus braille
- **What.** Encode shade as lightness band × undertone × finish using tactile primitives: shape class, dot count and position, texture frequency. The L-system grammar generates the families; seed it with the co-designed semantics where triangle, square and round stand for dark, medium and light `[gulati-2022-ocad-mrp]`.
- **Constraints and objective.**
  - Maximise pairwise **haptic discriminability**, using a descriptor distance over spatial frequency and relief height.
  - Respect fabrication minima: dot 0.4–0.5 mm high, 1.5 mm diameter, pitch 2.4–2.5 / 6 mm `[2026-gao-…]` `[microsoft-creating-accessible-packaging]`.
  - Map the code onto cylinders and domes with geodesic parameterisation, and bound local curvature under each cell. Gao flattens the base precisely because sub-mm variation ruins readability `[2026-gao-…]`.
  - Add an **optional braille abbreviation layer** (e.g. "BRN") to meet the American Council of the Blind's objection `[acb-resolutions-braille-labeling]`.
  - Release the code as an **open** parametric library, unlike trademarked systems `[victorialand-cyrus-packagingeurope]`.
- **Novelty.** Tactile shade coding is unsolved and no standard covers it `[B gap 3]`. Tactile generation on curved, moulded parts has not been done `[D gap 11]`.
- **Validation.** Forced-choice identification with blindfolded and blind or low-vision participants, measuring time and error, following Gao's protocol.

### I4. Opening-mechanism grammar with demand annotations
- **What.** A shape/robot-style grammar over closure and actuator primitives: lever, wing, flip-top hinge, push-pump, magnetic cap, quarter-turn bayonet, twist-up, peel tab. Each rule carries demand annotations: force, rotation angle, number of hands, simultaneous actions, visual and tactile cue.
- **Search target.** Search the grammar for mechanisms that minimise I1 exclusion.
- **Hard penalties.**
  - Simultaneous actions: squeeze-and-turn raised joint stress about 2.5–2.8× for about 30% more force `[lsdyna-inclusive-design-2007]`.
  - More than ¼ turn per movement, or more than two movements `[pac-nz-arthritis-guidelines]`.
- **Child resistance.** Where it is required (some nail and peel products), add a tunable functional-surface-area parameter to maximise adult–child torque separation. The best separation was found at 50–80% functional surface area `[2024-berels-quantifying-removal-torque-for-application-in-a]`.
- **Novelty.** No corpus work searches mechanism *topology* for accessibility. Existing work tunes parameters of one fixed concept.

### I5. "Make it stand" for one-handed use
- **What.** Optimise the internal mass distribution, ballast, base footprint and friction pads so that one-handed pump actuation does not tip, slide or rotate the container, over a range of actuation forces and table friction. Apply the same to compacts that must stay put while a single hand opens them.
- **Evidence for the need.** One-handed users report containers moving, tipping or rotating `[newmobility-cosmetic-hacks]` `[degree-inclusive-packagingdigest]`. Stability is raised repeatedly but never measured `[C gap 4]`.
- **Fit.** This maps directly onto the course's make-it-stand assignment.

### I6. k-variant coverage and retrofit adapters (one-size-fits-*k*)
- **What.** Cluster the I1 simulated population. Solve a facility-location problem: choose k closure or grip variants (or add-on adapters) that minimise total exclusion, trading k against tooling cost (Kao's notches doubled its mould count `[kao-shampoo-notches]`).
- **Retrofit path.** Scan or measure an existing mainstream lipstick, mascara or compact and generate a printable sleeve, wing or paddle sized to the user's capability profile. This extends ByStorm's compatibility-checker idea `[bystorm-pida-2026]`.
- **Why it matters.**
  - It answers the **stigma** gap: users want the same products their friends use `[glossy-beauty-accessibility]`.
  - It answers the **sustainability** gap: no new primary pack `[elf-pagonis-casacolina]`.
  - It converts one-off assistive-device personalisation `[gatech-parametric-assistive-tool]` into a mass-production-compatible optimisation.

### I7. Impaired-hand grasp feasibility in the loop (stretch goal)
- **What.** A bilevel optimisation: the outer loop varies the package shape; the inner loop finds the best grasp, Grasp'D/BODex-style `[2022-turpin-grasp-d-differentiable-contact-rich-grasp-synthesis-for-mu]` `[2024-chen-bodex-…]`.
- **The hand model.** MANO, constrained by:
  - phenotype ROM limits, such as a ROM-limited thumb `[2021-takahashi-grasp-synthesis-considering-graspability-for-a-digital]`;
  - per-finger force caps taken from pinch percentiles;
  - a pressure penalty on arthritic joints.
- **Output per phenotype.** Whether a grasp exists that delivers the required torque or force within the caps, one-handed and two-handed.
- **Novelty.** Grasp synthesis currently ignores human strength and comfort, and no impaired hand has been applied to any package `[D gaps 3–4]`.

### I8. Graded-compliance applicators for precision tasks
- **What.**
  - Grade the stiffness of mascara, eyeliner and lipstick barrels with gyroid infill (OpenVCAD/CadQuery) for uniform pressure under tripod and key pinch `[2025-harih-bioinspired-design-of-ergonomic-tool-handles-using]` `[2025-wade-implicit-modeling-for-3d-printed-multi-material-computationa]`.
  - Train a PINN or FEniCSx surrogate of fingertip contact over texture and force.
  - Add parametric rest points and finger rings for tremor, in the style of Guide Beauty `[guide-beauty-vam]`.
- **Why.** Precision application is the most-cited makeup-specific barrier `[2024-fullmer-…]`, yet today it is solved only by a few fixed tools or by expensive devices like HAPTA `[brainandlife-accessible-cosmetics]`.

### I9. Label layout solver with material-aware contrast
- **What.** Constrained layout on the developable surface of the pack.
- **Hard legal floors.**
  - US: ingredients ≥1/16 in, dropping to 1/32 in under 12 in²; net-content height by PDP area `[fda-cosmetics-labeling-guide]`.
  - EU Art. 19 particulars `[eu-cosmetics-reg-1223-2009]`.
- **Objective and fallback.** Maximise minimum x-height, using EC medicines ≥1.4 mm and RNIB 14 pt as targets `[ec-readability-guideline-2009]` `[rnib-accessible-design-guide]`. When the label does not fit, automatically choose the Art. 19(2) leaflet or tag.
- **Contrast.** Replace screen-derived contrast ratios with rendered contrast on glossy, metallic or soft-touch substrates under bathroom lighting, plus a low-vision simulation `[B O1–O2]`.

### I10. The first cosmetic openability benchmark (cheap, publishable)
- **What.**
  - Measure pull, twist, squeeze and actuation forces on 20–30 commercial cosmetic formats.
  - Compare them against the AF 13.3 / 22.2 N limits and the NQ P5 capabilities.
  - Release the result as an open dataset of CAD features, forces and, later, panel outcomes.
- **Why.** Nothing like this exists `[A gap 1]` `[D gap 8]`. It also calibrates I1/I2, and it is the most defensible contribution even if everything else slips.
- **Validation ladder.**
  1. Simulation vs bench rig.
  2. Simulation vs pressure film on 1–3 subjects.
  3. An ISO 17480 Annex D style panel (20 older adults) and/or participants with upper-limb disability.
  4. Report **predicted vs observed exclusion**, which is the first simulation-to-panel calibration for packaging `[D gap 9]`.

### I11–I12 (supporting)
- **I11 Process-compensated tactile fabrication.**
  - Model commanded vs achieved dot height per process: FDM undershoots, SLS is rough, UV varnish needs at least 12 layers `[jicc-2025-braille-printing]`, and also emboss and shrink-sleeve.
  - Pre-compensate the geometry.
  - Test durability under oil, water and abrasion `[B gap 8]`.
- **I12 Sustainability co-objective.**
  - Add material mass, mono-material recyclability and *usability as the pack empties* (soft refill packs get harder to use) as objectives `[aptar-inclusive-whitepaper-2024]`.
  - Put the accessibility-vs-plastic trade-off that brands describe on an explicit Pareto front `[elf-pagonis-casacolina]` `[glossy-beauty-accessibility]`.
  - Note that EU PPWR 2025/40 applies from 12 Aug 2026 `[eu-ppwr-2025-40]`.

---

## 4. A recommended scope for the course project

A single coherent pipeline with a **clear novelty claim** and a **physical validation**:

> **"Exclusion-optimal makeup closures: a probabilistic, task-cycle, physics-based design
> pipeline with contamination-robust grip and tactile shade identification."**

| Week | Build | Output |
|---|---|---|
| 1 | **I10-lite**: measure 8–10 cosmetic closures (lipstick cap, jar, mascara, compact, pump) with a luggage-scale or torque-screwdriver rig | first cosmetic force table |
| 2 | **I1** capability sampler (copula over NQ, Giordani, Gunay, Hamza), task-graph exclusion, sensitivity analysis | `exclusion.py`, curves for the commercial set |
| 3 | **I2** CadQuery parametric jar and lipstick cap; FEniCSx liner/interference model; μ scenarios (dry/oily) | demand(θ) functions |
| 4 | **Optimise** with BO/CMA-ES over θ: exclusion vs material mass Pareto; **I4-lite**: 4–6 mechanism alternatives scored | Pareto fronts, best designs |
| 5 | **I3-lite** tactile shade code (L-system family, discriminability optimisation) on a lipstick barrel; **I5** stability check for a pump | printed prototypes |
| 6 | Print and measure the predicted Pareto designs; small identification test (blindfolded); predicted vs measured | validation plot, report |

**Contribution claims this scope supports:**
1. the first published opening/actuation forces for cosmetic formats;
2. the first CAD-linked, probabilistic, full-cycle exclusion objective;
3. the first contamination-robust closure optimisation;
4. a tactile shade code designed computationally for curved packs;
5. a simulation-vs-measurement check, which most of the field lacks.

---

## 5. Constraint cheat sheet (seed values for the pipeline)

| Quantity | Value | Source |
|---|---|---|
| Wrist-twist torque, women aged 55–85 | mean 2.37, P5 1.32, P50 2.20 Nm | `[2025-singh-…]` (NQ 2004) |
| Wrist-twist torque, men aged 55–85 | mean 3.68, P5 1.94 Nm | same |
| Index pinch / key grip, women aged 55–85 | P5 24.5 N / 44.2 N | same |
| Opening torque, older women, by age band (cosmetic study) | 3.0 → 2.3 → 2.2 Nm (60s → 80s) | `[giordani-…]` |
| RA grip strength | median 16.7 kg (range 2.6–41.2) | `[2016-gunay-…]` |
| Share of max grip used to hold the lid (older adults) | ≈44.5% (young ≈26.7%) | `[isb-2009-jar-102]` |
| Torque vs thumb width | r = 0.63 | `[hamza-2023-twisting-force]` |
| Actuation (pump, spray, flip-top) | < 13.3 N (3 lb) | `[arthritis-foundation-eou-components]` |
| Open / pull, multi-finger | ≤ 22.2 N (5 lb) | `[arthritis-foundation-eou-components]` `[pac-nz-arthritis-guidelines]` |
| Rotation from factory seal | > 1.1 N·m "often exceeds" capability; ≤ ¼ turn, ≤ 2 movements | `[pac-nz-arthritis-guidelines]` |
| One-hand grip span | ≤ 71 mm (AU); < 63.5 mm (AF handles) | `[pac-nz-arthritis-guidelines]` `[arthritis-foundation-eou-bottles-bases]` |
| Braille dot height / diameter / pitch / cell pitch | 0.4–0.5 / 1.5 / 2.4–2.5 / 6 mm | `[2026-gao-…]` `[microsoft-creating-accessible-packaging]` |
| Tactile relief; tactile symbol size | 0.5–1.5 mm raised; ≥ 11×13 mm | `[rnib-accessible-design-guide]` |
| Text contrast | ≥ 4.5:1, ≥ 7:1 for key information | `[rnib-accessible-design-guide]` |
| Min x-height (EU medicines precedent) | 1.4 mm | `[ec-readability-guideline-2009]` |
| US ingredient type size | ≥ 1/16 in; ≥ 1/32 in if label area < 12 in² | `[fda-cosmetics-labeling-guide]` |
| FE squeeze-and-turn penalty | ≈30% more force → ≈2.5–2.8× joint stress | `[lsdyna-inclusive-design-2007]` |
| Child-resistant tuning window | 50–80% functional surface area | `[2024-berels-…]` |

Pull more values with `python3 scripts/search.py --values torque` (or `pinch`, `braille`, `pump`).

---

## 6. Caveats

- **Old and narrow capability data.** The main percentile set (NQ 2004) is healthy UK adults aged 55–85. Disease-specific torque data for RA, PD, stroke and SCI are essentially absent. Treat I1 outputs as **relative** comparisons until I10 calibration.
- **Abstract-only values.** Some values come from abstracts or record cards (marked "card" or AB in A–D). Check them against the full text before using them in a spec. About 170 items are abstract-only; `catalog/mit_access_list.md` lists them with MIT links.
- **Paywalled standards.** ISO 17480, 19809, 22015, 11156 and 17351 are paywalled, so only their scopes and tables of contents were used. Check MIT Libraries' standards access before building a certification claim.
- **User studies need approval.** Any study with disabled or older participants needs MIT COUHES approval. Design the I10 bench work so it needs none.
- **Regulatory scope.** No jurisdiction mandates cosmetic packaging accessibility today. The EAA packaging clause covers ICT products, not cosmetics `[B §4]`. Frame regulation as precedent and market pull, not compliance.

---

## 7. Using the knowledge base for each idea

```bash
python3 scripts/search.py torque closure older --since 2005        # I1/I2 capability & demand
python3 scripts/search.py oily friction OR 'contaminat*' --passages   # I2 contamination
python3 scripts/search.py braille curved OR cylindrical --passages  # I3 curved tactile
python3 scripts/search.py --topic tactile-marking                   # I3 prior codes
python3 scripts/search.py simultaneous squeeze turn                 # I4 mechanism penalties
python3 scripts/search.py one-handed tip OR stability               # I5
python3 scripts/search.py --topic limb-difference                   # I5/I6 users
python3 scripts/search.py --topic grasp-simulation                  # I7
python3 scripts/search.py tremor eyeliner applicator                # I8
python3 scripts/search.py legible contrast label -c regulatory      # I9
python3 scripts/search.py --values pump --unit N                    # I10 seed values
```

