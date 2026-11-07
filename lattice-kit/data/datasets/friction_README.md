# friction.csv: friction coefficients for the TPU strap-wrench cap opener

**Contents.** `friction.csv` has 40 rows, one per reported coefficient, from 12 sources. All sources were accessed on 2026-11-07.

**Purpose.** The rows give the friction values needed to size the strap-wrench grip. A TPU liner grips a PP, PE, PET, glass or metal cap, sometimes with lotion or oil on it. Bare fingers on caps give the baseline to beat.

**How each value was read.**
- Every value was read in the source named in its row.
- Values in the Tomlinson et al. 2011 rows were **read off scatter charts** (Fig. 5). Their notes say so.
- Values in the Adams et al. 2013 Table 2 and Table 3 rows are **model-fit parameters**, not direct readings.
- Rows taken from abstracts say "Abstract" in `source_locator`.
- Checker contract: `constraints.friction.json`.

**Local knowledge base.** I searched it first, using `scripts/search.py` with the queries "friction coefficient", "skin friction lotion" and "slippery wet hands cap", then grepped `markdown/**` and `corpus/**`. It contains **no numeric friction coefficients**, so no rows cite a local file. What it has:
- **Qualitative findings only:**
  - The Arthritis Foundation guides ask for a "high coefficient of friction closure grip" (`markdown/01_guidelines_standards/arthritis-foundation-eou-*.md`).
  - Canty, Lewis and Yoxall (2013) report that oily fingers lowered finger-pack friction enough to stop older users opening a peelable pack. Only the abstract is in the knowledge base (`markdown/04_computational_design_prior_work/shu-peel-friction-older.md`).
  - Yoxall (2004) defines μ_shc, the skin-closure friction coefficient, in T = N_A·μ·r but gives no value (`markdown/04_computational_design_prior_work/yoxall-2004-iapri-inclusive-design.md`, "engineering approach" section).
- **The most relevant paper is not readable here.** Lewis, Menardi, Yoxall and Langley (2007), *Finger friction: grip and opening packaging* (Wear 263:1124-1132), is listed as paywalled in `corpus/03_scientific_publications/metadata/2007-lewis-finger-friction-grip-and-opening-packaging.md`. **Getting it through MIT libproxy is the single best next read.**

## Summary by pair and condition

μ = coefficient of friction. The "rows" column gives the `row_id` values.

| Pair | Condition | μ reported | Type | Rows | Comment |
|---|---|---|---|---|---|
| Finger on PP | dry (natural skin) | 0.35–0.40; 0.37 initial | kinetic | F010, F001 | Low load, 0.2–3 N |
| Finger on PP | dry, occluded (sweat builds up) | 1.4 (fit) to 3.6 (steady state) | kinetic | F002, F005 | Rises within about 16 s of contact at 0.2 N |
| Finger on PP | water | 0.28 (fit, wet) to 1.35–2.1 (moist) | kinetic | F006, F011 | Rises with a little water, falls with a lot |
| Finger on HDPE | dry / water | 0.27 / 0.7–1.3 | kinetic | F016, F017 | Load 7–20 N |
| Finger on glass | dry / occluded / wet | 0.23 / 3.1 / 0.50 (fit) | kinetic | F003, F004, F007 | |
| Finger on aluminium / steel | dry | 0.33 / 0.25 | kinetic | F012, F014 | Chart readings |
| Finger on aluminium / steel | water | 0.5–1.9 / 0.55–1.2 | kinetic | F013, F015 | Chart readings |
| Palm on aluminium | dry and moist combined | 0.38 ± 0.13 | not stated | F026 | Pinch grip |
| Finger on polycarbonate (glossy) | dry | 2.22 at 1 N, 0.85 at 20 N | kinetic | F018 | μ falls with load |
| Finger on polycarbonate (glossy) | **paraffin oil** | **0.28** | kinetic | F019 | **The only oil-on-finger value found** |
| Finger pad on contact plate | natural skin | 1.1–2.3 at 0.6 N; 0.8–1.0 at 5 N | static (gross slip) | F008, F009 | |
| Skin (review) | dry / wet | >0.2, typically ~0.5 / typically >1 | not stated | F020, F021 | |
| Forearm skin on probe | dry / water / glycerol / talc | 0.41 / 0.71 / 0.70 / 0.21 (means) | not stated | F022–F025 | Glycerol is a humectant and behaves like water |
| Skin on metals (handbook) | dry | 0.8–1.0 | static | F028 | No method given |
| TPU, FDM-printed 98A, on steel | dry | 0.371 (100% infill) to 1.174 (10% infill) | kinetic | F034 | Ball-on-disc, very high Hertz pressure |
| TPU, foamed FDM 70A, on steel | dry | 0.585–0.729 | kinetic | F035 | |
| TPU on metal (vendor) | dry | 0.3–0.6 | not stated | F036 | |
| TPU 86A on steel | glycerin-water lubricant | 0.021–0.124 | kinetic | F031–F033 | Mirror-smooth TPU, 1 N |
| Wet-grip TPE 53A on not-stated surface | dry / water | 1.256 / 2.463 | kinetic | F037, F038 | Sled test; bonds to PP/PE |
| PP on DLC-coated steel | dry | 0.24–0.33 static; 0.22–0.32 kinetic | both | F039, F040 | Hard, smooth counterface on PP |
| PE on PE; PE on steel with grease | dry; grease | 0.2; 0.2 | static | F029, F030 | Handbook |

