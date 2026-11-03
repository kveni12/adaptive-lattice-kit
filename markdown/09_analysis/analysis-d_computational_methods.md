---
id: analysis-d_computational_methods
title: "Theme D: Computational design methods for accessible packaging and products"
category: analysis
year: "2026"
authors: "this project"
doi: ""
url: ""
status: saved
source_type: analysis
source_file: "../../analysis/D_computational_methods.md"
mit_link: ""
topics: [gripping, opening, torque, friction-texture, dispensing, additive-manufacturing, braille, cosmetics-beauty, digital-human-model, jar, grasp-simulation, parametric-design, screw-cap-closure, anthropometry, older-adults, peeling-tearing, twisting, limb-difference, bottle, generative-optimisation, pump-dispenser, user-trial, machine-learning, exclusion-calculation, ISO-17480, arthritis-rheumatic, dexterity-impairment, compact-palette, survey-interview, co-design, CEN-TS-15945, stroke-hemiplegia, reading-information, lipstick, mascara-eyeliner, actuation-force, tube, diameter-size, finite-element, refill-reuse]
cites: [2017-unlu-comfortyping-program-for-grip-comfort-optimization, 2024-shao-bimanual-grasp-synthesis-for-dexterous-robot-hands]
cited_by: []
related: [analysis-beyond_sota, analysis-a_biomechanics_openability, analysis-c_cosmetics_industry_users, analysis-b_sensory_labeling_regulation, 2022-turpin-grasp-d-differentiable-contact-rich-grasp-synthesis-for-mu, 2026-gao-text-based-tactile-graphics-generation-for-the-visually, 2017-wolniakowski-task-and-context-sensitive-gripper-design-learning, 2024-chen-bodex-scalable-and-efficient-robotic-dexterous-grasp]
---
# Theme D: Computational design methods for accessible packaging and products

Project context: a computational design workflow for accessible makeup and cosmetic packaging. The course toolset is CadQuery, shape grammars, L-systems, FEniCSx, PINNs, "make it stand" optimisation, and robot/design grammars.

Citation convention: `[doc-id]` is the corpus id from `catalog/manifest.csv` or `catalog/literature_candidates.csv`. The read level for each source is given in Section 1. Anything marked **(proposed)** is our own idea, not a claim from the corpus.

---

## 1. Scope and sources read

**Corpus state at time of analysis.** MinerU OCR had not yet produced any files for folders 03 to 08 (only 12 files in 01). Full texts were therefore taken from the PDFs (text extracted with macOS PDFKit) and from saved HTML text pages. Of the 111 items in `04_computational_design_prior_work`, many key papers are `oa_blocked` or `paywalled`. For those papers only the abstract on the metadata card could be used (marked AB below). These include Hokari 2020, Chihara 2019, Unlu 2017, Harih 2025, Takahashi 2021/2023, Li 2025 and Thorsen 2023.

**Full text read (FT), 30 documents**
- FE hand and package interaction (Sheffield): `lsdyna-inclusive-design-2007`, `yoxall-2004-iapri-inclusive-design`
- Package biomechanics: `carse-isb-2009-wrist-kinetics`, `isb-2009-jar-102`, `grid-2020-packaging-ergonomics-review`
- Digital hands and DHM grasping: `hokudai-digital-hand-ergonomics` (Kawaguchi/Endo/Kanai, Hokkaido), `cms-dhm-grasp-planner` (Bourret et al., Dassault/AHFE 2022), `2015-magistris-dynamic-digital-human-models-for-ergonomic-analysis`, `2026-suherdin-integrating-digital-human-modeling-anthropometry-and-hum`, `2025-unegbu-ergonomic-redesign-of-farm-tools-to-reduce`
- Grasp synthesis (robotics and graphics): `2021-liu-synthesizing-diverse-and-physically-stable-grasps-with`, `2022-turpin-grasp-d-differentiable-contact-rich-grasp-synthesis-for-mu`, `2024-chen-bodex-scalable-and-efficient-robotic-dexterous-grasp`, `2024-shao-bimanual-grasp-synthesis-for-dexterous-robot-hands`, `2024-ye-g-hop-generative-hand-object-prior-for-interaction-reconstruct`, `2017-wolniakowski-task-and-context-sensitive-gripper-design-learning`
- Personalised and 3D-printed assistive devices: `2023-park-portable-3d-printed-hand-orthosis-with-spatial-stiffness`, `2026-weerasinghe-systematic-process-for-design-and-manufacturing-of`, `2025-saglam-design-and-evaluation-of-a-hand-anatomy-based-3d-printed`, `2025-wade-implicit-modeling-for-3d-printed-multi-material-computationa`
- Tactile and braille fabrication: `2026-gao-text-based-tactile-graphics-generation-for-the-visually`, `jicc-2025-braille-printing`
- Inclusive-design tools: `cambridge-idtoolkit-pdf` (Inclusive Design Toolkit, exclusion audit), `cambridge-countering-design-exclusion` (EDC tools page), `aptar-inclusive-whitepaper-2024`, `degree-inclusive-packagingdigest`
- Cosmetic and package capability studies: `giordani-udesc-cosmetic-older-women`, `2024-fullmer-exploring-beauty-product-accessibility-for-individuals-wi`, `2025-singh-ergonomic-redesign-of-pill-jars-reducing-hand` (its Appendix A reproduces the Nayak & Queiroga 2004 strength percentiles), `gulati-2022-ocad-mrp`, `arthritis-foundation-eou-bottles-bases` (OCR)

