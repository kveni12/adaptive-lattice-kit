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
../../../fenicsx-sim/env/bin/python build_all.py        # about 1.5–4 min, mostly rendering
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
| **V-jaw** | Half-angle 55°, 16 mm flanks. It bears directly on the liner. Any cap from 15 to 35 mm (+ 2 × 3 mm liner) seats in the V at two contact lines. The cap's centre moves along X with size, so the lever from the cap axis is **47.0 / 50.0 / 59.2 mm** for 15 / 20 / 35 mm caps at `L_handle = 50`. |
| **Grip end** | A 22 mm diameter paddle centred at `L_handle`. Valid range is 30–70; all of them build. |
| **Anchor (fixed end)** | A T-bar pocket open at the top, behind a slot in the head's +Y front face just above the jaw tip. The strap's T-bar drops in from above and cannot pull out through the slot. |
| **Free end** | The strap rides over the −Y jaw tip onto the straight lower face of the head. There, 2 blade pegs (2.2 × 8 mm, pointed 45° top and bottom, 8 mm apart) engage 2 of its holes. The tail tucks through a slot (tunnel) in the beam with a 45° peaked roof, which keeps the strap on the pegs. |
| **Opening action** | Push the grip toward +Y (counter-clockwise from above). |

### Strap (TPU)

The strap prints flat: 15 × 2 mm, 135 mm long.

- **T-bar end:** a 5 mm bar with a 45° roof, for the anchor.
- **Adjustment holes:** 20 stadium-shaped holes (2.6 × 8.6 mm) at 4 mm pitch, covering 15–35 mm caps (+ liner), so the tightest usable fit is within half a pitch.

### Geometric assumptions (checked in `plan()`)

**Self-tightening.** When the grip is pushed, the handle pivots about the **+Y jaw contact**. The −Y leg's attachment then moves away from the cap faster than the +Y anchor moves toward it. `plan()` computes the net rate and refuses layouts where it is ≤ 0. Defaults: **+9.7 / +12.9 / +13.7 mm of strap per radian** of handle rotation for 15 / 20 / 35 mm caps. Any slack is taken up within a few degrees of handle swing.

**Wrap angle.** The wrap is short for small caps: **126° / 168° / 259°** for 15 / 20 / 35 mm, because both attachments sit close to the jaw. It still self-tightens (see above), but the capstan gain on small caps is modest. If small caps slip, move the anchor further back along +Y.

**Strap length.** Path lengths assume a taut strap following straight tangents and the wrap arc, with the strap centreline at the liner radius + 1 mm. For 35 mm caps the jaw tip lies inside the strap's wrap radius, so the strap is assumed to leave the liner at the tip. Hole positions are therefore ±2 mm approximate; TPU stretch takes up the rest.

**Strength.**
- Blade pegs: about 10 MPa in PLA at 30 N each.
- Beam section at the tail slot: about 5–10 MPa at a 20–40 N push for `L_handle = 50`, and about 18 MPa at 40 N for `L_handle = 70`.
- Strap: the web between holes is 1.4 mm (TPU). Two pegs share the load.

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
