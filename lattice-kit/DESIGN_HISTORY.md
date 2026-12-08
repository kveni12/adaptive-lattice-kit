# How we got to the design

This is the path from the proposal to the current design. Each change came from a calculation or a simulation that ruled the previous idea out, not from a choice made up front. The details and numbers are in `FINDINGS.md`. The scripts named below reproduce each result.

## The short version

| # | Idea | What we checked | What it showed | So we... |
|---|---|---|---|---|
| 0 | **Proposal:** a stretchy TPU lattice sleeve with 30 mm wings | Hand calculations (`sim/hand_calcs.py`) | 30 mm wings keep the push under 11.1 N only for caps under 0.33 N·m. The sleeve must press on the cap at 65–185 kPa dry and 160–460 kPa with lotion. Fitting 15–35 mm caps needs 7–150 % hoop stretch. | ...asked whether any lattice can press that hard and still stretch that far |
| 1 | Lattice sleeve | FEA sweep of 60 lattice unit cells (`sim/unitcell_sweep.py`) | The lattices soft enough to stretch to 35 mm press on a 15 mm cap at only **0.2–17 kPa**, against about 141 kPa dry and 354 kPa with lotion. The stiff ones that press hard enough cannot stretch. | ...concluded a passive sleeve can't do both, so something has to *add* the squeeze |
| 2 | **Strap clamp:** a strap wrench that tightens itself when you push the handle, with the lattice as a liner | Capstan model, contact FEA (`sim/clamp_fea.py`), pivot check | It grips dry: push ≤ 16.6 N on all caps at mid torque. The plain capstan formula was 1.3–2.3× optimistic, so we corrected it with FEA. With lotion the strap reaches or exceeds its stress limit on caps of 24 mm and up. The lattice liner adds no friction over a solid liner. It only works if the handle pivots on the correct jaw. | ...kept it as the fallback and looked for something rigid |
| 3 | Liner shape | ANM inverse design from class (`sim/anm_liner/`) | Printing the liner bore at 14.4 mm makes it reach the cap's shape under strap load. Forward check: it lands on target to 7e-15 mm. | ...use this in the fallback clamp |
| 4 | **Cam ring:** pinned cams that wedge in when you push a lever (from climbing cams) | Screen of straight spokes vs log-spiral cams (`sim/twist_grip/cam_screen.py`), then contact FEA | Straight spokes lock over only about 2 mm of cap size. Log-spiral cams keep the same wedge angle at every size, so **one ring covers 15–35 mm**. FEA confirmed the rule: it locks when tan α ≤ μ. | ...made this the main design |
| 5 | Design tool | `design_tool/opener_designer.py` | Given caps, friction and a push limit, it picks the angle, cam count and size, and the lever, then writes CAD. Dry: 4 cams, 80 mm lever, push 7.5–21.7 N on all 11 caps. | ...checked the tool's output with FEA |
| 6 | FEA check of the tool's own design (`cam_fea_design.py`) | — | The lock rule held exactly (μ 0.45 locks, 0.40 slips). The size rule was wrong: the cams yielded at 0.82–0.92× design torque. We recalibrated it; the new sizing predicts 1.17–1.31×. Re-run on the current design (4 lobes, 9 mm body, 8 mm load-bearing after the 1 mm lead-in): first yield at 1.17–1.31× design torque, exactly as predicted; lock rule held again. | ...fixed the designer, and the FEA confirms it |
| 7 | Lotion | Cam-face study (`design_tool/lobe_face_study.py`) | Plain PLA cams serve only 4 of 11 caps with lotion. A TPU tread serves all 11 dry. Grooves help on ribbed caps. | ...lotion is still the open problem |
| 8 | **MMC opener, parametrized** (TA suggestion) | `design_tool/squeeze_opener.py` (below) | See below | |
| 9 | **More opener types:** cone, toggle-lock clamp, rib socket, rubber-pad baseline | `design_tool/design_families.py` (below) | The toggle clamp is the first new type to serve all 11 caps with lotion in the model | |
| 10 | **Search over the cam geometry** (prof/TA feedback) | Bayesian optimization on an FEA surrogate (`sim/twist_grip/cam_bo.py`, below) | 33 designs, 99 contact FEA runs. Lobe height needed for all 11 caps fell from 7.52 mm (sizing rules) to 7.16 mm (−5 %). The lock angle rule was already at the optimum; the gain came from a bigger pivot circle and a wider web. Band thickness had no effect. | ...the rules were close; next search should target lotion |
| 11 | **Lotion search: Bayesian optimization vs an LLM** (prof/TA feedback) | `cam_bo_lotion.py` and `cam_llm_lotion.py` (below), same FEA, bounds and score | Sizing rules serve 4 of 11 caps with lotion. BO reached 6 (27 designs, 141 FEA runs). The LLM propose-and-critique loop reached 7 in 13 designs. Both found the same idea: a ~30 mm pivot circle and three lobe sets. | ...searching beats the rules with lotion, but PLA alone tops out near 7–8 caps |
| 12 | **Making the lotion search buildable** | `cam_lotion_sets.py` (hybrid: GP on all earlier FEA screens flexible lobe sets), `cam_lotion_cad.py` (below) | Two checks the searches lacked: all sets' pivot holes must fit on one plate, and the 1 mm lead-in chamfer carries no load. Under them BO and the LLM both serve 4. The hybrid serves 7 (FEA-checked), with 0.5–1 mm of spare height per set at 16 mm lobes; CAD built. The lead-in fix also raised the dry ring's lobes from 8 to 9 mm (still 11 of 11). | ...7 of 11 with lotion from one printable ring |
| 13 | **Search inside the design tool, on a physical surrogate** | Line-contact law f = k(α)·R_eff fitted to all 252 FEA runs; exhaustive search over ring radius, set layout and lobe counts in `opener_designer.py`; new `cam_fea_check.py` (below) | The law fits the FEA to 1.8 % rms. With it, the tool alone finds the S6 lotion layout (7 caps, ≥ 1 mm spare at 16 mm lobes). FEA on every served cap: lotion 7 of 7 at 1.16–1.23×, dry 11 of 11 at 1.15–1.38× design torque; predictions within 6 %. | ...the person-specific tool now does the search |
| 14 | **Dry end of the law checked across ring sizes** | 11 more FEA runs at 22.6° on a 28 mm ring; all FEA checks of designer rings now feed the fit; one angle × ring-radius term | At 22.6° k falls ~0.6 % per mm of ring radius (none at 7°). With the term, the law fits 281 runs at 1.8 % rms and the dry runs at 1.6 % (was 3.0 %); worst dry prediction −2.4 % in the fit, −4.1 % on the ro 37 check. The ro 28 dry ring passes 11 of 11 at 1.25–1.42×. | ...the law now holds across the rings the search picks |
| 15 | **3D interference check on the printed parts** | `cad/check_ring_assembly.py`: poses each lobe set's STEP lobes on their pivots at every band end and served cap, and intersects them with each other, the plates, the posts and the cap | Found a bug: the designer measured post angles from the first pivot, the CAD from +x. In the 3-post rings the posts sat 90° off the validated spot; in the 16 mm lotion ring set B's lobes cut 29 mm³ into a post. Fixed and rebuilt 3 rings; all 4 built rings now pass every pose (lobes ≥ 0.6 mm from posts, ≥ 2.6 mm from each other). | ...the ring to print now fits together in 3D, not only in the 2D plan |
| 16 | **Baselines, ablations and sensitivity** (course requirements) | `design_tool/study_search.py` → `data/study/*.json` | Random sampling with the same budget (6,400 designs, 20 seeds) serves 5 caps (6 at best, never 7). Ablations: fixed ro 32 → 6, two sets → 6, one set → 4, law without curvature picks a ring that really serves 1, no lead-in or no 1.1 margin → 0. Sensitivity of the lotion ring: margins survive ±20 % torque, −20 % PLA, ±0.3 mm print; friction below 0.125 slips. | ...wrote the final report (`report/`) and talk (`presentation/`) |

