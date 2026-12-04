# Urban Lab — audit manifesta (generisano)

Generisano: 2026-12-04T12:04:21+00:00 · skripta `scripts/37_audit_manifest.py` · režim: pun (SHA-256). Samo čita; ne uređuje se ručno.

## Zbir

| Mera | Vrednost |
|---|---:|
| Redova u manifestu | 442 |
| Uspešnih preuzimanja (`ok`) | 355 |
| Neuspelih | 87 |
| Uspešni red: fajl_nedostaje | 2 |
| Uspešni red: sha_ok | 344 |
| Uspešni red: velicina_razlicita | 9 |
| Isti `local_path` iz više redova | 8 |
| Fajlova u `raw/` | 437 |
| Fajlova u `raw/` bez reda u manifestu | 96 |

## Neuspela preuzimanja po uzroku

| Uzrok | Broj | Popravka |
|---|---:|---|
| HTTP 4xx klijent (zahtev/zaglavlja) | 33 | ispitati zahtev; probati drugu adresu ili zaglavlja |
| mrezni timeout | 19 | ponoviti sa duzim rokom |
| greska u skripti (AttributeError) | 17 | ispraviti kod, ne izvor |
| HTTP 404 (adresa ne postoji) | 6 | naci novu adresu ili precrtati izvor |
| HTTP 5xx (greska servera) | 6 | ponoviti kasnije |
| greska u skripti (UnicodeEncodeError) | 3 | ispraviti kod, ne izvor |
| HTTP 429 (ogranicenje stope) | 3 | ponoviti sporo, sa pauzom |

### HTTP 4xx klijent (zahtev/zaglavlja) (33)

