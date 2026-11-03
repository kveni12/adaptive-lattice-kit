#!/usr/bin/env python3
"""Search the scholarly literature for accessible (cosmetic) packaging and related
computational-design work, and write a ranked, de-duplicated candidate list.

Sources (all official, keyless APIs):
  * OpenAlex  - broad index of journals/conferences/theses; carries Unpaywall OA links
  * arXiv     - preprints (mostly for the computational-design group)

Output: catalog/literature_candidates.csv (one row per unique work, best category).
Nothing is downloaded here; download.py does that.

    python3 scripts/search_literature.py [--per-query 40] [--mailto you@mit.edu]
"""
import argparse
import csv
import json
import math
import os
import re
import sys
import time
import urllib.parse
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(__file__))
from common import CATALOG, CONFIG, get_json, http_get, slugify  # noqa: E402

FIELDS = ["id", "category", "title", "authors", "year", "doi", "venue", "type", "cited_by",
          "is_oa", "oa_status", "pdf_url", "landing_url", "pmcid", "arxiv_id", "source",
          "score", "matched_queries", "abstract"]


def openalex_abstract(inv):
    if not inv:
        return ""
    pos = [(i, w) for w, idxs in inv.items() for i in idxs]
    return " ".join(w for _, w in sorted(pos))


def openalex_search(query, n, mailto):
    select = ("id,doi,title,publication_year,type,cited_by_count,open_access,best_oa_location,"
              "primary_location,authorships,abstract_inverted_index,ids")
    params = {"search": query, "per-page": min(n, 100), "select": select,
              "filter": "type:article|review|book-chapter|dissertation|preprint|proceedings-article|report"}
    if mailto:
        params["mailto"] = mailto
    if os.environ.get("OPENALEX_API_KEY"):
        params["api_key"] = os.environ["OPENALEX_API_KEY"]
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    try:
        data = get_json(url)
    except Exception as e:  # retry once without the type filter (filter syntax drift)
        params.pop("filter", None)
        try:
            data = get_json("https://api.openalex.org/works?" + urllib.parse.urlencode(params))
        except Exception as e2:
            print(f"  NOTE: OpenAlex failed for {query!r}: {e2}")
            return []
    out = []
    for w in data.get("results", []):
        doi = (w.get("doi") or "").replace("https://doi.org/", "").lower()
        oa = w.get("open_access") or {}
        best = w.get("best_oa_location") or {}
        prim = w.get("primary_location") or {}
        src = (prim.get("source") or {}) if prim else {}
        pmcid = ((w.get("ids") or {}).get("pmcid") or "").rsplit("/", 1)[-1]
        if pmcid and not pmcid.upper().startswith("PMC"):
            pmcid = "PMC" + pmcid
        authors = "; ".join(a["author"]["display_name"] for a in (w.get("authorships") or [])[:6]
                            if a.get("author"))
        out.append({
            "title": w.get("title") or "", "authors": authors, "year": w.get("publication_year") or "",
            "doi": doi, "venue": src.get("display_name") or "", "type": w.get("type") or "",
            "cited_by": w.get("cited_by_count") or 0, "is_oa": bool(oa.get("is_oa")),
            "oa_status": oa.get("oa_status") or "", "pdf_url": (best or {}).get("pdf_url") or "",
            "landing_url": (best or {}).get("landing_page_url") or prim.get("landing_page_url") or
                           (f"https://doi.org/{doi}" if doi else ""),
            "pmcid": pmcid.upper(), "arxiv_id": "", "source": "openalex",
            "abstract": openalex_abstract(w.get("abstract_inverted_index")),
        })
    return out


ATOM = "{http://www.w3.org/2005/Atom}"