## Why each step followed from the one before

- **Proposal → cams.** The proposal assumed a soft sleeve could grip by stretching onto the cap. Hand calculations gave the pressure needed, and the unit-cell FEA showed stretch and grip pull against each other: you cannot have 150 % stretch and 141 kPa from the same lattice. So the squeeze has to come from somewhere else. Two ways to do that:
  - The strap clamp gets it from the user's push wrapped around the cap.
  - The cam ring gets it from a wedge, which turns the turning force into squeeze.
- **Clamp → cam ring.** The clamp works dry. With lotion, though, its strap is at its stress limit, and it depends on the handle pivoting the right way, which can't be checked without a print. The cam ring is rigid and simpler: its grip follows directly from one rule (tan α ≤ μ). That rule is easy to check with FEA and easy to build into a design tool.
- **Cam ring → design tool.** Because the rule is simple, the cam geometry can be computed from a person's caps instead of drawn by hand. That is the computational-design part of the project.

## Step 8: starting from the MMC opener (squeeze-and-twist)

The TA suggested parametrizing the Makers Making Change Bottle Opener and seeing what its parameters (ridges, angles, leverage) do in simulation. Their repo is github.com/makersmakingchange/Bottle-Opener, licensed CC BY-SA 4.0. Their STEP files and design rationale are in `data/mmc_bottle_opener/`.

**What the MMC opener is.** It is one flat PLA part: a handle loop, a C-shaped body and a toothed jaw.
1. You lay it on the cap and squeeze the handle toward the lower tail.
2. The C bends and the jaw closes on the cap.
3. Then you turn it.

Their five sizes (30–50 mm) keep the same handle and change only the jaw. We measured this from their five STEP files.

**Parametrization (`squeeze_opener.py`).**

| Group | Parameters |
|---|---|
| Jaw type | `U`: round back sized to one cap (MMC); `V`: a straight V; `Vr`: a V that widens away from the handle |
| Jaw geometry | Cap size, flank half-angle, lever position (cap centre to handle), mouth gap |
| Stiffness and strength | Wall widths of the C |
| Ridges | Tooth pitch and depth |
| Jaw face | PLA teeth or a TPU lining |

**Pipeline.** Each design goes through the same steps:
1. Parameters → CadQuery solid → STEP/STL.
2. 2D plane-stress FEA (DOLFINx) of the part gives:
   - jaw closure per unit squeeze;
   - jaw opening per unit cap force;
   - handle travel;
   - unit stress fields.
3. For each cap:
   - contact force needed: N = τ_d / (2 μ_eff r);
   - squeeze: F_s = (gap + C_cc N) / C_ch;
   - push: F_push = τ_d / lever;
   - peak stress from superposing the unit fields.
4. Served if squeeze ≤ 22.2 N, push ≤ 22.2 N, stress ≤ 30 MPa and the handle doesn't bottom out.

**Validation against MMC.**
- **Geometry:** the rebuilt MMC 40 is within 3 % of their STEP volume, and the MMC 30 within 13 %. The jaw and teeth overlay closely; their upper arm is a little thicker on the 30.
- **FEA self-check:** reciprocity holds (closure-per-squeeze = handle-travel-per-cap-force to 4 digits).
- **Against MMC's own calculation:** their design rationale uses a rigid-hinge calculation that predicts the jaw closes 0.29 mm per mm of handle squeeze. Our FEA gives **0.14** for both sizes, because the arms bend instead of pivoting. This explains their own note that testing needed a bigger squeeze gap than the calculation said.

**Sweep (`squeeze_opener.py sweep` → `data/squeeze_sweep.csv`).** We tried 37 designs:

| Family | Designs | What varies |
|---|---|---|
| U (MMC-style) | 9 | One print per cap size, as MMC does |
| V | 8 | Half-angle 8–14°, apex at 100 or 120 mm |
| Vr | 8 | Half-angle 6–12°, mouth gap 6 or 8 mm |
| Wall-width variants | 12 | Lower-arm width 7–12.9 mm and back wall 5–8 mm, on the best V and the best Vr |

Each was scored on the 11 twist caps, with PLA teeth or a TPU lining, dry or with lotion, at typical published friction.

| Design | Caps served, dry (teeth / TPU) | Caps served, lotion (teeth / TPU) | Why caps fail |
|---|---|---|---|
| MMC 40 as published, and every MMC-style U size | 0 / 0 | 0 / 0 | The 1 mm clearance alone takes about 24 N of squeeze to close, because the C is stiff (3.2 N per mm of handle travel). A cap 3–6 mm smaller than the jaw needs 100–600 N. |
| Best V (`V10_a120`) | 2 / 0 (C01, C04) | 1 / 0 | Big caps seat near the mouth, close to the handle. The short lever pushes the turning force to 23–36 N. |
| Best reversed V (`Vr6_m6_lo12.9_b5`) | 3 / 1 (C04, C07, C11) | 2 / 0 | Smooth caps (see below) |

