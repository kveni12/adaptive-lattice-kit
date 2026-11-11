# Twist-grip camming ring: screens and contact FEA

This folder tests one idea for opening cosmetic screw caps: a **camming ring**. A rigid ring of radius
32 mm carries three PLA cam lobes, each on its own pin. Each lobe's working edge is a log spiral, as on
a climbing cam. Turn the ring and the lobes wedge against the cap. If the wedge angle α is small enough
(tan α ≤ μ), the grip should grow as you turn harder, and the ring should never slip.

| File | What it is |
|---|---|
| `linkage_screen.py`, `.csv` | Straight-spoke version, rigid-link screen (lock window per cap size) |
| `cam_screen.py`, `.csv` | Log-spiral geometry screen: contact distance D(R), lobe rotation, ring size |
| `cam_geom.py` | Lobe shape (spiral, band, webs, windows, rounded corners) and how it sits on a cap |
| `cam_fea.py` | The 2D contact FEA (DOLFINx 0.9 + gmsh) |
| `cam_fea_results.json` | Summary per case, plus the mesh, penalty, 3-lobe and spring checks |
| `cam_fea_history.csv` | Every load step of every run |
| `../../figures/cam_ring_geometry.png` | The ring on 15, 25 and 35 mm caps |
| `../../figures/cam_ring_fea.png` | Torque against twist, T/N, friction use, stress plot |

Run from this folder (about 40 min):
`../../../../fenicsx-sim/env/bin/python cam_fea.py`

## The theory being tested

A lobe on a frictionless pin, touching the cap at one spot, has only two forces on it: the pin force
and the contact force. Two forces can balance only if they lie on one line, so the contact force points
along the line from the pivot to the contact. The log spiral makes that line sit at the same angle α
to the cap's radial direction for every cap size. So at the contact, tangential / normal = tan α.

- **tan α ≤ μ:** friction can supply the tangential force, so the contact sticks. Turning the ring
  further squeezes the lobe harder. That is **lock**.
- **tan α > μ:** friction can't supply it, so the contact slides. No grip builds. That is **slip**.

With α = 13.75°, tan α = 0.245, so the ring should lock dry (μ 0.5) and slip with lotion (μ 0.15).

## Method, in plain words

- **2D top view, plane stress, 15 mm thick.** The cap is a rigid, smooth circle.
- **Three lobes, n = 3.**
  - Three contacts at 120° centre any cap and put no net side load on it.
  - Each lobe swings through 121° across the cap range. With 3 lobes there is room for that: the
    closest gap between lobes is 9 mm, on the 15 mm cap. With 4 lobes it would be 4.6 mm.
  - Torque scales with n. Four lobes would carry about 33% more torque before yield, at the cost of
    less room.
- **Lobe shape.**
  - Working edge: log spiral r = r0·e^(−θ tan α). It spans 121° plus 10° margin at each end, which
    covers caps from 15 to 35 mm.
  - Behind the edge: a 6 mm band, 4 mm flank webs, and a 4 mm spoke at mid-span.
  - Pin: a 3 mm pin in a hub of 5 mm radius.
  - One lightening window. The second window would have been under 3 mm deep, so it was left solid.
  - All corners are rounded.
  - Each lobe is posed so its spiral just touches the cap. The posing check returns
    angle OCP = 166.25° = 180° − α exactly.
- **Material.** PLA, linear elastic: E 2.9 GPa, ν 0.35, yield 40 MPa.
  - `materials.csv` gives XY moduli of 2.2–3.4 GPa and XY yield or break strengths of 39–52 MPa.
  - Interlayer (Z) break strength is 33–40 MPa, so 40 MPa is not conservative for Z-loaded layers.
  - The kinematics are geometrically exact (St Venant–Kirchhoff). Strains are small, but lobe
    rotations of a few hundredths of a radian made the small-strain version inconsistent (see
    Surprises).
- **Pin.** Rigid. The hole edge follows the pin in the radial direction (penalty) and is free in the
  tangential direction, so the lobe turns freely on its pin. A very weak torsion spring (10 N·mm/rad)
  stops the lobe spinning freely before it touches the cap.
- **Contact.**
  - Normal contact: a penalty with stiffness 1e5 N/mm³, lightly smoothed.
  - Friction: regularized Coulomb on the slip, as in `../clamp_fea.py`, with 0.5 µm regularization.
- **Seating spring.** A lobe that only just touches the cap carries no force, so it has no friction
  and the cap slides under it. Climbing cams have trigger springs for exactly this reason. Each lobe
  is therefore first pushed onto the cap by a 5 N·mm moment, with friction off. Slip is then measured
  from that seated state.
- **Twist.**
  - The ring turns counter-clockwise (the opening direction) by ψ while the cap is held.
  - This is solved in the ring's frame: the pins stay put and the cap turns by −ψ. A circle turned
    about its centre looks the same, so this is equivalent and avoids large rigid rotations.
  - Steps are geometric, up to 0.06° each. Newton uses a backtracking line search.
