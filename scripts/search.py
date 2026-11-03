#!/usr/bin/env python3
"""Search the accessible-packaging knowledge base (catalog/knowledge.db).

Full-text search (BM25 ranking, stemming: "opening" matches "open", "opened"):
  python3 scripts/search.py torque closure older
  python3 scripts/search.py '"wrist torque"' arthritis            # exact phrase
  python3 scripts/search.py 'braille OR tactile' -c regulatory     # OR, filter by category
  python3 scripts/search.py pump force --passages -n 15            # show matching passages, not documents
  python3 scripts/search.py mascara -t visual-impairment --since 2015

Browse the cross-index:
  python3 scripts/search.py --topics                  # all topics with document counts
  python3 scripts/search.py --topic pinch-strength    # documents tagged with a topic
  python3 scripts/search.py --doc <id>                # metadata, topics, citations, related docs, files
  python3 scripts/search.py --related <id>            # most similar documents
  python3 scripts/search.py --values torque           # extracted design numbers (N·m, N, mm …) + sentence
  python3 scripts/search.py --values pinch --unit N
  python3 scripts/search.py --stats

Options: -c/--category  -t/--topic-filter  --since YEAR  --full-only (skip abstract-only records)
         -n/--limit  --json  --sql "SELECT …" (read-only, for anything else)
"""
import argparse
import json
import math
import re
import sqlite3
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "catalog" / "knowledge.db"

B, D, Y, C, R = "\033[1m", "\033[2m", "\033[33m", "\033[36m", "\033[0m"
if not sys.stdout.isatty():
    B = D = Y = C = R = ""


def connect():
    if not DB.exists():
        sys.exit("No index yet. Run: python3 scripts/build_knowledge_base.py")
    db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return db


def fts_query(terms):
    """Plain words -> AND query; keeps "phrases", OR/AND/NOT and prefix* the user typed."""
    q = " ".join(terms).strip()
    # split into "quoted phrases" and bare tokens; quote bare tokens FTS5 would misread (one-handed, N·m)
    parts = re.findall(r'"[^"]*"|\S+', q)
    out = []
    for p in parts:
        if p.startswith('"') or p in ("OR", "AND", "NOT") or re.fullmatch(r"\w+\*?", p):
            out.append(p)
        else:
            out.append('"' + p.replace('"', "").rstrip("*") + '"')
    return " ".join(out)


def any_of(q):
    """Fallback when every word must match and nothing does: match any of the words."""
    return " OR ".join(t for t in re.findall(r'"[^"]*"|\S+', q) if t not in ("OR", "AND", "NOT"))


def filters(a, alias="d"):
    sql, args = [], []
    if a.category:
        sql.append(f"{alias}.category LIKE ?")
        args.append(f"%{a.category}%")
    if a.since:
        sql.append(f"CAST({alias}.year AS INT) >= ?")
        args.append(a.since)
    if a.full_only:
        sql.append(f"{alias}.source_type IN ('ocr','html-text')")
    if a.topic_filter:
        sql.append(f"{alias}.id IN (SELECT doc_id FROM doc_topics WHERE topic = ?)")
        args.append(a.topic_filter)
    return ("AND " + " AND ".join(sql)) if sql else "", args


def show(rows, a, fmt):
    rows = [dict(r) for r in rows]
    if a.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return
    if not rows:
        print("No results.")
    for k, r in enumerate(rows, 1):
        fmt(k, r)


