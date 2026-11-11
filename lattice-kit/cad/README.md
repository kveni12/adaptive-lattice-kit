# cad/: parametric CadQuery models of the kit

Units are mm. Each part is a `build(params)` function that takes a dataclass of defaults; you can also override fields as keyword arguments, for example `sleeve.build(n_theta=14, t=1.0)`. All parts are modelled in print orientation and are support-free (no downward-facing surface shallower than 45° from horizontal).

The kit's torque path is now a **strap-wrench clamp** with the lattice sleeve as a **liner** under the strap. The reason is the tier-1 FEA (`../sim/unitcell_sweep.py`, `../FINDINGS.md` §6): a passive stretch sleeve cannot both grip a 15 mm cap and stretch to fit a 35 mm one. With the strap wrench, grip pressure scales with the push on the handle.

| File | What it does |
|---|---|
| `sleeve.py` | Lattice liner or sleeve. `SleeveParams`, `plan()` (pure arithmetic: derived geometry and printability checks), `rhombic_polygons()` / `pattern()` (2D cut polygons for the FEA), `build()`, `write_params()` |
| `strap_clamp.py` | Strap-wrench clamp. `ClampParams`, `plan()` (layout, strap path lengths, hole positions, self-tightening check), `build_handle()`, `build_strap()`, `assembly()` (display only) |
| `stabilizer.py` | Body stabilizer cup. `StabilizerParams`, `build()` |
| `pump_topper.py` | Pump topper palm pad. `TopperParams`, `build()` |
| `build_all.py` | Builds liner, winged sleeve, handle, strap, stabilizer and pump topper, and checks each is a valid single solid (wing tip at r_w = 30 for the winged sleeve). Writes STEP + STL to `out/`, `sleeve_params.json`, `out/summary.json` and PNGs to `../figures/`, then prints volume and mass |
| `sleeve_params.json` | Liner defaults plus derived lattice geometry (input for the FEA steps) |

## Run

```bash
cd lattice-kit/cad
../../../fenicsx-sim/env/bin/python build_all.py        # a few minutes, mostly rendering
../../../fenicsx-sim/env/bin/python strap_clamp.py      # layout numbers + handle/strap checks
../../../fenicsx-sim/env/bin/python sleeve.py           # liner only
```

## Liner / sleeve (TPU)

### Rhombic cell (default)

`cell="rhombic"` is the default and uses the same geometry as `sim/unitcell_sweep.py build_mesh()`:

- Grid vertices sit at `(i·w, j·hz)`, with an extra vertex at each cell centre.
- Each cell has 4 struts of width `t`, from its corners to its centre.
- `w = 2π·r_mid / n_theta`, with the circumference taken at **mid-wall** as in the FEA; `hz = H / n_z`.
- There are no hoop-running members and no rims. Hoop stretch only bends the struts, while θz shear stretches them.

The cuts are ruled lofts with the grid scaled with radius but `t` held constant, so every strut is `t` wide through the whole 3 mm wall. The bottom edge stands on V-feet about 0.93 mm wide.

Defaults match the FEA suggestion and are printable as-is:

- n_theta = 12, n_z = 2, t = 0.8
- Strut angle 59.3° from hoop, which is ≥ 45°, so there are no overhangs.
- Smallest diamond opening at the bore is 2.49 mm, which is ≥ 0.8.

`plan()` refuses n_z = 4 at n_theta = 12 (struts at 40°). Use more cells or fewer rows.

### Re-entrant cell and wings

`cell="reentrant"` keeps the earlier bow-tie honeycomb, with its `theta_deg`, `skew_deg` and bore-rib options.

- `wings=False` (default) gives the plain liner used in the kit.
- `wings=True` builds the earlier winged sleeve: two solid wings to `r_w = 30` on one-pitch outer pads.

| Param | Default | Meaning |
|---|---|---|
| `cell` | `"rhombic"` | `"rhombic"` or `"reentrant"` |
| `wings` | False | add the two torque wings |
| `bore_d`, `height`, `wall` | 14, 15, 3 | rest bore, band height, radial wall |
| `t` | 0.8 | strut width, must be ≥ 0.8 |
| `n_theta`, `n_z` | 12, 2 | cells around the circumference, cell rows |
| `theta_deg`, `skew_deg`, `bore_ribs` | 50, 0, True | re-entrant only |
| `r_w`, `wing_w`, `pad_t`, `pad_cells` | 30, 5, 2, 1 | wings only |

