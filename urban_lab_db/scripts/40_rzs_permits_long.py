"""Urban Lab — RZS 050204IND01 (dozvole za izgradnju): server odgovara tek posle ~2 min (curl: 46 MB za 117 s),
pa fetch_url sa rokom 90 s nikad ne uspe. Isti URL-ovi, duzi rok (400 s), bez ponavljanja. Upis u manifest ide preko fetch_url.
Pokretanje: python 40_rzs_permits_long.py   (traje do ~15 min; pokretati u pozadini)
"""
import json, sys
from _paths import DB_DIR, REPO_DIR
from common_net import fetch_url

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
redovi = [json.loads(l) for l in open(DB_DIR / "manifest.jsonl", encoding="utf-8") if l.strip()]
uspeli = {r["url"] for r in redovi if r.get("ok")}
for url in ("https://opendata.stat.gov.rs/data/WcfJsonRestService.Service1.svc/dataset/050204IND01/1/json",
            "https://opendata.stat.gov.rs/data/WcfJsonRestService.Service1.svc/dataset/050204IND01/1/csv"):
    if url in uspeli: print("vec ok:", url); continue
    r = next(r for r in reversed(redovi) if r["url"] == url)
    res = fetch_url(url, log_url=url, dest=REPO_DIR / r["local_path"], city=r["city"], layer=r["layer"],
                    source_name=r.get("source_name", ""), timeout=400, retries=0)
    print("OK" if res.get("ok") else "FAIL", res.get("bytes") or res.get("error"), url, flush=True)
