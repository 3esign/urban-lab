"""63 - F3n krug 29 (2026-12-04): PRAVE OSM osnove zgrada (footprints) za Novi Pazar i Travnik.

Problem: xs_buildings_3d cuva samo bbox (min/max lon/lat), pa server.mjs svaku zgradu crta kao
kvadar (bboxToPolygon). Ovde se iz Overpass API (out geom) preuzimaju pravi poligoni way-ova
sa tagom building unutar istih okvira kao 33b (GEOFABRIK bldg_boxes), i cuvaju kao GeoJSON.

Izlaz:
  raw/wave5/osm_and_sensors/overpass_buildings_<city>_geom.json   - sirovi Overpass odgovor (manifest red, POST telo u manifestu)
  raw/wave5/osm_and_sensors/osm_building_footprints_np_tr.geojson  - izvedeno: 1 Feature po way-u (manifest red, izvedeno)
  curated/boundaries/osm_building_footprints_np_tr.geojson         - kopija za server.mjs (loadRawGeoJSON)
  curated/analysis/osm_footprints_np_tr_summary.json               - brojevi po gradu

Pokretanje: python 63_osm_footprints_np_tr.py
"""

import json
import time
from pathlib import Path

from _paths import DB_DIR, REPO_DIR, rel
from common_net import fetch_url, append_manifest, sha256_file

OUT_DIR = DB_DIR / "raw" / "wave5" / "osm_and_sensors"
BOUNDARIES_DIR = DB_DIR / "curated" / "boundaries"
ANALYSIS_DIR = DB_DIR / "curated" / "analysis"
for d in (OUT_DIR, BOUNDARIES_DIR, ANALYSIS_DIR):
    d.mkdir(parents=True, exist_ok=True)

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",   # vec koriscen u projektu (osm_economic_pois sarajevo, ok)
    "https://overpass.private.coffee/api/interpreter",
]
# Isti okviri kao 33b_wave5_geofabrik_np_tr_3d_and_transit.py (bldg_boxes): (W, S, E, N)
CITIES = {
    "novi_pazar": (20.460, 43.105, 20.560, 43.175),
    "travnik": (17.610, 44.205, 17.710, 44.245),
}


def query_city(city, box):
    """Okvir se deli na 2x2 podoblasti da Overpass ne padne na timeout/502; endpointi se menjaju po redu
    dok jedan ne uspe (isti dest -> audit zatvara prethodni neuspeli red kao 'kasnije uspelo')."""
    w, s, e, n = box
    mw, ms = (w + e) / 2, (s + n) / 2
    sub = [(w, s, mw, ms), (mw, s, e, ms), (w, ms, mw, n), (mw, ms, e, n)]
    elements = []
    for i, (sw, ss, se, sn) in enumerate(sub, 1):
        q = f'[out:json][timeout:120];way["building"]({ss:.6f},{sw:.6f},{sn:.6f},{se:.6f});out geom;'
        dest = OUT_DIR / f"overpass_buildings_{city}_part{i}.json"
        resp = None
        for ep in OVERPASS_ENDPOINTS:
            rec = fetch_url(
                ep,
                dest=dest,
                city=city,
                layer="wave5_xs_3d_footprints",
                source_name=f"overpass_osm_buildings_geom_{city}_part{i}",
                timeout=280,
                data=q.encode("utf-8"),
                retries=1,
                log_url=f"{ep} POST data={q}",
            )
            if rec.get("ok"):
                try:
                    resp = json.loads(rec["_bytes"].decode("utf-8"))
                except (json.JSONDecodeError, UnicodeDecodeError):
                    print(f"  {city} deo {i}/4: {ep} vratio 200 ali ne-JSON ({rec.get('content_type')}), preskace se", flush=True)
                    resp = None
                    continue
                print(f"  {city} deo {i}/4: {len(resp.get('elements', []))} way-ova preko {ep} (ukupno {len(elements) + len(resp.get('elements', []))})", flush=True)
                break
            print(f"  {city} deo {i}/4: {ep} neuspeh ({rec.get('error')})", flush=True)
            time.sleep(2.0)
        if resp is None:
            raise RuntimeError(f"{city} deo {i}: ni jedan Overpass endpoint nije uspeo")
        elements.extend(resp.get("elements", []))
        time.sleep(1.0)
    return elements


def main():
    all_feats = []
    summary = {"datum": "2026-12-04", "izvor": OVERPASS_ENDPOINTS, "napomena": "pravi OSM poligoni (out geom) umesto bbox kvadra", "gradovi": {}}
    for city, box in CITIES.items():
        elements = query_city(city, box)
        feats = []
        for el in elements:
            if el.get("type") != "way" or not el.get("geometry"):
                continue
            ring = [[round(pt["lon"], 7), round(pt["lat"], 7)] for pt in el["geometry"]]
            if len(ring) < 4:
                continue
            if ring[0] != ring[-1]:
                ring.append(ring[0])
            tags = el.get("tags", {})
            feats.append({
                "type": "Feature",
                "geometry": {"type": "Polygon", "coordinates": [ring]},
                "properties": {
                    "building_uid": f"bldg:osm:way_{el['id']}",
                    "osm_way_id": el["id"],
                    "city_id": city,
                    "building": tags.get("building", ""),
                    "name": tags.get("name"),
                },
            })
        summary["gradovi"][city] = {"way_ova_sa_geometrijom": len(feats), "okvir": box}
        all_feats.extend(feats)
        print(f"{city}: {len(feats)} footprints", flush=True)

    fc = {"type": "FeatureCollection", "name": "osm_building_footprints_np_tr", "features": all_feats}
    raw_path = OUT_DIR / "osm_building_footprints_np_tr.geojson"
    raw_path.write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (BOUNDARIES_DIR / "osm_building_footprints_np_tr.geojson").write_text(
        json.dumps(fc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    append_manifest({
        "ok": True, "city": "common", "layer": "wave5_xs_3d_footprints",
        "source_name": "izvedeno: Overpass out geom -> osnove zgrada (bez bbox)",
        "url": "https://overpass-api.de/api/interpreter POST way[\"building\"](NP,TR);out geom",
        "http_status": 200, "bytes": raw_path.stat().st_size, "sha256": sha256_file(raw_path),
        "local_path": rel(raw_path), "derived_from": [rel(p) for p in sorted(OUT_DIR.glob("overpass_buildings_*_part*.json"))],
    })
    (ANALYSIS_DIR / "osm_footprints_np_tr_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("UKUPNO footprints:", len(all_feats), "->", rel(raw_path))


if __name__ == "__main__":
    main()
