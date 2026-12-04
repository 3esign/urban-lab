"""Urban Lab — ispravljene adrese za izvore ciji je upit bio pogresan (ne mreza). Svaki popravak je jedan red u ISPRAVKE.
Trazi se ispravljena adresa, a u manifest se upisuje izvorna (log_url), pa audit zatvara taj red.
Pokretanje: python 39_fix_sources.py [--suvo]
"""
import json, sys
from _paths import DB_DIR, REPO_DIR
from common_net import fetch_url

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
EST = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/avia_paoa"
ISPRAVKE = [
    # avia_paoa nema dimenziju `geo` (nego rep_airp + freq); stari upit je vracao 413 (asinhroni odgovor).
    # Posledica: umesto drzava HR/RS dobijaju se aerodromi Zagreb (HR_LDZA) i Beograd (RS_LYBE), godisnje, putnici.
    ("avia_paoa", EST + "?format=JSON&lang=EN&freq=A&unit=PAS&tra_meas=PAS_CRD&rep_airp=HR_LDZA&rep_airp=RS_LYBE&sinceTimePeriod=2019"),
    # popispoljoprivrede.stat.gov.rs: staza /sr-Latn/rezultati/ ne postoji (404); stranica rezultata je sada /rezultati24/tabele-pp/
    ("popispoljoprivrede.stat.gov.rs/sr-Latn/rezultati/", "http://popispoljoprivrede.stat.gov.rs/rezultati24/tabele-pp/"),
    # fzs.ba/Podaci/KantBr4.pdf (404): FZS je preselio publikaciju "Kantoni u brojkama" (fzs.ba/index.php/2021/06/30/kantoni-u-brojkama/);
    # KantBr4 = Zenicko-dobojski kanton; najnovije izdanje je upload iz 2026/03
    ("fzs.ba/Podaci/KantBr4.pdf", "https://fzs.ba/wp-content/uploads/2026/03/zenicko-dobojski-kanton.pdf"),
]
redovi = [json.loads(l) for l in open(DB_DIR / "manifest.jsonl", encoding="utf-8") if l.strip()]
uspeli = {r["url"] for r in redovi if r.get("ok")}
for kljuc, nova in ISPRAVKE:
    stari = next((r for r in redovi if not r.get("ok") and kljuc in r["url"] and r["url"] not in uspeli), None)
    if not stari:
        print("nema otvorenog reda za", kljuc); continue
    print("popravka:", kljuc, "->", nova[:100])
    if "--suvo" in sys.argv: continue
    res = fetch_url(nova, log_url=stari["url"], dest=REPO_DIR / stari["local_path"], city=stari["city"], layer=stari["layer"],
                    source_name=stari.get("source_name", ""), timeout=90, retries=1)
    print(" ", "OK" if res.get("ok") else "FAIL", res.get("bytes") or res.get("error"))