- `beograd` · `osm_economic_pois` · https://overpass-api.de/api/interpreter
- `beograd` · `wave4_science_openalex` · https://api.openalex.org/works?search=Belgrade+%28%22urban%22+OR+%22real+estate%22+OR+%22housing%22+OR+%22economy%22+OR+%22transport%22+OR+%22planning%22%29&filter=publication_year%3A%3E2014&sort=cited_by_count%3Adesc&per-page=35&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `beograd` · `wave4_science_openalex` · https://api.openalex.org/works?search=Belgrade+%28%22urban%22+OR+%22real+estate%22+OR+%22housing%22+OR+%22economy%22+OR+%22transport%22+OR+%22planning%22%29&filter=publication_year%3A%3E2021&sort=publication_date%3Adesc&per-page=30&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `beograd` · `wave4_science_openalex` · https://api.openalex.org/works?search=Belgrade+%28%22air+pollution%22+OR+%22PM2.5%22+OR+%22gentrification%22+OR+%22public+procurement%22+OR+%22municipality%22%29&filter=publication_year%3A%3E2014&sort=cited_by_count%3Adesc&per-page=35&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `beograd` · `wave4_science_openalex` · https://api.openalex.org/works?search=Belgrade+%28%22air+pollution%22+OR+%22PM2.5%22+OR+%22gentrification%22+OR+%22public+procurement%22+OR+%22municipality%22%29&filter=publication_year%3A%3E2021&sort=publication_date%3Adesc&per-page=30&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `beograd` · `wave4_science_openalex` · https://api.openalex.org/works?filter=authorships.institutions.id%3AI4068193%2Cgrants.funder%3AF4320320300%7CF4320338335%2Cpublication_year%3A%3E2019&sort=cited_by_count%3Adesc&per-page=25&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cgrants%2Cconcepts%2Clanguage&mailto=urbanlab-research%40svemir.local
- `beograd` · `wave4_xs_3d_osm` · https://overpass-api.de/api/interpreter
- `common` · `wave2_xl_eurostat` · https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/avia_paoa?format=JSON&lang=EN&unit=PAS&tra_meas=PAS_CRD&geo=HR&geo=RS&sinceTimePeriod=2019
- `novi_pazar` · `wave4_science_openalex` · https://api.openalex.org/works?search=%22Novi+Pazar%22+%28%22economy%22+OR+%22urban%22+OR+%22textile%22+OR+%22trade%22+OR+%22population%22+OR+%22migration%22+OR+%22development%22+OR+%22municipality%22%29&filter=publication_year%3A%3E2014&sort=cited_by_count%3Adesc&per-page=35&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `novi_pazar` · `wave4_science_openalex` · https://api.openalex.org/works?search=%22Novi+Pazar%22+%28%22economy%22+OR+%22urban%22+OR+%22textile%22+OR+%22trade%22+OR+%22population%22+OR+%22migration%22+OR+%22development%22+OR+%22municipality%22%29&filter=publication_year%3A%3E2021&sort=publication_date%3Adesc&per-page=30&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `novi_pazar` · `wave4_science_openalex` · https://api.openalex.org/works?search=%22Novi+Pazar%22+%28%22air%22+OR+%22environment%22+OR+%22education%22+OR+%22politics%22+OR+%22Serbia%22%29&filter=publication_year%3A%3E2014&sort=cited_by_count%3Adesc&per-page=35&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `novi_pazar` · `wave4_science_openalex` · https://api.openalex.org/works?search=%22Novi+Pazar%22+%28%22air%22+OR+%22environment%22+OR+%22education%22+OR+%22politics%22+OR+%22Serbia%22%29&filter=publication_year%3A%3E2021&sort=publication_date%3Adesc&per-page=30&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `novi_pazar` · `wave4_science_openalex` · https://api.openalex.org/works?filter=authorships.institutions.id%3AI207056914%2Cgrants.funder%3AF4320320300%7CF4320338335%2Cpublication_year%3A%3E2019&sort=cited_by_count%3Adesc&per-page=25&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cgrants%2Cconcepts%2Clanguage&mailto=urbanlab-research%40svemir.local
- `sarajevo` · `osm_economic_pois` · https://overpass-api.de/api/interpreter
- `sarajevo` · `wave4_science_openalex` · https://api.openalex.org/works?search=Sarajevo+%28%22urban%22+OR+%22economy%22+OR+%22housing%22+OR+%22planning%22+OR+%22transport%22+OR+%22tourism%22%29&filter=publication_year%3A%3E2014&sort=cited_by_count%3Adesc&per-page=35&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `sarajevo` · `wave4_science_openalex` · https://api.openalex.org/works?search=Sarajevo+%28%22urban%22+OR+%22economy%22+OR+%22housing%22+OR+%22planning%22+OR+%22transport%22+OR+%22tourism%22%29&filter=publication_year%3A%3E2021&sort=publication_date%3Adesc&per-page=30&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `sarajevo` · `wave4_science_openalex` · https://api.openalex.org/works?search=Sarajevo+%28%22air+pollution%22+OR+%22PM2.5%22+OR+%22heating%22+OR+%22governance%22+OR+%22municipality%22%29&filter=publication_year%3A%3E2014&sort=cited_by_count%3Adesc&per-page=35&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `sarajevo` · `wave4_science_openalex` · https://api.openalex.org/works?search=Sarajevo+%28%22air+pollution%22+OR+%22PM2.5%22+OR+%22heating%22+OR+%22governance%22+OR+%22municipality%22%29&filter=publication_year%3A%3E2021&sort=publication_date%3Adesc&per-page=30&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `sarajevo` · `wave4_science_openalex` · https://api.openalex.org/works?filter=authorships.institutions.id%3AI104817121%2Cgrants.funder%3AF4320320300%7CF4320338335%2Cpublication_year%3A%3E2019&sort=cited_by_count%3Adesc&per-page=25&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cgrants%2Cconcepts%2Clanguage&mailto=urbanlab-research%40svemir.local
- `sarajevo` · `wave4_xs_3d_osm` · https://overpass-api.de/api/interpreter
- `travnik` · `osm_economic_pois` · https://overpass-api.de/api/interpreter
- `travnik` · `wave4_science_openalex` · https://api.openalex.org/works?search=Travnik+%28%22Bosnia%22+OR+%22Herzegovina%22+OR+%22urban%22+OR+%22economy%22+OR+%22tourism%22+OR+%22heritage%22+OR+%22municipality%22+OR+%22industry%22%29&filter=publication_year%3A%3E2014&sort=cited_by_count%3Adesc&per-page=35&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `travnik` · `wave4_science_openalex` · https://api.openalex.org/works?search=Travnik+%28%22Bosnia%22+OR+%22Herzegovina%22+OR+%22urban%22+OR+%22economy%22+OR+%22tourism%22+OR+%22heritage%22+OR+%22municipality%22+OR+%22industry%22%29&filter=publication_year%3A%3E2021&sort=publication_date%3Adesc&per-page=30&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `travnik` · `wave4_science_openalex` · https://api.openalex.org/works?search=Travnik+%28%22Bosnia%22+AND+%28%22air%22+OR+%22environment%22+OR+%22education%22+OR+%22development%22+OR+%22Vlasic%22%29%29&filter=publication_year%3A%3E2014&sort=cited_by_count%3Adesc&per-page=35&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `travnik` · `wave4_science_openalex` · https://api.openalex.org/works?search=Travnik+%28%22Bosnia%22+AND+%28%22air%22+OR+%22environment%22+OR+%22education%22+OR+%22development%22+OR+%22Vlasic%22%29%29&filter=publication_year%3A%3E2021&sort=publication_date%3Adesc&per-page=30&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `travnik` · `wave4_science_openalex` · https://api.openalex.org/works?filter=authorships.institutions.id%3AI2802424043%2Cgrants.funder%3AF4320320300%7CF4320338335%2Cpublication_year%3A%3E2019&sort=cited_by_count%3Adesc&per-page=25&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cgrants%2Cconcepts%2Clanguage&mailto=urbanlab-research%40svemir.local
- `zagreb` · `osm_economic_pois` · https://overpass-api.de/api/interpreter
- `zagreb` · `osm_economic_pois` · https://lz4.overpass-api.de/api/interpreter
- `zagreb` · `wave4_science_openalex` · https://api.openalex.org/works?search=Zagreb+%28%22urban%22+OR+%22real+estate%22+OR+%22housing%22+OR+%22economy%22+OR+%22transport%22+OR+%22planning%22%29&filter=publication_year%3A%3E2014&sort=cited_by_count%3Adesc&per-page=35&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `zagreb` · `wave4_science_openalex` · https://api.openalex.org/works?search=Zagreb+%28%22urban%22+OR+%22real+estate%22+OR+%22housing%22+OR+%22economy%22+OR+%22transport%22+OR+%22planning%22%29&filter=publication_year%3A%3E2021&sort=publication_date%3Adesc&per-page=30&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `zagreb` · `wave4_science_openalex` · https://api.openalex.org/works?search=Zagreb+%28%22earthquake%22+OR+%22gentrification%22+OR+%22tourism%22+OR+%22air+quality%22+OR+%22municipality%22%29&filter=publication_year%3A%3E2014&sort=cited_by_count%3Adesc&per-page=35&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `zagreb` · `wave4_science_openalex` · https://api.openalex.org/works?search=Zagreb+%28%22earthquake%22+OR+%22gentrification%22+OR+%22tourism%22+OR+%22air+quality%22+OR+%22municipality%22%29&filter=publication_year%3A%3E2021&sort=publication_date%3Adesc&per-page=30&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cauthorships%2Cconcepts%2Ctopics%2Cgrants%2Clanguage%2Cabstract_inverted_index&mailto=urbanlab-research%40svemir.local
- `zagreb` · `wave4_science_openalex` · https://api.openalex.org/works?filter=authorships.institutions.id%3AI181343428%2Cgrants.funder%3AF4320320300%7CF4320338335%2Cpublication_year%3A%3E2019&sort=cited_by_count%3Adesc&per-page=25&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cpublication_date%2Ctype%2Ccited_by_count%2Copen_access%2Cprimary_location%2Cgrants%2Cconcepts%2Clanguage&mailto=urbanlab-research%40svemir.local