**What the data show.**
1. **Skin friction depends on state, not material.** On the same PP, finger friction goes from about 0.3 to above 2 with moisture and occlusion. It falls with normal load: 2.22 at 1 N to 0.85 at 20 N.
2. **Oil drops finger friction to about 0.3** even at the low pressure where μ is highest. The Bobjer abstract says grooved textures restored 25–50% of friction under contamination.
3. **Liquid-lubricated smooth TPU falls to 0.02–0.12**, an order of magnitude below dry. Rougher TPU surfaces raised lubricated μ in Kong (2019), Sect. 5.2.
4. **No row measures TPU or any elastomer against PP.** The closest proxies are TPU on steel (dry 0.37–1.17) and hard steel on PP (0.22–0.33).

## Recommended design values (μ, dimensionless)

These are **judgements from proxy data**, not measurements of the actual pair. Use "low" for the strap-tension and torque safety check, and "typical" for nominal sizing.

| Case | Low (design) | Typical | Basis |
|---|---|---|---|
| **TPU liner on PP cap, dry** | **0.3** | **0.5** | Solid FDM TPU 98A on steel gives 0.37 (F034). The vendor range for TPU on metal is 0.3–0.6 (F036). PP is a low-surface-energy, hydrophobic counterface, and hard surfaces on PP give only 0.22–0.33 (F039, F040), so I did not take credit for the 0.6–1.2 values that softer or sparser TPU reaches on steel. |
| **TPU liner on PP cap, lotion or oil** | **0.05** | **0.15** | Smooth TPU on steel with glycerin-water gives 0.02–0.12 (F031–F033). Grease leaves PE–steel at 0.2 (F030). Expect near-hydrodynamic sliding unless the liner is ribbed or grooved and the strap pressure squeezes the film out. **Design the strap so it still opens the cap at μ = 0.05**, or texture the liner and verify by test. |
| **Bare finger on PP cap, dry** | **0.3** | **0.5** | Natural finger on PP gives 0.35–0.40 (F010) and an initial 0.37 (F001). Dry skin is typically about 0.5 (F020). The finger-on-polycarbonate value at 20 N is 0.85 (F018). Cap-opening grip forces are tens of N, where μ is at the low end. |
| **Bare finger on PP cap, lotion** | **0.2** | **0.3** | Paraffin oil on the finger gives 0.28 at 6 kPa (F019), and μ falls further at higher pressure. Water or glycerol can instead raise friction (F011, F024). Lotion is an oil-in-water emulsion, so treat it as the oil case until measured. The 0.2 low value is a margin below the single measured point. |

**Implication for the opener.** Torque is the sum of μ × normal force × radius over the contact. With lotion, a bare hand drops to about 0.2–0.3. An untextured TPU liner can drop to about 0.05–0.15, so in the lubricated case **the tool's advantage has to come from wrap angle and strap tension (the capstan effect) and from texture, not from μ**. Capstan gain e^(μθ) at θ = 2π is about 1.4 at μ = 0.05 and about 23 at μ = 0.5.

## Biggest gaps

