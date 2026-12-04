"""Urban Lab — ponovni pokusaj neuspelih preuzimanja iz manifest.jsonl, po uzroku.
Bira redove ok=false ciji URL nikad kasnije nije uspeo, filtrira po uzroku i ponovo poziva fetch_url
(koji dopisuje nove redove u manifest). Izvor se ne menja: ista adresa, isto odrediste (local_path).
Pokretanje: python 38_retry_failed.py <uzrok> [--suvo]
  uzrok: kod (AttributeError+UnicodeEncodeError) | timeout | 429 | 5xx | 4xx | openalex
  openalex: HTTP 400 jer API vise ne zna polje `grants` (sada `awards,funders`; filter grants.funder -> funders.id);
            trazi se ispravljena adresa, a u manifest se upisuje izvorna
  --suvo: samo ispisi sta bi se ponovilo
"""
import json, sys, time
from _paths import DB_DIR, REPO_DIR
from common_net import fetch_url

UZROCI = {
    "kod": ("AttributeError", "UnicodeEncodeError"),
    "timeout": ("Timeout", "timed out", "10060"),
    "429": ("HTTP 429",),
    "5xx": ("HTTP 500", "HTTP 502", "HTTP 503", "HTTP 504"),
    "4xx": ("HTTP 400", "HTTP 406", "HTTP 413"),
    "openalex": ("HTTP 400",),
}
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
args = [a for a in sys.argv[1:] if not a.startswith("--")]
if not args or args[0] not in UZROCI:
    sys.exit(__doc__)
suvo = "--suvo" in sys.argv
pauza = {'openalex': 3.0, '429': 12.0}.get(args[0], 6.0)

redovi = [json.loads(l) for l in open(DB_DIR / "manifest.jsonl", encoding="utf-8") if l.strip()]
uspeli = {r["url"] for r in redovi if r.get("ok")}
videno, cilj = set(), []
for r in redovi:
    if r.get("ok") or r["url"] in uspeli or r["url"] in videno: continue
    if (args[0] == "openalex") != ("api.openalex.org" in r["url"]): continue  # OpenAlex ima svoj uzrok (losa polja) i dnevni budzet
    if r["url"].split("?")[0].endswith("/interpreter"): continue  # Overpass je POST sa telom upita; manifest ga ne cuva -> ne moze GET-om
    if any(k in str(r.get("error") or "") for k in UZROCI[args[0]]):
        videno.add(r["url"]); cilj.append(r)
print(f"{len(cilj)} URL-ova za ponovni pokusaj ({args[0]})")
ishod = []
for r in cilj:
    dest = (REPO_DIR / r["local_path"]) if r.get("local_path") else None
    if suvo:
        print(" -", r["city"], r["layer"], r["url"][:110]); continue
    url = r["url"]
    if args[0] == "openalex":  # grants vise nije polje; zamene su awards (select) i funders.id (filter)
        url = url.replace("grants.funder", "funders.id").replace("%2Cgrants%2C", "%2Cawards%2Cfunders%2C").replace("%2Cgrants%2Cc", "%2Cawards%2Cfunders%2Cc").replace("%2Cgrants", "%2Cawards%2Cfunders")
        url = url.replace("funders.id%3A", "funders.id%3A")
    res = fetch_url(url, log_url=r["url"], dest=dest, city=r["city"], layer=r["layer"], source_name=r.get("source_name", ""), timeout=90, retries=1)
    ishod.append((bool(res.get("ok")), r["city"], r["layer"], res.get("bytes"), res.get("error"), r["url"]))
    print(("OK  " if res.get("ok") else "FAIL"), r["city"], r["layer"], res.get("bytes") or res.get("error"), r["url"][:90], flush=True)
    time.sleep(pauza)
if not suvo:
    print(f"gotovo: {sum(1 for o in ishod if o[0])} ok / {sum(1 for o in ishod if not o[0])} neuspelo")
