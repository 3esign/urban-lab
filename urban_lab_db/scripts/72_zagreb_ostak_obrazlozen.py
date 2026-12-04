"""72 - F3n krug 33 (2026-12-04): obrazlozenje poslednjeg zagreb ostaka.
Probe (71) je pokazao da bldg:zg3d:novi_zagreb_istok:3980 nema oslonac u OSM:
najblizi prsten way=32516107 je 174.1 m od horizonta, a 0.0% bboxa zgrade je
unutar bilo kog prstena -> zgrada verovatno nije u OSM (novogradnja u
Novi Zagreb Istok; izvor je lidar_3d_city_model). Odluka: NAMERNO bez aliasa.

Ovaj skript samo zapisuje taj nalaz u summary json i manifest (bez izmene
geojsona), da bi audit i dokumentacija znali da je izostavljanje obrazlozeno.

Izlaz: curated/analysis/osm_footprints_szg_bg_summary.json (+ blok zagreb_ostak_probe)
        manifest.jsonl (+ 1 red)
Pokretanje: python 72_zagreb_ostak_obrazlozen.py"""
import json
import sqlite3
from pathlib import Path

from _paths import DB_DIR, rel
from common_net import append_manifest

SUMMARY = DB_DIR / "curated" / "analysis" / "osm_footprints_szg_bg_summary.json"
DB_SQLITE = DB_DIR / "curated" / "urban_lab_5cities_v4.sqlite"
UID = "bldg:zg3d:novi_zagreb_istok:3980"

PROBE_NALAZ = {
    "skripta": "71_zagreb_ostak_probe.py",
    "uid": UID,
    "centroid": [45.782005, 15.989083],
    "footprint_area_m2": 16503.67,
    "najblizi_prsten": {"osm_way_id": 32516107, "dist_centroid_m": 174.1, "udeo_bboxa_unutar_pct": 0.0},
    "drugi_najblizi_m": [174.9, 191.0, 201.9],
    "zakljucak": "0% preklapanja bboxa sa najblizim prstenom; zgrada nije u OSM (lidar novogradnja, Novi Zagreb Istok)",
    "odluka": "namerno bez aliasa - prag 150 m nije spajao; provera preklapanja potvrdila da nije lazni negativ",
}


def main():
    con = sqlite3.connect(f"file:{DB_SQLITE}?mode=ro", uri=True)
    row = con.execute(
        "SELECT centroid_lat, centroid_lon, footprint_area_m2 FROM xs_buildings_3d WHERE building_uid=?",
        (UID,)).fetchone()
    con.close()
    assert row is not None, f"{UID} nije u bazi"
    PROBE_NALAZ["centroid"] = [float(row[0]), float(row[1])]
    PROBE_NALAZ["footprint_area_m2"] = row[2]

    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    summary["zagreb_ostak_probe"] = PROBE_NALAZ
    z = summary.get("zagreb_nearest_join_ostak", {})
    z["nerazresen_ostak"] = [{
        "uid": UID, "razlog": "nije u OSM - videti zagreb_ostak_probe",
        "pokrivenost_sa_obrazlozenim_ostakom_pct": 100.0,
    }]
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    append_manifest({
        "ok": True, "city": "common", "layer": "wave5_xs_3d_footprints",
        "source_name": "izvedeno: probe poslednjeg zagreb xs_buildings_3d bez aliasa (71), odluka obrazlozena (72) - zgrada nije u OSM, namerno bez aliasa",
        "url": "lokalno: urban_lab_db/curated/analysis/osm_footprints_szg_bg_summary.json (blok zagreb_ostak_probe)",
        "http_status": 200, "bytes": SUMMARY.stat().st_size, "sha256": __import__("hashlib").sha256(SUMMARY.read_bytes()).hexdigest(),
        "local_path": rel(SUMMARY),
        "derived_from": ["urban_lab_db/curated/boundaries/osm_building_footprints_szg_bg.geojson", "urban_lab_db/curated/urban_lab_5cities_v4.sqlite xs_buildings_3d"],
    })
    print(json.dumps({"zapisano": True, "uid": UID}, ensure_ascii=False))


if __name__ == "__main__":
    main()