### mrezni timeout (19)

- `beograd` · `wave4_xs_3d_osm` · https://overpass.kumi.systems/api/interpreter
- `beograd` · `wave4_xs_3d_osm` · https://overpass-api.de/api/interpreter
- `beograd` · `wave4_xs_3d_osm` · https://overpass.kumi.systems/api/interpreter
- `common` · `wave4_rzs_permits` · https://opendata.stat.gov.rs/data/WcfJsonRestService.Service1.svc/dataset/050204IND01/1/json
- `common` · `wave5_serbia_permits` · https://opendata.stat.gov.rs/data/WcfJsonRestService.Service1.svc/dataset/050202IND01/1/csv
- `common` · `wave5_serbia_permits` · https://opendata.stat.gov.rs/data/WcfJsonRestService.Service1.svc/dataset/050204IND01/1/csv
- `novi_pazar` · `osm_economic_pois` · https://overpass-api.de/api/interpreter
- `novi_pazar` · `osm_economic_pois` · https://overpass.private.coffee/api/interpreter
- `novi_pazar` · `wave4_xs_3d_osm` · https://overpass-api.de/api/interpreter
- `novi_pazar` · `wave4_xs_3d_osm` · https://overpass-api.de/api/interpreter
- `novi_pazar` · `wave4_xs_3d_osm` · https://overpass.kumi.systems/api/interpreter
- `sarajevo` · `osm_economic_pois` · https://overpass-api.de/api/interpreter
- `sarajevo` · `osm_economic_pois` · https://overpass.private.coffee/api/interpreter
- `sarajevo` · `wave4_xs_3d_osm` · https://overpass.kumi.systems/api/interpreter
- `sarajevo` · `wave4_xs_3d_osm` · https://overpass-api.de/api/interpreter
- `sarajevo` · `wave4_xs_3d_osm` · https://overpass.kumi.systems/api/interpreter
- `travnik` · `osm_economic_pois` · https://overpass.private.coffee/api/interpreter
- `zagreb` · `osm_economic_pois` · https://overpass.kumi.systems/api/interpreter
- `zagreb` · `osm_economic_pois` · https://overpass.private.coffee/api/interpreter

