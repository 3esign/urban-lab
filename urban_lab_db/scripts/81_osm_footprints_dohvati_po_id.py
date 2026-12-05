"""81 - F3n krug 44 (2026-12-05): dohvatanje preostalih xs_buildings_3d way-ova po id-u iz Overpass.

Alat 79 (posle krpe 80) jos uvek vidi 38 redova bez prave osnove: 37 golih `bldg:osm:way_<id>`
(Novi Pazar 29, Travnik 8) kojih nema u sirovim Overpass delovima (stari bbox upiti) i 1 zagreb
`bldg:zg3d:novi_zagreb_istok:3980` (dokazano nije u OSM, alati 71/72). Ovaj alat salje jedan
batch upit `way(id:...);out geom;` za tih 37 id-jeva, pronadjene way-ove (sa geometrijom) dodaje
u np_tr geojson (raw + curated kopija za server.mjs), a nep pronadjene zapisuje kao dokazano
obrisane/odsutne iz OSM. Bez geometrije nema smisla crtati kvadar — ti redovi ostaju bez osnove.

Izlaz:
  raw/wave5/osm_and_sensors/overpass_buildings_dohvat_po_id_krug44.json  - sirovi odgovor (manifest red)
  raw/wave5/osm_and_sensors/osm_building_footprints_np_tr.geojson          - azurirano (manifest red, izvedeno)
  curated/boundaries/osm_building_footprints_np_tr.geojson                - kopija za server.mjs
  curated/analysis/osm_footprints_dohvat_po_id_krug44.json                - izvestaj (manifest red)

Pokretanje: python 81_osm_footprints_dohvati_po_id.py
"""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from _paths import DB_DIR, rel
from common_net import fetch_url, append_manifest, sha256_file

OUT_DIR = DB_DIR / "raw" / "wave5" / "osm_and_sensors"
BOUNDARIES_DIR = DB_DIR / "curated" / "boundaries"
ANALYSIS_DIR = DB_DIR / "curated" / "analysis"
RAW_FP = OUT_DIR / "osm_building_footprints_np_tr.geojson"
CUR_FP = BOUNDARIES_DIR / "osm_building_footprints_np_tr.geojson"
DB_SQLITE = DB_DIR / "curated" / "urban_lab_5cities_v4.sqlite"
for d in (OUT_DIR, BOUNDARIES_DIR, ANALYSIS_DIR):
    d.mkdir(parents=True, exist_ok=True)

OVERPASS_ENDPOINTS = [
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass-api.de/api/interpreter",
]


def missing_bare_uids():
    """Goli way id-ovi iz xs_buildings_3d koji nemaju osnovu u trenutnim footprint fajlovima
    (ista logika kao 79/server.mjs)."""
    import re
    footprint = set()
    for fp in sorted(BOUNDARIES_DIR.iterdir()):
        if not re.match(r"^osm_building_footprints_.*\.geojson$", fp.name):
            continue
        d = json.loads(fp.read_text(encoding="utf-8"))
        for f in d.get("features", []):
            p = f.get("properties") or {}
            if p.get("building_uid"):
                footprint.add(p["building_uid"])
            footprint.update(p.get("alias_uids") or [])
    con = sqlite3.connect(f"file:{DB_SQLITE}?mode=ro", uri=True)
    try:
        rows = con.execute("SELECT city_id, building_uid FROM xs_buildings_3d").fetchall()
    finally:
        con.close()
    out = {}
    for city_id, uid in rows:
        if uid in footprint:
            continue
        parts = uid.split(":")
        if len(parts) == 3 and parts[0] == "bldg" and parts[1] == "osm" and parts[2].startswith("way_"):
            out.setdefault(city_id, []).append(parts[2][4:])
    return out


