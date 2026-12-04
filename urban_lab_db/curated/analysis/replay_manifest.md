# Replay manifest.jsonl — uzorak

Pokrenuto: 2026-12-04T22:46:18.949614+00:00 · ciljeva provereno: 12/452 · ok (SHA+bytes): 3 · razlikuje se: 4 · greska: 5 · tokova bez fajla preskoceno: 2

- `greska` · urban_lab_db/raw/wave4/science/collab_zagreb_novi_pazar.json · HTTPError: HTTP Error 429: Too Many Requests · https://api.openalex.org/works?filter=authorships.institutions.id%3AI181343428%2Cauthorships.institutions.id%3AI20705691
- `razlikuje_se` · urban_lab_db/raw/wave4/procurement_bih/ejn_awards_travnik_all_p1.json · 200 sha_ok=False bytes_ok=False · https://open.ejn.gov.ba/Awards?%24filter=contains%28ContractingAuthorityCityName%2C%27TRAVNIK%27%29%20and%20ContractDate
- `greska` · urban_lab_db/raw/wave4/science/title_travnik_publication_date_0.json · HTTPError: HTTP Error 429: Too Many Requests · https://api.openalex.org/works?filter=title.search%3ATravnik%2Cpublication_year%3A%3E2010&sort=publication_date%3Adesc&p
- `razlikuje_se` · urban_lab_db/raw/travnik/opcina_travnik_budzet_page.html · 200 sha_ok=False bytes_ok=False · https://opcinatravnik.com.ba/ba/dokumenti/budzet-2
- `razlikuje_se` · urban_lab_db/raw/wave4/procurement_bih/ejn_awards_sarajevo_ilidza_p2.json · 200 sha_ok=False bytes_ok=False · https://open.ejn.gov.ba/Awards?%24filter=contains%28ContractingAuthorityCityName%2C%27ILID%27%29%20and%20ContractDate%20
- `greska` · urban_lab_db/raw/wave2_xl/wb_forest_area_pct.json · TimeoutError: The read operation timed out · https://api.worldbank.org/v2/country/SRB;HRV;BIH/indicator/AG.LND.FRST.ZS?format=json&date=2015:2025&per_page=200
- `greska` · urban_lab_db/raw/wave4/science/works_about_novi_pazar_env_gov_recent_2022_2026.json · HTTPError: HTTP Error 429: Too Many Requests · https://api.openalex.org/works?search=%22Novi+Pazar%22+%28%22air%22+OR+%22environment%22+OR+%22education%22+OR+%22politi
- `razlikuje_se` · urban_lab_db/raw/wave4/procurement_bih/ejn_awards_travnik_all_p5.json · 200 sha_ok=False bytes_ok=False · https://open.ejn.gov.ba/Awards?%24filter=contains%28ContractingAuthorityCityName%2C%27TRAVNIK%27%29%20and%20ContractDate
- `greska` · urban_lab_db/raw/wave4/news/gdelt_artlist_sarajevo.json · HTTPError: HTTP Error 429: Too Many Requests · https://api.gdeltproject.org/api/v2/doc/doc?query=Sarajevo+%28economy+OR+urban+OR+air+OR+pollution+OR+infrastructure+OR+
