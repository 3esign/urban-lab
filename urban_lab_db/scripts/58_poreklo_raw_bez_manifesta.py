"""Urban Lab — poreklo fajlova iz raw/ koji nemaju red u manifest.jsonl.
Za svaki fajl: velicina, SHA-256, istovetnost sa fajlom koji JESTE u manifestu (isti SHA), skripte u scripts/ koje pominju ime fajla,
i vrsta (probe | izvedeno | preuzeto). Samo cita raw/ i scripts/; pise urban_lab_db/provenance_raw_bez_manifesta.jsonl (jedan red po fajlu, preraspisuje se).
Pokretanje: python 58_poreklo_raw_bez_manifesta.py   (najpre 37_audit_manifest.py, cita njegov spisak)
"""
import hashlib, json, re
from pathlib import Path
from _paths import DB_DIR, REPO_DIR

SCRIPTS = Path(__file__).resolve().parent
audit = json.loads((DB_DIR / "curated" / "analysis" / "audit_manifest.json").read_text(encoding="utf-8"))
manifest = [json.loads(l) for l in open(DB_DIR / "manifest.jsonl", encoding="utf-8") if l.strip()]
sha_u_manifestu = {}
for r in manifest:
    if r.get("ok") and r.get("sha256") and r.get("local_path"): sha_u_manifestu.setdefault(r["sha256"], r["local_path"])
tekstovi = {s.name: s.read_text(encoding="utf-8", errors="replace") for s in sorted(SCRIPTS.glob("*.py")) if s.name not in ("37_audit_manifest.py", "58_poreklo_raw_bez_manifesta.py")}

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

# Rucno utvrdjeno citanjem skripti (grep linije u napomeni); koristi se samo ako ime fajla nije nadjeno u tekstu skripte.
RUCNO = [
    (r"/elections/dip_(lok|parl)_\d+\.zip$", "preuzeto", ["25_wave4_elections_all_5cities.py"], "kopija probe dip_*_zip.bin (isti SHA); 25_...:83 snima probu, 25d cita zip iz elections/"),
    (r"/elections/cik_(dbname_\d+\.json|test\.bin)$", "probe", ["25_wave4_elections_all_5cities.py", "25e_finalize_elections_5cities.py"], "fetch_url(..., save_manifest=False): 25:124 cik_test, 25e:151 cik_dbname_*"),
    (r"/elections/cik_(el_list_24|24_eu)\.bin$", "probe", ["25c_inspect_elections_formats.py"], "25c:44-46 popis izbora CIK, sacuvano bez reda u manifestu"),
    (r"/mobility_and_permits/gtfs_stops_.*\.json$", "izvedeno", ["24b_wave4_gtfs_and_rzs_permits.py"], "24b:36 stanice izvedene iz GTFS zip-a"),
    (r"/mobility_and_permits/gtfs_zet_zagreb\.zip$", "preuzeto", ["24b_wave4_gtfs_and_rzs_permits.py"], "GTFS ZET; isti SHA kao probes/zet_gtfs_direct.bin"),
    (r"/news/news_rss_gdelt_5cities\.json$", "izvedeno", ["23_wave4_news_gdelt_local_rss.py", "23b_gdelt_sarajevo_travnik_retry.py"], "23:160 zbirni JSON iz GDELT i RSS odgovora koji JESU u manifestu"),
    (r"/sensors/worldbank_diaspora_macro_3countries\.json$", "izvedeno", ["24_wave4_sensors_air_weather_wb.py"], "24:189 zbir Svetske banke (wb_* odgovori su u manifestu)"),
    (r"/probes/", "probe", ["21a_probe_wave4_endpoints.py", "25a_discover_elections_gtfs_permits.py", "25b_probe_elections_exact_apis.py", "25h_cik_exact_probe.py"], "probni odgovor, ime fajla se ne pominje doslovno; tacna skripta nije utvrdjena (jedna od navedenih)"),
]

# F3n krug 29: fajlovi snimljeni ad-hoc tokom sondiranja, bez sacuvane skripte (skripta_utvrdjena ostaje False).
ADHOC = {
    r"/nabavke_sonda/ds_[0-9a-f]+\.json$": "probe: CKAN dataset JSON (data.gov.rs) snimljen ad-hoc tokom F3n kruga 27/28; nijedna sacuvana skripta ga ne pise (kontekst sondiranja: 60_novi_pazar_nabavke_probe.py)",
}
izlaz = []
for rel in audit["raw_bez_manifesta_spisak"]:
    p = REPO_DIR / rel
    ime = p.name
    skripte = [n for n, t in tekstovi.items() if ime in t or (ime.rsplit(".", 1)[0] in t and len(ime.rsplit(".", 1)[0]) > 12)]
    h = sha256(p)
    if "/probes/" in rel: vrsta = "probe"
    elif re.search(r"(parsed_|_summary|_consolidated|_parsed|_clean|_snapshot|_baseline|_core|_all_munis|cik_dbname|_matrix|_institutions|_eu_funded|works_about_5cities|monthly_)", ime): vrsta = "izvedeno"
    else: vrsta = "nerazvrstano"
    napomena = ""; utvrdjeno = bool(skripte)
    for rx, v, sk, nap in RUCNO:
        if re.search(rx, rel):
            vrsta, napomena = v, nap
            if not skripte: skripte, utvrdjeno = sk, "/probes/" not in rel
            break
    for rx, nap in ADHOC.items():
        if re.search(rx, rel):
            vrsta, napomena, utvrdjeno, skripte = "probe", nap, False, []
    izlaz.append({"local_path": rel, "bytes": p.stat().st_size, "sha256": h, "vrsta": vrsta, "isti_sha_u_manifestu": sha_u_manifestu.get(h), "skripte_koje_pominju": skripte, "skripta_utvrdjena": utvrdjeno, "napomena": napomena})
with open(DB_DIR / "provenance_raw_bez_manifesta.jsonl", "w", encoding="utf-8", newline="\n") as f:
    for r in izlaz: f.write(json.dumps(r, ensure_ascii=False) + "\n")
from collections import Counter
print(Counter(r["vrsta"] for r in izlaz), "isti_sha:", sum(1 for r in izlaz if r["isti_sha_u_manifestu"]), "bez_skripte:", sum(1 for r in izlaz if not r["skripte_koje_pominju"]), "skripta_utvrdjena:", sum(1 for r in izlaz if r["skripta_utvrdjena"]))
for r in izlaz:
    if not r["skripte_koje_pominju"] or r["vrsta"] == "nerazvrstano": print(r["vrsta"], r["local_path"].replace("urban_lab_db/raw/", ""), r["isti_sha_u_manifestu"] or "")