## Strap clamp

### Handle (PLA)

The handle prints on its flat side; its 21 mm thickness is the Z axis when printing. In use, the frame is the top view with the cap axis at the origin for the reference 20 mm cap, and the handle lies along +X.

| Feature | Detail |
|---|---|
| **V-jaw** | Half-angle 55°, 18 mm flanks. The +Y flank presses the strap onto the liner; the −Y flank bears on the liner directly. Caps from 15 to 35 mm (+ 2 × 3 mm liner) all seat in the V. The cap centre moves along X with size, so the lever from the cap axis is **67.0 / 70.0 / 79.2 mm** for 15 / 20 / 35 mm caps at `L_handle = 70`. |
| **Grip end** | A 22 mm diameter paddle centred at `L_handle`. Default 70; the valid range 30–70 all builds. |
| **Beam** | 16 mm deep in the push direction, 21 mm thick. At the 25 N design push (`F_design`), bending stress is **1.0 MPa** at the beam root and **5.1 MPa** at the tail tunnel, where only the floor and roof of the section are left. |
| **Anchor (fixed end)** | A slot cut into the V apex (open at the top), with a T-bar pocket behind it. The strap leaves the apex and runs out along the +Y flank onto the liner. |
| **Free end** | The strap comes off the bottom of the cap, rides over the −Y jaw tip, and lies along the head's straight lower face. There, 2 blade pegs (2.2 × 8 mm, pointed 45° top and bottom, 8 mm apart) engage 2 of its holes. The tail tucks through a slot (tunnel) in the beam with a 45° peaked roof. |
| **Opening action** | Push the grip toward +Y (counter-clockwise from above). |

### Strap (TPU)

The strap prints flat: 15 × 2.5 mm, 155 mm long.

- **T-bar end:** a 5 mm bar with a 45° roof, for the anchor.
- **Adjustment holes:** 21 stadium-shaped holes (2.6 × 8.6 mm) at 4 mm pitch, covering 15–35 mm caps (+ liner). The web between holes is 1.4 mm, and two pegs share the load.

### Wrap angle

Because the anchor leaves from the V apex, the strap covers the +Y flank side of the cap as well as the far side. Wrap angle against cap diameter (`plan()["wrap_table_deg"]`):

| Cap (mm) | 15 | 18 | 20 | 22 | 24 | 28 | 30 | 32 | 35 |
|---|---|---|---|---|---|---|---|---|---|
| Wrap (°) | 204.5 | 216.2 | 223.4 | 230.2 | 236.6 | 247.8 | 252.7 | 257.2 | 263.1 |

Before this change the wrap was 126 / 168 / 259° at 15 / 20 / 35 mm.

### Geometric assumptions (checked in `plan()`)

**Self-tightening.** When the grip is pushed, the handle pivots about the **+Y jaw contact**. The strap attachments (apex and −Y jaw tip) then pull the loop open. `plan()` refuses any layout where this rate is ≤ 0 for a cap in the table. Defaults: **+22.4 / +24.6 / +24.4 mm of strap per radian** at 15 / 20 / 35 mm.

If the handle instead pivoted on the −Y contact, the rate would be +3.1 at 15 mm and negative from 20 mm up (−0.8 at 20 mm, −12.0 at 35 mm). `plan()` reports this as `tighten_if_pivot_on_minus_y`. A bench test should confirm which contact carries the load.

**Seating.** The V seats the cap on the mean radius, R_liner + strap_t / 2, because one flank presses the strap and the other presses the liner.

**Strap length.** Path lengths assume a taut strap following straight tangents and the wrap arc, with the strap centreline at the liner radius + t/2. Hole positions are therefore ±2 mm approximate; TPU stretch takes up the rest.

**Strength (estimates).**
- Blade pegs: about 10 MPa in PLA at 30 N each.
- Beam: see the table above.
- Strap: thickness is now 2.5 mm for margin (it was up to 7.8 MPa against an 8 MPa limit at 2 mm).

## Stabilizer (PLA)

The stabilizer is a cup for a container body. Its main parameter is `body_d`: default 35, and it builds over 20 to 50.

