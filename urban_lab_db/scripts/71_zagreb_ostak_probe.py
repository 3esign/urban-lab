"""71 - F3n krug 33 (2026-12-04): probe poslednjeg zagreb ostaka.
Jedina zgrada bez aliasa posle kruga 32: bldg:zg3d:novi_zagreb_istok:3980.
Cilj: odluciti da li je najblizi OSM prsten zaista njen oslonac (uprkos ~175 m
centroid-rastojanja) ili ne - meri se i preklapanje bboxa zgrade sa poligonom.

Izlaz: samo stdout (probe), bez upisa u geojson/manifest.
Pokretanje: python 71_zagreb_ostak_probe.py"""
import json
import math
import sqlite3
from pathlib import Path

from _paths import DB_DIR

GEOJSON = DB_DIR / "curated" / "boundaries" / "osm_building_footprints_szg_bg.geojson"
DB_SQLITE = DB_DIR / "curated" / "urban_lab_5cities_v4.sqlite"
CITY = "zagreb"
UID = "bldg:zg3d:novi_zagreb_istok:3980"

LAT0 = 45.774
LON0 = 15.990
M_LAT = 111320.0
M_LON = 111320.0 * math.cos(math.radians(LAT0))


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


def point_in_ring(x, y, ring):
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def main():
    con = sqlite3.connect(f"file:{DB_SQLITE}?mode=ro", uri=True)
    row = con.execute(
        "SELECT centroid_lat, centroid_lon, min_lon, max_lon, min_lat, max_lat, footprint_area_m2, building_use, height_m "
        "FROM xs_buildings_3d WHERE building_uid=?", (UID,)).fetchone()
    con.close()
    clat, clon, minlon, maxlon, minlat, maxlat, area, use, h = row
    clat, clon = float(clat), float(clon)
    minlon, maxlon, minlat, maxlat = float(minlon), float(maxlon), float(minlat), float(maxlat)
    print(f"uid={UID} centroid=({clat},{clon}) bbox=lon[{minlon},{maxlon}] lat[{minlat},{maxlat}] area={area} use={use} h={h}")

    bc = ((minlat + maxlat) / 2, (minlon + maxlon) / 2)
    print(f"bbox centar=({bc[0]:.6f},{bc[1]:.6f})")

    fc = json.loads(GEOJSON.read_text(encoding="utf-8"))
    feats = [f for f in fc["features"] if f.get("properties", {}).get("city_id") == CITY]

    px, py = to_m(clon, clat)
    bpx, bpy = to_m(bc[1], bc[0])

    scored = []
    for f in feats:
        ring = f["geometry"]["coordinates"][0]
        ring_m = [to_m(p[0], p[1]) for p in ring]
        d = ring_dist(px, py, ring_m)
        db = ring_dist(bpx, bpy, ring_m)
        bx0, bx1 = to_m(minlon, minlat)[0], to_m(maxlon, maxlat)[0]
        by0, by1 = to_m(minlon, minlat)[1], to_m(maxlon, maxlat)[1]
        inside = 0
        total = 0
        N = 12
        for i in range(N + 1):
            for j in range(N + 1):
                x = bx0 + (bx1 - bx0) * i / N
                y = by0 + (by1 - by0) * j / N
                total += 1
                if point_in_ring(x, y, ring_m):
                    inside += 1
        frac = inside / total if total else 0
        scored.append((d, db, frac, f["properties"].get("osm_way_id"), f["properties"].get("area_m2"), len(ring)))

    scored.sort()
    print("\ntop 8 najblizih prstenova (dist_centroid_m, dist_bboxcentar_m, udeo_bboxa_unutar, way_id, area_m2, br_tacaka):")
    for s in scored[:8]:
        print(f"  d={s[0]:8.1f}  db={s[1]:8.1f}  inside={s[2]*100:5.1f}%  way={s[3]}  area={s[4]}  n={s[5]}")

    best = scored[0]
    if best[2] >= 0.5 or best[0] <= 60:
        print(f"\nVERDIKT: PRSTEN way={best[3]} je oslonac (preklapanje {best[2]*100:.1f}% bboxa ili dist {best[0]:.1f} m) -> bezbedno aliasovati")
    elif best[2] >= 0.1:
        print(f"\nVERDIKT: delimicno preklapanje ({best[2]*100:.1f}%) sa way={best[3]} na {best[0]:.1f} m -> rucna provera preporucena")
    else:
        print(f"\nVERDIKT: ni najblizi prsten (way={best[3]}, {best[0]:.1f} m) ne preklapa bbox (0%) -> zgrada verovatno NIJE u OSM; ostaviti bez aliasa")


if __name__ == "__main__":
    main()
