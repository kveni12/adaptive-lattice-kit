#!/usr/bin/env python3
"""Writes materials.csv from values transcribed (by hand, from pdftotext output / fetched pages) on 2026-11-07."""
import csv, sys

OUT = sys.argv[1]
ACC = "2026-11-07"

UM_TPU = "https://um-support-files.ultimaker.com/materials/2.85mm/tds/TPU-95A/TDS-TPU95A-V2.01-250915.pdf"
BBL_TPU = "https://cdn.shopify.com/s/files/1/0645/5876/0155/files/Bambu_TPU_95A_Technical_Data_Sheet.pdf"
BBL_HF = "https://www.additive-x.com/shop/mpattachments/file/viewonline/id/823/product_id/2584"
PM95 = "https://cdn.shopify.com/s/files/1/0548/7299/7945/files/PolyFlex_TPU95_TDS_EN_V5.4.pdf?v=1731956391"
PM90 = "https://cdn.shopify.com/s/files/1/0548/7299/7945/files/PolyFlex_TPU90_TDS_EN_V5.4.pdf?v=1731956392"
PR_TPU = "https://storage.googleapis.com/prusa3d-content-prod-14e8-wordpress-blog-prod/2025/05/ba179691-tds-prusament_tpu_95a_en.pdf"
OVT = "https://attachments.gorgias.help/qgaXzxaEa0NxvDWO/hc/MdAV17qLJw2ZWgaX/2024080907-06af96df-6433-4df2-8ec5-134b9c8672e9-overture_tpu_tds_en_v5.1.pdf"
NT = "https://matterhackers.com/r/fqTDTa"
SUN = "https://media.sunlu.com/prod/20260330/e8b9c06a-4b93-46cb-9532-d9deb185a7c8.pdf?filename=TDS"
PUSH = "https://cdn.shopify.com/s/files/1/0260/7421/files/Technical_Data_Sheet_TPU98A_v1.0.pdf"
BASF = "https://download.basf.com/p1/8a8081ec96f843480197313c768004bb/en/Elastollan%25C2%25AE_E_1195_A_10FC000"
BBL_PLA = "https://cdn.shopify.com/s/files/1/0380/5149/files/Bambu_PLA_Basic_Technical_Data_Sheet.pdf"
PR_PLA = "https://www.matterhackers.com/r/xFvGl8"
UM_PLA = "https://www.alloys.com.au/Documents/Ultimaker-PLA-TDS-v5.00.pdf"
PM_PLA = "https://cdn.shopify.com/s/files/1/0548/7299/7945/files/PolyLite_PLA_TDS_EN_V5.4.pdf?v=1731949179"
INGEO = "https://datasheet.sic-components.com/TechnicalDataSheet_4043D_3D-monofilament_pdf.pdf%3Fla%3Den"

PRICE_NOTE = "price snapshot {d}; may change"
rows = []
def r(mat, sh, brand, prod, prop, val, unit, std, spec, url, loc, notes=""):
    rows.append(dict(material=mat, shore_hardness=sh, brand=brand, product=prod, property=prop,
                     value=val, unit=unit, test_standard=std, specimen=spec, source_url=url,
                     source_locator=loc, accessed=ACC, notes=notes))

