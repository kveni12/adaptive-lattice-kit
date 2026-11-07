"""Build closures.csv from values transcribed from sources actually viewed (2026-11-07)."""
import csv, sys
from pathlib import Path

OUT = Path(sys.argv[1])
ACC = "2026-11-07"
K = 0.113  # N·m per in-lb
KB = "accessible-cosmetic-packaging/"  # local paths are relative to the compdesignandfab folder

rows = []
def add(size, finish, ctype, qty, lo, hi, orig, ctx, stype, title, src, loc, notes="", unit_in="in-lb"):
    if unit_in == "in-lb":
        vlo, vhi, unit = round(lo * K, 3), round(hi * K, 3), "N·m"
    elif unit_in == "N·m":
        vlo, vhi, unit = lo, hi, "N·m"
    else:  # ratio
        vlo, vhi, unit = lo, hi, "ratio"
    rows.append(dict(closure_size_mm=size, neck_finish=finish, closure_type=ctype, quantity=qty,
                     value_low=vlo, value_high=vhi, unit=unit, value_original=orig, context=ctx,
                     source_type=stype, source_title=title, source_url_or_file=src,
                     source_locator=loc, accessed=ACC, notes=notes))

def rng(s):
    a, b = [float(x) for x in s.replace(" ", "").split("-")] if "-" in s else (float(s), float(s))
    return a, b

CT = "continuous-thread"
APP, REM, RAT = "application_torque", "removal_torque", "removal_to_application_ratio"

# 1. Plastic Bottle Corporation, Torque Guidelines for Capping Bottles (SPI/PBI table)
pbc_t = "Plastic Bottle Corporation - Torque Guidelines for Capping Bottles"
pbc_u = "https://img1.wsimg.com/blobby/go/7dfe0419-d7e6-4aaf-a141-37aaa5ab755a/downloads/Technical%20-%20Torque%20Guidelines%20for%20Capping%20Bott.pdf?ver=1709562317902"
for s, v in [(13, "5-9"), (15, "5-9"), (18, "7-10"), (20, "8-12"), (22, "9-14"), (24, "10-18"),
             (28, "12-21"), (30, "13-23"), (33, "15-25"), (38, "17-26")]:
    lo, hi = rng(v)
    add(s, "", CT, APP, lo, hi, f"{v} inch-pounds", "generally accepted hand application torque under controlled conditions, by neck finish identity",
        "industry_guide", pbc_t, pbc_u, "p.1, table 'Neck Finish Identity / App. Torque (inch-pounds)'",
        "Same values as the SPI/PBI 20-1982 table reproduced by O.Berk and Reliable Caps")
add("", "", CT, RAT, 0.40, 0.80, "approximately 40-80% of hand application torque", "immediate removal torque vs hand application torque",
    "industry_guide", pbc_t, pbc_u, "p.1, NOTE under table", "Immediate (not 24 h) removal", unit_in="ratio")

# 2. O.Berk - How To Make Sure Your Cap Is Tight Enough?
ob_t = "O.Berk - Quick Question Monday: How To Make Sure Your Cap Is Tight Enough?"
ob_u = "https://www.oberk.com/packaging-crash-course/quick-question-monday-how-to-make-sure-your-cap-is-tight-enough"
for s, a, r in [(13, "5-9", "3-5"), (15, "5-9", "3-5"), (18, "7-10", "3-5"), (20, "8-12", "4-6"), (22, "9-14", "4-6"),
                (24, "10-18", "4-11"), (28, "12-21", "5-12"), (30, "13-23", "6-14"), (33, "15-25", "6-15"), (38, "17-26", "7-16")]:
    lo, hi = rng(a)
    add(s, "", CT, APP, lo, hi, f"{a} inch-pounds", "common closure application torque by neck finish (mm), CT caps",
        "industry_guide", ob_t, ob_u, "table 'Common Closure Application Torque Chart', Application Torque column")
    lo, hi = rng(r)
    add(s, "", CT, REM, lo, hi, f"{r} inch-pounds", "common closure removal torque by neck finish (mm), CT caps",
        "industry_guide", ob_t, ob_u, "table 'Common Closure Application Torque Chart', Removal Torque column",
        "Timing of removal not stated in the table; article text says removal is checked 24 h after application")
