# Claims check: Adaptive Lattice Kit proposal

Proposal: `proposal/Adaptive_Lattice_Kit_Proposal.pdf` (one page). Checked against the local corpus (`markdown/`, `analysis/`) with `scripts/search.py` and grep. Web checks (2026-11-03) were used only for the patent, Reprise and filament prices. They are marked **[web]**.

Verdicts: **Supported** / **Partly supported** / **Not supported** / **No source found**. A claim is only marked Supported where the passage was found.

Paths are relative to the project root. Giordani page numbers are the dissertation's printed page numbers.

---

## 1. "In clinical trials, 42.85% of older women could not open at least one of three standard skincare jars" [1]

**Verdict: Not supported as worded.** The number is real, but it is misdescribed in three ways.

- **What 42.85% means.** It is 6 of the 14 women who were given *package 01*. It is not 42.85% of all participants, and it is not "at least one of three".
  - Each woman tested only one package (14 / 8 / 11 women across packages 01 / 02 / 03; N = 33).
  - Packages 02 and 03 were opened by 100% of the women who tried them.
  - Across the whole sample, 6/33 = 18.2% could not open the package they were given.
- **Not a clinical trial.** It was a lab usability test run to CEN/TS 15945:2011 inside a design MSc dissertation. It was not a clinical trial.
- **Not "standard" jars.** The author chose the three jars to span low, medium and high opening complexity. The jars are large: 90–115 mm across, 140–550 g. They are not small cosmetic caps.

Evidence (`markdown/04_computational_design_prior_work/giordani-udesc-cosmetic-older-women.md`):

- §4.4 Teste de usabilidade, p. 69 (translated): "For packages 02 and 03, 100% of participants were able to open. For package 01, 42.85% of participants (six) were not able to open it."
- §3.2.1 Materiais, p. 59 (translated): "the three packages will be distributed among participants so that each volunteer uses only one product."
- §1.8, p. 21 (translated): "The usability test … was carried out according to CEN/TS 15945:2011."
- §5.2.1, p. 90 (translated): "42.85% of the older women who used it could not open it, the only one of the three packages that could not be opened."

**Suggested wording:** "In a usability test following CEN/TS 15945, 6 of 14 independent older women (42.85%) could not open the hardest of three skincare jars, while all women opened the other two [1]."

---

## 2. "Current accessibility guidelines stipulate human-factor thresholds below 11.1 N of force" [5]

**Verdict: Not supported.**

- **11.1 N appears nowhere in the corpus.** 11.1 N equals 2.5 lb, and no "2.5 lb" force limit appears either. In the AF guides, "2.5 in" is a grip-span figure, not a force.
- **The AF/Target guides give these limits instead:**
  - < 3.0 lb (13.3 N) for a single finger or a two-finger pinch.
  - < 5.0 lb (22.2 N) for several fingers or a palm press.
  - No numeric torque limit at all, only "limit the torque".
- **The comparison uses the wrong limit.** The proposal's 10 N wing push is an open-hand or palm action, so the relevant AF limit is 22.2 N, not 11.1 N.

Evidence:

- `markdown/01_guidelines_standards/arthritis-foundation-eou-bottles-bases.md`, "High-level considerations: issues and recommendations", pp. 6–7: "Consider requiring less than 3.0 pounds of linear force for design elements meant to be operated with a single finger … less than 5.0 pounds … by multiple fingers or a palm press."
- `analysis/A_biomechanics_openability.md`, §3d AF table: "Closure torque | **no numeric value given**, only 'limit the torque'."

**Suggested wording:** "The Arthritis Foundation/Target Ease of Use guides recommend < 13.3 N (3 lb) for one-finger or pinch actions and < 22.2 N (5 lb) for multi-finger or palm actions [5]."

Apply the same correction in §4 ("well below the 11.1 N disability threshold") and §6 ("strictly < 11.1 N").

---

## 3. "opening typical cosmetic seals requires normal pinch forces exceeding 50–75 N" (no citation)

**Verdict: No source found.** The figure comes only from the proposal's own formula.

- **Where the numbers come from.** F = τ/(μr) with μ = 0.5 and r = 8 mm gives 75 N at τ = 0.30 N·m and 50 N at τ = 0.20 N·m. Every input is assumed.
- **No measured cosmetic data exist.** No corpus source measures the pinch force or torque needed to open any cosmetic cap.
- **Nearest measured data, for context only:**
  - Older adults applied about 86 N of grip "squeeze" on full-size *jar* lids (Carse 2011).
  - The female 5th-percentile index-finger pinch strength is 24.5 N (Nayak & Queiroga data).
  - Together these support the qualitative point that pinch demand on small caps can exceed weak-hand capability. They do not support the specific 50–75 N figure.

Evidence:

- `analysis/A_biomechanics_openability.md`, §5 gap 1: "There are no measured values for any of these cosmetic actions."
- `markdown/04_computational_design_prior_work/strathprints-jar-opening-device.md`, Abstract: "older adults used lower squeeze forces (86.1N vs. 95.4 N) … on the jar lid."
- `analysis/A_biomechanics_openability.md`, §3b: "Finger pinch, index (Pinch II) … female **P5 24.53 N**."