**Smooth caps (all designs).** With PLA friction (μ 0.25) they need about 200 N of jaw force, which takes 65–150 N of squeeze. A TPU lining cuts this to about 50–64 N of jaw force, but the squeeze is still 20–46 N and the C then exceeds 30 MPa. Raising the squeeze limit to 45 N serves no extra caps, so stress, not squeeze, is the binding limit there.

What we learned from it:
1. **One squeeze-opener print can seat every size.** A V jaw removes the clearance gap, which is what forces MMC to make five sizes.
2. **Flipping the V keeps the turning force flat.** The reversed V puts bigger caps (which need more torque) farther from the handle, so push stays at 14–16 N across all sizes. Ordinary V and U jaws climb to 23–36 N on big caps.
3. **The squeeze route's real limit is the user's own squeeze.** The jaw force has to come from the hand, through a stiff PLA C. Each newton of squeeze adds only 0.03–0.16 mm of jaw closure (FEA), and a newton of cap force pushes the jaw back open almost as much. PLA teeth that interlock with ribbed caps need little force, so those caps pass. Smooth caps need far more jaw force than a comfortable squeeze can supply.
4. **That is the reason for the cam ring.** It doesn't ask for a squeeze at all: the cams turn the user's push into jaw force. In the same evaluation it serves all 11 caps dry at 7.5–21.7 N of push. A squeeze-and-twist opener only works for ribbed caps.

**Proofs of concept (`squeeze_opener.py poc` → `design_tool/out/squeeze/poc/`, `data/squeeze_poc_caps.csv`, `figures/squeeze_pocs.png`).** STEP and STL files for:
- the rebuilt MMC 40 (baseline);
- the best V (`V10_a120`, plus `V8_a100`);
- the best reversed V (`Vr6_m6_lo12.9_b5`, plus `Vr6_m6`).

All are single flat PLA prints like MMC's, 8 mm thick and 47–72 g if printed solid.

**Limits of this model (what a print should check).**
- **Model:** 2D linear plane stress; PLA E = 3 GPa; no teeth in the FEA.
- **Assumed hand load:** the squeeze is applied to the top of the handle and the underside of the tail.
- **Assumed friction:** PLA teeth are credited with interlock on ribbed caps, tan(γ + atan μ), γ = 47.7° for MMC's 2.2 mm pitch and 1 mm depth. Real interlock depends on the cap's rib pitch. On smooth caps the teeth get plain PLA friction, with no credit for biting in. That is probably conservative for MMC's real use on beverage caps.
- **Stress limit:** 30 MPa.

**First physical test this sets up.**
1. Print the rebuilt MMC 40 and `Vr6_m6_lo12.9_b5`.
2. Measure squeeze force against jaw closure with a force gauge. This checks the FEA's 0.14 closure ratio against MMC's hand-calculated 0.29.
3. Try both on the ribbed and smooth caps next to the cam ring.

Run order:
```bash
../../fenicsx-sim/env/bin/python design_tool/squeeze_opener.py validate
../../fenicsx-sim/env/bin/python design_tool/squeeze_opener.py sweep    # ~3 min, FEA cached in out/squeeze/
../../fenicsx-sim/env/bin/python design_tool/squeeze_opener.py poc
../../fenicsx-sim/env/bin/python design_tool/plot_squeeze.py
```

## More opener types (`design_tool/design_families.py`)

We sorted openers by **where the grip force comes from**, then added the three types we hadn't tried. All of them use the same 11 caps, the same 1.5× design torque and the same 22.2 N limit on every hand force. These are closed-form models, not FEA. Each function's docstring lists its assumptions.

| Type | Where the grip comes from | Parameters swept | Designs |
|---|---|---|---|
| Cone (new) | The hand presses down; a shallow TPU-lined cone turns the press into a large force on the cap's rim | half-angle 3–20°, 1/2/3 cones over the range, handle 40–80 mm | 54 |
| Toggle-lock clamp (new) | The hand squeezes once, an over-centre toggle locks two V-jaws shut, then you turn the lever | V half-angle 30–60°, toggle angle 10–20°, closing-lever ratio 3/5, lever 60/80 mm | 36 |
| Rib socket (new) | No friction: teeth mesh with the cap's ribs | wall 1.5–4 mm, rib flank 30/45°, lever 60/80 mm | 12 |
| Rubber pad (baseline) | The hand pinches through a rubber pad the whole time (commercial grippers) | — | 1 |

Run it with `python3 design_tool/design_families.py sweep`. It writes every design to `data/family_sweep.csv`, the chosen options to `data/family_options.csv` and per-cap numbers to `data/family_option_caps.csv`. Then `../../fenicsx-sim/env/bin/python design_tool/design_families.py cad` exports STEP/STL to `design_tool/out/families/` and renders, and `design_tool/plot_families.py` draws `figures/design_families.png`.

**Caps served, best option of each type (of 11):**

| Type | Best option | Dry | Lotion | Friction it can drop to and still serve all 11 |
|---|---|---|---|---|
| Toggle-lock clamp | `toggle_v30_p10_r5_L80`: 30° V-jaws, 10° toggle, 5:1 closing lever, 80 mm lever | 11 | 11 | 0.08 (assumed 0.15 with lotion) |
| Strap clamp (earlier) | nylon webbing, `data/lotion_design.csv` | 11 | 11 at mid torque, 9 at high | — |
| Cam ring (earlier) | dry design; separate lotion design | 11 | 4 | — |
| Rib socket | 4 toothed steps (15/22/28/35 mm), 80 mm lever | 4 | 4 | not friction-based |
| Squeeze jaw (earlier) | `Vr6_m6_lo12.9_b5` | 3 | 2 | — |
| Cone | `cone_b5_x2_L80`: 5° half-angle, two cones (63 mm tall), 80 mm handle | 11 | 0 | 0.40 |
| Rubber pad | — | 0 | 0 | 2.3, which is impossible |

What we learned:
1. **Separating "close the grip" from "turn" is what wins with lotion.** The toggle clamp and the strap clamp both do this. The squeeze jaw and the rubber pad make the hand do both at once, and they fail. The cam ring does separate them, but its lock rule (tan α ≤ μ) forces a very shallow angle with lotion. That puts the force on the cams, and the cams run out of height.
2. **The toggle clamp's lotion result depends on the toggle angle.** Below 10° the clamp force hinges on a fraction of a millimetre of jaw setting, so we didn't allow it. At 15–20° it serves 0–11 caps depending on the V angle. It also needs a thumbwheel to set the jaw opening for each container. That's a one-time fine-motor step the cam ring doesn't need.
3. **The cone only works dry.** It relies on twisting while pressing. A straight push with no twist would also have to beat friction going in, and that's over 22 N for every cap. With lotion it needs 47–59 N of press.
4. **The rib socket is the only lotion-proof option without a clamp,** but only for ribbed caps (4 of 11). It needs no grip force at all. Its hoop stress stays under 0.5 MPa, so the open questions are whether our assumed rib height (0.4 mm) and pitch match real caps. It could be an insert for the cam ring that covers the ribbed lotion caps.
5. **The push on the turning lever binds every type at 80 mm.** The 35 mm jar needs 21.7 N whichever type does the gripping. A 60 mm lever loses the five largest caps in every type.