**Abstract or summary page only (AB), about 35 documents**
- Optimisation and comfort: `2020-hokari-computational-method-to-optimize-design-of-gripping`, `2019-chihara-shape-optimization-of-screwdriver-handle-for-improving`, `2017-unlu-comfortyping-program-for-grip-comfort-optimization`, `2025-harih-bioinspired-design-of-ergonomic-tool-handles-using`
- Digital hands: `2021-takahashi-grasp-synthesis-considering-graspability-for-a-digital`, `2023-takahashi-grasp-synthesis-for-digital-hands-in-multiple`, `2016-tsao-using-subject-specific-three-dimensional-3d-anthropometry-da`
- DHM: `2021-ahmed-integrating-human-factors-early-in-the-design`, `2021-demirel-digital-human-modeling-a-review-and-reappraisal`, `2019-wolf-approaching-an-ergonomic-future-an-affordance-based-interact`, `2009-hogberg-digital-human-modelling-for-user-centred-vehicle-design`, `2018-dianat-a-review-of-the-methodology-and-applications`
- Parametric and personalised AT: `2025-li-parametric-design-and-three-dimensional-printing-enabling-occu`, `gatech-parametric-assistive-tool`, `2023-thorsen-a-parametric-3d-printed-assistive-device-for`, `2023-thorsen-from-patient-to-maker-a-workflow`, `2018-gonzalez-an-ergonomic-customized-tool-handle-design-for-precision`, `2023-du-ergonomic-design-and-assessment-of-an-improved`, `2021-kermavnar-the-application-of-additive-manufacturing-3d`, `2026-mikoajewski-ai-based-personalization-of-3d-printed-hand-exoskelet`, `2019-tong-low-cost-sensor-integrated-3d-printed-personalized-prostheti`, `2019-yoo-development-of-3d-printed-myoelectric-hand-orthosis-for`, `2023-zwirnmann-towards-flexible-biolaboratory-automation-container-tax`
- Tactile and braille: `2017-mira-use-of-additive-manufacturing-to-obtain-moulds`, `2021-see-creating-tactile-educational-materials-for-the-visually`, `2021-mukhiddinov-a-systematic-literature-review-on-the-automatic`, `awad-2020-braille-printlets`
- Generative AI: `2026-bilau-inclusive-kitchen-design-for-older-adults-generative`, `2025-kyaw-making-physical-objects-with-generative-ai-and`
- Sheffield, Strathclyde and other packaging studies: `yoxall-2007-getting-to-grips`, `yoxall-2008-size-does-matter`, `yoxall-2010-jar-diameter`, `yoxall-2006-openability-limits`, `2006-yoxall-the-use-of-uncertainty-analysis-for-the`, `strathprints-jar-opening-device`, `shu-peel-friction-older`, `bell-2017-measure-for-measure`, `lefevre-2014-leeds-thesis`, `hamza-2023-twisting-force`, `2011-voigt-manual-abilities-of-the-elderly-handgrip`, `2024-berels-quantifying-removal-torque-for-application-in-a`, `2019-yoxall-single-portion-packaging-and-the-use-of`, `2011-yoxall-dd-cen-ts-15945-2011packaging-ease-of-opening-criteria`, `2014-andreasson-advancements-in-package-opening-simulations` (candidate only, not downloaded), `2017-yoxall-analysis-of-finger-motion-coordination-during-packaging`

**Breadth check.** We keyword-screened `catalog/literature_candidates.csv` (781 works) for: FE, DHM, grasp, topology, generative design, hand model, ML, tactile, braille, torque, anthropometry and personalisation. Outside category 04, the only computational packaging-opening simulation in the whole candidate list is `2014-andreasson-advancements-in-package-opening-simulations`, which covers fracture and peel of a beverage carton. Nothing in the 781 candidates applies computational optimisation to cosmetic packaging.

---

## 2. Taxonomy of computational methods found

Validation levels: **sim** = simulation only. **lab-1** = compared against one subject or a physical bench test. **users(n)** = evaluated with n human users. **users-target(n)** = evaluated with n users from the target impaired or older population.

