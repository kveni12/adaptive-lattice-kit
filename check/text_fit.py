"""Lay out every slide text box with Arial metrics (PIL) and flag any whose text needs more height than the box has.
Used because Keynote/PowerPoint could not be scripted to render the deck here.
    ../docs-env/bin/python check/text_fit.py presentation/deck.pptx"""
import sys
from pptx import Presentation
from PIL import ImageFont
F = {False: "/System/Library/Fonts/Supplemental/Arial.ttf", True: "/System/Library/Fonts/Supplemental/Arial Bold.ttf"}
E = 914400


def n_lines(text, font, wpt):
    n = 0
    for para in text.split("\n"):
        cur, n = "", n + 1
        for w in para.split(" "):
            t = (cur + " " + w).strip()
            if font.getlength(t) > wpt and cur:
                n, cur = n + 1, w
            else:
                cur = t
    return n


bad = 0
for si, s in enumerate(Presentation(sys.argv[1]).slides, 1):
    for sh in s.shapes:
        if not sh.has_text_frame or not sh.text_frame.text.strip():
            continue
        tf = sh.text_frame
        wpt = (sh.width - (tf.margin_left or 91440) - (tf.margin_right or 91440)) / E * 72
        hpt = (sh.height - (tf.margin_top or 45720) - (tf.margin_bottom or 45720)) / E * 72
        h = 0
        for para in tf.paragraphs:
            if not para.runs:
                h += 14.4
                continue
            sz = max((r.font.size.pt if r.font.size else 18) for r in para.runs)
            f = ImageFont.truetype(F[any(bool(r.font.bold) for r in para.runs)], int(round(sz * 10)))
            h += n_lines("".join(r.text for r in para.runs), f, wpt * 10) * sz * 1.2
        if h > hpt + 1:
            bad += 1
            print(f"slide {si}: needs {h:.0f} pt, box has {hpt:.0f} pt: {tf.text[:60]!r}")
print("overflowing text boxes:", bad)