**Options built as CAD** (`design_tool/out/families/`, renders `figures/slide_family_*.png`): the toggle clamp (frame, sliding jaw, links + closing lever), the two cones with TPU liners, and the stepped rib socket. They are layouts for a first print, not finished designs: the toggle clamp has no thumbwheel yet, and the socket's tooth pitch (1.2 mm) is a placeholder until we measure the caps.

### Toggle clamp FEA (`design_tool/toggle_fea.py`)

The frame is modelled as one flat PLA part (fixed V-jaw, C-back, rail, toggle ground post and twist lever): 2D plane stress, P2 elements, E = 3 GPa, 10 mm thick. It's the same set-up as `squeeze_opener.py`. Each cap size gets two load cases, because its contacts sit at a different place on the flanks:
- **Clamp:** the cap pushes each flank with P / (2 sin θ), and the toggle's ground pin pushes back with P.
- **Twist:** the hand pushes the lever tip with τ_d / 80 mm while the jaw contacts hold the cap. All the torque goes through the fixed jaw, which is conservative.

Stresses are superposed for the hand model's clamp force and push, in both twist directions.

What it showed:
1. **The first frame failed with lotion.** It peaked at 31.7 MPa on 7 of 11 caps, against our 30 MPa limit. The hand model's beam formula had said 7 MPa: it missed the stress concentrations by about 4×. The peaks were at the sharp inside corners where the rail meets the post and the C-back (1 mm fillets) and at the V apex.
2. **Two geometry fixes bring every cap under the limit:** 6 mm 45° gussets in the two inside corners, and a 2.5 mm round relief at the V apex (the cap never reaches it). The peak then falls to **24.8 MPa** (C10, lotion, 170 N of clamp force), with a margin of 1.2. Dry peaks are 8.8–16.4 MPa. With mesh refinement the peak goes 22.4 → 23.5 → 24.0 → 24.8 MPa (116k to 824k cells), so treat it as about 25 MPa. All 22 cases (11 caps, dry and with lotion) pass.
3. **The frame is the soft part, and that helps.** The frame takes about 95–99 N/mm along the clamp axis, against roughly 490 N/mm for the TPU pads and 1700 N/mm for the links. The frame bending acts as the clamp's spring. In series that is about 79 N/mm, so the jaw must be set 0.5–2.2 mm tighter than the cap (40–170 N of clamp force). From there the clamp force stays between what the grip needs and what the hand can snap over (315 N at a 10° toggle angle and 5:1 closing lever) across a **1.8–2.3 mm window with lotion** and 3.3–4.0 mm dry. That is coarse enough for a thumbwheel with detents, which answers the setting worry in point 2 above.
4. **Results are in `data/toggle_fea.csv` (per cap) and `design_tool/out/toggle/fea.json`, with the figure at `figures/toggle_fea.png`.** The CAD in `out/families/` now has the gussets, apex relief and a thumbwheel; an interference check of the assembled parts hasn't been run yet.

**Limits of this check.**
- 2D, with linear PLA.
- The TPU pad stiffness is a hand estimate: confined strip, 2–6 mm contact width, provisional E = 26 MPa.
- The moving jaw isn't modelled. It is the same V as the fixed one but has no lever.
- Peak stress is still creeping up about 3% per mesh refinement at the gusset fillet.

**Next.**
- Check the toggle CAD assembly for overlaps at 3 cap sizes. (Still open; the 3D check below is for the cam ring.)
- Print the frame.
- Measure clamp force against jaw setting, which checks the ~95 N/mm frame stiffness.
- Measure TPU-on-PP friction with lotion: the 11/11 lotion result needs μ ≥ 0.08.

## Search over the cam geometry (`sim/twist_grip/cam_bo.py`)

The prof/TA feedback said the design method was mostly closed-form sizing with a loop over the cam count, and
asked for a real search over the geometry with the parameters and objective stated. This is that search.

**Design parameters** (dry case, μ = 0.5):

| Parameter | Range | Sizing-rule value |
|---|---|---|
| Lobe angle α | 12–22.62° (upper bound is the lock rule tan α ≤ μ/1.2) | 22.62° |
| Pivot circle radius ro | 27–38 mm | 32 mm |
| Outer band thickness t_band | 4–9 mm | 6 mm |
| Lobe web width w_web | 3–6 mm | 4 mm |
| Cam count n | 3, 4 or 5 (picked inside the objective) | 4 |

**Objective (minimize):** h_req, the lobe height (print thickness) the ring needs so that no cap yields the cams
at design torque: h_req = max over the 11 caps of N(cap) / (f(x, R_cap) / 1.1), with N = 1.5 τ_open / (n R tan α)
the normal force each cam must carry and f the force per mm of lobe height at first yield **taken from the contact
FEA** (`cam_fea.run_case`), not from the hand formula. A thinner ring is lighter, prints faster and is easier to hold.

**Constraints:** locks (α upper bound, and every FEA run must end in "lock"); the lobe swings ≤ 130° across
15–35 mm caps; neighbouring lobes don't overlap for n = 3–5 (gap > 1 mm); outer envelope ≤ 48 mm.

**Method.**
1. Evaluate the sizing-rule design, then 8 Latin-hypercube designs.
2. Fit a Gaussian process (ARD squared-exponential kernel, numpy only) to log f over (α, ro, t_band, w_web, R).
   Each design gets 3 FEA runs at R = 7.5, 12.5 and 17.5 mm.
3. Each round, pick 4 new feasible designs that minimize a lower confidence bound on h_req (f at mean + 2σ), with
   a distance penalty so the 4 differ. Run their FEA, refit, repeat for 6 rounds.

**Results** (`data`: `sim/twist_grip/cam_bo_designs.csv`, `cam_bo_evals.csv`, `cam_bo_summary.json`; figure
`figures/cam_bo.png`):
1. **The search beat the rules by 5 %.** Best design (round 3): α 22.60°, ro 36.7 mm, t_band 8.7 mm, w_web 5.8 mm,
   n 4, h_req **7.16 mm** against **7.52 mm** for the sizing rules. Both fit all 11 caps. 99 of 99 FEA runs locked.