### greska u skripti (AttributeError) (17)

- `common` · `wave2_xl` · https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/nama_10r_3gdp?format=JSON&lang=EN&unit=MIO_EUR&unit=EUR_HAB&unit=PPS_EU27_2020_HAB&geo=HR050&geo=HR065&geo=HR064&geo=HR027&geo=HR028&geo=RS110&geo=RS122&geo=RS127&geo=RS215&geo=RS214&geo=RS226&sinceTimePeriod=2018
- `common` · `wave2_xl` · https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/nrg_pc_205?format=JSON&lang=EN&currency=EUR&unit=KWH&nrg_cons=MWH20-499&nrg_cons=MWH_LT20&tax=X_TAX&tax=X_VAT&tax=I_TAX&geo=HR&geo=RS&geo=BA&sinceTimePeriod=2021
- `common` · `wave2_xl` · https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/nrg_pc_203?format=JSON&lang=EN&currency=EUR&unit=KWH&nrg_cons=GJ_LT1000&nrg_cons=GJ1000-9999&tax=X_VAT&tax=I_TAX&geo=HR&geo=RS&geo=BA&sinceTimePeriod=2021
- `common` · `wave2_xl` · https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/urb_lpop1?format=JSON&lang=EN&cities=HR001F&cities=RS001F&cities=HR001C&cities=RS001C&sinceTimePeriod=2015
- `common` · `wave2_xl` · https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/urb_ctour?format=JSON&lang=EN&cities=HR001C&cities=RS001C&cities=HR001F&cities=RS001F&sinceTimePeriod=2018
- `common` · `wave2_xl` · https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/urb_ctran?format=JSON&lang=EN&cities=HR001C&cities=RS001C&sinceTimePeriod=2018
- `common` · `wave2_xl` · https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/tour_occ_nin2?format=JSON&lang=EN&c_resid=TOTAL&c_resid=FOR&unit=NR&nace_r2=I551-I553&geo=HR05&geo=HR06&geo=RS11&geo=RS21&geo=RS12&sinceTimePeriod=2019
- `common` · `wave2_xl` · https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/earn_mw_cur?format=JSON&lang=EN&currency=EUR&geo=HR&geo=RS&sinceTimePeriod=2020
- `common` · `wave2_xl` · https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/avia_paoa?format=JSON&lang=EN&unit=PAS&tra_meas=PAS_CRD&schedule=TOT&tra_cov=TOTAL&rep_airp=HR_LDZA&rep_airp=RS_LYBE&sinceTimePeriod=2019
- `common` · `wave2_xl` · https://api.worldbank.org/v2/country/SRB;HRV;BIH/indicator/BX.TRF.PWKR.DT.GD.ZS?format=json&date=2015:2025&per_page=200
- `common` · `wave2_xl` · https://api.worldbank.org/v2/country/SRB;HRV;BIH/indicator/NE.TRD.GNFS.ZS?format=json&date=2015:2025&per_page=200
- `common` · `wave2_xl` · https://api.worldbank.org/v2/country/SRB;HRV;BIH/indicator/BX.KLT.DINV.WD.GD.ZS?format=json&date=2015:2025&per_page=200
- `common` · `wave2_xl` · https://api.worldbank.org/v2/country/SRB;HRV;BIH/indicator/NV.AGR.TOTL.ZS?format=json&date=2015:2025&per_page=200
- `common` · `wave2_xl` · https://api.worldbank.org/v2/country/SRB;HRV;BIH/indicator/NV.IND.TOTL.ZS?format=json&date=2015:2025&per_page=200
- `common` · `wave2_xl` · https://api.worldbank.org/v2/country/SRB;HRV;BIH/indicator/NV.SRV.TOTL.ZS?format=json&date=2015:2025&per_page=200
- `common` · `wave2_xl` · https://api.worldbank.org/v2/country/SRB;HRV;BIH/indicator/SP.URB.TOTL.IN.ZS?format=json&date=2015:2025&per_page=200
- `common` · `wave2_xl` · https://api.worldbank.org/v2/country/SRB;HRV;BIH/indicator/NE.EXP.GNFS.ZS?format=json&date=2015:2025&per_page=200

