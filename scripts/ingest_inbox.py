#!/usr/bin/env python3
"""File PDFs you downloaded yourself (e.g. through MIT Libraries) into the corpus.

Workflow for paywalled / blocked items:
  1. Open catalog/mit_access_list.md, click an item's MIT link (Touchstone login in
     your browser), download the PDF.
  2. Save it into inbox/ named <id>.pdf (the id is shown in the list), or with any name
     -- the script also matches by DOI found inside the PDF, or by title words.
  3. python3 scripts/ingest_inbox.py   then   python3 scripts/ocr_mineru.py

Unmatched PDFs are filed under corpus/00_unsorted/ and added to the manifest so they are
still OCR'd and indexed.
"""
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import CATALOG, CORPUS, INBOX, ROOT, cat_dir, is_pdf, load_manifest, now, save_manifest, sha256_bytes, slugify  # noqa: E402

DOI_RE = re.compile(rb"10\.\d{4,9}/[^\s\"<>()\]]+", re.I)


def norm(s):
    return re.sub(r"[^a-z0-9 ]", " ", s.lower())


def match(path, blob, manifest):
    stem = path.stem
    if stem in manifest:
        return manifest[stem]
    dois = {m.decode("latin-1").rstrip(".,;").lower() for m in DOI_RE.findall(blob[:400000])}
    for r in manifest.values():
        if r.get("doi") and r["doi"].lower() in dois:
            return r
    words = set(norm(stem).split())
    best, score = None, 0
    for r in manifest.values():
        tw = set(w for w in norm(r.get("title", "")).split() if len(w) > 3)
        if tw:
            s = len(words & tw) / len(tw)
            if s > score:
                best, score = r, s
    return best if score >= 0.6 else None


def main():
    manifest = load_manifest()
    files = sorted(p for p in INBOX.iterdir() if p.suffix.lower() == ".pdf")
    if not files:
        print(f"inbox/ is empty. Put PDFs in {INBOX}")
        return
    for p in files:
        blob = p.read_bytes()
        if not is_pdf(blob):
            print(f"  SKIP {p.name}: not a PDF (maybe a login page saved by mistake)")
            continue
        r = match(p, blob, manifest)
        if r is None:
            rid = slugify(p.stem, 70)
            d = CORPUS / "00_unsorted" / "pdf"
            d.mkdir(parents=True, exist_ok=True)
            dest = d / f"{rid}.pdf"
            r = {"id": rid, "category": "scientific_publications", "title": p.stem, "source": "inbox (unmatched)"}
            manifest[rid] = r
        else:
            dest = cat_dir(r["category"], "pdf") / f"{r['id']}.pdf"
        shutil.move(str(p), dest)
        r.update(status="saved", reason="added manually (MIT Libraries / own download)", type="pdf",
                 file=str(dest.relative_to(ROOT)), sha256=sha256_bytes(blob), bytes=len(blob), fetched_at=now(), ocr="")
        print(f"  FILED {p.name} -> {r['file']}")
    save_manifest(manifest)
    print("Now run: python3 scripts/ocr_mineru.py && python3 scripts/build_index.py")


if __name__ == "__main__":
    main()