2. **The lock rule is the binding constraint.** Every good design sits at the α upper bound. Lower angles need
   more normal force per cam, and the extra yield capacity doesn't make up for it. So the rule was right about α.
3. **What the rules couldn't see:** a larger pivot circle (36.7 vs 32 mm) and a wider web (5.8 vs 4 mm) raise the
   force per mm the lobe carries before yield by 6–13 % (9.03 → 9.84 N/mm at R 12.5; 9.79 → 11.10 N/mm at R 17.5).
   The hand formula depends only on α and R, so it gives the same answer for every ro and web.
4. **Band thickness doesn't matter.** Its GP length scale went to > 1e5 (in normalized units), so the 8.7 mm in the
   best design is arbitrary. Keep 6 mm, which is lighter.
5. **The surrogate is accurate.** Leave-one-out error on log f is 0.013 (about 1.3 % on f) after 99 runs.
6. **Most of the gain arrived in round 1** (7.18 mm); rounds 2–6 found only 0.02 mm more.

**Limits.** 2D plane-stress contact FEA with linear PLA and first yield as the failure point; one friction value
(dry, 0.5). The gain is small next to print tolerance and material scatter, so the honest reading is that the
sizing rules were near-optimal for this objective, and the search tells us which geometry knobs actually matter.

**Next.**
- Done: the lotion search and the LLM proposer, in the next section.
- Update the designer's defaults to ro ≈ 36.5 mm and w_web ≈ 5.5 mm, then re-run the FEA check of its design.

## Lotion search: Bayesian optimization vs an LLM (`sim/twist_grip/cam_bo_lotion.py`, `cam_llm_lotion.py`)

The course feedback asked for a real search over the cam geometry, with the parameters and objective stated, and
suggested either a surrogate with Bayesian optimization or an LLM that proposes and critiques designs. We did both,
on the problem where the sizing rules do worst: lotion on the cap (PLA lobes, μ = 0.15), where the rule-sized ring
serves only 4 of the 11 caps.

**Design parameters (6).**

| Parameter | Range | What it does |
|---|---|---|
| lobe angle α | 6–7.125° | Steeper locks better; 7.125° is the lock limit at μ 0.15 (tan α ≤ μ/1.2) |
| pivot circle ro | 25–38 mm | Smaller fits more lobes around a small cap, but each lobe swings further |
| band thickness t_band | 4–8 mm | Material behind the cam face |
| web width w_web | 3–6 mm | Flank webs and spoke around the lightening windows |
| split 1, split 2 d1, d2 | 16–27, 22–36 mm cap diameter | Divide the 11 caps into up to 3 lobe sets, each lobe built for its own range |

The number of lobes per set is not a free parameter: each set gets the most lobes that fit without overlapping
(gap > 1 mm), checked at 5 poses across its range.

**Objective.** Number of the 11 caps served with lotion. A cap is served if the lobe height its set needs is no
more than min(cap height − 1 mm, 15 mm). Lobe height needed comes from the FEA: the torque at first yield
of the PLA lobe, per mm of lobe height, at 1.5× the cap's opening torque, with the 1.1 contact factor. Ties are
broken by how close the next unserved cap is (score = caps + 0.9·max(0, 2 − need/limit) for the nearest one).

**Constraints.** Swing of each lobe across its range ≤ 130°, lobe gap > 1 mm at every pose, outer envelope ≤
50 mm, and the run must lock (no slip) at α in the FEA.

**FEA per design.** 2D plane-stress contact FEA (FEniCSx, St Venant–Kirchhoff PLA, penalty contact with friction),
run at the smallest and largest cap radius of each set, so 4–6 runs per design.

**The two searches.** Same start (the sizing-rule design), same FEA, same score.
- **BO** (`cam_bo_lotion.py`): 8 Latin hypercube designs, then 6 rounds of 3. A Gaussian process on log(force per
  mm) over the geometry and the cap radius, trained on these runs plus the 99 dry runs; upper confidence bound on
  caps served.
- **LLM** (`cam_llm_lotion.py`): Claude, run in the coding session. Each round it reads the FEA results so far
  (force per mm per set, which caps are served, and how far the others miss), writes a critique of the last round
  and 3 new designs with a reason for each. It can call a cheap geometry check. Rounds 2–4 were written by a
  separate agent that was not allowed to read the BO files. Every critique and reason is in
  `cam_llm_lotion_log.md`.

![BO vs LLM, caps served](figures/cam_search_compare.png)

**Results.**

| | Designs | FEA runs | Best caps served (lotion) | Best design |
|---|---|---|---|---|
| Sizing rules | 1 | 4 | 4 (C07 C08 C09 C11) | α 7.125, ro 32, t 6, w 4, 2 sets (3 and 5 lobes) |
| BO | 27 | 141 | 6 (C01 C07–C11), from design 11 on | α 7.12, ro 30.3, t 8.0, w 3.9, splits 17.75 / 25.45 |
| LLM | 13 | 70 | 7 (C01 C02 C07–C11), from design 8 on | α 7.125, ro 30.3, t 8, w 6, splits 16.5 / 26 |

The LLM best has three sets: C01 alone with 5 lobes (13.3 mm), C02–C06 with 4 lobes (14.9 mm, serves C02), and
C07–C11 with 6 lobes (10.9 mm).

**What we learned.**
1. **Lobe count is the lever, not force.** With lotion the angle is pinned at its lock limit, so the only way to
   cut lobe height is to share the torque over more lobes. Both searches found the same move: shrink the pivot
   circle from 32 to about 30.3 mm and split the caps into three sets so the big caps get 6 lobes.
2. **A smaller pivot circle costs strength.** At ro 27 (LLM round 1) the force per mm fell 11–25 %, more for caps
   whose radius is close to the pivot circle. That is why round 1 did worse than the rules (3–4 caps) and why both
   searches settled at 30–30.35 mm, the largest ro that still fits 6 lobes on the 28 mm caps.
