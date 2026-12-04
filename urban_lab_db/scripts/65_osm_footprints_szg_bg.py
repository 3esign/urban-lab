"""65 - F3n krug 30 (2026-12-04): PRAVE OSM osnove zgrada (footprints) za Sarajevo, Zagreb i Beograd.

Isti postupak kao 63/64 (NP+TR): Overpass API `way["building"] out geom` unutar okvira koji
pokrivaju xs_buildings_3d obuhvat grada + margina (mali uzorci u bazi za ova tri grada, pa su
okviri manji nego za NP/TR gde je obuhvacena cela opstina). Zgrade se cuvaju kao pravi poligoni
i joinuju direktno sa xs_buildings_3d.building_uid (bldg:osm:way_<id>).

Izlaz:
  raw/wave5/osm_and_sensors/overpass_buildings_<city>_part<i>.json  - sirovi Overpass odgovor (manifest red, POST telo u manifestu)
  raw/wave5/osm_and_sensors/osm_building_footprints_szg_bg.geojson   - izvedeno: 1 Feature po way-u (manifest red, izvedeno)
  curated/boundaries/osm_building_footprints_szg_bg.geojson          - kopija za server.mjs (loadRawGeoJSON glob)
  curated/analysis/osm_footprints_szg_bg_summary.json                - brojevi po gradu + join sa xs_buildings_3d

Pokretanje: python 65_osm_footprints_szg_bg.py
"""

import json
import sqlite3
import time
from pathlib import Path

from _paths import DB_DIR, REPO_DIR, rel
from common_net import fetch_url, append_manifest, sha256_file

OUT_DIR = DB_DIR / "raw" / "wave5" / "osm_and_sensors"
BOUNDARIES_DIR = DB_DIR / "curated" / "boundaries"
ANALYSIS_DIR = DB_DIR / "curated" / "analysis"
DB_SQLITE = DB_DIR / "curated" / "urban_lab_5cities_v4.sqlite"
for d in (OUT_DIR, BOUNDARIES_DIR, ANALYSIS_DIR):
    d.mkdir(parents=True, exist_ok=True)

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://lz4.overpass-api.de/api/interpreter",
    "https://z.overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",   # vec koriscen u projektu (osm_economic_pois sarajevo, ok)
    "https://overpass.private.coffee/api/interpreter",
]
# Okviri (W, S, E, N) = xs_buildings_3d obuhvat po gradu + margina 0.015 stepeni;
# grid (nx, ny) = na koliko delova se okvir deli (Zagreb gust centar -> 3x3).
CITIES = {
    "sarajevo": {"box": (18.363, 43.830, 18.451, 43.879), "grid": (2, 2)},
    "zagreb":   {"box": (15.939, 45.718, 16.041, 45.830), "grid": (3, 3)},
    "beograd":  {"box": (20.405, 44.793, 20.484, 44.839), "grid": (2, 2)},
}


def _uid_prefix_iz_baze():
    """xs_buildings_3d koristi razlicit format building_uid po gradu (beograd/sarajevo:
    bldg:osm:<grad>:way_<id>; novi_pazar/travnik: bldg:osm:way_<id>; zagreb: bldg:zgNd:<kvart>:<id>
    - nije osm way). Za grad sa city-scoped osm formatom vraca se taj prefiks, ostali zadrzavaju
    podrazumevani bldg:osm:way_."""
    out = {}
    if not DB_SQLITE.exists():
        return out
    con = sqlite3.connect(f"file:{DB_SQLITE}?mode=ro", uri=True)
    try:
        rows = con.execute("SELECT DISTINCT city_id, building_uid FROM xs_buildings_3d").fetchall()
    finally:
        con.close()
    for cid, uid in rows:
        if isinstance(uid, str) and uid.startswith(f"bldg:osm:{cid}:way_"):
            out[cid] = f"bldg:osm:{cid}:way_"
    return out


UID_PREFIX = _uid_prefix_iz_baze()


def subdivide(box, nx, ny):
    w, s, e, n = box
    for iy in range(ny):
        for ix in range(nx):
            sw = w + (e - w) * ix / nx
            se = w + (e - w) * (ix + 1) / nx
            ss = s + (n - s) * iy / ny
            sn = s + (n - s) * (iy + 1) / ny
            yield (sw, ss, se, sn)


