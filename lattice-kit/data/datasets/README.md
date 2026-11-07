# Datasets (built 2026-11-07)

Each dataset has a CSV with a source and locator on every row, a `constraints.*.json` contract, a
`build_*.py` that regenerates it, and a gate run of
`Skills/validate-table/scripts/check_table.py` (0 hard violations on all four). Details and gaps
are in each `*_README.md`.

| Dataset | Rows | What it gives the design | Biggest gap |
|---|---|---|---|
| **D1 `closures.csv`** | 161 | Application and removal torque by cap size, 13–38 mm. The planning removal torque (mid) is 0.40 N·m at 15 mm and 1.16 N·m at 35 mm | Supplier capping guides for generic screw caps; no measured cosmetic packs, droppers or pump-locks |
| **D2 `materials.csv`** | 116 | 8 TPU 95A and 4 PLA data sheets. TPU: E 26 MPa, in-plane break 30 MPa, **strap working stress 5 MPa**, $43/kg. PLA: E 2.9 GPa, $28/kg | Data sheets disagree on what "modulus" means for TPU; price is a single-day snapshot |
| **D3 `friction.csv`** | 40 | Finger on PP dry about 0.35–0.5. TPU on steel 0.37–1.17 dry, 0.02–0.12 lubricated. **Design μ for TPU on PP: dry 0.5 (low 0.3), lotion 0.15 (low 0.05)** | No TPU-on-PP or lotion measurement anywhere; every lotion value is a proxy |
| **D4 `capability.csv`** | 141 | Opening torque people can produce. Silva PET study (180 people, by age, sex and bottle model) plus literature. The weakest 5% of women 56+ manage 0.61–0.85 N·m | PET bottles, not cosmetic caps; only one study with individual-level data |

**Where they feed in:**
- D1 sets `torque_est_nm` and `torque_est_high_nm` in `../containers.csv`.
- D2 sets `SIGMA_ALLOW` in `sim/clamp_calcs.py` and the prices in `sim/fabrication.py`.
- D3 sets `MU` in `sim/clamp_calcs.py`.
- D4 is the human side of the openability comparison.

Bench tests T1 (cap torques) and T3 (μ with lotion) in `../TEST_PROTOCOL.md` replace the weakest of these with measured values.