3. **Web and band only matter when the lobe has windows.** Lobes built for a narrow cap range are too small for
   lightening windows, so they are solid and web or band width do nothing (two LLM designs gave identical FEA
   force to 15 digits). Where windows do fit, a wider web is stronger. BO's GP learned a long length scale for the
   web (it mostly didn't matter) and left it at 3.9 mm. The LLM read the per-set breakdown, saw that the 4-lobe set
   was the one with windows, and put the web at 6 mm. That, and an earlier split, is the 7th cap (C02).
4. **The 7-cap design is on a narrow ridge.** ro 30.15 or a 4.5 mm web drops C02, and C02 and C10 sit within
   about 0.1 mm of their height limits. C03 misses by 0.2 mm (needs 15.2, limit 15).
5. **PLA alone tops out near 7–8.** C04 and C05 (pump-locks with 9 mm usable height) need 15–16 mm with lotion
   whatever the geometry. Serving all 11 with lotion needs a higher-friction face (TPU tread) or a different
   opener type (the toggle clamp, step 9).

**How fair is the comparison.** One run of each, so the gap (7 vs 6) is suggestive, not proven. The LLM got two
things BO didn't: the per-set breakdown of which caps miss and by how much, and the geometry check (BO has the same
constraints but only sees its own score). The round-1 LLM proposals were written by the same session that had run
the dry BO, so they knew "a wider web helped dry"; rounds 2–4 did not see any BO result. BO's advantage is that
it needs no judgment and its surrogate is accurate (leave-one-out error ≈ 1 % on force per mm); it spent most of its
runs confirming a plateau at 6. A fair next step is BO with the lobe count per set and the "which set has windows"
information as features, or a hybrid where the LLM proposes and the GP screens.

**Next.** Superseded by the next section: the 7-cap design above needs pivot holes for 5, 4 and 6 lobes on one
plate, which do not fit, and the designer bug is fixed there.

## Making the lotion search buildable (`sim/twist_grip/cam_lotion_sets.py`, `cam_lotion_cad.py`)

Turning the 7-cap LLM design into CAD exposed two things neither search checked. Fixing them changed the ranking,
and a third search that used everything the first two had learned found a ring that holds up.

**Check 1: one plate pair.** All lobe sets swap in and out of the same two plates, so the plates carry the pivot
holes of every set. Lobe counts of 5, 4 and 6 need holes at 72°, 90° and 60° spacing: 12 holes only 6.3 mm apart at
a 30 mm pivot circle, and the M3 nut pockets (6.5 mm across corners) would merge. Rule: hole centres at least
7.5 mm apart. The designer used to dodge this by forcing every set to the same lobe count, which put overlapping
lobes in the lotion ring. It now keeps each set's own count, drills the union of the hole patterns, and falls back
to a common count only if the holes crowd (`design_tool/opener_designer.py`, `cad/cam_ring.py` `extra_ns`).

**Check 2: the lead-in.** Every lobe has a 45° chamfer on its lower edge so caps slide in. The chamfered strip of the
cam face does not touch the cap, but the FEA sizing treated the whole lobe height as load-bearing. With the 2 mm
chamfer in the CAD, the dry ring's 8.0 mm lobes had 6 mm of working face against 6.7–7.5 mm needed: short on every
cap. Fix: lobe body = load-bearing height + lead-in, with the lead-in cut to 1 mm. **The dry ring's lobes go from 8.0
to 9.0 mm and it still serves all 11 caps** (a 2 mm lead-in would lose C04 and C05). The rule-sized lotion ring
drops from 4 caps to 3.

**Hybrid search.** Two observations from the BO and LLM runs shaped it:
- C04 and C05 (pump-locks, 9 mm usable) need about 15 mm of lobe with lotion at any geometry. Splitting the caps
  by two diameter cuts forced them into some set anyway, where they widened its range and cost it lobes. Here a set
  is any run of neighbouring caps and the ring does not have to fit caps it cannot serve.
- Band and web barely matter once lobes are solid, and the angle sits at its lock limit, so those are fixed
  (7.125°, 8 mm, 6 mm). What is left is the pivot circle, the set layout and the lobe count per set.

The GP from the BO run, retrained on all 330 lotion and dry FEA points, screened every layout (811 of them) at pivot
circles of 28–38 mm and every lobe-count combination that passes the plate rule. Top candidates went to FEA.

![All three searches, scored as buildable](figures/cam_search_compare.png)

**Results**, all on one plate pair, with lotion, FEA-checked:

| | Caps served (1 mm lead-in counted) | Notes |
|---|---|---|
| Sizing rules | 3 | |
| Best BO design | 4 | was 6 before the two checks |
| Best LLM design | 4 | was 7; its 5/4/6 lobes do not fit one plate |
| Hybrid S5 (ro 37, sets C02–C03 / C06 / C07–C11, 4/5/5 lobes) | 7; 8 with no lead-in | C10 then clears by 0.1 mm, confirmed by FEA at its own radius |
| **Hybrid S6 (ro 37.5, sets C02–C03 / C07–C09 / C10–C11, 4/5/6 lobes)** | **7**: C02 C03 C07 C08 C09 C10 C11 | 12 pivot holes, 7.8 mm apart |

Nothing reached 8 once the lead-in is counted. C01 needs a set of its own, C06 competes with C10 for the third set,
and C04/C05 are out of reach for PLA with lotion.

**The ring to print: S6** (`design_tool/out/lotion_S6/`, top view `figures/lotion_S6_top.png`).
At a 15 mm lobe limit its tightest caps (C02, C03) have 0.15 mm of spare height. The two caps are 20–22 mm tall, so
the limit comes from the ring, not the caps. Raising it to 16 mm makes the ring 1 mm thicker and gives every set
room both ways. Each lobe body is set in the middle of its window:

| Set | Caps | Lobes | Body | Window (needed + lead-in … shortest cap − 1 mm) |
|---|---|---|---|---|
| A | C02, C03 | 4 | 15.4 mm | 14.85 … 16.0 |
| B | C07, C08, C09 | 5 | 12.9 mm | 11.93 … 14.0 |
| C | C10, C11 | 6 | 10.4 mm | 9.95 … 11.0 |

Palm push is 9–21.7 N at an 80 mm lever (limit 22.2 N). The spacer posts no longer fit on the 41 mm plate between
three lobe patterns, so the plate grows to 51 mm with 3 posts at r 45. All five parts build as single valid solids.

**What the comparison now says.** Scored the way they were run, the LLM beat BO (7 vs 6). Scored as buildable, they
tie at 4, because both optimized a model missing two rules. The hybrid's gain came from changing the design space
(sets that skip unservable caps, the plate rule and lead-in built in), using the FEA both earlier runs paid for. The
lesson is that the search is only as good as the constraint model, and building the CAD is what exposed it.

**Limits.** 2D plane-stress contact FEA, first yield, linear interpolation in cap radius between FEA points (checked
once directly: within 0.3 %). Typical lotion friction only (μ 0.15). At low lotion friction (0.10) no PLA angle locks.

