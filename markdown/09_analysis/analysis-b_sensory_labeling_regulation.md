---
id: analysis-b_sensory_labeling_regulation
title: "Theme B: Sensory, cognitive and information accessibility, plus regulation"
category: analysis
year: "2026"
authors: "this project"
doi: ""
url: ""
status: saved
source_type: analysis
source_file: "../../analysis/B_sensory_labeling_regulation.md"
mit_link: ""
topics: [braille, cosmetics-beauty, reading-information, FDA-MoCRA, tactile-marking, navilens-qr, pharmaceutical, opening, font-size, arthritis-rheumatic, visual-impairment, blind, JIS, peeling-tearing, screw-cap-closure, ISO-11156, compact-palette, refill-reuse, lipstick, bottle, food-beverage, contrast-colour, user-trial, additive-manufacturing, EU-cosmetics-regulation, friction-texture, co-design, ISO-19809, ISO-17351, older-adults, machine-learning, ISO-17480, European-Accessibility-Act, EU-PPWR]
cites: []
cited_by: []
related: [analysis-c_cosmetics_industry_users, analysis-beyond_sota, ec-readability-guideline-2009, gulati-2022-ocad-mrp, analysis-d_computational_methods, analysis-a_biomechanics_openability, fda-cosmetics-labeling-guide, rnib-accessible-design-guide]
---
# Theme B: Sensory, cognitive and information accessibility, plus regulation

