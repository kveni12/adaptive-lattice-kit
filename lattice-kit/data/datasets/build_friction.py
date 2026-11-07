#!/usr/bin/env python3
"""Writes friction.csv. Every row was read from the source named in it (2026-11-07)."""
import csv, sys

OUT = sys.argv[1]
ACC = "2026-11-07"
COLS = ["row_id", "material_1", "material_2", "condition", "mu_type", "value_low", "value_high",
        "normal_load_or_pressure", "test_method", "source_type", "source_title",
        "source_url_or_file", "source_locator", "accessed", "notes"]

ADAMS = ("Adams MJ, Johnson SA, Lefevre P, Levesque V, Hayward V, Andre T, Thonnard J-L (2013) "
         "Finger pad friction and its role in grip and touch. J R Soc Interface 10:20120467")
ADAMS_URL = "https://pmc.ncbi.nlm.nih.gov/articles/PMC3565724/"
TOML = ("Tomlinson SE, Lewis R, Liu X, Texier C, Carre MJ (2011) Understanding the friction mechanisms "
        "between the human finger and flat contacting surfaces in moist conditions. Tribol Lett 41(1):283-294 "
        "(White Rose author manuscript)")
TOML_URL = "https://eprints.whiterose.ac.uk/42900/2/Lewis_42900.pdf"
BOB = ("Bobjer O, Johansson SE, Piguet S (1993) Friction between hand and handle. Effects of oil and lard on "
       "textured and non-textured surfaces; perception of discomfort. Appl Ergon 24(3):190-202")
BOB_URL = "https://pubmed.ncbi.nlm.nih.gov/15676914/"
DER = ("Derler S, Gerhardt L-C (2012) Tribology of skin: review and analysis of experimental results for the "
       "friction coefficient of human skin. Tribol Lett 45:1-27")
DER_URL = "https://link.springer.com/article/10.1007/s11249-011-9854-y"
GUP = "Gupta AB, Haldar B, Bhattacharya M (1995) A simple device for measuring skin friction. Indian J Dermatol 40(3):116-121"
GUP_URL = "https://doaj.org/api/articles/798d0b1080be425594064fde4eb5bd18"
BUC = ("Buchholz B, Frederick LJ, Armstrong TJ (1988) An investigation of human palmar skin friction and the "
       "effects of materials, pinch force and moisture. Ergonomics 31(3):317-325 (table as reproduced on the Armstrong lab page)")
BUC_URL = "https://public.websites.umich.edu/~tja/frictionDataMethods.html"
ETB = "Engineering ToolBox: Friction - Coefficients for Common Materials and Surfaces"
ETB_URL = "https://www.engineeringtoolbox.com/friction-coefficients-d_778.html"
KONG = "Kong X (2019) Lubricated Dynamic Friction Measurement of Thermoplastic Polyurethane. PhD thesis, University of Hamburg"
KONG_URL = "https://ediss.sub.uni-hamburg.de/bitstream/ediss/6059/1/Dissertation.pdf"
MDPI = ("Braileanu PI, Mocanu M-T, Dobrescu TG, Dobrota D, Pascu NE (2025) Structure-Property-Performance "
        "Relationships in Thermoplastic Polyurethane: Influence of Infill Density and Surface Texture. Polymers 17(19):2716")
MDPI_URL = "https://www.mdpi.com/2073-4360/17/19/2716"
WEERG = "Weerg: Coefficient of Friction - what it is and why it is essential (guide, 4 Feb 2026)"
WEERG_URL = "https://www.weerg.com/guides/coefficient-of-friction"
AVI = "Avient (2022) Versaflex XP Wet Grip Thermoplastic Elastomer - product bulletin"
AVI_URL = "https://www.avient.com/sites/default/files/2022-04/Versaflex%20XP%20Wet%20Grip%20Product%20Bulletin_NEW.pdf"
BME = ("Kohlheb R, Varga VA, Reger M, Horvath R (2026) Testing the Friction Between a Hydrogenated DLC Coating "
       "and Polypropylene Homopolymer. Period Polytech Mech Eng 70(2):146")
BME_URL = "https://pp.bme.hu/me/article/view/43942"

