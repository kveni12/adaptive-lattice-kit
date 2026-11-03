#!/usr/bin/env python3
"""Download and organise the corpus.

Two inputs:
  config/seed_sources.json          curated guidelines, regulations, use cases, advocacy
                                    reports, discussions, toolkits (PDF or HTML)
  catalog/literature_candidates.csv ranked scholarly works from search_literature.py

For each item it saves the raw bytes under corpus/<NN_category>/{pdf,html}/<id>.<ext>,
writes a readable text/metadata card under corpus/<NN_category>/text|metadata/, and
records everything in catalog/manifest.csv (status, reason, sha256, MIT proxy link).

Rules it keeps: reads robots.txt and waits out crawl delays; never retries a 403/bot check
with another identity; never touches a paywall. Anything it cannot fetch openly is
recorded with an MIT Libraries proxy link (catalog/mit_access_list.md) so you can fetch it
in your own browser through Touchstone, drop it in inbox/, and run ingest_inbox.py.

    python3 scripts/download.py [--top-sci 100] [--top-comp 70] [--only seeds|literature]
"""
import argparse
import csv
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(__file__))
from common import (CATALOG, CATEGORIES, CONFIG, cat_dir, get_json, http_get, is_pdf, load_manifest,  # noqa: E402
                    mit_link, now, save_manifest, sha256_bytes, slugify)

PMC_CLOUD = "https://pmc-oa-opendata.s3.amazonaws.com"
RELEVANT_LINK = re.compile(r"access|inclusi|packag|braille|tactile|guid|toolkit|report|regulation|"
                           r"directive|labell?ing|cosmetic|universal|arthritis|easy|ease|open", re.I)


# ---------- HTML -> text ----------

