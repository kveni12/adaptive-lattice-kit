---
id: analysis-c_cosmetics_industry_users
title: "Theme C: Accessibility of cosmetics: industry products, user needs and design toolkits"
category: analysis
year: "2026"
authors: "this project"
doi: ""
url: ""
status: saved
source_type: analysis
source_file: "../../analysis/C_cosmetics_industry_users.md"
mit_link: ""
topics: [cosmetics-beauty, opening, gripping, braille, dispensing, mascara-eyeliner, screw-cap-closure, arthritis-rheumatic, blind, limb-difference, jar, navilens-qr, twisting, compact-palette, torque, bottle, pump-dispenser, lipstick, co-design, tremor-parkinsons, dexterity-impairment, reclosing, applying, tactile-marking, parametric-design, survey-interview, additive-manufacturing, peeling-tearing, friction-texture, exclusion-calculation, refill-reuse, older-adults, stroke-hemiplegia, identifying, pinch-strength, user-trial, visual-impairment, tube, shape-coding, biomechanical-measurement, machine-learning, ISO-11156]
cites: []
cited_by: []
related: [analysis-b_sensory_labeling_regulation, analysis-beyond_sota, analysis-a_biomechanics_openability, analysis-d_computational_methods, aptar-inclusive-whitepaper-2024, brainandlife-accessible-cosmetics, gulati-2022-ocad-mrp, elf-pagonis-casacolina]
---
# Theme C: Accessibility of cosmetics: industry products, user needs and design toolkits

State of the art and gaps for a computational design workflow for accessible makeup and cosmetic packaging.
Every claim is tagged with a corpus doc id `[id]`. Ids marked † were not downloaded (failed or blocked). For those, only the one-line metadata card was available, so treat them as pointers, not evidence.

---

## 1. Scope and sources read

**How the sources were read.** No OCR markdown existed yet for categories 03 to 08. PDFs were converted to text with macOS PDFKit (temporary copies in the session scratchpad). HTML pages were read from `corpus/*/text/`. Some pages were only boilerplate or paywalled: `kohl-kreatives-stylus` is lorem-ipsum behind a paywall, and `rare-beauty-fragrance-fastco` is site navigation. For those, the facts come from other articles that cover the same product.

**Read in full or in substantial part (34 documents):**

| Group | Doc ids |
|---|---|
| Cosmetic user research | `2024-fullmer-exploring-beauty-product-accessibility-for-individuals-wi` (Casa Colina / Rare Beauty, medRxiv preprint); `gulati-2022-ocad-mrp` (OCAD MDes, blind/VI users); `giordani-udesc-cosmetic-older-women` (UDESC dissertation, 2019, PT); `2026-costa-survey-on-accessibility-of-packaging-in-the` (Brazilian cosmetic-industry survey) |
| Industry: products and cases | `guide-beauty-pa-consulting`, `guide-beauty-vam`, `degree-inclusive-packagingdigest`, `olay-easy-open-lid-packaginginsights`, `olay-easy-open-lid-beautypackaging`, `rare-beauty-made-accessible`, `rare-beauty-packagingeurope`, `tilt-beauty-arthritis-foundation`, `tilt-beauty-tear-strip-packagingeurope`, `bystorm-pida-2026`, `kao-shampoo-notches`, `kao-ud-containers-rnd`, `kao-ud-history`, `victorialand-cyrus-packagingeurope`, `victorialand-packagingstrategies`, `navilens-pantene-case`, `pg-sustainable-accessible-blog`, `pac-herbal-essences-ud-case`, `aptar-inclusive-guide-page`, `aptar-inclusive-whitepaper-2024`, `elf-pagonis-casacolina` (a Retail-Dive-style feature on e.l.f., Rare Beauty and Guide Beauty) |
| Advocacy and user groups | `arthritis-foundation-purchasing-linked-ease-of-use-2024-study`, `rnib-small-changes-makeup`, `acb-resolutions-braille-labeling`, `purple-tuesday-packaginginsights` |
| Community and trade press | `newmobility-cosmetic-hacks`, `brainandlife-accessible-cosmetics`, `glossy-beauty-accessibility`, `thred-tiktok-disability-beauty`, `globeandmail-accessible-makeup`, `glamour-za-grace-beauty`, `packaginginsights-full-use-cycle`, `packaginginsights-inclusive-design-2025`, `cosmeticsbusiness-lucy-edwards-pantene` |
| Toolkits and best practice | `microsoft-accessible-packaging-toolkit-pdf`, `microsoft-creating-accessible-packaging`, `microsoft-packaging-inclusion-article`, `microsoft-inclusive-toolkit-manual`, `cambridge-idtoolkit-pdf` (exclusion audit section), `berlin-packaging-inclusive-beauty`, `averydennison-inclusive-beauty`, `pac-iou-initiative` |
| Skimmed for context | `2024-gan-integrating-barrier-free-design-in-packaging-a-literature`, `2025-azmin-advancing-universal-design-through-inclusive-packaging-and` (abstracts), `arthritis-foundation-eou-components` (OCR; grep for closures) |