# ---------------- TPU 95A ----------------
B, P = "UltiMaker", "TPU 95A"
L = "TDS v2.01 (15 Sep 2025) p2 'Mechanical properties' table"
r("TPU","95A",B,P,"tensile_modulus","67","MPa","ASTM D3039 (1 mm/min)","printed XY",UM_TPU,L+", XY (flat) column","67 +/- 6; 100% infill, 0.15 mm layers, AA 0.4 core, S5 Pro")
r("TPU","95A",B,P,"tensile_modulus","67","MPa","ASTM D3039 (1 mm/min)","printed YZ",UM_TPU,L+", YZ (side) column","67 +/- 2; YZ = printed on side, mostly walls")
r("TPU","95A",B,P,"tensile_modulus","56","MPa","ASTM D3039 (1 mm/min)","printed Z",UM_TPU,L+", Z (up) column","56 +/- 3")
r("TPU","95A",B,P,"tensile_strength_break","23.7","MPa","ASTM D3039 (50 mm/min)","printed XY",UM_TPU,L+", XY column","23.7 +/- 2.1; TDS: no yield")
r("TPU","95A",B,P,"tensile_strength_break","37.9","MPa","ASTM D3039 (50 mm/min)","printed YZ",UM_TPU,L+", YZ column","37.9 +/- 1.6")
r("TPU","95A",B,P,"tensile_strength_break","6.4","MPa","ASTM D3039 (50 mm/min)","printed Z",UM_TPU,L+", Z column","6.4 +/- 0.5; interlayer")
r("TPU","95A",B,P,"elongation_break","560","%","ASTM D3039 (5 mm/min)","printed XY",UM_TPU,L+", XY column","reported as >560% (lower bound)")
r("TPU","95A",B,P,"elongation_break","700","%","ASTM D3039 (5 mm/min)","printed YZ",UM_TPU,L+", YZ column","reported as >700% (lower bound)")
r("TPU","95A",B,P,"elongation_break","82.3","%","ASTM D3039 (5 mm/min)","printed Z",UM_TPU,L+", Z column","82.3 +/- 18.4")
r("TPU","95A",B,P,"flexural_modulus","62.6","MPa","ISO 178 (1 mm/min)","printed XY",UM_TPU,L+", XY column","62.6 +/- 1.7")
r("TPU","95A",B,P,"shore_hardness_value","96","Shore A","ISO 7619-1","printed XY",UM_TPU,L+", Hardness row","also 48 Shore D; sold as 95A")
r("TPU","95A",B,P,"density","1.22","g/cm3","ASTM D782","not stated",UM_TPU,"TDS v2.01 p3 'Other properties' - Specific gravity","specific gravity 1.22")

B, P = "Bambu Lab", "TPU 95A"
L = "TDS V3.0 'Properties' - Mechanical Properties table"
r("TPU","95A",B,P,"tensile_modulus","9.2","MPa","ISO 527 / GB/T 1040","printed XY",BBL_TPU,L+", Young's Modulus (X-Y)","9.2 +/- 0.4; labelled Young's modulus but value is far below other TDS tangent moduli - likely a secant/low-strain definition; specimens annealed 70 C 12 h, 100% infill, 80 mm/s")
r("TPU","95A",B,P,"tensile_modulus","7.8","MPa","ISO 527 / GB/T 1040","printed Z",BBL_TPU,L+", Young's Modulus (Z)","7.8 +/- 0.5")
r("TPU","95A",B,P,"tensile_strength_break","29.6","MPa","ISO 527 / GB/T 1040","printed XY",BBL_TPU,L+", Tensile Strength (X-Y)","29.6 +/- 0.6; TDS label 'tensile strength' (TPU has no yield, treated as break)")
r("TPU","95A",B,P,"tensile_strength_break","23.2","MPa","ISO 527 / GB/T 1040","printed Z",BBL_TPU,L+", Tensile Strength (Z)","23.2 +/- 0.5")
r("TPU","95A",B,P,"elongation_break","700","%","ISO 527 / GB/T 1040","printed XY",BBL_TPU,L+", Breaking Elongation Rate (X-Y)","reported as >700% (lower bound)")
r("TPU","95A",B,P,"elongation_break","500","%","ISO 527 / GB/T 1040","printed Z",BBL_TPU,L+", Breaking Elongation Rate (Z)","reported as >500% (lower bound)")
r("TPU","95A",B,P,"density","1.20","g/cm3","ISO 1183","not stated",BBL_TPU,"TDS V3.0 'Properties' - Physical Properties, Density")

