"""67 - F3n krug 31 (2026-12-04): Zagreb xs_buildings_3d - nearest-footprint join za preostalih 728 zgrada.
Krug 30 (65) je spajao zagreb zgrade prostorno samo dok je centroid unutar OSM poligona (5768/6496 = 88.8%).
Ostatak (centroid van footprinta: pomerena geometrija, dvorsća, novi objekti) spaja se ovde po
NAJBLIZEM footprint-u (rastojanje centroid -> prsten poligona, u metrima) unutar praga.
Lokalno - bez mreze: cita postojeci geojson i v4 sqlite.

Izlaz (isti fajlovi koje 65 pisuje, novi SHA -> novi red u manifestu):
  raw/wave5/osm_and_sensors/osm_building_footprints_szg_bg.geojson
  curated/boundaries/osm_building_footprints_szg_bg.geojson   (alias_uids dopunjeni)
  curated/analysis/osm_footprints_szg_bg_summary.json          (blok zagreb_nearest_join + nova pokrivenost)

Pokretanje: python 67_zagreb_nearest_alias.py [--prag 60]"""
import json
import math
import sqlite3
import sys
from pathlib import Path

from _paths import DB_DIR, rel
from common_net import append_manifest, sha256_file

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

GEOJSON = DB_DIR / "curated" / "boundaries" / "osm_building_footprints_szg_bg.geojson"
RAW_GEOJSON = DB_DIR / "raw" / "wave5" / "osm_and_sensors" / "osm_building_footprints_szg_bg.geojson"
SUMMARY = DB_DIR / "curated" / "analysis" / "osm_footprints_szg_bg_summary.json"
DB_SQLITE = DB_DIR / "curated" / "urban_lab_5cities_v4.sqlite"
CITY = "zagreb"

PRAG_M = 60.0
if "--prag" in sys.argv:
    PRAG_M = float(sys.argv[sys.argv.index("--prag") + 1])

LAT0 = 45.774
LON0 = 15.990
M_LAT = 111320.0
M_LON = 111320.0 * math.cos(math.radians(LAT0))
CELL = 0.005  # ~550 m, gruba mreza za kandidate


def to_m(lon, lat):
    return ((lon - LON0) * M_LON, (lat - LAT0) * M_LAT)


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    if L2 == 0:
        return math.hypot(px - ax, py - ay)
    t = ((px - ax) * dx + (py - ay) * dy) / L2
    t = 0.0 if t < 0 else (1.0 if t > 1 else t)
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def ring_dist(px, py, ring_m):
    best = 1e18
    j = len(ring_m) - 1
    for i in range(len(ring_m)):
        ax, ay = ring_m[j]
        bx, by = ring_m[i]
        d = seg_dist(px, py, ax, ay, bx, by)
        if d < best:
            best = d
        j = i
    return best


def inside(ring_m, px, py):
    ins = False
    j = len(ring_m) - 1
    for i in range(len(ring_m)):
        xi, yi = ring_m[i]
        xj, yj = ring_m[j]
        if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi) + xi:
            ins = not ins
        j = i
    return ins


