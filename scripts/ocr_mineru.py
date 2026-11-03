#!/usr/bin/env python3
"""OCR / layout-parse every downloaded PDF with MinerU, running locally.

MinerU 4 runs as a local server (layout + OCR + table + formula models, on Apple MPS).
The script makes sure parsing is set to the *local* managed server, not mineru.net,
starts the server if needed, and writes one Markdown file per PDF to
corpus/<NN_category>/ocr/<id>.md. Note: stopping this script does not cancel a parse already queued on the server; use
`.venv-mineru/bin/mineru server restart` to clear it. Already-parsed files are skipped, so it can be
re-run at any time (e.g. after ingest_inbox.py adds MIT-library PDFs).

    python3 scripts/ocr_mineru.py [--limit N] [--category scientific_publications] [--force]
"""
import argparse
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
from common import CATALOG, CATEGORIES, LOGS, ROOT, cat_dir, load_manifest, save_manifest  # noqa: E402

MINERU = ROOT / ".venv-mineru" / "bin" / "mineru"
ENV = {**os.environ, "NO_COLOR": "1", "COLUMNS": "200"}


def mineru(*args, timeout=120):
    return subprocess.run([str(MINERU), *args], capture_output=True, text=True, env=ENV, timeout=timeout)


def ensure_local_server():
    if not MINERU.exists():
        sys.exit("ERROR: MinerU not installed. Run: uv venv --python 3.12 .venv-mineru && "
                 "uv pip install --python .venv-mineru/bin/python mineru && "
                 ".venv-mineru/bin/mineru-models-download --tier standard -s huggingface")
    mineru("telemetry", "disable")
    mode = mineru("config", "get", "parse_server.local.mode").stdout
    if "managed" not in mode:
        mineru("config", "set", "parse_server.local.mode", "managed")
        mineru("server", "restart", timeout=300)
    status = mineru("server", "status").stdout + mineru("server", "status").stderr
    if "not running" in status.lower():
        mineru("server", "start", timeout=300)
        time.sleep(60)   # first start loads the models


def page_count(pdf):
    py = ROOT / ".venv-mineru" / "bin" / "python"
    r = subprocess.run([str(py), "-c", "import sys,pypdfium2 as p;print(len(p.PdfDocument(sys.argv[1])))", str(pdf)],
                       capture_output=True, text=True)
    try:
        return int(r.stdout.strip())
    except ValueError:
        return 0


def parse(pdf, out, tier, wait):
    for attempt in range(3):
        r = mineru("parse", str(pdf), "-p", "all", "--tier", tier, "--wait", str(wait),
                   "--no-marker", "--force", "-o", str(out), timeout=wait + 120)
        if out.exists() and out.stat().st_size > 200:
            return True, ""
        err = (r.stderr or r.stdout).strip().splitlines()
        err = next((l for l in reversed(err) if "Warning" not in l and l.strip()), "unknown error")
        if "not ready" in err.lower():
            time.sleep(30)
            continue
        return False, err
    return False, "server not ready"


def save_ocr_fields(updates):
    """Merge only the `ocr` column into the on-disk manifest, so a download running at the
    same time is not overwritten."""
    fresh = load_manifest()
    for rid, val in updates.items():
        if rid in fresh:
            fresh[rid]["ocr"] = val
    save_manifest(fresh)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--category", choices=list(CATEGORIES))
    ap.add_argument("--tier", default="standard", choices=["basic", "standard"])
    ap.add_argument("--big-pages", type=int, default=25,
                    help="documents longer than this use the faster 'basic' tier (same layout+OCR+tables, no VLM pass)")
    ap.add_argument("--wait", type=int, default=1800, help="max seconds per document")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    ensure_local_server()
    manifest = load_manifest()
    todo = []
    for r in manifest.values():
        if r["status"] != "saved" or not r["file"].endswith(".pdf"):
            continue
        if args.category and r["category"] != args.category:
            continue
        out = cat_dir(r["category"], "ocr") / f"{r['id']}.md"
        if out.exists() and out.stat().st_size > 200 and not args.force:
            if not r.get("ocr"):
                r["ocr"] = str(out.relative_to(ROOT))
            continue
        todo.append((r, out))
    if args.limit:
        todo = todo[: args.limit]
    print(f"OCR: {len(todo)} PDFs to parse with MinerU (local, tier={args.tier})")
    log = open(LOGS / "ocr_failures.log", "a")
    updates = {r["id"]: r["ocr"] for r in manifest.values() if r.get("ocr")}
    for i, (r, out) in enumerate(todo, 1):
        t0 = time.time()
        pages = page_count(ROOT / r["file"])
        tier = "basic" if pages > args.big_pages else args.tier
        ok, err = parse(ROOT / r["file"], out, tier, args.wait)
        if ok:
            r["ocr"] = str(out.relative_to(ROOT))
            print(f"  [{i}/{len(todo)}] OK   {r['id']}  ({pages} p, {tier}, {time.time()-t0:.0f}s, {out.stat().st_size//1024} KB)")
        else:
            r["ocr"] = f"failed: {err[:100]}"
            log.write(f"{r['id']}\t{err}\n")
            print(f"  [{i}/{len(todo)}] FAIL {r['id']}  {err[:100]}")
        updates[r["id"]] = r["ocr"]
        if i % 5 == 0:
            save_ocr_fields(updates)
    save_ocr_fields(updates or {r["id"]: r["ocr"] for r in manifest.values() if r.get("ocr")})
    print("DONE")


if __name__ == "__main__":
    main()
