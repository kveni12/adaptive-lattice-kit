---
id: analysis-a_biomechanics_openability
title: "Theme A: Physical accessibility and the biomechanics of opening and using packaging"
category: analysis
year: "2026"
authors: "this project"
doi: ""
url: ""
status: saved
source_type: analysis
source_file: "../../analysis/A_biomechanics_openability.md"
mit_link: ""
topics: [gripping, torque, opening, screw-cap-closure, jar, cosmetics-beauty, arthritis-rheumatic, older-adults, dispensing, friction-texture, bottle, twisting, children, pharmaceutical, peeling-tearing, pump-dispenser, grasp-simulation, limb-difference, dexterity-impairment, anthropometry, food-beverage, digital-human-model, ISO-17480, lipstick, survey-interview, parametric-design, compact-palette, grip-strength, biomechanical-measurement, CEN-TS-15945, stroke-hemiplegia, dropper, pinch-strength, user-trial, tremor-parkinsons, applying, flip-top-hinge, mascara-eyeliner, blister-ptp, actuation-force, exclusion-calculation, pouch-sachet, diameter-size, ISO-8317]
cites: [2017-unlu-comfortyping-program-for-grip-comfort-optimization]
cited_by: []
related: [analysis-d_computational_methods, analysis-beyond_sota, analysis-c_cosmetics_industry_users, arthritis-foundation-eou-components, analysis-b_sensory_labeling_regulation, delafuente-2006-msu-thesis, yoxall-2004-iapri-inclusive-design, 2025-singh-ergonomic-redesign-of-pill-jars-reducing-hand]
---
# Theme A: Physical accessibility and the biomechanics of opening and using packaging

State-of-the-art map for a computational design workflow for accessible makeup and cosmetic packaging.
Built only from the local corpus (`corpus/`, `catalog/manifest.csv`), with no web fetching. Every number below comes from a document in the corpus and is cited by its `[doc-id]`. A value read from a chart rather than a table or the text is marked "(read from chart)".

---

## 1. Scope and sources read

**Read in full (full text, OCR or PDF):**
- `arthritis-foundation-eou-bottles-bases`: AF/Target/IDARI Ease of Use guide (OCR, whole document)
- `arthritis-foundation-eou-components`: AF guide for flip-tops, disc tops, twist-offs, spray caps, pumps and triggers (OCR, quantitative sections and references)
- `pac-nz-arthritis-guidelines`: PAC NZ edition of the Arthritis Australia / GTRI Food Packaging Design Accessibility Guidelines (OCR). The original `arthritis-australia-food-pkg-guidelines-2018` failed to download, so this document is the corpus's copy of the Arthritis Australia criteria.
- `cfr-16-1700-20`: US 16 CFR 1700.20 test procedure for special packaging, child and senior-adult panels (OCR)
- `iso-17480-din-toc`: table of contents for ISO 17480 (the full standard is paywalled)
- `carse-isb-2009-wrist-kinetics`, `isb-2009-jar-102`: Carse, Thomson and Stansfield, ISB 2009 short papers with full data tables
- `yoxall-2004-iapri-inclusive-design`: Langley, Yoxall et al., the engineering-equation approach to openability (ROPP closure)
- `lsdyna-inclusive-design-2007`: Luxmoore and Yoxall, an LS-DYNA FE hand model of a squeeze-and-turn child-resistant closure
- `giordani-udesc-cosmetic-older-women`: Giordani (UDESC) MSc dissertation on older women opening skincare packaging (Portuguese full text)
- `2025-singh-ergonomic-redesign-of-pill-jars-reducing-hand`: Singh, a RULA study of pill-jar redesign. Its Appendix A reproduces the Nayak and Queiroga (2004) percentile tables.
- `2024-fullmer-exploring-beauty-product-accessibility-for-individuals-wi`: Fullmer et al., a medRxiv trial of Rare Beauty products with upper-extremity disability
- `2016-gunay-relationship-between-patient-reported-and-objective-measure`: grip and pinch strength in rheumatoid arthritis
- `hokudai-digital-hand-ergonomics`: Kawaguchi, Endo and Kanai, grasp synthesis with a digital hand
- `cms-dhm-grasp-planner`: Bourret et al., a DHM grasp planner in DELMIA (introduction and abstract)
- `grid-2020-packaging-ergonomics-review`: Bošnjaković and Vladić, a review of methods for evaluating packaging ergonomics (the extractable text)

