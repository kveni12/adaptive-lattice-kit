"""Controlled vocabulary for cross-indexing the corpus.

Each topic: (facet, topic, regex). A document is tagged with a topic when the pattern
matches at least MIN_HITS times in its text, or at least once in its title. Edit freely;
re-run build_knowledge_base.py to re-tag.
"""

MIN_HITS = 2

TOPICS = [
    # --- who ---
    ("user_group", "older-adults", r"\b(older (adults?|people|consumers|persons|women|men)|elderly|seniors?|ageing|aging population|geriatric)\b"),
    ("user_group", "arthritis-rheumatic", r"\b(arthritis|rheumat\w*|osteoarthritis)\b"),
    ("user_group", "visual-impairment", r"\b(visual(ly)? impair\w*|low vision|partially sighted|sight loss|vision loss)\b"),
    ("user_group", "blind", r"\bblind(ness)?\b"),
    ("user_group", "limb-difference", r"\b(limb (difference|loss|deficiency)|amputee|amputation|one[- ]hand(ed)?|single[- ]hand(ed)?|upper[- ](extremity|limb) (disabilit|impair))\w*"),
    ("user_group", "tremor-parkinsons", r"\b(tremors?|parkinson'?s?)\b"),
    ("user_group", "stroke-hemiplegia", r"\b(stroke|hemipleg\w*|hemipares\w*)\b"),
    ("user_group", "cerebral-palsy", r"\bcerebral palsy\b"),
    ("user_group", "dexterity-impairment", r"\b(dexterity|manual ability|hand function|fine motor)\b"),
    ("user_group", "cognitive-impairment", r"\b(cognitive (impair|disab|decline)\w*|dementia|learning disabilit\w*)\b"),
    ("user_group", "children", r"\b(child[- ]resistant|children)\b"),
    # --- what task ---
    ("task", "opening", r"\b(open(ing|ability|s)?|ease of opening|openab\w*)\b"),
    ("task", "reclosing", r"\b(reclos\w*|resealab\w*|re-?seal\w*|closing)\b"),
    ("task", "dispensing", r"\b(dispens\w*|pump(ing|s)?|squeez\w*|actuat\w*)\b"),
    ("task", "applying", r"\b(appl(y|ying|ication of) (makeup|make-up|cosmetics?|product|mascara|eyeliner|lipstick)|applicator\w*)\b"),
    ("task", "identifying", r"\b(identif(y|ying|ication) (the )?(product|shade|colou?r|content)|product identification|distinguish\w*)\b"),
    ("task", "reading-information", r"\b(legib\w*|readab\w*|reading (the )?labels?|label information)\b"),
    ("task", "gripping", r"\b(grip(ping|s)?|grasp(ing|s)?|prehension)\b"),
    ("task", "twisting", r"\b(twist\w*|wrist torque|turning torque|screw(ing)?)\b"),
    ("task", "peeling-tearing", r"\b(peel\w*|tear(ing)?|tear[- ]notch)\b"),
    # --- package component ---
    ("component", "screw-cap-closure", r"\b(screw[- ]?caps?|closures?|bottle caps?|lids?)\b"),
    ("component", "flip-top-hinge", r"\b(flip[- ]?tops?|hinged (cap|lid)|snap[- ]?caps?)\b"),
    ("component", "pump-dispenser", r"\b(pumps?|dispensers?|sprayers?|trigger spray|airless)\b"),
    ("component", "dropper", r"\bdroppers?\b"),
    ("component", "jar", r"\bjars?\b"),
    ("component", "tube", r"\b(squeeze )?tubes?\b"),
    ("component", "compact-palette", r"\b(compacts?|palettes?|powder case)\b"),
    ("component", "lipstick", r"\blip(stick|gloss|balm)s?\b"),
    ("component", "mascara-eyeliner", r"\b(mascara|eyeliner|eye ?liner|wand)\b"),
    ("component", "blister-ptp", r"\b(blister|press[- ]through|PTP)\b"),
    ("component", "pouch-sachet", r"\b(pouch(es)?|sachets?|flexible packag\w*)\b"),
    ("component", "bottle", r"\bbottles?\b"),
    # --- design property ---
    ("property", "torque", r"\b(torque|N[·.\s]?m\b|Nm\b)"),
    ("property", "grip-strength", r"\bgrip (strength|force)\b"),
    ("property", "pinch-strength", r"\b(pinch (strength|force)|key pinch|lateral pinch|tip pinch)\b"),
    ("property", "diameter-size", r"\b(cap|closure|lid|jar) (diameter|size)\b"),
    ("property", "friction-texture", r"\b(friction|knurl\w*|textur\w*|ribbed|anti-?slip)\b"),
    ("property", "actuation-force", r"\b(actuation|activation|opening|peel) force\b"),
    ("property", "contrast-colour", r"\b(colou?r contrast|contrast ratio|luminance contrast|high contrast)\b"),
    ("property", "font-size", r"\b(font size|type ?size|x-height|point size|typeface)\b"),
    ("property", "braille", r"\bbraille\b"),
    ("property", "tactile-marking", r"\b(tactile (mark|cue|symbol|indicat|warning|stripe|graphic|feature)\w*|raised (dots?|lines?|symbols?)|embossed?\w*)\b"),
    ("property", "shape-coding", r"\b(shape[- ]cod\w*|form factor|ergonomic shape)\b"),
    ("property", "weight-mass", r"\b(weight of the (package|container|product)|lightweight)\b"),
    # --- method ---
    ("method", "user-trial", r"\b(user (trial|test\w*|study)|usability (test|study|evaluation)|participants)\b"),
    ("method", "survey-interview", r"\b(survey|questionnaire|interviews?|focus groups?)\b"),
    ("method", "biomechanical-measurement", r"\b(dynamometer|force (sensor|transducer|gauge|plate)|torque (meter|sensor|transducer)|electromyograph\w*|EMG)\b"),
    ("method", "finite-element", r"\b(finite[- ]element|FEA|FEM)\b"),
    ("method", "digital-human-model", r"\b(digital human model\w*|DHM|biomechanical model|musculoskeletal model)\b"),
    ("method", "grasp-simulation", r"\b(grasp(ing)? (simulation|synthesis|planning)|hand model|digital hand)\b"),
    ("method", "parametric-design", r"\b(parametric(ally)?|parameteri[sz]ed)\b"),
    ("method", "generative-optimisation", r"\b(generative design|topology optimi[sz]ation|shape optimi[sz]ation|design optimi[sz]ation|genetic algorithm|evolutionary)\b"),
    ("method", "machine-learning", r"\b(machine learning|deep learning|neural network|artificial intelligence|\bAI\b)\b"),
    ("method", "additive-manufacturing", r"\b(3D[- ]print\w*|additive(ly)? manufactur\w*|fused (deposition|filament))\b"),
    ("method", "exclusion-calculation", r"\b(exclusion (calculator|estimat\w*|audit)|design exclusion|capability (data|loss))\b"),
    ("method", "co-design", r"\b(co-?design\w*|participatory design|user[- ]centred|user[- ]centered|human[- ]centred|human[- ]centered)\b"),
    ("method", "anthropometry", r"\b(anthropometr\w*|hand (dimensions?|size|length|breadth))\b"),
    ("method", "eye-tracking", r"\beye[- ]?track\w*\b"),
    # --- standards / regulation ---
    ("standard", "ISO-17480", r"ISO\s?17480"),
    ("standard", "ISO-19809", r"ISO\s?19809"),
    ("standard", "ISO-17351", r"ISO\s?17351"),
    ("standard", "ISO-22015", r"ISO\s?22015"),
    ("standard", "ISO-11156", r"ISO\s?11156"),
    ("standard", "ISO-8317", r"ISO\s?8317|child[- ]resistant packag"),
    ("standard", "CEN-TS-15945", r"15945"),
    ("standard", "ISO-IEC-Guide-71", r"Guide\s?71"),
    ("standard", "JIS", r"\bJIS\s?S\s?00\d\d"),
    ("regulation", "EU-cosmetics-regulation", r"(1223/2009|Cosmetics? Regulation)"),
    ("regulation", "European-Accessibility-Act", r"(2019/882|European Accessibility Act)"),
    ("regulation", "EU-PPWR", r"(2025/40|Packaging and Packaging Waste)"),
    ("regulation", "FDA-MoCRA", r"\b(FDA|MoCRA|Modernization of Cosmetics Regulation|FD&C Act)\b"),
    ("regulation", "ADA", r"\b(Americans with Disabilities Act|\bADA\b)"),
    # --- technology & sustainability ---
    ("technology", "navilens-qr", r"\b(NaviLens|QR codes?)\b"),
    ("technology", "nfc-rfid", r"\b(NFC|RFID|near[- ]field)\b"),
    ("technology", "voice-app", r"\b(voice (assistant|enabled|control)|smartphone app\w*|mobile app\w*|screen reader)\b"),
    ("technology", "smart-packaging", r"\b(smart|intelligent|connected) packag\w*"),
    ("sustainability", "recyclability", r"\b(recycl\w*|mono-?material|circular\w*)\b"),
    ("sustainability", "refill-reuse", r"\b(refill\w*|reusab\w*|reuse)\b"),
    # --- domain ---
    ("domain", "cosmetics-beauty", r"\b(cosmetics?|beauty|makeup|make-up|skincare|skin care|personal care|toiletr\w*)\b"),
    ("domain", "pharmaceutical", r"\b(pharmac\w*|medication|medicines?|drugs?|pill|tablets?)\b"),
    ("domain", "food-beverage", r"\b(food|beverage|drink|milk|PET bottle)\b"),
]