def main():
    miss = missing_bare_uids()
    all_ids = sorted({w for ids in miss.values() for w in ids})
    print(f"bez osnove (goli way id): {sum(len(v) for v in miss.values())} -> {miss}")

    dest = OUT_DIR / "overpass_buildings_dohvat_po_id_krug44.json"
    q = f'[out:json][timeout:60];way(id:{",".join(all_ids)});out geom;'
    resp = None
    for ep in OVERPASS_ENDPOINTS:
        resp = fetch_url(
            ep,
            dest=dest,
            city="common",
            layer="wave5_xs_3d_footprints",
            source_name=f"overpass_osm_buildings_dohvat_po_id_krug44 ({len(all_ids)} id-jeva)",
            timeout=90,
            data=q.encode("utf-8"),
        )
        if resp.get("ok"):
            break
    data = json.loads(dest.read_text(encoding="utf-8"))
    found = {str(el.get("id")): el for el in data.get("elements", []) if el.get("type") == "way"}
    not_found = [w for w in all_ids if w not in found]

    # dodaj pronadjene way-ove u np_tr geojson (isti format feature-a kao 63/64)
    geo = json.loads(RAW_FP.read_text(encoding="utf-8"))
    postoji = {f.get("properties", {}).get("building_uid") for f in geo.get("features", [])}
    dodato = 0
    for wid, el in found.items():
        uid = f"bldg:osm:way_{wid}"
        if uid in postoji:
            continue
        geom = el.get("geometry") or []
        if len(geom) < 3:
            continue
        ring = [[pt["lon"], pt["lat"]] for pt in geom]
        if ring[0] != ring[-1]:
            ring.append(ring[0])
        tags = el.get("tags") or {}
        props = {"building_uid": uid, "osm_way_id": int(wid), "building": tags.get("building", "yes")}
        if tags.get("name"):
            props["name"] = tags["name"]
        # city-scoped alias ako takav uid postoji u bazi
        for city, ids in miss.items():
            if wid in ids:
                props.setdefault("alias_uids", []).append(f"bldg:osm:{city}:way_{wid}")
        geo.setdefault("features", []).append({"type": "Feature", "properties": props, "geometry": {"type": "Polygon", "coordinates": [ring]}})
        dodato += 1
    RAW_FP.write_text(json.dumps(geo, ensure_ascii=False), encoding="utf-8")
    CUR_FP.write_text(json.dumps(geo, ensure_ascii=False), encoding="utf-8")

    append_manifest({
        "ok": True,
        "city": "common",
        "layer": "wave5_xs_3d_footprints",
        "source_name": "izvedeno: np_tr footprints dopunjeni way-ovima dohvacenim po id-u (81, krug 44), bez bbox kvadra za pronadjene",
        "url": "lokalno: raw/wave5/osm_and_sensors/overpass_buildings_dohvat_po_id_krug44.json -> osm_building_footprints_np_tr.geojson",
        "http_status": 200,
        "bytes": RAW_FP.stat().st_size,
        "sha256": sha256_file(RAW_FP),
        "local_path": rel(RAW_FP),
        "derived_from": [
            "urban_lab_db/raw/wave5/osm_and_sensors/osm_building_footprints_np_tr.geojson (prethodni red, krug 44/80)",
            rel(dest),
        ],
    })

    izvestaj = {
        "datum": datetime.now(timezone.utc).date().isoformat(),
        "upit": f"way(id:{len(all_ids)} id-jeva);out geom; nad {len(OVERPASS_ENDPOINTS)} Overpass zrcala",
        "zatrazeno_id": len(all_ids),
        "pronadjeno_sa_geometrijom": len(found),
        "dodato_featurea": dodato,
        "nema_u_osm_obrisano": not_found,
        "nema_u_osm_broj": len(not_found),
        "po_gradu_zatrazeno": miss,
        "napomena": "way-ovi koji se vise ne vracaju ni po id-u (0 elemenata) su obrisani/uklonuti iz OSM posle GEOFABRIK ekstrakta; za njih nema prave osnove - server.mjs ih i dalje crta kao bbox kvadar. Zagreb bldg:zg3d:novi_zagreb_istok:3980 je vec dokazano bez OSM osnove (71/72).",
    }
    out = ANALYSIS_DIR / "osm_footprints_dohvat_po_id_krug44.json"
    out.write_text(json.dumps(izvestaj, ensure_ascii=False, indent=1), encoding="utf-8")
    append_manifest({
        "ok": True,
        "city": "common",
        "layer": "wave5_xs_3d_footprints",
        "source_name": "izvedeno: izvestaj 81 (dohvat po id-u, krug 44)",
        "url": "lokalno: raw/wave5/osm_and_sensors/overpass_buildings_dohvat_po_id_krug44.json",
        "http_status": 200,
        "bytes": out.stat().st_size,
        "sha256": sha256_file(out),
        "local_path": rel(out),
        "derived_from": [rel(dest), rel(CUR_FP)],
    })
    print(json.dumps({k: izvestaj[k] for k in ("zatrazeno_id", "pronadjeno_sa_geometrijom", "dodato_featurea", "nema_u_osm_broj")}, indent=1))


if __name__ == "__main__":
    main()
