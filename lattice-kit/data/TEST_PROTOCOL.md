# Bench test protocol: Adaptive Lattice Kit (strap-clamp version)

Fill the CSV sheets in `data/tests/` (the headers are there already), then run `python3 sim/analyze_tests.py`.
It prints pass or fail for each proposal target and writes `data/test_results.csv`.

## Equipment
- A digital force gauge (0–50 N, push/pull) or a luggage scale. For a torque gauge, a cheap cap torque tester or a torque screwdriver with a cap adapter works.
- Calipers, a kitchen scale (0.1 g) and a phone camera for video at 30 fps or more.
- Lotion: one standard body lotion, the same bottle for every test. Apply 0.1 g spread over the cap.
- All 12 containers from `data/containers.csv`. Fill in the product names there first.

## T0. Which way the handle pivots (do this first; it's the biggest open risk)
Fit the kit on the 20 mm and 35 mm containers. Push the grip slowly toward +Y (counter-clockwise from above). Film from above.
- **Record:** which jaw face stays in contact (+Y or −Y), whether the strap visibly tightens, and the handle angle at grip.
- **Pass:** it pivots on +Y and the strap tightens on both caps. If it pivots on −Y, stop and change the CAD (`tighten_if_pivot_on_minus_y` in `cad/strap_clamp.py`).
- **Sheet:** `tests/t0_pivot.csv`

## T1. Opening torque of each container (bare)
Close each container by hand as it came. Measure the peak opening torque 3 times.
- **Sheet:** `tests/t1_torque.csv`. This replaces `torque_est_nm` with `torque_open_nm` in `containers.csv`.

## T2. Opening force with and without the kit
- **Without:** push/pull gauge on a string wrapped around the cap. Record the force at the cap radius and convert it to torque.
- **With:** the gauge on the handle's palm pad, pushed perpendicular to the beam, 70 mm from the cap axis (mark the spot). Record the peak force when the cap breaks free.
- 3 repeats per container, dry. Then on C01, C05, C09 and C11, 3 repeats with lotion on the cap.
- **Targets:** push under 22.2 N (palm limit) and at least a 60% reduction in force. Also record whether it's under 11.1 N.
- **Sheet:** `tests/t2_force.csv`

## T3. Slip torque with lotion (μ_eff)
This is a belt-friction test of the liner on the cap. Use the 15 mm and 35 mm caps, coated with lotion. Fit the liner and wrap the strap with the handle removed, at the same wrap angle as in the kit (204° on 15 mm, 263° on 35 mm).
- Hang a known weight on the slack end (T2 = 2, 5 and 10 N).
- Turn the container with the torque gauge on its body until the liner slips. Record the slip torque.
- **Calculation:** the thick-liner capstan used by the design, τ = (T1 − T2) · r with T1/T2 = exp(μ · φ · R_cap / r). `analyze_tests.py` inverts that. r is the strap midline over the 3 mm liner, not the cap radius.
- **Target:** μ_eff at least 0.15, the lotion value the strap was sized for. A higher measurement means the sizing was conservative. The old 0.40 line is not the pass criterion.
- **Sheet:** `tests/t3_slip.csv`

## T4. Durability
Fit and remove the kit on the 15 mm and 35 mm caps 200 times each. Every 25 cycles, record the T2 force on C05, and look for cracks in the liner struts, strap holes and pegs.
- **Target:** more than 200 cycles with under 10% force change and no cracks.
- **Sheet:** `tests/t4_cycles.csv`

## T5. Pump topper
Measure the pump actuation force with a fingertip on the bare pump and with a palm on the topper (gauge under the palm pad), 5 repeats each.
- **Sheet:** `tests/t5_pump.csv`

## T6. Fabrication record
For each part, record the slicer's estimated time, the actual print time, the filament used (g) and any failures.
- **Sheet:** `tests/t6_print.csv`. Compare against `data/bom.csv`.
