#!/usr/bin/env python3
"""Turn the corpus into a searchable, cross-indexed knowledge base.

1. Markdown: one file per item in markdown/<NN_category>/<id>.md with YAML front matter.
   Body = MinerU OCR (PDFs) > extracted page text (HTML) > bibliographic card + abstract
   (paywalled / not yet downloaded items), so every item is searchable at some depth.
2. SQLite database catalog/knowledge.db:
     documents      one row per item (metadata, source type, markdown path)
     passages       heading-aware chunks of every document + FTS5 index (BM25, porter stemming)
     topics         controlled vocabulary (scripts/topics.py) and doc_topics tags
     citations      doc -> doc links found by DOI or exact title inside the text
     related        top text-similarity neighbours (TF-IDF cosine)
     design_values  numbers with units (N·m, N, kgf, mm …) in design-relevant sentences
3. catalog/CROSS_INDEX.md: topic -> documents, topic co-occurrence, citation graph.

Pure standard library. Re-run any time (after OCR or new downloads):
    python3 scripts/build_knowledge_base.py
Then search with scripts/search.py.
"""
import collections
import math
import os
import re
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import CATALOG, CATEGORIES, CORPUS, ROOT, load_manifest  # noqa: E402
from topics import MIN_HITS, TOPICS, UNITS, VALUE_CONTEXT  # noqa: E402

MD_DIR = ROOT / "markdown"
DB = CATALOG / "knowledge.db"
CHUNK = 1800          # target passage size (chars)

STOP = set("""a an the and or of to in on for with by from at as is are was were be been being this that these
those it its their there here we our you your they he she not no but if then than so such can could may might
will would should shall into over under about after before between during within without also more most other
some any each all both one two three which who whom whose what when where how why do does did done has have had
using used use et al fig figure table vol pp doi http https www org com""".split())


# ---------- helpers ----------

def read(p):
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""


def clean_ocr(md):
    md = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", md)                # image refs (images not kept)
    md = re.sub(r"<sup>(.*?)</sup>", r"^\1", md)
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip()


def strip_html_text(t):
    # drop our own header lines from download.py's text files
    t = re.sub(r"\A# .*?\n\nSource: .*?\nFetched: .*?\n\n---\n\n", "", t, flags=re.S)
    lines = [l.rstrip() for l in t.splitlines()]
    # drop navigation-like noise: very short lines repeated, cookie banners
    out, seen = [], collections.Counter(l.strip() for l in lines)
    for l in lines:
        s = l.strip()
        if s and len(s) < 40 and seen[s] > 2:
            continue
        if re.search(r"cookie|accept all|privacy preferences|skip to (main )?content", s, re.I) and len(s) < 160:
            continue
        out.append(l)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


def yaml_str(v):
    v = str(v if v is not None else "").replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")
    return f'"{v}"'


def chunks(md):
    """Split on headings, then pack paragraphs into ~CHUNK-char passages."""
    sections, head, buf = [], "", []
    for line in md.splitlines():
        m = re.match(r"^#{1,6}\s+(.*)", line)
        if m:
            if buf:
                sections.append((head, "\n".join(buf)))
            head, buf = m.group(1).strip()[:200], []
        else:
            buf.append(line)
    if buf:
        sections.append((head, "\n".join(buf)))
    for head, body in sections:
        paras = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
        cur = ""
        for p in paras:
            if cur and len(cur) + len(p) > CHUNK:
                yield head, cur
                cur = ""
            cur = (cur + "\n\n" + p).strip()
            while len(cur) > CHUNK * 1.6:          # very long paragraph (bad OCR / tables)
                yield head, cur[:CHUNK]
                cur = cur[CHUNK:]
        if cur:
            yield head, cur


def tokens(text):
    return [w for w in re.findall(r"[a-z][a-z\-]{2,}", text.lower()) if w not in STOP]


def norm_title(t):
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


# ---------- build ----------

def folder(category):
    return {"analysis": "09_analysis"}.get(category) or CATEGORIES.get(category, "00_unsorted")