add("", "", CT, RAT, 0.40, 0.60, "removal torque should be between 40 to 60% of the application torque", "removal torque 24 h after application vs application torque",
    "industry_guide", ob_t, ob_u, "section 'Removal Torque, the other half of the equation'", "", unit_in="ratio")

# 3. Vision Packaging - Closure Torque Chart
vp_t = "Vision Packaging - Closure Torque Chart"
vp_u = "https://visionpackaging.com.au/pages/closure-torque-chart"
for s, a, r in [(13, "8", "3.2-4.8"), (15, "5-9", "2-5.4"), (18, "7-10", "2.8-6"), (20, "8-12", "3.2-7.2"), (22, "9-14", "3.6-8.4"),
                (24, "10-18", "4-10.8"), (28, "12-21", "4.8-12.6"), (33, "15-25", "6-15"), (38, "17-26", "6.8-15.6")]:
    lo, hi = rng(a)
    add(s, "", CT, APP, lo, hi, f"{a} in.lb", "application torque range by cap size",
        "industry_guide", vp_t, vp_u, "table 'Closure Torque Chart', Application Torque Range column",
        "13 mm given as a single value" if s == 13 else "")
    lo, hi = rng(r)
    add(s, "", CT, REM, lo, hi, f"{r} in.lb", "removal torque range by cap size",
        "industry_guide", vp_t, vp_u, "table 'Closure Torque Chart', Removal Torque Range column",
        "Values equal 40-60% of the application range (computed by the supplier, not measured)")
add("", "", CT, RAT, 0.40, 0.60, "removal torque should be between 40-60% of the application torque", "removal torque (ideally ~24 h after capping) vs application torque",
    "industry_guide", vp_t, vp_u, "text beside 'Closure Torque Chart'", "", unit_in="ratio")

# 4. The Cary Company - Torque Guide
cy_t = "The Cary Company - Torque Guide"
cy_u = "https://www.thecarycompany.com/torque-guide"
for s, p, g in [(15, "7-9", "6-9"), (18, "8-10", "7-10"), (20, "10-12", "8-12"), (22, "11-14", "9-14"), (24, "12-15", "10-15"),
                (28, "13-17", "11-17"), (33, "16-20", "13-20"), (38, "19-23", "15-23")]:
    for mat, v in (("plastic", p), ("glass", g)):
        lo, hi = rng(v)
        add(s, "", CT, APP, lo, hi, f"{v} inch pounds", f"general application torque, cap on {mat} container",
            "industry_guide", cy_t, cy_u, f"'General Application Torque Chart', {mat.title()} Container column",
            "Identical table published by eBottles (ebottles.com, 'Application and Removal Torque Guidelines') and, for most sizes, MJS Packaging")
add("", "", CT, RAT, 0.40, 0.60, "removal torque is 40% to 60% of the application torque", "removal torque after ~24 h settling vs application torque",
    "industry_guide", cy_t, cy_u, "section 'Application Torque vs Removal Torque'", "", unit_in="ratio")

# 5. TricorBraun - Understanding Torque in Closure Applications (2024-11-12)
tb_t = "TricorBraun - Understanding Torque in Closure Applications"
tb_u = "https://www.tricorbraun.com/blog/understanding-torque-in-closure-applications.html"
tb = {18: (9, 5, 7, 4, 13, 8, 9, 5), 20: (10, 5, 8, 4, 15, 9, 10, 5), 22: (11, 6, 9, 5, 17, 10, 11, 6),
      24: (12, 6, 10, 5, 18, 11, 12, 6), 28: (14, 7, 12, 6, 21, 12, 14, 7), 33: (18, 9, 15, 7, 24, 14, 17, 8),
      38: (20, 10, 17, 7, 29, 17, 19, 9)}
