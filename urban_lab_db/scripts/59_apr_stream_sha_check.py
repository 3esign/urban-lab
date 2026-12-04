"""Urban Lab — da li APR strim iz manifesta (red bez local_path) i danas daje isti SHA-256. Strimuje i hesira, ne cuva fajl, ne dira manifest.
Pokretanje: python 59_apr_stream_sha_check.py
"""
import hashlib, json, urllib.request
from _paths import DB_DIR
redovi = [json.loads(l) for l in open(DB_DIR / "manifest.jsonl", encoding="utf-8") if l.strip()]
for r in redovi:
    if r.get("ok") and not r.get("local_path") and "openapi.apr.gov.rs" in r.get("url", ""):
        h = hashlib.sha256(); n = 0
        try:
            with urllib.request.urlopen(urllib.request.Request(r["url"], headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"}), timeout=90) as f:
                for b in iter(lambda: f.read(1 << 20), b""): h.update(b); n += len(b)
            print(r["url"].rsplit("/", 1)[-1], "manifest", r["bytes"], r["sha256"][:12], "| danas", n, h.hexdigest()[:12], "| ISTO" if h.hexdigest() == r["sha256"] else "| RAZLICITO")
        except Exception as e:
            print(r["url"], "GRESKA", repr(e)[:120])
