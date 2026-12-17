# Skripte — indeks (generisano)

Generiše `36_build_inventory.py`. Skripte ostaju u jednom folderu: uvoze `common_net.py` iz istog foldera i većina ima apsolutnu putanju do `urban_lab_db`.
Vrsta je izvedena iz imena fajla. Slovo iza broja (b, c, d…) znači popravku ili nastavak istog koraka; koja varijanta je dala konačan fajl nije ovde utvrđeno.

## Talas 1 — osnovne baze 5 gradova → baza v1

| Skripta | Vrsta |
|---|---|
| `01_collect_serbia_apr_docs.py` | sakupljanje |
| `01b_collect_serbia_apr_and_rzs_gis.py` | sakupljanje |
| `01c_collect_apr_fixed.py` | sakupljanje |
| `02_collect_zagreb_hr.py` | sakupljanje |
| `02b_collect_zagreb_od_3d.py` | sakupljanje |
| `03_collect_bih_sarajevo_travnik.py` | sakupljanje |
| `03b_collect_bih_budgets.py` | sakupljanje |
| `04_collect_osm_comparative_gis.py` | sakupljanje |
| `04b_collect_osm_remaining.py` | sakupljanje |
| `04c_collect_osm_fast.py` | sakupljanje |
| `04d_collect_osm_alt.py` | sakupljanje |
| `05_build_urban_lab_db.py` | gradnja baze |
| `06_verify_and_analyze_db.py` | analiza |

## Talas 2 — makro (XL), zaleđe (L), lanci snabdevanja (S) → baza v2

| Skripta | Vrsta |
|---|---|
| `07_collect_wave2_macro_eurostat_wb.py` | sakupljanje |
| `07a_inspect_existing_sources.py` | sonda |
| `07b_fix_eurostat_and_zdk.py` | sakupljanje |
| `07c_check_geofabrik_zdk_wb.py` | sonda |
| `07d_fetch_zdk_and_parse_all_wave2.py` | obrada |
| `07e_fetch_raska_nuts3_and_zdk_sbk_extract.py` | obrada |
| `08_collect_wave2_hinterland_l.py` | sakupljanje |
| `09_collect_wave2_osm_supply_chain.py` | sakupljanje |
| `09b_geofabrik_range_osm_extract.py` | obrada |
| `10_extract_wave2_pdfs.py` | obrada |
| `10b_read_fzs_tables.py` | sonda |
| `10c_inspect_wave2_tables.py` | sonda |
| `10d_read_raska_and_ks.py` | sonda |
| `11_build_urban_lab_db_v2.py` | gradnja baze |

## Talas 3 — APR Srbija, Popis poljoprivrede 2023, poreske zone, landuse → baza v3

| Skripta | Vrsta |
|---|---|
| `12_inspect_wave3_prereqs.py` | sonda |
| `13_collect_wave3_apr_srb_supply_chain.py` | sakupljanje |
| `13b_fix_apr_hinterland_exact_codes.py` | sakupljanje |
| `14_collect_wave3_rzs_agri2023_and_bg_naselja.py` | sakupljanje |
| `14b_inspect_agri2023_and_pancevo_code.py` | sonda |
| `14c_inspect_agri2023_cols.py` | sonda |
| `14d_parse_rzs_agri2023_full.py` | obrada |
| `15a_parse_tax_decisions.py` | obrada |
| `15b_digitize_tax_zones_bg_np.py` | obrada |
| `16_collect_wave3_geofabrik_landuse_stream.py` | sakupljanje |
| `17_build_urban_lab_db_v3.py` | gradnja baze |

## Analitička studija nad v3

| Skripta | Vrsta |
|---|---|
| `18_inspect_v3_for_study.py` | sonda |
| `19_run_v3_analytics.py` | analiza |
| `20_deep_extract_and_charts.py` | analiza |

## Talas 4 — nauka, nabavke, vesti, senzori, izbori, 3D zgrade → baza v4.1

