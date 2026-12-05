"""77 - zavrsna revizija prava_izvora.json za sve slojeve (krug 42).

1. Doteruje registar: OSM zapis prosiruje na sve Overpass zrcala iz manifesta
   (overpass-api.de, lz4.overpass-api.de, overpass.kumi.systems, overpass.private.coffee,
   maps.mail.ru - isti OSM podaci pod ODbL); dodaje zapis za jnportal.ujn.gov.rs
   (procitano 2026-12-05: naslovna 200 bez licence, robots.txt 'Disallow: /',
   /legal-base bez teksta o ponovnoj upotrebi, /uslovi-koristenja i /pravila-privatnosti 404,
   nije na data.gov.rs -> procitano-bez-licence).
2. Gradi pokrovnost po slojevima iz manifest.jsonl (samo ok redovi):
   svaki sloj -> hostovi -> zapis u registru -> status.
   Redovi bez http(s) url (file://, lokalno:) idu na zapis 'raw' (lokalno izvedeni fajlovi).
3. Pise curated/analysis/prava_izvora_slojevi.json (masinski) - docs/07 odeljak
   'Pokrovnost po slojevima' generise 41_prava_izvora.py iz tog fajla.

Samo cita manifest i registar; nista ne preuzima sa mreze.
Pokretanje: python 77_prava_izvora_slojevi.py
"""
import json
from datetime import datetime, timezone
from urllib.parse import urlparse
from _paths import DB_DIR

REG_PATH = DB_DIR / "curated/analysis/prava_izvora.json"
SLOJEVI_PATH = DB_DIR / "curated/analysis/prava_izvora_slojevi.json"
DANAS = datetime.now(timezone.utc).date().isoformat()

reg = json.loads(REG_PATH.read_text(encoding="utf-8"))
izvori = reg["izvori"]

# --- 1a. OSM zapis: prosiri host na sva Overpass zrcala iz manifesta ---
OVERPASS_ZRCALA = ["overpass-api.de", "lz4.overpass-api.de", "overpass.kumi.systems",
                   "overpass.private.coffee", "maps.mail.ru"]
for z in izvori:
    if z["host"].startswith("download.geofabrik.de"):
        host_set = [h.strip() for h in z["host"].split(";")]
        for h in OVERPASS_ZRCALA:
            if h not in host_set:
                host_set.append(h)
        z["host"] = "; ".join(host_set)
        z["uslovi"] += (" Overpass zrcala (overpass-api.de, lz4.overpass-api.de, overpass.kumi.systems, "
                        "overpass.private.coffee, maps.mail.ru) poslužuju iste OSM podatke pod ODbL; "
                        "njihov usage policy uređuje opterećenje servera, ne licencu podataka "
                        "(provereno 2026-12-05: overpass-api.de/api/status odgovara).")
        z["provereno"] = "2026-12-04; zrcala 2026-12-05"

# --- 1b. Novi zapis: jnportal.ujn.gov.rs (UJN RS) ---
hostovi = {h.strip() for z in izvori for h in z["host"].split(";")}
if "jnportal.ujn.gov.rs" not in hostovi:
    izvori.append({
        "host": "jnportal.ujn.gov.rs",
        "izvor": "Portal javnih nabavki RS - Uprava za javne nabavke Republike Srpske (registar ugovora, oglasi)",
        "licenca": "Nije nadjena (nema izjave o licenci na portalu)",
        "uslovi": ("Procitano 2026-12-05: naslovna https://jnportal.ujn.gov.rs/ (200, navigacija bez stavke "
                   "o uslovima/licenci); robots.txt kaze 'Disallow: /' za sve agente; /legal-base (200) daje "
                   "listu pravnih osnova ali bez teksta o ponovnoj upotrebi u statickom HTML; /uslovi-koristenja, "
                   "/uslovi, /pravila-privatnosti, /o-portalu vracaju 404; UJN nije izdavac ni na jednom skupu na "
                   "data.gov.rs (organizations/?q=Uprava za javne nabavke -> 0). Registar ugovora je javan po "
                   "Zakonu o javnim nabavkama RS, ali portal ne daje licencu za ponovnu upotrebu. "
                   "[F3n42 status] Procitano koliko je dostupno; nema licence - vazi podrazumevano autorsko pravo, "
                   "nije dozvola."),
        "dokaz_url": ("https://jnportal.ujn.gov.rs/ ; https://jnportal.ujn.gov.rs/robots.txt ; "
                      "https://jnportal.ujn.gov.rs/legal-base ; https://data.gov.rs/api/1/organizations/?q=Uprava%20za%20javne%20nabavke"),
        "provereno": DANAS,
        "status": "procitano-bez-licence",
        "posledica": ("Podaci iz registra ugovora su javni akt (ZJN RS); analiza i agregati uz 'Izvor: Portal javnih "
                      "nabavki RS (UJN), jnportal.ujn.gov.rs, datum preuzimanja'; masovna redistribucija sirovih "
                      "zapisa (npr. svi ugovori jednog narucioca) bez pisanog odgovora UJN - ne; nacrt upita: docs/08.")
    })

