"""Urban Lab — jedan spor pokusaj GDELT Travnik (originalni URL, HTTP 429 u ranijim krugovima).
Pauza 30 s pre zahteva; ako uspe, telo se proverava kao JSON sa kljucem articles; red ide u manifest preko common_net.fetch_url.
Pokretanje: python 56_retry_gdelt_travnik.py
"""
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common_net import RAW_DIR, fetch_url

URL = "https://api.gdeltproject.org/api/v2/doc/doc?query=Travnik+%28Bosnia+OR+economy+OR+investment+OR+road+OR+municipality+OR+tourism%29&mode=artlist&maxrecords=40&timespan=3m&format=json"
time.sleep(30)
r = fetch_url(URL, dest=RAW_DIR / "wave4" / "news" / "gdelt_artlist_travnik.json", city="travnik", layer="wave4_news_gdelt", source_name="gdelt_travnik", timeout=40, retries=1)
print({k: v for k, v in r.items() if k != "_bytes"})
if r["ok"]:
    d = json.loads(r.get("_bytes", b"").decode("utf-8", errors="replace"))
    print("articles:", len(d.get("articles") or []))