| Skripta | Vrsta |
|---|---|
| `21_wave4_science_openalex.py` | sakupljanje |
| `21a_probe_wave4_endpoints.py` | sonda |
| `21b_parse_probes.py` | sonda |
| `21c_inspect_ejn_cik_dip.py` | sonda |
| `21d_wave4_science_works_fix.py` | sakupljanje |
| `21e_wave4_science_about_deep.py` | sakupljanje |
| `22_wave4_procurement_bih_ejn.py` | sakupljanje |
| `23_wave4_news_gdelt_local_rss.py` | sakupljanje |
| `23b_gdelt_sarajevo_travnik_retry.py` | sakupljanje |
| `24_wave4_sensors_air_weather_wb.py` | sakupljanje |
| `24b_wave4_gtfs_and_rzs_permits.py` | sakupljanje |
| `25_wave4_elections_all_5cities.py` | sakupljanje |
| `25a_discover_elections_gtfs_permits.py` | sonda |
| `25b_probe_elections_exact_apis.py` | sonda |
| `25c_inspect_elections_formats.py` | sonda |
| `25d_parse_rik_dip_and_fetch_cik.py` | obrada |
| `25e_finalize_elections_5cities.py` | sakupljanje |
| `25f_fetch_cik_2024_sarajevo_travnik.py` | sakupljanje |
| `25g_fetch_cik_2024_full_bih.py` | sakupljanje |
| `25h_cik_exact_probe.py` | sonda |
| `25i_collect_cik_2024_final.py` | sakupljanje |
| `26_wave4_xs_3d_buildings_5cities.py` | sakupljanje |
| `26b_wave4_xs_3d_fast.py` | sakupljanje |
| `26c_add_beograd_3d_osm.py` | sakupljanje |
| `26d_patch_np_tr_3d.py` | sakupljanje |
| `27a_bootstrap_v4_gazetteer.py` | gradnja baze |
| `27b_load_wave4_into_v4_db.py` | gradnja baze |
| `28_wave4_deep_analytics.py` | analiza |

## Talas 5 — TED, CORDIS, Ookla, tranzit → baza v4.2

| Skripta | Vrsta |
|---|---|
| `29_audit_v4_gaps.py` | sonda |
| `30_probe_wave5_apis.py` | sonda |
| `30b_probe_wave5_details.py` | sonda |
| `30c_discover_wave5_resources.py` | sonda |
| `31_wave5_collect_procurement_ted_ejn.py` | sakupljanje |
| `31b_wave5_fetch_ted_gentle.py` | sakupljanje |
| `32_wave5_collect_cordis_eurostat_zg_rs.py` | sakupljanje |
| `32b_parse_cordis_and_inspect_zg.py` | sonda |
| `33_wave5_collect_osm_buildings_transit_sensors.py` | sakupljanje |
| `33b_wave5_geofabrik_np_tr_3d_and_transit.py` | sakupljanje |
| `34_wave5_collect_ookla_5cities.py` | sakupljanje |
| `35_upgrade_db_to_v4_2.py` | gradnja baze |

## Održavanje

