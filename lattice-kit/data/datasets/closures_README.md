# closures.csv: screw-closure size vs application and removal torque

Built 2026-11-07 to replace guessed opening torques in the strap-wrench opener project. The focus is the
13–38 mm caps used on cosmetic and personal-care packs.

## What it is

`closures.csv` holds **161 rows, one per reported value**. Every row cites a source and a locator that was
read directly: a table and column, a section, or a line number in the local markdown.

| quantity | rows |
|---|---|
| application_torque | 102 |
| removal_torque | 54 |
| removal_to_application_ratio | 5 |

**Size coverage (rows):**

| Size (mm) | 13 | 15 | 18 | 20 | 22 | 24 | 28 | 30 | 33 | 38 | none (size-independent) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Rows | 5 | 7 | 15 | 15 | 18 | 21 | 20 | 3 | 18 | 28 | 11 |

**Sources:**

| Source | Rows | What it gives |
|---|---|---|
| TricorBraun blog, "Understanding Torque in Closure Applications" (2024-11-12) | 56 | Application and removal torque for 18–38 mm. Four combinations: phenolic/urea or PP/PE cap, on glass or plastic. |
| Berlin Packaging, "Closure Torque Application Specifications" (2019) | 27 | Application torque for 22–38 mm, including the 24-415 and 38-400/415/430/439 finishes. **These values are for dangerous-goods shipping kits** and run high. |
| O.Berk, "How To Make Sure Your Cap Is Tight Enough?" | 21 | SPI/PBI application and removal ranges for 13–38 mm, plus a 40–60 % removal ratio. |
| Vision Packaging, "Closure Torque Chart" | 19 | Application and removal ranges for 13–38 mm, plus a 40–60 % ratio. |
| The Cary Company, "Torque Guide" | 17 | Application ranges for 15–38 mm on plastic and on glass, plus a 40–60 % ratio. eBottles publishes the same table, and MJS Packaging does for most sizes. |
| Plastic Bottle Corporation, "Torque Guidelines for Capping Bottles" (PDF) | 11 | The SPI/PBI table for 13–38 mm, plus a ratio of 40–80 % for *immediate* removal. |
| Reliable Caps, "Torque Values" | 1 | 40–60 % ratio, citing SPI/PBI 20-1982. |
| Berels 2024 MSU thesis | 1 | 38 mm removal torque of 0.79–1.81 N·m. This is the O.Berk range converted to N·m, not an independent measurement. |
| Local knowledge base (`accessible-cosmetic-packaging/markdown/...`) | 8 | See below. |

The 8 local rows are:
- 16 CFR 1700.20: a 28 mm continuous-thread closure resecured at 10 in-lb.
- de la Fuente 2006 thesis: the same 10 in-lb at 28 mm.
- PAC NZ / Arthritis guideline: 1.1 N·m limit from the factory-sealed position.
- Kim & Lee 2022: Korean regulation range 0.70–1.80 N·m, Japanese requirement of about 1 N·m, and the authors' 1 N·m recommendation.
- Nayak & Queiroga 2004: suggested removal torque of 1.3 N·m.
- Wenk 2016: twist-off pouch cap measured at 0.46 ± 0.06 N·m.

The local rows carry the `source_id` and the row id from `analysis/opening_torque_dataset.csv` in `notes`.

## How values were converted

- **in-lb to N·m:** × 0.113, rounded to 3 decimals. `value_original` keeps the number and unit as printed.
- **Units label:** TricorBraun's table header has no unit. Its text says torque is "expressed in inches per pound", so the values are taken as in-lb.
- **Single values:** where the source gives one number, `value_low = value_high`.
- **Mean ± SD:** Wenk is entered as low = mean − SD and high = mean + SD.
- **Ratio rows:** these are dimensionless and use `unit = ratio`, the only exception to the N·m rule. Their `closure_size_mm` is blank because the sources state them for all sizes.
- **closure_type:** supplier charts are labelled `continuous-thread` because that is what the charts describe. Guideline limits and regulations that state no closure style are labelled `other`.

## Gaps and caveats (read before using)

1. **Almost no measured cosmetic closures.** The supplier charts are *recommended capping settings* for generic continuous-thread caps. They are not measurements of retail skincare products. No primary source was found that measured removal torque on actual cosmetic jars, droppers or pumps by diameter.
   - The only measured package value is the Wenk pouch cap, which has no size.
   - There are no rows at all for dropper, pump-lock or child-resistant closures.
2. **The charts are not independent.** The SPI/PBI 20-1982 table is reproduced by Plastic Bottle Corp, O.Berk, Reliable Caps and Vision Packaging. Cary, eBottles and MJS share a second table. The agreement between sources is partly copying.
3. **Supplier removal columns are mostly computed, not measured.** Vision's removal values are exactly 40–60 % of its application values. TricorBraun's are roughly 50 %.
4. **The removal/application ratio depends on timing:**
   - About 24 h after capping: 40–60 % (Cary, O.Berk, Vision).
   - Immediately after capping: 40–80 % (Plastic Bottle Corp).
   - Reliable Caps applies 40–60 % to immediate removal, so the sources do not agree.