def arxiv_search(query, n):
    q = " AND ".join(f'all:"{t}"' if " " in t else f"all:{t}" for t in query.split()[:4])
    url = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": q, "start": 0, "max_results": min(n, 50)})
    try:
        blob, _, _ = http_get(url, check_robots=False)
        time.sleep(3)  # arXiv API etiquette
        root = ET.fromstring(blob)
    except Exception as e:
        print(f"  NOTE: arXiv failed for {query!r}: {e}")
        return []
    out = []
    for e in root.findall(f"{ATOM}entry"):
        aid = (e.findtext(f"{ATOM}id") or "").rsplit("/abs/", 1)[-1]
        aid_nov = re.sub(r"v\d+$", "", aid)
        doi_el = e.find("{http://arxiv.org/schemas/atom}doi")
        out.append({
            "title": " ".join((e.findtext(f"{ATOM}title") or "").split()),
            "authors": "; ".join(a.findtext(f"{ATOM}name") for a in e.findall(f"{ATOM}author")[:6]),
            "year": (e.findtext(f"{ATOM}published") or "")[:4], "doi": (doi_el.text.lower() if doi_el is not None else ""),
            "venue": "arXiv", "type": "preprint", "cited_by": 0, "is_oa": True, "oa_status": "green",
            "pdf_url": f"https://arxiv.org/pdf/{aid_nov}", "landing_url": f"https://arxiv.org/abs/{aid_nov}",
            "pmcid": "", "arxiv_id": aid_nov, "source": "arxiv",
            "abstract": " ".join((e.findtext(f"{ATOM}summary") or "").split()),
        })
    return out


def relevance(rec, require):
    text = f" {rec['title']} {rec['abstract']} ".lower()
    hits = []
    for terms in require:
        h = [t for t in terms if t in text]
        if not h:
            return 0
        hits.append(len(set(h)))
    title = rec["title"].lower()
    title_bonus = sum(1 for terms in require for t in terms if t in title)
    return sum(hits) + title_bonus + math.log1p(int(rec["cited_by"] or 0)) / 2


def norm_title(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())[:80]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--per-query", type=int, default=None)
    ap.add_argument("--mailto", default=os.environ.get("OPENALEX_MAILTO", ""),
                    help="optional: joins OpenAlex's polite pool")
    ap.add_argument("--no-arxiv", action="store_true")
    args = ap.parse_args()

    cfg = json.loads((CONFIG / "queries.json").read_text())
    per_q = args.per_query or cfg.get("per_query", 40)
    found = {}   # key -> rec

    for group in cfg["groups"]:
        cat, require = group["category"], group["require"]
        for q in group["queries"]:
            recs = openalex_search(q, per_q, args.mailto)
            if not args.no_arxiv and cat == "computational_design_prior_work":
                recs += arxiv_search(q, 25)
            kept = 0
            for r in recs:
                if not r["title"]:
                    continue
                s = relevance(r, require)
                if s <= 0:
                    continue
                key = r["doi"] or norm_title(r["title"])
                alt = norm_title(r["title"])
                prev = found.get(key) or next((v for v in found.values() if norm_title(v["title"]) == alt), None)
                if prev:
                    prev["matched_queries"] += f" | {q}"
                    prev["score"] = max(prev["score"], s) + 0.5   # found by several queries
                    if not prev["pdf_url"] and r["pdf_url"]:
                        prev["pdf_url"] = r["pdf_url"]
                    continue
                r.update(category=cat, score=s, matched_queries=q)
                found[key] = r
                kept += 1
            print(f"SEARCH [{cat}] {q!r}: {len(recs)} hits, {kept} new relevant")

    rows = sorted(found.values(), key=lambda r: (r["category"], -r["score"]))
    for r in rows:
        first = (r["authors"].split(";")[0].split() or ["anon"])[-1]
        r["id"] = slugify(f"{r['year']}-{first}-{' '.join(r['title'].split()[:7])}", 70)
        r["score"] = round(r["score"], 2)
        r["abstract"] = r["abstract"][:1500]
    CATALOG.mkdir(parents=True, exist_ok=True)
    out = CATALOG / "literature_candidates.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    by_cat = {}
    for r in rows:
        by_cat.setdefault(r["category"], [0, 0])
        by_cat[r["category"]][0] += 1
        by_cat[r["category"]][1] += 1 if (r["pdf_url"] or r["pmcid"]) else 0
    for c, (n, oa) in by_cat.items():
        print(f"DONE [{c}]: {n} relevant works, {oa} with an open-access PDF route")
    print(f"WROTE {out}")


if __name__ == "__main__":
    main()
