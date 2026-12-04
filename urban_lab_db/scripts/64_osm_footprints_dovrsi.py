"""64 - F3n krug 29 (2026-12-04): dovrsavanje 63 — prave OSM osnove zgrada (footprints) NP + Travnik.

63 je prekinuta pri preuzimanju (kraj kruga): na disku su validni delovi
novi_pazar part1-4 i travnik part1-2 (SHA se poklapa sa poslednjim manifest redom).
Ova skripta:
  1. za svaki deo (4 podoblasti x 2 grada) proverava keširani fajl — ako je validan JSON
     sa 'elements', preskače preuzimanje; inače preuzima preko Overpass endpointa (fallback
     po redu, isti dest -> audit zatvara prethodni neuspeli red);
  2. gradi 1 Feature po way-u (pravi poligon, bez bbox kvadra) i cuva:
       raw/wave5/osm_and_sensors/osm_building_footprints_np_tr.geojson   (izvedeno, manifest red)
       curated/boundaries/osm_building_footprints_np_tr.geojson          (kopija za server.mjs)
       curated/analysis/osm_footprints_np_tr_summary.json                (brojevi po gradu + poklapanje sa DB)

Pokretanje: python 64_osm_footprints_dovrsi.py
"""

import json
import time
from pathlib import Path

from _paths import DB_DIR, rel
from common_net import fetch_url, append_manifest, sha256_file

OUT_DIR = DB_DIR / "raw" / "wave5" / "osm_and_sensors"
BOUNDARIES_DIR = DB_DIR / "curated" / "boundaries"
ANALYSIS_DIR = DB_DIR / "curated" / "analysis"
for d in (OUT_DIR, BOUNDARIES_DIR, ANALYSIS_DIR):
    d.mkdir(parents=True, exist_ok=True)

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]
# Isti okviri kao 63 / 33b: (W, S, E, N)
CITIES = {
    "novi_pazar": (20.460, 43.105, 20.560, 43.175),
    "travnik": (17.610, 44.205, 17.710, 44.245),
}


def load_cached(path: Path):
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError, OSError):
        return None
    if not isinstance(data, dict) or not isinstance(data.get("elements"), list):
        return None
    return data


def fetch_part(city, box, idx, sub):
    sw, ss, se, sn = sub
    q = f'[out:json][timeout:120];way["building"]({ss:.6f},{sw:.6f},{sn:.6f},{se:.6f});out geom;'
    dest = OUT_DIR / f"overpass_buildings_{city}_part{idx}.json"
    cached = load_cached(dest)
    if cached is not None:
        print(f"  {city} deo {idx}/4: kesirano, {len(cached['elements'])} way-ova", flush=True)
        return cached
    for ep in OVERPASS_ENDPOINTS:
        rec = fetch_url(
            ep,
            dest=dest,
            city=city,
            layer="wave5_xs_3d_footprints",
            source_name=f"overpass_osm_buildings_geom_{city}_part{idx}",
            timeout=280,
            data=q.encode("utf-8"),
            retries=1,
            log_url=f"{ep} POST data={q}",
        )
        if rec.get("ok"):
            data = load_cached(dest)
            if data is not None:
                print(f"  {city} deo {idx}/4: {len(data['elements'])} way-ova preko {ep}", flush=True)
                return data
            print(f"  {city} deo {idx}/4: {ep} vratio 200 ali ne-JSON, preskace se", flush=True)
            continue
        print(f"  {city} deo {idx}/4: {ep} neuspeh ({rec.get('error')})", flush=True)
        time.sleep(2.0)
    raise RuntimeError(f"{city} deo {idx}: ni jedan Overpass endpoint nije uspeo (nema kesiranog fajla)")


def main():
    all_feats = []
    summary = {
        "datum": "2026-12-04",
        "izvor": "Overpass API way[\"building\"] out geom (pravi poligoni umesto bbox kvadra)",
        "endpointi": OVERPASS_ENDPOINTS,
        "napomena": "building_uid = bldg:osm:way_<id> — isti format kao xs_buildings_3d.building_uid, direktan join",
        "gradovi": {},
    }
    part_files = []
    for city, box in CITIES.items():
        w, s, e, n = box
        mw, ms = (w + e) / 2, (s + n) / 2
        sub = [(w, s, mw, ms), (mw, s, e, ms), (w, ms, mw, n), (mw, ms, e, n)]
        feats = []
        for i, sb in enumerate(sub, 1):
            data = fetch_part(city, box, i, sb)
            part_files.append(OUT_DIR / f"overpass_buildings_{city}_part{i}.json")
            for el in data.get("elements", []):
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
            time.sleep(1.0)
        summary["gradovi"][city] = {"way_ova_sa_geometrijom": len(feats), "okvir": box}
        all_feats.extend(feats)
        print(f"{city}: {len(feats)} footprints", flush=True)

    fc = {"type": "FeatureCollection", "name": "osm_building_footprints_np_tr", "features": all_feats}
    raw_path = OUT_DIR / "osm_building_footprints_np_tr.geojson"
    payload = json.dumps(fc, ensure_ascii=False, separators=(",", ":"))
    raw_path.write_text(payload, encoding="utf-8")
    (BOUNDARIES_DIR / "osm_building_footprints_np_tr.geojson").write_text(payload, encoding="utf-8")
    append_manifest({
        "ok": True, "city": "common", "layer": "wave5_xs_3d_footprints",
        "source_name": "izvedeno: Overpass out geom -> prave osnove zgrada NP+TR (bez bbox), join po building_uid",
        "url": 'https://overpass-api.de/api/interpreter POST way["building"](NP,TR);out geom',
        "http_status": 200, "bytes": raw_path.stat().st_size, "sha256": sha256_file(raw_path),
        "local_path": rel(raw_path),
        "derived_from": [rel(p) for p in sorted(set(part_files))],
    })
    summary["ukupno_footprints"] = len(all_feats)
    (ANALYSIS_DIR / "osm_footprints_np_tr_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("UKUPNO footprints:", len(all_feats), "->", rel(raw_path))


if __name__ == "__main__":
    main()