5. **Berlin Packaging rows are dangerous-goods kit values,** for example 45 in-lb on 38-430. They are excluded from the planning table.
6. **Excluded on purpose:**
   - Capability rows in `opening_torque_dataset.csv` (what people can apply).
   - Kim 2022's "starting torque" for 30 mm and 40 mm caps. The paper presents them alongside capability results, so it is unclear whether they describe the closure or the person.
   - Yoxall 2004 ROPP values. These were read from a figure and could not be re-verified from the text.
   - A 38 mm application line (1.92–2.93 N·m) that a fetch summary attributed to the Berels thesis but that did not appear in the raw text.
7. **Sources not reached:**
   - phxpkg.com returned a 403 bot-check, which was not bypassed.
   - ASTM D3198 and D2063 are paywalled. Only their scope is known.
   - The Wiley version of Berels returned a 403.
8. **Real packs can need more torque than the charts suggest.** Products dried in the threads, consumers re-tightening, and liner sticking after storage all push the opening torque up. Berels' thesis has a table of mean *closing*-direction torques of about 1.2–1.9 N·m across its cap variants, which looks like the adult group, though the group label was not confirmed. If so, a user can re-close a cap above factory torque.

## Recommended planning removal torque vs cap diameter

This table is derived; it is not a source value. The derivation:

1. **Application range:** taken from the SPI/PBI table (Plastic Bottle Corp and O.Berk rows), the most widely reproduced chart.
2. **Removal torque after about 24 h:**
   - **low** = application low × 0.40
   - **mid** = application midpoint × 0.50
   - **high** = application high × 0.60
3. **Worst-case immediate removal** = application high × 0.80, the upper end of the immediate ratio from Plastic Bottle Corp.

| Cap Ø (mm) | Application, SPI/PBI (N·m) | Planning removal low | mid | high | Worst-case immediate | Range of all removal rows in CSV |
|---|---|---|---|---|---|---|
| 13 | 0.57–1.02 | 0.23 | 0.40 | 0.61 | 0.81 | 0.34–0.57 |
| 15 | 0.57–1.02 | 0.23 | 0.40 | 0.61 | 0.81 | 0.23–0.61 |
| 18 | 0.79–1.13 | 0.32 | 0.48 | 0.68 | 0.90 | 0.32–0.90 |
| 20 | 0.90–1.36 | 0.36 | 0.57 | 0.81 | 1.08 | 0.36–1.02 |
| 22 | 1.02–1.58 | 0.41 | 0.65 | 0.95 | 1.27 | 0.41–1.13 |
| 24 | 1.13–2.03 | 0.45 | 0.79 | 1.22 | 1.63 | 0.45–1.24 |
| 28 | 1.36–2.37 | 0.54 | 0.93 | 1.42 | 1.90 | 0.54–1.42 |
| 33 | 1.70–2.83 | 0.68 | 1.13 | 1.70 | 2.26 | 0.68–1.70 |
| 38 | 1.92–2.94 | 0.77 | 1.21 | 1.76 | 2.35 | 0.77–1.92 |

The last column is the spread of every removal row for that size in `closures.csv`: O.Berk, Vision, TricorBraun's four material combinations and, at 38 mm, Berels. It agrees with the derived low and high columns to within about ±0.2 N·m. A rough linear fit to the mid column is **mid ≈ 0.034 × Ø(mm) − 0.05 N·m**, valid for 13–38 mm.

**Uncertainty.** The low-to-high band is about ±50 % around the mid value, and that band only reflects spread between charts. The values are guideline capping settings, not measured cosmetic packs, so true values for a given product can fall outside the band. The worst-case column is the more honest design load for an opener. Note 8 above lists effects that can push real packs higher still.

**For the opener (a judgement, not a source value):**
- Size the strap wrench to transmit at least the worst-case immediate value for the cap.
- Add a margin of about 1.5× for stuck or over-tightened caps.
- In practice that means about 1.2 N·m at 13–15 mm, about 2.4 N·m at 24 mm, and about 3.5 N·m at 38 mm.

For comparison, the capability data in `opening_torque_dataset.csv` puts the median older woman at about 2.2 N·m wrist-twisting torque.

## Validation

The table was checked with `Skills/validate-table/scripts/check_table.py` against `constraints.closures.json`:
- 0 hard violations, 0 missing required cells, gate PASS.
- A negative test that changed the unit to in-lb was caught.
- `value_low <= value_high` is asserted by the build script, not by the contract.
- The contract has no file-linkage check because most sources are URLs. All 8 local-file rows were confirmed separately to resolve to existing files.
- The report is in `validation_closures.json`.