**Metadata card only†:** `loreal-hapta-ces2023-pdf`, `loreal-hapta-time-pdf`, `estee-lauder-vma`, `casacolina-rare-beauty-2025`, `degree-inclusive-dezeen`, `degree-inclusive-vml`, `packagingeurope-sumaira-latif`, `retaildive-beauty-accessibility`, `tilt-beauty-packworld`, `pg-herbal-essences-tactile-packworld`, `cosmeticsdesign-adaptive-beauty`, `mslk-beauty-accessible-packaging`, `2024-aleya-innovation-in-makeup-applicator-for-hand-disability`, `2024-irdina-glitzglam-makeup-brush-nur-insyirah-irdina`, `2023-rathore-life-cycle-assessment-of-multiple-dispensing-systems`.

### Task models found in the corpus

Several sources break cosmetic use into steps. No two sources use the same list.

- **Aptar (7 steps), from an ethnographic study:** identification → gripping → opening → dosing → application → closing → storage `[aptar-inclusive-whitepaper-2024]`.
- **Gulati (5 steps), from blind co-designers:** select the correct product → identify the colour → verify label information such as expiry → apply → close the container properly `[gulati-2022-ocad-mrp]`.
- **Watson (full use cycle):** open, dispense the intended amount, reclose, store, clean, repeat, and "recover when something slips or spills" `[packaginginsights-full-use-cycle]`.
- **Cambridge:** a task analysis feeds an exclusion audit. Exclusion should be considered "throughout the whole lifecycle of the product" `[cambridge-idtoolkit-pdf]`.

The table below uses a merged list: **Identify** (product or shade), **Read info**, **Grip/hold**, **Open**, **Dispense/dose**, **Apply (precision)**, **Close/reclose**, **Store/recover**.

---

## 2. User groups × task difficulty

