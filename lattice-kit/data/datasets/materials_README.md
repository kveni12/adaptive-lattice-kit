# materials.csv: TPU and PLA filament properties

This file covers 116 rows, one per (product, property). Each value comes from a manufacturer TDS or a retailer page that was opened and read on **2026-11-07**. The PDFs were fetched and their text extracted with `pdftotext`, and the numbers were copied from that text. No value comes from memory. Each row has a `source_url`, a `source_locator` (the TDS version plus the table, row and column), the specimen type, and the uncertainty given in the TDS, which is in `notes`.

## Products covered

| Material | Hardness | Brand / product | Source |
|---|---|---|---|
| TPU | 95A | UltiMaker TPU 95A | TDS v2.01, 15 Sep 2025 (XY / YZ / Z) |
| TPU | 95A | Bambu Lab TPU 95A | TDS V3.0 (XY / Z) |
| TPU | 95A | Bambu Lab TPU 95A HF | TDS V1.0, copy hosted by a reseller (additive-x) |
| TPU | 95A | Polymaker PolyFlex TPU95 | TDS V5.4 |
| TPU | 95A | Prusament TPU 95A | TDS v1.0, 29 May 2025 |
| TPU | 95A | Overture TPU | TDS v5.1, Aug 2024 |
| TPU | 95A | NinjaTek Cheetah | Tech-spec sheet 2016_04, via a MatterHackers link, plus the ninjatek.com spec table |
| TPU | 95A | SUNLU TPU 95A | TDS SL-TE-WI-088 A/1 |
| TPU | 90A | Polymaker PolyFlex TPU90 | TDS V5.4 |
| TPU | 98A | Push Plastic TPU 98A | TDS v1.0 |
| TPU | 95A (moulded reference) | BASF Elastollan 1195 A 10 FC resin | Product information v8, injection-moulded plaques |
| PLA | – | Bambu Lab PLA Basic | TDS V2.0 |
| PLA | – | Prusament PLA | TDS v1.1, 27 Jul 2022 |
| PLA | – | UltiMaker PLA | TDS v2.00, 20 Apr 2022 |
| PLA | – | Polymaker PolyLite PLA | TDS V5.4 |
| PLA | – (moulded reference) | NatureWorks Ingeo 4043D resin | TDS, injection-moulded amorphous bars |

Products that are not in the table:
- **eSUN eTPU-95A:** the TDS PDF returned HTTP 403, and only aggregator sites had numbers.
- **SainSmart:** no TDS could be found.
- **NinjaTek Armadillo:** it is 75D, so it was excluded as asked.
- **PolyMax:** not searched.

## Summary (printed filament only; moulded references are listed separately)

The medians count one value per product. "XY" includes NinjaTek, whose orientation is not stated. Values marked ">" in a TDS are recorded at their lower bound.

| Material | Property | Specimen | n | Median | Range |
|---|---|---|---|---|---|
| TPU 95A | tensile_modulus (MPa) | XY | 5 | **26** | 9.2 – 67 |
| TPU 95A | tensile_modulus (MPa) | Z | 3 | 7.8 | 7.4 – 56 |
| TPU 95A | stress at 100 % strain (MPa) | XY | 3 | **9.7** | 8.9 – 11.1 |
| TPU 95A | tensile_strength_break (MPa) | XY | 7 | **30.1** | 23.7 – 41.4 |
| TPU 95A | tensile_strength_break (MPa) | Z / interlayer | 4 | 15.9 | 6.4 – 23.2 |
| TPU 95A | elongation_break (%) | XY | 8 | **~570** | 332 – >900 |
| TPU 95A | elongation_break (%) | Z | 3 | 480 | 82 – >500 |
| TPU 95A | flexural_modulus (MPa) | XY | 1 | 62.6 | – |
| TPU 95A | Shore A (measured) | – | 6 | 95 | 92 – 96 |
| TPU 95A | density (g/cm3) | – | 8 | **1.22** | 1.18 – 1.25 |
| TPU 95A | price (USD/kg) | – | 5 | **43.41** | 21.39 – 106.05 |
| TPU 90A | strength 30.1 MPa; elongation 592 %; stress at 100 % 7.1 MPa; density 1.21 | XY | 1 | – | – |
| TPU 98A | strength 17.9 MPa; elongation 236 %; flexural modulus 76 MPa; density 1.22 | XY | 1 | – | – |
| PLA | tensile_modulus (MPa) | XY | 4 | **2965** | 2300 – 3427 |
| PLA | tensile_modulus (MPa) | Z | 3 | 3065 | 2160 – 3071 |
| PLA | tensile_strength_yield (MPa) | XY | 2 | 51.8 | 51 – 52.5 |
| PLA | tensile_strength_break / max (MPa) | XY | 3 | **45.5** | 39 – 52.3 |
| PLA | tensile_strength_break (MPa) | Z / interlayer | 4 | **34** | 17 – 40.5 |
| PLA | elongation_break (%) | XY | 3 | 7.8 | 6.3 – 12.2 |
| PLA | elongation_break (%) | Z | 3 | 2.0 | 1.8 – 7.5 |
| PLA | flexural_modulus (MPa) | XY | 4 | 3060 | 2750 – 3231 |
| PLA | density (g/cm3) | – | 4 | **1.24** | 1.17 – 1.24 |
| PLA | price (USD/kg) | – | 3 | **27.90** | 18.60 – 30.69 |