**Read as abstract or landing-page text (no full text in the corpus):**
`strathprints-jar-opening-device` (Carse 2011), `shu-peel-friction-older` (Canty, Lewis and Yoxall 2013), `bell-2017-measure-for-measure`, `yoxall-2006-openability-limits`, `yoxall-2007-getting-to-grips`, `yoxall-2008-size-does-matter`, `yoxall-2010-jar-diameter`, `langley-2005-inclusive-containers`, `hamza-2023-twisting-force`, `lefevre-2014-leeds-thesis`, `goodman-deane-2016-designing-inclusive-packaging`, `jged-assistant-opener`, `2006-yoxall-the-use-of-uncertainty-analysis-for-the`, `2009-carse-use-of-biomechanical-data-in-the-inclusive`, `2009-bix-is-the-test-of-senior-friendly-child-resistant`, `2011-voigt-manual-abilities-of-the-elderly-handgrip`, `2012-silva-openability-of-soft-drinks-pet-packagings`, `2013-rowson-rating-accessibility-of-packaging-a-medical-packaging`, `2013-sormunen-critical-factors-in-opening-pharmaceutical-packages-a`, `2016-wenk-evaluation-of-the-accessibility-of-selected-packaging`, `2017-yoxall-analysis-of-finger-motion-coordination-during-packaging`, `2019-yoxall-single-portion-packaging-and-the-use-of`, `2019-braunmunker-the-package-barrier-to-user-adherence-comparative`, `2024-berels-quantifying-removal-torque-for-application-in-a`, `2023-sadamoto-feasibility-of-child-resistant-and-senior-friendly-press`, `1988-keram-quantifying-the-ease-or-difficulty-older-persons`, `2024-srisuro-packaging-design-implications-for-senior-consumers-ease`, `2022-conn-packaging-accessibility-developing-a-comparison-tool-for`, `2026-jian-prioritizing-usability-attributes-in-bottled-food-packaging`, `2026-jian-designing-age-friendly-bottled-food-packaging-usability-chal`, `2026-costa-survey-on-accessibility-of-packaging-in-the`, `2016-lorenzini-medication-packaging-and-older-patients-a-systematic`, `2015-butlewski-unit-package-opening-design-for-the-elderly`, `2020-hokari-computational-method-to-optimize-design-of-gripping`, `2021-takahashi-grasp-synthesis-considering-graspability-for-a-digital`, `2023-takahashi-grasp-synthesis-for-digital-hands-in-multiple`, `2017-unlu-comfortyping-program-for-grip-comfort-optimization`, `2019-chihara-shape-optimization-of-screwdriver-handle-for-improving`, `2016-tsao-using-subject-specific-three-dimensional-3d-anthropometry-da`, `2021-demirel-digital-human-modeling-a-review-and-reappraisal`, `2022-turpin-grasp-d-differentiable-contact-rich-grasp-synthesis-for-mu`, `2021-liu-synthesizing-diverse-and-physically-stable-grasps-with`, `2024-aleya-innovation-in-makeup-applicator-for-hand-disability`, `2024-kubota-potential-of-aluminum-drug-packages-with-press-through`.

**Standards cards only (paywalled):** `iso-17480-2015`, `iso-22015-2019`, `cen-ts-15945`, `en-iso-8317-2015`, `iso-24553-2023`, `iso-11156-2011`.

**Community and industry context:** `brainandlife-accessible-cosmetics`, `packaginginsights-inclusive-design-2025`, `cambridge-countering-design-exclusion`, `microsoft-creating-accessible-packaging`.

**Not usable in this pass:**
- `carse-2010-phd-thesis`: only the repository landing page was saved; the thesis PDF is not in the corpus.
- `nayak-queiroga-2004-strengths`, `uow-grip-pinch-openability`, `uow-hospital-packaging-openability`, `elton-2012-lboro-thesis`, `gerontechnology-crc-older`, `magic-hand-opener`: the pages were saved empty.
- `chavalkul-2009-bcu-phd` (49 MB) and `delafuente-2006-msu-thesis` (28 MB): the PDFs could not be text-extracted with the tools available, so only their cards were used.
- `arthritis-australia-food-pkg-guidelines-2018`, `healthshare-nsw-*`, `miescher-2016-*`, `ardin-2025-*`: the downloads failed.

---

## 2. State of the art: what is known

**Strength declines with age, and torque falls faster than grip.**
- In 150 healthy adults aged 55–85, female wrist-twisting torque was about 64% of male torque (mean 2.37 vs 3.68 Nm). The female 5th percentile was 1.32 Nm [2025-singh-ergonomic-redesign-of-pill-jars-reducing-hand, Appendix A reproducing Nayak & Queiroga 2004].
- In older Brazilian women (n=33), maximum opening torque on an instrumented dummy package fell significantly from the 60–69 to the 80–89 age band, in both directions (p=0.030 and p=0.037) [giordani-udesc-cosmetic-older-women].
- In 30 adults aged 60 and over, maximum bottle-cap torque differed significantly between the 60–69/70–79 groups and the 80–89 group. Torque correlated with thumb width (r=0.63) and index finger length (r=0.62), so hand anthropometry predicts torque capability [hamza-2023-twisting-force].
- In 279 German adults, age effects showed up mainly in opening strength (85 mm smooth jar lid; 31 mm knurled bottle lid) rather than in grip. Elderly men showed the largest opening strengths [2011-voigt-manual-abilities-of-the-elderly-handgrip].

**Strength alone does not explain failure; dexterity and technique matter as much or more.**
- In hospital packs, dexterity was a more sensitive and reliable predictor of pack failure than grip strength. Water bottles, single-portion cartons and cheese portions performed worst [bell-2017-measure-for-measure].
- For rigid peelable-lid containers, the peel force needed was below the forces users could produce, so the barrier is dexterity. Oily fingers can lower the finger–pack friction coefficient enough that older users cannot open the pack [shu-peel-friction-older]. This is directly relevant to cosmetics, where fingers are often coated in cream or oil.
- During dynamic jar opening, older adults used a larger share of their maximum grip (40% vs 27%), loaded the lid more slowly and opened it more slowly. The authors conclude that "a simple maximal torque test is not sufficient" to describe older adults' ability [strathprints-jar-opening-device; isb-2009-jar-102].
- External wrist moments did not differ clearly by age, but varied widely within groups, which points to technique and posture as the main drivers [carse-isb-2009-wrist-kinetics].
- Older adults grasp more slowly and more sequentially, yet scale grip force to object size and friction as younger adults do. Cambridge impairment-simulator gloves reproduce part of this behaviour in young users [lefevre-2014-leeds-thesis].
- Finger coordination differs by pack format: the jar showed the highest inter-finger correlation and the crisps packet the lowest. Finger correlation was a better proxy for perceived dexterity demand than speed or jerk [2017-yoxall-analysis-of-finger-motion-coordination-during-packaging].
- Four grip types were seen in blister opening, and two of them were used by more than 88% of participants. An accessibility score was derived from Purdue Pegboard results [2013-rowson-rating-accessibility-of-packaging-a-medical-packaging].

