"""88 - K59 (svezi krug 35, 2026-12-05): analiza otvorenog pitanja 1 iz literatura/10
(teze 3 i 8 — "dozivljena gustina" i gradijent gustine, Bertaudova hipoteza) pomocu
GHSL R2023A GHS_POP_E2025 (30ss, EPSG:4326), preuzetog skriptom 87.

Izvor podataka (sve lokalno, samo citanje; jedini novi manifest red je izvedeni red za ovu analizu):
  - raw/common/ghsl/GHS_POP_E2025_GLOBE_R2023A_4326_30ss_V1_0_R5_C{20,21}.zip (tifovi unutar zip-a,
    citaju se preko zipfile u .scratch; rasterska mreza: lat 39.0996-49.0996, lon 9.992-29.992, rez 1/120 deg)
  - curated/boundaries/{beograd_17_opstina,zagreb_17_cetvrti,sarajevo_9_opcina_ks,novi_pazar_grad,
    travnik_opcina}.geojson (administrativne granice gradova, city_id u properties)
  - curated/urban_lab_5cities_v4.sqlite tabela cities (cbd_lat, cbd_lon, population — popis, za validaciju)

Metod:
  - mozaik dva tikla (C20 + C21, ista lat razina) -> jedna mreza 2400x1200;
  - po gradu: maska celija ciji centar je unutar granice (rasterio.features.geometry_mask);
  - rastojanje centra svake celije do CBD (haversina), pojasevi 1 km (0-1, 1-2, ...) do 25 km;
  - po pojasevima: populacija (zbir GHSL), broj celija, povrsina (zavisi od latitude), gustina = pop/povrsina;
  - agregacija u prstenove projekta (0-1, 1-3, 3-6, 6-15, 15+ km) kao u osm_5cities_centrality_v2.csv;
  - "dozivljena gustina" (experienced density): populacija unutar r km / povrsina NASELJENIH celija
    (pop>0) unutar r km, za r = 1, 5, 10 km — standardna mera "gustine koju gradjanin dozivljava";
  - gradijent gustine: log-linearni fit ln(gustina) = a + b * sredina_pojasa (po pojasevima sa pop>0)
    i na nivou celija (pop>0), b u 1/km; negativan b = monocentricki opadajuci gradijent (Bertaud);
  - validacija: GHSL E2025 ukupna populacija u granici vs popis (cities.population).

Izlaz (izvedeno):
  curated/analysis/ghsl_gustina_gradijenti.csv   - po pojasevima i prstenovima, svi gradovi
  curated/analysis/ghsl_gustina_gradijenti.json  - metrike, fitovi, validacija, zakljucci po gradu
  curated/analysis/ghsl_gustina_gradijenti.md    - citljivi nalaz
  + izvedeni red u manifest.jsonl (layer ghsl_gustina_gradijenti, derived_from)

Pokretanje: python 88_ghsl_gustina_gradijenti.py   (iz scripts/; zahteva rasterio+numpy)
"""

import csv
import json
import math
import sqlite3
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import rasterio
from rasterio.features import geometry_mask

from _paths import DB_DIR, SCRATCH_DIR, rel
from common_net import append_manifest

CURATED = Path(str(DB_DIR)) / "curated"
ANALYSIS = CURATED / "analysis"
BOUNDARIES = CURATED / "boundaries"
GHSL_RAW = Path(str(DB_DIR)) / "raw" / "common" / "ghsl"
DB_PATH = CURATED / "urban_lab_5cities_v4.sqlite"
SCRATCH = Path(str(SCRATCH_DIR)) / "ghsl"

TILES = [
    GHSL_RAW / "GHS_POP_E2025_GLOBE_R2023A_4326_30ss_V1_0_R5_C20.zip",
    GHSL_RAW / "GHS_POP_E2025_GLOBE_R2023A_4326_30ss_V1_0_R5_C21.zip",
]

CITY_FILES = {
    "beograd": "beograd_17_opstina.geojson",
    "zagreb": "zagreb_17_cetvrti.geojson",
    "sarajevo": "sarajevo_9_opcina_ks.geojson",
    "novi_pazar": "novi_pazar_grad.geojson",
    "travnik": "travnik_opcina.geojson",
}

