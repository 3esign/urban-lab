"""79 - F3n krug 44 (2026-12-05): verifikacija pokrivenosti PRAVIH OSM osnova zgrada za svih 5 gradova.

server.mjs ucitava SVE curated/boundaries/osm_building_footprints_*.geojson (glob, first-wins)
i kljuceve `building_uid` + `alias_uids` stavlja u footprintByUid; zgrada sa pogodnim uid-om
se crta kao pravi poligon umesto bbox kvadra. Ovaj alat ponavlja istu logiku nad fajlovima
na disku i proverava nad xs_buildings_3d (urban_lab_5cities_v4.sqlite, read-only) koliko
redova ima pravu osnovu.

Izlaz:
  curated/analysis/osm_footprints_pokrivenost_svih5.json  - izvestaj (manifest red, izvedeno)
  docs/09_FOOTPRINTS_POKRIVENOST.md                       - kratki citljivi izvestaj

Pokretanje: python 79_footprints_pokrivenost_svih5.py
"""

import json
import re
import sqlite3
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from _paths import DB_DIR, REPO_DIR, rel
from common_net import append_manifest, sha256_file

BOUNDARIES_DIR = DB_DIR / "curated" / "boundaries"
ANALYSIS_DIR = DB_DIR / "curated" / "analysis"
DOCS_DIR = DB_DIR / "docs"
DB_SQLITE = DB_DIR / "curated" / "urban_lab_5cities_v4.sqlite"
ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)
DOCS_DIR.mkdir(parents=True, exist_ok=True)

GLOB_RE = re.compile(r"^osm_building_footprints_.*\.geojson$")