**Suggested wording:** "Under our assumed cap model (τ = 0.2–0.3 N·m, μ = 0.5, r = 8 mm), F = τ/(μr) implies 50–75 N of pinch force, well above the 5th-percentile older-female index pinch of about 25 N."

Label this explicitly as an estimate, not a measured fact.

---

## 4. Typical small-cap opening torque of 0.30 N·m (implicit assumption)

**Verdict: No source found** for cosmetic caps. The value is plausible but unsourced.

The nearest measured closure torques in the corpus are:

| Closure | Torque | Source |
|---|---|---|
| Pouch twist-off cap | 0.46 ± 0.06 N·m (still rated hard because the cap was small) | Wenk 2016 |
| 40 mm cap | 0.58 N·m | Kim 2022 |
| 30 mm cap | 1.54 N·m | Kim 2022 |
| Arthritis Australia factory-seal guidance | 1.1 N·m "often exceeds" weak users' capability | Arthritis Australia |

`analysis/NOVELTY.md` (a secondary analysis, not a primary source) cites an industry QC spec of 0.55–0.65 N·m for nail-polish caps. On this evidence 0.30 N·m is, if anything, low.

Evidence:

- `analysis/opening_torque_dataset.csv`, row `wenk-pouch`: "0.46 … Low torque yet rated difficult because the cap was small."
- `analysis/A_biomechanics_openability.md`, §5: "There are no measured values for any of these cosmetic actions."

**Suggested wording:** "We assume τ = 0.30 N·m. No cosmetic opening torques have been published. Comparable small closures measure about 0.46–0.6 N·m (Wenk 2016; Kim 2022), so we will measure our 12 containers directly."

---

## 5. Kitchen openers "engineered for jar lids (D > 45 mm)", "bulky, heavy (> 180 g)"

The proposal says "> 180 g", not "> 100 g".

**Verdict: No source found.** No corpus source gives jar-opener diameter ranges or weights.

- Nilmanee 2023 (`markdown/03_scientific_publications/2023-nilmanee-developing-prototypes-of-the-assistant-opener-of.md`) describes a four-function opener but gives no dimensions or mass.
- `analysis/NOVELTY.md` says only that universal jar openers are "bulky and two-handed", and it is not a primary source.

**Suggested wording:** Cite a product datasheet or measure 2–3 commercial openers yourselves. Until then, write "typically sized for food-jar lids" without numbers.

---

## 6. Passive silicone grippers, "US Pat. 11,517,101" [3]: no lever advantage; user torque 0.2–0.6 N·m

**Verdict: Partly supported.**

- **The patent exists**, but it is not a silicone container gripper.
  - **[web]** US 11,517,101 B2 is "Adaptive assisted grip apparatus" by Jenna Key, assigned to Dropsy Redhead Designs LLC, filed 16 Jan 2020 and granted 6 Dec 2022.
  - Claim 1 covers a resilient, compressible ("spongy, rubbery") holder that grips a lipstick, pencil or brush, plus a wrist strap.
  - It does not mention silicone, containers, caps or torque.
- **"No lever advantage" is fair.** The patent is a holding aid, not an opening aid.
- **The 0.2–0.6 N·m user torque has no source.**
- **"Fail entirely under oily contact" has no source.** It is only loosely related to Canty, Lewis and Yoxall's finding that oily fingers lower friction on peel lids (`shu-peel-friction-older`).

Evidence:

- `analysis/NOVELTY.md`, row "One grip fits many product sizes": "a compressible holder whose opening expands to fit lipstick, mascara and brushes, plus a wrist strap."
- Same file: "Size-adaptive *opening* (transmitting torque) was not found."

**Suggested wording:** "Passive size-adaptive holders (e.g., US 11,517,101, a compressible makeup-tool grip with wrist strap [3]) aid holding but transmit no lever advantage for opening."

Delete the 0.2–0.6 N·m range or give it a source.

---

## 7. Reprise [4]: bespoke 3D-printed adaptations from 3D scans; "> $15–$30 cumulative overhead"

**Verdict: Partly supported.**

- **Supported:** Reprise is a UIST 2016 tool that generates custom 3D-printable adaptations, one per object. It does no force or torque analysis.
- **[web] Bibliographic details:**
  - Pages 29–39 are correct.
  - Full title: "Reprise: A Design Tool for Specifying, Generating, and Customizing 3D Printable Adaptations on Everyday Objects".
  - Authors: X. A. Chen, J. Kim, J. Mankoff, T. Grossman, S. Coros, S. E. Hudson.
  - DOI: 10.1145/2984511.2984512.
- **Not verified: "from 3D scans".** The project page says only that users work "on a 3D model of the object". The full text was not available to check.
- **No source found: "$15–30".**

Evidence:

- `analysis/NOVELTY.md`, row "Computational generation…": "Reprise makes one custom piece per object and does no force or torque analysis."
- **[web]** https://make4all.org/portfolio/reprise/

**Suggested wording:** "Reprise [4] generates a custom printable adaptation for each object from its 3D model, so every container needs its own design and print cycle."

Remove the dollar figure or derive it.

---

## 8. Olay Easy Open Lid / Aptar [2]: "siloed within specific brands", "tied permanently to single SKUs; brand lock-in"

**Verdict: Partly supported.**

- **Supported:** the Olay Easy Open Lid exists, has a winged cap and raised lid, and is limited to four Olay Regenerist moisturisers.
- **Contradicted:** Olay deliberately did not patent the lid and published the specs for other brands. "Permanent brand lock-in" is too strong.
- **Wrong reference:** [2] is an Aptar white paper. It does not mention Olay, and its title is not "Inclusive Packaging & Dispensing Standards". Olay needs its own citation.
- **No source found:** that consumers are "forced to abandon preferred formulations". The nearest finding is that 9.1% of Giordani's participants said they would abandon a hard-to-open product (p. 73).

Evidence:

- `markdown/05_use_cases_industry/olay-easy-open-lid-beautypackaging.md`: "we've chosen not to patent this lid, and rather share the design widely with the beauty community."
- Same file: lid "incorporated into … Regenerist Micro-Sculpting Cream, Vitamin C + Peptide 24 … Retinol 24 … Collagen Peptide 24."
- `markdown/05_use_cases_industry/aptar-inclusive-whitepaper-2024.md`, title page: "From Field Work to Prototype: A Comprehensive Guide to Aptar's Inclusive Product Design Process."

**Suggested wording:** "Accessible primary packs exist but ship on few SKUs (e.g., Olay's Easy Open Lid, offered on four moisturisers although its specs were openly shared) [Olay 2021; 2]."

---

## 9. "Existing assistive openers retail between $12.00 and $45.00"

**Verdict: No source found.** No retail price for any opener appears in the corpus.

The derived "80–92% cost reduction" also does not follow from the proposal's own numbers. $3.28 against $12–45 gives a 73–93% reduction.

**Suggested wording:** Cite 3–5 named products with prices and access dates, or drop the range. Restate the reduction as "≈73–93%".

---

## 10. Material costs: TPU $22/kg, PLA $16/kg

**Verdict: Partly supported. [web]** These prices are reasonable as budget retail prices.

- **PLA:** typically $15–22/kg (eSun PLA $14.99–21.99).
- **TPU 95A:** about $22/kg is the low end. Budget brands run about £33–40/kg and premium brands (Raise3D) about £73–99/kg. A university print service charges $0.08/g for TPU against $0.06/g for PLA.

**Internal arithmetic error in the proposal.** 40 g × $22/kg + 25 g × $16/kg = $0.88 + $0.40 = **$1.28 for all 65 g**, which is the whole kit's material. The proposal calls $1.28 the cost "per sleeve" and $3.28 the cost of the "complete 3-piece kit"; those two figures are inconsistent.

**Suggested wording:** "Raw material ≈ $1.3 per kit at budget filament prices (TPU ≈ $22–40/kg, PLA ≈ $16/kg)."

---

## Reference fixes

1. **[1]** The author is **Bianca Marina Giordani**, not "D. Giordani".
   - Title (Portuguese): *Fatores Humanos e Embalagens: Relação entre características físicas que se alteram com o envelhecimento e a abertura de produtos cosméticos.*
   - MSc (Design) dissertation, UDESC, Florianópolis, 2019; advisor M. J. Cinelli.
   - "Inclusive Design in Cosmetic Packaging" is not the real title. Year and university are correct.
2. **[2]** The real title is "From Field Work to Prototype: A Comprehensive Guide to Aptar's Inclusive Product Design Process", Aptar Beauty white paper, July 2024. Add a separate Olay Easy Open Lid citation (Beauty Packaging, 4 Nov 2021, or Packaging Insights, 2021).
3. **[3]** **[web]** Should read: J. Key (Dropsy Redhead Designs LLC), "Adaptive assisted grip apparatus," US 11,517,101 B2, 6 Dec 2022.
   - The given title "Ergonomic grip adapter for cosmetic containers" and the initial "B." are wrong.
   - The patent is a makeup-tool holder, not a container gripper.
4. **[4]** Use the full title "Reprise: A Design Tool for Specifying, Generating, and Customizing 3D Printable Adaptations on Everyday Objects."
   - Authors: X. A. Chen, J. Kim, J. Mankoff, T. Grossman, S. Coros, S. E. Hudson, *Proc. UIST '16*, pp. 29–39, doi:10.1145/2984511.2984512.
   - Pages and year are correct.
5. **[5]** Should read: Arthritis Foundation, Target & IDARI, *Ease of Use Design Guide: Bottles and Bases* and *… Components*, 2024.
   - Cite the specific guide.
   - Use its actual limits: 13.3 N for pinch, 22.2 N for palm or multi-finger, and no numeric torque limit.