- Bore = body_d + 0.6 clearance, with 6 crush ribs of 0.5 mm.
- A wide foot flange so it sits on the table.
- Half-round grip ribs around the outside.
- A finger notch in the rim and a push-out hole in the floor.

## Pump topper (TPU)

The topper is modelled in print orientation: the palm face is flat on the bed, and the part is flipped for use.

- **Palm pad:** 45 mm.
- **Socket:**
  - A press-fit socket (bore = act_d − 0.2).
  - A 45° entry chamfer and a 0.4 mm snap bead.
  - A full-depth 5 mm slot for the side spout.
- **Supports:** a 45° gusset at the socket root and 6 radial ribs.

## Notes / limits

- **Rendering:** the reference `breprender.py` needs numba, which the fenicsx env does not have. `build_all.render()` reproduces the same look in pyvista offscreen and also accepts `[(shape, colour), ...]` for the assembly.
- **Assembly render:** the liner is drawn at its fitted size (bore = 20 mm) on the dummy cap. The strap is drawn as a schematic wrapped band.
- **Masses:** TPU parts are reported as solid. PLA parts are reported both solid and as a rough 20% infill estimate: 1.2 mm of skin under all surface area plus 20% of the core. Use the slicer for real numbers.

## Camming ring (`cam_ring.py`, `cam_ring_build.py`)

This is the twist-to-grip alternative to the strap clamp. The lobe shape is exactly the one the FEA checked: `../sim/twist_grip/cam_geom.Lobe`, a log spiral with α = 13.75° on pivots at ro = 32 mm. The FEA results are in `../sim/twist_grip/README.md`.

| Part | Count | Print | Solid PLA |
|---|---|---|---|
| `cam_lobe` (34 × 22 × 15 mm) | 3 | flat, with the 2 mm lead-in chamfer down | 8.6 g each |
| `cam_top`, OD 82 mm plate with 3 posts and the palm lever (93 × 122 × 28 mm) | 1 | plate on the bed, posts and palm post up | 30.2 g at 30 % infill |
| `cam_bottom`, OD 82 mm plate with M3 nut pockets | 1 | flat | 17.9 g |

Estimated total (lobes solid, plates at 30 %): 71 g, about 2.8 h and $2.18 of PLA, from part volume (no slicer). For the first print-and-test plan, see `../data/CAMRING_TEST.md`. Hardware is 3 × M3 × 30 pins (screw plus nut), 3 × M3 screws into the posts, and 3 small torsion springs or elastic bands.

**Use:** push the ring down over the cap. The chamfer lets the cap push the lobes open. Then twist counter-clockwise; the grip rises with the twist. Twist back and lift to remove it.

`plan()` checks, with every lobe posed on caps from 15 to 35 mm:

- **Lobe swing:** the lobes rotate 121° across the range.
- **Posts:** they clear every lobe pose by at least 7.0 mm. They sit at r = 34 mm, 37° past each pivot; this spot was found by scanning the swept area.
- **Lobe to lobe:** the closest gap between lobes is 9.1 mm.
- **Bores:** both plates have a 38 mm bore, so dropper bulbs and pump heads fit through.
- **Height:** the ring is 23.6 mm tall.

Open issues:
- **Lobe overhang:** on caps above about 28 mm the lobe tails swing out to r = 53 mm, which is 12 mm past the plate edge. Either grow the plates to about OD 112, or shorten the spiral's 10° end margins.
- **Hand force:** fixed with a palm lever. The top plate carries an arm to a 24 mm palm post 80 mm from the cap axis. At the design torques the user pushes the post sideways with 7.5, 15.5 and 21.8 N on 15, 25 and 35 mm caps, all under the 22.2 N palm guide. Arm root stress at 22.2 N is 10.8 MPa. The rib under the arm starts at r = 57 mm, 3.5 mm outside the lobe sweep.
- **Springs:** the torsion spring size is a placeholder (about 0.4–0.5 mm wire, 5.5 mm OD, roughly 5–50 N·mm preload). Pick a stock spring and resize the counterbore.
- **Cap height:** the FEA assumed the full 15 mm of lobe touches the cap. On a shorter cap the contact stress rises in proportion.

Renders: `../figures/slide_camring_cap15|25|35.png` (same camera and scale) and `slide_camring_top15|35.png` (top plate hidden).