**Geometry changes what users can deliver.**
- Larger-diameter jars (85 mm) need much higher opening forces than jars of 75 mm and below, and many jars still need more torque than many elderly people can produce [yoxall-2010-jar-diameter].
- The AF guide states that the torque a user can apply depends on closure diameter, closure height, the friction coefficient of the closure and container, container diameter, and knurl pattern. It also warns that both small and large diameters are hard to turn [arthritis-foundation-eou-bottles-bases; arthritis-foundation-eou-components].
- FE hand simulations showed that grip choice and hand size drive joint stress: larger hands and certain grips gave lower joint stress. Consumers adopt the lower-stress grips when the pack size allows it [yoxall-2007-getting-to-grips; yoxall-2008-size-does-matter; lsdyna-inclusive-design-2007].
- Requiring two simultaneous actions is the worst case. In the squeeze-and-turn child-resistant closure model, about 30% more applied fingertip force raised average joint-interface stress roughly 2.5 times (compressive) and roughly 2.8 times (shear). Index-finger joints rose most, and the recommendation was to decouple the squeeze from the turn [lsdyna-inclusive-design-2007]. The AF guide independently says to avoid simultaneous actions such as rotating while pinching [arthritis-foundation-eou-bottles-bases].
- For child-resistant (CR) caps, limiting the gripping "functional surface area" (FSA) to 50–80% gave the largest torque difference between older adults and children (49 participants) [2024-berels-quantifying-removal-torque-for-application-in-a].

**Openability can be treated as engineering by equating human capability with package demand.**
- The Sheffield approach writes opening torque as T = N_A·μ·r (grip force × skin–closure friction × radius). It sets this equal to a closure-mechanics equation covering liner compression, thread normal force, helix angle, and pilfer-bridge cross-section × flow stress. The human terms are fixed at the weakest user group, and the package parameters are then optimised with FE plus experiments [yoxall-2004-iapri-inclusive-design].
- Uncertainty analysis has been proposed to find which parameters dominate openability [2006-yoxall-the-use-of-uncertainty-analysis-for-the].

**Measured force alone does not predict perceived ease.**
- A "easy-to-open" tray needed more peel-initiation force than a standard tray but was rated easier because it had an enlarged tab. Pouch twist-off caps needed little torque but were rated hard because the caps were small [2016-wenk-evaluation-of-the-accessibility-of-selected-packaging].
- Opening instructions changed success with an unusual left-hand-thread closure from 45% (no instruction) to 100% (leaflet or video) [2019-braunmunker-the-package-barrier-to-user-adherence-comparative].

**There is a small but direct cosmetic evidence base, and it consistently shows exclusion.**
- In older women opening three skincare packages, 42.85% could not open package 01. Anticlockwise torque capability correlated strongly with perceived difficulty (Spearman 0.849, p=0.001), and torque, wrist range of motion and tactile sensitivity predicted opening time [giordani-udesc-cosmetic-older-women].
- In 57 people with upper-extremity disability (mean age 43.8) using Rare Beauty products:
  - twist-off caps, compacts and pressed powders were reported as hard;
  - pumps, larger containers, thick-handled wands and slide packaging were reported as easier;
  - opening lipsticks and moisturizers was hard;
  - preferences for cap and bottle grip differed significantly by fine-motor impairment level [2024-fullmer-exploring-beauty-product-accessibility-for-individuals-wi].
- In a Brazilian cosmetic-packaging survey, 14% of respondents needed help handling products and 44% did not know where to find accessible packaging [2026-costa-survey-on-accessibility-of-packaging-in-the].
- Pharmaceutical analogues that map onto cosmetics: 20% of women with rheumatoid arthritis could not open plastic dropper packaging, and 13% could not open a screw-cap bottle. Arthritic users opened at 29–40% of maximal forearm EMG and 70–90% of maximal wrist range of motion [2013-sormunen-critical-factors-in-opening-pharmaceutical-packages-a].
- In early work on 50 people over 60, none of the 15 child-resistant containers could be opened by every participant [1988-keram-quantifying-the-ease-or-difficulty-older-persons].

**Industry practice is moving, but mostly qualitatively.**
- Brands use magnetic lipstick closures, matte-grip caps, pump tops, winged jar lids and airless pumps, and Lancôme has shown a stabilising applicator (HAPTA) [brainandlife-accessible-cosmetics].
- Closure suppliers describe "lower opening torque, larger and more ergonomic profiles, closure knurl patterns" [packaginginsights-inclusive-design-2025].
- None of these sources publish the target values they design to.

**Designers rarely use biomechanical data.**
- Interviews with packaging designers found that biomechanical data were rarely used and that numeric force and motion formats were seen as unsuitable. Designers preferred visual formats. Carse argues for encoding the data in standards [2009-carse-use-of-biomechanical-data-in-the-inclusive].

---

## 3. Quantitative data for use as design constraints

Unit conversions in brackets are mine (1 lbf = 4.448 N; 1 in = 25.4 mm). "NQ" means Nayak & Queiroga 2004 data as reproduced in the Singh appendix.

### 3a. Population capability: torque