B, P = "Bambu Lab", "TPU 95A HF"
L = "TDS V1.0 'Properties' - Mechanical Properties table (reseller-hosted copy, additive-x.com)"
r("TPU","95A",B,P,"tensile_modulus","9.8","MPa","ISO 527 / GB/T 1040","printed XY",BBL_HF,L+", Young's Modulus (X-Y)","9.8 +/- 0.7; same low-modulus caveat as Bambu TPU 95A; annealed 70 C 12 h, 140 mm/s, 100% infill")
r("TPU","95A",B,P,"tensile_modulus","7.4","MPa","ISO 527 / GB/T 1040","printed Z",BBL_HF,L+", Young's Modulus (Z)","7.4 +/- 0.6")
r("TPU","95A",B,P,"tensile_strength_break","27.3","MPa","ISO 527 / GB/T 1040","printed XY",BBL_HF,L+", Tensile Strength (X-Y)","27.3 +/- 0.8; label 'tensile strength'")
r("TPU","95A",B,P,"tensile_strength_break","22.3","MPa","ISO 527 / GB/T 1040","printed Z",BBL_HF,L+", Tensile Strength (Z)","22.3 +/- 0.6")
r("TPU","95A",B,P,"elongation_break","650","%","ISO 527 / GB/T 1040","printed XY",BBL_HF,L+", Breaking Elongation Rate (X-Y)","reported as >650% (lower bound)")
r("TPU","95A",B,P,"elongation_break","480","%","ISO 527 / GB/T 1040","printed Z",BBL_HF,L+", Breaking Elongation Rate (Z)","reported as >480% (lower bound)")
r("TPU","95A",B,P,"density","1.22","g/cm3","ISO 1183","not stated",BBL_HF,"TDS V1.0 Physical Properties, Density")
r("TPU","95A",B,P,"price_per_kg","32.56","USD/kg","retail listing (3DJake International)","not applicable","https://www.3djake.com/bambu-lab/tpu-95a-hf-black","product page price, 'Bambu Lab TPU 95A HF Black, Spool (1.000 g)'",PRICE_NOTE.format(d=ACC)+"; 3DJake shows $ prices excl. VAT and delivery; EU retailer, not a US store")

B, P = "Polymaker", "PolyFlex TPU95"
L = "TDS V5.4 'Mechanical properties' table"
r("TPU","95A",B,P,"tensile_modulus","33.6","MPa","ISO 37 / GB/T 528","printed XY",PM95,L+", Young's modulus (X-Y)","33.6 +/- 0.9; specimens 230 C nozzle, 50 C bed, 2 shells, 100% infill")
r("TPU","95A",B,P,"stress_100pct_elongation","11.1","MPa","ISO 37 / GB/T 528","printed XY",PM95,L+", Stress at 100% strain (X-Y)","11.1 +/- 0.3; also 15.0 @200%, 21.0 @300%, 25.8 @400%")
r("TPU","95A",B,P,"elongation_break","551.2","%","ISO 37 / GB/T 528","printed XY",PM95,L+", Elongation at break (X-Y)","551.2 +/- 23.5; V5.4 gives no tensile strength row (stress at 400% = 25.8 MPa is a lower bound)")
r("TPU","95A",B,P,"shore_hardness_value","95","Shore A","ISO 7619-1 / GB/T 531.1","not stated",PM95,L+", Shore hardness","nominal 95A")
r("TPU","95A",B,P,"density","1.22","g/cm3","ISO 1183 / GB/T 1033","not stated",PM95,"TDS V5.4 'Physical properties', Density","TDS gives range 1.20-1.24; midpoint recorded")
r("TPU","95A",B,P,"price_per_kg","43.41","USD/kg","retail listing (3DJake International)","not applicable","https://www.3djake.com/polymaker/polyflex-black?sai=1175","product page: $32.56 for 750 g, shown as $43.41/kg",PRICE_NOTE.format(d=ACC)+"; 750 g spool normalised to 1 kg by retailer; excl. VAT")