class _Text(HTMLParser):
    SKIP = {"script", "style", "noscript", "svg", "nav", "footer", "header", "form", "iframe"}
    BLOCK = {"p", "div", "li", "br", "tr", "section", "article", "h1", "h2", "h3", "h4", "h5", "h6", "td", "th"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.links, self.title, self._in_title, self._href = [], 0, [], "", False, None

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        if tag == "title":
            self._in_title = True
        if tag == "a":
            self._href = dict(attrs).get("href")
        if tag in self.BLOCK:
            self.out.append("\n")
        if tag in ("h1", "h2", "h3") and not self.skip:
            self.out.append("#" * int(tag[1]) + " ")
        if tag == "li" and not self.skip:
            self.out.append("- ")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip:
            self.skip -= 1
        if tag == "title":
            self._in_title = False
        if tag == "a":
            self._href = None

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._href:
            self.links.append((self._href, data.strip()))
        if not self.skip:
            self.out.append(data)


def html_to_text(blob):
    p = _Text()
    try:
        p.feed(blob.decode("utf-8", "replace"))
    except Exception:
        pass
    text = re.sub(r"[ \t\r\f\v]+", " ", "".join(p.out))
    text = re.sub(r"\n\s*\n+", "\n\n", text).strip()
    return p.title.strip(), text, p.links


# ---------- saving ----------

def save_pdf(row, blob, url):
    d = cat_dir(row["category"], "pdf")
    path = d / f"{row['id']}.pdf"
    path.write_bytes(blob)
    row.update(status="saved", reason="", file=str(path.relative_to(CATALOG.parent)), sha256=sha256_bytes(blob),
               bytes=len(blob), fetched_at=now(), type="pdf", url=row.get("url") or url)
    if url != row.get("url"):
        row["notes"] = (row.get("notes", "") + f" [pdf from {url}]").strip()


def save_html(row, blob, url):
    d = cat_dir(row["category"], "html")
    path = d / f"{row['id']}.html"
    path.write_bytes(blob)
    title, text, links = html_to_text(blob)
    t = cat_dir(row["category"], "text") / f"{row['id']}.md"
    t.write_text(f"# {row.get('title') or title}\n\nSource: {url}\nFetched: {now()}\n\n---\n\n{text}\n", encoding="utf-8")
    row.update(status="saved", reason="", file=str(path.relative_to(CATALOG.parent)), sha256=sha256_bytes(blob),
               bytes=len(blob), fetched_at=now(), type="html")
    if not row.get("title"):
        row["title"] = title
    return links


def write_card(row, abstract=""):
    """Bibliographic card (always written, so even paywalled works are searchable)."""
    d = cat_dir(row["category"], "metadata")
    lines = [f"# {row.get('title','')}", ""]
    for k in ("authors", "org", "year", "doi", "url", "access", "status", "mit_link", "source", "cited_by"):
        if row.get(k):
            lines.append(f"- **{k}**: {row[k]}")
    if row.get("notes"):
        lines += ["", row["notes"]]
    if abstract:
        lines += ["", "## Abstract", "", abstract]
    (d / f"{row['id']}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def fail_reason(e):
    if isinstance(e, PermissionError):
        return "robots.txt disallows"
    if isinstance(e, urllib.error.HTTPError):
        return f"HTTP {e.code}" + (" (bot check / login; not bypassed)" if e.code in (401, 403, 429) else "")
    return f"{type(e).__name__}: {str(e)[:80]}"


# ---------- PMC open-access dataset ----------

def pmc_cloud_pdf(pmcid):
    if not pmcid:
        return ""
    try:
        blob, _, _ = http_get(f"{PMC_CLOUD}/?list-type=2&delimiter=/&prefix={pmcid}.", check_robots=False, timeout=30)
        versions = sorted({int(v) for v in re.findall(rf"<Prefix>{pmcid}\.(\d+)/</Prefix>", blob.decode())}, reverse=True)
        for v in versions:
            key = f"{pmcid}.{v}/{pmcid}.{v}.pdf"
            keys, _, _ = http_get(f"{PMC_CLOUD}/?list-type=2&prefix={pmcid}.{v}/", check_robots=False, timeout=30)
            if f"<Key>{key}</Key>" in keys.decode():
                return f"{PMC_CLOUD}/{key}"
    except Exception:
        pass
    return ""


def other_oa_copies(doi):
    """Every open PDF location OpenAlex knows (repositories, PMC, preprint servers)."""
    if not doi:
        return []
    try:
        w = get_json("https://api.openalex.org/works/doi:" + urllib.parse.quote(doi) + "?select=locations,ids")
    except Exception:
        return []
    urls = [loc.get("pdf_url") for loc in w.get("locations") or [] if loc.get("is_oa") and loc.get("pdf_url")]
    pmcid = ((w.get("ids") or {}).get("pmcid") or "").rsplit("/", 1)[-1]
    if pmcid:
        cloud = pmc_cloud_pdf(pmcid if pmcid.upper().startswith("PMC") else "PMC" + pmcid)
        if cloud:
            urls.insert(0, cloud)
    # publisher hosts that refuse scripted clients go last
    return sorted(urls, key=lambda u: any(h in u for h in ("mdpi.com", "jstage.jst.go.jp", "sciencedirect.com")))


# ---------- item handlers ----------

def fetch_literature(row, rec):
    urls = []
    cloud = pmc_cloud_pdf(rec.get("pmcid", ""))
    if cloud:
        urls.append(cloud)
    if rec.get("pdf_url"):
        urls.append(rec["pdf_url"])
    if rec.get("arxiv_id"):
        urls.append(f"https://arxiv.org/pdf/{rec['arxiv_id']}")
    urls += other_oa_copies(rec.get("doi", ""))
    reasons = []
    for u in dict.fromkeys(urls):
        try:
            blob, final, ctype = http_get(u, check_robots=not u.startswith(PMC_CLOUD))
            if is_pdf(blob):
                save_pdf(row, blob, final)
                return
            reasons.append(f"not a PDF ({ctype.split(';')[0]})")
        except Exception as e:
            reasons.append(fail_reason(e))
    is_oa = rec.get("is_oa") in ("True", True)
    row["status"] = "oa_blocked" if (urls or is_oa) else "paywalled"
    row["reason"] = "; ".join(reasons) or ("open access but no PDF link" if is_oa else "no open-access copy")


def fetch_seed(row, follow_links, max_follow):
    url = row["url"]
    if row.get("pdf_url"):   # official PDF rendition (e.g. EUR-Lex CELEX PDF) beats a JS-heavy page
        try:
            blob, final, _ = http_get(row["pdf_url"], accept="application/pdf")
            if is_pdf(blob):
                save_pdf(row, blob, final)
                return []
        except Exception:
            pass
    try:
        blob, final, ctype = http_get(url, accept=row.get("accept") or None)
    except Exception as e:
        row["status"] = "paywalled" if row.get("access") == "paywalled" else "failed"
        row["reason"] = fail_reason(e)
        return []
    if is_pdf(blob):
        save_pdf(row, blob, final)
        return []
    if "html" not in ctype and "xml" not in ctype and not blob[:500].lower().lstrip().startswith((b"<!doctype", b"<html")):
        row["status"], row["reason"] = "failed", f"unexpected content-type {ctype}"
        return []
    links = save_html(row, blob, final)
    text_len = len((cat_dir(row["category"], "text") / f"{row['id']}.md").read_text(encoding="utf-8"))
    if text_len < 400 or re.search(r"/(error/)?404\b", final):
        row["status"] = "failed"
        row["reason"] = "page empty after fetch (JavaScript-only, bot check, or 404)"
        return []
    if row.get("access") == "paywalled":
        row["status"] = "paywalled"   # we have the public catalogue page, not the document
        row["reason"] = "catalogue/landing page saved; full document is paid"
    extra = []
    if follow_links and row.get("type") != "pdf":
        seen = set()
        for href, text in links:
            absu = urllib.parse.urljoin(final, html.unescape(href or ""))
            if not absu.lower().split("?")[0].endswith(".pdf") or absu in seen:
                continue
            if not RELEVANT_LINK.search(absu + " " + text):
                continue
            seen.add(absu)
            extra.append({"url": absu, "title": text or os.path.basename(absu)})
            if len(extra) >= max_follow:
                break
    return extra


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--top-sci", type=int, default=100, help="top-ranked scientific publications to fetch")
    ap.add_argument("--top-comp", type=int, default=70, help="top-ranked computational-design works to fetch")
    ap.add_argument("--only", choices=["seeds", "literature"])
    ap.add_argument("--no-follow", action="store_true", help="don't follow PDF links found on seed HTML pages")
    ap.add_argument("--max-follow", type=int, default=3)
    ap.add_argument("--retry-failed", action="store_true")
    args = ap.parse_args()

    manifest = load_manifest()

    def done(i):
        r = manifest.get(i)
        if not r:
            return False
        if r["status"] == "saved" and r.get("file") and (CATALOG.parent / r["file"]).exists():
            return True
        return r["status"] in ("paywalled", "oa_blocked", "failed") and not args.retry_failed

    # ---- seeds ----
    seed_path = CONFIG / "seed_sources.json"
    if args.only != "literature" and seed_path.exists():
        seeds = json.loads(seed_path.read_text())["items"]
        print(f"SEEDS: {len(seeds)} curated sources")
        for s in seeds:
            if s.get("category") not in CATEGORIES:
                print(f"  SKIP {s.get('id')}: unknown category {s.get('category')}")
                continue
            sid = slugify(s["id"], 70)
            if done(sid):
                continue
            row = {**{k: s.get(k) or "" for k in ("category", "title", "org", "year", "doi", "url", "pdf_url", "accept", "type", "access", "notes")},
                   "id": sid, "source": "seed", "mit_link": mit_link(s.get("doi") or "", "")}
            extra = fetch_seed(row, not args.no_follow, args.max_follow)
            write_card(row)
            manifest[sid] = row
            print(f"  {row['status'].upper():10} {sid}  {row.get('reason','')}")
            for k, x in enumerate(extra, 1):
                xid = slugify(f"{sid}-linked-{os.path.basename(x['url']).rsplit('.',1)[0]}", 80)
                if done(xid):
                    continue
                xr = {"id": xid, "category": row["category"], "title": x["title"], "org": row["org"], "url": x["url"],
                      "type": "pdf", "access": "open", "source": f"linked from {sid}", "notes": "PDF linked from seed page"}
                fetch_seed(xr, False, 0)
                if xr["status"] == "saved":
                    write_card(xr)
                    manifest[xid] = xr
                    print(f"    + linked PDF {xid}")
            save_manifest(manifest)
    elif args.only != "literature":
        print("NOTE: config/seed_sources.json not found; skipping curated sources")

    # ---- literature ----
    lit_path = CATALOG / "literature_candidates.csv"
    if args.only != "seeds" and lit_path.exists():
        with open(lit_path, newline="", encoding="utf-8") as f:
            recs = list(csv.DictReader(f))
        limits = {"scientific_publications": args.top_sci, "computational_design_prior_work": args.top_comp}
        picked = []
        for cat, n in limits.items():
            picked += [r for r in recs if r["category"] == cat][:n]
        print(f"LITERATURE: {len(picked)} top-ranked works ({limits})")
        for i, rec in enumerate(picked, 1):
            rid = rec["id"]
            if done(rid):
                continue
            row = {"id": rid, "category": rec["category"], "title": rec["title"], "authors": rec["authors"],
                   "year": rec["year"], "doi": rec["doi"], "url": rec["landing_url"], "type": "pdf",
                   "access": "open" if rec["is_oa"] == "True" else "paywalled", "source": rec["source"],
                   "cited_by": rec["cited_by"], "notes": f"venue: {rec['venue']}; score {rec['score']}",
                   "mit_link": mit_link(rec["doi"], rec["landing_url"])}
            fetch_literature(row, rec)
            write_card(row, rec.get("abstract", ""))
            manifest[rid] = row
            print(f"  [{i}/{len(picked)}] {row['status'].upper():10} {rid}  {row.get('reason','')[:90]}")
            if i % 10 == 0:
                save_manifest(manifest)
        save_manifest(manifest)

    stats = {}
    for r in manifest.values():
        stats.setdefault(r["category"], {}).setdefault(r["status"], 0)
        stats[r["category"]][r["status"]] += 1
    print("\nSUMMARY")
    for c in CATEGORIES:
        if c in stats:
            print(f"  {CATEGORIES[c]:40} " + ", ".join(f"{k}={v}" for k, v in sorted(stats[c].items())))


if __name__ == "__main__":
    main()