- **Recorded at each step:**
  - cap torque and total normal force;
  - T/N, the share of friction in use (|T|/μN), and the share of the contact length that is
    micro-sliding;
  - peak von Mises stress, both at the contact and more than 1.5 mm away from it;
  - pin forces and moments;
  - moment balance: cap torque against the pin moments, in the deformed configuration.
- **One lobe meshed.** The lobes interact only through the rigid cap, so one lobe is meshed and its
  loads are multiplied by 3. A run with all three lobes meshed gave identical numbers.
- **Lock or slip.** A case **locks** if the torque is still rising at the end and the contact as a
  whole is below μ (|T|/μN < 0.97). It **slips** if the whole contact sits at μ and the torque has
  flattened.

## Results

### Lock or slip (all 10 runs agree with the theory)

| Case | α | μ | tan α | Cap | Theory | FEA | T/N (at design torque, or at slip) | Torque reached |
|---|---|---|---|---|---|---|---|---|
| 1 dry | 13.75° | 0.50 | 0.245 | 15 mm | lock | **lock** | 0.2445 | rising, 7.0 N·m at 6° |
| 1 dry | 13.75° | 0.50 | 0.245 | 25 mm | lock | **lock** | 0.2434 | rising, 9.2 N·m at 2.6° |
| 1 dry | 13.75° | 0.50 | 0.245 | 35 mm | lock | **lock** | 0.2436 | rising, 19.2 N·m at 1.6° |
| 2 lotion | 13.75° | 0.15 | 0.245 | 15 / 25 / 35 | slip | **slip** | 0.150 (= μ) | flat at 0.007 / 0.015 / 0.029 N·m |
| 3 control | 30° | 0.50 | 0.577 | 15 / 25 / 35 | slip | **slip** | 0.500 (= μ) | flat at 0.033 / 0.067 / 0.124 N·m |
| 4 | 8° | 0.15 | 0.141 | 25 mm | lock | **lock** | 0.1401 | rising, 6.4 N·m at 4.4° |

- **Case 1 (dry): locks on every cap.**
  - The contact uses 49–50% of the available friction, which is tan α / μ.
  - The torque rises in a straight line with twist. It never flattens before the run is stopped.
- **Cases 2 and 3: slip as predicted.**
  - The whole contact slides at μ.
  - The torque flattens at a value set only by the seating spring. The closed form
    3·μ·R·M0·cos φ / (D·sin(α − φ)), with φ = atan μ, matches the FEA within 1% on all six runs.
  - Doubling the spring doubles the plateau (0.031 N·m on the 25 mm cap).
  - These plateaus are 1–7% of the design torque. With lotion, or at α = 30°, the ring does not
    grip at all.
- **Case 4 (α 8°, μ 0.15): locks.**
  - This uses a separate lobe built for 20–30 mm caps. At 8° one lobe can't cover 15–35 mm.
  - The contact uses 94% of the friction. Its patch edges micro-slide over about 45–66% of the
    contact length, but the patch as a whole holds and the torque keeps rising.
  - This margin is thin: a μ below 0.141 would make it slip.

### Torque before PLA yields, against the design torque (1.5 × the planning torque)

| Cap | Design (N·m) | Twist at design | Peak stress at design | First yield (at the contact) | Yield away from the contact |
|---|---|---|---|---|---|
| 15 mm (C01) | 0.40 × 1.5 = **0.60** | 0.60° | 35 MPa | **0.76 N·m** (1.27×) at 0.75° | 6.9 N·m* |
| 25 mm (C05/C07 interp. 0.825) | 0.825 × 1.5 = **1.24** | 0.37° | 35 MPa | **1.56 N·m** (1.26×) at 0.47° | 8.8 N·m (band/window) |
| 35 mm (C11) | 1.16 × 1.5 = **1.74** | 0.18° | 34 MPa | **2.35 N·m** (1.35×) at 0.23° | 18.2 N·m (pin hole) |
| 25 mm, α 8° μ 0.15 (case 4) | 1.24 | 0.92° | 43 MPa | **1.09 N·m** (0.88×) | 6.1 N·m |

\* On the 15 mm cap the "away" maximum is 1.55 mm from the contact, so it is still contact-zone
stress. The 25 mm design torque uses an interpolated 0.825 N·m; the brief's "about 0.85" would give
1.275 N·m, still below first yield.

- **Dry, every cap passes the design torque before any yield.** But the margin above the design
  torque is only 1.26–1.35×. The first yield is the Hertz-type contact stress just under the spiral
  edge (see the zoom panel in the figure).
- **The lobe body yields only much later.** That happens at 7–10× the design torque: in the band
  next to the window on the 25 mm cap, at the pin hole on the 35 mm cap. Local contact yielding is a
  small dent and creep, not a broken lobe. But with repeated use it will flatten the spiral edge
  locally and could raise the effective α.
- **Case 4 yields at the contact below its design torque.** For the same torque, an 8° lobe pushes
  about 1.75× harder, because the torque is N·tan α·R.
- **Pin load at the design torque:** 110–145 N per lobe on the 3 mm pin.
- **The twist needed is tiny: 0.2–0.6°**, coming only from PLA compliance. In a real ring, pin
  clearance and the lobes swinging in to touch the cap will dominate the felt rotation.