## Recommended design values (0.4 mm nozzle FDM)

### TPU 95A
- **Modulus E for small strains (under about 10 %): 26 MPa.** This is the XY median, and the range is 9–67 MPa. The spread comes mostly from how each TDS defines modulus, not from the material itself:
  - UltiMaker (67), Polymaker (33.6) and NinjaTek (26) report an initial tangent modulus.
  - Bambu reports a "Young's modulus" of about 9–10 MPa, which matches the other brands' *stress at 100 % strain* and is probably a secant value.
  - Run any stiffness calculation at both 10 and 67 MPa to see how sensitive it is.
- **Secant stiffness for large stretch: about 10 MPa at 100 % strain.** Stress at 100 % strain has a median of 9.7 MPa (8.9–11.1). Use this when the strap or liner stretches a lot. TPU is strongly nonlinear, so do not extrapolate the small-strain E.
- **Break strength:** 30 MPa in XY (23.7–41.4). Across layers (Z), it is only about 16 MPa (6.4–23.2).
- **Elongation at break:** above 500 % in XY. Overture lists 332 % and UltiMaker's Z value is 82 %. Treat elongation as unlimited for design purposes, and let stress or permanent set set the limit.
- **Conservative working stress for a printed strap loaded along its length: 5 MPa.** The derivation:
  1. Print the strap flat, with perimeters and infill running along its length, so the load is in-plane (XY/YZ). Start from the *lowest* printed in-plane break strength in the set, 23.7 MPa (UltiMaker XY, mostly infill). UltiMaker's walls-dominated YZ value is 37.9 MPa.
  2. Apply a combined factor of 4. That is 2 for static uncertainty and differences between the TDS bar and a real part (infill voids, stress concentrations at holes or snaps), times 2 for cyclic loading and creep or set in an elastomer. This gives 23.7 / 4 ≈ 5.9 MPa, rounded down to **5 MPa**.
  3. Check the strain at that stress. At 5 MPa the strain is about 20 % on the 26 MPa tangent modulus and about 50 % on the 10 MPa secant at 100 %. If the strap must not visibly stretch, limit stress by strain instead. For a target strain ε, the stress is about E·ε with E between 10 and 26 MPa.
  4. If the load crosses layer lines (for example, a strap printed upright), use the lowest Z value, 6.4 MPa, divided by 4, which gives about **1.5 MPa**.
  - The factors of 2 × 2 are engineering judgement, not source data. Every TDS in this set says its values are "for reference/comparison" and not for design specifications.

### PLA handle
- **E = 2.9 GPa** (2965 MPa XY median; range 2.3–3.4 GPa).
- **Strength:**
  - In-plane, use 39 MPa, which is the lowest XY max-stress value (Bambu); the median is 45.5 MPa.
  - Across layers, use **17 MPa**, which is Prusament's interlayer adhesion; the Z median is 34 MPa.
