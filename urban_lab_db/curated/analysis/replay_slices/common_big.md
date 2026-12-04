# Replay manifest.jsonl — pun

Pokrenuto: 2026-12-04T23:10:38.070620+00:00 · ciljeva provereno: 11/452 · ok (SHA+bytes): 6 · razlikuje se: 0 · greska: 5 · tokova bez fajla preskoceno: 2

- `ok_lokalno` · urban_lab_db/curated/analysis/osm_footprints_szg_bg_summary.json · None sha_ok=True bytes_ok=True · lokalno: urban_lab_db/curated/analysis/osm_footprints_szg_bg_summary.json (blok zagreb_ostak_probe)
- `greska` · urban_lab_db/raw/wave4/mobility_and_permits/rzs_permits_buildings.json · TimeoutError: The read operation timed out · https://opendata.stat.gov.rs/data/WcfJsonRestService.Service1.svc/dataset/050202IND01/1/json
- `greska` · urban_lab_db/raw/wave4/mobility_and_permits/rzs_permits_dwellings.json · TimeoutError: The read operation timed out · https://opendata.stat.gov.rs/data/WcfJsonRestService.Service1.svc/dataset/050204IND01/1/json
- `greska` · urban_lab_db/raw/wave5/osm_and_sensors/osm_building_footprints_np_tr.geojson · HTTPError: HTTP Error 502: Bad Gateway · https://overpass-api.de/api/interpreter POST way["building"](NP,TR);out geom
- `ok_lokalno` · urban_lab_db/raw/wave5/osm_and_sensors/osm_building_footprints_szg_bg.geojson · None sha_ok=True bytes_ok=True · lokalno: curated/boundaries/osm_building_footprints_szg_bg.geojson + urban_lab_5cities_v4.sqlite xs_buildings_3d
- `greska` · urban_lab_db/raw/wave5/serbia_permits/rzs_permits_buildings.csv · TimeoutError: The read operation timed out · https://opendata.stat.gov.rs/data/WcfJsonRestService.Service1.svc/dataset/050202IND01/1/csv
- `greska` · urban_lab_db/raw/wave5/serbia_permits/rzs_permits_dwellings.csv · TimeoutError: The read operation timed out · https://opendata.stat.gov.rs/data/WcfJsonRestService.Service1.svc/dataset/050204IND01/1/csv