combos = ["phenolic/urea cap on glass", "phenolic/urea cap on plastic", "PP/PE cap on glass", "PP/PE cap on plastic"]
for s, vals in tb.items():
    for k, combo in enumerate(combos):
        a, r = vals[2 * k], vals[2 * k + 1]
        for qty, v, col in ((APP, a, "Application Torque"), (REM, r, "Removal Torque")):
            add(s, "", CT, qty, v, v, f"{v} (in-lb)", f"suggested {('application' if qty == APP else 'removal')} torque, {combo}",
                "industry_guide", tb_t, tb_u, f"chart 'Recommended Torque for Cap Application and Removal', {combo} / {col}",
                "Table header gives no unit; text says torque is 'expressed in inches per pound' (in-lb)")

# 6. Berlin Packaging - Closure Torque Application Specifications (2019-11-11), DG shipping kits
bp_t = "Berlin Packaging - Closure Torque Application Specifications"
bp_u = "https://www.berlinpackaging.com/toolbox/closure-torque-application-specifications/"
bp = [(22, "", (12, 12, 12)), (24, "", (15, 15, 15)), (24, "24-415", (15, 15, 12)), (28, "", (15, 15, 15)),
      (33, "", (18, 18, 18)), (38, "38-400", (20, 20, 30)), (38, "38-415", (20, 20, 20)), (38, "38-430", (45, 45, 20)),
      (38, "38-439", (45, 45, 25))]
bcombo = ["phenolic cap on glass container", "PP cap on glass container", "PP cap on plastic container"]
for s, fin, vals in bp:
    label = f"{s} ({fin.split('-')[1]})" if fin else str(s)
    for combo, v in zip(bcombo, vals):
        add(s, fin, CT, APP, v, v, f"{v} in.-lbs.", f"recommended application torque, {combo}, Dangerous Goods shipping kit",
            "industry_guide", bp_t, bp_u, f"table row '{label}', column '{combo.split(' container')[0].title()}'",
            "For UN/dangerous-goods shipping kits, not retail cosmetics; runs high vs other charts")

# 7. Reliable Caps - Plastic Cap Torque Values Guide (SPI/PBI 20-1982)
rc_t = "Reliable Caps - Plastic Cap Torque Values Guide"
rc_u = "https://reliablecaps.com/torque-values/"
add("", "", CT, RAT, 0.40, 0.60, "approximately 40% to 60% of the hand application torque values", "immediate removal torque vs hand application torque (SPI/PBI 20-1982)",
    "industry_guide", rc_t, rc_u, "section 'REMOVAL TORQUE'",
    "Same SPI/PBI bulletin as Plastic Bottle Corp, which states 40-80%", unit_in="ratio")

# 8. Berels 2024 MSU thesis
add(38, "", "other", REM, 0.79, 1.81, "0.79 to 1.81 N-m", "industry-standard removal torque of a 38 mm plastic closure, used as benchmark for CR cap study",
    "thesis", "Berels C.M. (2024) Quantifying Hand Torque for Application in Child Resistant and Senior Friendly Packaging, MSc thesis, Michigan State University",
    "https://d.lib.msu.edu/etd/51808/FULL_TEXT/view", "Ch. 5 Discussion ('Magnitude of Torque'): 'removal torque of a 38 mm closure ranges from 0.79 to 1.81 N-m'",
    "Equals the O.Berk 38 mm removal range 7-16 in-lb converted; not an independent measurement. closure_type 'other' because closure style is not stated",
    unit_in="N·m")

# 9. Local knowledge base
add(28, "", CT, APP, 10, 10, "10 inch-pounds", "CT plastic closure (28 mm +/-18%) on 2 oz round plastic container, resecured 72 h before senior-panel screening test",
    "standard", "16 CFR 1700.20 Testing procedure for special packaging", KB + "markdown/01_guidelines_standards/cfr-16-1700-20.md",
    "§1700.20(a)(3)(ii) Screening procedures (line 164)", "source_id cfr-16-1700-20; also row cfr-test in analysis/opening_torque_dataset.csv")
