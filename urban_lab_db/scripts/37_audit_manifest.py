"""Urban Lab — audit manifest.jsonl: ponovljivost i poreklo sirovih fajlova.
Samo cita. Za svaki red manifesta proverava da li fajl postoji, da li se velicina i SHA-256 poklapaju,
sortira neuspela preuzimanja po uzroku i nalazi fajlove u raw/ koji nisu u manifestu.
Izlaz: docs/01_AUDIT_MANIFESTA.md (citljivo) i curated/analysis/audit_manifest.json (masinski).
Pokretanje: python 37_audit_manifest.py [--brzo]   (--brzo preskace SHA-256 i proverava samo postojanje/velicinu)
"""
import hashlib, json, re, sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from _paths import DB_DIR, REPO_DIR

BRZO = "--brzo" in sys.argv
RAW = DB_DIR / "raw"


# Izvori precrtani rucno, svaki sa razlogom i datumom provere. Izlaze iz "otvorenih" ali ostaju vidljivi u posebnom odeljku izvestaja.
# Dodati red samo posle provere: sajt radi, a adresa i njene uobicajene zamene (/feed, /rss) vracaju 404, bez novog feeda na naslovnoj.
PRECRTANO = {
    "https://api.gdeltproject.org/api/v2/doc/doc?query=Travnik+%28Bosnia+OR+economy+OR+investment+OR+road+OR+municipality+OR+tourism%29&mode=artlist&maxrecords=40&timespan=3m&format=json": "api.gdeltproject.org (2026-12-04): HTTP 429 u 13 pokusaja kroz vise krugova, i posle pauze od 30 s (56_retry_gdelt_travnik.py); zamenski upit bez 'municipality' prosao (gdelt_artlist_travnik_retry.json, 1172 B) ali vraca 2 clanka iz SAD (Abraham, hometownsource.com) - nema vrednosti za Travnik; GDELT pokriva Beograd, Zagreb, Sarajevo i Novi Pazar",
    "https://www.indikator.ba/index.php?format=feed&type=rss": "indikator.ba (2026-12-04): sajt radi (200), RSS adresa i /feed, /feed/ vracaju 404, naslovna nema <link rel=alternate> feed",
    "https://lidermedia.hr/rss/": "lidermedia.hr (2026-12-04): sajt radi (200), /rss/, /rss, /feed, /feed/, /feed/rss vracaju 404, naslovna nema feed",
    "https://sbk-ksb.gov.ba/hr/dokumenti/budzet-proracun.html": "sbk-ksb.gov.ba (2026-12-04): sajt radi (200), stranica proracuna ne postoji; naslovna nema veze na proracun/budzet; drugi izvor za fiskalne podatke Travnika je potreban",
    "https://popispoljoprivrede.stat.gov.rs/media/31161/табела-43-живина-по-врстама-на-дан-30-септембра-2023.xlsx": "popispoljoprivrede.stat.gov.rs (2026-12-04): adresa je na stranici /sr-Cyrl/tabele/ ali server je odbija (HTTP 403, i sa Referer/UA); ostale tabele (npr. tabela-41) rade sa istim zaglavljima; zastita ne sme da se zaobilazi; zamena: trazena tabela zivine nije kriticna, vratiti se ako RZS otvori fajl",
    "https://www.izbori.ba/api_2018/race5_electoralunit/WebResult_2024MUNIP1_2026_2_11_13_38_50/1": "izbori.ba (2026-12-04): server vraca SQL gresku 'Invalid object name ...Race_5.ElectoralUnit' - snimak MUNIP1_2026_2_11 vise ne postoji; i u konacnom snimku MUNI_2024_9_19 race5 daje isti 500, a race9 radi (15991 B, ok u manifestu)",
    "https://www.izbori.ba/api_2018/race9_electoralunit/WebResult_2024MUNIP1_2026_2_11_13_38_50/1": "izbori.ba (2026-12-04): stari snimak MUNIP1_2026_2_11 ne postoji (SQL 'Invalid object name'); isti race9 u konacnom snimku MUNI_2024_9_19 uspeo (15991 B)",
    "https://jnportal.ujn.gov.rs/api/": "jnportal.ujn.gov.rs (2026-12-05, sonda 82 krug 45): /api/ vraca HTTP 401 - nema otvorenog API-ja; ovo je nalaz sonde (nabavke 2021+ nisu otvoreno objavljene), ne greska preuzimanja",
    "https://jnportal.ujn.gov.rs/open-data": "jnportal.ujn.gov.rs (2026-12-05, sonda 82 krug 45): /open-data vraca HTTP 404 - nema open-data sekcije; nalaz sonde, vidi docs/11",
    "https://jnportal.ujn.gov.rs/OpenD/": "jnportal.ujn.gov.rs (2026-12-05, sonda 82 krug 45): /OpenD/ vraca HTTP 404; naslovna / je 200, ali nema otvorenih podataka - nalaz sonde, vidi docs/11",
    "https://tin.ks.gov.ba/View1View/57?showdetail=": "tin.ks.gov.ba (2026-12-11, OP2 krug 1 sesija c1797014879543rr2m): host nedostupan sa ovog tela (WinError 10060 connection timeout, vise pokusaja 20-60 s); CDX upit web.archive.org bez snimka za ceo host; sadrzaj Registra taksi i naknada KS zamenjen aktio.ba punim tekstom akata iz Sl. novina KS (npr. act/113374)",
    "https://tin.ks.gov.ba/View1View/58?showdetail=": "tin.ks.gov.ba (2026-12-11, OP2 krug 1): isti host kao View1View/57 - nedostupan (10060), bez wayback snimka; zamena aktio.ba",
    "https://tin.ks.gov.ba/View1View/76?export=print": "tin.ks.gov.ba (2026-12-11, OP2 krug 1): isti host - nedostupan (10060), bez wayback snimka; zamena aktio.ba",
    "https://tin.ks.gov.ba/View1List?start=146": "tin.ks.gov.ba (2026-12-11, OP2 krug 1): isti host - nedostupan (10060), bez wayback snimka; zamena aktio.ba",
    "https://propisi.ks.gov.ba/sites/propisi.ks.gov.ba/files/zakon_o_gradjevinskom_zemljistu_gg23_0.pdf": "propisi.ks.gov.ba (2026-12-11, OP2 krug 1): fajl vraca HTTP 404 pod tim imenom i nema wayback snimka; sadrzaj Zakona o gradjevinskom zemljistu KS dolazi iz aktio.ba (pun tekst akata iz Sl. novina KS) i propisi.ks.gov.ba content strana",
    "https://www.zik.ks.gov.ba/propisi?page=19": "zik.ks.gov.ba (2026-12-11, OP2 krug 1): SSL CERTIFICATE_VERIFY_FAILED sa ovog tela, bez wayback snimka; zamena aktio.ba (sadrzaj brojeva Sl. novina KS)",
}


