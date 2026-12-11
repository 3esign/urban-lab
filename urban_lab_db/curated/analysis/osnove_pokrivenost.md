# Osnove zgrada — pokrivenost za 5 gradova (2026-12-11)

Logika ista kao `server.mjs` (glob `osm_building_footprints_*.geojson`, `building_uid` + `alias_uids`, first-wins). Baza v4 read-only. Ukupno: **32351/32385** zgrada ima pravu osnovu (**99.9%**), 34 ostaje kvadar.

| grad | zgrada (xs_buildings_3d) | sa pravom osnovom | kvadar | pokrivenost | sa visinom | izvor |
|---|---|---|---|---|---|---|
| beograd | 1824 | 1824 | 0 | 100.0% | 1824 | osm_building_footprints_szg_bg.geojson |
| zagreb | 6496 | 6495 | 1 | 100.0% | 6496 | osm_building_footprints_szg_bg.geojson |
| sarajevo | 930 | 930 | 0 | 100.0% | 930 | osm_building_footprints_szg_bg.geojson |
| novi_pazar | 17200 | 17174 | 26 | 99.8% | 17200 | osm_building_footprints_np_tr.geojson |
| travnik | 5935 | 5928 | 7 | 99.9% | 5935 | osm_building_footprints_np_tr.geojson |

Footprint fajlovi: `osm_building_footprints_np_tr.geojson` (23885 poligona, 54 aliasa); `osm_building_footprints_szg_bg.geojson` (82748 poligona, 6495 aliasa)
