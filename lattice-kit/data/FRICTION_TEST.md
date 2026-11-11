# Friction test: lobe material on real caps

The opener designer needs one number more than any other: the friction coefficient μ between the lobe material and the person's caps. The cam angle comes straight from it (tan α = μ / 1.2):

- **Dry design (22.6°):** locks only if μ is at least 0.42.
- **Lotion design (7.1°):** assumes μ = 0.15.

Neither value has been measured. This test measures μ for PLA and TPU 95A against our caps, dry and with lotion, in about an hour. Results go in `tests/t8_friction.csv`. Then `python3 design_tool/fit_mu.py` turns them into the μ values the designer uses.

## What you need

- **Sled:** `design_tool/out/friction_pad.stl`, printed once in PLA and once in TPU 95A, flat as exported, 0.2 mm layers, 100 % infill.
  - The test face is the 30 × 15 mm side wall. Its perimeter lines run along the sliding direction, as on a cam lobe.
- **Force gauge:** a 0–10 N push/pull gauge, or a luggage scale with 0.01 kg resolution.
- **Weights:** two of them, about 500 g and 1000 g. Water bottles work; weigh them.
- **Other:** string, tape, and the same body lotion as in `TEST_PROTOCOL.md`.
- **Caps:** at least one smooth cap and one ribbed cap. Ideally C01, C03, C06, C09 and C11 from `containers.csv`.

## Setup

1. Lay the container on its side on a table. Tape or clamp the body so it can't roll; the cap must not turn.
2. Lay the sled on its test face across the top of the cap, so the 15 mm contact line runs along the cap axis.
3. Hang the weight from the pocket on top of the sled so it pulls straight down through the contact. Record the weight plus the sled's own mass as the normal load W.
4. Tie the string through the end hole and pull horizontally, perpendicular to the cap axis, at about 5 mm/s. This direction is around the cap, which is how a lobe loads it.

## Measurements

For each combination of cap, material (PLA or TPU), condition and weight (500 g or 1000 g):

1. Pull 3 times and record the peak force F just before the sled starts to slide (static friction).
2. Clean the cap and the sled with a dry cloth between conditions.
3. Use three conditions:
   - **dry:** as is;
   - **lotion:** 0.1 g of lotion spread on the cap;
   - **lotion + wiped:** apply lotion, then one wipe with a tissue. This is a realistic "I wiped my hands" case.

Then **μ = F / W**, where W is the normal load in newtons (mass × 9.81).

Also note, per cap:
- **Ribs:** whether it is ribbed, and whether the sled snagged on the ribs. If it did, μ is measuring interlock rather than friction; write that in `notes`.
- **Marks:** any visible mark on the cap or the sled after the pulls.

## Sheet: `tests/t8_friction.csv`

| column | meaning |
|---|---|
| container_id | C01 … C12 |
| material | PLA or TPU |
| condition | dry, lotion or lotion_wiped |
| load_g | weight + sled, in grams |
| rep | 1–3 |
| peak_N | peak pull before sliding, in N |
| notes | ribs snagging, marks, anything odd |

## How the designer uses it

`fit_mu.py` writes `data/mu_measured.json` with, for each material and condition, the lowest of the per-cap mean μ values. The designer is conservative: it designs for the most slippery cap the person owns. Then:

```bash
python3 design_tool/fit_mu.py                       # writes data/mu_measured.json and two profiles
../../fenicsx-sim/env/bin/python design_tool/opener_designer.py design_tool/profiles/test12_measured_PLA_dry.json --cad
```

**If TPU has much higher μ with lotion than PLA,** the next design step is TPU treads on the lobes. The designer's contact-yield limit is calibrated for PLA, so a TPU tread would need its own FEA.

**Optional cross-check (lock ladder).** Once the μ values are in, print three lobes at the designer's α and at α ± 3° and try them on C06. The lock should switch between those angles where tan α ≈ μ. That would test the whole chain (μ → α → lock) on a real cap.
