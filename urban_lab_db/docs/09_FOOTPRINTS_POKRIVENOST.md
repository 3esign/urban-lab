# 09 — Pokrivenost pravih OSM osnova zgrada (svih 5 gradova)

Generisano: 2026-12-05 · alat `urban_lab_db/scripts/79_footprints_pokrivenost_svih5.py` (bez mreze)

server.mjs ucitava sve `curated/boundaries/osm_building_footprints_*.geojson` i kljuceve
`building_uid` + `alias_uids` stavlja u `footprintByUid`; zgrada sa pogodnim uid-om se crta
kao pravi poligon umesto bbox kvadra. Alat 79 ponavlja istu logiku nad fajlovima na disku
i proverava je nad `xs_buildings_3d` u `urban_lab_5cities_v4.sqlite` (read-only).

**Ukupno: 32351/32385 redova (99.9%) ima pravu OSM osnovu** — mapa ima 112356 uidova (od toga 32351 pogadja xs_buildings_3d).

| Grad | xs_buildings_3d redova | sa pravom osnovom | bez osnove | pokrivenost |
|---|---|---|---|---|
| beograd | 1824 | 1824 | 0 | 100.0% |
| novi_pazar | 17200 | 17174 | 26 | 99.85% |
| sarajevo | 930 | 930 | 0 | 100.0% |
| travnik | 5935 | 5928 | 7 | 99.88% |
| zagreb | 6496 | 6495 | 1 | 99.98% |

| Fajl | features | alias uidova | bajtova |
|---|---|---|---|
| osm_building_footprints_np_tr.geojson | 23885 | 54 | 8801467 |
| osm_building_footprints_szg_bg.geojson | 82748 | 6495 | 30017050 |

Izvor sirovih poligona: Overpass `way["building"] out geom` (alati 63/64 NP+TR, 65 SA+ZG+BG);
Zagreb `bldg:zg3d:*` uid-ovi su prostornim joinom (centroid u poligonu, alati 67/70) zapisani
kao `alias_uids` na feature. Masinski izvestaj: `curated/analysis/osm_footprints_pokrivenost_svih5.json`.