FINGER = "human skin/finger pad"
TOML_METHOD = "finger friction rig (2 load cells), middle finger slid ~14-20 mm/s by volunteer"
TOML_LOC = "Fig. 5 (p. 11 of author manuscript), Series 1; force ranges Table 1"

rows = [
 # --- Adams et al. 2013 review (data of Pasumarty et al. 2011 and Andre et al. 2011) ---
 [FINGER, "PP (smooth polypropylene)", "dry", "kinetic", 0.37, 0.37, "0.2 N",
  "reciprocating sliding 3-24 mm/s (Pasumarty et al. 2011)", "paper", ADAMS, ADAMS_URL,
  "Sect. 3 text after eq. (3.1); Fig. 5",
  "mu0 = initial value before sweat builds up at the occluded contact; mean over 3-24 mm/s"],
 [FINGER, "PP (smooth polypropylene)", "other: dry skin after occlusion (sweat build-up, steady state)", "kinetic", 3.6, 3.6, "0.2 N",
  "reciprocating sliding 3-24 mm/s (Pasumarty et al. 2011)", "paper", ADAMS, ADAMS_URL,
  "Sect. 3 text after eq. (3.1); Fig. 5",
  "mu_inf = steady state after continuous contact; characteristic time ~16 s on PP. Very low load (0.2 N) inflates mu"],
 [FINGER, "glass (smooth)", "dry", "kinetic", 0.23, 0.23, "0.2 N",
  "reciprocating sliding 3-24 mm/s (Pasumarty et al. 2011)", "paper", ADAMS, ADAMS_URL,
  "Sect. 3 text after eq. (3.1); Fig. 5", "mu0 = initial value; glass is the hydrophilic comparison to PP"],
 [FINGER, "glass (smooth)", "other: dry skin after occlusion (sweat build-up, steady state)", "kinetic", 3.1, 3.1, "0.2 N",
  "reciprocating sliding 3-24 mm/s (Pasumarty et al. 2011)", "paper", ADAMS, ADAMS_URL,
  "Sect. 3 text after eq. (3.1); Fig. 5", "mu_inf steady state; characteristic time ~23 s on glass"],
 [FINGER, "PP (smooth polypropylene)", "other: dry skin, occluded", "kinetic", 1.4, 1.4, "0.2 N",
  "fit of velocity-dependent adhesion model (eq. 5.4) to sliding data", "paper", ADAMS, ADAMS_URL,
  "Table 3", "model parameter mu0 (limit V->0), held constant in the fit (no standard error); not a direct measurement"],
 [FINGER, "PP (smooth polypropylene)", "water", "kinetic", 0.28, 0.28, "0.2 N",
  "fit of velocity-dependent adhesion model (eq. 5.4) to sliding data", "paper", ADAMS, ADAMS_URL,
  "Table 3", "fitted mu0 = 0.28 +/- 0.05 for wet finger on PP; fitted parameter, not a direct reading"],
 [FINGER, "glass (smooth)", "water", "kinetic", 0.50, 0.50, "0.2 N",
  "fit of velocity-dependent adhesion model (eq. 5.4) to sliding data", "paper", ADAMS, ADAMS_URL,
  "Table 3", "fitted mu0 for wet glass, held constant in fit"],
 [FINGER, "transparent contact plate (material not stated in the review)", "other: natural skin, two subjects (driest AG, wettest GC)", "static", 1.1, 2.3, "~0.6 N",
  "stick-ratio imaging to gross slip (Andre et al. 2011), Cattaneo-Mindlin fit", "paper", ADAMS, ADAMS_URL,
  "Table 2 (rows W = 0.59, 0.58 N); Fig. 10a", "mu at onset of gross slip, model fit; 1.1 driest subject, 2.3 wettest"],
 [FINGER, "transparent contact plate (material not stated in the review)", "other: natural skin, two subjects (driest AG, wettest GC)", "static", 0.8, 1.0, "~5 N (5.2-5.4 N)",
  "stick-ratio imaging to gross slip (Andre et al. 2011), upper-bound fit", "paper", ADAMS, ADAMS_URL,
  "Table 2 (rows W = 5.4, 5.2 N); Fig. 10b", "grip-relevant load; shows mu falling with load (1.1-2.3 at 0.6 N)"],
 # --- Tomlinson et al. 2011, values read off Fig. 5 scatter plots ---
 [FINGER, "PP (polypropylene, Ra 0.221 um)", "dry", "kinetic", 0.35, 0.40, "0.86-3.2 N",
  TOML_METHOD, "paper", TOML, TOML_URL, TOML_LOC + "a",
  "READ OFF CHART: points at natural skin moisture (Moistsense 40-55 au); one female volunteer"],
 [FINGER, "PP (polypropylene, Ra 0.221 um)", "water", "kinetic", 1.35, 2.1, "0.86-3.2 N",
  TOML_METHOD, "paper", TOML, TOML_URL, TOML_LOC + "a",
  "READ OFF CHART: finger moistened with tap water, Moistsense 68-91 au; peak ~2.1 at ~87 au, falls to ~1.35 at 91 au (excess water). Values 0.4-0.8 at 59-65 au"],
 [FINGER, "aluminium 2024 (Ra 0.465 um)", "dry", "kinetic", 0.33, 0.33, "1.68-4.15 N",
  TOML_METHOD, "paper", TOML, TOML_URL, TOML_LOC + "c",
  "READ OFF CHART: single point at Moistsense 40 au"],
 [FINGER, "aluminium 2024 (Ra 0.465 um)", "water", "kinetic", 0.5, 1.9, "1.68-4.15 N",
  TOML_METHOD, "paper", TOML, TOML_URL, TOML_LOC + "c",
  "READ OFF CHART: Moistsense 61-94 au; peak ~1.9 at ~88 au; ~1.27 at 94 au"],
 [FINGER, "stainless steel 316 (Ra 0.25 um)", "dry", "kinetic", 0.25, 0.25, "1.26-3.68 N",
  TOML_METHOD, "paper", TOML, TOML_URL, TOML_LOC + "d",
  "READ OFF CHART: single point at Moistsense 40 au"],
 [FINGER, "stainless steel 316 (Ra 0.25 um)", "water", "kinetic", 0.55, 1.2, "1.26-3.68 N",
  TOML_METHOD, "paper", TOML, TOML_URL, TOML_LOC + "d",
  "READ OFF CHART: Moistsense 58-96 au; steel lowest of the materials tested"],
 [FINGER, "HDPE (Ra 0.307 um)", "dry", "kinetic", 0.27, 0.27, "7.3-20 N",
  TOML_METHOD, "paper", TOML, TOML_URL, TOML_LOC + "f",
  "READ OFF CHART: single point at Moistsense 40 au; 'high' load range >10 N"],
 [FINGER, "HDPE (Ra 0.307 um)", "water", "kinetic", 0.7, 1.3, "7.3-20 N",
  TOML_METHOD, "paper", TOML, TOML_URL, TOML_LOC + "f",
  "READ OFF CHART: Moistsense 62-96 au; ~0.33 at 59-62 au; peak ~1.3 at 66 and 85 au"],
 # --- Bobjer et al. 1993 (abstract) ---
 [FINGER + " (index finger)", "polycarbonate (plain glossy, non-textured)", "dry", "kinetic", 0.85, 2.22, "1-20 N (6.3-81.4 kPa)",
  "index finger stroked across specimen, 14 male subjects", "paper", BOB, BOB_URL, "Abstract",
  "normal hand; 2.22 at 1 N / 6.3 kPa, 0.85 at 20 N / 81.4 kPa. mu falls with load"],
 [FINGER + " (index finger)", "polycarbonate (plain glossy, non-textured)", "oil", "kinetic", 0.28, 0.28, "low pressure, ~6 kPa",
  "index finger stroked across specimen, 14 male subjects", "paper", BOB, BOB_URL, "Abstract",
  "paraffin oil on skin; dropped from the dry low-pressure value. Grooved textures gave +25-50% mu under contamination"],
 # --- Derler & Gerhardt 2012 review (abstract) ---
 [FINGER + " (all body sites; literature review)", "various (literature data)", "dry", "peak/not stated", 0.2, 0.5, "various",
  "review of published measurements", "paper", DER, DER_URL, "Abstract",
  "dry skin: 'greater than 0.2 and typically around 0.5', pressure-independent; 0.5 is the typical value, not an upper bound"],
 [FINGER + " (all body sites; literature review)", "various (literature data)", "water", "peak/not stated", 1.0, "not stated", "various",
  "review of published measurements", "paper", DER, DER_URL, "Abstract",
  "moist or wet skin 'typically >1', rising strongly as contact pressure falls"],
 # --- Gupta et al. 1995 (abstract) ---
 ["human skin (volar forearm)", "probe of the friction device (material not stated in abstract)", "dry", "peak/not stated", 0.33, 0.49, "not stated",
  "in-vivo skin friction device", "paper", GUP, GUP_URL, "Abstract",
  "mean 0.41 +/- 0.08 (range = mean +/- SD)"],
 ["human skin (volar forearm)", "probe of the friction device (material not stated in abstract)", "water", "peak/not stated", 0.60, 0.82, "not stated",
  "in-vivo skin friction device", "paper", GUP, GUP_URL, "Abstract",
  "hydrated skin, mean 0.71 +/- 0.11"],
 ["human skin (volar forearm)", "probe of the friction device (material not stated in abstract)", "other: glycerol applied (humectant, common lotion ingredient)", "peak/not stated", 0.65, 0.75, "not stated",
  "in-vivo skin friction device", "paper", GUP, GUP_URL, "Abstract",
  "mean 0.70 +/- 0.05; glycerol raised friction about as much as water"],
 ["human skin (volar forearm)", "probe of the friction device (material not stated in abstract)", "other: talc powder applied", "peak/not stated", 0.14, 0.28, "not stated",
  "in-vivo skin friction device", "paper", GUP, GUP_URL, "Abstract",
  "mean 0.21 +/- 0.07; cosmetic powder halves friction"],
 # --- Buchholz et al. 1988 via Armstrong lab page ---
 ["human skin (palmar, pinch grip)", "aluminium", "other: dry and moist combined (n=84)", "peak/not stated", 0.25, 0.51, "not stated on page",
  "pinch-force friction measurement (Buchholz et al. 1988)", "paper", BUC, BUC_URL, "table 'Published hand friction Data'",
  "mean 0.38 +/- 0.13 (range = mean +/- SD); read from a secondary web reproduction of the paper's data"],
 ["human skin (palmar, pinch grip)", "smooth vinyl", "other: dry and moist combined (n=84)", "peak/not stated", 0.35, 0.71, "not stated on page",
  "pinch-force friction measurement (Buchholz et al. 1988)", "paper", BUC, BUC_URL, "table 'Published hand friction Data'",
  "mean 0.53 +/- 0.18 (range = mean +/- SD); secondary web reproduction"],
 # --- Engineering ToolBox handbook table ---
 ["human skin", "metals", "dry", "static", 0.8, 1.0, "not stated", "not stated", "handbook", ETB, ETB_URL,
  "table row 'Skin | Metals | Clean and Dry'", "no source, load or method given; compiled handbook value"],
 ["PE (polyethylene)", "PE (polyethylene)", "dry", "static", 0.2, 0.2, "not stated", "not stated", "handbook", ETB, ETB_URL,
  "table row 'Polyethylene | Polyethylene | Clean and Dry'", "rigid-polyolefin-on-polyolefin reference"],
 ["PE (polyethylene)", "steel", "other: grease", "static", 0.2, 0.2, "not stated", "not stated", "handbook", ETB, ETB_URL,
  "table row 'Polyethylene | Steel | Grease'", "same value as dry PE-steel (0.2): grease barely changes rigid polyolefin friction"],
 # --- Kong 2019 thesis: TPU vs steel, glycerin-water lubricated ---
 ["TPU (Shore 86A, mirror-smooth, Ra 0.025 um)", "steel (bearing-steel balls)", "other: 40 wt% glycerin-water", "kinetic", 0.024, 0.124, "1.0 N; mean Hertz pressure 1339 kPa",
  "rheometer three-ball-on-plate, 5.6-223 mm/s", "thesis", KONG, KONG_URL, "Table 5.4 (p. 42); conditions Tables 5.1 and 5.3",
  "0.124 at 5.6 mm/s, 0.050 at 33.5, 0.024 at 223 mm/s; viscosity ~3 mPa s (lotion-like viscosities are higher)"],
 ["TPU (Shore 86A, mirror-smooth, Ra 0.025 um)", "steel (bearing-steel balls)", "other: 60 wt% glycerin-water", "kinetic", 0.021, 0.050, "1.0 N; mean Hertz pressure 1339 kPa",
  "rheometer three-ball-on-plate, 5.6-223 mm/s", "thesis", KONG, KONG_URL, "Table 5.4 (p. 42)",
  "0.050 at 5.6 mm/s, 0.024 at 33.5, 0.021 at 223 mm/s"],
 ["TPU (Shore 86A, mirror-smooth, Ra 0.025 um)", "steel (bearing-steel balls)", "other: 86.6 wt% glycerin-water", "kinetic", 0.021, 0.053, "1.0 N; mean Hertz pressure 1339 kPa",
  "rheometer three-ball-on-plate, 5.6-223 mm/s", "thesis", KONG, KONG_URL, "Table 5.4 (p. 42)",
  "0.024 at 5.6, 0.021 at 33.5, 0.053 at 223 mm/s (EHL rise). Whole study range 0.02-0.2 (Sect. 5.1 text); rougher TPU raised mu (Sect. 5.2)"],
 # --- MDPI 2025: FDM TPU dry vs steel ---
 ["TPU, FDM-printed (SMARTFIL FLEX 98A)", "steel (100Cr6 ball, 6 mm)", "dry", "kinetic", 0.371, 1.174, "5 N (Hertz 231 MPa)",
  "ball-on-disc, ASTM G99-17, 150 mm/s, 300 m", "paper", MDPI, MDPI_URL, "Abstract; Sect. 2 (test set-up)",
  "1.174 at 10% gyroid infill, 0.371 at 100% infill; printed liner stiffness changes mu"],
 ["TPU, FDM-printed, foamed (FILAFLEX FOAMY 70A)", "steel (100Cr6 ball, 6 mm)", "dry", "kinetic", 0.585, 0.729, "5 N (Hertz 231 MPa)",
  "ball-on-disc, ASTM G99-17, 150 mm/s, 300 m", "paper", MDPI, MDPI_URL, "Abstract; Table 3",
  "range over infill densities 10-100%"],
 # --- Vendor and manufacturer values ---
 ["TPU", "metal", "dry", "peak/not stated", 0.3, 0.6, "not stated", "not stated", "manufacturer", WEERG, WEERG_URL,
  "section 'Typical coefficient of friction values'", "3D-printing service guide; condition assumed dry from context; no test data given"],
 ["TPE (Avient Versaflex XP 2850, Shore 53A)", "sled counterface (not stated)", "dry", "kinetic", 1.256, 1.256, "sled 203 g",
  "sled pull, 30 cm/min, pull time 5 s", "manufacturer", AVI, AVI_URL, "Technical properties table",
  "wet-grip TPE grade; bonds to PP/PE; other wet-grip materials in the chart 0.4-1.2"],
 ["TPE (Avient Versaflex XP 2850, Shore 53A)", "sled counterface (not stated)", "water", "kinetic", 2.463, 2.463, "sled 203 g",
  "sled pull, 30 cm/min, pull time 5 s", "manufacturer", AVI, AVI_URL, "Technical properties table",
  "+96% vs dry; vendor says conventional TPEs lose COF when wet"],
 # --- BME 2026: PP homopolymer vs DLC-coated steel ---
 ["PP (polypropylene homopolymer)", "DLC-coated steel (a-C:H on 42CrMo4)", "dry", "static", 0.24, 0.33, "2-6 MPa",
  "linear sliding, 5-500 mm/min", "paper", BME, BME_URL, "Abstract",
  "mu0 rose with sliding speed; no clear pressure trend"],
 ["PP (polypropylene homopolymer)", "DLC-coated steel (a-C:H on 42CrMo4)", "dry", "kinetic", 0.22, 0.32, "2-6 MPa",
  "linear sliding, 5-500 mm/min", "paper", BME, BME_URL, "Abstract",
  "rigid-on-PP reference: a hard smooth counterface on PP gives 0.2-0.35"],
]

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(COLS)
    for i, r in enumerate(rows, 1):
        m1, m2, cond, mt, lo, hi, load, meth, st, title, url, loc, notes = r
        w.writerow([f"F{i:03d}", m1, m2, cond, mt, lo, hi, load, meth, st, title, url, loc, ACC, notes])
print(len(rows), "rows")