### HTTP 404 (adresa ne postoji) (6)

- `common` · `ippfbih_meta` · https://metapodaci.ippfbih.gov.ba/srv/api/records?any=Sarajevo
- `common` · `wave2_l` · https://popispoljoprivrede.stat.gov.rs/sr-Latn/rezultati/
- `sarajevo` · `wave2_l_hinterland` · https://fzs.ba/Podaci/KantBr4.pdf
- `sarajevo` · `wave4_news_rss` · https://www.indikator.ba/index.php?format=feed&type=rss
- `travnik` · `wave2_l_fiscal` · https://sbk-ksb.gov.ba/hr/dokumenti/budzet-proracun.html
- `zagreb` · `wave4_news_rss` · https://lidermedia.hr/rss/

### HTTP 5xx (greska servera) (6)

- `beograd` · `wave4_xs_3d_osm` · https://maps.mail.ru/osm/tools/overpass/api/interpreter
- `common` · `wave4_elections_bih` · https://www.izbori.ba/api_2018/race5_electoralunit/WebResult_2024MUNIP1_2026_2_11_13_38_50/1
- `common` · `wave4_elections_bih` · https://www.izbori.ba/api_2018/race9_electoralunit/WebResult_2024MUNIP1_2026_2_11_13_38_50/1
- `novi_pazar` · `wave4_xs_3d_osm` · https://maps.mail.ru/osm/tools/overpass/api/interpreter
- `novi_pazar` · `wave4_xs_3d_osm` · https://maps.mail.ru/osm/tools/overpass/api/interpreter
- `travnik` · `wave4_xs_3d_osm` · https://maps.mail.ru/osm/tools/overpass/api/interpreter

### greska u skripti (UnicodeEncodeError) (3)

- `common` · `rzs_agri2023_tables` · https://popispoljoprivrede.stat.gov.rs/media/31116/tabela-42_košnice_cir.xlsx
- `common` · `rzs_agri2023_tables` · https://popispoljoprivrede.stat.gov.rs/media/31161/табела-43-живина-по-врстама-на-дан-30-септембра-2023.xlsx
- `common` · `wave2_l_commuting` · https://popis2022.stat.gov.rs/media/31442/dnevne_migracije_učenika_i_studenata_po_polu_i_tipu_naselja.xlsx

### HTTP 429 (ogranicenje stope) (3)

- `sarajevo` · `wave4_news_gdelt` · https://api.gdeltproject.org/api/v2/doc/doc?query=Sarajevo+%28economy+OR+urban+OR+air+OR+pollution+OR+infrastructure+OR+investment%29&mode=artlist&maxrecords=40&timespan=3m&format=json
- `travnik` · `wave4_news_gdelt` · https://api.gdeltproject.org/api/v2/doc/doc?query=Travnik+%28Bosnia+OR+economy+OR+investment+OR+road+OR+municipality+OR+tourism%29&mode=artlist&maxrecords=40&timespan=3m&format=json
- `travnik` · `wave4_news_gdelt` · https://api.gdeltproject.org/api/v2/doc/doc?query=Travnik+%28Bosnia+OR+economy+OR+investment+OR+road+OR+tourism%29&mode=artlist&maxrecords=40&timespan=3m&format=json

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
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/wave4/procurement_bih/ejn_awards_sarajevo_ilidza_p0.json", "manifest": 85409, "disk": 85194}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/wave4/procurement_bih/ejn_awards_travnik_all_p0.json", "manifest": 86884, "disk": 86666}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/wave4/science/title_sarajevo_cited_by_count_68.json", "manifest": 696377, "disk": 823001}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/wave4/science/title_sarajevo_publication_date_68.json", "manifest": 469390, "disk": 525605}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/raw/wave5/procurement/ted_v3_awards_zg_srb_bih.json", "manifest": 575, "disk": 8061449}