| Quantity | Value / range | Population | Source |
|---|---|---|---|
| Wrist-twisting torque | mean 3.68 (SD 0.92); P5 1.94, P50 3.79, P95 5.07 Nm | 65 healthy men, 55–85 y (UK) | [2025-singh-ergonomic-redesign-of-pill-jars-reducing-hand] (NQ) |
| Wrist-twisting torque | mean 2.37 (SD 0.79); **P5 1.32**, P50 2.20, P95 3.8 Nm | 85 healthy women, 55–85 y | [2025-singh-ergonomic-redesign-of-pill-jars-reducing-hand] (NQ) |
| Max torque on dummy package, clockwise / anticlockwise | 60–69 y: 3.004±0.717 / 3.156±0.876 Nm<br>70–79 y: 2.310±0.759 / 2.389±0.930 Nm<br>80–89 y: 2.216±0.761 / 2.248±0.604 Nm | older Brazilian women, n=18 / 10 / 5 | [giordani-udesc-cosmetic-older-women] |
| Human slip-torque ability vs closure demand (ROPP spirit closure) | minimum human ability ≈1.05 Nm (at grip ≈140 N); max industry target ≈1.37 Nm; measured bottle slip torque ≈1.37–1.67 Nm (read from chart) | Sheffield data, population not specified on the chart | [yoxall-2004-iapri-inclusive-design] Fig. 9 |

### 3b. Population capability: grip and pinch force

| Quantity | Value / range | Population | Source |
|---|---|---|---|
| "Key grip" | male mean 94.40, P5 63.76 N<br>female mean 62.67, **P5 44.15 N** | 55–85 y | [2025-singh-ergonomic-redesign-of-pill-jars-reducing-hand] (NQ) |
| Finger pinch, index (Pinch II) | male P5 39.24 N (mean 60.97)<br>female **P5 24.53 N** (mean 40.39) | 55–85 y | same |
| Finger pinch, little finger (Pinch V) | male P5 14.71 N<br>female **P5 9.8 N** (mean 15.55) | 55–85 y | same |
| Power grip | young 358.7 (SD 59.8) N; older 244.4 (SD 110.3) N | 8 young (mean 26.2 y), 11 older (mean 76.4 y) | [carse-isb-2009-wrist-kinetics] |
| Grip strength | 26.89±6.37 / 22.70±3.65 / 21.00±4.89 kgf (p=0.05) | older women aged 60–69 / 70–79 / 80–89 | [giordani-udesc-cosmetic-older-women] |
| Grip strength, rheumatoid arthritis (RA) | right hand median 16.7 kg (range 2.6–41.2)<br>left hand median 19.8 kg (3.4–41.4) | 26 RA patients (24 F), median age 57 | [2016-gunay-relationship-between-patient-reported-and-objective-measure] |
| Pinch strength, RA (right hand) | lateral 5.6 kg (1–9); bipod 4.7 kg (2–10.2); tripod 5 kg (1.8–7) | same | same |

### 3c. Dynamic opening behaviour

| Quantity | Value / range | Population | Source |
|---|---|---|---|
| Lateral squeeze on lid | older 86.1 N vs young 95.4 N | older vs young adults | [strathprints-jar-opening-device] |
| Compressive force on lid | older 26.9 N vs young 25.2 N | same | same |
| Torque loading rate | older 0.038 Nm/s vs young 0.044 Nm/s | same | same |
| Opening speed | older 0.84 rad/s vs young 1.59 rad/s | same | same |
| Share of max grip used | older 40% vs young 27% | same | same |
| Lateral force on jar lid at opening | young 92.9 (18.9) N; older 94.7 (22.9) N | 8 young / 11 older | [isb-2009-jar-102] |
| Lateral force as % of power grip | young 26.7%; older 44.5% | same | same |
| Wrist moments at jar opening (flexion-extension / radial-ulnar / supination-pronation) | older −0.3 / −3.0 / 2.3 Nm<br>young 1.2 / −2.9 / 1.1 Nm | same | [carse-isb-2009-wrist-kinetics] |

### 3d. Design limits from guidelines

**Arthritis Australia / GTRI criteria (PAC NZ edition) [pac-nz-arthritis-guidelines]**

| Quantity | Limit |
|---|---|
| Force to open or remove packaging | ≤ 5.0 lb (22.2 N) |
| Force to tear packaging | ≤ 5.0 lb (22.2 N) |
| Force to remove or puncture a seal | ≤ 5.0 lb (22.2 N) |
| Pinch force to hold a tab or tear strip | ≤ 3.0 lb (13.3 N) |
| Push-in tab | ≤ 3.3 lb (14.7 N) |
| Closure rotational force from the factory-sealed position | above 10 lb-in (1.1 N·m) "often exceeds" frail, elderly and arthritic capability |
| Screw cap removal | ≤ ¼ turn per angular movement, ≤ 2 movements |
| One-hand grip span | ≤ 71 mm (a bottle/cap above 71 mm should be reduced or given cutouts) |
| Grasp tab | ≥ 12 mm wide × 20 mm long, held between thumb and knuckle |
| Label font | min 12 pt (4.25 mm); 9 pt (3.17 mm) on small packs |

**Arthritis Foundation Ease of Use guides [arthritis-foundation-eou-bottles-bases; arthritis-foundation-eou-components]**

