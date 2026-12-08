# Accessible cosmetic packaging: computational design workflow

**Final project (cam-ring opener): the report is `report/main.pdf`, the talk `presentation/deck.pptx`, and
[REPRODUCE.md](REPRODUCE.md) explains how to rerun every result and check every quoted number.**

This folder holds all prior-work material for a computational design workflow for
accessible and inclusive cosmetic packaging. The material includes guidelines, standards,
regulations, scientific papers, computational-design prior work, industry use cases,
advocacy and user-group material, community discussions, and best-practice toolkits.

## Layout

```
config/
  queries.json          literature search queries + relevance filters (edit and re-run)
  seed_sources.json     curated non-academic sources (guidelines, regs, use cases, …)
scripts/                plain Python 3, standard library only (except OCR)
  common.py             paths, categories, polite HTTP (robots.txt, crawl delay), manifest
  search_literature.py  OpenAlex + arXiv search -> catalog/literature_candidates.csv
  download.py           fetch seeds + top-ranked papers -> corpus/, catalog/manifest.csv
  ingest_inbox.py       file PDFs you fetched yourself (MIT Libraries) from inbox/
  ocr_mineru.py         MinerU (local) PDF -> Markdown for every saved PDF
  build_index.py        catalog/INDEX.md + catalog/mit_access_list.md
  topics.py             controlled vocabulary (80 topics in 10 facets) for cross-indexing
  build_knowledge_base.py  everything -> markdown/ + catalog/knowledge.db + catalog/CROSS_INDEX.md
  search.py             command-line search over the knowledge base
corpus/NN_category/
  pdf/  html/           raw downloaded bytes (sha256 in manifest)
  text/                 readable text extracted from HTML pages
  ocr/                  MinerU Markdown of each PDF (tables, headings, formulas)
  metadata/             one card per item: bibliographic data, abstract, links, status
catalog/
  manifest.csv          one row per item: status, reason, file, checksum, MIT link, ocr path
  INDEX.md              browsable index of the whole corpus
  mit_access_list.md    paywalled or blocked items, with libproxy.mit.edu links
  literature_candidates.csv  every relevant work found (~780), ranked; only the top ones are downloaded
markdown/NN_category/   ONE markdown file per item (YAML front matter: topics, cites, cited_by, related);
                        body = OCR text > page text > abstract card, so every item is searchable
markdown/09_analysis/   the state-of-the-art analyses (also searchable)
analysis/               A–D state-of-the-art analyses + BEYOND_SOTA.md (innovation roadmap)
catalog/knowledge.db    SQLite: documents, passages (FTS5/BM25), topics, citations, related, design_values
catalog/CROSS_INDEX.md  topic -> documents, topic co-occurrence, citation links
inbox/                  drop manually downloaded PDFs here
.venv-mineru/           isolated Python 3.12 env for MinerU 4 (models in ~/.mineru/models)
```

Categories: `01_guidelines_standards`, `02_regulatory`, `03_scientific_publications`,
`04_computational_design_prior_work`, `05_use_cases_industry`, `06_user_groups_advocacy`,
`07_discussions_community`, `08_best_practices_toolkits`.

## Run

```bash
./run_all.sh                       # everything; re-runnable, skips finished work
python3 scripts/download.py --top-sci 150 --top-comp 100   # fetch more of the ranked list
python3 scripts/download.py --retry-failed                 # retry blocked/failed items
```

## Search

```bash
python3 scripts/search.py torque closure older            # ranked documents with best passage
python3 scripts/search.py '"grip strength"' --passages    # exact phrase, passage-level hits
python3 scripts/search.py braille OR tactile -c regulatory --since 2010
python3 scripts/search.py --topics                         # browse the cross-index
python3 scripts/search.py --topic pinch-strength
python3 scripts/search.py --doc giordani-udesc-cosmetic-older-women   # topics, citations, related, values
python3 scripts/search.py --values torque --unit "N·m"     # extracted design numbers with their sentence
python3 scripts/search.py --stats
python3 scripts/search.py --sql "SELECT topic, count(*) FROM doc_topics GROUP BY 1 ORDER BY 2 DESC"
```

Rebuild after new OCR or downloads: `python3 scripts/build_knowledge_base.py` (a few seconds).

## Paywalled and blocked items (MIT Libraries)

The scripts only use open sources. They follow robots.txt, never get around a bot
check, and never sign in. Anything they cannot fetch is listed in
`catalog/mit_access_list.md` with a `libproxy.mit.edu` link. To add those items:

1. Click the MIT link and sign in with Touchstone in your browser.
2. Download the PDF and save it into `inbox/` as `<id>.pdf`. The list shows each id.
   Any filename also works, because the ingester matches by DOI or title.
3. Run `python3 scripts/ingest_inbox.py && python3 scripts/ocr_mineru.py && python3 scripts/build_index.py`.

Items marked `oa_blocked` are open access. The publisher (e.g. MDPI, J-STAGE,
ScienceDirect) refuses scripted downloads, but a normal browser fetches them without a
login. ISO, EN and JIS standards are sold per document; check
https://libguides.mit.edu/standards for MIT subscription access.

## OCR (MinerU)

MinerU 4 runs as a **local** server (`parse_server.local.mode = managed`), and telemetry
is disabled. No document is sent to mineru.net. Each paper takes about 1 minute on an M4 Max.
Useful commands:

```bash
.venv-mineru/bin/mineru server status
.venv-mineru/bin/mineru server stop
```
