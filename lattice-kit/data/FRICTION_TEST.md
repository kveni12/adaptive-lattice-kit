# Friction test: lobe material on real caps

The opener designer needs one number more than any other: the friction coefficient μ between the lobe material and the person's caps. The cam angle comes straight from it (tan α = μ / 1.2):

- **Dry design (22.6°):** locks only if μ is at least 0.42.
- **Lotion design (7.1°):** assumes μ = 0.15.

Neither value has been measured. This test measures μ for PLA and TPU 95A against our caps, dry and with lotion, in about an hour. Results go in `tests/t8_friction.csv`. Then `python3 design_tool/fit_mu.py` turns them into the μ values the designer uses.

## Quick version: phone tilt test (10 minutes)

If you have no force gauge, this answers the one question that decides the lotion ring: is lotion friction between
printed PLA and the cap plastic at least **0.13**? (The lock rule says 0.125; the contact FEA of the
built ring needs a force ratio of 0.127–0.129, so 0.13 is the safe cutoff.) It measures static friction, which is what the lock needs.

**You need:** the PLA sled (`design_tool/out/friction_pad.stl`) or any small flat PLA print, a flat piece of the
caps' plastic (the flat top of a cap, or a polypropylene lid; most caps are PP), a stiff board or book to tilt,
a phone with a level or inclinometer app, and the lotion.

1. Tape the plastic piece flat to the board. Put the phone on the board next to it and zero the app with the
   board flat.
2. Spread a thin layer of lotion (about 0.1 g) on the plastic. Lay the PLA piece on it, test face down, with its
   print lines running across the slope, as on a lobe.
3. Lift one end of the board slowly, about 1° per second, and stop the moment the piece starts to slide. Read
   the angle θ.
4. Put the piece back and repeat 5 times. Then wipe the plastic once with a tissue (the "I wiped my hands"
   case) and do 5 more. If you like, do 5 dry ones too.
5. Write each angle in `tests/t8b_tilt.csv`. Then μ = tan θ.

**How to read it** (`fit_mu.py` prints the same verdict):

| slides at | μ | what it means for the lotion ring |
|---|---|---|
| below 7.4° | < 0.13 | the lobes would slip: the ring does not work with lotion |
| 7.4° to 8.5° | 0.13–0.15 | it locks, with less margin than designed; rerun the designer with the measured μ |
| above 8.5° | ≥ 0.15 | the design assumption holds |

Use the **smallest** of the 5 angles, not the mean: the ring has to lock on the slipperiest try. The tilt test
uses a flat surface, so it says nothing about ribs; the full test below uses real caps.

## Full test with a force gauge

### What you need

- **Sled:** `design_tool/out/friction_pad.stl`, printed once in PLA and once in TPU 95A, flat as exported, 0.2 mm layers, 100 % infill.
  - The test face is the 30 × 15 mm side wall. Its perimeter lines run along the sliding direction, as on a cam lobe.
- **Force gauge:** a 0–10 N push/pull gauge, or a luggage scale with 0.01 kg resolution.
- **Weights:** two of them, about 500 g and 1000 g. Water bottles work; weigh them.
- **Other:** string, tape, and the same body lotion as in `TEST_PROTOCOL.md`.
- **Caps:** at least one smooth cap and one ribbed cap. Ideally C01, C03, C06, C09 and C11 from `containers.csv`.

### Setup

1. Lay the container on its side on a table. Tape or clamp the body so it can't roll; the cap must not turn.
2. Lay the sled on its test face across the top of the cap, so the 15 mm contact line runs along the cap axis.
3. Hang the weight from the pocket on top of the sled so it pulls straight down through the contact. Record the weight plus the sled's own mass as the normal load W.
4. Tie the string through the end hole and pull horizontally, perpendicular to the cap axis, at about 5 mm/s. This direction is around the cap, which is how a lobe loads it.

### Measurements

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

## Sheets

`tests/t8_friction.csv` (force gauge):

| column | meaning |
|---|---|
| container_id | C01 … C12 |
| material | PLA or TPU |
| condition | dry, lotion or lotion_wiped |
| load_g | weight + sled, in grams |
| rep | 1–3 |
| peak_N | peak pull before sliding, in N |
| notes | ribs snagging, marks, anything odd |

`tests/t8b_tilt.csv` (tilt test):

| column | meaning |
|---|---|
| surface | what the PLA slid on: a cap id (C01 … C12) or e.g. PP_lid |
| material | PLA or TPU |
| condition | dry, lotion or lotion_wiped |
| rep | 1–5 |
| angle_deg | board angle when the piece started to slide |
| notes | anything odd |

## How the designer uses it

`fit_mu.py` reads both sheets and writes `data/mu_measured.json` with, for each material and condition, the lowest of the per-cap mean μ values (for tilt rows, the lowest single angle on each surface). The designer is conservative: it designs for the most slippery cap the person owns. Then:

```bash
python3 design_tool/fit_mu.py                       # writes data/mu_measured.json and two profiles
../../fenicsx-sim/env/bin/python design_tool/opener_designer.py design_tool/profiles/test12_measured_PLA_dry.json --cad
```

**If TPU has much higher μ with lotion than PLA,** the next design step is TPU treads on the lobes. The designer's contact-yield limit is calibrated for PLA, so a TPU tread would need its own FEA.

**Optional cross-check (lock ladder).** Once the μ values are in, print three lobes at the designer's α and at α ± 3° and try them on C06. The lock should switch between those angles where tan α ≈ μ. That would test the whole chain (μ → α → lock) on a real cap.