B, P = "Prusa Polymers", "Prusament TPU 95A"
L = "TDS v1.0 (29-05-2025) p2 'Mechanical properties of 3D printed testing specimens', Horizontal"
r("TPU","95A",B,P,"tensile_strength_break","41.4","MPa","ISO 37","printed XY",PR_TPU,L+", Tensile Strength","41.4 +/- 1.3; MK4S, 0.4 mm brass nozzle, 0.20 mm layers, 100% infill, 220 C")
r("TPU","95A",B,P,"tensile_strength_break","9.5","MPa","ISO 527","printed Z",PR_TPU,"TDS v1.0 p2 'Typical material properties', Interlayer Adhesion","9.5 +/- 0.2; reported as interlayer adhesion, used here as the Z (between-layer) strength")
r("TPU","95A",B,P,"stress_100pct_elongation","8.9","MPa","ISO 37","printed XY",PR_TPU,L+", Modulus at 100 % Elongation","8.9 +/- 0.2; also 14.7 @200%, 21.3 @300%")
r("TPU","95A",B,P,"elongation_break","563.3","%","ISO 37","printed XY",PR_TPU,L+", Maximum Elongation","563.3 +/- 13.1")
r("TPU","95A",B,P,"shore_hardness_value","92","Shore A","Prusa Polymers method","not stated",PR_TPU,"TDS v1.0 p2 'Typical material properties', Hardness - Shore A","92 +/- 0.4 measured although sold as 95A; also 39 Shore D")
r("TPU","95A",B,P,"density","1.25","g/cm3","ISO 1183","not stated",PR_TPU,"TDS v1.0 p2 'Typical material properties', Density")
r("TPU","95A",B,P,"price_per_kg","69.98","USD/kg","retail listing (prusa3d.com)","not applicable","https://www.prusa3d.com/product/prusament-tpu-95a-natural-500g-nfc/","product page: regular $34.99 per 500 g spool",PRICE_NOTE.format(d=ACC)+"; 500 g spool x2 to get per-kg; page showed sale $26.24 and out of stock; regular price used")

B, P = "Overture", "TPU"
L = "TDS Version 5.1 (Aug 2024) 'Mechanical Properties' table"
r("TPU","95A",B,P,"stress_100pct_elongation","9.7","MPa","ISO 527 / GB/T 1040","printed XY",OVT,L+", 100% modulus (X-Y)","9.7 +/- 1.0; specimens 225 C, 30 mm/s, 30 C bed, 100% infill; TDS layout identical to older Polymaker TPU95 v4 sheet - possibly same OEM")
r("TPU","95A",B,P,"tensile_strength_break","30.1","MPa","ISO 527 / GB/T 1040","printed XY",OVT,L+", Tensile strength (X-Y)","30.1 +/- 3.7")
r("TPU","95A",B,P,"elongation_break","332.1","%","ISO 527 / GB/T 1040","printed XY",OVT,L+", Elongation at break (X-Y)","332.1 +/- 15.9")
r("TPU","95A",B,P,"shore_hardness_value","95","Shore A","ISO 7619 / GB/T 31","not stated",OVT,L+", Shore hardness","reported as ~95A")
r("TPU","95A",B,P,"density","1.18","g/cm3","ISO 1183 / GB/T 1033","not stated",OVT,"TDS v5.1 'Physical Properties', Density","at 21.5 C")

B, P = "NinjaTek", "Cheetah"
L = "Cheetah Technical Specifications sheet (2016_04_NF_MSPEC), Mechanical Properties, metric column"
NOTE_NT = "printed dogbone Style IV, 100% diagonal-line fill, TAZ5 with 0.75 mm nozzle (orientation not stated); also on ninjatek.com/support/technical-specs/"
r("TPU","95A",B,P,"tensile_modulus","26","MPa","ASTM D638","printed (orientation not stated)",NT,L+", Tensile Modulus","3,800 psi = 26 MPa; "+NOTE_NT)
r("TPU","95A",B,P,"tensile_strength_yield","9","MPa","ASTM D638","printed (orientation not stated)",NT,L+", Tensile Strength, Yield","1,250 psi = 9 MPa (at 55% elongation)")
r("TPU","95A",B,P,"tensile_strength_break","39","MPa","ASTM D638","printed (orientation not stated)",NT,L+", Tensile Strength, Ultimate","5,650 psi = 39 MPa")
r("TPU","95A",B,P,"elongation_break","580","%","ASTM D638","printed (orientation not stated)",NT,L+", Elongation at Break")
r("TPU","95A",B,P,"shore_hardness_value","95","Shore A","ASTM D2240","not stated",NT,L+", Hardness","solid test block")
r("TPU","95A",B,P,"density","1.22","g/cm3","ASTM D792","not stated",NT,"Cheetah sheet, General Properties, Specific Gravity")
r("TPU","95A",B,P,"price_per_kg","106.05","USD/kg","retail listing (ninjatek.com)","not applicable","https://ninjatek.com/shop/cheetah/","shop page: 'Lava Orange - 1.75mm - 1kg' $106.05",PRICE_NOTE.format(d=ACC)+"; only priced variant visible")