def main():
    # 1) ista logika kao server.mjs (server.mjs:146-153): glob + first-wins nad building_uid/alias_uids
    files = sorted(p for p in BOUNDARIES_DIR.iterdir() if GLOB_RE.match(p.name))
    footprint_by_uid = {}
    per_file = {}
    for fp in files:
        data = json.loads(fp.read_text(encoding="utf-8"))
        n_feat = len(data.get("features", []))
        n_alias = 0
        for f in data.get("features", []):
            p = f.get("properties") or {}
            uid = p.get("building_uid")
            if uid and uid not in footprint_by_uid:
                footprint_by_uid[uid] = f.get("geometry")
            for a in p.get("alias_uids") or []:
                n_alias += 1
                if a not in footprint_by_uid:
                    footprint_by_uid[a] = f.get("geometry")
        per_file[fp.name] = {
            "features": n_feat,
            "alias_uidova_ukupno": n_alias,
            "bytes": fp.stat().st_size,
            "sha256": sha256_file(fp),
        }

    # 2) svi xs_buildings_3d uid-ovi iz baze (read-only, kao server.mjs)
    con = sqlite3.connect(f"file:{DB_SQLITE}?mode=ro", uri=True)
    try:
        rows = con.execute(
            "SELECT city_id, building_uid FROM xs_buildings_3d"
        ).fetchall()
    finally:
        con.close()

    by_city = defaultdict(list)
    for city_id, uid in rows:
        by_city[city_id].append(uid)

    gradovi = {}
    ukupno_redova = 0
    ukupno_sa_osnovom = 0
    for city_id in sorted(by_city):
        uids = by_city[city_id]
        missing = [u for u in uids if u not in footprint_by_uid]
        ukupno_redova += len(uids)
        ukupno_sa_osnovom += len(uids) - len(missing)
        gradovi[city_id] = {
            "xs_buildings_3d_redova": len(uids),
            "sa_pravom_osnovom": len(uids) - len(missing),
            "bez_osnove": len(missing),
            "pokrivenost_pct": round(100.0 * (len(uids) - len(missing)) / len(uids), 2) if uids else 100.0,
            "bez_osnove_primeri": missing[:20],
        }

    # 3) obrnuti smer: koliko footprints stvarno pogadja neki xs uid (kontrola da mapa nije puna van-baze uid-ova)
    db_uids = set(uid for _, uid in rows)
    pogodjeni = sum(1 for u in footprint_by_uid if u in db_uids)

    izvestaj = {
        "datum": datetime.now(timezone.utc).date().isoformat(),
        "namena": "dokaz da server.mjs (glob osm_building_footprints_*.geojson + building_uid/alias_uids) ima pravu OSM osnovu za sve xs_buildings_3d redove; zgrada sa osnovom se crta kao poligon, ne bbox kvadar",
        "logika": "ista kao urban_lab_app/server.mjs:146-153 (glob, first-wins, building_uid + alias_uids)",
        "fajlovi": per_file,
        "osnova_ukupno_u_mapi": len(footprint_by_uid),
        "footprints_koji_pogadjaju_xs_uid": pogodjeni,
        "gradovi": gradovi,
        "ukupno": {
            "xs_buildings_3d_redova": ukupno_redova,
            "sa_pravom_osnovom": ukupno_sa_osnovom,
            "bez_osnove": ukupno_redova - ukupno_sa_osnovom,
            "pokrivenost_pct": round(100.0 * ukupno_sa_osnovom / ukupno_redova, 2) if ukupno_redova else 100.0,
        },
    }

    out_json = ANALYSIS_DIR / "osm_footprints_pokrivenost_svih5.json"
    out_json.write_text(json.dumps(izvestaj, ensure_ascii=False, indent=1), encoding="utf-8")
    sha = sha256_file(out_json)

    append_manifest({
        "ok": True,
        "city": "common",
        "layer": "wave5_xs_3d_footprints",
        "source_name": "izvedeno: pokrivenost pravih OSM osnova za svih 5 gradova (79), ista logika kao server.mjs glob+alias join, bez mreze",
        "url": "lokalno: curated/boundaries/osm_building_footprints_*.geojson + urban_lab_5cities_v4.sqlite xs_buildings_3d",
        "http_status": 200,
        "bytes": out_json.stat().st_size,
        "sha256": sha,
        "local_path": rel(out_json),
        "derived_from": [rel(fp) for fp in files] + ["urban_lab_db/curated/urban_lab_5cities_v4.sqlite xs_buildings_3d"],
    })

    # 4) kratki citljivi izvestaj
    u = izvestaj["ukupno"]
    md = [
        "# 09 — Pokrivenost pravih OSM osnova zgrada (svih 5 gradova)",
        "",
        f"Generisano: {izvestaj['datum']} · alat `urban_lab_db/scripts/79_footprints_pokrivenost_svih5.py` (bez mreze)",
        "",
        "server.mjs ucitava sve `curated/boundaries/osm_building_footprints_*.geojson` i kljuceve",
        "`building_uid` + `alias_uids` stavlja u `footprintByUid`; zgrada sa pogodnim uid-om se crta",
        "kao pravi poligon umesto bbox kvadra. Alat 79 ponavlja istu logiku nad fajlovima na disku",
        "i proverava je nad `xs_buildings_3d` u `urban_lab_5cities_v4.sqlite` (read-only).",
        "",
        f"**Ukupno: {u['sa_pravom_osnovom']}/{u['xs_buildings_3d_redova']} redova ({u['pokrivenost_pct']}%) ima pravu OSM osnovu** — mapa ima {izvestaj['osnova_ukupno_u_mapi']} uidova (od toga {izvestaj['footprints_koji_pogadjaju_xs_uid']} pogadja xs_buildings_3d).",
        "",
        "| Grad | xs_buildings_3d redova | sa pravom osnovom | bez osnove | pokrivenost |",
        "|---|---|---|---|---|",
    ]
    for city_id, g in gradovi.items():
        md.append(f"| {city_id} | {g['xs_buildings_3d_redova']} | {g['sa_pravom_osnovom']} | {g['bez_osnove']} | {g['pokrivenost_pct']}% |")
    md += [
        "",
        "| Fajl | features | alias uidova | bajtova |",
        "|---|---|---|---|",
    ]
    for fn, info in per_file.items():
        md.append(f"| {fn} | {info['features']} | {info['alias_uidova_ukupno']} | {info['bytes']} |")
    md += [
        "",
        "Izvor sirovih poligona: Overpass `way[\"building\"] out geom` (alati 63/64 NP+TR, 65 SA+ZG+BG);",
        "Zagreb `bldg:zg3d:*` uid-ovi su prostornim joinom (centroid u poligonu, alati 67/70) zapisani",
        "kao `alias_uids` na feature. Masinski izvestaj: `curated/analysis/osm_footprints_pokrivenost_svih5.json`.",
        "",
    ]
    out_md = DOCS_DIR / "09_FOOTPRINTS_POKRIVENOST.md"
    out_md.write_text("\n".join(md), encoding="utf-8")

    print(json.dumps({
        "ukupno": u,
        "po_gradu": {k: v["pokrivenost_pct"] for k, v in gradovi.items()},
        "fajlova": len(files),
        "izvestaj": rel(out_json),
        "md": rel(out_md),
        "sha256": sha,
    }, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