| Quantity | Limit |
|---|---|
| Linear force, single finger or two-finger pinch | < 3.0 lb [13.3 N] |
| Linear force, multiple fingers or palm | < 5.0 lb [22.2 N] |
| Pump, spray nozzle, trigger, flip-top and disc-top actuation | < 3.0 lb [13.3 N], throughout the range of motion |
| Nozzle lock and nozzle plug | < 3.0 lb [13.3 N] |
| Inner seal, tub lid lift, pull tab | ≤ 3.0 lb [13.3 N], with a key-pinch grasp point |
| Cap removal (pull) | ≤ 5.0 lb [22.2 N]; ≤ 3.0 lb if done with one finger |
| Grip span (bottle, tub, closure, trigger) | strength falls once span exceeds 2.5–3.0 in [63.5–76.2 mm] |
| Grip span (handles, jar and lid, triggers) | < 2.5 in [63.5 mm] |
| Jar lid height | ≥ adult thumb width |
| Pump top area | accommodates at least a two-finger press; palm operation preferred |
| Weight | < 5.0 lb one-handed; < 3.0 lb for flip-top, disc-top and pump bottles held inverted or in use, or used above shoulder height; > 10.0 lb hard regardless of handle |
| Closure torque | **no numeric value given**, only "limit the torque" |

### 3e. Test methods and closure demand values

| Quantity | Value / range | Population or context | Source |
|---|---|---|---|
| Senior-adult panel (US child-resistant law) | 100 adults: 25% aged 50–54, 25% aged 55–59, 50% aged 60–70; 70% female; no overt disability | 5-min open plus 1-min reclose test | [cfr-16-1700-20] |
| Senior panel screening closures | 28 mm ±18% diameter; continuous-thread (CT) closures resecured at 10 in-lb [≈1.13 N·m] 72 h before the test | screening for the senior panel | [cfr-16-1700-20] |
| ISO 17480 Annex D user test as applied | 20 older adults; fail if anyone cannot open within 1 min, or if mean satisfaction is below 3 on a 5-point scale; 70% of 10 single-portion packs failed | UK NHS single-portion packs | [2019-yoxall-single-portion-packaging-and-the-use-of] |
| CEN/TS 15945 user test time limit | 60 s | as applied to cosmetic jars | [giordani-udesc-cosmetic-older-women] |
| Peel-initiation force, thermoformed tray | "easy-open" 22.50±1.62 N vs standard 12.80±1.93 N | food trays, seniors' focus groups | [2016-wenk-evaluation-of-the-accessibility-of-selected-packaging] |
| Twist-off torque, pouch caps | 0.46±0.06 Nm, still rated difficult because the cap was small | same | [2016-wenk-evaluation-of-the-accessibility-of-selected-packaging] |
| Jar diameter threshold | 85 mm needs "much higher" force than ≤75 mm | consumer closures | [yoxall-2010-jar-diameter] |

### 3f. Simulation and model parameters

| Quantity | Value / range | Context | Source |
|---|---|---|---|
| FE squeeze-and-turn child-resistant closure | squeeze 6 N and turn 2 N per fingertip<br>mean normalised joint stress: compressive 4.1→10.4, shear 6.5→18.0 | LS-DYNA hand model, pulp grip | [lsdyna-inclusive-design-2007] |
| Torque vs hand size | thumb width r=0.63; index finger length r=0.62 | 30 adults ≥60 y | [hamza-2023-twisting-force] |
| Child-resistant FSA tuning window | largest adult–child torque difference at 50–80% FSA | 25 children, 24 adults | [2024-berels-quantifying-removal-torque-for-application-in-a] |
| FE grasp-pressure validation | mean absolute difference 7.4 kPa over 23 palm regions | FE grip simulation of a cylinder | [2020-hokari-computational-method-to-optimize-design-of-gripping] |
| Digital hand | 28-DOF link model plus CT-derived skin mesh; 262→23→13 grasp candidates after ROM and visibility filters | handheld appliance | [hokudai-digital-hand-ergonomics] |

**Where the sources disagree, which affects threshold choice:**
- The Arthritis Australia factory-seal guidance (rotational forces above 1.1 N·m often exceed capability) sits just below the P5 female wrist torque in NQ (1.32 Nm). It is near Langley's chart minimum of about 1.05 Nm.
- Healthy-population percentiles overstate capability for RA: the RA grip median of 16.7 kg [2016-gunay] is well below the older-women means of 21–27 kgf [giordani].
- Static maximum torque overstates usable torque, because older adults already use about 40–45% of maximum grip just to stabilise the lid [strathprints-jar-opening-device; isb-2009-jar-102].

---

## 4. Methods and tools currently used

**Instrumented capability rigs**
- Torque-measuring devices with interchangeable closures [yoxall-2006-openability-limits; 2003-carus-practicalities-and-openability-of-packaging; yoxall-2004-iapri-inclusive-design].
- Portable torque transducers inside dummy packages [giordani-udesc-cosmetic-older-women].
- A custom hand-held torque system for child-resistant testing [2024-berels-quantifying-removal-torque-for-application-in-a].
- A digital torque meter on a dummy bottle [hamza-2023-twisting-force].
- Jamar dynamometer and pinch gauges [2016-gunay-relationship-between-patient-reported-and-objective-measure; carse-isb-2009-wrist-kinetics].
- Giordani notes that transducer-in-package rigs require emptying the package and often never actually release the lid, which makes them unrealistic [giordani-udesc-cosmetic-older-women].

**Dynamic opening rigs**
- Two ATI Nano25 six-axis force/torque transducers split between the thumb side and the finger side of a real inverted lid that genuinely releases. These were combined with 8-camera Vicon motion capture (50 markers) and a hand–wrist model to compute 3D wrist kinetics [isb-2009-jar-102; carse-isb-2009-wrist-kinetics; strathprints-jar-opening-device].

**Package-side mechanical tests**
- Peel-force rigs and finger–pack friction measurement [shu-peel-friction-older].
- Peel-initiation and twist-off torque measurement [2016-wenk-evaluation-of-the-accessibility-of-selected-packaging].
- Friction-coefficient and flow-stress rigs feeding FE models of ROPP capping [yoxall-2004-iapri-inclusive-design].
- Torque tests that predict the share of users excluded by PET bottle caps [2012-silva-openability-of-soft-drinks-pet-packagings].

