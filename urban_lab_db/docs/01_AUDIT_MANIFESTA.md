# Urban Lab — audit manifesta (generisano)

Generisano: 2026-12-04T14:08:58+00:00 · skripta `scripts/37_audit_manifest.py` · režim: pun (SHA-256). Samo čita; ne uređuje se ručno.

## Zbir

| Mera | Vrednost |
|---|---:|
| Redova u manifestu | 556 |
| Uspešnih preuzimanja (`ok`) | 408 |
| Neuspelih redova (ukupno) | 148 |
| od toga isti URL kasnije uspeo | 103 |
| Neuspelih otvorenih (URL nikad nije uspeo, bez rucno precrtanih) | 14 |
| Rucno precrtano sa razlogom | 6 |
| Uspešni red: fajl_nedostaje | 2 |
| Uspešni red: sha_ok | 391 |
| Uspešni red: velicina_razlicita | 15 |
| Isti `local_path` iz više redova | 14 |
| Fajlova u `raw/` | 484 |
| Fajlova u `raw/` bez reda u manifestu | 96 |

## Otvorena neuspela preuzimanja po uzroku

| Uzrok | Broj | Popravka |
|---|---:|---|
| mrezni timeout | 8 | ponoviti sa duzim rokom |
| HTTP 5xx (greska servera) | 3 | ponoviti kasnije |
| HTTP 4xx klijent (zahtev/zaglavlja) | 2 | ispitati zahtev; probati drugu adresu ili zaglavlja |
| HTTP 429 (ogranicenje stope) | 1 | ponoviti sporo, sa pauzom |

### mrezni timeout (8)

- `beograd` · `wave4_xs_3d_osm` · https://overpass-api.de/api/interpreter
- `novi_pazar` · `osm_economic_pois` · https://overpass-api.de/api/interpreter
- `novi_pazar` · `osm_economic_pois` · https://overpass.private.coffee/api/interpreter
- `novi_pazar` · `wave4_xs_3d_osm` · https://overpass-api.de/api/interpreter
- `sarajevo` · `osm_economic_pois` · https://overpass.private.coffee/api/interpreter
- `sarajevo` · `wave4_xs_3d_osm` · https://overpass-api.de/api/interpreter
- `travnik` · `osm_economic_pois` · https://overpass.private.coffee/api/interpreter
- `zagreb` · `osm_economic_pois` · https://overpass.private.coffee/api/interpreter

### HTTP 5xx (greska servera) (3)

- `sarajevo` · `osm_economic_pois` · https://overpass-api.de/api/interpreter
- `travnik` · `osm_economic_pois` · https://overpass-api.de/api/interpreter
- `zagreb` · `osm_economic_pois` · https://overpass-api.de/api/interpreter

### HTTP 4xx klijent (zahtev/zaglavlja) (2)

- `beograd` · `osm_economic_pois` · https://overpass-api.de/api/interpreter
- `zagreb` · `osm_economic_pois` · https://lz4.overpass-api.de/api/interpreter

### HTTP 429 (ogranicenje stope) (1)

- `travnik` · `wave4_news_gdelt` · https://api.gdeltproject.org/api/v2/doc/doc?query=Travnik+%28Bosnia+OR+economy+OR+investment+OR+road+OR+municipality+OR+tourism%29&mode=artlist&maxrecords=40&timespan=3m&format=json

## Rucno precrtano (6)

- `common` · `rzs_agri2023_tables` · https://popispoljoprivrede.stat.gov.rs/media/31161/табела-43-живина-по-врстама-на-дан-30-септембра-2023.xlsx — popispoljoprivrede.stat.gov.rs (2026-12-04): adresa je na stranici /sr-Cyrl/tabele/ ali server je odbija (HTTP 403, i sa Referer/UA); ostale tabele (npr. tabela-41) rade sa istim zaglavljima; zastita ne sme da se zaobilazi; zamena: trazena tabela zivine nije kriticna, vratiti se ako RZS otvori fajl
- `common` · `wave4_elections_bih` · https://www.izbori.ba/api_2018/race5_electoralunit/WebResult_2024MUNIP1_2026_2_11_13_38_50/1 — izbori.ba (2026-12-04): server vraca SQL gresku 'Invalid object name ...Race_5.ElectoralUnit' - snimak MUNIP1_2026_2_11 vise ne postoji; i u konacnom snimku MUNI_2024_9_19 race5 daje isti 500, a race9 radi (15991 B, ok u manifestu)
- `common` · `wave4_elections_bih` · https://www.izbori.ba/api_2018/race9_electoralunit/WebResult_2024MUNIP1_2026_2_11_13_38_50/1 — izbori.ba (2026-12-04): stari snimak MUNIP1_2026_2_11 ne postoji (SQL 'Invalid object name'); isti race9 u konacnom snimku MUNI_2024_9_19 uspeo (15991 B)
- `sarajevo` · `wave4_news_rss` · https://www.indikator.ba/index.php?format=feed&type=rss — indikator.ba (2026-12-04): sajt radi (200), RSS adresa i /feed, /feed/ vracaju 404, naslovna nema <link rel=alternate> feed
- `travnik` · `wave2_l_fiscal` · https://sbk-ksb.gov.ba/hr/dokumenti/budzet-proracun.html — sbk-ksb.gov.ba (2026-12-04): sajt radi (200), stranica proracuna ne postoji; naslovna nema veze na proracun/budzet; drugi izvor za fiskalne podatke Travnika je potreban
- `zagreb` · `wave4_news_rss` · https://lidermedia.hr/rss/ — lidermedia.hr (2026-12-04): sajt radi (200), /rss/, /rss, /feed, /feed/, /feed/rss vracaju 404, naslovna nema feed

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
