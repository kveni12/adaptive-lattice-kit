"""Shared helpers for the accessible-cosmetic-packaging corpus pipeline.

Plain Python 3 standard library only (no pip installs needed for download/organise).
OCR is the one step that needs MinerU, which lives in its own venv (.venv-mineru).
"""
import csv
import hashlib
import json
import os
import re
import signal
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # accessible-cosmetic-packaging/
CONFIG = ROOT / "config"
CATALOG = ROOT / "catalog"
CORPUS = ROOT / "corpus"
INBOX = ROOT / "inbox"
LOGS = ROOT / "logs"

# Category key -> folder name. Order is the reading order of the corpus.
CATEGORIES = {
    "guidelines_standards": "01_guidelines_standards",
    "regulatory": "02_regulatory",
    "scientific_publications": "03_scientific_publications",
    "computational_design_prior_work": "04_computational_design_prior_work",
    "use_cases_industry": "05_use_cases_industry",
    "user_groups_advocacy": "06_user_groups_advocacy",
    "discussions_community": "07_discussions_community",
    "best_practices_toolkits": "08_best_practices_toolkits",
}

MANIFEST = CATALOG / "manifest.csv"
MANIFEST_FIELDS = [
    "id", "category", "title", "org", "authors", "year", "doi", "url", "type",
    "access", "status", "reason", "file", "sha256", "bytes", "fetched_at",
    "mit_link", "source", "cited_by", "notes", "ocr",
]

MIT_PROXY = "https://libproxy.mit.edu/login?url="
UA = ("Mozilla/5.0 (compatible; MIT-accessible-packaging-research/1.0; "
      "academic literature collection; respects robots.txt)")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def slugify(text, maxlen=60):
    text = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text[:maxlen].strip("-") or "item"


def sha256_bytes(blob):
    return hashlib.sha256(blob).hexdigest()


def mit_link(doi="", url=""):
    """Link that routes through MIT Libraries' EZproxy (Touchstone login in your browser)."""
    target = f"https://doi.org/{doi}" if doi else url
    return MIT_PROXY + target if target else ""


def cat_dir(category, sub):
    d = CORPUS / CATEGORIES[category] / sub
    d.mkdir(parents=True, exist_ok=True)
    return d


# ---------- polite HTTP ----------

_robots = {}
_last_hit = {}
DEFAULT_DELAY = 2.0


class _Deadline:
    """Hard wall-clock limit: socket timeouts don't catch a server that trickles bytes."""
    def __init__(self, seconds):
        self.seconds = int(seconds)

    def _fire(self, *_):
        raise TimeoutError(f"no complete response within {self.seconds}s")

    def __enter__(self):
        self.old = signal.signal(signal.SIGALRM, self._fire)
        signal.alarm(self.seconds)

    def __exit__(self, *exc):
        signal.alarm(0)
        signal.signal(signal.SIGALRM, self.old)


def _robots_for(url):
    p = urllib.parse.urlsplit(url)
    base = f"{p.scheme}://{p.netloc}"
    if base not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            req = urllib.request.Request(base + "/robots.txt", headers={"User-Agent": UA})
            with _Deadline(30), urllib.request.urlopen(req, timeout=15) as r:
                rp.parse(r.read().decode("utf-8", "replace").splitlines())
        except urllib.error.HTTPError as e:
            # 4xx: no robots file -> everything allowed; 5xx -> be conservative only on 401/403
            rp.parse([] if e.code not in (401, 403) else ["User-agent: *", "Disallow: /"])
        except Exception:
            rp.parse([])
        _robots[base] = rp
    return _robots[base]


def robots_allowed(url):
    # can_fetch with our UA falls back to the "User-agent: *" group when none names us.
    return _robots_for(url).can_fetch(UA, url)


def _throttle(url):
    host = urllib.parse.urlsplit(url).netloc
    rp = _robots_for(url)
    delay = rp.crawl_delay(UA) or rp.crawl_delay("*") or DEFAULT_DELAY
    delay = min(float(delay), 30.0)
    wait = _last_hit.get(host, 0) + delay - time.time()
    if wait > 0:
        time.sleep(wait)
    _last_hit[host] = time.time()


def http_get(url, timeout=60, accept=None, check_robots=True, max_bytes=80_000_000):
    """GET a URL politely. Returns (bytes, final_url, content_type). Raises on failure.

    Raises PermissionError if robots.txt disallows the path. Never retries a 403 with a
    different identity: a bot check is a 'no', not an obstacle.
    """
    if check_robots and not robots_allowed(url):
        raise PermissionError("robots.txt disallows this path")
    _throttle(url)
    headers = {"User-Agent": UA, "Accept-Language": "en"}
    if accept:
        headers["Accept"] = accept
    req = urllib.request.Request(url, headers=headers)
    with _Deadline(timeout * 3), urllib.request.urlopen(req, timeout=timeout) as r:
        blob = r.read(max_bytes + 1)
        if len(blob) > max_bytes:
            raise ValueError("file larger than limit")
        return blob, r.geturl(), r.headers.get("Content-Type", "")


def get_json(url, timeout=60):
    blob, _, _ = http_get(url, timeout=timeout, accept="application/json", check_robots=False)
    return json.loads(blob.decode("utf-8"))


def is_pdf(blob):
    return blob[:1024].lstrip().startswith(b"%PDF")


# ---------- manifest ----------

def load_manifest():
    if not MANIFEST.exists():
        return {}
    with open(MANIFEST, newline="", encoding="utf-8") as f:
        return {row["id"]: row for row in csv.DictReader(f)}


def save_manifest(rows):
    CATALOG.mkdir(parents=True, exist_ok=True)
    tmp = MANIFEST.with_suffix(".tmp")
    order = list(CATEGORIES)
    items = sorted(rows.values(), key=lambda r: (order.index(r["category"]) if r["category"] in order else 99, r["id"]))
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MANIFEST_FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in items:
            w.writerow({k: r.get(k, "") for k in MANIFEST_FIELDS})
    os.replace(tmp, MANIFEST)