B, P = "SUNLU", "TPU 95A"
L = "TDS SL-TE-WI-088 Version A/1, p1 Properties table"
r("TPU","95A",B,P,"tensile_strength_break","31","MPa","ISO 527-2 (50 mm/min)","printed XY",SUN,L+", (X-Y) Tensile Strength","31 +/- 3; Young's modulus row is blank '/'; printed 45 mm/s, 230 C, 100% infill, 90 deg raster")
r("TPU","95A",B,P,"elongation_break","900","%","ISO 527-2 (50 mm/min)","printed XY",SUN,L+", (X-Y) Elongation at break","reported as >900% (lower bound)")
r("TPU","95A",B,P,"shore_hardness_value","95","Shore A","ISO 868","not stated",SUN,L+", Shore Hardness","unit column 'HA/HD', value 95; product sold as 95A")
r("TPU","95A",B,P,"density","1.21","g/cm3","ISO 1183","not stated",SUN,L+", Others - Density")
r("TPU","95A",B,P,"price_per_kg","21.39","USD/kg","retail listing (3DJake International)","not applicable","https://www.3djake.com/sunlu/tpu-95a-black-5","product page 'SUNLU TPU 95A Black, 1.75 mm / 1000 g' $21.39",PRICE_NOTE.format(d=ACC)+"; excl. VAT")

# --- moulded TPU reference (not a filament) ---
B, P = "BASF", "Elastollan 1195 A 10 FC (resin)"
L = "General Product information, Version 8 (printed 04/08/2025) p1 property table"
NB = "MOULDED REFERENCE, not a filament: injection-moulded plaques, aged 20 h at 100 C, specimens cut from 2/6 mm plaques"
r("TPU","95A",B,P,"tensile_strength_break","55","MPa","DIN 53504-S2","injection-moulded",BASF,L+", Tensile strength",NB+"; nominal 95A grade, measured 96 Shore A")
r("TPU","95A",B,P,"elongation_break","500","%","DIN 53504-S2","injection-moulded",BASF,L+", Elongation at break",NB)
r("TPU","95A",B,P,"stress_100pct_elongation","10","MPa","DIN 53504-S2","injection-moulded",BASF,L+", Stress at 100% elongation",NB+"; also 6 MPa @20%, 18 MPa @300%")
r("TPU","95A",B,P,"shore_hardness_value","96","Shore A","DIN ISO 48-4","injection-moulded",BASF,L+", Hardness Shore A",NB)
r("TPU","95A",B,P,"density","1.15","g/cm3","DIN EN ISO 1183-1-A","injection-moulded",BASF,L+", Density","TDS writes '1,15'")

# ---------------- TPU 90A / 98A ----------------
B, P = "Polymaker", "PolyFlex TPU90"
L = "TDS V5.4 'Mechanical properties' table"
r("TPU","90A",B,P,"stress_100pct_elongation","7.1","MPa","ISO 37 / GB/T 528","printed XY",PM90,L+", Stress at 100% strain (X-Y)","7.1 +/- 0.3; also 9.0 @200%, 13.2 @300%, 19.0 @400%")
r("TPU","90A",B,P,"tensile_strength_break","30.1","MPa","ISO 37 / GB/T 528","printed XY",PM90,L+", Tensile strength (X-Y)","30.1 +/- 2.4")
r("TPU","90A",B,P,"elongation_break","592.1","%","ISO 37 / GB/T 528","printed XY",PM90,L+", Elongation at break (X-Y)","592.1 +/- 32.9")
r("TPU","90A",B,P,"shore_hardness_value","90","Shore A","ISO 7619-1 / GB/T 531.1","not stated",PM90,L+", Shore hardness")
r("TPU","90A",B,P,"density","1.21","g/cm3","ISO 1183 / GB/T 1033","not stated",PM90,"TDS V5.4 'Physical properties', Density")