| Method family | Representative works | Design variables | Objective / evaluation | Validation level |
|---|---|---|---|---|
| **FE hand–package interaction** | `lsdyna-inclusive-design-2007`; `yoxall-2007-getting-to-grips`; `yoxall-2008-size-does-matter` | Grip type, hand dimensions, closure geometry (laser-scanned "squeeze-and-turn" CRC) | Normalised joint-interface compressive and shear stress as a discomfort proxy (LS-DYNA; bone-only hand with spherical joints; prescribed fingertip forces of 6 N squeeze and 2 N turn) | sim, backed by separate video ethnography (no quantitative sim-vs-measurement comparison) |
| **FE grasp simulation + topology optimisation** | `2020-hokari-computational-method-to-optimize-design-of-gripping` (AB) | Element density of the grip region (cylindrical object) | Minimise palm contact-pressure concentration (negatively correlated with comfort) | lab-1: palm pressure checked against one subject, 23 regions, mean abs. difference 7.4 kPa |
| **Coupled MBS/FEM grip-comfort optimisation** | `2017-unlu-comfortyping-program-for-grip-comfort-optimization` (AB) | Handle shape parameters ("AutoDesign") | Pressure distribution on a digital hand | sim + prototype test (details not in abstract) |
| **Bi-objective shape optimisation from subjective data** | `2019-chihara-shape-optimization-of-screwdriver-handle-for-improving` (AB) | Handle length, end diameter, middle diameter | Precision-grip vs power-grip comfort (Pareto front) | users(12), healthy |
| **FE + graded metamaterial handles** | `2025-harih-bioinspired-design-of-ergonomic-tool-handles-using` (AB); `2025-wade-implicit-modeling-for-3d-printed-multi-material-computationa` (FT) | Gyroid infill density/stiffness; volumetric soft–rigid material fraction fields (OpenVCAD, Python) | Peak finger contact pressure and uniformity (Harih). Simulated deformation mapped to material grading, shown on a bicycle seat (Wade) | Harih: sim + users (subjective comfort). Wade: sim vs printed lattice, no users |
| **Data-driven grasp synthesis for a digital hand** | `hokudai-digital-hand-ergonomics` (FT) | Grasp posture of a 28-DOF hand with CT-derived skin mesh; database of measured grasps (21 feature points, MicroScribe) | Plausibility filtering: triangle matching, then joint ROM by IK (262 → 23 candidates), then display visibility (→ 13) | sim (cell-phone case) |
| **Grasp synthesis for impaired digital hands** | `2021-takahashi-grasp-synthesis-considering-graspability-for-a-digital`, `2023-takahashi-grasp-synthesis-for-digital-hands-in-multiple` (AB) | Grasp posture of a hand with limited thumb ROM (carpal tunnel syndrome), musculoskeletal model, soft-finger contact | Mechanically feasible grasps for "virtual usability evaluation of universal design" | sim only |
| **Subject-specific 3D-anthropometric hand models** | `2016-tsao-using-subject-specific-three-dimensional-3d-anthropometry-da` (AB) | Scanned hand segments driven by forward kinematics | Fidelity of functional postures | model verification |
| **Industrial DHM posture and grasp planning** | `cms-dhm-grasp-planner` (FT); `2015-magistris-dynamic-digital-human-models-for-ergonomic-analysis` (FT); `2026-suherdin-integrating-digital-human-modeling-anthropometry-and-hum` (FT); `2025-unegbu-ergonomic-redesign-of-farm-tools-to-reduce` (FT) | Grasp type from bounding-box rules (pinch if D1<60 mm and D2<35 mm; precision-sphere if ≤90×90×50 mm; else medium wrap); workstation/tool geometry with percentile manikins | Plausible posture; RULA/REBA scores | Bourret: sim. Magistris: sim + motion data. Suherdin/Unegbu: users (workers) with REBA/RULA |
| **DHM + surrogate + genetic algorithm** | `2021-ahmed-integrating-human-factors-early-in-the-design` (AB) | Cockpit layout variables; population extremes of manikins | Multi-objective ergonomic accommodation searched by GA on a surrogate | sim |
| **Gripper design learning in dynamic simulation** | `2017-wolniakowski-task-and-context-sensitive-gripper-design-learning` (FT) | 12-parameter parallel gripper (mechanism + finger geometry) | 6 gripper quality indices from dynamic grasp simulation (RobWork) | sim + robot |
| **Differentiable / energy-based grasp synthesis** | `2021-liu-synthesizing-diverse-and-physically-stable-grasps-with`; `2022-turpin-grasp-d-differentiable-contact-rich-grasp-synthesis-for-mu`; `2024-chen-bodex-scalable-and-efficient-robotic-dexterous-grasp`; `2024-shao-bimanual-grasp-synthesis-for-dexterous-robot-hands`; `2024-ye-g-hop-generative-hand-object-prior-for-interaction-reconstruct` (all FT) | Hand pose (MANO, Shadow, Allegro, Leap); object fixed | Differentiable force closure (Liu); differentiable contact sim with SDF + "leaky gradients" (Grasp'D); bilevel QP (BODex: 4.09M grasps, MuJoCo benchmark); bimanual energy (Isaac Gym); diffusion prior over 155 categories (G-HOP) | sim + robot (BODex: 81% real success on Shadow Hand, 20 objects); no human comfort or strength |
| **Parametric configurators for personalised AT** | `gatech-parametric-assistive-tool` / `2025-li-parametric-design-and-three-dimensional-printing-enabling-occu` (AB); `2023-thorsen-a-parametric-3d-printed-assistive-device-for` (AB); `2018-gonzalez-an-ergonomic-customized-tool-handle-design-for-precision` (AB) | Utensil-grip dimensions from hand measurements; print parameters; handle scaled by palm length | OT usability; IPPA and QUEST 2.0 questionnaires; fit | Li: users(12 OTs). Thorsen: users-target(5, CP), with no substantial benefit over the commercial device. Gonzalez: 135 surgeons measured |
| **Scan-to-print personalisation** | `2026-weerasinghe-systematic-process-for-design-and-manufacturing-of`; `2025-saglam-design-and-evaluation-of-a-hand-anatomy-based-3d-printed` (FT); `2023-du-ergonomic-design-and-assessment-of-an-improved` (AB); `2019-tong-low-cost-sensor-integrated-3d-printed-personalized-prostheti`; `2019-yoo-development-of-3d-printed-myoelectric-hand-orthosis-for` | Hand geometry captured, then mesh refinement and iterative printing | Performance odds and comfort; grip/pinch after task; EMG/goniometry | Weerasinghe: users-target(1). Saglam: users(1 healthy). Du: users(30) |
| **Personalised stiffness optimisation (orthosis)** | `2023-park-portable-3d-printed-hand-orthosis-with-spatial-stiffness` (FT) | Soft-region length/thickness (λ1, λ2, h1, h2) of a beam set by measured finger segment lengths | Trade-off: grip aperture vs required assistive force | users-target(10 stroke survivors) |
| **AI personalisation** | `2026-mikoajewski-ai-based-personalization-of-3d-printed-hand-exoskelet` (AB) | Scan + biomechanical model + ML | Fit, comfort, adaptive control | framework and case studies |
| **Generative / fabrication-aware tactile graphics** | `2026-gao-text-based-tactile-graphics-generation-for-the-visually` (FT); `2021-see-creating-tactile-educational-materials-for-the-visually` (AB); `2021-mukhiddinov-a-systematic-literature-review-on-the-automatic` (AB) | 2.5D relief base, tileable normal-map textures, standard braille | Haptic readability, printability (base flattening); preference | users-target (BLV + blindfolded sighted, in person) |
| **3D-printed braille / tactile process comparisons** | `jicc-2025-braille-printing` (FT); `2017-mira-use-of-additive-manufacturing-to-obtain-moulds` (AB); `awad-2020-braille-printlets` | Process (FDM / SLS / resin); AM moulds for thermoforming | Tactile readability (resin best in JICC) | users (small, details limited) |
| **Exclusion estimation** | `cambridge-idtoolkit-pdf`; `cambridge-countering-design-exclusion` (FT) | Ordinal demand level per capability (vision, thinking, dexterity, reach...) | % GB population excluded, based on the 1996/97 Disability Follow-up Survey (Grundy 1999) | survey-based, no physics |
| **Engineering design limits / uncertainty** | `yoxall-2004-iapri-inclusive-design` (FT); `2006-yoxall-the-use-of-uncertainty-analysis-for-the` (AB) | ROPP closure parameters and capping process | Opening equation with human terms fixed at the weakest consumer's limit; FE for thread forces; uncertainty analysis to rank parameters | concept + parametric study |
| **GenAI visualisation / fabrication** | `2026-bilau-inclusive-kitchen-design-for-older-adults-generative`; `2025-kyaw-making-physical-objects-with-generative-ai-and` | Image diffusion (LoRA + ControlNet); text-to-3D to robotic assembly | CLIP semantic alignment; fabricability aspects | sim / demo |

---

## 3. State of the art: what works today

- **FE hand models can explain why particular closures are hard.** The Sheffield LS-DYNA hand showed the problem with "squeeze-and-turn" CRCs. Adding the turn force raised average maximum joint shear stress from 6.5 to 18.0 (normalised), although fingertip force rose only about 30%. Index-finger joints were most affected. The authors recommended separating the squeeze and turn motions [`lsdyna-inclusive-design-2007`]. Earlier FE work linked grip type and hand size to joint stress, with larger hands and some grip types giving lower stresses [`yoxall-2007-getting-to-grips`, `yoxall-2008-size-does-matter`]. Limitations stated in the paper itself: the hand is bone-only, with no skin or soft tissue, arbitrary joint centres, and only one hand geometry [`lsdyna-inclusive-design-2007`].
- **FE grasp simulation can be validated against one subject and used inside topology optimisation.** For a cylindrical grip, simulated palm pressure matched measurement within 7.4 kPa mean absolute difference over 23 regions. Topology optimisation then removed material under the index and middle fingertips [`2020-hokari-computational-method-to-optimize-design-of-gripping`]. This is the closest corpus precedent to "optimise geometry for comfort with a hand simulator in the loop", but it covers static gripping only, not opening tasks.
- **Graded compliance improves comfort.** Medium-stiffness 3D-printed gyroid handles reduced peak contact pressure and were rated most comfortable. The softest handle deformed too much [`2025-harih-bioinspired-design-of-ergonomic-tool-handles-using`]. OpenVCAD now offers a Python implicit-modelling API: SDF geometry plus volume-fraction fields, with FE export to ABAQUS and simulation-driven material grading. It can export for multi-material FDM via standard slicers [`2025-wade-implicit-modeling-for-3d-printed-multi-material-computationa`].
- **Comfort Pareto optimisation from small user panels is established.** Chihara et al. fitted a bi-objective (precision vs power grip) problem from 12 participants' ratings [`2019-chihara-shape-optimization-of-screwdriver-handle-for-improving`].
- **Digital hands produce plausible postures under task constraints.** Hokkaido's 28-DOF CT-mesh hand filters database-matched grasps by arm-joint ROM (IK) and display visibility [`hokudai-digital-hand-ergonomics`]. Takahashi et al. added a ROM-limited thumb (carpal tunnel syndrome) and soft-finger contact, explicitly for virtual evaluation of universal-design products [`2021-takahashi-…`, `2023-takahashi-…`]. Commercial DHM (DELMIA EWD Smart Posturing Engine) chooses grasp type with simple bounding-box rules [`cms-dhm-grasp-planner`].
- **Robotic grasp synthesis is now fast, differentiable and large-scale.** Available methods include differentiable force closure [`2021-liu-…`], contact-rich differentiable simulation on MANO [`2022-turpin-…`], and GPU bilevel optimisation (BODex: thousands of grasps in parallel, more than 49 grasps/s on one 3090, 4.09M-grasp dataset, real Shadow-hand success 81%) [`2024-chen-bodex-…`]. Bimanual synthesis [`2024-shao-…`] and diffusion hand-object priors [`2024-ye-g-hop-…`] also exist. These optimise stability, not human effort, comfort or capability.
- **DHM can be combined with population variability and global search.** A surrogate model plus GA searched cockpit layouts while accommodating anthropometric extremes [`2021-ahmed-…`]. DHM with percentile anthropometry and REBA/RULA is routine in workstation redesign [`2026-suherdin-…`, `2025-unegbu-…`].
- **Parametric personalisation tools for clinicians are feasible.** A GaTech configurator lets OTs adapt utensil-grip models from hand measurements, and 12 OTs rated it positively [`2025-li-…`, `gatech-parametric-assistive-tool`]. Clinical benefit is not yet shown: in a cerebral palsy study (n=5), neither the printed nor the commercial device gave substantial benefit, and the authors call for many model versions and clinical evaluation [`2023-thorsen-a-parametric-…`]. Measurement-driven stiffness optimisation (KAIST orthosis) is the strongest validated example (10 stroke survivors) [`2023-park-…`].
- **Fabrication-aware generative tactile design works for flat reliefs.** Text-to-tactile generation (relief + tileable texture + standard braille, with strict base flattening for printability) was preferred over baselines by BLV and blindfolded participants [`2026-gao-…`]. The print process strongly affects braille legibility, with resin beating FDM and SLS [`jicc-2025-braille-printing`].
- **Package-opening biomechanics is measurable dynamically.** Strathclyde built a jar/bottle rig with two 6-DOF F/T cells and Vicon. Older adults used a higher share of maximal grip (about 44.5% vs 26.7%) and opened more slowly (0.9 vs 1.6 rad/s) [`isb-2009-jar-102`, `strathprints-jar-opening-device`]. Wrist kinetics varied widely within groups [`carse-isb-2009-wrist-kinetics`]. A maximal static torque test therefore "is not sufficient" to describe opening ability [`strathprints-jar-opening-device`]. Dexterity, not strength, is the more sensitive predictor for many pack formats [`bell-2017-measure-for-measure`, `shu-peel-friction-older`].
- **Population-level exclusion estimation exists, but it is ordinal.** The Cambridge exclusion audit maps rated demand levels to the share of the GB population excluded, using the 1996/97 Disability Follow-up Survey, the only dataset with joint multi-capability statistics [`cambridge-idtoolkit-pdf`].
- **Industry practice in cosmetics is co-design plus physical iteration, not computation.** Degree Inclusive used 200+ prototypes, 3D printed in house, then RIM [`degree-inclusive-packagingdigest`]. Aptar's process is ethnography, disability-simulation workshops and qualitative principles ("keep the actuation force as low as possible") [`aptar-inclusive-whitepaper-2024`].

---

## 4. What has not been done for packaging and cosmetics (gap list)

1. **No closed-loop optimisation of closures against population capability distributions.** Sheffield's "engineering approach" fixes human terms at the weakest consumer's limit and optimises the remaining terms deterministically [`yoxall-2004-iapri-inclusive-design`]. Uncertainty analysis was used only to rank parameters [`2006-yoxall-the-use-of-uncertainty-analysis-for-the`]. No work in the corpus minimises a probabilistic exclusion fraction (P[demand(θ) > capability]) over CAD parameters.
2. **FE hand–pack models were never put inside an optimiser, and have not been updated since about 2008.** The LS-DYNA hand has no soft tissue and a single geometry [`lsdyna-inclusive-design-2007`]. Hokari-style topology optimisation covers static cylinders and handles [`2020-hokari-…`], not twisting, flipping, pumping or peeling.
3. **No impaired-hand simulation applied to any package.** The only impaired digital hand (ROM-limited thumb) is simulation-only and generic [`2021-takahashi-…`]. There are no models of arthritic deformity, swollen knuckles limiting flexion (described qualitatively in [`2025-singh-…`]), tremor, spasticity, or one-handed use.
4. **Grasp synthesis ignores human effort and capability limits.** Grasp'D, BODex, Liu and G-HOP optimise force closure and stability for healthy MANO or robot hands [`2022-turpin-…`, `2024-chen-bodex-…`, `2021-liu-…`, `2024-ye-g-hop-…`]. None bounds joint torques with strength data, outputs a required-strength metric, or co-optimises object shape. Wolniakowski co-optimises gripper and finger shape, but for a robot [`2017-wolniakowski-…`].
5. **No computational work on cosmetic-specific mechanisms.** Pumps (actuation force), compacts (hinge and latch pinch), twist-up lipstick, mascara wand pull-out, dropper bulbs and squeeze tubes all lack it. Cosmetic studies in the corpus are empirical or co-design: 33 older women opening 3 skin-care packs [`giordani-udesc-cosmetic-older-women`], UE-disability product testing [`2024-fullmer-…`], and blind/VI co-design [`gulati-2022-ocad-mrp`].
6. **No simulation of contaminated (oily or creamy) fingers.** Oily fingers lowered finger–pack friction enough that older people may lack the strength to open peelable packs [`shu-peel-friction-older`]. This matters especially for cosmetics, since users have lotion or foundation on their hands, but no model or optimisation includes μ as an uncertain parameter.
7. **Exclusion calculators are not linked to geometry or physics.** Demand is rated on ordinal scales, and the data are 1996/97 GB data [`cambridge-idtoolkit-pdf`]. There is no route from a CadQuery parameter to Newton-metres of demand to % excluded.
8. **No predictive model connects package geometry to user outcome.** Inputs in the corpus are diameter–torque trends [`yoxall-2010-jar-diameter`], torque–hand-dimension correlations (thumb width r=0.63) [`hamza-2023-twisting-force`], capability–outcome regressions for cosmetic packs [`giordani-…`], and design-variable lists [`arthritis-foundation-eou-bottles-bases`]. No dataset of (package CAD, opening forces, user success) exists for training or validating a predictor.
9. **No validation bridge between simulation and standards.** ISO 17480 Annex D is a pass/fail panel of 20 older adults (1-minute limit, satisfaction ≥3/5) [`2019-yoxall-single-portion-packaging-and-the-use-of`], and CEN/TS 15945 gives panel methods [`2011-yoxall-dd-cen-ts-15945-…`]. No computational method predicts panel outcomes, and none is calibrated against them.
10. **Personalisation vs mass production is unexplored for packaging.** Parametric AT configurators target utensils and handles [`2025-li-…`, `2023-thorsen-…`]. Packaging needs a small number of SKUs or add-on adaptors, and nobody frames this as a k-variant coverage optimisation.
11. **Tactile identification on small curved, moulded parts has not been addressed.** Generative tactile work targets flat 2.5D plates [`2026-gao-…`]. Braille work is about print process [`jicc-2025-braille-printing`]. There is no fabrication-aware generation of discriminable tactile IDs (shade, product type) for injection-moulded cosmetic components.
12. **Multi-objective trade-offs are untreated.** Child resistance vs senior openability is studied experimentally only (Berels' FSA-tunable CRP, 49 participants) [`2024-berels-…`]. Refill/sustainability vs accessibility is mentioned for Degree's refill pack, but no data or design exists [`degree-inclusive-packagingdigest`].
13. **Validation depth is thin across the field.** Most computational studies are sim-only or n=1–12 [`2026-weerasinghe-…` n=1, `2025-saglam-…` n=1 healthy, `2019-chihara-…` n=12]. Only Park (n=10 stroke) and Du (n=30) are larger.

---

## 5. Technical building blocks available (from the corpus)

**Capability and anthropometric data**
- Nayak & Queiroga 2004 percentiles for older adults aged 55–85 (key grip, pinch II–V, wrist-twist torque; e.g. female torque mean 2.37 Nm, 5th percentile 1.32 Nm; male mean 3.68 Nm, 5th percentile 1.94 Nm), reproduced in Appendix A of [`2025-singh-…`]. Original card: [`nayak-queiroga-2004-strengths`].
- Voigt 2011: 279 German adults, max opening strength on an 85 mm jar and a 31 mm knurled bottle lid, by age and sex [`2011-voigt-manual-abilities-of-the-elderly-handgrip`] (AB).
- Hamza 2023: 30 people aged 60+, max torque vs hand dimensions (thumb width r=0.63, index length r=0.62) [`hamza-2023-twisting-force`].
- Giordani: 33 women aged 60–87, grip, torque (CW/CCW), Moberg dexterity and wrist/hand ROM, related to opening of 3 cosmetic packs [`giordani-udesc-cosmetic-older-women`].
- Dynamic opening forces, young vs old (squeeze, compression, %grip, speed) [`isb-2009-jar-102`, `strathprints-jar-opening-device`, `carse-isb-2009-wrist-kinetics`]; finger coordination [`2017-yoxall-analysis-of-finger-motion-coordination-during-packaging`].
- Finger–pack friction and peel forces, including oily fingers [`shu-peel-friction-older`]; diameter–torque relation [`yoxall-2010-jar-diameter`].
- Finger and thumb joint ROM table [`2025-singh-…`, Table 2]; Cambridge simulation gloves reproduce older reach-to-grasp behaviour in young adults [`lefevre-2014-leeds-thesis`].
- Population exclusion data: 1996/97 Disability Follow-up Survey, used in the Cambridge exclusion calculator [`cambridge-idtoolkit-pdf`].

**Hand models and DHM**
- MANO (used by [`2022-turpin-…`, `2021-liu-…`]).
- Hokkaido 28-DOF digital hand with CT skin mesh [`hokudai-digital-hand-ergonomics`].
- Sheffield LS-DYNA bone hand [`lsdyna-inclusive-design-2007`].
- Subject-specific scanned hands [`2016-tsao-…`].
- Commercial DHMs named: DELMIA/EWD with SPE, Jack, Santos, IMMA [`cms-dhm-grasp-planner`]; XDE-based dynamic DHM [`2015-magistris-…`]; CATIA parametric manikin [`2009-he-application-of-digital-human-model-in-converse`].
- Grasp taxonomy (Feix) as used for rule-based grasp-type choice [`cms-dhm-grasp-planner`].

**Grasp synthesis code and datasets** (referenced in corpus papers)
- Grasp'D (differentiable contact, SDF), with ObMan, ContactPose, ContactDB, GRAB, YCB and ShapeNet objects cited [`2022-turpin-…`].
- BODex code and dataset (MuJoCo benchmark, cuRobo; Shadow, Allegro and Leap hands) [`2024-chen-bodex-…`].
- BimanGrasp dataset (Isaac Gym) [`2024-shao-…`]; G-HOP prior [`2024-ye-g-hop-…`]; GraspIt! as the analytic baseline [`2022-turpin-…`].

**Simulation and fabrication tools**
- LS-DYNA [`lsdyna-inclusive-design-2007`]; ABAQUS export from OpenVCAD [`2025-wade-…`]; RobWork [`2017-wolniakowski-…`]; MBS/FEM coupling [`2017-unlu-…`].
- OpenVCAD Python implicit multi-material API [`2025-wade-…`]; gyroid metamaterial grading [`2025-harih-…`].
- Text2Tactile code [`2026-gao-…`]; TacPic [`2021-see-…`]; text-to-braille 3D model software [`jicc-2025-braille-printing`].

**Evaluation instruments and protocols**
- RULA/REBA [`2025-singh-…`, `2026-suherdin-…`]; IPPA and QUEST 2.0 [`2023-thorsen-…`]; Borg CR10 [`2025-unegbu-…`].
- ISO 17480 Annex D panel [`2019-yoxall-single-portion-…`]; CEN/TS 15945 [`2011-yoxall-dd-cen-ts-…`]; 16 CFR 1700.20 senior/child panel protocol [`cfr-16-1700-20`].
- Torque measurement devices [`yoxall-2006-openability-limits`, `isb-2009-jar-102`].

**Design-variable lists from guidance.** Comfortable closure torque depends on closure diameter and height, closure and container friction, container diameter, and knurl pattern. Strength falls when grip span exceeds about 2.5–3.0 in [`arthritis-foundation-eou-bottles-bases`].

---

## 6. Opportunities to go beyond the state of the art (proposed)

Each pipeline names its representation, simulator, objective, and validation. "Beyond SOTA" refers to the gaps in Section 4 (G#).

### P1. Probabilistic exclusion-minimising closure design (G1, G6, G7, G9)
- **Representation:** CadQuery parametric cap and jar, θ = {cap diameter, cap height, knurl count/depth/profile, wing span and thickness, thread pitch/starts/lead, liner interference}.
- **Demand model:** demand_torque(θ) = thread friction + seal-breaking torque. Liner/seal compression comes from FEniCSx (elastic or hyperelastic). The analytic opening equation follows the structure of Langley & Yoxall [`yoxall-2004-iapri-inclusive-design`].
- **Capability model:** available torque from a user's normal grip force × finger–cap friction μ × effective radius, capped by grip-span strength reduction [`arthritis-foundation-eou-bottles-bases`]. Users are sampled from a Gaussian copula over published marginals [`2025-singh-…` App. A; `2011-voigt-…`; `hamza-2023-twisting-force`]. μ ~ {dry, oily/creamy} scenarios, informed by [`shu-peel-friction-older`].
- **Objective:** minimise E(θ) = P_users,μ[demand(θ) > available(θ, user, μ)], subject to seal/leak torque ≥ spec and, where needed, child-resistance proxy constraints [`2024-berels-…`]. Solve with Bayesian optimisation or CMA-ES. Report an exclusion curve rather than a single worst case.
- **Beyond SOTA:** this replaces the deterministic weakest-user limit [`yoxall-2004-…`] and ordinal exclusion ratings [`cambridge-idtoolkit-pdf`] with a physics-based continuous exclusion estimate tied to CAD.
- **Validation:** print or mould 3–5 designs along the predicted Pareto front. Measure demand torque on a torque rig [`yoxall-2006-openability-limits`] and run an ISO 17480 Annex D panel (20 older adults). Compare predicted vs observed failure counts.

### P2. FEniCSx fingertip-contact comfort with a PINN surrogate (G2, G5)
- Model a hyperelastic fingertip pressed and sheared on a textured cap, wing or compact latch, with penalty contact, in FEniCSx. Train a PINN or neural-operator surrogate over (texture parameters, normal force, shear force).
- **Objective:** minimise peak or concentrated contact pressure, the comfort proxy used by [`2020-hokari-…`] and [`2025-harih-…`], subject to slip-free torque transmission.
- Couple this to P1 as a comfort constraint, so that knurl that is "grippier" but painful is penalised.
- **Validation:** pressure-sensitive film or sensor and subjective ratings, mirroring Hokari's single-subject check but with a target-population panel.

### P3. Impaired-hand differentiable grasp evaluator in the loop (G3, G4)
- Start from MANO or a Grasp'D-style differentiable contact simulation [`2022-turpin-…`] and add:
  - joint ROM limits per phenotype: ROM-limited thumb [`2021-takahashi-…`], reduced flexion from swollen knuckles [`2025-singh-…`];
  - joint-torque limits scaled from strength percentiles.
- Output, per phenotype: the max transmissible twist torque or pump force, and the feasible grasp types.
- Run a bilevel optimisation (outer: package shape θ; inner: best feasible grasp), in the BODex style [`2024-chen-bodex-…`]. This makes "graspability for impaired hands" a differentiable design objective, which no corpus work does.

### P4. Shape and design grammar of opening affordances with exclusion scoring (G5, G7, G12)
- Write a shape grammar over closure and actuator primitives: lever, wing, flip-top hinge, push-pump, magnetic cap, twist-up, peel tab. Tag each rule with demand annotations (force, ROM, bimanual, visual cue).
- Search the grammar (graph search, as in robot design grammars) for mechanisms that minimise combined exclusion across dexterity, vision and cognition.
- Use the LS-DYNA finding that combined squeeze-and-turn actions are disproportionately costly [`lsdyna-inclusive-design-2007`] as a grammar-level penalty on compound simultaneous actions.

### P5. "Make it stand" for one-handed operability (G3, G5)
- Optimise the interior mass distribution (hollowing or ballast) and base footprint of pump bottles and compacts. The goal is that one-handed actuation does not tip, slide or rotate the container, given actuation force at the pump head and table friction.
- This targets the one-handed and limited-mobility use case highlighted in industry (Degree's one-handed hook design [`degree-inclusive-packagingdigest`]) and in UE-disability testing [`2024-fullmer-…`].
- **Validation:** tip and slide tests across a range of pump forces; user trials with one-handed participants.

### P6. L-system and procedural tactile identity codes for moulded cosmetics (G11)
- Generate texture and relief families (L-system ridges, braille-compatible dots) on curved cap and barrel surfaces in CadQuery.
- Optimise pairwise haptic discriminability (a feature distance over spatial-frequency and height descriptors) under fabrication constraints: minimum feature size by process [`jicc-2025-braille-printing`], draft and base-flatness rules [`2026-gao-…`].
- **Validation:** forced-choice identification by blindfolded and BLV users, following Gao's in-person protocol.

### P7. Graded-compliance grips for wands, tubes and lipstick barrels (G2, G5)
- Use OpenVCAD's Python implicit API [`2025-wade-…`] or CadQuery + gyroid infill to grade stiffness along mascara and lipstick barrels. The target is uniform pressure under pinch and tripod grasps, following the medium-stiffness result of [`2025-harih-…`].
- Run FE (FEniCSx or ABAQUS export) to drive the grading. Compare against rigid barrels with the target population.

### P8. k-variant coverage and personalisation layer (G10)
- Cluster the sampled capability population (P1) and solve for k closure or adaptor variants that minimise overall exclusion (a facility-location formulation).
- Expose the variants through an OT-facing configurator in the style of [`2025-li-…`]. This turns one-off AT personalisation into an optimisation problem compatible with mass production.

### P9. Openability dataset and surrogate (G8, G9)
- Build what is missing in the corpus: for N commercial and printed cosmetic packs, record CAD features, measured opening torque/force, and panel outcomes, following the ISO 17480 Annex D or Giordani protocol.
- Train a surrogate (GP or small NN) that predicts exclusion from geometry, then use it to calibrate the P1 and P3 simulators. This is the first sim-to-panel calibration for packaging.

### Mapping to the course toolset

| Course tool | Use in this project |
|---|---|
| CadQuery | Parametric caps, jars, compacts and barrels (P1, P5–P7) |
| FEniCSx | Seal and liner compression, fingertip hyperelastic contact, graded stiffness (P1, P2, P7) |
| PINNs | Contact-pressure surrogate over texture/force space (P2) |
| "Make it stand" | Mass-distribution optimisation for one-handed stability (P5) |
| Shape / design / robot grammars | Opening-affordance mechanism search with demand annotations (P4) |
| L-systems | Tactile ID textures and ridge families (P6) |

**Recommended validation ladder for any pipeline:**
1. Sim vs bench torque/force rig.
2. Sim vs pressure measurement on 1–3 subjects.
3. ISO 17480 Annex D panel (20 older adults) and/or UE-disability participants.

Report predicted vs observed exclusion. This directly addresses gap G13.