def run_search(db, a, q):
    where, args = filters(a)
    if a.passages:
        return db.execute(f"""
            SELECT d.id, d.title, d.year, d.category, d.source_type, p.heading, d.md_path,
                   snippet(passages_fts, 2, '«', '»', ' … ', 40) AS snip, bm25(passages_fts, 5, 2, 1) AS score
            FROM passages_fts JOIN passages p ON p.pid = passages_fts.rowid JOIN documents d ON d.id = p.doc_id
            WHERE passages_fts MATCH ? {where} ORDER BY score LIMIT ?""", [q, *args, a.limit]).fetchall()
    # aggregate passages into documents: best passage score + bonus for many matching passages
    hits = db.execute(f"""
        SELECT d.id, d.title, d.year, d.category, d.source_type, d.md_path, d.topics, d.status, p.heading,
               snippet(passages_fts, 2, '«', '»', ' … ', 32) AS snip, bm25(passages_fts, 5, 2, 1) AS score
        FROM passages_fts JOIN passages p ON p.pid = passages_fts.rowid JOIN documents d ON d.id = p.doc_id
        WHERE passages_fts MATCH ? {where} ORDER BY score""", [q, *args]).fetchall()
    docs = {}
    for h in hits:                      # rows arrive best-first, so the first per doc is its best passage
        d = docs.setdefault(h["id"], dict(h, n_passages=0))
        d["n_passages"] += 1
    for d in docs.values():
        d["score"] -= 0.5 * math.log(d["n_passages"])   # bm25 is negative: lower = better
    return sorted(docs.values(), key=lambda d: d["score"])[: a.limit]


def search(db, a):
    q = fts_query(a.query)
    try:
        rows = run_search(db, a, q)
        if not rows and " OR " not in q and len(q.split()) > 1:
            q = any_of(q)
            rows = run_search(db, a, q)
            if rows and not a.json:
                print(f"{D}(no passage contains all the words; showing passages with any of them: {q}){R}\n")
    except sqlite3.OperationalError as e:
        sys.exit(f"Query syntax problem ({e}). Tip: quote phrases, e.g. '\"grip strength\"'.")

    def fmt(k, r):
        tag = {"abstract-only": " [abstract only]", "pdf-not-yet-ocr": " [not OCR'd]"}.get(r["source_type"], "")
        extra = f" · {r['n_passages']} passages" if "n_passages" in r else ""
        print(f"{B}{k:>2}. {r['title'][:120]}{R} {D}({r['year']}){tag}{R}")
        print(f"    {C}{r['id']}{R}  {D}{r['category']}{extra}{R}")
        if r.get("heading"):
            print(f"    {D}§ {r['heading'][:90]}{R}")
        snip = re.sub(r"\s+", " ", r["snip"] or "").replace("«", Y).replace("»", R)
        print(textwrap.indent(textwrap.fill(snip, 110), "    "))
        print(f"    {D}{r['md_path']}{R}\n")
    show(rows, a, fmt)


def list_topics(db, a):
    rows = db.execute("""SELECT t.facet, t.topic, count(dt.doc_id) n FROM topics t
                         LEFT JOIN doc_topics dt ON dt.topic = t.topic GROUP BY t.topic ORDER BY t.facet, n DESC""").fetchall()
    if a.json:
        return show(rows, a, None)
    facet = None
    for r in rows:
        if r["facet"] != facet:
            facet = r["facet"]
            print(f"\n{B}{facet}{R}")
        print(f"  {r['topic']:<28} {r['n']:>4}")


def by_topic(db, a):
    where, args = filters(a)
    rows = db.execute(f"""SELECT d.id, d.title, d.year, d.category, d.source_type, dt.hits FROM doc_topics dt
                          JOIN documents d ON d.id = dt.doc_id WHERE dt.topic = ? {where}
                          ORDER BY dt.in_title DESC, dt.hits DESC LIMIT ?""", [a.topic, *args, a.limit]).fetchall()
    show(rows, a, lambda k, r: print(f"{k:>3}. {r['title'][:100]} {D}({r['year']}, {r['hits']}×, {r['source_type']}){R}\n     {C}{r['id']}{R}"))