B, P = "Push Plastic", "TPU 98A"
L = "Technical Data Sheet v1.0, Mechanical Properties table"
NP = "printed flat (XY), 0.4 mm nozzle, 0.2 mm layers, 100% infill"
r("TPU","98A",B,P,"tensile_strength_break","17.9","MPa","ASTM D638","printed XY",PUSH,L+", Tensile Stress @ Break",NP+"; yield row also 17.9 MPa @236%")
r("TPU","98A",B,P,"elongation_break","236","%","ASTM D638","printed XY",PUSH,L+", Tensile Strain @ Break %",NP)
r("TPU","98A",B,P,"flexural_modulus","76","MPa","ASTM D790","printed XY",PUSH,L+", Flexural Modulus",NP)
r("TPU","98A",B,P,"density","1.22","g/cm3","ASTM D792","not stated",PUSH,"TDS v1.0 Physical Properties, Density","1.22 g/cc")

# ---------------- PLA ----------------
B, P = "Bambu Lab", "PLA Basic"
L = "TDS V2.0 'Properties' - Mechanical Properties table"
NBP = "annealed/dried 55 C 8 h before test; 220 C, 200 mm/s, 100% infill"
r("PLA","",B,P,"tensile_modulus","2680","MPa","ISO 527 / GB/T 1040","printed XY",BBL_PLA,L+", Young's Modulus (X-Y)","2680 +/- 130; "+NBP)
r("PLA","",B,P,"tensile_modulus","2160","MPa","ISO 527 / GB/T 1040","printed Z",BBL_PLA,L+", Young's Modulus (Z)","2160 +/- 90")
r("PLA","",B,P,"tensile_strength_break","39","MPa","ISO 527 / GB/T 1040","printed XY",BBL_PLA,L+", Tensile Strength (X-Y)","39 +/- 2; TDS label 'tensile strength' (max stress)")
r("PLA","",B,P,"tensile_strength_break","35","MPa","ISO 527 / GB/T 1040","printed Z",BBL_PLA,L+", Tensile Strength (Z)","35 +/- 3")
r("PLA","",B,P,"elongation_break","12.2","%","ISO 527 / GB/T 1040","printed XY",BBL_PLA,L+", Breaking Elongation Rate (X-Y)","12.2 +/- 0.4")
r("PLA","",B,P,"elongation_break","7.5","%","ISO 527 / GB/T 1040","printed Z",BBL_PLA,L+", Breaking Elongation Rate (Z)","7.5 +/- 0.3")
r("PLA","",B,P,"flexural_modulus","2750","MPa","ISO 178 / GB/T 9341","printed XY",BBL_PLA,L+", Bending Modulus (X-Y)","2750 +/- 60")
r("PLA","",B,P,"flexural_modulus","2370","MPa","ISO 178 / GB/T 9341","printed Z",BBL_PLA,L+", Bending Modulus (Z)","2370 +/- 50")
r("PLA","",B,P,"density","1.24","g/cm3","ISO 1183","not stated",BBL_PLA,"TDS V2.0 Physical Properties, Density")
r("PLA","",B,P,"price_per_kg","18.60","USD/kg","retail listing (3DJake International)","not applicable","https://www.3djake.com/bambu-lab/pla-basic-black","product page 'Bambu Lab PLA Basic Black, Spool (1.000 g)' $18.60",PRICE_NOTE.format(d=ACC)+"; refill (no spool) $15.81; excl. VAT")