def uzrok(err):
    """Svodi tekst greske na uzrok i vrstu popravke."""
    e = str(err or "")
    if re.search(r"HTTP 4(00|06|13)", e): return ("HTTP 4xx klijent (zahtev/zaglavlja)", "ispitati zahtev; probati drugu adresu ili zaglavlja")
    if re.search(r"HTTP 404", e): return ("HTTP 404 (adresa ne postoji)", "naci novu adresu ili precrtati izvor")
    if re.search(r"HTTP 429", e): return ("HTTP 429 (ogranicenje stope)", "ponoviti sporo, sa pauzom")
    if re.search(r"HTTP 5\d\d", e): return ("HTTP 5xx (greska servera)", "ponoviti kasnije")
    if "AttributeError" in e: return ("greska u skripti (AttributeError)", "ispraviti kod, ne izvor")
    if "UnicodeEncodeError" in e: return ("greska u skripti (UnicodeEncodeError)", "ispraviti kod, ne izvor")
    if "Timeout" in e or "timed out" in e or "10060" in e: return ("mrezni timeout", "ponoviti sa duzim rokom")
    return ("drugo", "pregledati rucno")


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for blok in iter(lambda: f.read(1 << 20), b""):
            h.update(blok)
    return h.hexdigest()


redovi, losi_json = [], 0
for l in open(DB_DIR / "manifest.jsonl", encoding="utf-8"):
    l = l.strip()
    if not l: continue
    try: redovi.append(json.loads(l))
    except json.JSONDecodeError: losi_json += 1

