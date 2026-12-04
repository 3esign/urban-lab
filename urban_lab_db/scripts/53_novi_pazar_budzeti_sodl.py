"""53 - F3n dopuna 10 (2026-12-04): budzeti Grada Novog Pazara 2019-2024 sa data.gov.rs (licenca 'sodl').
API /api/1/datasets/?organization=<id> daje skupove i resurse; preuzimaju se SVI xlsx resursi skupova ciji naslov sadrzi 'Буџет'
i ciji je license == 'sodl'. Fajlovi idu u raw/novi_pazar/budzet_sodl/<godina>/, redovi u manifest.jsonl (fetch_url).
Licenca: Srpska licenca za otvorene podatke nema sopstvenu stranicu teksta (API licenses -> url=null); sadrzaj 'slobodne licence'
je u cl. 26 Zakona o elektronskoj upravi (Sl. glasnik RS 27/2018, procitan u PDF-u mduls.gov.rs) i na data.gov.rs/terms.
Idempotentno: vec preuzeti (ok) URL-ovi se preskacu. Pokretanje: python 53_novi_pazar_budzeti_sodl.py"""
import json, re, sys, time, urllib.request
from _paths import DB_DIR
from common_net import fetch_url

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
H = {"User-Agent": "Mozilla/5.0"}
ORG = "5c8124e3cbe3c8656e50603d"


def api(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=40))


def main():
    skupovi, p = [], 1
    while True:
        r = api(f"https://data.gov.rs/api/1/datasets/?organization={ORG}&page_size=100&page={p}")
        skupovi += r["data"]
        if not r.get("next_page"):
            break
        p += 1
    uspeli = {json.loads(l)["url"] for l in open(DB_DIR / "manifest.jsonl", encoding="utf-8") if l.strip() and json.loads(l).get("ok")}
    n_ok = n_skip = n_fail = 0
    for d in skupovi:
        if d.get("license") != "sodl" or "уџет" not in d["title"]:
            continue
        god = re.search(r"(20\d\d)", d["title"]).group(1)
        for r in d["resources"]:
            if r["format"].lower() != "xlsx":
                continue
            if r["url"] in uspeli:
                n_skip += 1
                continue
            ime = r["url"].rsplit("/", 1)[1]
            res = fetch_url(r["url"], dest=DB_DIR / "raw/novi_pazar/budzet_sodl" / god / ime, city="novi_pazar",
                            layer="budget_sodl", source_name=f"NP budzet {god} (data.gov.rs, sodl): {ime[:60]}")
            if res.get("ok"):
                n_ok += 1
            else:
                n_fail += 1
                print("NEUSPEH", r["url"], res.get("error"))
            time.sleep(1.0)
    print(json.dumps({"preuzeto": n_ok, "vec_bilo": n_skip, "neuspelo": n_fail}))


main()