RING_EDGES = [(0, 1, "0-1 km (CBD)"), (1, 3, "1-3 km (Inner)"), (3, 6, "3-6 km (Urban)"),
              (6, 15, "6-15 km (Suburban)"), (15, 999, "15+ km (Hinterland L)")]
BAND_KM = 1.0
BAND_MAX_KM = 25.0
EXPERIENCED_R = [1.0, 5.0, 10.0]

EARTH_R_KM = 6371.0088


def haversine_km(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(np.radians, (lon1, lat1, lon2, lat2))
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    return 2 * EARTH_R_KM * np.arcsin(np.sqrt(a))


def ranks(xs):
    n = len(xs)
    order = sorted(range(n), key=lambda i: xs[i])
    r = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            r[order[k]] = avg
        i = j + 1
    return r


def spearman(xs, ys):
    rx, ry = ranks(xs), ranks(ys)
    n = len(xs)
    mx, my = sum(rx) / n, sum(ry) / n
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    vx = sum((a - mx) ** 2 for a in rx)
    vy = sum((b - my) ** 2 for b in ry)
    return cov / math.sqrt(vx * vy) if vx > 0 and vy > 0 else None


def linfit(x, y):
    """OLS y = a + b*x; vraca (a, b, r2, n)."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    n = len(x)
    if n < 3:
        return None
    xm, ym = x.mean(), y.mean()
    sxx = ((x - xm) ** 2).sum()
    if sxx == 0:
        return None
    b = ((x - xm) * (y - ym)).sum() / sxx
    a = ym - b * xm
    ss_res = ((y - (a + b * x)) ** 2).sum()
    ss_tot = ((y - ym) ** 2).sum()
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else None
    return (a, b, r2, n)


def load_mosaic():
    """Cita tif iz oba zip-a, spaja u jedan niz (C20 levo, C21 desno); vraca (arr, transform)."""
    SCRATCH.mkdir(parents=True, exist_ok=True)
    arrays, transforms = [], []
    for zpath in TILES:
        with zipfile.ZipFile(zpath) as z:
            tif_name = next(n for n in z.namelist() if n.endswith(".tif"))
            dest = SCRATCH / Path(tif_name).name
            if not dest.exists() or dest.stat().st_size != z.getinfo(tif_name).file_size:
                dest.write_bytes(z.read(tif_name))
        with rasterio.open(dest) as ds:
            arrays.append(ds.read(1))
            transforms.append(ds.transform)
    t0, t1 = transforms
    assert abs(t0.b - t1.b) < 1e-9 and abs(t0.e - t1.e) < 1e-9, "tiklovi nisu poravnati po istoku"
    assert arrays[0].shape[0] == arrays[1].shape[0], "tiklovi nemaju isti broj redova"
    arr = np.hstack([arrays[0], arrays[1]])
    from rasterio.transform import Affine
    combined = Affine(t0.a, t0.b, t0.c, t0.d, t0.e, t0.f)
    return arr, combined


def cell_centers(transform, shape):
    rows, cols = shape
    res_x, res_y = transform.a, -transform.e
    lons = transform.c + (np.arange(cols) + 0.5) * res_x
    lats = transform.f + (np.arange(rows) + 0.5) * (-res_y)
    return lons, lats, res_x, res_y


def main():
    arr, transform = load_mosaic()
    lons, lats, res_x, res_y = cell_centers(transform, arr.shape)
    lon_grid = np.tile(lons, (arr.shape[0], 1))
    lat_grid = np.tile(lats[:, None], (1, arr.shape[1]))
    # povrsina celije zavisi od latitude
    lat_km = 110.574 * res_y
    cell_area_km2 = (111.320 * np.cos(np.radians(lat_grid)) * res_x) * lat_km

    con = sqlite3.connect(str(DB_PATH))
    cities = {r[0]: r for r in con.execute(
        "SELECT city_id, name, cbd_lat, cbd_lon, population, population_year, population_scope, area_km2 "
        "FROM cities")}
    con.close()

    csv_rows = []
    per_city = {}

    for city_id, fname in CITY_FILES.items():
        name, cbd_lat, cbd_lon, census_pop, census_year, census_scope, admin_area = cities[city_id][1:]
        gj = json.load(open(BOUNDARIES / fname, encoding="utf-8-sig"))
        geoms = [f["geometry"] for f in gj["features"]]
        inside = geometry_mask(geoms, out_shape=arr.shape, transform=transform, invert=True)
        pop = np.where(inside, arr, 0.0)
        pop = np.where(pop < 0, 0.0, pop)
        dist = haversine_km(lon_grid, lat_grid, cbd_lon, cbd_lat)

        total_pop = float(pop.sum())
        total_area = float(cell_area_km2[inside].sum())

        # pojasevi 1 km
        bands = []
        for b0 in np.arange(0.0, BAND_MAX_KM, BAND_KM):
            b1 = b0 + BAND_KM
            m = inside & (dist >= b0) & (dist < b1)
            if not m.any():
                continue
            p = float(pop[m].sum())
            cells = int(m.sum())
            area = float(cell_area_km2[m].sum())
            bands.append({"band": f"{int(b0)}-{int(b1)} km", "mid_km": round(b0 + BAND_KM / 2, 2),
                          "pop": p, "cells": cells, "area_km2": area,
                          "density": p / area if area > 0 else None})
        # prstenovi projekta
        rings = []
        for r0, r1, rname in RING_EDGES:
            m = inside & (dist >= r0) & (dist < r1)
            if not m.any():
                continue
            p = float(pop[m].sum())
            area = float(cell_area_km2[m].sum())
            rings.append({"ring": rname, "pop": p, "area_km2": area,
                          "density": p / area if area > 0 else None})
        # dozivljena gustina: pop unutar r / povrsina naseljenih celija unutar r
        experienced = {}
        inhabited = inside & (pop > 0)
        for r in EXPERIENCED_R:
            m = inside & (dist <= r)
            p = float(pop[m].sum())
            a_inh = float(cell_area_km2[m & inhabited].sum())
            experienced[f"r{int(r)}km"] = {
                "pop": p,
                "naseljeno_km2": a_inh,
                "dozivljena_gustina": p / a_inh if a_inh > 0 else None,
            }
        # fitovi
        bm = [(b["mid_km"], b["density"]) for b in bands if b["pop"] > 0 and b["density"]]
        fit_bands = linfit([x for x, _ in bm], [math.log(y) for _, y in bm]) if len(bm) >= 3 else None
        mc = inside & (pop > 0)
        dens_cell = pop[mc] / cell_area_km2[mc]
        fit_cells = linfit(dist[mc], np.log(dens_cell)) if int(mc.sum()) >= 3 else None

        for b in bands:
            csv_rows.append({"city_id": city_id, "tip": "pojas", "oznaka": b["band"],
                             "sredina_km": b["mid_km"], "pop": round(b["pop"], 1),
                             "celija": b["cells"], "povrsina_km2": round(b["area_km2"], 3),
                             "gustina_st_km2": round(b["density"], 1) if b["density"] else None})
        for r in rings:
            csv_rows.append({"city_id": city_id, "tip": "prsten", "oznaka": r["ring"],
                             "sredina_km": None, "pop": round(r["pop"], 1), "celija": None,
                             "povrsina_km2": round(r["area_km2"], 3),
                             "gustina_st_km2": round(r["density"], 1) if r["density"] else None})

        per_city[city_id] = {
            "grad": name, "cbd": [cbd_lat, cbd_lon],
            "ghsl_pop_e2025_granica": round(total_pop, 0),
            "popis_pop": census_pop, "popis_godina": census_year,
            "odnos_ghsl_prema_popisu": round(total_pop / census_pop, 3) if census_pop else None,
            "admin_povrsina_km2": admin_area,
            "ghsl_povrsina_granice_km2": round(total_area, 1),
            "gustina_admin_km2": round(total_pop / total_area, 1),
            "dozivljena_gustina": experienced,
            "fit_pojas_ln_gustina": None if not fit_bands else {
                "a": round(fit_bands[0], 3), "b_1_na_km": round(fit_bands[1], 4),
                "r2": round(fit_bands[2], 4) if fit_bands[2] is not None else None, "n_pojasa": fit_bands[3]},
            "fit_celija_ln_gustina": None if not fit_cells else {
                "a": round(fit_cells[0], 3), "b_1_na_km": round(fit_cells[1], 4),
                "r2": round(fit_cells[2], 4) if fit_cells[2] is not None else None, "n_celija": fit_cells[3]},
            "prstenovi": rings, "pojasevi_broj": len(bands),
        }

    # medjugradske usporedbe
    pops = [cities[c][4] for c in CITY_FILES]
    d10 = [per_city[c]["dozivljena_gustina"]["r10km"]["dozivljena_gustina"] for c in CITY_FILES]
    d5 = [per_city[c]["dozivljena_gustina"]["r5km"]["dozivljena_gustina"] for c in CITY_FILES]
    slopes = [per_city[c]["fit_pojas_ln_gustina"]["b_1_na_km"] if per_city[c]["fit_pojas_ln_gustina"] else None
              for c in CITY_FILES]
    cross = {
        "spearman_pop_vs_dozivljena_gustina_r10km": round(spearman(pops, d10), 3) if spearman(pops, d10) else None,
        "spearman_pop_vs_dozivljena_gustina_r5km": round(spearman(pops, d5), 3) if spearman(pops, d5) else None,
        "svi_gradijenti_negativni": all(s is not None and s < 0 for s in slopes),
        "redosled_gradova_po_gradijentu_b": {
            c: (round(per_city[c]["fit_pojas_ln_gustina"]["b_1_na_km"], 4)
                if per_city[c]["fit_pojas_ln_gustina"] else None) for c in CITY_FILES},
    }

    zakljucci = []
    for c in CITY_FILES:
        pc = per_city[c]
        fb = pc["fit_pojas_ln_gustina"]
        d = pc["dozivljena_gustina"]
        zakljucci.append(
            f"{pc['grad']}: GHSL E2025 u granici {pc['ghsl_pop_e2025_granica']:.0f} stan "
            f"(popis {pc['popis_pop']} iz {pc['popis_godina']}, odnos {pc['odnos_ghsl_prema_popisu']}); "
            f"gradijent ln(gustina) b = {fb['b_1_na_km'] if fb else None} 1/km (R2={fb['r2'] if fb else None}); "
            f"dozivljena gustina r1/r5/r10 km = "
            f"{d['r1km']['dozivljena_gustina']:.0f}/{d['r5km']['dozivljena_gustina']:.0f}/"
            f"{d['r10km']['dozivljena_gustina']:.0f} st/km2"
        )

    out = {
        "izvor": "GHSL R2023A GHS_POP_E2025_GLOBE_R2023A_4326_30ss V1-0 (JRC, CC BY 4.0), tiklovi R5_C20/R5_C21, "
                 "preuzeti skriptom 87 (raw/common/ghsl/, manifest layer ghsl_pop_e2025_30ss)",
        "rezolucija": "30 ark-sec (~0.65-0.92 km), EPSG:4326, float64, epoha 2025",
        "granice": "curated/boundaries/*_opstina/cetvrti/grad geojson (administrativne)",
        "cbd_izvor": "tabela cities (cbd_lat, cbd_lon) u urban_lab_5cities_v4.sqlite",
        "metod": "mozaik tiklova -> maska granice -> pojasevi 1 km od CBD (haversina) -> gustina po pojasevima/prstenovima; "
                 "dozivljena gustina = pop unutar r km / povrsina naseljenih celija (pop>0) unutar r km; "
                 "log-linearni fit ln(gustina)~udaljenost (po pojasevima i po celijama)",
        "po_gradu": per_city,
        "medjugradski": cross,
        "zakljucci": zakljucci,
        "ogranicenja": [
            "GHSL populacija je nocna (stambena) raspodela na izgradjeno zemljiste, ne popisno prebivaliste; "
            "odnos prema popisu je samo indikativan (granice: grad/kanton/opcina razlicitog obuhvata).",
            "Granice gradova su administrativne (ne fizicke); prsten 15+ km za male gradove (NP, TR) obuhvata i ruralno okruzenje.",
            "Monocentricki fit pretpostavlja jedan CBD; policentricnost (Bertaudovo upozorenje, teza 8) se vidi po "
            "prstenima, ne po pravoj.",
            "Rezolucija 30ss (~0.6-0.9 km) — gradijent u centru (0-1 km) je aproksimacija jednom celijom.",
        ],
        "kreiran": datetime.now(timezone.utc).isoformat(),
    }

    ANALYSIS.mkdir(parents=True, exist_ok=True)
    csv_path = ANALYSIS / "ghsl_gustina_gradijenti.csv"
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["city_id", "tip", "oznaka", "sredina_km", "pop", "celija",
                                          "povrsina_km2", "gustina_st_km2"])
        w.writeheader()
        w.writerows(csv_rows)
    json_path = ANALYSIS / "ghsl_gustina_gradijenti.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    md_path = ANALYSIS / "ghsl_gustina_gradijenti.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# GHSL R2023A E2025 — gradijenti gustine za 5 gradova (K59, krug 35)\n\n")
        f.write(f"Izvor: {out['izvor']}\n\nMetod: {out['metod']}\n\n## Rezultati po gradu\n\n")
        for z in zakljucci:
            f.write(f"- {z}\n")
        f.write("\n## Medjugradski\n\n")
        f.write(f"- Spearman pop(popis) x dozivljena gustina r10km: **{cross['spearman_pop_vs_dozivljena_gustina_r10km']}**; "
                f"r5km: **{cross['spearman_pop_vs_dozivljena_gustina_r5km']}**\n")
        f.write(f"- Svi gradijenti negativni (monocentricki opadajuci): **{cross['svi_gradijenti_negativni']}**\n")
        f.write("- Gradijent b (1/km) po gradu: " +
                ", ".join(f"{c}={v}" for c, v in cross["redosled_gradova_po_gradijentu_b"].items()) + "\n\n")
        f.write("## Ograničenja\n\n")
        for o in out["ogranicenja"]:
            f.write(f"- {o}\n")
        f.write(f"\n*Celija: {len(csv_rows)} redova u CSV. Kreiran: {out['kreiran'][:19]}Z*\n")

    # izvedeni red u manifestu (kao kod alata 83)
    append_manifest({
        "ok": True, "city": "common", "layer": "ghsl_gustina_gradijenti",
        "source_name": "izvedeno: alat 88 — gradijenti gustine GHSL R2023A E2025 (30ss) za 5 gradova, "
                       "prstenovi od CBD; teza 3/8 fajla 10 (dozivljena gustina, Bertaud)",
        "url": "lokalno: scripts/88_ghsl_gustina_gradijenti.py",
        "http_status": 200,
        "bytes": json_path.stat().st_size,
        "sha256": __import__("hashlib").sha256(json_path.read_bytes()).hexdigest(),
        "local_path": rel(json_path),
        "derived_from": [rel(TILES[0]), rel(TILES[1])] + [rel(BOUNDARIES / f) for f in CITY_FILES.values()]
                        + [rel(DB_PATH)],
    })

    print(json.dumps({"per_city": {c: {"pop": per_city[c]["ghsl_pop_e2025_granica"],
                                       "b": per_city[c]["fit_pojas_ln_gustina"]["b_1_na_km"] if per_city[c]["fit_pojas_ln_gustina"] else None,
                                       "r10": per_city[c]["dozivljena_gustina"]["r10km"]["dozivljena_gustina"]}
                              for c in CITY_FILES},
                      "cross": cross}, ensure_ascii=False, indent=1))
    print("izlaz:", csv_path.name, json_path.name, md_path.name)


if __name__ == "__main__":
    main()