### Does T/N equal tan α? (the key check)

Yes, within about 0.5% once the grip is above a few newtons.

- **At the design torque:** T/N = 0.2445, 0.2434 and 0.2436 on the 15, 25 and 35 mm caps, against
  tan 13.75° = 0.2447. For case 4, 0.1401 against tan 8° = 0.1405.
- **Force direction:** the contact force is 13.7° from the cap normal and within 0.1° of the line
  from the pivot to the contact centroid. That is the two-force member, directly.
- **At very low load, T/N is below tan α.** The 5 N·mm seating spring adds its own moment, so the
  force is not yet on the pivot–contact line (left part of the T/N panel).
- **At large twists (2–6°, far past yield), T/N rises to 0.250–0.252 on the 15 and 35 mm caps.**
  Deformation moves the contact geometry. The measured contact angle grows to 14.1°, and the force
  still follows the pivot–contact line.

### Checks (case 1, 25 mm cap, values at ψ = 0.5°)

| Check | Torque | Peak σ_vm (contact) | σ_vm away | T/N | Torque at first yield |
|---|---|---|---|---|---|
| contact mesh 0.08 mm | 1.680 | 41.3 | 7.35 | 0.2438 | 1.573 |
| contact mesh 0.04 mm (used) | 1.680 | 41.6 | 7.30 | 0.2439 | 1.563 |
| contact mesh 0.02 mm | 1.680 | 41.5 | 7.33 | 0.2439 | 1.576 |
| penalty × 3 | 1.689 | 43.3 | 7.34 | 0.2440 | 1.458 |
| all 3 lobes meshed (h 0.08) | 1.680 | 41.3 | 7.35 | 0.2438 | 1.573 |
| seating spring × 2 | 1.683 | 41.7 | 7.36 | 0.2425 | 1.557 |

- **Mesh:** converged. Torque and T/N don't change, and peak stress changes by under 1%.
- **Contact penalty: the largest modelling uncertainty in the stress.** A 3× stiffer penalty raises
  the peak contact stress by 4% and lowers the torque at first yield by 7%. Read the contact-yield
  torques as ±10%.
- **Moment balance** (cap torque against the pin moments) closes to better than 0.01% on every run.

## Surprises, and what was dug into

1. **The slip cases don't sit at "μ·R·ΣN" with a fixed ΣN. ΣN collapses.** The lobe is free to turn
   on its pin, so the only force it can hold at the friction angle is what the seating spring
   pushes. With no spring, the slip-case torque would be zero. So the lotion result is worse than
   "a weaker grip": the ring gives essentially nothing (7–29 mN·m). That matches the closed form.
2. **My first version showed T/N creeping to 0.27 (10% above tan α) as the twist grew.** I traced
   this to the model, not the physics: the friction direction and angles used undeformed vectors,
   while the normal used the deformed position. The lobe rotates by up to 0.03 rad, which skewed
   T/N. With all contact quantities taken in the deformed configuration, and geometrically exact
   kinematics, T/N stays at 0.243–0.245 out to 2.6°.
3. **Contact stress, not the lobe body, limits the design torque, by about 1.3×.** A slightly larger
   edge radius won't fix this, because a log spiral's curvature is fixed by r and α. What would help:
   - a tougher material (PETG or nylon), or a small TPU or metal pad at the contact;
   - four lobes;
   - a thicker ring (the 15 mm thickness is taken as the cap skirt height).
4. **Packaging.** On the 35 mm cap the lobes swing out to a 53 mm radius, about a 110 mm envelope.
   On the 15 mm cap they reach 42 mm. The lobes clear the cap everywhere except the contact (by at
   least 0.06 mm close in) and never overlap one another.

## Limitations

- **2D plane stress.** No thread helix, no cap tilt, no through-thickness (Z) layer weakness. Printed
  layers loaded across Z break at 33–40 MPa or less.
- **Rigid, smooth, round cap.** Real caps are ribbed (this would help grip), slightly oval, and
  deform under three 400 N point loads. A soft or thin-walled cap may crush or ovalize before the
  ring slips.
- **Rigid, fixed pins with zero clearance, and a rigid rim.** A real rim and pins will add twist and
  some compliance.
- **No lobe-return spring was modelled, only a 5 N·mm seating moment.** A real ring needs a spring
  that pushes the lobes onto the cap. Without one, the seated lobe doesn't engage at all. The slip
  plateau scales directly with that spring.
- **PLA is linear elastic, with no yield or creep.** Results past first yield are elastic
  extrapolations. Contact yielding and creep of PLA under a sustained grip are not modelled.
- **Friction is regularized Coulomb on total slip, history-free.** That is valid for this monotonic
  loading, not for unload/reload cycles. μ is taken as a single value; real lotion friction varies.
- **The lobe shape was not optimised.** For example, one window was left solid. Case 4 used a lobe
  built for 20–30 mm caps only.
- **Nothing was printed or tested.** These are model results. The next step is to print one ring and
  measure slip torque dry and with lotion on the 15 and 35 mm caps.
