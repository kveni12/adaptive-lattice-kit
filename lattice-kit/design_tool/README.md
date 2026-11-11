# Opener designer (`opener_designer.py`)

This is the project's design tool. You give it one person's containers, whether their caps are dry or lotion-coated, and how hard they can push. It returns a camming-ring opener built for exactly those containers: the lobe angle, which lobe sets to make, the lobe count and height, where the spacer posts go, and the lever length. With `--cad` it also writes printable STEP and STL files.

```bash
../../fenicsx-sim/env/bin/python design_tool/opener_designer.py            # the 12 test containers, dry and lotion
../../fenicsx-sim/env/bin/python design_tool/opener_designer.py --cad      # + STEP/STL in design_tool/out/<name>/
../../fenicsx-sim/env/bin/python design_tool/opener_designer.py my_profile.json --cad
```

The profile format is in the docstring. The designer runs in about 2 s, and CAD takes about 30 s.

## How it decides

| Step | Rule | Where the rule comes from |
|---|---|---|
| Camming angle | tan α = μ / 1.2 | FEA: the tangential-to-normal force ratio at the contact equals tan α, so the lobe locks while tan α ≤ μ |
| Lobe sets | Split the caps into the fewest bands, each needing at most a 130° lobe swing | Log-spiral geometry (`cam_geom`) |
| Lobes and height | Each lobe pushes N = T / (n R tan α); the height needed is N × 1.1 divided by the contact-yield force per mm; then try 3, 4, then 5 lobes | Contact FEA at α = 8°, 13.75° and 22.6°, interpolated over cap radius and angle |
| Plates | One shared pair of plates; each lobe set is a swappable trio on the same pins | Design choice |
| Posts | Search radius and angle for the spot that clears every lobe set on every cap | Swept lobe polygons |
| Lever | L = largest design torque / push limit | Push limit: 22.2 N palm guide by default |

## First results: the 12 test containers

**Dry (μ 0.5):** one ring covers all 11 containers.

- **Angle and lobes:** α = 22.6°, 4 lobes, 8 mm tall, swinging 72°. One lobe set covers 14.5–35.5 mm caps.
- **Push and lever:** 7.5–21.7 N at a post 80 mm out.
- **CAD:** written to `out/test12_dry/`.

### FEA check of the dry design (`sim/twist_grip/cam_fea_design.py`)

The first version of the design (3 lobes, 7.5 mm) was run in the contact FEA.

| Run | Theory | FEA | T/N at the design torque | Contact first yields at |
|---|---|---|---|---|
| μ 0.5, 15 mm cap | lock | lock | 0.417 | 0.49 N·m (0.82 × design) |
| μ 0.5, 25 mm cap | lock | lock | 0.416 | 1.06 N·m (0.86 × design) |
| μ 0.5, 35 mm cap | lock | lock | 0.415 | 1.61 N·m (0.92 × design) |
| μ 0.45, 25 mm cap | lock | lock (93 % of friction used) | 0.416 | 1.08 N·m |
| μ 0.40, 25 mm cap | slip | slip | 0.400 (= μ) | not reached |

- **The lock rule held exactly,** including right at the friction limit: μ 0.45 locks and μ 0.40 slips, with tan α = 0.417.
- **The size rule was wrong.** The first version yielded at the contact before reaching the design torque.
  - The cause: the contact limit had been calibrated only on 13.75° lobes. Steeper lobes concentrate the contact and yield at about 20 % less force per mm (at 25 mm: 13.7, 11.4 and 9.0 N/mm for 8°, 13.75° and 22.6°).
  - The fix: the designer now interpolates the limit over angle and adds a 1.1 factor for the contact-model sensitivity.
  - The new result: 4 lobes, 8 mm tall. The model is plane stress, so force scales exactly with lobe height and count. That puts the first yield at about 1.17×, 1.22× and 1.31× the design torque on 15, 25 and 35 mm caps, without rerunning the FEA.

**Lotion (μ 0.15):** α = 7.1°, so the lobes must push much harder on the cap for the same torque.

| Caps | Result |
|---|---|
| 15–24 mm (C01–C06) | not served: they need 19–21 mm of lobe height before the PLA contact yields, and the caps are 10–22 mm tall |
| 28–30 mm (C07–C09) and 35 mm (C11) | served (5 lobes, 12.5 mm tall) |
| 32 mm (C10) | not served: needs 12.2 mm of lobe on a 12 mm tall cap |

So with plain PLA lobes, lotion is limited by contact strength, not geometry. To serve lotion, the lobe face needs a higher-friction material (for example a TPU tread), which raises μ and therefore the allowed angle α. That friction value must be measured.

## Caveats

- **μ is the most important input, and it is assumed.** 0.5 dry and 0.15 lotion come from the proposal and the datasets, not from measurements on real caps.
  - The dry design's 22.6° locks only if the real μ is at least 0.42. That makes measuring μ on actual caps the first job.
- **Contact-limit angle range:** the contact limit is FEA-calibrated between 8° and 22.6°. Designs outside that range are extrapolated.
- **Not modelled:** printed flexure hinges, and fitting the ring onto short caps.

## Friction input

Measure μ with `../data/FRICTION_TEST.md`. Then `python3 design_tool/fit_mu.py` writes `data/mu_measured.json` and one designer profile per material and condition into `design_tool/profiles/`. A profile's `"mu"` replaces the assumed value.

The test sled is `out/friction_pad.stl`, built by `friction_pad.py`.