add(28, "", CT, APP, 10, 10, "10 inch-pounds (OCR '1o')", "2 oz square plastic bottle, CT closure, 28 mm finish, closed 72 h before senior screening with a Sure Torque tester",
    "thesis", "de la Fuente (2006) The Use of a Universal Design Methodology for Developing Child-Resistant Drug Packaging, MS thesis, Michigan State University", KB + "markdown/04_computational_design_prior_work/delafuente-2006-msu-thesis.md",
    "section 'Screening test packages', Fig. 3.3 (line 749)", "source_id delafuente-2006-msu-thesis")
add("", "", "other", REM, 10, 10, "10 lb-in (1.1 N-m)", "guideline: removal torque from factory-sealed position above this often exceeds capability of frail/elderly/arthritic users",
    "industry_guide", "PAC NZ / Arthritis accessible packaging guidelines (Packaging New Zealand)", KB + "markdown/01_guidelines_standards/pac-nz-arthritis-guidelines.md",
    "Guideline 14 (line 720; also table line 328)", "Upper limit, not a measured closure. source_id pac-nz-arthritis-guidelines; row aa-limit in analysis/opening_torque_dataset.csv")
kim_t = "Kim & Lee (2022) Designing for Green and Grey: Insights from Single-Use Plastic Water Bottles"
kim_f = KB + "markdown/03_scientific_publications/2022-kim-designing-for-green-and-grey-insights-from.md"
add("", "", "other", REM, 0.70, 1.80, "0.70 to 1.80 Nm", "Korean regulation, permitted bottle opening torque range",
    "paper", kim_t, kim_f, "§4 Discussion (line 269), citing ref [50]", "Secondary citation. source_id 2022-kim-designing-for-green-and-grey-insights-from; row kr-reg", unit_in="N·m")
add("", "", "other", REM, 1.00, 1.00, "approximately 1 Nm", "Japan Food Packaging Association requirement, plastic bottles",
    "paper", kim_t, kim_f, "§4 Discussion (line 269), citing ref [51]", "Secondary citation; row jp-assoc", unit_in="N·m")
add("", "", "other", REM, 1.00, 1.00, "approximately 1 Nm", "author recommendation: narrow bottle opening-torque regulation to about this value",
    "paper", kim_t, kim_f, "§4 Discussion (line 271)", "Recommendation, not a measured closure; row kim-rec", unit_in="N·m")
add("", "", "other", REM, 1.30, 1.30, "1.3 N.m", "suggested removal torque from population strength data (150 adults 55-85)",
    "paper", "Nayak & Queiroga (2004) Pinch grip, power grip and wrist twisting strengths of healthy older adults (Gerontechnology)",
    KB + "markdown/04_computational_design_prior_work/nayak-queiroga-2004-strengths.md", "catalogue summary (line 22)",
    "Recommendation; seen only in the KB summary line, not the full paper text; row nq-rec", unit_in="N·m")
add("", "", "other", REM, 0.40, 0.52, "0.46 +/- 0.06 Nm", "measured opening torque, twist-off cap on stand-up food pouch (mean +/- SD); seniors still rated it hard because the cap was small",
    "paper", "Wenk et al. (2016) Evaluation of the Accessibility of Selected Packaging by Comparison of Quantitative Measurements of the Opening Forces and Qualitative Surveys through Focus Group Studies",
    KB + "markdown/03_scientific_publications/2016-wenk-evaluation-of-the-accessibility-of-selected-packaging.md", "Abstract (line 22)",
    "low/high = mean -/+ SD; cap diameter not given in abstract; row wenk-pouch", unit_in="N·m")

for i, r in enumerate(rows, 1):
    r["row_id"] = f"cl-{i:03d}"
    assert float(r["value_low"]) <= float(r["value_high"]), r
cols = ["row_id", "closure_size_mm", "neck_finish", "closure_type", "quantity", "value_low", "value_high", "unit",
        "value_original", "context", "source_type", "source_title", "source_url_or_file", "source_locator", "accessed", "notes"]
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
print(len(rows), "rows")
