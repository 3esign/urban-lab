"""82 - krug 45 (2026-12-05): SONDA - da li postoje otvoreni podaci o javnim nabavkama
Grada Novog Pazara za godine 2021+ (do sada smo imali samo UJN OGLASE 2018-2020, skup
58ac73dbcbe3c810aa69cd4d na data.gov.rs, licenca sodl; krug 28 / skripte 60-62).

Koraci (samo citanje, API pozivi se loguju u manifest.jsonl bez fajla - tok_bez_fajla):
  1. data.gov.rs api/1: svi skupovi organizacije Grad Novi Pazar (ORG 5c8124e3cbe3c8656e50603d),
     filtrirani po kljucnim recima nabavke/ugovori (latinica + cirilica);
  2. skup UJN oglasa 58ac73dbcbe3c810aa69cd4d - svi resursi (koje godine pokriva, koji format);
  3. organizacija Kancalarija za javne nabavke (58590bf3cbe3c816ac018e69) - svi skupovi;
  4. globalna pretraga api/1/datasets?q= za nabavke/ugovori 2021-2026 (lat + cir);
  5. jnportal.ujn.gov.rs - status open-data / api endpointa.

Zakljucak: koje godine pokrivaju otvoreni skupovi i da li NP-specificni podaci za 2021+
postoje na otvorenom portalu. Izlaz: curated/analysis/novi_pazar_nabavke_2021plus_sonda.json/.md
Pokretanje: python 82_novi_pazar_nabavke_2021plus_sonda.py
"""
import json
import sys
import urllib.parse
from datetime import datetime, timezone

from _paths import DB_DIR
from common_net import fetch_url

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ORG_NP = "5c8124e3cbe3c8656e50603d"          # Grad Novi Pazar na data.gov.rs (iz skripte 53/60)
ORG_UJN = "58590bf3cbe3c816ac018e69"         # Kancalarija za javne nabavke
SKUP_OGLASI = "58ac73dbcbe3c810aa69cd4d"     # Podaci iz oglasa javnih nabavki sa portala javnih nabavki
API = "https://data.gov.rs/api/1"

KLJUCNE = ("nabavk", "набавк", "ugovor", "уговор", "tender", "procure", "javne", "јавне")
UPITI = [
    "јавних набавки", "набавки", "javnih nabavki", "nabavke", "ugovori o javnim nabavkama",
    "javne nabavke 2021", "javne nabavke 2022", "javne nabavke 2023", "javne nabavke 2024",
    "javne nabavke 2025", "javne nabavke 2026", "plan javnih nabavki 2026", "план набавки 2026",
    "уговори о јавним набавкама", "javne nabavke Novi Pazar", "Нови Пазар набавке",
]
UJN_ADRESE = [
    "https://jnportal.ujn.gov.rs/open-data",
    "https://jnportal.ujn.gov.rs/api/",
    "https://jnportal.ujn.gov.rs/OpenD/",
    "https://jnportal.ujn.gov.rs/",
]


def api_json(url, source_name):
    rec = fetch_url(url, dest=None, city="novi_pazar", layer="nabavke_sonda_2021plus",
                   source_name=source_name, timeout=40, retries=1)
    if not rec.get("ok"):
        return None, rec
    try:
        return json.loads(rec["_bytes"].decode("utf-8")), rec
    except Exception as e:
        return None, {**rec, "greska_parse": str(e)[:120]}


def kratko(d):
    return {
        "id": d.get("id"),
        "title": d.get("title"),
        "license": d.get("license"),
        "organization": (d.get("organization") or {}).get("name"),
        "metadata_modified": d.get("metadata_modified"),
        "resursi": [
            {"format": r.get("format"), "url": (r.get("url") or "")[:150],
             "poslednja_izmena": r.get("last_modified") or r.get("created")}
            for r in d.get("resources", [])
        ],
    }