Project: computational design workflow for accessible makeup and cosmetic packaging (MIT computational design and fabrication).
Corpus: `accessible-cosmetic-packaging/` (catalog/manifest.csv, corpus/*). Analysis date: 2026-10-15.

Citation convention: `[doc-id]` is the corpus id. `[doc-id, card]` means only the metadata card or abstract was available (paywalled, blocked or failed download), so the claim rests on the card text, not the full document.

---

## 1. Scope and sources read

**Read in full or in the relevant sections (primary evidence):**

- **EU regulation and precedent:** `eu-cosmetics-reg-1223-2009` (Art. 19, start of Art. 20; text extracted from the OJ PDF), `eaa-annex-i-section-ii` (EAA Annex I Section II, full text), `eu-2001-83-art56a`, `ec-braille-guidance-2005` (EC guidance on Art. 56a, all 4 pp.), `ec-readability-guideline-2009` (EC readability guideline as adopted by ANM Romania Decision 8/2009: type-size, layout, colour and labelling chapters).
- **US:** `fda-cosmetics-labeling-guide` (prominence, type size, ingredient and warning sections), `fda-cfr-701` (index of 21 CFR 700/701/740), `fda-mocra` (FDA overview page), `fda-mocra-linked-bills-117hr2617enr` (enrolled H.R. 2617, FD&C §609 Labeling text and effective-date clause).
- **Other jurisdictions:** `health-canada-cosmetic-labelling-summary`, `uk-cosmetics-enforcement-guidance` (landing page only), `2024-feng-lack-of-braille-labelling-and-instructions-on` (card), `2016-mohamed-braille-readability-in-packaging-design-of-egyptian` (card).
- **Standards:** `iso-19809-2017`, `iso-17351-bsi`, `jis-s-0025-afnor` (catalogue pages only; all paywalled), `jis-s-0021-1-2020-preview` (scope and TOC), `jis-s-0022-4-2007-preview` (scope), `iso-tc122-catalogue`, `iso-11156-din-toc`, `iso-17480-din-toc`.
- **Guidelines and toolkits:** `rnib-accessible-design-guide` (full), `sensory-trust-print` (full), `microsoft-creating-accessible-packaging` (braille, QR, iconography sections and checklist), `pac-nz-arthritis-guidelines` (labelling guidelines 17 to 19).
- **Industry cases:** `kao-shampoo-notches`, `kao-ud-history`, `kao-ud-containers-rnd`, `pac-herbal-essences-ud-case`, `averydennison-inclusive-beauty`, `navilens-pantene-case`, `victorialand-cyrus-packagingeurope`, `victorialand-packagingstrategies`, `pg-sustainable-accessible-blog`, `olay-easy-open-lid-packaginginsights`, `euroblind-accessible-packaging`, `rnib-whatsin-store`, `epda-on-pack-accessibility`, `packaginginsights-inclusive-design-2025`, `tilt-beauty-tear-strip-packagingeurope`, `bystorm-pida-2026`, `berlin-packaging-inclusive-beauty`, `purple-tuesday-packaginginsights`, `brainandlife-accessible-cosmetics`, `glossy-beauty-accessibility`.
- **User voice and advocacy:** `rnib-small-changes-makeup`, `acb-resolutions-braille-labeling`, `packaginggateway-visually-impaired`, `cosmeticsbusiness-lucy-edwards-pantene`.
- **Research (full text):** `gulati-2022-ocad-mrp` (OCAD MDes, accessible cosmetic packaging for blind and visually impaired users), `2026-gao-text-based-tactile-graphics-generation-for-the-visually` (generative, fabrication-aware tactile graphics with braille), `jicc-2025-braille-printing` (FDM vs SLS vs resin braille plates), `2025-azmin-advancing-universal-design-through-inclusive-packaging-and`, `2026-kalam-designing-inclusive-tactile-ecosystems-braille-stickers-as`.

**Abstract or card only (paywalled, blocked or failed):** `2021-milos-use-and-analysis-of-uv-varnish-printed`, `2022-sahel-impact-of-innovative-packaging-on-the-attitudes`, `zolek-2024-fdm-braille`, `2017-mira-use-of-additive-manufacturing-to-obtain-moulds`, `2021-mukhiddinov-a-systematic-literature-review-on-the-automatic`, `2020-awad-3d-printed-tablets-printlets-with-braille-and`, `2025-gan-combining-visual-and-tactile-senses-to-design`, `2015-polyvinyl-chloride-film-local-isometric-heat-treatment`, `2016-macromechanism-of-polyvinyl-chloride-shrink-sleeves-embossed`, `2018-kondratov-relaxation-processes-in-the-shrinkable-polyvinylchlorid`, `2019-aimonetti-long-term-cosmetic-application-improves-tactile-discrim`, `pg-herbal-essences-tactile-packworld`, `domino-pg-tactile`, `estee-lauder-vma`, `eu-eaa-2019-882`, `eu-ppwr-2025-40`, `eu-ppwr-summary`, `accessible-canada-act`.

**Corpus gaps that limit this analysis:**

- The full text of the EAA (2019/882), PPWR (2025/40) and their summaries were saved as 0-byte HTML, so only Annex I Section II of the EAA and the PPWR metadata cards could be used.
- ISO 19809, ISO 17351, ISO 11156 and JIS S 0025 are paywalled, so only their scopes and TOCs are available. No braille dot dimensions from ISO 17351 or EN 15823 are in the corpus.
- Estée Lauder VMA and the Packaging World Herbal Essences article failed to download.
- No OCR existed yet for folders 02 to 08. PDFs were text-extracted with pypdf in the scratchpad.

---

## 2. State of the art: what is known

### 2.1 The user problem in cosmetics specifically

- Blind and visually impaired (BVI) users cannot easily (a) tell cosmetic products apart, (b) identify colours and shades, or (c) read label information such as expiry dates. Users break makeup use into five steps: select product, identify colour, verify label info (expiry), apply, close the container securely [gulati-2022-ocad-mrp].
- Users currently self-label after purchase with home-made braille labels or abbreviations (e.g. "BRN" and "BPL" for two lipsticks in identical cases), which depends on sighted help [gulati-2022-ocad-mrp]. A blind RNIB ambassador says shade names like "legend" or "whisper" are meaningless to her. She asks for the colour beside the shade name, or a QR code [rnib-small-changes-makeup].
- **Shade identification is the least-solved sub-problem.** Generic colour-recognition apps (Colour Blind Pal, BLIND) misread makeup shades: pink read as white, blue read as brown, and they fail on glitter or shimmer finishes [gulati-2022-ocad-mrp].
- Identical primary forms within a range are the main barrier for identification by touch, e.g. shampoo vs conditioner and lipstick vs lipstick [kao-shampoo-notches; victorialand-cyrus-packagingeurope; navilens-pantene-case; gulati-2022-ocad-mrp].
- Glossy labels defeat camera-based aids (Be My Eyes) [gulati-2022-ocad-mrp]. Shiny finishes cause glare for partially sighted readers [rnib-accessible-design-guide]. The EC readability guideline advises avoiding "highly glossy, metallic or reflective packaging" [ec-readability-guideline-2009]. This is in direct tension with premium makeup aesthetics.
- Broader packaging evidence: 9 in 10 blind and partially sighted people find packaging information difficult or impossible to read [rnib-whatsin-store; euroblind-accessible-packaging]. This is food-focused research, but it is the most-cited figure.

### 2.2 Tactile identification: three competing paradigms

1. **Standardised abstract marks (Japan).**
   - Kao introduced side notches or knurls on shampoo bottles (market debut October 1991). It withdrew its utility-model application so the mark could become an industry standard through the Japan Cosmetic Industry Association. Nearly all Japanese shampoos now carry it.
   - The mark was codified in JIS S 0021 (2000) and cited as an example in ISO 11156:2011.
   - A line-shaped mark for body wash was added at the JIS revision (JIS S 0021:2014) after user tests with visually impaired people. Kao uses it from 2015 on Bioré u, and on refill caps from 2016 [kao-shampoo-notches; kao-ud-history; kao-ud-containers-rnd].
   - The cost driver was twice the number of moulds [kao-shampoo-notches].
2. **Brand-specific tactile symbol sets.**
   - Herbal Essences (P&G): four raised straight lines on shampoo and two rows of raised circles on conditioner, on the back of the bottle. Launched 2018 on Bio:Renew and extended to all shampoo and conditioner lines from January 2020 [averydennison-inclusive-beauty; pac-herbal-essences-ud-case]. The card for the failed Packaging World article says the marks are "RNIB-tested" [pg-herbal-essences-tactile-packworld, card]. CO2-laser tactile marks on PET with Domino [domino-pg-tactile, card].
   - VictoriaLand CyR.U.S.: trademarked raised "emoji-like" symbols on caps (crescent moon = night cream, wave = moisturiser, one teardrop = face oil, two teardrops = serum), plus an embossed QR code leading to audio [victorialand-cyrus-packagingeurope; victorialand-packagingstrategies].
   - P&G Ariel SECURECLIC: a new tactile symbol for laundry detergent plus NaviLens [pg-sustainable-accessible-blog].
3. **Braille.**
   - L'Occitane has used braille since 1997 and now has it on 70% of products [averydennison-inclusive-beauty]. Olay Easy Open Lid used braille with a high-contrast label [olay-easy-open-lid-packaginginsights]. Tilt Beauty has on-pack braille [tilt-beauty-tear-strip-packagingeurope]. Isamaya Ffrench added braille but was criticised for complex assembly [glossy-beauty-accessibility].
   - Braille on mailer boxes is used to locate a QR code [bystorm-pida-2026; microsoft-creating-accessible-packaging].

- **Active controversy.** The braille-readership statistic ("fewer than 10%") is used by P&G and VictoriaLand to justify symbols over braille [packaginggateway-visually-impaired; victorialand-cyrus-packagingeurope; gulati-2022-ocad-mrp].
- The American Council of the Blind's Resolution 2024-01 rejects shapes as a replacement for braille, cites a JVIB 2022 paper saying the "ten percent" figure "has no basis", and asks P&G to add braille. It also notes that recognising a few characters does not require full braille literacy [acb-resolutions-braille-labeling].
- **The state of the art therefore has no consensus on what the tactile channel should carry.**

### 2.3 Visual legibility (low vision is the majority case)

- Generic clear-print guidance exists (RNIB, Sensory Trust, EC readability, Arthritis/GTRI). The common points are:
  - sans-serif type;
  - sentence or lower case rather than all caps;
  - no italics or underlining;
  - left-aligned, not justified;
  - no text over images or patterns;
  - dark text on a light background;
  - colour never the only cue [rnib-accessible-design-guide; sensory-trust-print; ec-readability-guideline-2009; pac-nz-arthritis-guidelines].
- Tonal (luminance) contrast matters more than hue contrast. RNIB suggests checking in greyscale [rnib-accessible-design-guide].
- Durability matters: print rubs off faster for people with low vision because they handle products more [rnib-accessible-design-guide].
- Hyperlegible typefaces are entering beauty: Tilt Beauty uses the Braille Institute's Atkinson Hyperlegible font on pack and web [tilt-beauty-tear-strip-packagingeurope; packaginginsights-inclusive-design-2025].
- None of the legibility guidance is cosmetics-specific. Its numeric values come from documents, medicines, appliances and food (Section 3).

### 2.4 Digital and multimodal aids

- **NaviLens.**
  - Food precedent: Kellogg's trial on Coco Pops with 118 respondents; 97% rated the accessible pack a good or great idea. The NaviLens code is detectable from up to about 3 m and led to EU-wide cereal rollout [rnib-whatsin-store; euroblind-accessible-packaging].
  - Pantene Miracles (P&G, RNIB, Lucy Edwards) is the first mass-market hair-care rollout. It reads out product type, variant, directions, warnings and format in up to 42 languages and is printed within the existing print workflow [navilens-pantene-case; cosmeticsbusiness-lucy-edwards-pantene].
  - Performance claims (12 times QR range, 160° angle, 1/30 s) are vendor-reported [navilens-pantene-case].
- **QR codes:** embossed or braille-labelled QR codes make the code findable by touch [victorialand-cyrus-packagingeurope; microsoft-creating-accessible-packaging]. Microsoft also recommends a text URL beside the code [microsoft-creating-accessible-packaging].
- **Apps:**
  - Gulati's "Beauty Ally" concept combines barcode/QR product ID, colour, expiry and ingredients by audio, plus expert video feedback [gulati-2022-ocad-mrp].
  - The Estée Lauder Voice-enabled Makeup Assistant is described on its card as an AI app giving audio feedback on application [estee-lauder-vma, card; page failed].
  - Herbal Essences announced an Alexa skill [averydennison-inclusive-beauty].
  - Shiseido and Google ran the "Braille Nails" sensor concept [averydennison-inclusive-beauty].
- **Caution in the literature:** technology-only solutions can exclude people with limited digital access or literacy, so channels should be layered (tactile, visual and audio) [2025-azmin-advancing-universal-design-through-inclusive-packaging-and]. The EAA's packaging requirement for instructions also asks for "more than one sensory channel" [eaa-annex-i-section-ii].

### 2.5 Cognitive accessibility (thin evidence)

- EAA Annex I Sec. II requires information "presented in an understandable way" [eaa-annex-i-section-ii].
- The Microsoft checklist asks for "common, everyday language". Its iconography guidance says icons plus text together reduce misinterpretation and help people with dyslexia or learning disabilities [microsoft-creating-accessible-packaging].
- The EC readability guideline recommends simple words, short sentences and at most two heading levels [ec-readability-guideline-2009].
- Kao labels all products with intelligible category names to prevent mis-purchase and mis-refilling [kao-ud-history].
- ISO 17480 has a cognition clause and an Annex E on cognition and opening [iso-17480-din-toc]. ISO 11156 covers information and marking in 4.1 [iso-11156-din-toc]. The texts are paywalled.
- The Arthritis/GTRI guidelines give an unambiguous date format: four-digit year, three-letter month, date label next to the date and visually distinct from the lot number [pac-nz-arthritis-guidelines].
- Gulati asks for palettes ordered light to dark as a cognitive and tactile aid [gulati-2022-ocad-mrp].

### 2.6 Fabrication of tactile information (relevant to computational fabrication)

- **Flat substrates:** embossing in the same pass as the cutting and creasing tool, so braille costs little extra on thin carton board; thick corrugate needs added labels [microsoft-creating-accessible-packaging].
- **UV inkjet varnish braille** on flexo labels: 12 layers is the quality and economy threshold; 8 to 10 layers were rated poor [2021-milos-use-and-analysis-of-uv-varnish-printed, card].
- **Shrink sleeves:** local isometric heat treatment of PVC shrink film creates tactile marks and braille that appear only after shrinkage. Relief depends on braille pixel diameter and the gap between container and film [2015-polyvinyl-chloride-film-local-isometric-heat-treatment; 2016-macromechanism-of-polyvinyl-chloride-shrink-sleeves-embossed; 2018-kondratov-relaxation-processes-in-the-shrinkable-polyvinylchlorid; all cards]. This is one of the few methods for curved containers.
- **Laser:** CO2-laser tactile marks on PET bottles [domino-pg-tactile, card].
- **Additive manufacturing:**
  - Resin (SLA) gave the best tactile braille readability; FDM was second; SLS polyamide was poor because of surface roughness. The evaluation was qualitative, by one braille-fluent evaluator, without surface metrology [jicc-2025-braille-printing].
  - FDM dots come out under target height and diameter [zolek-2024-fdm-braille, card].
  - 3D-printed moulds are a low-cost way to thermoform tactile graphics [2017-mira-use-of-additive-manufacturing-to-obtain-moulds, card].
  - Braille and Moon patterns have been printed onto orally disintegrating tablets [2020-awad-3d-printed-tablets-printlets-with-braille-and, card].
- **Computational generation:**
  - Gao et al. present the first text-to-2.5D tactile graphic generator that jointly produces relief, tactile textures and braille compliant with the standard. It is fabrication-aware: base plates are flattened because "braille readability is highly sensitive to sub-millimeter geometric variation". Output is SLA-printed and tested with BLV users, who preferred it over baselines. It targets flat plates, not packaging [2026-gao-text-based-tactile-graphics-generation-for-the-visually].
  - A systematic review of automatic tactile-graphics generation identifies cost and a lack of training data as barriers [2021-mukhiddinov-a-systematic-literature-review-on-the-automatic, card].
- **Low-cost retrofit:** braille and tactile stickers ("Nirdesh"); user evaluation is still only proposed [2026-kalam-designing-inclusive-tactile-ecosystems-braille-stickers-as].

### 2.7 Ageing touch

- Tactile acuity declines with age. A dynamic-touch test on PMMA band gratings showed an 83 µm drop in discrimination threshold after one month of an active cosmetic, so acuity is measurable and modifiable [2019-aimonetti-long-term-cosmetic-application-improves-tactile-discrim, card].
- RNIB notes reduced fingertip sensitivity (e.g. diabetes). It also notes that heavy pressure reduces a braille reader's sensitivity [rnib-accessible-design-guide].

---

## 3. Quantitative design constraints

All values are as stated in the source. Unit conversions in brackets are arithmetic only.

### 3.1 Braille

| Quantity | Value | Source |
|---|---|---|
| Braille dot height | 0.5 mm | [2026-gao-text-based-tactile-graphics-generation-for-the-visually] (citing BANA tactile-graphics guidelines); [rnib-accessible-design-guide] ("0.5 mm is the height of a braille dot") |
| Braille dot height, readability target on packaging | 0.4 to 0.5 mm; 0.2 mm "had success" but is below recommendation | [microsoft-creating-accessible-packaging] |
| Braille dot diameter | 1.5 mm | [2026-gao-...]; [microsoft-creating-accessible-packaging] |
| Braille dot spacing within a cell | 2.5 mm [Gao]; 2.4 mm [Microsoft] (the discrepancy is in the sources) | [2026-gao-...]; [microsoft-creating-accessible-packaging] |
| Braille cell-to-cell spacing | 6 mm | [2026-gao-...] |
| Braille dot shape (computational) | smooth dome | [2026-gao-...] |
| Braille dot size and spacing vs pack size | do not scale with pack size or shape | [microsoft-creating-accessible-packaging] |
| Braille cell standard (EU medicines) | Marburg Medium "highly recommended"; uncontracted braille; contracted or abbreviated braille, or a "tab" label, only for packs of 10 ml or less | [ec-braille-guidance-2005] |
| Braille font size via embossing (Egyptian pharma study) | 18 pt "Braille Normal" usable; 20 pt preferred; reduce default letter and word spacing from 24 pt upward | [2016-mohamed-..., card] |
| UV inkjet varnish braille | 12 varnish layers minimum for good legibility; 8 to 10 layers poor | [2021-milos-..., card] |

### 3.2 Tactile marks and symbols

| Quantity | Value | Source |
|---|---|---|
| Tactile marking relief | raised 0.5 to 1.5 mm; embossed, not engraved | [rnib-accessible-design-guide] |
| Single tactile letter | capitals, at least 7 mm high (about 28 pt Arial) | [rnib-accessible-design-guide] |
| Tactile letters forming words | 15 mm | [rnib-accessible-design-guide] |
| Tactile symbol (e.g. on/off) | at least 11 × 13 mm | [rnib-accessible-design-guide] |
| Tactile marks vs print | adjacent to print, not on top of it; must be clearly linked to the feature they label | [rnib-accessible-design-guide] |
| Herbal Essences code | shampoo: 4 raised straight lines; conditioner: 2 rows of raised circles (back of bottle). Dimensions not given | [averydennison-inclusive-beauty] |
| Kao shampoo notches | rear side, vertical lines; Japanese industry standard since JIS S 0021 (2000). Dimensions not in corpus | [kao-shampoo-notches] |

### 3.3 Print legibility and contrast

| Quantity | Value | Source |
|---|---|---|
| Text contrast ratio | at least 4.5:1 (typical acuity at age 80); at least 7:1 for important information; maximum 21:1 | [rnib-accessible-design-guide] |
| Control or button vs background contrast | at least 3:1 | [rnib-accessible-design-guide] |
| Packaging text and graphics contrast (checklist) | at least 3:1 | [microsoft-creating-accessible-packaging] |
| Clear print | 14 pt Arial (about 3.5 mm capital) [RNIB]; minimum 12 pt Arial, ideally 14 pt [Sensory Trust] | [rnib-accessible-design-guide]; [sensory-trust-print] |
| Large print | 16 pt Arial or larger (about 4 mm capital); most requests are 18 to 20 pt | [rnib-accessible-design-guide]; [sensory-trust-print] |
| Headings | at least 20% larger than body text | [sensory-trust-print] |
| Product instructions | sans serif, at least 14 pt Arial equivalent, contrast at least 4.5:1 | [rnib-accessible-design-guide] |
| Labels read without glasses (e.g. shower, PIN pad) | at least 5 mm (numbers or capitals) | [rnib-accessible-design-guide] |
| EU medicines label text | at least 7 pt, or lower-case "x" at least 1.4 mm; line spacing at least 3 mm | [ec-readability-guideline-2009] |
| EU medicines leaflet | at least 9 pt Times New Roman, line spacing at least 3 mm; line spacing at least 1.5 × word spacing | [ec-readability-guideline-2009] |
| Large-print leaflet for partially sighted (EU medicines) | sans serif, 16 to 20 pt, black on white | [ec-braille-guidance-2005] |
| Small-container threshold (EU medicines) | 10 ml or less | [ec-readability-guideline-2009]; [ec-braille-guidance-2005] |
| Critical text on food packs (Arthritis/GTRI) | at least 12 pt ("4.25 mm" as stated); at least 9 pt ("3.17 mm" as stated) if pack area is under 100 cm² | [pac-nz-arthritis-guidelines] |
| Date format | four-digit year, at least three-letter month; date label nearer to the date than to the lot number | [pac-nz-arthritis-guidelines] |

### 3.4 US mandatory type sizes (21 CFR, via the FDA Cosmetics Labeling Guide)

| Quantity | Value | Source |
|---|---|---|
| Ingredient declaration | at least 1/16 in (about 1.6 mm), measured on lower-case "o"; at least 1/32 in (about 0.8 mm) if label-bearing area is under 12 in² (21 CFR 701.3(b), (p)) | [fda-cosmetics-labeling-guide] |
| Warning statements | at least 1/16 in, bold, on a contrasting background (21 CFR 740.2) | [fda-cosmetics-labeling-guide] |
| Net contents letter height by principal display panel (PDP) area | 1/16 in (≤ 5 in²); 1/8 in (> 5 to 25 in²); 3/16 in (> 25 to 100 in²); 1/4 in (> 100 in²); height:width ≤ 3:1; in bottom 30% of PDP (21 CFR 701.13) | [fda-cosmetics-labeling-guide] |
| Small or "boudoir-type" containers (≤ 1/4 oz, compacts, pencils) | PDP may be a tear-away tag or tape; type size set by total container dimensions | [fda-cosmetics-labeling-guide] |

### 3.5 EU mandatory thresholds (1223/2009)

| Quantity | Value | Source |
|---|---|---|
| Nominal content declaration | not required below 5 g or 5 ml, for free samples or single-application packs (Art. 19(1)(b)) | [eu-cosmetics-reg-1223-2009] |
| Period-after-opening symbol | used when minimum durability exceeds 30 months (Art. 19(1)(c)) | [eu-cosmetics-reg-1223-2009] |

### 3.6 Digital aids, population and adoption

| Quantity | Value | Source |
|---|---|---|
| NaviLens detection | up to about 3 m [RNIB/EBU]; vendor claims 12 × QR distance, up to 160° angle, 1/30 s, 42 languages | [rnib-whatsin-store]; [euroblind-accessible-packaging]; [navilens-pantene-case] |
| Population and adoption figures | about 60% of consumers accidentally swapped shampoo and rinse (Kao 1990 survey); 97% approval of the accessible Kellogg's pack (n = 118); L'Occitane braille on 70% of products | [kao-shampoo-notches]; [rnib-whatsin-store]; [averydennison-inclusive-beauty] |
| Elderly tactile acuity (dynamic touch) | measurable at tens-of-µm resolution; 83 µm threshold change after one month of treatment | [2019-aimonetti-..., card] |

---

## 4. Regulatory map

### 4.1 By jurisdiction

| Jurisdiction | Mandatory (what is actually required) | Voluntary or precedent | Coming (dates as stated in corpus) |
|---|---|---|---|
| **EU, cosmetics** | Reg. 1223/2009 **Art. 19(1)**: container and packaging must bear required particulars in "indelible, easily legible and visible lettering": (a) responsible person; (b) nominal content; (c) date of minimum durability or PAO symbol; (d) precautions; (e) batch; (f) function; (g) ingredients (may be on packaging alone). **Art. 19(2)**: if (d) or (g) cannot be labelled for practical reasons, use an enclosed or attached leaflet, label, tape, tag or card, referenced by the Annex VII point 1 symbol. **Art. 19(3)**: small products may use a notice near the display. **Art. 19(5)**: Member States set the language. **Art. 20(1)**: claims must not mislead. **No numeric font size, contrast, braille or tactile requirement.** [eu-cosmetics-reg-1223-2009] | Braille and tactile marks are voluntary (e.g. L'Occitane) [averydennison-inclusive-beauty]. Commercial braille is not compulsory on consumer packaging [packaginggateway-visually-impaired] | none found in corpus |
| **EU, accessibility (EAA 2019/882)** | Annex I Sec. II: packaging and its information (opening, closing, use, disposal) "shall be made accessible", on the package when feasible. Instructions must use more than one sensory channel, be understandable, use fonts of adequate size and suitable shape, sufficient contrast and adjustable spacing [eaa-annex-i-section-ii]. **Scope is the Art. 2(1) products (ICT-type), not cosmetics** [eu-eaa-2019-882, card] | Precedent and benchmark for cosmetics | in effect 2025 [microsoft-creating-accessible-packaging] |
| **EU, packaging (PPWR 2025/40)** | Applies from 12 Aug 2026; minimisation, reuse and labelling rules interact with closures and refills [eu-ppwr-2025-40, card]. **Article-level content not available in corpus (0-byte download), so not verified** | n/a | 12 Aug 2026 [eu-ppwr-2025-40, card] |
| **EU, medicines (precedent)** | Dir. 2001/83/EC **Art. 56a**: product name (Art. 54(a)) in braille on packaging; leaflet available on request in formats for blind and partially sighted people [eu-2001-83-art56a]. EC guidance: applies to authorisations after **30 Oct 2005**; outer packaging only; name plus strength; all languages for multilingual packs; adhesive braille label allowed on large bottles without cartons; braille may overlap print if the print stays legible [ec-braille-guidance-2005] | EC readability guideline: 7 pt / 1.4 mm x-height and the other numeric rules in Section 3 [ec-readability-guideline-2009] | n/a |
| **US** | FD&C **§602(c)**: misbranded if required info lacks prominence and conspicuousness "likely to be read" [fda-cosmetics-labeling-guide]. **21 CFR 701.2** (panel display, letter style and size, background contrast, no obscuring vignettes), **701.3** (ingredients at least 1/16 in or 1/32 in), **701.10** (PDP), **701.13** (net contents type size), **740.2** (warnings at least 1/16 in, bold, contrasting) [fda-cosmetics-labeling-guide; fda-cfr-701]. MoCRA §609(a): label must carry a domestic address, phone or electronic contact (may be a website) for adverse-event reports; §609(c): professional-use statement [fda-mocra-linked-bills-117hr2617enr]. **No braille, tactile or accessibility-format duty** | ACB resolutions (braille advocacy) [acb-resolutions-braille-labeling] | §609(a) takes effect 2 years after enactment. §609(b) fragrance-allergen labelling: NPRM within 18 months, final rule within 180 days of comment close; FDA "shall consider" EU format [fda-mocra-linked-bills-117hr2617enr]; FDA page lists it as a pending regulation [fda-mocra]. Final-rule status not in corpus |
| **UK (GB/NI)** | 1223/2009 as retained, plus Cosmetic Products Enforcement Regulations 2013 (OPSS guidance) [uk-cosmetics-enforcement-guidance]. Guidance body text not captured, so detail not verified | RNIB guidance and campaigns [rnib-accessible-design-guide; rnib-whatsin-store] | none in corpus |
| **Canada** | Cosmetic Regulations s.21 (INCI ingredient labelling; shades and colours under 21.2(2); small and ornamental containers) [health-canada-cosmetic-labelling-summary]. Health Canada guide wants labels "easily readable and understandable" but gives **no accessibility guidance** [gulati-2022-ocad-mrp]. The industry guide is not legally binding [health-canada-cosmetic-labelling-summary] | Accessible Canada Act is a federal barrier-free framework [accessible-canada-act, card]. Packaging specifics not verified | not in corpus |
| **Japan** | none found mandatory | JIS S 0021 (shampoo notches, body-wash line mark), JIS S 0021-1:2020 = ISO 11156 IDT, JIS S 0022-4 (user evaluation method), JIS S 0025 = ISO 11683 tactile danger warnings [kao-shampoo-notches; jis-s-0021-1-2020-preview; jis-s-0022-4-2007-preview; jis-s-0025-afnor] | n/a |
| **China** | Barrier-Free Environment Creation Law **Art. 37** (Sept 2023) requires braille labelling and instructions for **pharmaceuticals** (not cosmetics) [2024-feng-..., card] | n/a | n/a |
| **Egypt** | no braille-on-packaging legislation [2016-mohamed-..., card] | n/a | n/a |
| **International standards** | none are mandatory | ISO 11156 (general), **ISO 19809:2017** (information and marking; consumer packaging; excludes medicines and medical devices; 18 pp.; confirmed 2023) [iso-19809-2017], **ISO 17351:2013** (braille on medicinal packaging; "principles can be applied in other sectors") [iso-17351-bsi], ISO 11683 (tactile danger warnings), ISO 17480 (ease of opening) [iso-tc122-catalogue]. A new TC 122 item "Accessible Packaging Design – Usability" is at stage 30.92 [iso-tc122-catalogue] | ISO usability work item in progress (no date in corpus) |

### 4.2 Bottom line

- **No jurisdiction in the corpus mandates any accessibility feature on cosmetic packaging.**
- EU cosmetics law sets only a qualitative "easily legible" duty with no metric.
- The US sets minimum letter heights (as small as 1/32 in) but nothing on tactile or alternative formats.
- The binding precedents for braille (EU Art. 56a, China Art. 37) are confined to medicines.
- The EAA is the closest horizontal rule, but its packaging clause covers in-scope ICT products only.

---

## 5. Industry practice and case examples

| Case | Channel(s) | What is notable | Source |
|---|---|---|---|
| Kao shampoo/conditioner notches (1991) and body-wash line (2015) | tactile, moulded | Only cross-brand tactile convention in personal care; patent waived; standardised in JIS/ISO 11156; extended to refill caps | [kao-shampoo-notches; kao-ud-history; kao-ud-containers-rnd] |
| Herbal Essences (P&G), 2018 to 2020 | tactile (lines vs dots), Alexa skill | Mass-market US first; PAC Global "Best in Show" 2020; brand-specific code | [averydennison-inclusive-beauty; pac-herbal-essences-ud-case; purple-tuesday-packaginginsights] |
| Pantene Miracles × NaviLens × RNIB (2022 onward) | digital audio (NaviLens) | Printed in the existing flexo flow; reads INCI-type info, warnings and directions in 42 languages | [navilens-pantene-case; cosmeticsbusiness-lucy-edwards-pantene] |
| VictoriaLand CyR.U.S. (2020) | raised pictograms on caps, embossed QR to audio | Only makeup/skincare-specific symbol vocabulary; trademarked (proprietary); developed with LightHouse | [victorialand-cyrus-packagingeurope; victorialand-packagingstrategies; packaginggateway-visually-impaired] |
| L'Occitane (since 1997) | braille | Longest-running cosmetic braille programme; 70% of SKUs | [averydennison-inclusive-beauty] |
| Olay Easy Open Lid (2021, limited prototype) | braille, high-contrast label, winged lid | Combines dexterity and vision features | [olay-easy-open-lid-packaginginsights; brainandlife-accessible-cosmetics] |
| Tilt Beauty (2024/25) | braille, Atkinson Hyperlegible typeface, tear strip | Makeup brand built around accessibility | [tilt-beauty-tear-strip-packagingeurope; packaginginsights-inclusive-design-2025; glossy-beauty-accessibility] |
| P&G Ariel SECURECLIC | tactile symbol, NaviLens, large instructions | Child-resistant packaging reconciled with inclusive packaging | [pg-sustainable-accessible-blog] |
| Isamaya Ffrench redesign | braille | Criticised: braille added but assembly too complex for low-vision users | [glossy-beauty-accessibility] |
| Kellogg's × RNIB (food) | NaviLens, braille, larger print | Strongest user evidence (97% of 118) | [euroblind-accessible-packaging; rnib-whatsin-store] |
| Microsoft / Xbox packaging | embossed braille on QR, tactile wayfinding, iconography | Published dimensions and checklist; embossing in the die-cut pass | [microsoft-creating-accessible-packaging] |
| Estée Lauder VMA | voice/AI app | Addresses application feedback, not packaging (page not retrieved) | [estee-lauder-vma, card] |
| ByStorm PIDA 2026 | braille locator for QR; audio, visual and Easy Read instructions | Multi-format, including cognitive (Easy Read) | [bystorm-pida-2026] |

**Pattern:**

- Hair care leads (shampoo vs conditioner is the canonical problem).
- Colour cosmetics lag. No case in the corpus solves **shade identification** on lipsticks, palettes or foundations by tactile means, apart from Gulati's co-design proposals.
- Most beauty cases are single-brand pilots or limited editions (Olay, Kellogg's Love Notes), a criticism made explicitly in [packaginggateway-visually-impaired].

---

## 6. Limitations and gaps in the state of the art

1. **No cosmetics-specific, quantified accessibility requirement exists.** EU Art. 19 "easily legible" has no metric. ISO 19809 is the right scope but is paywalled and voluntary. Designers fall back on medicines (7 pt / 1.4 mm x-height) or document guidance (14 pt) that ignore cosmetic formats: lipstick bullets, compacts, pencils, palettes and curved tubes [eu-cosmetics-reg-1223-2009; ec-readability-guideline-2009; rnib-accessible-design-guide].
2. **The small-pack problem is unresolved.**
   - US law lets ingredient text drop to 1/32 in on labels under 12 in² [fda-cosmetics-labeling-guide], below every legibility recommendation in Section 3.
   - EU Art. 19(2) pushes the same information to leaflets or tags [eu-cosmetics-reg-1223-2009].
   - Braille cannot shrink because dot size and spacing are fixed [microsoft-creating-accessible-packaging]. The medicines precedent simply relaxes to contracted braille at 10 ml or less [ec-braille-guidance-2005].
   - Nothing in the corpus says how to allocate scarce surface area across legal text, brand, print, tactile code and digital code.
3. **Shade and colour identification is essentially unsolved.** No standard, regulation or commercial system encodes shade (lightness, undertone, finish) non-visually. Apps misidentify cosmetic colours, especially shimmer [gulati-2022-ocad-mrp]. Users explicitly ask for it [rnib-small-changes-makeup]. Proposals (shape per lightness band, light-to-dark ordering) come from 3 co-designers and are untested [gulati-2022-ocad-mrp].
4. **Fragmented, proprietary tactile vocabularies.** Kao/JIS, Herbal Essences, CyR.U.S. (trademarked) and Ariel each use different codes. Users must learn one code per brand. Only Japan has an industry convention, and it covers three hair and body categories. No published dimensions exist for any of these marks in the corpus, so they are not reproducible.
5. **Unresolved braille vs symbol debate, and weak evidence on both sides.** The "<10% read braille" figure drives industry choices but is contested by ACB [acb-resolutions-braille-labeling]. No study in the corpus compares braille vs abstract symbol vs pictogram vs digital code for cosmetic identification speed or error rate with a real sample.
6. **Validation is tiny or absent.**
   - Gulati: n = 3 co-designers [gulati-2022-ocad-mrp].
   - JICC: one evaluator, qualitative, no surface metrology [jicc-2025-braille-printing].
   - Kalam: evaluation only proposed [2026-kalam-...].
   - Azmin: conceptual review [2025-azmin-...].
   - NaviLens performance numbers are vendor claims [navilens-pantene-case].
   - Herbal Essences user testing is reported only as "RNIB-tested" [pg-herbal-essences-tactile-packworld, card].
7. **Curved and doubly-curved surfaces are ignored by tactile methods.**
   - Braille specs and Gao's generator assume planar plates. Gao flattens the base precisely because sub-millimetre variation ruins readability [2026-gao-...].
   - Cosmetic primaries are cylinders, domes and freeform caps. Only shrink-sleeve thermal embossing addresses curvature, and only for PVC [2016-macromechanism-..., card].
8. **Fabrication fidelity is uncharacterised for packaging materials.**
   - FDM undershoots dot height and diameter [zolek-2024-fdm-braille, card]; SLS is too rough [jicc-2025-braille-printing]; UV varnish needs at least 12 layers [2021-milos-..., card].
   - There is no corpus data on tactile durability under the cosmetic use environment: wet shower use, oils, emollients, abrasion in handbags. RNIB itself flags rub-off [rnib-accessible-design-guide].
9. **Optical properties of premium finishes are not quantified.** Guidance warns against gloss and metallics [ec-readability-guideline-2009; rnib-accessible-design-guide], but no metric links gloss or BRDF and viewing geometry to an effective contrast ratio. The 4.5:1 / 7:1 / 3:1 ratios are screen-derived and are applied to printed, curved, glossy substrates without validation.
10. **Digital aids add dependency without fallback design.** They require a smartphone, connectivity and app literacy [gulati-2022-ocad-mrp; 2025-azmin-...]. Code placement on curved or small packs and findability by touch are handled ad hoc (embossed QR, braille "QR" label). No placement rules exist in the corpus.
11. **Cognitive accessibility is almost unaddressed for cosmetics.** It appears only as generic principles (plain language, icons plus text, consistent category names). Nothing covers multi-step routines (skincare layering order), PAO/expiry comprehension or shade naming.
12. **Regulatory blind spots and timing.**
    - The EAA excludes cosmetics. MoCRA adds label content (contact info, upcoming fragrance allergens) that competes for space but adds no accessibility duty [fda-mocra-linked-bills-117hr2617enr].
    - PPWR content, which may push refills and minimisation, was not retrievable, so its interaction with accessibility features remains speculative in this corpus.
13. **No integrated design tool.** Every source is a checklist (Gulati, Microsoft, RNIB) or a one-off pack. None turns regulatory content, legibility rules, tactile specs and fabrication limits into a design that can be generated or verified.

---

## 7. Opportunities for a computational design workflow to go beyond the state of the art

### O1. Compliance-and-legibility solver for label layout

- **Input:** container geometry (mesh or NURBS) and per-market label content as structured data:
  - EU Art. 19(1)(a)–(g);
  - US 21 CFR 701.3, 701.13, 740.2;
  - MoCRA §609(a) contact;
  - later §609(b) allergens.
- **Process:**
  - Compute the usable developable label regions. Exclude surfaces where 21 CFR excludes labelling: "bottom, shoulder, neck, flange, decorative or sculptured surfaces".
  - Solve a constrained layout that maximises minimum x-height subject to hard legal floors (e.g. 1/16 in ingredient text; PDP-area-dependent net-content height) and soft accessibility targets (x-height ≥ 1.4 mm [ec-readability-guideline-2009]; ≥ 14 pt-equivalent for key items [rnib-accessible-design-guide]).
  - When infeasible, automatically choose the Art. 19(2) fallback (leaflet, tag or card plus Annex VII symbol) or the US tear-away tag, and report the accessibility cost.
- **Novelty:** turns qualitative "easily legible" into a measurable, auditable objective. Neither current practice nor regulation does this.

### O2. Material-aware effective-contrast check

- Replace screen WCAG-style ratios with a print-on-substrate model. Use measured or estimated reflectance of ink and substrate in CIELAB, plus gloss/BRDF for metallic, pearlescent or soft-touch finishes.
- Render the label under representative bathroom and retail lighting and viewing angles, then compute the worst-case luminance contrast against the 4.5:1 / 7:1 thresholds [rnib-accessible-design-guide].
- Add a low-vision simulation (blur and contrast-sensitivity loss) and an OCR or screen-reader-app pass, as a proxy for Be My Eyes/Lookout success. Gulati shows glossy labels fail these apps.
- This addresses gap 9 directly.

### O3. Curvature-aware braille and tactile-mark placement

- Map braille cells and tactile glyphs onto curved primaries using geodesic or conformal parameterisation.
- Hard-constrain the arc-length dot pitch (2.4–2.5 mm within a cell, 6 mm between cells, 1.5 mm dot diameter, 0.4–0.5 mm height) [2026-gao-...; microsoft-creating-accessible-packaging].
- Bound local curvature under each cell so the dome-dot shape and perceived height stay within tolerance. This extends Gao's planar "flattening" constraint to non-planar packaging.
- Penalise placement over print, following RNIB's "adjacent, not on top" rule, and keep marks findable relative to grip.

### O4. Process-compensated fabrication

- Build a per-process transfer model (commanded vs achieved dot height and diameter) for FDM, SLA, emboss, UV varnish (layer count) and shrink sleeve (pre-distortion so marks appear correctly after shrink).
- Use published qualitative results as priors [jicc-2025-braille-printing; zolek-2024-fdm-braille; 2021-milos-...; 2016-macromechanism-...] and calibrate with your own metrology (profilometer or 3D scan).
- Pre-compensate geometry so the as-built dots hit 0.4–0.5 mm.
- Add abrasion, water and oil durability tests (gap 8) to close the loop.

### O5. Generative tactile shade code (core novelty for makeup)

- Formulate shade encoding as an optimisation problem:
  - map shade attributes (lightness band, undertone, finish) to tactile primitives (shape class, dot count or position, texture);
  - maximise pairwise tactile discriminability;
  - constraints: minimum symbol size (11 × 13 mm for symbols, or much smaller cap-scale variants to be tested) [rnib-accessible-design-guide] and fabrication limits.
- Seed it with user-proposed semantics (triangle, square and round for dark, medium and light; light-to-dark palette ordering) [gulati-2022-ocad-mrp].
- Provide an **optional braille abbreviation layer** (e.g. "BRN", "PNK") so the system answers ACB's demand that braille accompany any symbol code [acb-resolutions-braille-labeling].
- Evaluate with a dynamic-touch discrimination protocol inspired by [2019-aimonetti-...] with BVI and older participants, reporting identification time and error rate (gaps 3, 5, 6).

### O6. Redundant multimodal information architecture by construction

- For each information item (product type, shade, PAO or expiry, warnings, ingredients), the workflow assigns at least two channels: tactile, large print or high contrast, digital audio.
- This mirrors the EAA "more than one sensory channel" requirement [eaa-annex-i-section-ii] and Azmin's anti-tech-only argument.
- Generate the digital payload (NaviLens or QR plus NFC) from the same structured label data, so audio content stays in sync with the regulatory label in every language [navilens-pantene-case].
- Automatically add a tactile locator (embossed frame, or braille "QR") at a computed location [victorialand-cyrus-packagingeurope; microsoft-creating-accessible-packaging].

### O7. Open, cross-brand tactile vocabulary plus validator

- Publish the geometric spec (dimensions, tolerances, placement rules) of the generated symbol and shade code as an open parametric library.
- This contrasts with trademarked CyR.U.S. and undocumented Herbal Essences and Kao dimensions, and follows the Kao "waive the patent" model [kao-shampoo-notches].
- Include a validator that checks any design against it, plus the ISO 11156/19809 categories as far as they are public.

### O8. Cognitive layer

- Rule-checks for plain language and structure:
  - reading-level scoring of directions;
  - at most two heading levels;
  - icon plus text pairs;
  - unambiguous PAO and expiry formatting with four-digit year and three-letter month, kept distinct from the batch code [ec-readability-guideline-2009; microsoft-creating-accessible-packaging; pac-nz-arthritis-guidelines].
- Sequence cues for multi-product routines (numbered tactile steps). No source in the corpus addresses this.

### O9. Evaluation harness

- Pair each generated design with an automated scorecard:
  - legal compliance per market;
  - minimum x-height;
  - worst-case contrast;
  - braille geometry deviation after fabrication;
  - tactile code distance;
  - channel redundancy count.
- Run a pre-registered user study protocol modelled on JIS S 0022-4 (comparative user evaluation of packaging) [jis-s-0022-4-2007-preview].
- This answers the field's weakest point: claims without quantitative validation.

---

*Prepared from the corpus only. No web sources used. Where a value is marked "card", it comes from an abstract or metadata summary and should be checked against the full text before it is cited in a design spec.*