def body_for(r):
    if r["category"] == "analysis":
        return "analysis", read(ROOT / r["file"]), ROOT / r["file"]
    cat = folder(r["category"])
    base = CORPUS / cat
    ocr = base / "ocr" / f"{r['id']}.md"
    txt = base / "text" / f"{r['id']}.md"
    card = base / "metadata" / f"{r['id']}.md"
    if r["status"] == "saved" and ocr.exists() and ocr.stat().st_size > 200:
        return "ocr", clean_ocr(read(ocr)), ocr
    if r["status"] == "saved" and r.get("file", "").endswith(".pdf"):
        abstract = read(card).split("## Abstract", 1)[-1].strip() if "## Abstract" in read(card) else ""
        return "pdf-not-yet-ocr", abstract, ROOT / r["file"]
    if txt.exists() and len(read(txt)) > 400:
        return "html-text", strip_html_text(read(txt)), txt
    c = read(card)
    abstract = c.split("## Abstract", 1)[1].strip() if "## Abstract" in c else (r.get("notes") or "")
    return "abstract-only", abstract, card


def main():
    manifest = load_manifest()
    for p in sorted((ROOT / "analysis").glob("*.md")):      # our own state-of-the-art analyses
        first = read(p).splitlines()[0].lstrip("# ").strip() if read(p) else p.stem
        manifest[f"analysis-{p.stem.lower()}"] = {"id": f"analysis-{p.stem.lower()}", "category": "analysis",
            "title": first, "status": "saved", "file": str(p.relative_to(ROOT)), "year": "2026", "org": "this project"}
    if DB.exists():
        DB.unlink()
    db = sqlite3.connect(DB)
    db.executescript("""
    CREATE TABLE documents(id TEXT PRIMARY KEY, title TEXT, category TEXT, year TEXT, authors TEXT, org TEXT,
        doi TEXT, url TEXT, status TEXT, access TEXT, source_type TEXT, md_path TEXT, source_path TEXT,
        mit_link TEXT, n_chars INTEGER, topics TEXT);
    CREATE TABLE passages(pid INTEGER PRIMARY KEY, doc_id TEXT, ord INTEGER, heading TEXT, text TEXT);
    CREATE VIRTUAL TABLE passages_fts USING fts5(title, heading, text, content='passages_v', content_rowid='pid',
        tokenize='porter unicode61');
    CREATE TABLE topics(topic TEXT PRIMARY KEY, facet TEXT, pattern TEXT);
    CREATE TABLE doc_topics(doc_id TEXT, topic TEXT, hits INTEGER, in_title INTEGER, PRIMARY KEY(doc_id, topic));
    CREATE TABLE citations(src TEXT, dst TEXT, via TEXT, PRIMARY KEY(src, dst));
    CREATE TABLE related(doc_id TEXT, other TEXT, score REAL, rank INTEGER);
    CREATE TABLE design_values(doc_id TEXT, value TEXT, unit TEXT, sentence TEXT);
    CREATE VIEW passages_v AS SELECT p.pid, d.title, p.heading, p.text FROM passages p JOIN documents d ON d.id = p.doc_id;
    """)
    db.executemany("INSERT INTO topics VALUES (?,?,?)", [(t, f, p) for f, t, p in TOPICS])
    compiled = [(f, t, re.compile(p, re.I)) for f, t, p in TOPICS]
    unit_res = [(u, re.compile(p)) for u, p in UNITS]
    ctx_re = re.compile(VALUE_CONTEXT, re.I)

    docs, texts = {}, {}
    for r in manifest.values():
        stype, body, src = body_for(r)
        title = r.get("title") or r["id"]
        text = f"{title}\n\n{body}"
        tags = []
        for facet, topic, rx in compiled:
            hits = len(rx.findall(text))
            in_title = bool(rx.search(title))
            if hits >= MIN_HITS or in_title or (stype == "abstract-only" and hits >= 1):
                tags.append((topic, hits, int(in_title)))
        docs[r["id"]] = dict(r, title=title, source_type=stype, body=body, src=src, tags=tags)
        texts[r["id"]] = text

    # citations: DOI or (long) title of one doc appearing in another's text
    doi_index = {d["doi"].lower(): i for i, d in docs.items() if d.get("doi")}
    title_index = {norm_title(d["title"]): i for i, d in docs.items() if len(norm_title(d["title"])) >= 45}
    cites = collections.defaultdict(dict)
    for i, text in texts.items():
        low = text.lower()
        for doi in set(re.findall(r"10\.\d{4,9}/[^\s\"<>()\],;]+", low)):
            j = doi_index.get(doi.rstrip("."))
            if j and j != i:
                cites[i][j] = "doi"
        nt = " " + norm_title(text) + " "
        for t, j in title_index.items():
            if j != i and j not in cites[i] and f" {t} " in nt[len(norm_title(docs[i]['title'])) + 2:]:
                cites[i][j] = "title"

    # related: TF-IDF cosine on tokens
    tf = {i: collections.Counter(tokens(t)) for i, t in texts.items()}
    df = collections.Counter(w for c in tf.values() for w in c)
    n = len(tf)
    vec = {}
    for i, c in tf.items():
        v = {w: (1 + math.log(k)) * math.log(n / df[w]) for w, k in c.items() if df[w] > 1 and df[w] < n * 0.5}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1
        vec[i] = {w: x / norm for w, x in v.items()}
    inv = collections.defaultdict(list)
    for i, v in vec.items():
        for w, x in v.items():
            inv[w].append((i, x))
    related = {}
    for i, v in vec.items():
        acc = collections.Counter()
        for w, x in v.items():
            if len(inv[w]) > 150:      # very common term: little signal, lots of cost
                continue
            for j, y in inv[w]:
                if j != i:
                    acc[j] += x * y
        related[i] = acc.most_common(8)

    # write markdown + db rows
    for sub in list(CATEGORIES.values()) + ["00_unsorted", "09_analysis"]:
        (MD_DIR / sub).mkdir(parents=True, exist_ok=True)
    n_pass = 0
    for i, d in docs.items():
        cat = folder(d["category"])
        md_path = MD_DIR / cat / f"{i}.md"
        topic_names = [t for t, _, _ in sorted(d["tags"], key=lambda x: -x[1])]
        rel = [j for j, s in related[i] if s > 0.05]
        fm = ["---", f"id: {i}", f"title: {yaml_str(d['title'])}", f"category: {d['category']}",
              f"year: {yaml_str(d.get('year'))}", f"authors: {yaml_str(d.get('authors') or d.get('org'))}",
              f"doi: {yaml_str(d.get('doi'))}", f"url: {yaml_str(d.get('url'))}", f"status: {d['status']}",
              f"source_type: {d['source_type']}",
              f"source_file: {yaml_str(os.path.relpath(d['src'], md_path.parent))}",
              f"mit_link: {yaml_str(d.get('mit_link'))}",
              f"topics: [{', '.join(topic_names)}]",
              f"cites: [{', '.join(cites.get(i, {}))}]",
              f"cited_by: [{', '.join(k for k, v in cites.items() if i in v)}]",
              f"related: [{', '.join(rel)}]", "---", ""]
        note = {"abstract-only": "> Only the abstract/record is available (paywalled or not downloadable). "
                                 "See `mit_link` to fetch the full text.\n\n",
                "pdf-not-yet-ocr": "> PDF downloaded but not OCR'd yet; run scripts/ocr_mineru.py.\n\n"}.get(d["source_type"], "")
        body = d["body"] if d["body"].lstrip().startswith("#") else f"# {d['title']}\n\n{d['body']}"
        md_path.write_text("\n".join(fm) + note + body + "\n", encoding="utf-8")

        db.execute("INSERT INTO documents VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                   (i, d["title"], d["category"], str(d.get("year") or ""), d.get("authors", ""), d.get("org", ""),
                    d.get("doi", ""), d.get("url", ""), d["status"], d.get("access", ""), d["source_type"],
                    str(md_path.relative_to(ROOT)), str(d["src"].relative_to(ROOT)), d.get("mit_link", ""),
                    len(d["body"]), ",".join(topic_names)))
        for k, (head, text) in enumerate(chunks(body)):
            db.execute("INSERT INTO passages(doc_id, ord, heading, text) VALUES (?,?,?,?)", (i, k, head, text))
            n_pass += 1
            for sent in re.split(r"(?<=[.;])\s+|\n", text):
                if len(sent) > 400 or not ctx_re.search(sent):
                    continue
                for unit, rx in unit_res:
                    for m in rx.finditer(sent):
                        db.execute("INSERT INTO design_values VALUES (?,?,?,?)", (i, m.group(1), unit, sent.strip()[:400]))
        db.executemany("INSERT INTO doc_topics VALUES (?,?,?,?)", [(i, t, h, it) for t, h, it in d["tags"]])
        db.executemany("INSERT OR IGNORE INTO citations VALUES (?,?,?)", [(i, j, v) for j, v in cites.get(i, {}).items()])
        db.executemany("INSERT INTO related VALUES (?,?,?,?)", [(i, j, round(s, 4), k + 1) for k, (j, s) in enumerate(related[i])])
    db.execute("INSERT INTO passages_fts(passages_fts) VALUES ('rebuild')")
    db.commit()

    write_cross_index(db)
    stypes = collections.Counter(d["source_type"] for d in docs.values())
    nv = db.execute("SELECT count(*) FROM design_values").fetchone()[0]
    nc = db.execute("SELECT count(*) FROM citations").fetchone()[0]
    print(f"MARKDOWN: {len(docs)} files in markdown/  ({dict(stypes)})")
    print(f"INDEX:    {n_pass} passages, {nc} citation links, {nv} design values -> {DB.relative_to(ROOT)}")
    print("CROSS:    catalog/CROSS_INDEX.md")