ok_redovi = [r for r in redovi if r.get("ok")]
neuspeli_svi = [r for r in redovi if not r.get("ok")]
uspeli_url = {r.get("url") for r in ok_redovi}
uspeli_lp = {r.get("local_path") for r in ok_redovi if r.get("local_path")}   # isto odrediste dobijeno preko drugog URL-a (npr. drugo Overpass ogledalo)
kasnije_uspelo = [r for r in neuspeli_svi if r.get("url") in uspeli_url or (r.get("local_path") and r.get("local_path") in uspeli_lp)]   # isti URL je posle (ili ranije) presao
_otv = {}
for r in neuspeli_svi:                                                     # otvoreni: URL nikad nije uspeo; jedan red po URL-u (poslednji pokusaj, da ponovljeni pokusaji ne naduvaju broj)
    if r.get("url") not in uspeli_url and not (r.get("local_path") and r.get("local_path") in uspeli_lp): _otv[(r.get("url"), r.get("local_path"))] = r
precrtani = [r for r in _otv.values() if r.get("url") in PRECRTANO]
neuspeli = [r for r in _otv.values() if r.get("url") not in PRECRTANO]

stanje = Counter(); problemi = []; tokovi = []
u_manifestu = set()
duplikati = defaultdict(list)
poslednji_ok = {}                                                         # manifest je dnevnik (samo dopisuje): na disku je samo poslednje preuzimanje po putanji, raniji redovi su zamenjeni
for i, r in enumerate(ok_redovi):
    if r.get("local_path"): poslednji_ok[r["local_path"]] = i
for i, r in enumerate(ok_redovi):
    lp = r.get("local_path") or ""
    if not lp:                                                            # tok (stream): zabelezeni samo velicina i SHA-256, fajl nikad nije sacuvan
        stanje["tok_bez_fajla"] += 1; tokovi.append({"url": r.get("url"), "bytes": r.get("bytes"), "sha256": r.get("sha256"), "layer": r.get("layer")}); continue
    p = (REPO_DIR / lp).resolve()
    u_manifestu.add(p)
    duplikati[lp].append(r.get("url"))
    if poslednji_ok[lp] != i:
        stanje["zamenjen_novijim_redom"] += 1; continue
    if not p.is_file():
        stanje["fajl_nedostaje"] += 1; problemi.append({"vrsta": "fajl_nedostaje", "local_path": lp, "url": r.get("url")}); continue
    if r.get("bytes") is not None and p.stat().st_size != r["bytes"]:
        stanje["velicina_razlicita"] += 1
        problemi.append({"vrsta": "velicina_razlicita", "local_path": lp, "manifest": r["bytes"], "disk": p.stat().st_size}); continue
    if BRZO:
        stanje["velicina_ok"] += 1; continue
    if sha256(p) == r.get("sha256"): stanje["sha_ok"] += 1
    else:
        stanje["sha_razlicit"] += 1; problemi.append({"vrsta": "sha_razlicit", "local_path": lp, "url": r.get("url")})

# isti local_path iz vise redova (prepisan fajl: SHA moze da se poklapa samo sa poslednjim)
vise = {k: v for k, v in duplikati.items() if len(v) > 1}

