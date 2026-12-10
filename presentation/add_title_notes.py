"""Put the title slide's speaker notes into the deck (build_deck.py has no notes on the title slide).
Reads 'title_notes:' from the outline's front block. Run after build_deck.py:
    python presentation/add_title_notes.py presentation/outline.md presentation/deck.pptx"""
import re
import sys
from pptx import Presentation

outline, deck = sys.argv[1], sys.argv[2]
front = open(outline).read().split("---")[1]
m = re.search(r"^title_notes:\s*(.+)$", front, re.M)
if not m:
    sys.exit("no title_notes: in the outline's front block")
prs = Presentation(deck)
prs.slides[0].notes_slide.notes_text_frame.text = m.group(1).strip()
prs.save(deck)
print("slide 1: title notes added,", len(m.group(1).split()), "words")