# Units for the design-value extractor: (unit label, regex for the number+unit)
_NUM = r"(\d+(?:[.,]\d+)?(?:\s?(?:[-–]|to|±)\s?\d+(?:[.,]\d+)?)?)"
UNITS = [
    ("N·m", _NUM + r"\s?(?:N[·.\s]?m|Nm|newton[- ]met(?:er|re)s?)\b"),
    ("N·cm", _NUM + r"\s?(?:N[·.\s]?cm|Ncm)\b"),
    ("N", _NUM + r"\s?(?:N|newtons?)\b(?![·./\w])"),
    ("kgf", _NUM + r"\s?(?:kgf|kg[- ]?force|kilogram[- ]force)\b"),
    ("lbf", _NUM + r"\s?(?:lbf|lb[- ]?in|in[- ]?lb|pounds?[- ]force)\b"),
    ("mm", _NUM + r"\s?mm\b"),
    ("pt", _NUM + r"\s?(?:pt|point)\b(?= (?:font|type|text|size))"),
]
# Only keep values whose sentence mentions one of these (keeps the table design-relevant)
VALUE_CONTEXT = (r"torque|grip|pinch|force|strength|open|closure|cap|lid|jar|bottle|pump|diameter|"
                 r"braille|dot|tactile|font|x-height|peel|press|squeez|actuat|wrist|finger|thumb|hand")