raw_fajlovi = {f.resolve() for f in RAW.rglob("*") if f.is_file()} if RAW.exists() else set()
bez_manifesta = sorted(raw_fajlovi - u_manifestu)
bez_manifesta_rel = [p.relative_to(REPO_DIR.resolve()).as_posix() for p in bez_manifesta]
# poreklo fajlova bez reda u manifestu (58_poreklo_raw_bez_manifesta.py): vazi samo ako se SHA-256 sa diska poklapa sa zapisom
poreklo = {}
_pf = DB_DIR / "provenance_raw_bez_manifesta.jsonl"
if _pf.exists():
    for l in open(_pf, encoding="utf-8"):
        if l.strip(): _r = json.loads(l); poreklo[_r["local_path"]] = _r
poreklo_ok = [p for p in bez_manifesta_rel if p in poreklo and (BRZO and poreklo[p]["bytes"] == (REPO_DIR / p).stat().st_size or not BRZO and poreklo[p]["sha256"] == sha256(REPO_DIR / p))]
poreklo_vrste = Counter(poreklo[p]["vrsta"] for p in poreklo_ok)
bez_poreklo = [p for p in bez_manifesta_rel if p not in set(poreklo_ok)]
po_gradu = Counter(p.split("/")[2] if p.count("/") >= 2 else "?" for p in bez_manifesta_rel)
po_ekst = Counter((("." + p.rsplit(".", 1)[1].lower()) if "." in p.rsplit("/", 1)[-1] else "(bez)") for p in bez_manifesta_rel)

grupe = defaultdict(list)
for r in neuspeli:
    u, fix = uzrok(r.get("error"))
    grupe[(u, fix)].append(r)

izvestaj = {
    "napravljeno": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "rezim": "brzo (bez SHA)" if BRZO else "pun (SHA-256)",
    "redova": len(redovi), "neispravan_json": losi_json, "ok": len(ok_redovi), "neuspelih_redova": len(neuspeli_svi),
    "neuspelih_kasnije_uspelo": len(kasnije_uspelo), "neuspelih": len(neuspeli),
    "stanje_ok_redova": dict(stanje), "problemi": problemi, "tokovi_bez_fajla": tokovi,
    "isti_local_path_vise_redova": len(vise),
    "raw_fajlova": len(raw_fajlovi), "raw_bez_manifesta": len(bez_manifesta_rel),
    "raw_bez_manifesta_po_gradu": dict(po_gradu), "raw_bez_manifesta_po_ekstenziji": dict(po_ekst),
    "neuspeli_po_uzroku": {f"{u} -> {fix}": len(v) for (u, fix), v in sorted(grupe.items(), key=lambda kv: -len(kv[1]))},
    "precrtano_rucno": [{"city": r.get("city"), "layer": r.get("layer"), "url": r.get("url"), "razlog": PRECRTANO[r["url"]]} for r in precrtani],
    "neuspeli": [{"city": r.get("city"), "layer": r.get("layer"), "url": r.get("url"), "error": str(r.get("error"))[:160],
                  "uzrok": uzrok(r.get("error"))[0]} for r in neuspeli],
    "raw_bez_manifesta_poreklo_zabelezeno": len(poreklo_ok), "raw_bez_manifesta_poreklo_po_vrsti": dict(poreklo_vrste), "raw_bez_manifesta_bez_poreklo": bez_poreklo,
    "raw_bez_manifesta_spisak": bez_manifesta_rel,
}
(DB_DIR / "curated" / "analysis").mkdir(parents=True, exist_ok=True)
(DB_DIR / "curated" / "analysis" / "audit_manifest.json").write_text(json.dumps(izvestaj, ensure_ascii=False, indent=1), encoding="utf-8")

L = ["# Urban Lab — audit manifesta (generisano)", "",
     f"Generisano: {izvestaj['napravljeno']} · skripta `scripts/37_audit_manifest.py` · režim: {izvestaj['rezim']}. Samo čita; ne uređuje se ručno.", "",
     "## Zbir", "", "| Mera | Vrednost |", "|---|---:|",
     f"| Redova u manifestu | {len(redovi)} |", f"| Uspešnih preuzimanja (`ok`) | {len(ok_redovi)} |", f"| Neuspelih redova (ukupno) | {len(neuspeli_svi)} |", f"| od toga isti URL ili isto odrediste kasnije uspelo | {len(kasnije_uspelo)} |", f"| Neuspelih otvorenih (URL nikad nije uspeo, bez rucno precrtanih) | {len(neuspeli)} |", f"| Rucno precrtano sa razlogom | {len(precrtani)} |"]