**Dexterity and kinematics**
- Purdue Pegboard [carse-isb-2009-wrist-kinetics; 2013-rowson-rating-accessibility-of-packaging-a-medical-packaging; 2017-yoxall-analysis-of-finger-motion-coordination-during-packaging].
- Moberg pick-up test and wrist goniometry [giordani-udesc-cosmetic-older-women].
- Jebsen Hand Function Test [2016-gunay-relationship-between-patient-reported-and-objective-measure].
- Action Research Arm Test [2024-fullmer-exploring-beauty-product-accessibility-for-individuals-wi].
- A 10-camera finger motion capture with joint-angle correlation, speed and jerk metrics [2017-yoxall-analysis-of-finger-motion-coordination-during-packaging].
- EMG and range-of-motion recording during opening [2013-sormunen-critical-factors-in-opening-pharmaceutical-packages-a].
- RULA posture scoring [2025-singh-ergonomic-redesign-of-pill-jars-reducing-hand].

**User-panel standards**
- 16 CFR 1700.20 child and senior panels [cfr-16-1700-20].
- ISO 8317 adult test [en-iso-8317-2015].
- CEN/TS 15945, now replaced by ISO 17480 [cen-ts-15945; giordani-udesc-cosmetic-older-women; 2019-braunmunker-the-package-barrier-to-user-adherence-comparative].
- ISO 17480: instrument-based evaluation (Annex B), strength/dexterity relations (Annex C), the consumer panel (Annex D) and a designer's checklist [iso-17480-din-toc; 2019-yoxall-single-portion-packaging-and-the-use-of].
- AF certification through IDARI lab testing [arthritis-foundation-eou-bottles-bases].
- A "Senior Select" usability panel [2019-hollissawyer-senior-friendly-packaging-and-product-testing-feedba].

**Finite-element hand models**
- LS-DYNA hand built from laser-scanned bones: hexahedral elements, spherical joints with generalised stiffness, elastic bone, and ligaments as 200 GPa beams. It was driven with prescribed fingertip forces against a scanned closure (squeeze-and-turn child-resistant closure) [lsdyna-inclusive-design-2007].
- Earlier versions linked grip type and hand size to joint stress [yoxall-2007-getting-to-grips; yoxall-2008-size-does-matter].
- FE grasp-pressure simulation with topology optimisation of the grip shape [2020-hokari-computational-method-to-optimize-design-of-gripping].
- Coupled multibody and FE handle optimisation ("Comfortyping") [2017-unlu-comfortyping-program-for-grip-comfort-optimization].

**Digital human models and grasp synthesis**
- Data-driven digital-hand grasp synthesis under ROM and visibility constraints [hokudai-digital-hand-ergonomics].
- Musculoskeletal grasp synthesis for a ROM-limited thumb (carpal tunnel syndrome) [2021-takahashi-grasp-synthesis-considering-graspability-for-a-digital].
- Soft-finger extension of that method [2023-takahashi-grasp-synthesis-for-digital-hands-in-multiple].
- Subject-specific 3D-scanned hands [2016-tsao-using-subject-specific-three-dimensional-3d-anthropometry-da].
- A commercial DHM grasp planner (DELMIA) [cms-dhm-grasp-planner].
- A DHM review [2021-demirel-digital-human-modeling-a-review-and-reappraisal].
- In robotics: differentiable contact-rich grasp synthesis [2022-turpin-grasp-d-differentiable-contact-rich-grasp-synthesis-for-mu] and differentiable force-closure optimisation [2021-liu-synthesizing-diverse-and-physically-stable-grasps-with].

**Analytical and statistical design methods**
- A human–package torque balance with parametric optimisation [yoxall-2004-iapri-inclusive-design].
- Uncertainty analysis [2006-yoxall-the-use-of-uncertainty-analysis-for-the].
- Bi-objective Pareto optimisation of handle shape for comfort [2019-chihara-shape-optimization-of-screwdriver-handle-for-improving].
- Delphi plus Kano prioritisation of 27 usability attributes (385 older adults) [2026-jian-prioritizing-usability-attributes-in-bottled-food-packaging].
- A concept-stage accessibility comparison tool synthesised from 27 studies and standards [2022-conn-packaging-accessibility-developing-a-comparison-tool-for].
- The Cambridge exclusion calculator, covering vision, thinking and dexterity demands [cambridge-countering-design-exclusion].

---

## 5. Limitations and gaps in the state of the art

1. **No cosmetic-specific force database.**
   - Every quantitative opening study in the corpus covers jars, PET/spirit caps, pill bottles, child-resistant closures, blisters or food trays.
   - There are no measured values for any of these cosmetic actions:
     - lipstick cap pull-off or friction-fit force;
     - lipstick twist-up torque;
     - mascara wand withdrawal force against the wiper;
     - compact hinge or magnetic latch opening force;
     - dropper bulb squeeze force;
     - airless-pump or lotion-pump actuation force and stroke;
     - cushion-compact peel.
   - The cosmetic studies that exist are usability or perception studies with no package-side force values [giordani-udesc-cosmetic-older-women; 2024-fullmer-exploring-beauty-product-accessibility-for-individuals-wi; 2026-costa-survey-on-accessibility-of-packaging-in-the].
2. **Guideline thresholds are generic, scalar and partly unexplained.**
   - The AF guide gives a single 3.0/5.0 lb rule across all pumps, triggers and seals, and gives no torque number at all [arthritis-foundation-eou-components; arthritis-foundation-eou-bottles-bases].
   - Arthritis Australia gives 1.1 N·m and 71 mm without a stated population percentile or the grip type assumed [pac-nz-arthritis-guidelines].
   - Neither expresses limits as a function of diameter, height, friction, or one- vs two-handed use, even though the AF guide itself names these as the determinants.
