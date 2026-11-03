#!/usr/bin/env python3
"""Build human-readable indexes from catalog/manifest.csv.

  catalog/INDEX.md            everything, grouped by category, with links to PDF / OCR / text
  catalog/mit_access_list.md  items not openly downloadable, with MIT Libraries proxy links
                              and the filename to save them under in inbox/
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import CATALOG, CATEGORIES, load_manifest  # noqa: E402

TITLES = {
    "guidelines_standards": "Guidelines & standards",
    "regulatory": "Regulatory documents",
    "scientific_publications": "Scientific publications (packaging accessibility)",
    "computational_design_prior_work": "Computational design – prior work",
    "use_cases_industry": "Industry use cases",
    "user_groups_advocacy": "User groups & advocacy",
    "discussions_community": "Discussions & community",
    "best_practices_toolkits": "Best practices & toolkits",
}


def cell(s, n=110):
    s = " ".join(str(s or "").split()).replace("|", "/")
    return s if len(s) <= n else s[: n - 1] + "…"


def main():
    rows = list(load_manifest().values())
    by = {c: [r for r in rows if r["category"] == c] for c in CATEGORIES}

    out = ["# Accessible cosmetic packaging – corpus index", "",
           "Generated from `catalog/manifest.csv`. Paths are relative to `accessible-cosmetic-packaging/`.", "",
           "| Category | Items | Saved | OCR'd | Needs MIT / manual |", "|---|---:|---:|---:|---:|"]
    for c, rs in by.items():
        saved = sum(r["status"] == "saved" for r in rs)
        ocr = sum(bool(r.get("ocr")) and not r["ocr"].startswith("failed") for r in rs)
        need = sum(r["status"] in ("paywalled", "oa_blocked", "failed") for r in rs)
        out.append(f"| {TITLES[c]} | {len(rs)} | {saved} | {ocr} | {need} |")
    for c, rs in by.items():
        if not rs:
            continue
        out += ["", f"## {TITLES[c]}", "", "| Year | Title | Org / authors | Status | Files |", "|---|---|---|---|---|"]
        for r in sorted(rs, key=lambda r: (r["status"] != "saved", -int(r["year"] or 0) if str(r["year"]).isdigit() else 0)):
            files = []
            if r["status"] == "saved" and r.get("file"):
                files.append(f"[{r['type'] or 'file'}](../{r['file']})")
            if r.get("ocr") and not r["ocr"].startswith("failed"):
                files.append(f"[ocr](../{r['ocr']})")
            if r.get("type") == "html" and r["status"] in ("saved", "paywalled"):
                files.append(f"[text](../corpus/{CATEGORIES[c]}/text/{r['id']}.md)")
            files.append(f"[card](../corpus/{CATEGORIES[c]}/metadata/{r['id']}.md)")
            link = f"[{cell(r['title'])}]({r['url']})" if r.get("url") else cell(r["title"])
            out.append(f"| {r['year']} | {link} | {cell(r.get('org') or r.get('authors'), 50)} | {r['status']} | {' · '.join(files)} |")
    (CATALOG / "INDEX.md").write_text("\n".join(out) + "\n", encoding="utf-8")

    need = [r for r in rows if r["status"] in ("paywalled", "oa_blocked", "failed")]
    m = ["# Items to fetch through MIT Libraries (or by hand)", "",
         "These could not be downloaded openly by the scripts (paywall, bot check, robots.txt, or dead link).",
         "Click **MIT link** (routes through libproxy.mit.edu – sign in with Touchstone), download the PDF,",
         "save it into `inbox/` as the filename shown, then run:", "",
         "```", "python3 scripts/ingest_inbox.py && python3 scripts/ocr_mineru.py && python3 scripts/build_index.py", "```", "",
         "`oa_blocked` = open access, but the host refused scripted download; a normal browser usually works.",
         "Standards (ISO/EN/JIS) are sold per document; check the MIT Libraries standards guide",
         "(https://libguides.mit.edu/standards) for subscription access.", ""]
    for c in CATEGORIES:
        rs = [r for r in need if r["category"] == c]
        if not rs:
            continue
        m += [f"## {TITLES[c]} ({len(rs)})", "", "| Save as | Title | Status | Links |", "|---|---|---|---|"]
        for r in rs:
            links = [f"[source]({r['url']})"] if r.get("url") else []
            if r.get("mit_link"):
                links.insert(0, f"[MIT link]({r['mit_link']})")
            elif r.get("url"):
                links.insert(0, f"[MIT link](https://libproxy.mit.edu/login?url={r['url']})")
            m.append(f"| `{r['id']}.pdf` | {cell(r['title'], 90)} ({r['year']}) | {r['status']}: {cell(r.get('reason'), 50)} | {' · '.join(links)} |")
        m.append("")
    (CATALOG / "mit_access_list.md").write_text("\n".join(m) + "\n", encoding="utf-8")
    print(f"WROTE catalog/INDEX.md ({len(rows)} items) and catalog/mit_access_list.md ({len(need)} items)")


if __name__ == "__main__":
    main()
