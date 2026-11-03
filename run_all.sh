#!/usr/bin/env bash
# Full pipeline: search -> download -> file manual downloads -> OCR -> index.
# Safe to re-run: every step skips work already done.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p logs
python3 -I -u scripts/search_literature.py        2>&1 | tee logs/search_literature.log
python3 -I -u scripts/download.py "$@"           2>&1 | tee logs/download_all.log
python3 -I -u scripts/ingest_inbox.py            2>&1 | tee logs/ingest_inbox.log
python3 -I -u scripts/ocr_mineru.py              2>&1 | tee logs/ocr.log
python3 -I -u scripts/build_index.py
python3 -I -u scripts/build_knowledge_base.py