3. **The capability data are old, small, narrow and static.**
   - The main percentile table (NQ, 2004) covers healthy UK adults aged 55–85 and excludes disease [2025-singh-ergonomic-redesign-of-pill-jars-reducing-hand].
   - The other samples are small: n=33 [giordani], n=30 [hamza], n=26 RA [gunay], and 11 older adults in the dynamic rigs [carse].
   - Disease-specific torque data (RA, OA, Parkinson's, stroke, spinal cord injury) are essentially missing. No study in the corpus measures torque in RA or neurological populations.
   - Static maximums overstate usable capacity [strathprints-jar-opening-device].
4. **Standards exclude the target users and only output pass/fail.**
   - The 16 CFR senior panel caps age at 70 and excludes "obvious or overt physical or mental disability" [cfr-16-1700-20]; Bix argues this exclusion should be removed [2009-bix-is-the-test-of-senior-friendly-child-resistant].
   - ISO 17480 Annex D gives a binary pass/fail from 20 people [2019-yoxall-single-portion-packaging-and-the-use-of].
   - None of these protocols produces a continuous predictive model usable inside a design loop.
   - The key standards (ISO 17480, ISO 22015, ISO 24553, CEN/TS 15945, ISO 8317) are paywalled and not in the corpus beyond tables of contents.
5. **Context-of-use effects are mostly unmeasured.**
   - Cosmetics are opened with wet or oily fingers, often one-handed, and frequently at a vanity rather than a table.
   - Only one study quantifies a contamination effect on friction, and it is qualitative in the abstract [shu-peel-friction-older].
   - Fatigue from repeated daily actuation is flagged but not quantified [arthritis-foundation-eou-bottles-bases].
   - Tremor (Parkinson's) and one-handed use (stroke) appear only in anecdote [brainandlife-accessible-cosmetics] or in self-report [2024-fullmer-exploring-beauty-product-accessibility-for-individuals-wi].
6. **FE hand models are crude, unvalidated and not linked to packaging FE.**
   - The LS-DYNA hand used rigid-like elastic bones and spherical joints at arbitrary joint centres, with no skin or soft tissue. The forces were prescribed rather than predicted, the model was a single generic size, and joint stress was only normalised [lsdyna-inclusive-design-2007].
   - The closure-side FE (thread, liner, pilfer bridge) [yoxall-2004-iapri-inclusive-design] was never coupled to the hand-side FE.
   - No model predicts perceived discomfort or pain thresholds for arthritic joints.
7. **Grasp synthesis is not used for packaging, and not for impairment at scale.**
   - Digital-hand and DHM grasp tools target appliances, tools and manufacturing [hokudai-digital-hand-ergonomics; cms-dhm-grasp-planner].
   - Impaired-hand synthesis covers only thumb ROM limits [2021-takahashi-grasp-synthesis-considering-graspability-for-a-digital].
   - Differentiable grasp synthesis from robotics [2022-turpin-grasp-d-differentiable-contact-rich-grasp-synthesis-for-mu; 2021-liu-synthesizing-diverse-and-physically-stable-grasps-with] has not been applied to human capability limits or package optimisation.
8. **Capability, cognition and perception are treated separately.**
   - Ease is driven by visible affordances and instructions as much as by force [2016-wenk-evaluation-of-the-accessibility-of-selected-packaging; 2019-braunmunker-the-package-barrier-to-user-adherence-comparative; chavalkul-2009-bcu-phd].
   - No model combines strength demand, dexterity demand and opening legibility into one exclusion estimate for a specific geometry. The Cambridge calculator estimates demand by hand at a coarse level [cambridge-countering-design-exclusion].
9. **Findings are not delivered in a form designers use.**
   - Designers rarely use numeric biomechanical data [2009-carse-use-of-biomechanical-data-in-the-inclusive].
   - None of the existing tools turns that data into geometry. They are checklists [iso-17480-din-toc; arthritis-foundation-eou-components] or comparison matrices [2022-conn-packaging-accessibility-developing-a-comparison-tool-for].
10. **Child resistance and accessibility conflict, and are only explored empirically.**
    - Tunable child-resistant closures are a promising direction but have been tested only on prototypes with n=49 [2024-berels-quantifying-removal-torque-for-application-in-a].
    - Child-resistant and senior-friendly press-through packs rely on material choice [2023-sadamoto-feasibility-of-child-resistant-and-senior-friendly-press].
    - No parametric design space has been mapped. This matters for cosmetics that carry child-resistance requirements, such as some nail and peel products.

---

## 6. Opportunities for a computational workflow to go beyond the state of the art

1. **A probabilistic exclusion model in place of scalar thresholds.**
   - Build P(open | design, population) by Monte Carlo over capability distributions:
     - NQ torque, pinch and grip percentiles, by sex [2025-singh-ergonomic-redesign-of-pill-jars-reducing-hand];
     - older-women torque and grip by age band [giordani-udesc-cosmetic-older-women];
     - RA grip and pinch [2016-gunay-relationship-between-patient-reported-and-objective-measure].
   - Then:
     - map each simulated user's maximal capability to usable capability with a grip-utilisation factor (about 40–45% of max grip is spent on stabilising the lid) [isb-2009-jar-102];
     - compare it with the package demand, T_req from Langley's closure equation [yoxall-2004-iapri-inclusive-design];
     - output a full exclusion curve per design (for example "% of women aged 70+ with RA who cannot open") rather than CFR or ISO pass/fail.
   - Run uncertainty and sensitivity analysis on μ, liner compression and torque scatter [2006-yoxall-the-use-of-uncertainty-analysis-for-the].
2. **Geometry-to-capability transfer functions, fitted per primitive.**
   - Parameterise the cosmetic closure primitives: jar lid (D, h, knurl pitch and depth, material μ), lipstick cap (friction-fit interference, grip length), dropper bulb (wall thickness, durometer), pump head (top area, stroke, spring k), compact latch (magnet pull, lip overhang).
   - Fit T_avail(D, h, μ, grip type) and F_avail by combining the analytical model T = N·μ·r [yoxall-2004-iapri-inclusive-design] with the diameter evidence [yoxall-2010-jar-diameter; 2011-voigt-manual-abilities-of-the-elderly-handgrip] and the thumb-width / finger-length correlations [hamza-2023-twisting-force].
   - This produces the first diameter- and friction-aware version of the AF and Arthritis Australia rules.
3. **Impaired-hand grasp synthesis inside the design loop.**
   - Use differentiable grasp synthesis [2022-turpin-grasp-d-differentiable-contact-rich-grasp-synthesis-for-mu; 2021-liu-synthesizing-diverse-and-physically-stable-grasps-with] on a scaled hand model. Constrain it with:
     - joint ROM limits from impairment profiles [2021-takahashi-grasp-synthesis-considering-graspability-for-a-digital; 2025-singh-ergonomic-redesign-of-pill-jars-reducing-hand];
     - per-finger force caps from pinch percentiles (for example index pinch P5 24.53 N in women);
     - a contact-pressure penalty on arthritic joints, following the AF rule to avoid concentrated pressure on finger joints [arthritis-foundation-eou-bottles-bases].
   - Score each candidate package by whether a force-closure grasp exists that delivers T_req within those caps, both one-handed and two-handed.
   - This turns the qualitative AF advice to "distribute load" and "avoid simultaneous actions" into a computable objective.
4. **Couple hand FE with package FE, then optimise topology.**
   - Extend the LS-DYNA approach [lsdyna-inclusive-design-2007] with soft-tissue fingertips and a validated contact-pressure field [2020-hokari-computational-method-to-optimize-design-of-gripping].
   - Optimise grip features (wings, flats, knurl) for minimum peak joint-interface stress at the required torque.
   - Close the loop with closure-mechanics FE, so that knurl or wing changes are checked against seal integrity, as the Sheffield workflow intended but never automated [yoxall-2004-iapri-inclusive-design].
5. **Model contamination and context as first-class variables.**
   - Include μ_skin–closure ranges for dry, wet and oily or cream-coated fingers. Canty et al. show that oil can flip a pack from openable to not [shu-peel-friction-older].
   - Choose surface texture and material (TPE overmould, microtexture) to keep μ high under contamination.
   - Add one-handed and vanity-surface use cases (anchor-free opening, pumping against a counter) as constraints. These are the patterns reported by users with upper-extremity disability [2024-fullmer-exploring-beauty-product-accessibility-for-individuals-wi].
6. **Mechanism synthesis that removes simultaneous actions.**
   - Generate closure mechanisms (push-to-release, lever lids, magnetic latches, quarter-turn bayonets) that meet the Arthritis Australia limit of ≤¼ turn and ≤2 movements [pac-nz-arthritis-guidelines].
   - Add a sequential-action constraint [lsdyna-inclusive-design-2007; arthritis-foundation-eou-components].
   - Where child resistance is needed, use a tunable FSA-style parameter [2024-berels-quantifying-removal-torque-for-application-in-a] to optimise the adult–child torque separation.
7. **A fabricated, instrumented validation loop.**
   - 3D-print parametric cosmetic packaging with an embedded six-axis load cell or torque sensor that genuinely releases. This copies the Carse rig [isb-2009-jar-102], which is better than transducer-in-package rigs criticised for not opening [giordani-udesc-cosmetic-older-women].
   - Measure dynamic opening (rate, squeeze, compression) on target users.
   - Feed the results back to recalibrate the capability and transfer models.
   - Use ISO 17480 Annex D (20 older adults, 1 min, satisfaction ≥3/5) as the external benchmark [2019-yoxall-single-portion-packaging-and-the-use-of].
8. **Personalised and mass-customised packaging.**
   - Hand dimensions predict torque [hamza-2023-twisting-force], and subject-specific scanned hands are feasible [2016-tsao-using-subject-specific-three-dimensional-3d-anthropometry-da].
   - So a quick in-store or phone measurement (hand length, thumb width, grip and pinch) could drive a parametric grip sleeve, cap adapter or applicator handle.
   - These would be fabricated by multi-material printing, in the same spirit as the parametric assistive-tool work [gatech-parametric-assistive-tool].
9. **Designer-facing outputs, not tables.**
   - Show live exclusion percentages and heat maps of joint pressure and grasp feasibility on the CAD model. Designers prefer visual over numeric biomechanics [2009-carse-use-of-biomechanical-data-in-the-inclusive].
   - Align the outputs with the ISO 17480 designer's checklist structure [iso-17480-din-toc] so they map onto certification evidence (AF Ease of Use, Arthritis Australia).
10. **Build the missing cosmetic dataset as a project contribution.**
    - Even a modest bench study would be new: pull, twist, squeeze and actuation forces on 20–30 commercial cosmetic formats (lipstick, mascara, dropper, pump, airless jar, compact).
    - Compare them against the AF 13.3 / 22.2 N limits and the NQ P5 capability values.
    - Nothing in the corpus reports such values (see gap 1).

