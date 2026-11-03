# cad/: parametric CadQuery models of the kit

Units are mm. Each part is a `build(params)` function that takes a dataclass of defaults; you can also override fields as keyword arguments, for example `sleeve.build(n_theta=14, t=1.0)`. All parts are modelled in print orientation and are support-free (no downward-facing surface shallower than 45° from horizontal).

| File | What it does |
|---|---|
| `sleeve.py` | Adaptive lattice sleeve. `SleeveParams`, `plan()` (pure arithmetic: derived geometry and printability checks, after `bracket_robust.py`), `pattern()` (2D cut polygons in the unrolled plane, which the FEA unit cell can reuse), `build()`, `write_params()` |
| `stabilizer.py` | Body stabilizer cup. `StabilizerParams`, `build()` |
| `pump_topper.py` | Pump topper palm pad. `TopperParams`, `build()` |
| `build_all.py` | Builds all three parts with defaults and checks them (valid, single solid, sleeve wing tip at r_w). Writes STEP + STL to `out/`, `sleeve_params.json`, `out/summary.json` and PNGs to `../figures/`, then prints volume and mass |
| `sleeve_params.json` | Sleeve defaults plus derived lattice geometry (pitch, row pitch, hole sizes, band z-range). This is the input for the FEA step |

## Run

```bash
cd lattice-kit/cad
../../../fenicsx-sim/env/bin/python build_all.py        # about 15 s
../../../fenicsx-sim/env/bin/python sleeve.py           # one part only
```

## Sleeve (TPU)

The sleeve is a tube (bore 14, wall 3, height 15) with a **re-entrant (bow-tie) honeycomb** cut radially through the wall:

- Rows alternate by half a cell so the inclined ribs of neighbouring rows nest. This gives continuous zig-zag hoop rings joined by short axial ribs.
- Hoop stretch opens the zig-zags (rib bending, so it is compliant).
- The top and bottom edges are zig-zags, not solid rims, so nothing stiff runs around the circumference.
- Every cut is a ruled loft whose side faces are radial planes, so struts get thicker toward the outside. `t` is the minimum thickness, at the bore.
- The bore ribs are 0.5 mm axial bars on the axial lattice ribs.

The two wings (r_w = 30 at the tip) are fused to a solid outer pad one cell pitch wide. The pad is bonded to a whole cell column, so wing torque enters the lattice through that column.

| Param | Default | Meaning |
|---|---|---|
| `bore_d`, `height`, `wall` | 14, 15, 3 | rest bore (wall surface), band height, radial wall |
| `t` | 0.8 | strut thickness at the bore, must be ≥ 0.8 |
| `n_theta`, `n_z` | 12, 2 | cells around the circumference, cell rows |
| `theta_deg` | 50 | re-entrant rib angle from the hoop direction, must be ≥ 45 for support-free printing |
| `skew_deg` | 0 | chiral shear of the whole pattern; turns the axial ribs into helices |
| `r_w`, `wing_w`, `pad_t`, `pad_cells` | 30, 5, 2, 1 | wing tip radius, wing thickness, pad thickness, pad arc in cell pitches |
| `bore_ribs`, `rib_h`, `rib_w` | True, 0.5, 0.8 | internal grip ribs |

`plan()` refuses combinations that are not printable, with a readable message:

- t < 0.8
- θ < 45°
- a hole clear height or width under 0.8 mm
- a skew that makes an inclined rib shallower than 45°

Examples: `n_theta=12, n_z=3` is too short, and `theta=60` at n_z=2 is too short. Use n_theta=16 for n_z=3.

## Stabilizer (PLA)

The stabilizer is a cup for a container body. Its main parameter is `body_d`: default 35, and it builds over 20 to 50.

- Bore = body_d + 0.6 clearance, with 6 crush ribs of 0.5 mm that take up the clearance.
- 3 mm wall and a 28 mm total height.
- A 14 mm foot flange, 5 mm thick, with a chamfered top, so it sits on the table.
- Half-round vertical grip ribs around the outside.
- A U-shaped finger notch in the rim, and a push-out hole in the floor.

## Pump topper (TPU)

The topper is modelled in print orientation: the palm face is flat on the bed, and the part is flipped for use.

- **Palm pad:** 45 mm, 3 mm thick.
- **Socket:**
  - Bore = act_d − 0.2 (press fit), with a 45° entry chamfer and a 0.4 mm snap bead (45°/45°).
  - Depth = act_h − 1.
  - A full-depth 5 mm slot for the pump's side spout.
- **Supports:** a 45° conical gusset at the socket root and 6 radial stiffening ribs.

## Notes / limits

- **Rendering:** the reference `breprender.py` needs numba, which the fenicsx env does not have. `build_all.render()` reproduces the same look in pyvista offscreen: per-face tessellation, B-rep edges drawn as dark lines, and a Z-up camera.
- **Masses:** sleeve and topper are reported as solid TPU, which is typical for flexible lattices. The stabilizer's 20% infill mass is a rough estimate: 1.2 mm of skin under all surface area plus 20% of the core. Use the slicer for real numbers.
- **Range:** going from a 14 mm bore to a 35 mm cap is 150% hoop strain. `../../proposal/simulation_brief.md` suggests size bands. Here the band is set by `bore_d`.