| User group / impairment | Tasks that are hard (and why) | Evidence |
|---|---|---|
| **Upper-extremity neuro/ortho impairment** (stroke, TBI, SCI, MS, CP, carpal tunnel). n=57 in the Casa Colina study | **Apply (precision):** eyeliner, eyeshadow and mascara are "frequently cited" as hard because of size and the precision needed; narrow stick or pen forms (concealer, shadow sticks) are a problem. **Grip/hold arm posture:** cramps, loss of sensation and coordination make it hard to hold the arm in position. **Open:** bimanual opening forces workarounds such as using the mouth; twist-off caps, lipstick and moisturiser lids. **Grip:** compacts and pressed powders. **Dispense:** pumps help some users and hinder others; sprays are hard for some. Cap-assisted opening was the weakest-rated attribute even on the tested products (66% and 73% agree, vs 84–96% for grip and comfort items). | `[2024-fullmer-…]` |
| **Tremor / Parkinson's / MS** | **Apply (precision):** straight eyeliner and symmetrical brows; tools are thin cylinders that need a tight grip, with no way to steady the hand. **Grip:** loss of dexterity. Selma Blair (MS) had stopped wearing makeup. Workarounds: eyeliner stamps, low-tack tape as a guide, a keyboard wrist rest used as an elbow rest. | `[newmobility-cosmetic-hacks]` `[globeandmail-accessible-makeup]` `[brainandlife-accessible-cosmetics]` `[guide-beauty-vam]` |
| **Arthritis / chronic joint pain** (RA, psoriatic arthritis, lupus, fibromyalgia) | **Open:** twist-off lids, child-resistant caps, heavy bottles and sprays are the "most difficult". 70% of people with arthritis struggle with twisting or gripping. Packaging has caused physical pain for 89% of people with arthritis and 65% of general consumers (n=850). Threaded lids that are "very firm" cause pain in finger joints. Selena Gomez describes opening pain. **Apply:** mascara (Tilt founder). | `[arthritis-foundation-purchasing-linked-ease-of-use-2024-study]` `[2026-costa-…]` `[rare-beauty-packagingeurope]` `[tilt-beauty-arthritis-foundation]` |
| **One-handed use** (hemiplegia, limb difference, brachial plexus injury, one usable arm) | **Open:** "with most makeup products, you need two hands to unscrew a cap or twist the mascara". Mascara's twist-off cap and messy formula make it "by far the hardest". **Grip/stabilise:** the container moves, tips or rotates while the same hand operates it. **Dispense:** dosing control with squeeze bottles; liquids drip. **Close/reclose and recover** fail even when opening succeeds. Robotic-arm users (Kinova Jaco) cannot use two-handed closures. Users with limited arm mobility struggle to twist a deodorant cap, turn a stick or press a spray can. | `[newmobility-cosmetic-hacks]` `[brainandlife-accessible-cosmetics]` `[packaginginsights-full-use-cycle]` `[degree-inclusive-packagingdigest]` |
| **Short arms / weak hand muscles** (genetic bone and muscle disorder) | **Open:** "bought makeup, got it home, and then couldn't open it". | `[thred-tiktok-disability-beauty]` |
| **Blind / low vision** | **Identify:** lipsticks and palettes have identical shapes. Users self-label with braille (e.g. "BRN" vs "BPL") or ask a spouse. Mascara and lip gloss tubes look alike. Shampoo and conditioner bottles are identical. **Identify shade:** shade names like "legend" or "whisper" mean nothing. Colour apps fail on shimmer and glitter and misname colours. **Read info:** INCI, PAO and expiry are printed too small. Skin reactions occur from expired product. **Dispense:** blind users cannot locate the formula exit. **Close:** need audible confirmation ("snap") before putting a product in a bag. **Store:** lost caps. **Apply:** no way to check the result; volunteers on Be My Eyes are unreliable judges of makeup. | `[gulati-2022-ocad-mrp]` `[rnib-small-changes-makeup]` `[elf-pagonis-casacolina]` `[navilens-pantene-case]` `[kao-shampoo-notches]` `[aptar-inclusive-whitepaper-2024]` |
| **Older women (60–87)** | **Open:** screw-cap skin-cream jars. For the worst jar, 42.85% could not open it and ~57% rated it difficult or very difficult (only 14.3% expected it to be). Its SUS score was 63.6, against 71.9 and 98.75 for the other two jars. Opening outcomes were predicted by anticlockwise torque, dexterity and tactile sensitivity (Moberg), and wrist ROM. Which predictors mattered **differed per jar**. | `[giordani-udesc-cosmetic-older-women]` |
| **Cognitive / sensory differences** | Remembering routines and sequencing; complicated assembly (the Isamaya Ffrench braille pack was criticised for its complex assembly); plain-language needs. | `[2024-fullmer-…]` `[glossy-beauty-accessibility]` `[microsoft-accessible-packaging-toolkit-pdf]` `[victorialand-cyrus-packagingeurope]` |
| **Wheelchair users (retail)** | Pre-purchase access: aisle width, shelf height, adaptive products hard to find. | `[newmobility-cosmetic-hacks]` |
| **General population** | In a Brazilian sample of 100 (98% without disability), 13% had difficulty opening cosmetics and 19% use tools (scissors, knives). No respondent had ever used adapted packaging. 44% did not know where to buy it. | `[2026-costa-…]` |

**Cross-cutting pattern.** Opening has the strongest evidence and is the task most often designed for. Precision application (eyeliner, mascara, brows) is the most often cited *makeup-specific* barrier, but industry addresses it with tools, not packaging. Shade identification for blind users is the least solved task. Reclosing, stabilising and recovery are almost never tested.

---

## 3. State of the art in products