for k, v in sorted(stanje.items()): L.append(f"| Uspešni red: {k} | {v} |")
L += [f"| Isti `local_path` iz više redova | {len(vise)} |", f"| Fajlova u `raw/` | {len(raw_fajlovi)} |", f"| Fajlova u `raw/` bez reda u manifestu | {len(bez_manifesta_rel)} |", f"| od toga poreklo zabeleženo (`provenance_raw_bez_manifesta.jsonl`, SHA se poklapa) | {len(poreklo_ok)} |", f"| od toga bez zabeleženog porekla | {len(bez_poreklo)} |", "",
      "## Otvorena neuspela preuzimanja po uzroku", "", "| Uzrok | Broj | Popravka |", "|---|---:|---|"]
for (u, fix), v in sorted(grupe.items(), key=lambda kv: -len(kv[1])): L.append(f"| {u} | {len(v)} | {fix} |")
for (u, fix), v in sorted(grupe.items(), key=lambda kv: -len(kv[1])):
    L += ["", f"### {u} ({len(v)})", ""]
    for r in sorted(v, key=lambda r: (r.get("city") or "", r.get("layer") or "")):
        L.append(f"- `{r.get('city')}` · `{r.get('layer')}` · {r.get('url')}")
if precrtani:
    L += ["", f"## Rucno precrtano ({len(precrtani)})", ""]
    for r in sorted(precrtani, key=lambda r: (r.get("city") or "", r.get("layer") or "")):
        L.append(f"- `{r.get('city')}` · `{r.get('layer')}` · {r.get('url')} — {PRECRTANO[r['url']]}")
L += ["", "## Fajlovi u raw/ bez reda u manifestu", "", "| Grad (folder) | Broj |", "|---|---:|"]
for k, v in sorted(po_gradu.items()): L.append(f"| {k} | {v} |")
L += ["", "| Vrsta (po poreklu) | Broj |", "|---|---:|"]
for k, v in sorted(poreklo_vrste.items(), key=lambda kv: -kv[1]): L.append(f"| {k} | {v} |")
L += ["", "| Ekstenzija | Broj |", "|---|---:|"]
for k, v in sorted(po_ekst.items(), key=lambda kv: -kv[1]): L.append(f"| {k} | {v} |")
if tokovi:
    L += ["", f"## Tokovi bez sačuvanog fajla ({len(tokovi)})", "", "Zabeleženi samo veličina i SHA-256 (strim, bez `local_path`). Ponovljivost: provereno 2026-12-04 (`59_apr_stream_sha_check.py`): oba strima danas daju DRUGAČIJI SHA (companies 57 715 910 → 57 911 375 B; financial-statements 56 946 109 → 56 962 427 B) jer APR osvežava snimak. Trajan zapis su izvedeni fajlovi u `raw/` (`apr_*_companies.jsonl`, `apr_*_hinterland*.jsonl`, presek 2026-10-31), ne sirovi strim.", ""]
    for t in tokovi: L.append(f"- `{t['layer']}` · {t['url']} · {t['bytes']} B · sha256 `{str(t['sha256'])[:16]}…`")
if problemi:
    L += ["", "## Problemi uspešnih redova", ""]
    for p in problemi: L.append(f"- {json.dumps(p, ensure_ascii=False)}")
(DB_DIR / "docs").mkdir(exist_ok=True)
(DB_DIR / "docs" / "01_AUDIT_MANIFESTA.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print(json.dumps({k: izvestaj[k] for k in ("rezim", "redova", "ok", "neuspelih", "stanje_ok_redova", "isti_local_path_vise_redova", "raw_fajlova", "raw_bez_manifesta")}, ensure_ascii=False))
print(json.dumps(izvestaj["neuspeli_po_uzroku"], ensure_ascii=False, indent=1))