B, P = "Prusa Polymers", "Prusament PLA"
L = "TDS v1.1 (27-07-2022) p2 'Mechanical properties of 3D printed testing specimens'"
NPP = "MK3, 0.20 mm layers, 2 perimeters, 100% rectilinear infill, 215 C"
r("PLA","",B,P,"tensile_modulus","2300","MPa","ISO 527-1","printed XY",PR_PLA,L+", Tensile Modulus, Horizontal","2.3 +/- 0.1 GPa converted to MPa; "+NPP)
r("PLA","",B,P,"tensile_modulus","2400","MPa","ISO 527-1","printed XZ (vertical)",PR_PLA,L+", Tensile Modulus, Vertical xz","2.4 +/- 0.1 GPa converted; TDS column 'Vertical xz' - values exceed horizontal, so this is not an interlayer (Z-stacked) result")
r("PLA","",B,P,"tensile_strength_yield","51","MPa","ISO 527-1","printed XY",PR_PLA,L+", Tensile Yield Strength, Horizontal","51 +/- 3")
r("PLA","",B,P,"tensile_strength_yield","59","MPa","ISO 527-1","printed XZ (vertical)",PR_PLA,L+", Tensile Yield Strength, Vertical xz","59 +/- 2; not an interlayer result (see interlayer adhesion row)")
r("PLA","",B,P,"tensile_strength_break","17","MPa","Prusa Polymers method","printed Z",PR_PLA,"TDS v1.1 p2 'Typical material properties', Interlayer Adhesion","17 +/- 3; reported as interlayer adhesion, used here as the Z (between-layer) strength")
r("PLA","",B,P,"flexural_modulus","3100","MPa","ISO 178","printed XY",PR_PLA,L+", Flexural Modulus, Horizontal","3.1 +/- 0.1 GPa converted")
r("PLA","",B,P,"density","1.24","g/cm3","ISO 1183","not stated",PR_PLA,"TDS v1.1 p2 'Typical material properties', Density")
r("PLA","",B,P,"price_per_kg","30.69","USD/kg","retail listing (3DJake International)","not applicable","https://www.3djake.com/prusa/prusament-pla-galaxy-black-nfc","product page 'Prusament PLA Galaxy Black (NFC), 1.75 mm / 1000 g' $30.69",PRICE_NOTE.format(d=ACC)+"; excl. VAT; page said not available at the moment; prusa3d.com showed $29.99 regular / $23.99 sale for 1 kg Galaxy Black same day")

B, P = "UltiMaker", "PLA"
L = "TDS v2.00 (April 20, 2022) p2 'Mechanical properties' (file hosted as Ultimaker-PLA-TDS-v5.00.pdf)"
NU = "S5 Pro, AA0.4, 0.15 mm layers, 100% infill"
r("PLA","",B,P,"tensile_modulus","3250","MPa","ASTM D3039 (1 mm/min)","printed XY",UM_PLA,L+", XY (flat)","3250 +/- 119; "+NU)
r("PLA","",B,P,"tensile_modulus","3292","MPa","ASTM D3039 (1 mm/min)","printed YZ",UM_PLA,L+", YZ (side)","3292 +/- 101")
r("PLA","",B,P,"tensile_modulus","3071","MPa","ASTM D3039 (1 mm/min)","printed Z",UM_PLA,L+", Z (up)","3071 +/- 181")
r("PLA","",B,P,"tensile_strength_yield","52.5","MPa","ASTM D3039 (5 mm/min)","printed XY",UM_PLA,L+", XY","52.5 +/- 0.9")
r("PLA","",B,P,"tensile_strength_yield","59.0","MPa","ASTM D3039 (5 mm/min)","printed YZ",UM_PLA,L+", YZ","59.0 +/- 0.7")
r("PLA","",B,P,"tensile_strength_break","45.5","MPa","ASTM D3039 (5 mm/min)","printed XY",UM_PLA,L+", XY","45.5 +/- 1.1")
r("PLA","",B,P,"tensile_strength_break","56.0","MPa","ASTM D3039 (5 mm/min)","printed YZ",UM_PLA,L+", YZ","56.0 +/- 1.5")
r("PLA","",B,P,"tensile_strength_break","33.1","MPa","ASTM D3039 (5 mm/min)","printed Z",UM_PLA,L+", Z","33.1 +/- 2.8; no yield in Z")
r("PLA","",B,P,"elongation_break","7.8","%","ASTM D3039 (5 mm/min)","printed XY",UM_PLA,L+", XY","7.8 +/- 1.2")
r("PLA","",B,P,"elongation_break","2.0","%","ASTM D3039 (5 mm/min)","printed Z",UM_PLA,L+", Z","2.0 +/- 0.2")
r("PLA","",B,P,"flexural_modulus","3019","MPa","ISO 178 (1 mm/min)","printed XY",UM_PLA,L+", XY","3019 +/- 87")
r("PLA","",B,P,"density","1.24","g/cm3","ASTM D1505","not stated",UM_PLA,"TDS v2.00 p3 'Other properties', Specific gravity")