| Product / initiative | Company | Year | Accessibility feature | Design mechanism | Limitations (from sources) | Ref |
|---|---|---|---|---|---|---|
| Artistry Made Easy (Guide Wand, Guide Line, Lash Wrap, Brow Moment) | Guide Beauty (with PA Consulting and Essential Design) | 2020 | Precision eye makeup with tremor or low dexterity | "Guide ring" finger rest for a loose two-finger grip; integrated resting points that rest on the face to damp shake; balanced arm posture; vertical liner application; soft TPU/TPE/silicone nib (patent US11076682B2); wide, easy-open compacts | Eye-focused, tools rather than packaging; fixed geometry; no published quantitative outcomes. "200 testers" observed for "sticking points" | `[guide-beauty-pa-consulting]` `[guide-beauty-vam]` `[newmobility-cosmetic-hacks]` `[brainandlife-accessible-cosmetics]` |
| Made Accessible line (Soft Pinch blush and lip oil, Liquid Touch, Kind Words lipstick, Positive Light) | Rare Beauty | 2020 brand; study 2024 | Grip, open, apply with dexterity issues | Matte non-slip finish; spherical or oversized caps; flat sides that don't roll; larger bottles; easy-pull wands; one-hand-openable lipstick; oversized pump on the fragrance bottle | Described as "inherently" or accidentally accessible. Only validation is a brand-funded uncontrolled study. Glass bottles were tested (Gulati advises against glass) | `[rare-beauty-made-accessible]` `[rare-beauty-packagingeurope]` `[2024-fullmer-…]` `[berlin-packaging-inclusive-beauty]` |
| Lashscape Mascara, Grip Stick lip | Tilt Beauty | 2025 | First Arthritis Foundation Ease-of-Use-certified beauty products; also for low vision | Patented ergonomic cases; rubberised body; magnetic closures; shorter mascara wand; braille; Atkinson Hyperlegible font; tear-strip carton; refillable | Two SKUs; certification criteria not detailed in corpus; magnets conflict with sustainability. †Card: "magnetic cap with calibrated pull force" | `[tilt-beauty-tear-strip-packagingeurope]` `[tilt-beauty-arthritis-foundation]` `[glossy-beauty-accessibility]` `[tilt-beauty-packworld]`† |
| Degree Inclusive (prototype) | Unilever (with Wunderman Thompson, SOUR) | 2021 | One-handed / no-arm use, VI | Hooked body for one-hand use; magnetic cap; ergonomic grip; larger roll-on ball; braille | Trial only (200 users); the refill pack "doesn't exist yet"; likely expensive. Prototypes 3D-printed, then reaction injection moulded (200+) | `[degree-inclusive-packagingdigest]` |
| Easy Open Lid | Olay (P&G) | 2021 | Jar opening with dexterity loss, limb difference, joint pain, VI | Winged cap; raised lid; high-contrast label; braille "face cream"; **not patented, specs shared** | Limited-edition add-on lid; no published force or torque data | `[olay-easy-open-lid-packaginginsights]` `[olay-easy-open-lid-beautypackaging]` |
| Betty and Margie adaptive grips; accessible mailer | ByStorm Beauty | 2026 (PIDA Gold) | Retrofit grips for cylindrical beauty products | Rounded grip for users who can curl fingers; flat paddle for users without pinch; **product compatibility checker**; tear strip; under-hand ribbon lift; braille locating a QR code linking to audio, Easy Read and visual instructions | Only cylindrical products; two discrete sizes or shapes | `[bystorm-pida-2026]` |
| Flex Collection brushes; Contour Stickies | Kohl Kreatives | n.d. | Fine-motor and VI | Self-standing brushes; non-rolling cuboid handles; bendable heads; audio guide | Tools only | `[brainandlife-accessible-cosmetics]` `[averydennison-inclusive-beauty]` `[kohl-kreatives-stylus]`† |
| Mascara grips (Ring, Square, Safe) | Grace Beauty | 2019 | Low-dexterity mascara use | Clip-on ring loop; ribbed hexagonal sleeves on tube and lid; wide bulbous grip | Concepts or pre-order; unclear whether shipped | `[glamour-za-grace-beauty]` `[averydennison-inclusive-beauty]` |
| Inner Beauty Cosmetics | Inner Beauty | n.d. | Partial paralysis of one arm | Magnetic closures on lipsticks and balms; matte-grip caps; pump tops; soft non-slip material | Small brand | `[brainandlife-accessible-cosmetics]` |
| HAPTA | L'Oréal / Lancôme | 2023 | Limited arm raise, grip or wrist mobility | Motorised, stabilised handle holding lipstick or mascara; counteracts unintended motion | Not commercially available at the time of the article; high-tech means high price | `[brainandlife-accessible-cosmetics]` `[glossy-beauty-accessibility]` `[loreal-hapta-ces2023-pdf]`† |
| Voice-enabled Makeup Assistant | Estée Lauder | 2023 | Blind/low-vision application feedback | AI app with audio feedback | Card only† | `[estee-lauder-vma]`† |
| Beauty For Every Eye bundle | e.l.f. Beauty with Anastasia Pagonis | 2024 | Identification for blind users | QR codes leading to audio of the creator describing product, finish and use | Relies on a smartphone; bundle, not line-wide | `[elf-pagonis-casacolina]` |
| CyR.U.S. raised symbols | Victorialand Beauty | 2020 | Identification for blind users and non-braille readers | Trademarked emoji-like raised symbols on caps (moon = night cream, 1 vs 2 teardrops = oil vs serum); embossed QR code for audio | Proprietary or trademarked, so it fragments standards; symbol set must be learned; contested by ACB (below) | `[victorialand-cyrus-packagingeurope]` `[victorialand-packagingstrategies]` |
| Tactile shampoo/conditioner codes; Pantene NaviLens | P&G (Herbal Essences, Pantene) with RNIB | 2018–19; NaviLens later | Distinguish look-alike bottles; read INCI and PAO | Raised lines vs circles; NaviLens code printed in the existing print flow (read from up to 12× a QR's distance, 160°, 42 languages) | Haircare, not makeup. ACB Resolution 2024-01 rejects shapes as a replacement for braille | `[pac-herbal-essences-ud-case]` `[averydennison-inclusive-beauty]` `[navilens-pantene-case]` `[acb-resolutions-braille-labeling]` |
| Shampoo notches; line symbol for body wash; eyelid-shaped eyeshadow case; compact with concave mirror and sponge lift | Kao | 1991 onward | Identification by touch; precision application | Side notches (JIS S 0021 in 2000, cited in ISO 11156 in 2011); line symbol (JIS 2014); eyelid-shaped palette showing where each colour goes | Kao **withdrew its utility-model application** to make notches an industry standard; notches needed **twice the number of moulds** | `[kao-shampoo-notches]` `[kao-ud-history]` `[kao-ud-containers-rnd]` |
| Inclusive dispensing range (GSA/EuroFlow pumps, Vita one-hand pump, Gladiator aerosol) | Aptar Beauty | 2024 | One-handed dispensing; tactile and audible lock | Wide actuation pad; twist-to-lock felt by touch; no loose cap; table-top actuation without lifting | Mapped to the 7 UD principles by assertion; functional prototypes "next phase" | `[aptar-inclusive-whitepaper-2024]` |
| Braille on pack | L'Occitane | since 1997 (~70% of products) | Identification | Braille | Low braille literacy is often claimed (Gulati, Victorialand); ACB disputes the "10%" figure | `[averydennison-inclusive-beauty]` `[acb-resolutions-braille-labeling]` |
| Design by Touch | Berlin Packaging | n.d. | Braille without custom moulds | Raised dots printed directly on the bottle surface | Supplier claim, not validated | `[berlin-packaging-inclusive-beauty]` |
| Others | Revlon Comfort+Control tools; Drunk Elephant pop-tops and airless jars; Olive & June "Poppy" polish grip (2019); Shiseido × Google Braille Nails (experiment) | | | | | `[brainandlife-accessible-cosmetics]` `[glossy-beauty-accessibility]` `[averydennison-inclusive-beauty]` |

**Dominant mechanisms in the SOTA:**
1. Enlarged or anti-roll grip geometry with matte or rubberised surfaces.
2. Winged, spherical or magnetic caps that avoid wrist twist.
3. Integrated rest or stability points on applicators.
4. Tactile coding (notches, symbols, braille) plus QR/NaviLens audio.
5. Retrofit adapters (grips, sleeves).
6. Motorised stabilisation (HAPTA).

All products are **fixed, mass-produced geometries**. Personalisation exists only as a choice between 2–3 retrofit grips (ByStorm, Grace).

---

## 4. State of the art in research on cosmetic accessibility

- **Only one controlled-scale user study of makeup products exists in the corpus:** Fullmer et al. 2024 (Casa Colina). The design was a single-group pre/post trial, n=57 (stroke 23, TBI 10, SCI 10, other 14), testing 7 Rare Beauty products over 2 weeks.
  - Participants were stratified by dynamometer grip and ARAT into mild, moderate or significant gross- and fine-motor impairment.
  - Chi-square tests linked specific features to impairment level. Examples: foundation bottle grip (χ²=9.3) and luminizer bottle size (χ²=10.54), both for fine-motor impairment.
  - **Limitations the authors acknowledge:** funded by Rare Beauty, no control group, single brand, a not-peer-reviewed preprint, and ChatGPT used in the thematic analysis.
  - Outcomes are Likert agreement only. No force, torque, time-to-open or error data are reported, although time and assistance were "recorded" `[2024-fullmer-…]`.
- **Biomechanics vs opening of cosmetic jars:** Giordani (UDESC, 2019), n=33 independent women aged 60–87.
  - Three screw-cap skin-care jars were tested: polymer 90×90×60 mm, aluminium 115×90×80 mm, glass 90×90×33 mm.
  - Measures: torque (clockwise and anticlockwise), grip, Moberg dexterity and sensitivity, and wrist ROM, regressed against effectiveness, efficiency, satisfaction and difficulty.
  - **Key finding:** each jar demanded a different capability profile. Material, dimensions, shape and weight change which abilities matter.
  - The researcher's expert pre-ranking of jar difficulty was wrong. The jar she predicted as intermediate scored SUS 98.75.
  - **Limitations:** each participant tested only one jar; only screw caps; small sample `[giordani-udesc-cosmetic-older-women]`.
- **Blind/VI co-design:** Gulati (OCAD MDes, 2022), n=3 fully blind co-designers.
  - Produced a 5-step task model, a cosmetic **accessible packaging checklist** and the "Beauty Ally" app concept.
  - Checklist items: braille or raised text for product, colour and expiry; raised QR codes; light-to-dark shade hierarchy in palettes; **shape-coded shade families**; an audible closing click; anti-tumble shapes; avoid glass and glossy labels.
  - Neither output was evaluated. The thesis cites the IDRC principle that "optimal inclusive design is best achieved through one-size-fit-one configurations" `[gulati-2022-ocad-mrp]`.
- **Industry-wide survey:** Costa et al. 2026 (Brazil), n=100, social-media sample of whom 98% reported no disability. Low disability representation limits conclusions. Its claim of "14% required assistance" in the abstract does not match the 13% and 19% figures in the results `[2026-costa-…]`.
- **Consumer survey (cross-category):** Arthritis Foundation 2024 Ease of Use Study, n=850 (480 with arthritis or chronic pain).
  - Over half would switch brands or pay more for easier products.
  - 66% of people with arthritis say a non-profit ease-of-use seal would influence purchase.
  - Beauty and personal care is among the categories named as needing improvement `[arthritis-foundation-purchasing-linked-ease-of-use-2024-study]`.
- **Reviews:** these find that package-opening accessibility for older people dominates the research. Tactile and digital features help, but commercial uptake is limited by "cost, manufacturing constraints, and lack of policy enforcement" `[2024-gan-…]` `[2025-azmin-…]`.
- **Concept-stage academic proposals (Malaysia, UiTM, 2024):**
  - An "AI robotic makeup applicator". Its abstract states it "lacks demonstrated results" `[2024-aleya-…]`†.
  - A modular brush set with magnets, textured grips, adjustable length and braille `[2024-irdina-…]`†.
- **Industry market signal:** the SeeMe Inclusivity Index reports 22% of beauty brands designing with disability in mind in 2025, up from 11% in 2023 `[glossy-beauty-accessibility]`.

**Overall judgement:** the research base on cosmetic accessibility is thin. Samples run from 3 to 57 participants, studies are uncontrolled, and most measures are subjective. No study links measured user capability to packaging *geometry parameters* in a form a designer could use.

---

## 5. Design processes used by industry, and how far they are computational

| Process element | Who | Description | Computational? |
|---|---|---|---|
| **Founder lived experience** | Guide (Parkinson's), Rare (lupus), Tilt (psoriatic arthritis), ByStorm (CP), Victorialand (blind son), P&G's Sam Latif (blind) | Lived experience is the main source of requirements | No |
| **Disability simulation** | Aptar (EMS tremor gloves, glaucoma glasses, weighted bracelets, plaster finger splints, torso belt) | Builds empathy in staff. Microsoft warns that "no amount of simulation or empathy exercises will substitute for engaging with the community" | No (physical) |
| **Ethnography → evaluation workshop → co-design → internal brainstorm → mock-up test** | Aptar with APF France handicap (7 users: 3 VI, 4 motor) | Feature-level insights: audible lock feedback, attached caps, non-cylindrical caps, square bases for leverage, long-beak pumps, stabilising on a table or between the thighs, foam preferred, triggers and droppers rejected. Concept selection was "based on market realities, technical constraints" | No. Qualitative; universal-design principles applied as a checklist |
| **Large observational testing** | Guide Beauty (200 testers, "sticking points"); Degree (200 trial users) | Watching existing tools in use, then iterating | Partly: Degree used 3D printing for rapid iteration of 200+ prototypes; no parametric or optimisation method reported |
| **Co-design with OT and rehab partners** | Rare (Casa Colina), Degree (Open Style Lab, MDA, Chicago Lighthouse), Olay (consumers with limb difference), P&G (RNIB), ByStorm | Users evaluate prototypes | No |
| **Certification** | Arthritis Foundation Ease of Use: "standard lab and human factor protocols"; Tilt is the first beauty brand certified | Pass/fail seal | Lab force tests, but thresholds are not given in the corpus docs read. The component guide says to "limit the torque" qualitatively |
| **Toolkits** | Microsoft (persona spectrum "permanent / temporary / situational"; packaging checklist with **≤3 lb (1.36 kg) opening force**, one-hand, no-pinch, no-wrist-twist, 3:1 contrast, 0.2 mm tactile height, 5 mm icons, braille 8 mm from edges); Cambridge Inclusive Design Toolkit (task analysis + **exclusion audit / calculator** using GB Disability Follow-up Survey 1996/97 prevalence data); 7 UD principles (Aptar, PAC IOU); IDRC framework (Gulati) | Design guidance | **Cambridge's exclusion calculator is the only quantitative, model-based tool found.** It rests on 1996/97 UK data and coarse "low/moderate/high demand" anchors. Nothing in the corpus shows it applied to cosmetics |
| **Standardisation** | Kao → JCIA → JIS → ISO 11156 | Industry-wide tactile convention | No, but a precedent for shared, open encoding |
| **Open-sourcing designs** | Olay Easy Open Lid specs; Kao withdrew its patent claim | Designs freely downloadable | Shared as static specifications, not parametric models |

**Summary:** industry practice is qualitative human-centred design: workshops, co-design, observation and pass/fail certification. Its outputs are fixed SKUs and checklists. Nothing in the corpus shows parametric modelling, simulation (FEA, DHM or grasp), optimisation, or capability-driven personalisation used for cosmetic packaging. Computational methods appear only in rapid prototyping (3D printing) and in generic toolkits (the Cambridge calculator).

---

## 6. Limitations and gaps (critical)

1. **One-size-fits-all products for highly variable users.**
   - Every product is a single fixed geometry. Personalisation is limited to choosing among 2–3 retrofit grips `[bystorm-pida-2026]` `[glamour-za-grace-beauty]`.
   - This conflicts directly with Giordani's finding that each package demands a different capability profile `[giordani-udesc-…]`.
   - It also conflicts with Fullmer's finding that feature preferences differ by impairment level `[2024-fullmer-…]`, and with IDRC's "one-size-fit-one" principle `[gulati-2022-ocad-mrp]`.
   - Users still rely on DIY hacks: rubber bands on sponges, tape, wrist rests `[newmobility-cosmetic-hacks]`.
2. **No quantitative design thresholds specific to cosmetics.**
   - No published opening-torque, pull-force or actuation-force limits exist for lipstick caps, mascara caps, compacts, magnetic closures or pumps. The Tilt "calibrated pull force" is not disclosed†.
   - The only numeric target is Microsoft's generic 3 lb `[microsoft-accessible-packaging-toolkit-pdf]`.
   - Casa Colina recorded no force or torque data `[2024-fullmer-…]`.
3. **Weak validation.**
   - Studies are brand-funded and uncontrolled (Fullmer), tiny (Gulati n=3; Aptar n=7), or mostly non-disabled (Costa).
   - Certification is pass/fail with criteria not visible in the corpus.
   - Industry claims (e.g. Aptar's mapping to the 7 UD principles) are self-assessed.
4. **Testing stops at "first open".** Watson argues that tests must cover dispensing, reclosing, storing, cleaning, repeating and recovery, and record force, time, spills, failed attempts and workarounds. No cosmetic study does this `[packaginginsights-full-use-cycle]`. Stability (tipping and rolling) is raised repeatedly but never measured `[aptar-inclusive-whitepaper-2024]` `[gulati-2022-ocad-mrp]`.
5. **Precision application is handled by separate tools or robotics, not packaging.**
   - The applicator is the packaging for mascara, liner and lipstick, yet integrated solutions are limited to Guide and Tilt.
   - HAPTA is expensive and was not on sale `[glossy-beauty-accessibility]` `[brainandlife-accessible-cosmetics]`.
   - Compacts and pressed powders are flagged as hard to handle `[2024-fullmer-…]` but are barely addressed (only Guide's wide compacts and Kao's sponge-lift compact).
6. **Shade identification for blind users is unsolved.**
   - QR and app solutions need a phone and connectivity. Colour apps fail on shimmer `[gulati-2022-ocad-mrp]`.
   - Shade names are non-descriptive `[rnib-small-changes-makeup]`.
   - No tactile shade-encoding system exists for makeup. Kao, P&G and Victorialand encode product *type*, not shade.
7. **Tactile-encoding conflict and fragmentation.**
   - ACB rejects shapes as a braille replacement and disputes the "10% braille literacy" premise `[acb-resolutions-braille-labeling]`.
   - Victorialand and P&G build on that premise `[victorialand-cyrus-packagingeurope]`.
   - Proprietary or trademarked symbol sets (CyR.U.S.) compete with open standards (Kao/JIS/ISO).
8. **Sustainability conflicts.**
   - Accessibility features (magnets, extra parts, larger packs, rubber over-moulds) add material.
   - Rare Beauty's CPO: "Most of these design elements require additional packaging… trying to hit accessible packaging with using less plastics" `[elf-pagonis-casacolina]`. Waskall: "magnets can come at the expense of sustainability goals" `[glossy-beauty-accessibility]`.
   - Degree's refill was never designed `[degree-inclusive-packagingdigest]`. Soft refill packs get harder to use as they empty `[aptar-inclusive-whitepaper-2024]`.
   - Disabled consumers feel plastic-reduction drives target items they depend on `[purple-tuesday-packaginginsights]`.
9. **Cost and scale barriers.**
   - Custom tooling is expensive for indie brands `[elf-pagonis-casacolina]`, and Kao's notches doubled mould count `[kao-shampoo-notches]`.
   - Prestige brands have slow approval and large legacy portfolios `[elf-pagonis-casacolina]`.
10. **Stigma and aesthetics.**
    - Disabled users want mainstream, stylish products, not "clinical" adaptive ones `[glossy-beauty-accessibility]` `[packaginginsights-inclusive-design-2025]`.
    - Accessibility is often accidental: Rare Beauty "inherently" made products easy to open `[rare-beauty-packagingeurope]`.
11. **Evidence gaps by group.** No cosmetic-specific data exist for tremor amplitude, one-handed users, cognitive disability, or for whole routines (multi-product sequences). Research skews toward older adults and opening `[2024-gan-…]`.

---

## 7. Opportunities for a computational design workflow to go beyond the SOTA

1. **Capability-driven parametric generation (one-size-fits-one).**
   - **Inputs:** a user profile drawn from the clinical measures already used in the corpus (dynamometer grip, tip/key pinch, ARAT level `[2024-fullmer-…]`; torque, Moberg and wrist ROM `[giordani-udesc-…]`), plus one-handed, VI or tremor flags.
   - **Outputs:** grip diameter and cross-section, cap or wing lever arm, knurl, finger-ring or rest geometry, and magnet size.
   - This directly answers gap 1 and puts Giordani's "different jars demand different abilities" finding into practice.
2. **Retrofit-first, mass-customised adapters.**
   - Extend ByStorm's "compatibility checker" idea into a computational fit: scan or measure an existing lipstick, mascara or compact and generate a 3D-printable sleeve, wing or paddle.
   - Reusing mainstream SKUs addresses the stigma gap (users want the same products as friends) and the sustainability gap (no new primary pack) `[bystorm-pida-2026]` `[glossy-beauty-accessibility]`.
3. **Exclusion-based objective over the full task cycle.**
   - Encode the merged task model (identify → grip → open → dose → apply → close → store/recover) `[aptar-inclusive-whitepaper-2024]` `[packaginginsights-full-use-cycle]`.
   - Estimate the capability demand of each step and compute population exclusion, Cambridge-style `[cambridge-idtoolkit-pdf]`. Optimise against material mass (sustainability) and part or mould count (cost, cf. Kao).
   - This turns the qualitative UD checklist into a measurable multi-objective problem.
4. **Physics-checked mechanisms.**
   - Simulate cap opening torque for a given friction coefficient and grip type. Key pinch delivers more torque than tip pinch, per `[arthritis-foundation-eou-components]`.
   - Size the magnetic-closure pull force (a hold-vs-open trade-off; cf. Tilt†).
   - Check tipping and rolling stability, Aptar-style one-hand pump actuation on a table, and stand-up applicators (Kohl).
   - Report numbers against Microsoft's ≤3 lb target `[microsoft-accessible-packaging-toolkit-pdf]`, filling gap 2.
5. **Applicator ergonomics for precision tasks.** Parametrise Guide-style rest points and finger rings for each user's tremor, hand size and preferred posture. Add stability contact with the face or a surface, and nib compliance `[guide-beauty-vam]` `[newmobility-cosmetic-hacks]`. This targets the most-cited makeup-specific barrier (eyeliner, mascara) without HAPTA-level cost.
6. **Generative tactile shade and product encoding.**
   - Generate discriminable tactile codes for *shades* (Gulati's shape-by-tone hierarchy) that also carry short braille strings, reconciling ACB's position with shape coding `[gulati-2022-ocad-mrp]` `[acb-resolutions-braille-labeling]`.
   - Tune emboss height and spacing to fabrication limits (e.g. the 0.2 mm tactile height in `[microsoft-accessible-packaging-toolkit-pdf]`).
   - Pair codes with an embossed QR or NaviLens locator `[navilens-pantene-case]`. Publish as an open parametric library (the Kao/Olay open-sharing precedent) rather than a trademark.
7. **Built-in quantitative validation.** Ship the workflow with a test protocol that logs time, force, torque, spills, failures, assistance and workarounds across repeated full cycles, against a control product. This fills the methodological gaps of Fullmer and of certification `[packaginginsights-full-use-cycle]` `[2024-fullmer-…]`.
8. **Co-design loop with fast fabrication.** Keep users as co-designers, which Microsoft and Aptar recommend. Let them steer parameters directly (sliders or presets mapped to the persona spectrum) and print overnight. Degree's 3D-print iteration shows this is feasible, but nobody has made it parametric or user-driven `[degree-inclusive-packagingdigest]` `[microsoft-creating-accessible-packaging]`.

