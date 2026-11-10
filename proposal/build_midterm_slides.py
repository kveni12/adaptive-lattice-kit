"""Midterm slides for a 4–5 minute review. Speaker notes are in the notes pane.

Run from anywhere: python3 proposal/build_midterm_slides.py
Writes proposal/midterm_review.pptx
"""
import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
FIG = os.path.join(ROOT, "lattice-kit", "figures")
OUT = os.path.join(HERE, "midterm_review.pptx")

NAVY = RGBColor(0x1B, 0x2A, 0x4A)
TEAL = RGBColor(0x0E, 0x5C, 0x5C)
INK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x4B, 0x55, 0x63)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CREAM = RGBColor(0xF4, 0xF1, 0xEA)
RULE = RGBColor(0xD5, 0xDB, 0xE3)

W, H = Inches(13.333), Inches(7.5)


def _set_run(run, text, size, bold, color, font="Calibri"):
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font


def add_text(slide, text, x, y, w, h, size=20, bold=False, color=INK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(0)
        _set_run(p.add_run(), line, size, bold, color)
    tf._txBody.bodyPr.set("anchor", {MSO_ANCHOR.TOP: "t", MSO_ANCHOR.MIDDLE: "ctr", MSO_ANCHOR.BOTTOM: "b"}[anchor])
    return box


def add_bullets(slide, items, x, y, w, h, size=20, color=INK, spacing=10):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.level = 0
        p.space_after = Pt(spacing)
        run = p.add_run()
        _set_run(run, item, size, False, color)
    return box


def rect(slide, x, y, w, h, color):
    shape = slide.shapes.add_shape(1, x, y, w, h)  # MSO_SHAPE.RECTANGLE = 1
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    # drop the default shadow
    sp_pr = shape.fill._xPr.getparent()
    effect = sp_pr.find(qn("a:effectLst"))
    if effect is not None:
        sp_pr.remove(effect)
    return shape


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text.strip()


def chrome(slide, kicker, page, n=7):
    rect(slide, 0, 0, W, Inches(0.08), TEAL)
    add_text(slide, kicker, Inches(0.55), Inches(0.22), Inches(9), Inches(0.32), 13, True, TEAL)
    add_text(slide, f"{page}  /  {n}", Inches(11.4), Inches(7.05), Inches(1.4), Inches(0.3), 12, False, MUTED, PP_ALIGN.RIGHT)
    add_text(slide, "Planning numbers. No cap has been measured yet.", Inches(0.55), Inches(7.05), Inches(8), Inches(0.3), 12, False, MUTED)


def build():
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    prs.core_properties.title = "Adaptive Lattice Kit — midterm review"
    prs.core_properties.author = "Kathleen Zhang"
    blank = prs.slide_layouts[6]

    # 1. Title
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, Inches(0.18), H, TEAL)
    add_text(s, "MIDTERM REVIEW", Inches(0.7), Inches(1.45), Inches(11), Inches(0.35), 14, True, TEAL)
    add_text(s, "What actually improves\non accessible cosmetic caps", Inches(0.7), Inches(1.9), Inches(11), Inches(2.1), 40, True, NAVY)
    add_text(s, "Three results the calculation can defend. The original lattice pitch is not one of them.",
             Inches(0.7), Inches(4.3), Inches(10), Inches(0.8), 20, False, INK)
    add_text(s, "Kathleen Zhang   ·   Adaptive Lattice Kit   ·   about 5 minutes",
             Inches(0.7), Inches(6.3), Inches(10), Inches(0.4), 16, False, MUTED)
    notes(s, """
Start with the claim, not the hardware. Accessible caps already exist. What does not exist is a design whose geometry says who cannot open the pack, and why. We built that calculation for small cosmetic caps. Three results are actually new. The first is that our original idea, one sleeve that fits many sizes and still turns the cap, does not work.
""")

    # 2. SOTA
    s = prs.slides.add_slide(blank)
    chrome(s, "WHERE THE FIELD STOPS", 2)
    add_text(s, "Accessible packaging is still a checklist\nor a one-off object", Inches(0.55), Inches(0.6), Inches(12), Inches(1.3), 32, True, NAVY)
    add_bullets(s, [
        "Holders that fit many products already exist. GrabAssure, US 11,517,101, grips a lipstick or brush. It does not turn a cap.",
        "Winged lids and jar openers already cut the force. They are one product, or they are built for food jars.",
        "Reprise prints a custom adaptation per object. It does no force or torque analysis.",
        "Guidelines use one number, such as 22.2 N for a palm push. Cambridge exclusion is a survey rating, not a force from the geometry.",
        "No published opening torque exists for a lipstick, mascara, compact, or pump.",
    ], Inches(0.55), Inches(2.15), Inches(12.2), Inches(4.5), 20, INK, 12)
    notes(s, """
Do not tour the literature. Each existing method stops early. A holder fits many sizes but only holds. A winged lid opens one bottle. Reprise prints one piece per object and never asks how hard the opening is. Guidelines use one force, or a survey rating that is not tied to the geometry. And no one has published the opening torque of a lipstick, mascara, compact, or pump. A new grip alone is not past the state of the art. A calculation that separates a weak hand from a failing mechanism would be.
""")

    # 3. The object
    s = prs.slides.add_slide(blank)
    chrome(s, "WHAT WE BUILT", 3)
    add_text(s, "A strap clamp, not a passive sleeve", Inches(0.55), Inches(0.6), Inches(6.4), Inches(1.2), 30, True, NAVY)
    add_bullets(s, [
        "Push on a 70 mm handle tightens a strap around a TPU liner.",
        "One jaw covers caps from 15 to 35 mm.",
        "The strap, not the lattice, supplies the grip pressure.",
        "Geometry says the handle bears on the +Y jaw, and that contact tightens the strap.",
        "Closure torques, material limits, friction, and hand strength are sourced tables. They are not yet our measurements.",
    ], Inches(0.55), Inches(2.0), Inches(6.3), Inches(4.6), 18, INK, 10)
    s.shapes.add_picture(os.path.join(FIG, "cad_assembly.png"), Inches(7.15), Inches(1.15), Inches(5.7), Inches(5.3))
    notes(s, """
Name the parts in the picture: gold handle, blue strap, green liner, gray cap. We dropped the passive sleeve, because a sleeve soft enough for a large cap cannot squeeze a small one. The push itself tightens the strap. The geometry says that push bears on the near jaw. A printed kit still has to be filmed to confirm the strap was routed there. Skip the pump topper. It is not the new part. The numbers behind this are sourced tables, not our own measurements yet.
""")

    # 4. Lattice negative result
    s = prs.slides.add_slide(blank)
    chrome(s, "RESULT 1  ·  PAST THE STATE OF THE ART", 4)
    add_text(s, "A lattice that fits many caps\ncannot also turn them", Inches(0.55), Inches(0.55), Inches(7.2), Inches(1.35), 30, True, NAVY)
    add_bullets(s, [
        "Cells soft enough to stretch from 15 to 35 mm press a 15 mm cap at 0.2–17 kPa.",
        "Not slipping on that cap needs about 141 kPa dry, and about 354 kPa with lotion.",
        "On the same strap, a lattice liner and a solid TPU sleeve slip at the same torque: 1.50 N·m dry and 0.64 N·m with lotion, on a 15 mm cap.",
        "Nobody had published this fit-versus-grip limit for cosmetic caps. The lattice does not beat a plain sleeve.",
    ], Inches(0.55), Inches(2.1), Inches(6.6), Inches(4.5), 17, INK, 10)
    s.shapes.add_picture(os.path.join(FIG, "unitcell_tradeoff.png"), Inches(7.35), Inches(1.35), Inches(5.5), Inches(5.15))
    notes(s, """
Linger here. The plot is sixty cells. Soft cells, on the left, can stretch onto a bigger cap, and they cannot press. Stretchable cells put under 20 kilopascals on a 15 millimeter cap. Avoiding slip needs about 140 dry and about 350 with lotion. Then the comparison that decides the claim: on the same strap, the lattice and a solid sleeve slip at the same torque, 1.5 newton-metres dry and 0.64 with lotion. The cell shape adds no friction. Say explicitly that this negative result is the improvement. Do not claim the lattice opens better than a plain sleeve.
""")

    # 5. Capstan
    s = prs.slides.add_slide(blank)
    chrome(s, "RESULT 2  ·  PAST THE STATE OF THE ART", 5)
    add_text(s, "A thick soft liner breaks\nthe ordinary belt formula", Inches(0.55), Inches(0.6), Inches(12), Inches(1.4), 32, True, NAVY)
    add_bullets(s, [
        "The usual capstan formula assumes the belt friction acts at the same radius as the belt tension.",
        "On our liner the friction is at the cap, and the strap tension is outside a 3 mm wall. The ordinary formula overpredicts the slip torque by 1.3 to 2.3 times.",
        "The corrected form, tension ratio exp(μ · φ · R_cap / r), matches a contact simulation within 1 to 10 percent.",
        "Packaging models treat the grip as a rigid drum. A printed liner is not one. That correction is new for this class of aid.",
    ], Inches(0.55), Inches(2.3), Inches(12.2), Inches(4.2), 22, INK, 14)
    notes(s, """
A strap wrench is old. The new piece is the liner. The textbook belt formula puts friction and tension at the same radius. Here friction is on the cap and the strap sits 3 millimeters outside it, so the same tension makes less torque. The plain formula is high by 1.3 to 2.3 times. Separating the two radii matches a contact simulation within 1 to 10 percent. Packaging models treat the grip as a rigid drum. A printed liner is not one. The lotion numbers on the next slide use this corrected formula.
""")

    # 6. Exclusion
    s = prs.slides.add_slide(blank)
    chrome(s, "RESULT 3  ·  PAST THE STATE OF THE ART", 6)
    add_text(s, "The hand can push.\nThe strap cannot, once lotion is on it.", Inches(0.55), Inches(0.55), Inches(12), Inches(1.35), 30, True, NAVY)
    # three stat cards
    cards = [
        ("0% → 30%", "Bare hand, women 56+", "Share who cannot produce\n0.40 to 1.16 N·m. Silva, n = 30."),
        ("under 1%", "With the 70 mm handle", "Push is 5.7–16.6 N. Almost no\none fails the pinch stand-in."),
        ("100% from 24 mm", "Same handle, with lotion", "μ = 0.15 yields the strap.\nAt μ = 0.16, one cap holds."),
    ]
    for i, (big, title, body) in enumerate(cards):
        x = Inches(0.55 + i * 4.2)
        rect(s, x, Inches(2.2), Inches(3.95), Inches(3.9), CREAM)
        add_text(s, big, x + Inches(0.25), Inches(2.4), Inches(3.5), Inches(0.9), 28, True, TEAL)
        add_text(s, title, x + Inches(0.25), Inches(3.35), Inches(3.5), Inches(0.7), 16, True, NAVY)
        add_text(s, body, x + Inches(0.25), Inches(4.15), Inches(3.5), Inches(1.5), 16, False, INK)
    notes(s, """
Read the cards left to right. Bare hands: none of the thirty Silva women aged fifty-six and over miss the small cap, and about thirty percent miss the large one. The handle turns that into a push of 6 to 17 newtons, which excludes under one percent. A 22 newton checklist would say the kit passes. Lotion changes it. At a friction of 0.15 the strap yields from 24 millimeters up, so the kit excludes everyone, however strong they are. That split, hand versus mechanism, is what a single force limit cannot see. Be honest that it is sensitive: the 35 millimeter cap is at 5.01 megapascals, and at a friction of 0.16 one of those caps holds.
""")

    # 7. Close
    s = prs.slides.add_slide(blank)
    chrome(s, "WHAT TO TAKE, AND WHAT IS NEXT", 7)
    add_text(s, "Three improvements.\nThen a measurement.", Inches(0.55), Inches(0.55), Inches(12), Inches(1.3), 32, True, NAVY)
    add_bullets(s, [
        "New: a passive lattice cannot both fit 15–35 mm and transmit opening torque. A solid sleeve matches it.",
        "New: the belt formula has to use two radii once the liner is thick and soft. Contact simulation checks it.",
        "New: exclusion splits into “the hand is too weak” and “the oily strap yields.” The second one dominates.",
        "Next, before any new mechanism: measure 8–12 real caps, dry and with lotion. A 2.7 mm strap covers the mid torques. The high band needs about 4.1 mm, or a nylon webbing.",
    ], Inches(0.55), Inches(2.15), Inches(12.2), Inches(4.3), 22, INK, 14)
    notes(s, """
Restate only the three claims. The lattice cannot both fit and turn the cap, and a solid sleeve matches it. The belt formula needs two radii once the liner is soft. People are excluded by lotion on the strap, not by the push. Then one limit: these torques are factory tables, and the lotion friction is a proxy. Next we measure eight to twelve real caps, dry and with lotion. If friction stays near 0.15, we change the strap, not the lattice. A 2.7 millimeter strap covers the middle torques. The high band needs about 4.1 millimeters, or nylon webbing. If asked about the inverse-designed liner, say it is Chen 2014 on one cap, and on a second cap it was almost the same as a plain liner, so it is not one of the claims.
""")

    prs.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