- **Allowable stress with a factor of 3:** about 13 MPa when bending stress runs along the layers (print the handle lying flat so its bending plane lies in XY). Use about 5.5 MPa if the bending stress opens layer lines.
- **Brittleness:** PLA breaks at 2–12 % strain, so avoid sharp internal corners. Do not rely on snap-fits that need more than about 2 % strain across layers.

### Densities and prices
- **Densities:** TPU 95A 1.22 g/cm3 and PLA 1.24 g/cm3. Polymaker lists PolyLite PLA at 1.17, which is recorded as stated but looks low.
- **Price, median list price per kg:** TPU 95A **$43.41** and PLA **$27.90**.
  - These prices are a snapshot from 2026-11-07.
  - Most come from 3DJake International, which shows USD prices *excluding VAT and delivery*.
  - Prusament TPU and NinjaTek are priced from the makers' own stores.
  - The Polymaker price comes from a 750 g spool and the Prusament TPU price from a 500 g spool, both normalised to 1 kg.
  - No price was captured for UltiMaker, Bambu TPU 95A (non-HF) or Overture; the Overture store was rate-limited.

## Printed and moulded values differ

The moulded references are resins (BASF Elastollan 1195A and NatureWorks Ingeo 4043D). They are not the same polymer as any particular filament, so the ratios below show the direction of the difference, not exact knock-down factors.

| | Moulded | Printed XY median | Printed Z median |
|---|---|---|---|
| TPU 95A break strength | 55 MPa | 30.1 MPa (~55 %) | 15.9 MPa (~29 %) |
| TPU 95A stress at 100 % strain | 10 MPa | 9.7 MPa (~same) | – |
| TPU 95A elongation | 500 % | ~570 % | down to 82 % |
| PLA tensile modulus | 3613 MPa | 2965 MPa (~82 %) | 3065 MPa |
| PLA yield / break | 60 / 53 MPa | 51.8 / 45.5 MPa (~86 %) | 34 MPa (~64 %); interlayer 17 MPa |

In short:
- Stiffness at large strain carries over from moulded to printed TPU.
- Strength does not carry over, especially across layers.
- Do not use resin or moulded datasheets for printed parts.

## Caveats on comparing sources
- **Test standards differ:**
  - ISO 527 and ASTM D638 use dumbbells.
  - ISO 37 and DIN 53504 are rubber standards with different specimens and speeds.
  - UltiMaker cites ASTM D3039.
  - GB/T standards appear alongside ISO in Bambu, Polymaker and Overture sheets.
- **Specimen preparation differs:**
  - Bambu annealed its specimens at 70 °C (TPU) or 55 °C (PLA) for 8–12 h.
  - NinjaTek printed with a 0.75 mm nozzle.
  - UltiMaker's XY specimens are "mostly infill" and its YZ specimens are "mostly walls".
- **Orientation and hardness labels:**
  - Prusament PLA's "Vertical xz" column is higher than its horizontal values, so it is *not* an interlayer result. It is labelled `printed XZ (vertical)`, and interlayer adhesion is recorded as the Z value.
  - Prusament TPU 95A measured 92 Shore A, although it is sold as 95A.
- **Overture's TDS** layout matches Polymaker's older TPU95 v4 sheet, so the two may come from the same manufacturer. Their values were not merged, but they may not be independent data points.
- **Missing values:** the Polymaker TPU95 V5.4 sheet gives no tensile strength (stress at 400 % strain is 25.8 MPa, which is a lower bound), and SUNLU gives no modulus.
- **Added property:** `stress_100pct_elongation` was added to the requested property list because most TPU sheets report it instead of a Young's modulus.

## Validation

`check_table.py --no-gate` (the report is in `validation_materials.json` in this folder):
- **Validity:** 0 hard violations and 0 missing required cells. The gate passes.
- **Linkage:** not run. The contract has no `linkage.file_pattern`, because these are web sources and not files on disk. The checker only confirms that `source_url`, `source_locator` and `accessed` are present and well-formed. It cannot confirm that a value matches its source, so use `--audit N` to sample cells for checking by hand.
