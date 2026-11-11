# Helix sleeve screen (`helix_screen.py`)

**Question:** can a printed lattice sleeve with helical struts grip a cap by capstan action when its top collar is turned? The aim was to make the lattice itself grip, which the passive stretch sleeve could not do (FINDINGS §6).

**Verdict:** no-go as a TPU lattice. With lotion it fails at every geometry. Dry, it works only with stiff band material, and then it is a coiled strap wrench rather than a lattice.

## Model

The struts wrap the cap as helices. Their tops are fixed to a collar that the user turns, and their tails are free. A light elastic pre-squeeze of pressure p0 presses each strut onto the cap. Friction along the wrap then multiplies that pre-squeeze, as on a capstan:

    T_top = p0 b r (exp(mu theta) - 1),   capacity C = n p0 b r^2 (exp(mu theta) - 1)

- **Pre-squeeze is required.** With p0 = 0 the capacity is zero, because a free tail carries no tension for the capstan to multiply.
- **Strut length is fixed.** On larger caps the helix unwinds: k = k0 · 15 / d turns. That is how one sleeve fits every cap size.
- **Strut width and cap height** limit the wrap to n·k0 ≤ 3.3 turns on a 12 mm tall cap.
- **Design torque** is 1.5 × the planning torque, as in the other screens.
- **Pre-squeeze benchmark:** a lattice that still fits caps from 15 to 35 mm gives at most about 17 kPa.

## Results (`helix_screen.csv`, `helix_screen_summary.json`)

Best layout: one strut wound 3.3 turns on the 15 mm cap, which unwinds to 1.4 turns on the 35 mm cap.

| | 15 mm cap | 35 mm cap | Verdict |
|---|---|---|---|
| Dry: p0 needed | 0.1 kPa | 22.5 kPa | 10 of 11 caps within 17 kPa |
| Lotion: p0 needed | 166 kPa | 678 kPa | 0 of 11; 10–40× too high |
| Strut tension at top | 80 N | 99 N | |
| TPU strut (3 × 1.2 mm) | strain 109 %, collar wind-up 125° dry / 417° lotion | | over the 30 % limit |
| Nylon band (0.6 mm, the bending limit on a 15 mm cap) | collar wind-up 4° dry | | stress about 55 MPa, near nylon's yield |

## Why it fails

- **Lotion:** the capstan factor exp(μθ) is only 4–22 at μ = 0.15. All of the grip must then come from pre-squeeze, which is the same wall the stretch sleeve hit.
- **TPU struts:** the full opening torque runs through the strut as roughly 100 N of tension. TPU stretches far too much under that load.
- **What does work:** a single stiff band, dry, is a coiled strap wrench. That is a known tool and adds nothing over the strap clamp.

Not modelled: fitting the sleeve (the helix has to unwind about 2 turns going onto a 35 mm cap) and contact FEA. Given the results above, neither was worth running.