B, P = "Polymaker", "PolyLite PLA"
L = "TDS V5.4 'Mechanical properties' table"
NPL = "230 C, 50 C bed, 2 shells, 100% infill"
r("PLA","",B,P,"tensile_modulus","3426.9","MPa","ISO 527 / GB/T 1040","printed XY",PM_PLA,L+", Young's modulus (X-Y)","3426.9 +/- 64.8; "+NPL)
r("PLA","",B,P,"tensile_modulus","3064.9","MPa","ISO 527 / GB/T 1040","printed Z",PM_PLA,L+", Young's modulus (Z)","3064.9 +/- 83.4")
r("PLA","",B,P,"tensile_strength_break","52.3","MPa","ISO 527 / GB/T 1040","printed XY",PM_PLA,L+", Tensile strength (X-Y)","52.3 +/- 0.3; label 'tensile strength' (max stress)")
r("PLA","",B,P,"tensile_strength_break","40.5","MPa","ISO 527 / GB/T 1040","printed Z",PM_PLA,L+", Tensile strength (Z)","40.5 +/- 0.5")
r("PLA","",B,P,"elongation_break","6.3","%","ISO 527 / GB/T 1040","printed XY",PM_PLA,L+", Elongation at break (X-Y)","6.3 +/- 0.6")
r("PLA","",B,P,"elongation_break","1.8","%","ISO 527 / GB/T 1040","printed Z",PM_PLA,L+", Elongation at break (Z)","1.8 +/- 0.1")
r("PLA","",B,P,"flexural_modulus","3230.9","MPa","ISO 178 / GB/T 9341","printed XY",PM_PLA,L+", Bending modulus (X-Y)","3230.9 +/- 55.3")
r("PLA","",B,P,"density","1.17","g/cm3","ISO 1183 / GB/T 1033","not stated",PM_PLA,"TDS V5.4 'Physical properties', Density","1.17 at 23 C - low for PLA (others 1.24); recorded as stated")
r("PLA","",B,P,"price_per_kg","27.90","USD/kg","retail listing (3DJake International)","not applicable","https://www.3djake.com/polymaker/polylite-pla-black","product page 'Polymaker PolyLite PLA - Black, 1.75 mm / 1000 g' $27.90",PRICE_NOTE.format(d=ACC)+"; excl. VAT")

# --- moulded PLA reference (resin) ---
B, P = "NatureWorks", "Ingeo 4043D (resin)"
L = "Ingeo 4043D TDS '3D Printing Monofilament - General Purpose Grade', Typical Material Properties table"
NI = "MOULDED REFERENCE, not a filament: footnote (1) 'injection molded amorphous bars'"
r("PLA","",B,P,"tensile_modulus","3613","MPa","ASTM D882","injection-moulded",INGEO,L+", Tensile Modulus",NI+"; 524,000 psi x 0.0068948 = 3613 MPa (TDS prints '(3.6)', i.e. GPa)")
r("PLA","",B,P,"tensile_strength_yield","60","MPa","ASTM D882","injection-moulded",INGEO,L+", Tensile Yield Strength",NI+"; 8700 psi (60 MPa)")
r("PLA","",B,P,"tensile_strength_break","53","MPa","ASTM D882","injection-moulded",INGEO,L+", Tensile Strength at Break",NI+"; 7700 psi (53 MPa)")
r("PLA","",B,P,"elongation_break","6","%","ASTM D882","injection-moulded",INGEO,L+", Tensile Elongation",NI)
r("PLA","",B,P,"flexural_modulus","3827","MPa","ASTM D790","injection-moulded",INGEO,L+", Flexural Modulus",NI+"; 555,000 psi x 0.0068948 = 3827 MPa (TDS prints '(3.8)')")
r("PLA","",B,P,"density","1.24","g/cm3","ASTM D792","injection-moulded",INGEO,L+", Specific Gravity")

cols = ["row_id","material","shore_hardness","brand","product","property","value","unit","test_standard",
        "specimen","source_url","source_locator","accessed","notes"]
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    for i, row in enumerate(rows, 1):
        row["row_id"] = f"M{i:03d}"
        w.writerow(row)
print(len(rows), "rows")