def main():
    fc = json.loads(GEOJSON.read_text(encoding="utf-8"))
    feats = [f for f in fc["features"] if f.get("properties", {}).get("city_id") == CITY]
    print(f"zagreb footprints u geojsonu: {len(feats)}", flush=True)

    # vec postojeci alias-i (centroid-in-polygon iz kruga 30)
    aliased = set()
    for f in feats:
        aliased.update(f["properties"].get("alias_uids") or [])

    con = sqlite3.connect(f"file:{DB_SQLITE}?mode=ro", uri=True)
    try:
        rows = con.execute(
            "SELECT building_uid, centroid_lat, centroid_lon FROM xs_buildings_3d WHERE city_id=?",
            (CITY,)).fetchall()
    finally:
        con.close()
    print(f"xs_buildings_3d {CITY}: {len(rows)} redova, vec aliasovano: {len(aliased)}", flush=True)

    # grid kandidata: prsten u metrima + bbox, po celiji
    grid = {}
    prepared = []
    for f in feats:
        ring = f["geometry"]["coordinates"][0]
        ring_m = [to_m(p[0], p[1]) for p in ring]
        xs = [p[0] for p in ring_m]
        ys = [p[1] for p in ring_m]
        prep = {"f": f, "ring": ring_m, "minx": min(xs), "maxx": max(xs), "miny": min(ys), "maxy": max(ys)}
        prepared.append(prep)
        for gx in range(int(prep["minx"] // (CELL * M_LON)), int(prep["maxx"] // (CELL * M_LON)) + 1):
            for gy in range(int(prep["miny"] // (CELL * M_LAT)), int(prep["maxy"] // (CELL * M_LAT)) + 1):
                grid.setdefault((gx, gy), []).append(prep)
    print(f"grid spreman: {len(grid)} celija", flush=True)

    hist = {}
    new_alias = {}
    for uid, lat, lon in rows:
        if lat is None or lon is None or uid in aliased:
            continue
        px, py = to_m(lon, lat)
        gx0, gy0 = int(px // (CELL * M_LON)), int(py // (CELL * M_LAT))
        best = None
        best_d = 1e18
        # pretraga prstenova celija dok se ne pokrije PRAG_M + margina bbox-a
        for R in (1, 2, 3):
            for gx in range(gx0 - R, gx0 + R + 1):
                for gy in range(gy0 - R, gy0 + R + 1):
                    for p in grid.get((gx, gy), ()):
                        if p["maxx"] < px - PRAG_M - 200 or p["minx"] > px + PRAG_M + 200:
                            continue
                        if p["maxy"] < py - PRAG_M - 200 or p["miny"] > py + PRAG_M + 200:
                            continue
                        d = ring_dist(px, py, p["ring"])
                        if d < best_d:
                            best_d = d
                            best = p
            if best is not None and best_d <= PRAG_M:
                break
            if R == 3:
                break
        if best is None:
            hist[">360"] = hist.get(">360", 0) + 1
            continue
        b = 10 * (int(best_d) // 10)
        hist[f"{b}-{b+10}"] = hist.get(f"{b}-{b+10}", 0) + 1
        if best_d <= PRAG_M:
            new_alias[uid] = (best["f"]["properties"]["osm_way_id"], round(best_d, 1))
        elif best_d <= 120:
            hist[f"odbačeno>{int(best_d)}m"] = hist.get(f"odbačeno>{int(best_d)}m", 0) + 1

    print(f"novih aliasa (prag {PRAG_M} m): {len(new_alias)}", flush=True)
    print("histogram rastojanja:", json.dumps(hist, sort_keys=True), flush=True)

    by_way = {p["f"]["properties"]["osm_way_id"]: p["f"] for p in prepared}
    n_added = 0
    for uid, (way_id, dist) in new_alias.items():
        f = by_way.get(way_id)
        if f is None:
            continue
        f["properties"].setdefault("alias_uids", []).append(uid)
        n_added += 1

    payload = json.dumps(fc, ensure_ascii=False, separators=(",", ":"))
    RAW_GEOJSON.write_text(payload, encoding="utf-8")
    GEOJSON.write_text(payload, encoding="utf-8")
    append_manifest({
        "ok": True, "city": "common", "layer": "wave5_xs_3d_footprints",
        "source_name": "izvedeno: nearest-footprint alias join za preostale zagreb xs_buildings_3d (67, prag 60 m), bez mreze",
        "url": "lokalno: curated/boundaries/osm_building_footprints_szg_bg.geojson + urban_lab_5cities_v4.sqlite xs_buildings_3d",
        "http_status": 200, "bytes": RAW_GEOJSON.stat().st_size, "sha256": sha256_file(RAW_GEOJSON),
        "local_path": rel(RAW_GEOJSON),
        "derived_from": ["urban_lab_db/raw/wave5/osm_and_sensors/osm_building_footprints_szg_bg.geojson (prethodni red)"],
    })

    total = len(rows)
    matched = len(aliased) + n_added
    summary = json.loads(SUMMARY.read_text(encoding="utf-8")) if SUMMARY.exists() else {}
    summary["zagreb_nearest_join"] = {
        "skripta": "67_zagreb_nearest_alias.py", "prag_m": PRAG_M,
        "prethodno_centroid_u_poligonu": len(aliased), "dodato_najblizi": n_added,
        "ukupno_sa_pravom_osnovom": matched, "xs_buildings_3d_redova": total,
        "pokrivenost_pct": round(100.0 * matched / total, 1) if total else None,
        "histogram_rastojanja_m": hist,
    }
    js = summary.get("join_sa_xs_buildings_3d", {})
    if CITY in js:
        js[CITY]["sa_pravom_osnovom"] = matched
        js[CITY]["pokrivenost_pct"] = round(100.0 * matched / total, 1) if total else None
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps({"dodato": n_added, "ukupno": matched, "od": total,
                      "pokrivenost_pct": round(100.0 * matched / total, 1)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