1. **No direct TPU–PP measurement in any condition (dry, lotion, oil).** All TPU rows are against steel. This is the gap that matters most.
2. **No finger–PP or elastomer–PP measurement with lotion or cream.** The only oil value is paraffin oil on polycarbonate (F019). Cosmetic emulsions, silicone serums and dimethicone are absent.
3. **No values for PET, metallised or aluminium caps, or glass jars against TPU.** Finger values exist for glass, aluminium and steel, but only at very low loads.
4. **The load and pressure ranges do not match the task.** Skin data are mostly at 0.2–5 N, while the TPU data are at 1 N under Hertzian MPa pressures. Strap-wrench liner pressures are probably 10–200 kPa, which is unmeasured.
5. **No data for knurled caps, ribbed liners, or the static (breakaway) friction that governs cap breakaway.** Most rows are kinetic.
6. **The packaging-specific source, Lewis et al. 2007 (Wear), was not read.** It is paywalled, and it probably has finger–closure values.

## Bench test that would fill gaps 1–5

- **Specimens.**
  - Printed TPU liner coupons with the production slicer settings: material such as 95A, infill and surface texture (smooth vs ribbed, e.g. 1 mm ribs). Test them flat and also as the actual strap.
  - Counterfaces: flat plaques cut from real caps or moulded from the same grade. Include PP (smooth and knurled), HDPE, PET, metallised PP, anodised aluminium and glass.
- **Conditions:**
  - dry
  - a standard body lotion at a fixed film (about 2 mg/cm², wiped)
  - mineral oil
  - dimethicone serum
  - water
  - soapy water (1% SLS)
- **Method 1, coupon tests.** Sled test to ASTM D1894, or an inclined-plane tilt test for static μ (μs = tan θ). Run at 3 normal pressures spanning about 10–200 kPa, with 5 repeats each. Record static (breakaway) and kinetic μ, and the dwell time before pulling.
- **Method 2, system test.** Mount a filled cap on a torque sensor, using a cheap digital torque gauge or a load cell on a lever arm. Wrap the strap and apply measured tension with a hanging mass or spring scale. Record slip torque. From the capstan relation T_slip = r·T_tension·(e^(μθ) − 1), back-calculate an effective μ for each condition. That is the number the design actually needs.
- **Finger baseline.**
  - With 5–10 participants, including older adults, measure finger-on-cap static μ: dry, after a pea-sized lotion application, and 2 minutes later.
  - Use the tilt-on-hand method (Seo et al. 2009), or have participants press the finger pad on a cap plaque on a force plate and pull until it slips.
- **About 1 day of bench work** fills gaps 1, 2, 4 and 5 for the actual materials.

## Sources (all accessed 2026-11-07)

- Adams et al. 2013, J R Soc Interface: https://pmc.ncbi.nlm.nih.gov/articles/PMC3565724/
- Tomlinson et al. 2011, Tribol Lett (author manuscript): https://eprints.whiterose.ac.uk/42900/2/Lewis_42900.pdf
- Bobjer et al. 1993, Appl Ergon (abstract): https://pubmed.ncbi.nlm.nih.gov/15676914/
- Derler & Gerhardt 2012, Tribol Lett (abstract): https://link.springer.com/article/10.1007/s11249-011-9854-y
- Gupta et al. 1995, Indian J Dermatol (abstract via DOAJ API): https://doaj.org/api/articles/798d0b1080be425594064fde4eb5bd18
- Buchholz et al. 1988, as tabulated on the Armstrong lab page: https://public.websites.umich.edu/~tja/frictionDataMethods.html
- Engineering ToolBox friction table: https://www.engineeringtoolbox.com/friction-coefficients-d_778.html
- Kong 2019, PhD thesis, U. Hamburg: https://ediss.sub.uni-hamburg.de/bitstream/ediss/6059/1/Dissertation.pdf
- Brăileanu et al. 2025, Polymers 17:2716: https://www.mdpi.com/2073-4360/17/19/2716
- Weerg CoF guide: https://www.weerg.com/guides/coefficient-of-friction
- Avient Versaflex XP Wet Grip bulletin: https://www.avient.com/sites/default/files/2022-04/Versaflex%20XP%20Wet%20Grip%20Product%20Bulletin_NEW.pdf
- Kohlhéb et al. 2026, Period Polytech Mech Eng 70(2): https://pp.bme.hu/me/article/view/43942

## Checker result

Run on 2026-11-07:

```
check_table.py --table friction.csv --constraints constraints.friction.json --no-gate
```

- **Validity:** 0 hard constraint violations, and no required cells are missing.
- **Linkage:** 0/40 rows resolve to a file on disk. Every source is a web URL, and the local knowledge base had no numeric values to cite, so the gate would fail on linkage without `--no-gate`. Audit by opening the URL plus `source_locator` instead.
- **Faithfulness:** the checker does not prove faithfulness. "Well-formed" does not mean "correct", so spot-check the chart-read Tomlinson rows (F010–F017) in particular.
