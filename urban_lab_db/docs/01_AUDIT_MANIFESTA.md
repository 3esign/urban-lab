# Urban Lab — audit manifesta (generisano)

Generisano: 2026-12-04T12:46:32+00:00 · skripta `scripts/37_audit_manifest.py` · režim: pun (SHA-256). Samo čita; ne uređuje se ručno.

## Zbir

| Mera | Vrednost |
|---|---:|
| Redova u manifestu | 532 |
| Uspešnih preuzimanja (`ok`) | 393 |
| Neuspelih redova (ukupno) | 139 |
| od toga isti URL kasnije uspeo | 87 |
| Neuspelih otvorenih (URL nikad nije uspeo) | 26 |
| Uspešni red: fajl_nedostaje | 2 |
| Uspešni red: sha_ok | 376 |
| Uspešni red: velicina_razlicita | 15 |
| Isti `local_path` iz više redova | 14 |
| Fajlova u `raw/` | 469 |
| Fajlova u `raw/` bez reda u manifestu | 96 |

## Otvorena neuspela preuzimanja po uzroku

| Uzrok | Broj | Popravka |
|---|---:|---|
| mrezni timeout | 10 | ponoviti sa duzim rokom |
| HTTP 404 (adresa ne postoji) | 5 | naci novu adresu ili precrtati izvor |
| HTTP 5xx (greska servera) | 5 | ponoviti kasnije |
| HTTP 429 (ogranicenje stope) | 3 | ponoviti sporo, sa pauzom |
| HTTP 4xx klijent (zahtev/zaglavlja) | 2 | ispitati zahtev; probati drugu adresu ili zaglavlja |
| drugo | 1 | pregledati rucno |

### mrezni timeout (10)

- `beograd` · `wave4_xs_3d_osm` · https://overpass-api.de/api/interpreter
- `common` · `wave4_rzs_permits` · https://opendata.stat.gov.rs/data/WcfJsonRestService.Service1.svc/dataset/050204IND01/1/json
- `common` · `wave5_serbia_permits` · https://opendata.stat.gov.rs/data/WcfJsonRestService.Service1.svc/dataset/050204IND01/1/csv
- `novi_pazar` · `osm_economic_pois` · https://overpass-api.de/api/interpreter
- `novi_pazar` · `osm_economic_pois` · https://overpass.private.coffee/api/interpreter
- `novi_pazar` · `wave4_xs_3d_osm` · https://overpass-api.de/api/interpreter
- `sarajevo` · `osm_economic_pois` · https://overpass.private.coffee/api/interpreter
- `sarajevo` · `wave4_xs_3d_osm` · https://overpass-api.de/api/interpreter
- `travnik` · `osm_economic_pois` · https://overpass.private.coffee/api/interpreter
- `zagreb` · `osm_economic_pois` · https://overpass.private.coffee/api/interpreter

### HTTP 404 (adresa ne postoji) (5)

- `common` · `ippfbih_meta` · https://metapodaci.ippfbih.gov.ba/srv/api/records?any=Sarajevo
- `sarajevo` · `wave2_l_hinterland` · https://fzs.ba/Podaci/KantBr4.pdf
- `sarajevo` · `wave4_news_rss` · https://www.indikator.ba/index.php?format=feed&type=rss
- `travnik` · `wave2_l_fiscal` · https://sbk-ksb.gov.ba/hr/dokumenti/budzet-proracun.html
- `zagreb` · `wave4_news_rss` · https://lidermedia.hr/rss/

### HTTP 5xx (greska servera) (5)

- `common` · `wave4_elections_bih` · https://www.izbori.ba/api_2018/race5_electoralunit/WebResult_2024MUNIP1_2026_2_11_13_38_50/1
- `common` · `wave4_elections_bih` · https://www.izbori.ba/api_2018/race9_electoralunit/WebResult_2024MUNIP1_2026_2_11_13_38_50/1
- `sarajevo` · `osm_economic_pois` · https://overpass-api.de/api/interpreter
- `travnik` · `osm_economic_pois` · https://overpass-api.de/api/interpreter
- `zagreb` · `osm_economic_pois` · https://overpass-api.de/api/interpreter

