# Plan v2: finish the Adaptive Lattice Kit from what already exists (2026-11-07)

## Where we are
| Done | Where |
|---|---|
| Literature knowledge base (~740 items, search, analyses A–D) | `corpus/`, `markdown/`, `catalog/`, `analysis/` |
| Claims check of the proposal | `lattice-kit/data/claims_check.md` |
| Container survey (planning values) + hand calcs | `lattice-kit/data/containers.csv`, `sim/hand_calcs.py` |
| TPU parameters (provisional) | `sim/fit_tpu.py`, `data/tpu_params.json` |
| Tier-1 lattice FEA (60-case sweep, converged) | `sim/unitcell_sweep.py`, `figures/unitcell_tradeoff.png` |
| Decision: self-tightening strap clamp over a rhombic liner | `FINDINGS.md` |
| CAD: liner, strap, 70 mm handle, stabilizer, pump topper | `cad/`, `figures/cad_*.png` |
| Capstan sizing of the clamp (all 12 containers pass on paper) | `sim/clamp_calcs.py` |

**Weak spots:** the cap torques are guesses, the friction and material values are single numbers with no sources, nothing has been simulated with contact, there's no print-time or cost figure, and there's no test plan.

## Steps
1. **Datasets** (`lattice-kit/data/datasets/`). Each one is a CSV with a source and locator on every row, a constraints file, and a gate run of `Skills/validate-table/scripts/check_table.py`:
   - **D1 closures:** cap/neck-finish size against application and removal torque (industry torque guides, cosmetic closures). This replaces the guessed torques.
   - **D2 materials:** TPU 95A and PLA filament datasheets (modulus, strength, elongation, density, price per kg).
   - **D3 friction:** μ for skin, TPU, PP, PE and glass pairs, dry and with lotion or oil.
   - **D4 capability:** human opening-torque ability, merged from the existing literature table and the Silva PET data (3,600 trials).
2. **Refresh the inputs:** set the planning torques in `containers.csv` from D1, take μ and the strap limits from D2/D3, and rerun `hand_calcs` and `clamp_calcs`.
3. **Phase 7, clamp slip FEA:** a 2D top-view model of strap + liner + rigid cap with penalty contact and regularized Coulomb friction. Ramp the handle until slip at 15 and 35 mm caps, dry and with lotion, and compare against the capstan calc.
4. **Phase 9, fabrication:** estimate print time from the part volumes and toolpath rates (no slicer is installed, so slice later to confirm). Write a BOM with cost per part from D2, checked against < $5 and < 3.5 h.
5. **Phase 10, testing:** a test protocol, blank data sheets and `sim/analyze_tests.py` (run on synthetic data so it's ready when you measure). The first test is which jaw the handle pivots on.
6. **Show it:** one page with the design, renders, datasets, results and open risks, published as a private artifact.
7. Commit and push.
8. **ANM inverse liner** (class method, done 2026-11-07): solve for the liner's printed rest shape so that it lands on a 15 mm cap under the strap load (`lattice-kit/sim/anm_liner/`). Result: print a 14.4 mm bore with 0.95 mm target struts (rerun done; thinnest strut 0.83 mm). The 20 mm cap check is done (still grips, 1.9× friction margin). Still to do: rebuild the shape in CadQuery as a STEP file.

## Later (needs you)
Measure the 12 containers, tensile-test TPU dogbones, print the kit, and run the protocol. The scripts recompute everything when the blank columns are filled in.
