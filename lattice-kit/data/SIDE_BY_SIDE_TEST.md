# Side-by-side test: strap clamp + lattice liner vs designed cam ring

**Question:** which of our two opener designs actually works better on real containers?

On paper they split two ways:
- **Lotion:** the strap clamp holds more reliably, because its grip grows with the push.
- **Ease of use:** the cam ring wins, because it takes one motion and has no liner to push on.

This test settles it with measurements. Do it after the friction test (`FRICTION_TEST.md`), so the cam ring can be built from the measured μ. Record every pull in `tests/t9_compare.csv`, then run `python3 sim/compare_tests.py`.

This is a bench test. The team members are the only testers, so it is not human-subjects research. Tests with older users come later, after COUHES approval.

## The two devices

| | Strap clamp + liner | Cam ring |
|---|---|---|
| Print | `cad/out/handle.stl`, `strap.stl`, `liner_anm.stl` | `design_tool/out/<profile>/top.stl`, `bottom.stl`, `lobe_*.stl`, built with the measured μ: `opener_designer.py <profile> --cad` |
| Lotion version | strap printed 2.7 mm thick, or 15 mm nylon webbing (`data/lotion_design.csv`) | the designer's lotion lobe set, if it served the cap; otherwise mark "not served" |
| Where to push | palm pad, 70 mm from the cap axis (mark the spot) | palm post, 80 mm from the cap axis (or the lever length in design.json) |

Both devices use the same body stabilizer.

## Containers

These five span the size and height range:

| id | cap | why |
|---|---|---|
| C01 | 15 mm dropper | smallest cap |
| C03 | 20 mm dropper | the size the renders show |
| C06 | 24 mm screw cap | mid size, 15 mm tall |
| C09 | 30 mm screw cap | larger, high torque |
| C11 | 35 mm jar | largest cap, highest torque |

Close each container by hand to the same tightness every time: twist until it stops, with no extra force.

## Procedure

For each device, container and condition, do 3 repeats. Conditions: **dry**, and **lotion** (0.1 g spread on the cap). Alternate devices between repeats (A, B, A, B…) so practice doesn't favour whichever goes second.

1. **Fit time.** Start a stopwatch when you pick up the device. Stop it when the device is on the cap and ready to push. For the strap clamp this includes sliding the liner on and setting the strap holes. Record `fit_s`.
2. **Open.** Push at the marked spot with the force gauge (or a luggage scale on a short string loop), perpendicular to the lever, counter-clockwise from above. Record:
   - `opened`: whether the cap turned, yes or no;
   - `peak_N`: the peak force;
   - `slipped`: whether the device slid on the cap at any point, yes or no.
3. **Remove.** Time getting the device off the cap. Record `remove_s`.
4. **Marks.** After all repeats on a container, look at the cap. Record `cap_marks`: none, light or dent.
5. **Ease.** After each device–container–condition set, the tester rates ease from 1 (hard) to 5 (effortless). Record `ease_1to5`.

If the cap does not turn by 30 N, stop. Record `opened = no` and `peak_N = 30`.

## Sheet: `tests/t9_compare.csv`

| column | meaning |
|---|---|
| device | `strap` or `cam` |
| container_id | C01, C03, C06, C09 or C11 |
| condition | `dry` or `lotion` |
| rep | 1–3 |
| fit_s | seconds to fit |
| opened | `yes` or `no` |
| peak_N | peak push at the marked spot, in N |
| slipped | `yes` or `no` |
| remove_s | seconds to remove |
| cap_marks | `none`, `light` or `dent` (fill in on the last rep) |
| ease_1to5 | tester rating (fill in on the last rep) |
| notes | anything odd: strap re-routed, a lobe stuck, liner rolled |

## How the comparison is scored (`sim/compare_tests.py`)

For each device, and separately for dry and lotion, the script reports:

- how many container–condition pairs opened on every repeat;
- the median peak push, and how many pushes went over the 22.2 N palm guide;
- the median fit time and remove time;
- how many slips occurred, and how many caps were dented;
- the median ease rating.

**Verdict rule:**
1. A device **passes** a condition if it opens every container on all 3 repeats, with every push at or under 22.2 N, and dents no cap.
2. If only one device passes lotion, that device wins, because cosmetic caps are often slippery.
3. If both pass, or both fail, on lotion, the device with the lower median fit time wins, provided it passes dry.
4. The script prints which rule decided the result.