**Next.**
- Print S6 and test C02, C03 and C07–C11 with lotion; check the 1 mm lead-in still guides caps in.
- Done: FEA check of the dry ring as now designed (`cam_fea_design.py` → `cam_fea_design_v2_results.json`: 4 lobes,
  W = 8 mm load-bearing). All three dry cases lock (T/N 0.413–0.415 at design torque vs tan α 0.417); first yield at
  1.17× (15 mm cap), 1.22× (25 mm) and 1.31× (35 mm) the design torque, which is already 1.5× the opening torque.
  μ 0.45 locks, μ 0.40 slips, as the rule says. The v1 check (3 lobes, no lead-in deducted) yielded at 0.82–0.92×.
- Done: `cad/cam_ring.py`'s default `lead_in` is now 1 mm (see the next section).

## A physical surrogate, and the search moved into the design tool (`design_tool/opener_designer.py`)

**Why.** The hybrid search found a 7-cap lotion ring, but only with a GP trained on ~330 FEA runs. The design tool a
person would use still followed the greedy rules and served 3 caps. Two things kept the tool behind. Its contact
model was a curve fitted in cap radius at one ring size (ro 32), so it could not tell that a bigger ring helps.
And it had no search: greedy bands, a fixed ring and at most 5 lobes.

**The contact law.** A log-spiral lobe's radius of curvature at the contact is about D, the pivot-to-contact
distance, and D grows with the ring radius ro. Line (Hertz) contact between the cap (R) and the lobe yields at a
force per mm proportional to the effective radius R_eff = 1 / (1/R + 1/D). Tested on every FEA first-yield result
on record (252 runs: the three lotion searches, the original cases and the dry-ring checks):

- at α 7.125° (106 runs, ro 28–38, every band and web the searches tried): f ∝ R_eff^0.97, rms error 1.3 %.
  A fit in R alone, which is what the designer used, is off by 8 % rms.
- across angles, f = k(α) · R_eff with k = 2.127 − 0.0416 α (N/mm², α in degrees), rms 1.8 %.
- for bands of 6 mm or more (the designer uses 6, the searched rings 8) the worst run is 4.5 % below the law,
  inside the 1.1 contact margin. The few runs further below are BO designs with 4–5 mm bands, where the band
  behind the spiral bends as well.

Figure: `figures/contact_law.png` (`sim/twist_grip/plot_contact_law.py`). The old curve was up to 8 % optimistic
on 15 mm caps. The greedy rules give the same rings under the new law (dry 9 mm and 11 of 11; lotion 3).

**The search.** `design_search()` replaces the greedy steps. It is exhaustive and takes about 1 minute for lotion
and 5 for dry.

| | |
|---|---|
| Variables | pivot-circle radius ro (28–38 mm in 0.5 mm steps); which caps share a lobe set (runs of the caps sorted by diameter, up to 3 sets, and a cap may be left out); lobes per set (3–6); each set's body height |
| Objective, in order | most caps served; fewest lobe sets; height spare on the tightest set, counted up to 1 mm; smallest ring |
| Constraints | lock (α from μ / 1.2); contact first yield by the law above, with the 1.1 margin; lobes clear each other on every cap in the set; lobe swing ≤ 130°; one plate pair with pivot holes ≥ 7.5 mm apart; body ≥ load-bearing height + 1 mm lead-in and ≤ shortest cap − 1 mm and the lobe limit; spacer posts clear every set |

`--rules` still gives the old greedy design. A profile can set `max_lobe_h_mm` (default 15).

**What it finds** (default 11 caps):

| Profile | Ring | Sets (lobes) | Bodies | Caps served |
|---|---|---|---|---|
| Lotion, 15 mm lobes | ro 38 | C02,C03 (4) · C07–C09 (5) · C10,C11 (6) | 14.99 / 12.8 / 10.4 mm | 7, but 0.01 mm spare |
| **Lotion, 16 mm lobes** | **ro 38** | same | **15.4 / 12.8 / 10.4 mm** | **7, ≥ 1 mm spare on every set** |
| Dry | ro 37 | all 11 (4) | 8.7 mm | 11 |

Without a GP or any FEA at search time, the tool finds the same layout and lobe counts as the FEA-searched S6, and
lobe bodies within 0.1 mm of it (S6: 15.4 / 12.9 / 10.4 at ro 37.5). The analytic version needs ro 38 against
S6's 37.5 because it carries the 1.1 margin.

**FEA check of what the tool designed** (`sim/twist_grip/cam_fea_check.py`, new). It reads any design.json and runs
the contact FEA for every served cap, on that design's ro, lobe count, band and load-bearing height, with the cap's
own torque:

| Ring | Result | First yield / design torque | Law's prediction vs FEA |
|---|---|---|---|
| Lotion, 16 mm, ro 38 (`out/search_lotion_h16/`) | 7 of 7 lock | 1.16–1.23× | −0.3 to +2.0 % |
| Dry, ro 37 (`out/search_dry/`) | 11 of 11 lock | 1.15–1.38× | −6.0 to +0.3 % |

At 22.6° the law has only 8 FEA points, all at ro 32, so the dry ring at ro 37 is outside them. That is where the
6 % comes from, and the 1.1 margin covers it. The design torque is already 1.5× the opening torque.

**What changed in the conclusions.**
- The search is now part of the computational design tool: a person's caps, friction and push limit go in, a
  searched, FEA-validated ring comes out. Before, the tool used rules and the search was a separate study.
- The surrogate that matters is physical: one fitted line, k(α), from 252 FEA runs. It matched 18 new FEA checks
  to within 6 %. The GP got the same answer but needed the FEA runs first; the law transfers to new caps and rings.
- For dry use the search buys 0.6 mm of spare height (C04 and C05 are only 10 mm tall) with a 37 mm pivot circle
  and a 51 mm plate. The rules ring at ro 32 (41 mm plate) has also passed FEA (1.17–1.31×), so it is still the
  smaller dry option.

**Also done.** `cad/cam_ring.py`'s default lead-in is now 1 mm, matching the designer, and `cad/out/cam_lobe` was rebuilt
(valid single solid). The FEA workers now pin the macOS BLAS to one thread (`VECLIB_MAXIMUM_THREADS`). Without it,
each "single-threaded" worker ran at ~220 % CPU and 4 of the first 6 cases crashed under load. They passed on re-run.

**Next.**
- Print the 16 mm lotion ring (`design_tool/out/search_lotion_h16/`, CAD built) or S6 (nearly the same) and test with lotion.
- ~~Add FEA points at 22.6° on rings other than ro 32~~: done, next section.

## The dry end of the law, checked across ring sizes