def load_cached(path: Path):
    """Vec preuzet deo (skripta se moze ponovo pokrenuti posle prekida): preskace se ponovno preuzimanje."""
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError, OSError):
        return None
    return data if isinstance(data, dict) and isinstance(data.get("elements"), list) else None


def fetch_part(city, idx, sb):
    """Jedan pod-okvir; kesirani deo se ucitava sa diska, inace endpointi po redu dok jedan ne uspe."""
    sw, ss, se, sn = sb
    q = f'[out:json][timeout:120];way["building"]({ss:.6f},{sw:.6f},{sn:.6f},{se:.6f});out geom;'
    dest = OUT_DIR / f"overpass_buildings_{city}_part{idx}.json"
    cached = load_cached(dest)
    if cached is not None:
        print(f"  {city} deo {idx}: kesirano, {len(cached['elements'])} elemenata", flush=True)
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
            retries=2,
            log_url=f"{ep} POST data={q}",
        )
        if rec.get("ok"):
            try:
                return json.loads(rec["_bytes"].decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                print(f"  {city} deo {idx}: {ep} vratio 200 ali ne-JSON, preskace se", flush=True)
                continue
        print(f"  {city} deo {idx}: {ep} neuspeh ({rec.get('error')})", flush=True)
        time.sleep(2.0)
    raise RuntimeError(f"{city} deo {idx}: ni jedan Overpass endpoint nije uspeo")


def way_to_feature(el, city):
    if el.get("type") != "way" or not el.get("geometry"):
        return None
    ring = [[round(pt["lon"], 7), round(pt["lat"], 7)] for pt in el["geometry"]]
    if len(ring) < 4:
        return None
    if ring[0] != ring[-1]:
        ring.append(ring[0])
    tags = el.get("tags", {})
    return {
        "type": "Feature",
        "geometry": {"type": "Polygon", "coordinates": [ring]},
        "properties": {
            "building_uid": UID_PREFIX.get(city, "bldg:osm:way_") + str(el["id"]),
            "osm_way_id": el["id"],
            "city_id": city,
            "building": tags.get("building", ""),
            "name": tags.get("name"),
        },
    }


def join_stats(uids_by_city, alias_by_city):
    """Koliko redova xs_buildings_3d po gradu ima poklapanje sa preuzetim footprint-ima:
    direktno po building_uid, ili po alias_uid-ima (prostorni join za gradove bez osm uid-a)."""
    out = {}
    if not DB_SQLITE.exists():
        return out
    con = sqlite3.connect(f"file:{DB_SQLITE}?mode=ro", uri=True)
    try:
        rows = con.execute("SELECT city_id, building_uid FROM xs_buildings_3d").fetchall()
    finally:
        con.close()
    db_by_city = {}
    for cid, uid in rows:
        db_by_city.setdefault(cid, set()).add(uid)
    for city, uids in uids_by_city.items():
        total = len(db_by_city.get(city, ()))
        matched = len(db_by_city.get(city, set()) & uids) + len(db_by_city.get(city, set()) & set(alias_by_city.get(city, {})))
        out[city] = {"xs_buildings_3d_redova": total, "sa_pravom_osnovom": matched,
                     "pokrivenost_pct": round(100.0 * matched / total, 1) if total else None}
    return out


def prostorni_join(city, feats):
    """Za grad ciji xs_buildings_3d uid nije osm way (zagreb: bldg:zgNd:<kvart>:<id>):
    za svaku zgradu iz baze nadji footprint koji sadrzi njen centroid (point-in-polygon
    sa grid indeksom) i vrati {zg3d_uid: osm_way_id}. Ti uid-ovi idu kao alias_uids na feature,
    pa server.mjs moze da ih join-uje i po njima."""
    if not DB_SQLITE.exists():
        return {}
    con = sqlite3.connect(f"file:{DB_SQLITE}?mode=ro", uri=True)
    try:
        rows = con.execute(
            "SELECT building_uid, centroid_lat, centroid_lon FROM xs_buildings_3d WHERE city_id=?",
            (city,)).fetchall()
    finally:
        con.close()
    if any(isinstance(r[0], str) and r[0].startswith("bldg:osm:") for r in rows):
        return {}
    CELL = 0.004
    grid = {}
    for f in feats:
        ring = f["geometry"]["coordinates"][0]
        xs = [p[0] for p in ring]
        ys = [p[1] for p in ring]
        for gx in range(int(min(xs) / CELL), int(max(xs) / CELL) + 1):
            for gy in range(int(min(ys) / CELL), int(max(ys) / CELL) + 1):
                grid.setdefault((gx, gy), []).append(f)

    def sadrzi(ring, x, y):
        inside = False
        j = len(ring) - 1
        for i in range(len(ring)):
            xi, yi = ring[i]
            xj, yj = ring[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                inside = not inside
            j = i
        return inside

    out = {}
    for uid, lat, lon in rows:
        if lat is None or lon is None:
            continue
        for f in grid.get((int(lon / CELL), int(lat / CELL)), []):
            if sadrzi(f["geometry"]["coordinates"][0], lon, lat):
                out[uid] = f["properties"]["osm_way_id"]
                break
    return out


def main():
    all_feats = []
    part_files = []
    uids_by_city = {}
    alias_by_city = {}
    summary = {
        "datum": "2026-12-04",
        "izvor": OVERPASS_ENDPOINTS,
        "napomena": "building_uid = bldg:osm:[<grad>:]way_<id> prema formatu xs_buildings_3d po gradu (sarajevo/beograd imaju city-scoped uid); zagreb xs_buildings_3d nema osm uid pa se radi prostorni join (centroid u poligonu) i uid-ovi idu kao alias_uids; okviri = xs obuhvat + margina 0.015",
        "gradovi": {},
    }
    for city, cfg in CITIES.items():
        box, (nx, ny) = cfg["box"], cfg["grid"]
        subs = list(subdivide(box, nx, ny))
        feats = []
        for i, sb in enumerate(subs, 1):
            resp = fetch_part(city, i, sb)
            part_files.append(OUT_DIR / f"overpass_buildings_{city}_part{i}.json")
            n = 0
            for el in resp.get("elements", []):
                f = way_to_feature(el, city)
                if f:
                    feats.append(f)
                    n += 1
            print(f"  {city} deo {i}/{len(subs)}: {n} way-ova sa geometrijom (ukupno {len(feats)})", flush=True)
            time.sleep(1.0)
        uids_by_city[city] = {f["properties"]["building_uid"] for f in feats}
        alias = prostorni_join(city, feats)
        if alias:
            by_way = {f["properties"]["osm_way_id"]: f for f in feats}
            n_alias = 0
            for zg_uid, way_id in alias.items():
                f = by_way.get(way_id)
                if f:
                    f["properties"].setdefault("alias_uids", []).append(zg_uid)
                    n_alias += 1
            alias_by_city[city] = alias
            summary["gradovi"][city] = {"way_ova_sa_geometrijom": len(feats), "okvir": box, "grid": [nx, ny],
                                        "prostorni_join_aliasa": n_alias}
            print(f"  {city}: prostorni join {n_alias}/{len(alias)} zg3d uid-ova", flush=True)
        else:
            summary["gradovi"][city] = {"way_ova_sa_geometrijom": len(feats), "okvir": box, "grid": [nx, ny]}
        all_feats.extend(feats)
        print(f"{city}: {len(feats)} footprints", flush=True)

    summary["join_sa_xs_buildings_3d"] = join_stats(uids_by_city, alias_by_city)
    summary["ukupno_footprints"] = len(all_feats)

    fc = {"type": "FeatureCollection", "name": "osm_building_footprints_szg_bg", "features": all_feats}
    raw_path = OUT_DIR / "osm_building_footprints_szg_bg.geojson"
    payload = json.dumps(fc, ensure_ascii=False, separators=(",", ":"))
    raw_path.write_text(payload, encoding="utf-8")
    (BOUNDARIES_DIR / "osm_building_footprints_szg_bg.geojson").write_text(payload, encoding="utf-8")
    append_manifest({
        "ok": True, "city": "common", "layer": "wave5_xs_3d_footprints",
        "source_name": "izvedeno: Overpass out geom -> prave osnove zgrada SZG+BG (bez bbox), join po building_uid",
        "url": 'https://overpass-api.de/api/interpreter POST way["building"](SA,ZG,BG);out geom',
        "http_status": 200, "bytes": raw_path.stat().st_size, "sha256": sha256_file(raw_path),
        "local_path": rel(raw_path),
        "derived_from": [rel(p) for p in sorted(set(part_files))],
    })
    (ANALYSIS_DIR / "osm_footprints_szg_bg_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("UKUPNO footprints:", len(all_feats), "->", rel(raw_path))
    print("join:", json.dumps(summary["join_sa_xs_buildings_3d"], ensure_ascii=False))


if __name__ == "__main__":
    main()