| Skripta | Vrsta |
|---|---|
| `36_build_inventory.py` | analiza |
| `37_audit_manifest.py` | analiza (audit manifesta, spisak precrtanih izvora) |
| `38_retry_failed.py` | ponovno preuzimanje po uzroku |
| `39_fix_sources.py`, `39_ippfbih_fix.py` | ispravljene adrese izvora |
| `40_rzs_permits_long.py` | sporo preuzimanje (RZS 050204IND01, rok 400 s) |
| `41_prava_izvora.py` | registar prava izvora -> docs/07_PRAVA_IZVORA.md (samo cita) |
| `42_zagreb_licence_po_skupu.py` | licenca po skupu data.zagreb.hr (CKAN API) |
| `43_prava_izvora_dopuna_f3m.py` | F3m: dopis zapisa u registar (mediji, RIK, ArcGIS Zagreb, raw/), idempotentno |
| `44_prava_izvora_dopuna_f3n.py` | F3n: podela zapisa RZS podsajtova, poreklo raw/ iz manifesta (ZASP cl. 6), Paragraf; idempotentno |
| `45_prava_izvora_dopuna_f3n2.py` | F3n: gis.stat.gov.rs copyrightText prazan u 21/21 usluga; open.ejn.gov.ba terms su CMS/SPA; idempotentno |
| `46_prava_izvora_dopuna_f3n3.py` | F3n: demo.paragraf.rs dostupan preko http (uslovi u JS popupu); novipazar.rs data.gov.rs licenca sodl za budzete 2019-2024, 2026 nije pokriven; idempotentno |
| `47_prava_izvora_dopuna_f3n4.py`, `47_cdp_paragraf_dijalog.cjs` | F3n: Paragraf uslovi procitani preko headless Chrome-a (JS alert, sva prava zadrzana) -> potvrdjeno; ejn terms ruta u Chrome-u prikazuje samo ljusku |
| `48_ippfbih_svi_zapisi.py`, `48_prava_izvora_dopuna_f3n5.py` | F3n: IPP FBiH katalog - preuzeto svih 404 zapisa (strane po 100), legalConstraints razvrstan po zapisu; potvrdjeno |
| `49_cdp_tekst_stranice.cjs`, `49_izbori_pristup_informacijama.py`, `49_prava_izvora_dopuna_f3n6.py` | F3n: opsti headless-Chrome citac stranice (CDP, samo citanje; .cjs jer paket je ESM); izbori.ba - Vodic CIK BiH o ponovnoj upotrebi (ZOSPI) procitan -> potvrdjeno |
| `50_prava_izvora_dopuna_f3n7.py`, `51_prava_izvora_dopuna_f3n8.py` | F3n: dopune registra prava (Zagreb trznice OD licenca; PDF-ovi KS/ZPR KS/Travnik procitani - bez napomene o pravima) |
| `52_prava_izvora_status_f3n9.py` | F3n: trostepeni status prava (potvrdjeno / procitano-bez-licence / nepotvrdjeno); 38/10/0; idempotentno, zatim 41 |
| `53_novi_pazar_budzeti_sodl.py` | F3n: data.gov.rs API -> 19 xlsx budzeta Novog Pazara 2019-2024 (license sodl) u raw/novi_pazar/budzet_sodl/, redovi u manifest; idempotentno |
| `54_prava_novi_pazar_sodl_f3n10.py` | F3n: u registar prava dopisan tekst/izvor sodl (cl. 26 ZEU) za Novi Pazar i data.gov.rs; zatim 41 |
| `55_retry_osm_pois_4gradova.py`, `56_retry_gdelt_travnik.py` | F3n: ponovni pokusaji OSM POI (4 grada) i GDELT Travnik; GDELT 429 i posle pauze 30 s -> precrtan |
| `58_poreklo_raw_bez_manifesta.py`, `59_apr_stream_sha_check.py` | F3n: poreklo 96 raw fajlova bez reda u manifestu; provera da li se SHA APR strima menja izmedju preuzimanja |
| `60_novi_pazar_nabavke_probe.py`, `61_ujn_oglasi_preuzmi.py` | F3n krug 27: sonda izvora nabavki Novog Pazara; preuzeti UJN oglasi 2018-2020 (data.gov.rs, sodl) u raw/common/ujn_oglasi/ |
| `62_novi_pazar_oglasi_nabavki.py` | F3n krug 28: broji OGLASE (ne ugovore, nema vrednosti) Novog Pazara u UJN 2018-2020: 854 (368/282/204), narucioc prepoznat po nazivu ili IdOpstina 70874; izlaz curated/analysis/novi_pazar_oglasi_nabavki_2018_2020.json |
| `63_osm_footprints_np_tr.py`, `64_osm_footprints_dovrsi.py` | F3n krug 29: PRAVE OSM osnove zgrada (Overpass `way["building"] out geom`, 2x2 podoblasti po gradu, fallback endpointi) za Novi Pazar i Travnik — 23881 way poligona (NP 17800, TR 6081); 64 kešira vec preuzete delove i dovrsava ostatak; izlaz raw + curated/boundaries/osm_building_footprints_np_tr.geojson, join sa xs_buildings_3d po building_uid (bldg:osm:way_<id>): NP 17166/17200, TR 5884/5935; server.mjs /api/layers/buildings3d sada crta prave poligone umesto bbox kvadra (meta.prave_osnove) |
| `65_osm_footprints_szg_bg.py` | F3n krug 30: isti postupak za Sarajevo/Zagreb/Beograd — 82748 way poligona (SA 27751, ZG 40124, BG 14873); building_uid po formatu iz baze (SA/BG city-scoped `bldg:osm:<grad>:way_<id>` -> join 100%/100%), Zagreb xs_buildings_3d nema osm uid pa prostorni join (centroid u poligonu, grid indeks) -> 5768/6496 = 88.8% kao alias_uids na feature; server.mjs glob-učitava sve footprints fajlove i registruje i alias_uids; audit 635 redova, 0 otvorenih neuspelih |
| `66_novi_pazar_ugovori_probe.py` | F3n krug 31: Novi Pazar — sonda izvora za ugovore javnih nabavki sa ugovorenom cenom (data.gov.rs, jnportal.ujn.gov.rs); izlaz curated/analysis/novi_pazar_ugovori_sonda.json |
| `67_zagreb_nearest_alias.py` | F3n krug 32: Zagreb xs_buildings_3d — nearest-footprint join za preostalih 728 zgrada (centroid van poligona), prag 60 m; izlaz raw + curated/boundaries/osm_building_footprints_szg_bg.geojson + summary |
| `68_novi_pazar_ugovori_izvori.py` | F3n krug 31: Novi Pazar ugovori — sonda drugih izvora (data.gov.rs pretrage, gradnovipazar.rs.ba, jnportal GET); izlaz raw/novi_pazar/ugovori_sonda2/* + curated/analysis/novi_pazar_ugovori_sonda2.json |
| `69_novi_pazar_ugovori_preuzmi.py` | F3n krug 31: Novi Pazar ugovori — preuzimanje sa UJN portala (VContractRegisterPublic API, narucioc PIB 104004496); izlaz raw/novi_pazar/ugovori/jnportal_contracts_np_*.json + curated/analysis/novi_pazar_ugovori_2018_2020.json |
| `70_zagreb_nearest_alias_ostak.py` | F3n krug 32: Zagreb xs_buildings_3d — nearest-footprint join za preostalih 51 zgrada, prag 150 m; izlaz raw + curated/boundaries/osm_building_footprints_szg_bg.geojson + summary |
| `71_zagreb_ostak_probe.py` | F3n krug 33: probe poslednjeg zagreb ostaka (bldg:zg3d:novi_zagreb_istok:3980) — provera preklapanja bboxa sa OSM prstenovima; izlaz stdout (verify) |
| `72_zagreb_ostak_obrazlozen.py` | F3n krug 33: obrazlozenje zagreb ostaka — zapisuje nalaz probe (71) u summary json i manifest; izlaz curated/analysis/osm_footprints_szg_bg_summary.json + manifest.jsonl |
| `73_replay_manifest.py` | F3n krug 34: PONOVLJIVOST gradnje od nule — replay manifest.jsonl (poslednji ok red po local_path, 452 cilja + 2 strima preskocena), ponovno preuzimanje u --out (van gita, nikad ne dira raw/), provera bytes+SHA-256, POST sa request_body; izlaz curated/analysis/replay_manifest.json/.md; uzorak 12 (seed 73, <=50 MB): 3 ok SHA-identicno (statički fajlovi), 4 razlikuje se (dinamički izvori, sadržaj promenjen: EJN OData, opcinatravnik.com.ba), 5 greska (OpenAlex/GDELT 429, World Bank timeout); puna provera 452 cilja jos nije pokrenuta |
| `73_replay_manifest.py` (nastavak) | F3n krug 35: normalizacija URL-ova iz manifesta (POST data= ugrađen u url, relativni /api/interpreter, file:// i pseudo-url `lokalno:`, ne-ASCII u putanji -> percent-encoding), filteri na više gradova/slojeva (--city/--layer/--skip-layer, zarez), --timeout; puni replay 452/452 po isečcima (vidi replay_slices/): 193 ok SHA+bytes, 122 razlikuje_se (dinamički izvori: OSM/geofabrik, senzori/vreme, procurement BIH, RSS/GDELT novosti), 137 greska (89x HTTP 429, uglavnom OpenAlex wave4_science; 19 timeout; 401/404/5xx) |
| `74_replay_merge.py` | F3n krug 35: spaja replay isečke u jedan replay_manifest.json/.md (dedup po local_path), rezime po statusu/gradu/tipu greške; krug 37: sirovi isečci *.json premešteni van gita u curated/raw/replay_slices/ (pravilo mase), .md rezimi ostaju u analysis/replay_slices/, alat čita iz raw/ sa fallback-om |
| `75_replay_retry.py` | Urban Lab — replay ponovljivosti: RETRY samo ciljeva koji su pali u punom replay-u; izlaz curated/analysis/replay_retry.json/.md + azuriran replay_manifest.json/.md |
| `76_replay_permanentne.py` | Urban Lab — replay: permanentne greske, dokazane sondom; izlaz curated/analysis/replay_permanentne.json/.md + azuriran replay_manifest.json/.md |
| `77_prava_izvora_slojevi.py` | F3n krug 42: zavrsna revizija prava_izvora.json — doteruje registar i gradi pokrovnost po slojevima; izlaz curated/analysis/prava_izvora.json + prava_izvora_slojevi.json |
| `78_probe_licenci_krug43.py` | krug 43: sonde licenci za zapise procitano-bez-licence (data.gov.rs API, direktne stranice); izlaz curated/analysis/prava_izvora.json (azuriran) + probe_licenci_krug43.json/.md |
| `79_footprints_pokrivenost_svih5.py` | F3n krug 44: verifikacija pokrivenosti PRAVIH OSM osnova zgrada za svih 5 gradova (ista logika kao server.mjs); izlaz curated/analysis/osm_footprints_pokrivenost_svih5.json + docs/09_FOOTPRINTS_POKRIVENOST.md |
| `80_osm_footprints_alias_city_scoped.py` | F3n krug 44: city-scoped alias_uids za np_tr footprints (bldg:osm:<grad>:way_<id> -> bldg:osm:way_<id>); izlaz raw + curated/boundaries/osm_building_footprints_np_tr.geojson + analysis |
| `81_osm_footprints_dohvati_po_id.py` | F3n krug 44: dohvatanje preostalih xs_buildings_3d way-ova po id-u iz Overpass; izlaz raw/overpass_buildings_dohvat_po_id_krug44.json + azurirani np_tr geojson |
| `82_novi_pazar_nabavke_2021plus_sonda.py` | krug 45: SONDA da li nabavke Novog Pazara 2021+ postoje kao otvoreni podaci — data.gov.rs api/1 (67 skupova org Grad Novi Pazar: 0 nabavke; UJN skup 58ac73dbcbe3c810aa69cd4d ima samo 2013-2020; KJN ima 2 skupa; 16 globalnih upita lat+cir: samo 4 pogotka; jnportal api=401, open-data=404) -> ZAKLJUCAK: 2021+ nije otvoreno objavljeno; izlaz curated/analysis/novi_pazar_nabavke_2021plus_sonda.json/.md + docs/11; API pozivi u manifestu (tok_bez_fajla) |
| `83_kriterijum_gotovog.py` | krug 46: JEDNOKRATNA provera celog kriterijuma_gotovog plana sesije — A) audit 37 (`--brzo`) mora dati 0 otvorenih neuspelih, B) svi raw fajlovi bez manifesta (97) moraju imati poreklo u provenance_raw_bez_manifesta.jsonl (bytes), C) osm_building_footprints_np_tr/szg_bg.geojson postoje u boundaries i server.mjs ih ucitava istim globom, D) literatura sesije (README K45 + registar.json, info); izlaz curated/analysis/kriterijum_gotovog.json/.md + docs/12; rezultat 2026-12-05: ISPUNJEN (A 0, B 97/97, C ok, D provereno) |
| `84_centralnost_pekara_korelacija.py` | K56 krug 32: analiza otvorenog pitanja 3 iz literatura/10 (teza 5, Sevtsuk) — gradijent pekara po centralnosti (udaljenost od CBD; betweenness nije u bazi), pojasevi 1 km + prstenovi iz osm_5cities_centrality_v2.csv, Spearman/Pearson; izvor read-only `osm_pois` (77330 redova) u v4 sqlite, BEZ preuzimanja (manifest nepromenjen); izlaz curated/analysis/centralnost_pekara_korelacija.csv/.json/.md + docs/22; nalaz: skupno 25 prstenova rho=-0.441 (p=0.026) — negativan gradijent; beograd pojasevi rho=-0.79/prstenovi -1.0, sarajevo -0.73/-0.9, zagreb prstenovi -0.7 (pojasevi ravno), novi_pazar i travnik mali uzorak (9/26 pekara) bez gradijenta |
| `85_lvc_analiza_bg_np.py` | K57 krug 33: analiza otvorenog pitanja 4 iz literatura/10 (teza 9, LVC/povrat vrednosti zemljista, 01 F + 01 E4) — vrednost zemljista po zonama (povrsina x zvanicna cena, gradjevinsko/polj/sumsko) iz bg_np_property_tax_zones_gis_2026.csv + efektivna stopa poreza, LVC payback, udeo u budzetu, per capita, gradijent cene iz fiscal_budgets_2025_2026.csv (2026); BEZ preuzimanja (manifest nepromenjen, 757 redova); izlaz curated/analysis/lvc_analiza_bg_np_zone.csv/.csv/.json/.md + docs/23; nalaz: land value BG 199,7 mld EUR vs NP 39,1 mld (NP vise per capita 366k vs 119k EUR/stan); efektivna stopa BG 0,098% vs NP 0,010% (~10x, payback 1021 vs 10160 god); budzet BG 11,14% vs NP 8,57%; per capita 116 vs 36 EUR; gradijent cene gradj. zemljista BG 82,7x vs NP 10,4x |
| `86_ted_vs_np_nabavke_struktura.py` | K58 krug 34: analiza otvorenog pitanja 5 iz literatura/10 (teza 10, javne nabavke kao signal ekonomije grada) — struktura nabavki BG/ZG (TED) i SA/TR (EJN BiH) iz v4 sqlite domain_signals_procurement (1850 redova) vs NP UJN oglasi 2018-2020 (854, bez vrednosti); CPV 45=radovi, 01-44+48=dobara, EJN tekstualne grupe mapirane po kljucnim recima; BEZ preuzimanja (manifest nepromenjen, 758 redova); izlaz curated/analysis/ted_vs_np_nabavke_struktura.csv/.json/.md + docs/24; nalaz: po broju dobara/usluge/radovi NP 59,0/23,9/17,1%, ZG 51,3/41,7/7,0% (po vrednosti radovi 31,5%, CR3 35,2%, HHI 0,062, otvoreni 88,3%), SA 46,2/45,8/8,0% (direktni sporazum 62%, single-bidder 12,7%), TR 47,3/40,7/12,0% (single-bidder 8,7%), BG 23,5/49,5/27,0% (bez vrednosti) || `87_ghsl_pop_e2025_preuzimanje.py` | K59 krug 35: preuzimanje GHSL R2023A GHS_POP_E2025 (30ss, EPSG:4326) samo tiklova za 5 gradova (R5_C20/R5_C21 = lat 39,1-49,1, lon 10-30) + copyright.txt (CC BY 4.0) sa JRC FTP u raw/common/ghsl/, 3 manifest reda (layer ghsl_pop_e2025_30ss); idempotentno; .tif se ne ekstrahuje u raw/ |
| `88_ghsl_gustina_gradijenti.py` | K59 krug 35: analiza otvorenog pitanja 1 iz literatura/10 (teze 3/8, dozivljena gustina, Bertaud) — mozaik GHSL tiklova, maska granica gradova, pojasevi 1 km od CBD (haversina), gustina po pojasevima/prstenovima, dozivljena gustina r1/r5/r10 km, log-linearni fit ln(gustina)~udaljenost; izlaz curated/analysis/ghsl_gustina_gradijenti.csv/.json/.md + docs/25 + izvedeni manifest red; nalaz: GHSL E2025 BG 1,885 mln/ZG 777k/SA 339k/NP 120k/TR 55k; dozivljena gustina r10 BG 4159 > ZG 2624 > SA 1714 > NP 444 > TR 278 st/km2 (Spearman s velicinom grada rho=1,0); gradijent b negativan u svim gradovima (ZG -0,302 najsrmiji, NP -0,170 najblazi) — teze 3/8 potvrdjene |

| `73_replay_manifest.py --mode static-only`, `test_73_replay_static_only.py` | svezi krug 1/3 (GRADNJA): ponovljivost — novi režim `--mode static-only` preskače dinamičke izvore (API-jevi čiji se SHA menja + mrtvi endpointi) koristeći postojeće nalaze iz curated/analysis/replay_manifest.json + replay_permanentne.json + replay_retry.json (`--findings-dir`); na HTTP 429/503 backoff (max(Retry-After, 2s/4s/8s/16s), `--max-backoff-pokusaja` default 5) umesto pada; nad pravim manifestom: 479 ciljeva, 255 dinamičkih preskočeno, 224 statička za replay; offline regresioni test `test_73_replay_static_only.py` (bez mreže, veštački manifest + findings, lažni _urlopen/_sleep): 5/5 prolazi — podela statičko/dinamičko, backoff 429 pa uspeh (čekanja 2s,4s), Retry-After ima prednost, istek pokušaja baca HTTPError, kraj-kraj static-only main |

| `89_osnove_pokrivenost.py` | svezi krug 2/3 (GRADNJA): 3D osnove — izvestaj pokrivenosti pravih OSM osnova zgrada za 5 gradova; ista logika kao server.mjs:146-153 (glob footprints, building_uid+alias_uids, first-wins) nad v4 sqlite read-only; bez mreze, manifest nepromenjen; izlaz curated/analysis/osnove_pokrivenost.json/.md; nalaz: ukupno 32351/32385 = 99,9% (BG 100%, ZG 6495/6496, SA 100%, NP 17174/17200 = 99,8%, TR 5928/5935 = 99,9%), 34 kvadra |

| `90_prava_izvora_matrica.py` | svezi krug 3/3 (GRADNJA): PRAVA_IZVORA_MATRICA iz postojeceg registra — cita curated/analysis/prava_izvora.json (49 izvora) + manifest.jsonl (samo citanje, bez mreze), za svaki izvor host-token match nad netloc manifest url-ova: broj redova, gradovi, slojevi; izlaz curated/analysis/PRAVA_IZVORA_MATRICA.json/.md; stanje: 38 potvrdjeno / 11 procitano-bez-licence / 0 nepotvrdjeno; najvise redova: api.openalex.org 90, OSM geofabrik/overpass 69, data.zagreb.hr 49, RZS popisi 31, open.ejn.gov.ba 28 (bez licence), ec.europa.eu 26, data.gov.rs 26, api.worldbank.org 25; 45 manifest redova bez prepoznatog izvora (lokalno/file url-ovi) |
| `91_op2_poreske_zone_sa.py` | OP2 krug 1/3 (Sarajevo): zone naknade za zemljište iz službenih akata u Sl. novinama KS 2026 (preko aktio.ba, pun tekst; svaki akt preko common_net.fetch_url + manifest red sa SHA) — Centar 24/2026 act/113930 (EKSTRA,I–IV), Stari Grad 14/2026 act/112801 (I–VI), Novi Grad 15/2026 act/113374 (II A,II B,III,IV A,IV B,V), Ilijaš 8/2026 act/39877 (III–VI); 21 zona; izlaz curated/analysis/bid_rent_tax_zones_sa_2026.csv (iste kolone kao bg_np + izvor_akt + izvor_strana; gradj_zem_eur_m2 = sredina raspona KM/m² / 1,95583) + bid_rent_tax_zones_sa_2026_obuhvat.json + op2_sa_2026.md/.json; sačuvani izvod raw/sarajevo/op2/act_*.html/.txt |
| `test_91_op2_sa_offline.py` | OP2 krug 1 offline test (bez mreže, nad sačuvanim izvodom): kolone CSV == bg_np + izvor_akt/izvor_strana; broj zona == zbir parsiranih iz akata (21); ≥2 vrednosti po gradu doslovno u tekstu akta (provereno svih 21 raspona + EUR preračun); rezultat 119/119 |
| `92_op2_poreske_zone_zg.py`, `test_92_op2_zg_offline.py` | OP2 krug 2/3 (Zagreb): 8 zakonskih GZ zona namene/položaja (15–6.000 €/m², sredine 107,5–3.750 €/m²) i 53 naselja (6,58–210,78 €/m², ZAGREB 189,28 €/m²) iz zvaničnog Izvješća o tržištu nekretnina Grada Zagreba za 2025. (Procjeniteljsko povjerenstvo, mart 2026., NN 78/15), preuzeto preko common_net.fetch_url sa SHA-256 u manifestu; izlaz bid_rent_tax_zones_zg_2026.csv + _naselja.csv + _obuhvat.json + op2_zg_2026.md/.json; offline test 40/40 |
| `93_op2_poreske_zone_tr.py`, `test_93_op2_tr_offline.py` | OP2 krug 3/3 (Travnik): 6 zakonskih zona I–VI iz Odluke o građevinskom zemljištu Općine Travnik (Sl. novine Općine Travnik br. 08/2023, broj 01-1-01-3-7-31/22 od 16.02.2023; renta čl. 16 42→7 KM/m², čl. 17 30→5, čl. 18 48→8; čl. 9/13 tržišna cena zemljišta po veštaku) + Odluka o komunalnoj naknadi (čl. 14 Kz 1,00→0,50); preuzeto preko common_net.fetch_url sa SHA-256; izlaz bid_rent_tax_zones_tr_2026.csv + _rente.csv + _obuhvat.json + op2_tr_2026.md/.json; offline test 26/26 |
| `94_lvc_analiza_5_gradova.py`, `test_94_lvc_5gradova.py` | OP2 + OP4 sinteza: uporedna LVC analiza svih 5 gradova (BG, ZG, SA, NP, TR) za 2026 — spaja BG/NP (85), SA (91 + 95 konsolidovano 11 budžeta), ZG (92), TR (93) i zvanične budžete 2026 (ZG 214,5 mln € širi LVC / 279,6 €/stan; SA konsolidovano 55,05 mln € / 4,53% neto budžeta / 130,6 €/stan; BG 195,6 mln € / 11,1%; TR 5,51 mln € / 27,0% budžeta; NP 3,85 mln € / 8,6%); izlaz curated/analysis/lvc_analiza_5_gradova.csv/.json/.md + docs/26_OP2_ZAGREB_TRAVNIK_I_LVC_5_GRADOVA.md; offline test 13/13 |
| `95_sarajevo_9_opcina_budzeti_lvc.py`, `test_95_sarajevo_konsolidacija.py` | Konsolidacija svih 11 zvaničnih usvojenih budžeta 2026 u Kantonu Sarajevo (KS + Grad Sarajevo + 9 općina: Centar, Stari Grad, Novo Sarajevo, Novi Grad, Ilidža, Vogošća [pure-Python BIFF8 .xls], Hadžići, Ilijaš, Trnovo; 10 novih izvora preuzeto preko common_net.fetch_url sa SHA-256 u manifestu); tekući 2026 LVC (bez razgraničenih i prijavljenih 714113 motornih vozila): 107,67 mln KM = 55,05 mln € (10,38× više od samog KS 10,37M KM; 4,53% neto konsolidovanog budžeta 2.374,43M KM posle odbitka 58,63M intra-KS transfera; 21,59% zbirnih budžeta 9 općina; 130,6 €/stan); izlaz curated/analysis/sarajevo_konsolidacija_2026.csv/.json/.md + docs/27_SARAJEVO_KONSOLIDACIJA_KS_GRAD_9_OPCINA_LVC_2026.md; offline test 46/46 |

## Zajedničko

- `common_net.py` — mrežni sloj i upis u `manifest.jsonl`; uvoze ga ostale skripte.