**Why.** At 22.6° (dry) the law had 8 FEA points, all on a 32 mm ring, and the dry search went to ro 37. There the
law was up to 6 % optimistic. Two sources of new points: the 18 FEA checks of designer rings above, which
`contact_data()` now reads from every `design_tool/out/*/fea_check.json`, and a new dry ring at ro 28
(`out/dry_ro28/`: the search held at ro 28, one set of 5 lobes, 8.2–8.4 mm bodies, all 11 caps), checked with
`cam_fea_check.py`.

**FEA of the ro 28 dry ring.** 11 of 11 lock; first yield 1.25–1.42× the design torque.

**What the new points show.** k = f / R_eff at 22.6° by ring radius:

| ro | runs | k |
|---|---|---|
| 28 | 11 | 1.217 |
| 32 | 8 | 1.197 |
| 37 | 11 | 1.147 |

About −0.6 % per mm of ring radius. At 7° there is no such trend (k 1.82–1.85 from ro 27 to 38), so R_eff alone
captures the ring size there. A likely reason is that on steep lobes the contact sits further out on a longer lobe,
which bends more on a bigger ring; we have not checked that. The fix is one cross term that is zero at 7°:

k = 2.125 − 0.0416 α − 0.00052 (α − 7)(ro − 32)

Fitted by least squares on the mean k of each (0.5° angle, 1 mm ring) group, so the ~230 lotion runs do not
outweigh the 30 dry ones.

| | linear k(α) | with the cross term |
|---|---|---|
| all 281 runs, rms | 2.0 % | 1.8 % |
| dry (30 runs), rms / worst | 3.0 % / −5.5 % | 1.6 % / −2.4 % |
| lotion (227 runs), rms | 1.8 % | 1.8 % |

Against the three FEA checks, the law (now fitted with them) predicts −4.1 to +2.4 % (dry ro 37), −2.6 to +1.0 %
(dry ro 28) and −2.0 to +0.2 % (lotion ro 38). These are in-sample, but before the ro 28 runs were added, the old
law was already 2–6 % conservative on all 11 of them, so they were a real test of the trend.
Figure: `figures/contact_law.png` (right panel now colored by ring radius).

**What the designer does with it.**
- The rules rings (ro 32, where the term is zero) are unchanged: dry 9.0 mm and 11 of 11; lotion 3 caps.
- Dry search: now ro 35 (spare 0.3 mm) instead of ro 37 (0.59 mm). A bigger ring helps less on steep lobes than
  the old law said. The checked rings at ro 28 and ro 37 both pass, and the 41 mm-plate rules ring is still the
  one to print for dry.
- Lotion, 16 mm lobes: same ring (ro 38, same sets and lobe counts); set A comes out at 15.5 mm instead of 15.4 mm
  because k at 7.1° moved down 0.15 %. The built 15.4 mm ring passed FEA at 1.16×, so it is kept.
- Lotion, 15 mm lobes: 6 caps instead of 7. The 7th only fit by 0.01 mm before, so this is a knife edge, not a change
  in what is buildable; use 16 mm lobes.

**Next.**
- Print the 16 mm lotion ring (`design_tool/out/search_lotion_h16/`) and test with lotion.
- The 13.75° group still has 3 runs, all at ro 32.

## A 3D interference check on the built cam rings (`cad/check_ring_assembly.py`)

**Why.** Every check so far was 2D (`cam_ring.plan()`, the designer's post clearance) or on one lobe (FEA). Nothing
loaded the STEP files that get printed and put them together.

**What it does.** For each lobe set in a `design.json`, it poses the set's lobes on their pivots touching the cap
(as `cam_ring.assembly()` does) at both ends of the band and at every served cap. Then, solid against solid:
lobe vs neighbouring lobe (gap and overlap volume), lobe vs posts and lever rib (gap), lobe vs top and bottom plates
(overlap), lobe vs cap (overlap). It passes if no overlap exceeds 0.05 mm³ and every gap is at least 0.5 mm.

    PY=../../fenicsx-sim/env/bin/python
    $PY cad/check_ring_assembly.py design_tool/out/search_lotion_h16

It is slow: about 80 CPU-minutes for a 3-set ring (most of it in OpenCascade distance calls; cropping the plates
to each lobe saved only 14 %). Run it once per ring before printing, in the background.

**What it found.** On the 16 mm lotion ring, the one marked to print next, set B failed at all 4 cap sizes: the
lobes touched a spacer post (gap 0) and cut 28.8 mm³ into it. Sets A and C passed.

Cause: `opener_designer.place_posts()` gives the post angle measured from the first pivot (which is at 90°), while
`cam_ring.posts()` takes it from +x. So the CAD put every post 90° away from where the designer had checked it.
With 4 posts that is the same pattern (90 is a multiple of 360/4), so the dry rings were fine. With 3 posts (all
lotion rings) and 5 or 6 it is not.

Fix: `build_cad` and `cam_ring_gif.py` now pass `90 + post_ang`. `cam_ring.py` is unchanged (its default ring
and the gifs use absolute angles). The three 3-post rings were rebuilt from their existing `design.json` (not
re-searched, so the FEA-checked lobe heights stand); only top and bottom changed, the lobes are identical.

| ring | posts | poses | before the fix | after: min lobe-lobe / lobe-post gap |
|---|---|---|---|---|
| `search_lotion_h16` (to print) | 3 | 12 | 8 of 12 (set B into a post) | 12 of 12; 3.9 / 2.1 mm |
| `lotion_S6` | 3 | 12 | not run | 12 of 12; 4.0 / 2.4 mm |
| `test12_lotion` | 3 | 6 | not run | 6 of 6; 4.3 / 0.6 mm |
| `test12_dry` | 4 | 11 | (not affected) | 11 of 11; 2.6 / 2.8 mm |

The post-lobe gaps after the fix match the designer's 2D `clearance_mm` (2.11 mm for h16), so the 2D check is
right once the angles agree. `test12_lotion` is the tightest (0.62 mm at a 27.5 mm cap); it is a test ring, not
one to print. Results: `design_tool/out/*/assembly_check.json`.

Side note: after a reboot, iCloud had offloaded some of the repo's STEP files and the fenicsx environment
(`ls -lO` shows `dataless`); Python then hangs on import with no output. Reading the files back (`cat`) or
`git show HEAD:path > path` fixes it.

**Next.**
- Print the 16 mm lotion ring (`design_tool/out/search_lotion_h16/`, rebuilt) and test with lotion.
- Have `opener_designer` run this check after `build_cad` (now it is a separate step).