REG_PATH.write_text(json.dumps(reg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

# --- 2. Pokrovnost po slojevima iz manifesta (ok redovi) ---
pokriveno = {}
for z in reg["izvori"]:
    for h in z["host"].split(";"):
        pokriveno[h.strip().lower()] = z
alias = {"maps.mail.ru": "download.geofabrik.de", "github.com": "www.geoboundaries.org"}

def registar_za_host(h):
    h = h.lower()
    if h in pokriveno:
        return pokriveno[h]
    if h in alias and alias[h] in pokriveno:
        return pokriveno[alias[h]]
    for rh, z in pokriveno.items():  # poddomensko poklapanje (npr. api.x.y -> x.y)
        if h.endswith("." + rh) or rh.endswith("." + h):
            return z
    return None

REDOSLED = {"nepokriveno": 0, "procitano-bez-licence": 1, "potvrdjeno": 2}  # najlosiji status pobedjuje
slojevi = {}
for linija in (DB_DIR / "manifest.jsonl").read_text(encoding="utf-8").splitlines():
    if not linija.strip():
        continue
    r = json.loads(linija)
    if not r.get("ok"):
        continue
    url = r.get("url") or ""
    parsed = urlparse(url)
    h = parsed.netloc.lower() if parsed.scheme in ("http", "https") and parsed.netloc else "raw"
    z = registar_za_host(h)
    s = slojevi.setdefault(r["layer"], {"fajlova": 0, "bajtova": 0, "hostovi": {}, "status": "potvrdjeno", "zapis": None})
    s["fajlova"] += 1
    s["bajtova"] += r.get("bytes") or 0
    s["hostovi"][h] = s["hostovi"].get(h, 0) + 1
    if z is None:
        s["status"] = "nepokriveno"
        s["zapis"] = None
    else:
        if REDOSLED.get(z["status"], 1) < REDOSLED.get(s["status"], 2):
            s["status"] = z["status"]
            s["zapis"] = z["host"]
        elif s["zapis"] is None:
            s["zapis"] = z["host"]

slojevi_out = []
for naziv in sorted(slojevi):
    s = slojevi[naziv]
    licenca = ""
    for h in s["hostovi"]:
        zz = registar_za_host(h)
        if zz is not None:
            licenca = zz["licenca"]
            break
    slojevi_out.append({
        "sloj": naziv, "fajlova": s["fajlova"], "bajtova": s["bajtova"],
        "hostovi": s["hostovi"], "registar_host": s["zapis"], "status": s["status"],
        "licenca": licenca,
    })

pokriveno_n = sum(1 for s in slojevi_out if s["status"] != "nepokriveno")
out = {
    "meta": {
        "generisano": datetime.now(timezone.utc).isoformat(),
        "izvor": "manifest.jsonl (ok redovi) + curated/analysis/prava_izvora.json",
        "napomena": ("Redovi bez http(s) url (file://, lokalno:) mapirani su na zapis 'raw' (lokalno izvedeni "
                     "fajlovi). Status sloja je najlosiji status njegovih hostova; 'nepokriveno' = neki host bez "
                     "zapisa u registru - nikad se ne pretpostavlja licenca."),
        "slojeva_ukupno": len(slojevi_out),
        "slojeva_pokriveno": pokriveno_n,
        "slojeva_nepokriveno": len(slojevi_out) - pokriveno_n,
    },
    "slojevi": slojevi_out,
}
SLOJEVI_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

print(json.dumps({
    "registar_zapisa": len(reg["izvori"]),
    "slojeva": len(slojevi_out),
    "pokriveno": pokriveno_n,
    "nepokriveno": [s["sloj"] for s in slojevi_out if s["status"] == "nepokriveno"],
    "po_statusu": {st: sum(1 for s in slojevi_out if s["status"] == st)
                   for st in sorted({s["status"] for s in slojevi_out})},
}, ensure_ascii=False))
