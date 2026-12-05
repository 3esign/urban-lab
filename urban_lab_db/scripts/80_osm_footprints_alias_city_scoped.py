"""80 - F3n krug 44 (2026-12-05): city-scoped alias_uids za np_tr footprints (bez mreze).

Nalaz alata 79: 85 od 86 xs_buildings_3d redova bez prave osnove su city-scoped varijante
(`bldg:osm:novi_pazar:way_<id>`, `bldg:osm:travnik:way_<id>`), a odgovarajuci goli
`bldg:osm:way_<id>` vec postoji u osm_building_footprints_np_tr.geojson. Ovaj alat za svaki
takav DB uid dodaje city-scoped alias na odgovarajuci feature (isti postupak kao 67/70 za
zagreb `bldg:zg3d:*` alias_uids).

Preostali 1 red (zagreb `bldg:zg3d:novi_zagreb_istok:3980`) je dokazano bez OSM osnove
(alati 71/72, krug 32) i namerno ostaje bez aliasa.

Izlaz (novi izvedeni red, derived_from prethodnog; kopija u curated/boundaries za server.mjs):
  raw/wave5/osm_and_sensors/osm_building_footprints_np_tr.geojson
  curated/boundaries/osm_building_footprints_np_tr.geojson
  curated/analysis/osm_footprints_alias_city_scoped_krug44.json

Pokretanje: python 80_osm_footprints_alias_city_scoped.py
"""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from _paths import DB_DIR, rel
from common_net import append_manifest, sha256_file

RAW_FP = DB_DIR / "raw" / "wave5" / "osm_and_sensors" / "osm_building_footprints_np_tr.geojson"
CUR_FP = DB_DIR / "curated" / "boundaries" / "osm_building_footprints_np_tr.geojson"
ANALYSIS_DIR = DB_DIR / "curated" / "analysis"
DB_SQLITE = DB_DIR / "curated" / "urban_lab_5cities_v4.sqlite"
ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)


def main():
    # 1) city-scoped uid-ovi iz baze: bldg:osm:<city>:way_<id> -> goli bldg:osm:way_<id>
    con = sqlite3.connect(f"file:{DB_SQLITE}?mode=ro", uri=True)
    try:
        rows = con.execute(
            "SELECT DISTINCT building_uid FROM xs_buildings_3d "
            "WHERE building_uid LIKE 'bldg:osm:%:way_%'"
        ).fetchall()
    finally:
        con.close()
    scoped = {}  # way_id -> [(city, scoped_uid), ...]
    for (uid,) in rows:
        parts = uid.split(":")
        if len(parts) != 4 or parts[0] != "bldg" or parts[1] != "osm":
            continue
        city, way = parts[2], parts[3]
        bare = f"bldg:osm:{way}"
        scoped.setdefault(way, []).append((city, uid, bare))

    # 2) patched geojson: za feature ciji je building_uid goli way, dodaj sve city-scoped alias-e iz baze
    data = json.loads(RAW_FP.read_text(encoding="utf-8"))
    dodato = 0
    per_city = {}
    for f in data.get("features", []):
        p = f.setdefault("properties", {})
        uid = p.get("building_uid") or ""
        parts = uid.split(":")
        if len(parts) != 3 or parts[0] != "bldg" or parts[1] != "osm":
            continue
        way = parts[2]
        if way not in scoped:
            continue
        aliases = p.setdefault("alias_uids", [])
        postoji = set(aliases)
        for city, scoped_uid, _bare in scoped[way]:
            if scoped_uid not in postoji:
                aliases.append(scoped_uid)
                postoji.add(scoped_uid)
                dodato += 1
                per_city[city] = per_city.get(city, 0) + 1

    RAW_FP.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    CUR_FP.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    sha = sha256_file(CUR_FP)

    append_manifest({
        "ok": True,
        "city": "common",
        "layer": "wave5_xs_3d_footprints",
        "source_name": "izvedeno: city-scoped alias_uids (bldg:osm:<grad>:way_<id>) za np_tr footprints prema xs_buildings_3d (80), bez mreze",
        "url": "lokalno: raw/wave5/osm_and_sensors/osm_building_footprints_np_tr.geojson + urban_lab_5cities_v4.sqlite xs_buildings_3d",
        "http_status": 200,
        "bytes": RAW_FP.stat().st_size,
        "sha256": sha256_file(RAW_FP),
        "local_path": rel(RAW_FP),
        "derived_from": [
            "urban_lab_db/raw/wave5/osm_and_sensors/osm_building_footprints_np_tr.geojson (prethodni red, krug 29/64)",
            "urban_lab_db/curated/urban_lab_5cities_v4.sqlite xs_buildings_3d",
        ],
    })

    izvestaj = {
        "datum": datetime.now(timezone.utc).date().isoformat(),
        "nalaz_79": "85 od 86 redova bez osnove bili su city-scoped varijante ciji goli bldg:osm:way_<id> vec postoji u np_tr geojson",
        "dodato_alias_uids": dodato,
        "po_gradu": per_city,
        "namere_no_bez_osnove": {
            "zagreb": "bldg:zg3d:novi_zagreb_istok:3980 - dokazano nije u OSM (alati 71/72, krug 32), namerno bez aliasa",
        },
        "curated_kopija_sha256": sha,
    }
    out = ANALYSIS_DIR / "osm_footprints_alias_city_scoped_krug44.json"
    out.write_text(json.dumps(izvestaj, ensure_ascii=False, indent=1), encoding="utf-8")
    append_manifest({
        "ok": True,
        "city": "common",
        "layer": "wave5_xs_3d_footprints",
        "source_name": "izvedeno: izvestaj 80 (alias city-scoped, krug 44), bez mreze",
        "url": "lokalno: curated/boundaries/osm_building_footprints_np_tr.geojson + urban_lab_5cities_v4.sqlite xs_buildings_3d",
        "http_status": 200,
        "bytes": out.stat().st_size,
        "sha256": sha256_file(out),
        "local_path": rel(out),
        "derived_from": [rel(CUR_FP), "urban_lab_db/curated/urban_lab_5cities_v4.sqlite xs_buildings_3d"],
    })

    print(json.dumps(izvestaj, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
