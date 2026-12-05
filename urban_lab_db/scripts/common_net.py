from _paths import DB_DIR, SCRATCH_DIR, rel  # koreni putanja, vidi _paths.py
import hashlib
import json
import os
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(str(DB_DIR))
RAW_DIR = BASE_DIR / "raw"
CURATED_DIR = BASE_DIR / "curated"
MANIFEST_PATH = BASE_DIR / "manifest.jsonl"

for d in [
    RAW_DIR / "beograd",
    RAW_DIR / "zagreb",
    RAW_DIR / "sarajevo",
    RAW_DIR / "novi_pazar",
    RAW_DIR / "travnik",
    RAW_DIR / "common",
    CURATED_DIR / "boundaries",
    CURATED_DIR / "tables",
]:
    d.mkdir(parents=True, exist_ok=True)


def make_ssl_context():
    ctx = ssl.create_default_context()
    return ctx


DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "*/*",
    "Accept-Language": "en-US,en;q=0.9,sr;q=0.8,hr;q=0.8,bs;q=0.8",
}


OVERPASS_UA = "UrbanLab-research/1.0 (univerzitetski kurs, Travnik; kontakt urbanlab-research@svemir.local)"

# OpenAlex: bez kontakta u User-Agent-u zapadamo u podrazumevani (strogi) rate pool
# i dobijamo HTTP 429; sa mailto u UA ulazimo u polite pool (provereno 2026-12-05).
OPENALEX_UA = "UrbanLab-research/1.0 (mailto:urbanlab-research@svemir.local)"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def append_manifest(entry: dict):
    entry.setdefault("checked_at", datetime.now(timezone.utc).isoformat())
    with open(MANIFEST_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def ascii_url(url: str) -> str:
    """IRI -> URI: procentno kodira samo ne-ASCII i nedozvoljene znakove (c, s, cirilica); postojece %XX ostaje."""
    return urllib.parse.quote(url, safe="%/:?&=#+,;@!$'()*~[]-._")


def fetch_url(
    url: str,
    dest: Path | None = None,
    city: str = "common",
    layer: str = "misc",
    source_name: str = "",
    timeout: int = 45,
    headers: dict | None = None,
    data: bytes | None = None,
    retries: int = 2,
    save_manifest: bool = True,
    log_url: str | None = None,
) -> dict:
    # log_url: u manifest se upisuje ova (izvorna) adresa, a stvarno se trazi `url` (npr. ispravljen upit); audit tako zatvara red
    if dest is not None:
        dest = Path(dest)  # skripte ponekad prosledjuju str; ranije AttributeError: 'str' ... 'parent'
    hdrs = dict(DEFAULT_HEADERS)
    if any(h in urllib.parse.urlsplit(url).netloc for h in ("overpass", "openalex")):
        # OpenAlex vraca 429 na lazni browserski UA (curl 2026-12-04: Chrome UA 429, iskren UA 200, isti kljuc/budzet)
        hdrs["User-Agent"] = OVERPASS_UA  # Overpass vraca 406 na lazni browserski User-Agent (potvrdjeno curl-om 2026-12-04)
    if headers:
        hdrs.update(headers)
    ctx = make_ssl_context()
    t0 = time.time()
    last_err = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(ascii_url(url), data=data, headers=hdrs)
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                raw = resp.read()
                status = getattr(resp, "status", 200)
                ctype = resp.headers.get("Content-Type", "")
                final_url = resp.geturl()
                digest = sha256_bytes(raw)
                if dest is not None:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(raw)
                rec = {
                    "ok": True,
                    "city": city,
                    "layer": layer,
                    "source_name": source_name,
                    "url": log_url or url,
                    "final_url": final_url,
                    "http_status": status,
                    "content_type": ctype,
                    "bytes": len(raw),
                    "sha256": digest,
                    "local_path": rel(dest) if dest else None,
                    "elapsed_s": round(time.time() - t0, 2),
                }
                if data is not None:
                    rec["request_body"] = data.decode("utf-8", errors="replace")  # POST (Overpass): bez tela se red ne moze ponoviti
                if save_manifest:
                    append_manifest(rec)
                rec["_bytes"] = raw
                return rec
        except urllib.error.HTTPError as e:
            last_err = f"HTTP {e.code}: {e.reason}"
            if e.code in (400, 401, 403, 404, 410):
                break
            time.sleep(1.5 * (attempt + 1))
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
            time.sleep(1.5 * (attempt + 1))

    rec = {
        "ok": False,
        "city": city,
        "layer": layer,
        "source_name": source_name,
        "url": log_url or url,
        "http_status": None,
        "error": last_err,
        "local_path": rel(dest) if dest else None,
        "elapsed_s": round(time.time() - t0, 2),
    }
    if data is not None:
        rec["request_body"] = data.decode("utf-8", errors="replace")
    if save_manifest:
        append_manifest(rec)
    return rec
