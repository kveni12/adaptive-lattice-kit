# Cam ring: first print and go/no-go test

The goal is to find out, cheaply, whether the twist-to-grip ring (`cad/cam_ring.py`) actually opens real caps, before more simulation or deck work. Print it once, run the six checks below on three containers, and fill in `tests/t7_camring.csv`.

## Print

| File (`cad/out/`) | Qty | Orientation | Settings |
|---|---|---|---|
| `cam_lobe.stl` | 3 | flat, as exported (chamfered edge down) | **100 % infill**: the lobe edge carries the grip |
| `cam_top.stl` | 1 | as exported: plate on the bed, posts and palm post up | 30 % infill, 4 walls |
| `cam_bottom.stl` | 1 | as exported: nut pockets down | 30 % infill, 4 walls |

- **Material and settings:** PLA, 0.4 mm nozzle, 0.2 mm layers, no supports.
- **Time and cost:** see `print_estimate` in `cad/out/cam_ring_summary.json`. That is an estimate from part volume because no slicer is installed. Put the slicer's numbers in `tests/t6_print.csv`.
- **Lobe holes:** if the lobes bind on the pins, drill the holes out to 3.1 mm.

## Hardware

- **Lobe pins:** 3 × M3 × 30 screws with nuts. A smooth 3 mm dowel pin is better than a threaded screw if you have one.
- **Bottom plate:** 3 × M3 × 16 screws through it, self-tapping into the posts.
- **Springs:** not needed for the first test. Push each lobe onto the cap with a finger (step 2 below). If the lock works, add small elastic bands or torsion springs (about 0.4–0.5 mm wire, 5.5 mm outside diameter). The spring leg goes in the hub slot and in the hole in the top plate.

## Containers

Use three containers from `containers.csv`:
- **C01:** 15 mm cap, dropper.
- **C06:** 24 mm cap, screw.
- **C11:** 35 mm cap, jar.

Stand each one in the stabilizer, or hold the body down on the table.

## Checks (on each container)

1. **Fit:** push the ring straight down over the cap. Record whether it seats with the lobes swinging open on their own (yes or no).
2. **Seat:** if the lobes did not touch the cap, push each one onto the cap with a finger.
3. **Dry lock:** push the palm post sideways, counter-clockwise seen from above. Hook the force gauge (or a luggage scale on a string) at the post.
   - Record the peak force and whether the cap turned or the lobes slid.
   - 3 repeats.
   - **Pass:** the cap turns every time, and the force is 22.2 N or less.
4. **Release:** twist back a little and lift. Record whether it comes off by hand without prying.
5. **Lotion:** spread 0.1 g of lotion on the cap and repeat step 3 three times. We expect a slip. Record the force at which it slips.
6. **Marks:** after about 20 dry opens on C06, photograph the cap and the lobe edges. Record any dents or polishing.

## What the result means

- **Fails the dry lock on any cap:** the 2D model missed something, for example a ribbed cap, a tapered cap or pin slop. Film it and look at where the lobe touches the cap.
  - Try a smaller angle α (`CamRingParams(alpha_deg=10)`).
  - If that still fails, stop and stay with the strap clamp.
- **Locks dry but marks caps:** add a 1 mm TPU pad on the spiral edge. Friction goes up and contact stress goes down.
- **Locks dry, slips with lotion:** expected. Next try TPU pads or a second set of lobes at α = 8° (FEA case 4).
- **Locks dry with no marks:** the concept works. Next steps are springs, a guard for the lobe tails, and the full 12-container test (`TEST_PROTOCOL.md` T2).