def write_cross_index(db):
    q = db.execute
    out = ["# Cross-index", "",
           "Topic → documents (sorted by how much each document discusses the topic), topic co-occurrence,",
           "and citation links between documents in the corpus. Built by `scripts/build_knowledge_base.py`;",
           "search interactively with `scripts/search.py`.", ""]
    facets = [f for (f,) in q("SELECT DISTINCT facet FROM topics")]
    out.append("Facets: " + " · ".join(f"[{f}](#{f})" for f in facets))
    for f in facets:
        out += ["", f"## {f}", ""]
        for (t,) in q("SELECT topic FROM topics WHERE facet=?", (f,)):
            rows = q("""SELECT d.id, d.title, d.year, dt.hits, d.md_path FROM doc_topics dt JOIN documents d ON d.id=dt.doc_id
                        WHERE dt.topic=? ORDER BY dt.in_title DESC, dt.hits DESC""", (t,)).fetchall()
            if not rows:
                continue
            out.append(f"### {t} ({len(rows)} docs)")
            out.append("")
            for i, title, year, hits, path in rows[:25]:
                out.append(f"- [{title[:110]}](../{path}) ({year}) — {hits}×")
            if len(rows) > 25:
                out.append(f"- … {len(rows) - 25} more: `python3 scripts/search.py --topic {t}`")
            out.append("")
    out += ["## Strongest topic co-occurrences", "", "| Topic A | Topic B | Shared docs |", "|---|---|---:|"]
    for a, b, c in q("""SELECT x.topic, y.topic, count(*) c FROM doc_topics x JOIN doc_topics y
                         ON x.doc_id=y.doc_id AND x.topic<y.topic GROUP BY 1,2 ORDER BY c DESC LIMIT 60"""):
        out.append(f"| {a} | {b} | {c} |")
    out += ["", "## Citation links inside the corpus", "", "| Citing document | Cites | Via |", "|---|---|---|"]
    for s, d, v in q("""SELECT a.title, b.title, c.via FROM citations c JOIN documents a ON a.id=c.src
                         JOIN documents b ON b.id=c.dst ORDER BY a.title"""):
        out.append(f"| {s[:70]} | {d[:70]} | {v} |")
    (CATALOG / "CROSS_INDEX.md").write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