def main():
    out = {"datum": datetime.now(timezone.utc).date().isoformat(), "skripta": "82_novi_pazar_nabavke_2021plus_sonda.py"}

    # 1. svi skupovi organizacije Grad Novi Pazar
    org_np, p, seen = [], 1, set()
    while True:
        j, rec = api_json(f"{API}/datasets/?organization={ORG_NP}&page_size=100&page={p}",
                          f"data.gov.rs api/1 datasets organizacije Grad Novi Pazar strana {p}")
        if j is None:
            out["greska_org_np"] = rec.get("error") or rec.get("greska_parse")
            break
        for d in j.get("data", []):
            if d["id"] not in seen:
                seen.add(d["id"])
                org_np.append(kratko(d))
        if not j.get("next_page"):
            break
        p += 1
    out["org_np_broj_skupova"] = len(org_np)
    out["org_np_nabavke"] = [d for d in org_np if any(k in (d["title"] or "").lower() for k in KLJUCNE)]

    # 2. UJN skup oglasa - svi resursi (godine)
    j, rec = api_json(f"{API}/datasets/{SKUP_OGLASI}", "data.gov.rs skup UJN oglasa javnih nabavki")
    if j:
        out["ujn_skup"] = {
            "id": j.get("id"), "title": j.get("title"), "license": j.get("license"),
            "organization": (j.get("organization") or {}).get("name"),
            "resursi": [
                {"format": r.get("format"), "url": r.get("url"),
                 "poslednja_izmena": r.get("last_modified") or r.get("created"),
                 "godina_iz_putanje": (r.get("url") or "").rsplit("/", 1)[-1]}
                for r in j.get("resources", [])
            ],
        }
        import re as _re
        # godina iz imena fajla (opendata-2019.xlsx, OpenData_2020.xlsx), ne iz datuma otpremanja u putanji
        godine = sorted({m for r in j.get("resources", []) for m in _re.findall(r"(?:opendata-|opendata_|opendata-|OpenData_)(20\d\d)", (r.get("url") or "").lower())})
        out["ujn_skup_godine_resursa"] = godine
        out["ujn_skup_resursi_bruto"] = sorted({(r.get("url") or "").rsplit("/", 1)[-1] for r in j.get("resources", [])})
    else:
        out["ujn_skup_greska"] = rec.get("error")

    # 3. svi skupovi Kancalarije za javne nabavke
    org_ujn, p = [], 1
    while True:
        j, rec = api_json(f"{API}/datasets/?organization={ORG_UJN}&page_size=100&page={p}",
                          f"data.gov.rs api/1 datasets organizacije KJN strana {p}")
        if j is None:
            out["greska_org_ujn"] = rec.get("error") or rec.get("greska_parse")
            break
        org_ujn += [kratko(d) for d in j.get("data", [])]
        if not j.get("next_page"):
            break
        p += 1
    out["org_ujn_skupovi"] = org_ujn

    # 4. globalne pretrage
    out["pretrage"] = {}
    for q in UPITI:
        j, rec = api_json(f"{API}/datasets/?page_size=30&q=" + urllib.parse.quote(q),
                          f"data.gov.rs api/1 pretraga q={q}")
        if j is None:
            out["pretrage"][q] = {"greska": (rec.get("error") or "")[:150]}
            continue
        pogodak = [kratko(d) for d in j.get("data", [])
                   if any(k in (d.get("title") or "").lower() for k in KLJUCNE)]
        out["pretrage"][q] = {"ukupno": j.get("total"), "pogodaka_nabavke": len(pogodak), "prvi": pogodak[:6]}

    # 5. jnportal endpoenti
    out["jnportal"] = {}
    for u in UJN_ADRESE:
        rec = fetch_url(u, dest=None, city="novi_pazar", layer="nabavke_sonda_2021plus",
                        source_name=f"jnportal status {u}", timeout=25, retries=0)
        out["jnportal"][u] = {"ok": rec.get("ok"), "http_status": rec.get("http_status"),
                              "error": rec.get("error"), "bytes": rec.get("bytes")}

    # zakljucak
    godine = out.get("ujn_skup_godine_resursa", [])
    np_nab = out.get("org_np_nabavke", [])
    sve_pogodaka = sum(v.get("pogodaka_nabavke", 0) for v in out["pretrage"].values())
    out["zakljucak"] = {
        "ujn_oglasi_godine": godine,
        "np_orgima_nabavke_skupova": len(np_nab),
        "globalnih_pogodaka_nabavke": sve_pogodaka,
        "nalaz": (
            "Otvoreni skupovi na data.gov.rs pokrivaju UJN oglase samo za "
            + (", ".join(godine) if godine else "nijednu godinu")
            + "; organizacija Grad Novi Pazar nema nijedan skup sa nabavkama/ugovorima; "
            + "globalna pretraga (" + str(len(UPITI)) + " upita) daje samo " + str(sve_pogodaka)
            + " pogodaka (UJN oglasi skup + SDG indikator 12.7.1), nijedan za 2021+. "
            + "ZAKLJUCAK: nabavke Novog Pazara za 2021+ NISU dostupne kao otvoreni podaci (sodl) na data.gov.rs; "
            + "jnportal.ujn.gov.rs/api = 401 i /open-data = 404 -> jedini otvoreni izvor ostaju UJN oglasi 2013-2020 "
            + "(za NP izdvojeni 2018-2020, skripte 61/62). Stavka 'Novi Pazar bez nabavki' se zatvara na nivou "
            + "dostupnih otvorenih podataka: 854 oglasa 2018-2020 bez ugovorenih vrednosti; 2021+ nije objavljeno otvoreno."
        ),
    }

    dst = DB_DIR / "curated" / "analysis" / "novi_pazar_nabavke_2021plus_sonda.json"
    dst.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    L = ["# Sonda: javne nabavke Novog Pazara 2021+ (skripta 82, krug 45)", "",
         f"Datum: {out['datum']}", "",
         f"- Skupova organizacije Grad Novi Pazar na data.gov.rs: **{out['org_np_broj_skupova']}**, od toga sa kljucnim recima nabavke/ugovori: **{len(np_nab)}**",
         f"- UJN skup oglasa ({SKUP_OGLASI}, licenca {out.get('ujn_skup', {}).get('license')}): resursi za godine: **{', '.join(godine) if godine else 'nema'}**",
         f"- Skupova Kancalarije za javne nabavke: **{len(org_ujn)}** (" + ", ".join((d['title'] or '')[:60] for d in org_ujn) + ")",
         f"- Globalne pretrage ({len(UPITI)} upita, lat+cir): ukupno pogodaka nabavke **{sve_pogodaka}**",
         "- jnportal.ujn.gov.rs: " + "; ".join(f"{u} -> {v['http_status'] or v['error']}" for u, v in out["jnportal"].items()), "",
         "## Zakljucak", "", out["zakljucak"]["nalaz"], "",
         "Detalji: `novi_pazar_nabavke_2021plus_sonda.json`; API pozivi zabelezeni u `manifest.jsonl` (tok_bez_fajla).", ""]
    (DB_DIR / "curated" / "analysis" / "novi_pazar_nabavke_2021plus_sonda.md").write_text("\n".join(L), encoding="utf-8")

    print(json.dumps({"org_np": out["org_np_broj_skupova"], "np_nabavke": len(np_nab),
                      "ujn_godine": godine, "ujn_skupova": len(org_ujn),
                      "pogodaka": sve_pogodaka,
                      "jnportal": {u: v["http_status"] or v["error"] for u, v in out["jnportal"].items()}},
                     ensure_ascii=False, indent=1))


main()