### HTTP 429 (ogranicenje stope) (3)

- `sarajevo` · `wave4_news_gdelt` · https://api.gdeltproject.org/api/v2/doc/doc?query=Sarajevo+%28economy+OR+urban+OR+air+OR+pollution+OR+infrastructure+OR+investment%29&mode=artlist&maxrecords=40&timespan=3m&format=json
- `travnik` · `wave4_news_gdelt` · https://api.gdeltproject.org/api/v2/doc/doc?query=Travnik+%28Bosnia+OR+economy+OR+investment+OR+road+OR+municipality+OR+tourism%29&mode=artlist&maxrecords=40&timespan=3m&format=json
- `travnik` · `wave4_news_gdelt` · https://api.gdeltproject.org/api/v2/doc/doc?query=Travnik+%28Bosnia+OR+economy+OR+investment+OR+road+OR+tourism%29&mode=artlist&maxrecords=40&timespan=3m&format=json

### HTTP 4xx klijent (zahtev/zaglavlja) (2)

- `beograd` · `osm_economic_pois` · https://overpass-api.de/api/interpreter
- `zagreb` · `osm_economic_pois` · https://lz4.overpass-api.de/api/interpreter

### drugo (1)

- `common` · `rzs_agri2023_tables` · https://popispoljoprivrede.stat.gov.rs/media/31161/табела-43-живина-по-врстама-на-дан-30-септембра-2023.xlsx

## Fajlovi u raw/ bez reda u manifestu

| Grad (folder) | Broj |
|---|---:|
| common | 1 |
| wave2_l | 7 |
| wave3 | 7 |
| wave4 | 79 |
| wave5 | 2 |

| Ekstenzija | Broj |
|---|---:|
| .json | 47 |
| .bin | 39 |
| .zip | 3 |
| .js | 3 |
| .txt | 2 |
| .html | 2 |

## Problemi uspešnih redova

- {"vrsta": "fajl_nedostaje", "local_path": "", "url": "https://openapi.apr.gov.rs/api/opendata/companies"}
- {"vrsta": "fajl_nedostaje", "local_path": "", "url": "https://openapi.apr.gov.rs/api/opendata/companies/financial-statements"}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/beograd/apr_beograd_companies.jsonl", "manifest": 0, "disk": 39033968}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/novi_pazar/apr_novi_pazar_companies.jsonl", "manifest": 0, "disk": 802856}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/beograd/apr_beograd_companies.jsonl", "manifest": 0, "disk": 39033968}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/novi_pazar/apr_novi_pazar_companies.jsonl", "manifest": 0, "disk": 802856}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/wave2_l/rzs_popis_poljoprivrede_2023.html", "manifest": 24859, "disk": 21747}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/wave4/procurement_bih/ejn_awards_sarajevo_ilidza_p0.json", "manifest": 85409, "disk": 85194}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/wave4/procurement_bih/ejn_awards_travnik_all_p0.json", "manifest": 86884, "disk": 86666}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/wave4/science/works_about_beograd_urban_econ_top_cited.json", "manifest": 841969, "disk": 5332469}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/wave4/science/works_about_zagreb_urban_econ_top_cited.json", "manifest": 871574, "disk": 3090812}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/wave4/science/works_about_sarajevo_urban_econ_top_cited.json", "manifest": 821769, "disk": 1352464}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/wave4/science/works_about_novi_pazar_urban_econ_top_cited.json", "manifest": 364733, "disk": 596303}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/wave4/science/works_about_travnik_urban_econ_top_cited.json", "manifest": 613438, "disk": 649754}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/wave4/science/title_sarajevo_cited_by_count_68.json", "manifest": 696377, "disk": 823001}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/wave4/science/title_sarajevo_publication_date_68.json", "manifest": 469390, "disk": 525605}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/wave5/procurement/ted_v3_awards_zg_srb_bih.json", "manifest": 575, "disk": 8061449}
