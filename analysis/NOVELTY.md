# Novelty check: the adaptive lattice kit

Checked on 2026-10-20 against our corpus (`scripts/search.py`) and a web search for products, patents and research the corpus might miss.

**Verdict:** the novelty is **moderate and concentrated in two places**.
1. A lattice designed to fit many sizes yet transmit opening torque.
2. Measuring cosmetic opening forces against what weak hands can do.

Several other parts of the idea already exist and must be cited, not claimed.

## Claim by claim

| Part of our idea | Prior art found | Novel? |
|---|---|---|
| Accessible makeup grips / packaging | Tilt, Olay Easy Open Lid, Rare Beauty, Guide Beauty, ByStorm, Grace Beauty mascara grips, GrabAssure, Lancôme HAPTA, WPI student 3D-printed (PLA + TPU) brush | **No** |
| One grip fits many product sizes | **US 11517101 B2**, "Adaptive assisted grip apparatus" (Dropsy Redhead Designs, granted 2022): a compressible holder whose opening expands to fit lipstick, mascara and brushes, plus a wrist strap. It is sold as GrabAssure in S/M/L. HAPTA's adapter fits "most lipsticks." Universal multi-size jar openers are common. | **Partly.** Size-adaptive *holding* exists. Size-adaptive *opening* (transmitting torque) was not found. |
| Wings / levers to cut opening force | Olay's winged lid, lever jar openers, pump-lever patents (e.g. CA 2330823), the REMAP eye-drop lever, Douglas spray-pump handles | **No**, as a principle |
| Computational generation of 3D-printed adaptations | **Reprise** (Chen, Kim, Mankoff et al., UIST 2016) generates printable adaptations (grasp, pull) for everyday objects; GaTech parametric assistive grips; Thorsen 2023 | **No**, in general. Reprise makes one custom piece per object and does no force or torque analysis. |
| **Lattice that is compliant radially (fits 12–60 mm) but stiff in torsion (transmits torque)** | Only neighbours: lattice robot grippers that conform laterally (MELEGROS: 12.5–25 mm range), chiral metamaterials that couple compression and twist, and TPU lattice anisotropy studies. None for human-operated opening aids. | **Likely yes.** This is the core technical contribution. |
| **Measuring cosmetic opening forces against weak-hand capability** | Industry measures cap torque for **quality control** (Mecmesin lipstick pull-off and barrel torque; one nail-polish bottle maker specifies 0.55–0.65 N·m removal torque). Nothing published compares these values with human capability or guideline limits. | **Partly.** The measurements are known; the accessibility benchmark is new. |
| One kit covering opening, one-handed stability and pumping across many products | Pieces exist separately (above) | **Modest:** a new combination |

## What to change in the pitch

1. **Lead with the lattice.** The defensible claim is *"a computationally designed lattice whose stiffness differs by direction: it stretches to fit caps from 12 to 60 mm but is stiff in twist, so it can open things, not just hold them."* The Dropsy patent's foam holder grips by compressing and is not designed to transmit opening torque.
2. **Fix "never measured."** Say: *"Measured only for factory quality control, never against what weak hands can do."*
3. **Cite in the state of the art:** Reprise (computational adaptations), the Dropsy patent / GrabAssure (size-adaptive holding), and universal jar openers (size-adaptive opening for jars, but bulky and two-handed).
4. **Real numbers can replace the assumed 0.3 N·m example.** Industry QC specs (e.g. 0.55–0.65 N·m for a nail-polish cap) already sit near or above the weakest-5% capability (≈1.3 N·m wrist torque; much less through a small-cap pinch).
5. **Freedom to operate (not legal advice):** claim 1 of US 11517101 requires a wrist strap. A strapless, torque-transmitting lattice sleeve looks different, but check before any commercial use.

## Sources
- US 11517101 B2, Adaptive assisted grip apparatus: https://patents.google.com/patent/US11517101B2/en
- GrabAssure: https://www.mannpublications.com/mannabouttown/2025/02/21/dropsy-redhead-designs-introduces-its-grabassure-makeup-grip/
- Reprise (UIST 2016): https://make4all.org/portfolio/reprise/
- Grace Beauty grips: https://www.harpersbazaararabia.com/beauty/news/grace-beauty-brand-for-people-with-disabilities
- Lancôme HAPTA: https://www.lancome.ca/en/makeup/lips/hapta-adaptive-lipstick-applicator/01310-LAC.html
- WPI STEM II arthritis makeup brush: https://users.wpi.edu/~jfroment/stemii.html
- Universal jar openers (example): https://www.essentialaids.com/universal-easygrip-jar-opener.html
- Pump lever patent CA 2330823: https://brevets-patents.ic.gc.ca/opic-cipo/cpd/fra/brevet/2330823/sommaire.html
- REMAP eye-drop dispenser: https://remap.org.uk/?p=39695
- MELEGROS lattice gripper: https://arxiv.org/pdf/2509.20510
- TPU lattice anisotropy: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8433625/
- Chiral metamaterials for torsion: https://pure.seoultech.ac.kr/en/publications/design-and-analysis-of-three-dimensional-chiral-metamaterials-for/
- Mecmesin cosmetic torque/pull-off testing: https://archive.mecmesin.com/stories/CS63%20Cosmetic%20packaging%20pull%20off.pdf and https://archive.mecmesin.com/stories/CS136%20Nail%20Varnish%20Closure%20Removal%20Torque%20and%20Capping%20Check.pdf