def doc(db, a):
    r = db.execute("SELECT * FROM documents WHERE id = ? OR id LIKE ?", (a.doc, f"%{a.doc}%")).fetchone()
    if not r:
        sys.exit("No such document id.")
    i = r["id"]
    info = dict(r)
    info["cites"] = [x[0] for x in db.execute("SELECT dst FROM citations WHERE src=?", (i,))]
    info["cited_by"] = [x[0] for x in db.execute("SELECT src FROM citations WHERE dst=?", (i,))]
    info["related"] = [dict(x) for x in db.execute(
        "SELECT r.other, d.title, r.score FROM related r JOIN documents d ON d.id=r.other WHERE r.doc_id=? ORDER BY rank", (i,))]
    info["design_values"] = [dict(x) for x in db.execute("SELECT value, unit, sentence FROM design_values WHERE doc_id=?", (i,))]
    if a.json:
        return print(json.dumps(info, indent=2, ensure_ascii=False))
    print(f"{B}{r['title']}{R}\n")
    for k in ("id", "year", "authors", "org", "category", "doi", "url", "status", "source_type", "md_path", "source_path", "mit_link"):
        if r[k]:
            print(f"  {k:<12} {r[k]}")
    print(f"  {'topics':<12} {r['topics'].replace(',', ', ')}")
    for k in ("cites", "cited_by"):
        if info[k]:
            print(f"  {k:<12} {', '.join(info[k])}")
    if info["related"]:
        print(f"\n{B}Related{R}")
        for x in info["related"]:
            print(f"  {x['score']:.2f}  {x['title'][:90]}  {D}{x['other']}{R}")
    if info["design_values"]:
        print(f"\n{B}Design values{R}")
        for x in info["design_values"][:15]:
            print(f"  {Y}{x['value']} {x['unit']}{R}  {x['sentence'][:150]}")


def values(db, a):
    where, args = filters(a)
    sql = f"""SELECT v.value, v.unit, v.sentence, d.id, d.year FROM design_values v JOIN documents d ON d.id = v.doc_id
              WHERE v.sentence LIKE ? {where}"""
    params = [f"%{a.values}%", *args]
    if a.unit:
        sql += " AND v.unit = ?"
        params.append(a.unit)
    rows = db.execute(sql + " LIMIT ?", [*params, a.limit]).fetchall()
    show(rows, a, lambda k, r: print(f"{Y}{r['value']:>10} {r['unit']:<4}{R} {r['sentence'][:160]}\n{'':16}{D}{r['id']} ({r['year']}){R}"))


def stats(db, a):
    q = db.execute
    print(f"{B}Documents{R}")
    for r in q("SELECT category, source_type, count(*) n FROM documents GROUP BY 1,2 ORDER BY 1,2"):
        print(f"  {r['category']:<34} {r['source_type']:<16} {r['n']:>4}")
    for t, s in [("passages", "passages"), ("citation links", "citations"), ("design values", "design_values"),
                 ("topic tags", "doc_topics")]:
        print(f"  {t:<34} {q(f'SELECT count(*) FROM {s}').fetchone()[0]:>21}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("query", nargs="*")
    ap.add_argument("-n", "--limit", type=int, default=10)
    ap.add_argument("-c", "--category")
    ap.add_argument("-t", "--topic-filter")
    ap.add_argument("--since", type=int)
    ap.add_argument("--full-only", action="store_true")
    ap.add_argument("--passages", action="store_true")
    ap.add_argument("--topics", action="store_true")
    ap.add_argument("--topic")
    ap.add_argument("--doc")
    ap.add_argument("--related")
    ap.add_argument("--values")
    ap.add_argument("--unit")
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--sql")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    db = connect()
    if a.topics:
        list_topics(db, a)
    elif a.topic:
        by_topic(db, a)
    elif a.doc or a.related:
        a.doc = a.doc or a.related
        doc(db, a)
    elif a.values is not None:
        values(db, a)
    elif a.stats:
        stats(db, a)
    elif a.sql:
        show(db.execute(a.sql).fetchall(), a, lambda k, r: print(dict(r)))
    elif a.query:
        search(db, a)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
