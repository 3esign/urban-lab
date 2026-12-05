# Replay — permanentne greške (precrtano)

Alat: 76_replay_permanentne.py · pokrenuto: 2026-12-05T01:41:44+00:00 · permanentnih: 10 · otvorenih gresaka: 0

Fajlovi su vec u raw/ (ok redovi u manifest.jsonl, SHA zapisan). greska_permanentna = endpoint vise ne odgovara; ciljevi ne ulaze vise u retry.

## `urban_lab_db/raw/novi_pazar/ugovori/jnportal_contracts_np_2018_2021_all.json`

- url: https://jnportal.ujn.gov.rs/api/searchgrid/VContractRegisterPublic/get?filter=%5B%5B%22CAIdentificationNumber%22%2C%20%22%3D%22%2C%20%22104004496%22%5D%2C%20%22and%22%2C%20%5B%22ContractDate%22%2C%20%22%3E%3D%22%2C%20%222018-01-01T00%3A00%3A00%22%5D%2C%20%22and%22%2C%20%5B%22ContractDate%22%2C%20%22%3C%22%2C%20%222021-01-01T00%3A00%3A00%22%5D%5D&userToken=<guid>
- grad/sloj: novi_pazar / nabavke_ugovori_jnportal
- prethodna greska: HTTPError: HTTP Error 401: Unauthorized
- sonda (2026-12-05T01:41:22+00:00): `{"http": 401}` · origin: `{"http": 200}`
- razlog: jnportal.ujn.gov.rs (2026-12-05): searchgrid API zahteva vazeci userToken (sesiju prijavljenog korisnika); placeholder <guid> vraca 401 Unauthorized pri svakom pokusaju (krug 40 retry, ponovljeno i ovom sondom). Anonimni replay nije moguc; podaci su vec u raw/ (ok red u manifestu).

## `urban_lab_db/raw/novi_pazar/ugovori/jnportal_contracts_np_svi_p0001.json`

- url: https://jnportal.ujn.gov.rs/api/searchgrid/VContractRegisterPublic/get?take=500&skip=100&userToken=%3Cguid%3E&filter=%5B%5B%22CAIdentificationNumber%22%2C+%22%3D%22%2C+%22104004496%22%5D%5D
- grad/sloj: novi_pazar / nabavke_ugovori_jnportal
- prethodna greska: HTTPError: HTTP Error 401: Unauthorized
- sonda (2026-12-05T01:41:23+00:00): `{"http": 401}` · origin: `{"http": 200}`
- razlog: jnportal.ujn.gov.rs (2026-12-05): isti 401 kao gornji — API trazi vazeci userToken; bez prijave nema replay-a. Stranice p0001-p0003 su vec u raw/ (ok redovi).

## `urban_lab_db/raw/novi_pazar/ugovori/jnportal_contracts_np_svi_p0002.json`

- url: https://jnportal.ujn.gov.rs/api/searchgrid/VContractRegisterPublic/get?take=500&skip=200&userToken=%3Cguid%3E&filter=%5B%5B%22CAIdentificationNumber%22%2C+%22%3D%22%2C+%22104004496%22%5D%5D
- grad/sloj: novi_pazar / nabavke_ugovori_jnportal
- prethodna greska: HTTPError: HTTP Error 401: Unauthorized
- sonda (2026-12-05T01:41:23+00:00): `{"http": 401}` · origin: `{"http": 200}`
- razlog: jnportal.ujn.gov.rs (2026-12-05): isti 401 kao gornji — API trazi vazeci userToken; bez prijave nema replay-a. Stranica p0002 je vec u raw/ (ok red).

## `urban_lab_db/raw/novi_pazar/ugovori/jnportal_contracts_np_svi_p0003.json`

- url: https://jnportal.ujn.gov.rs/api/searchgrid/VContractRegisterPublic/get?take=500&skip=300&userToken=%3Cguid%3E&filter=%5B%5B%22CAIdentificationNumber%22%2C+%22%3D%22%2C+%22104004496%22%5D%5D
- grad/sloj: novi_pazar / nabavke_ugovori_jnportal
- prethodna greska: HTTPError: HTTP Error 401: Unauthorized
- sonda (2026-12-05T01:41:24+00:00): `{"http": 401}` · origin: `{"http": 200}`
- razlog: jnportal.ujn.gov.rs (2026-12-05): isti 401 kao gornji — API trazi vazeci userToken; bez prijave nema replay-a. Stranica p0003 je vec u raw/ (ok red).

## `urban_lab_db/raw/sarajevo/ippfbih_records_sarajevo.json`

- url: https://metapodaci.ippfbih.gov.ba/srv/api/records?any=Sarajevo
- grad/sloj: common / ippfbih_meta
- prethodna greska: HTTPError: HTTP Error 404: 
- sonda (2026-12-05T01:41:25+00:00): `{"http": 404}` · origin: `{"http": 200}`
- razlog: metapodaci.ippfbih.gov.ba (2026-12-05): /srv/api/records?any=Sarajevo sada vraca 404 — putanja kataloga je promenjena na serveru. Alternativni /srv/eng/q?... vec postoji u manifestu (ok red, 200); fajl je sacuvan u raw/.

## `urban_lab_db/raw/wave2_l/fzs_zdk_kantbr4.pdf`

- url: https://fzs.ba/Podaci/KantBr4.pdf
- grad/sloj: sarajevo / wave2_l_hinterland
- prethodna greska: HTTPError: HTTP Error 404: Not Found
- sonda (2026-12-05T01:41:26+00:00): `{"http": 404}` · origin: `{"http": 200}`
- razlog: fzs.ba (2026-12-05): /Podaci/KantBr4.pdf vraca 404 Not Found — fajl je uklonjen ili premesten (sajt radi, root 200). PDF je vec u raw/ (ok red u manifestu, SHA zapisan).

## `urban_lab_db/raw/wave2_l/rzs_popis_poljoprivrede_2023.html`

- url: https://popispoljoprivrede.stat.gov.rs/sr-Latn/rezultati/
- grad/sloj: common / wave2_l
- prethodna greska: HTTPError: HTTP Error 404: Not Found
- sonda (2026-12-05T01:41:27+00:00): `{"http": 404}` · origin: `{"http": 200}`
- razlog: popispoljoprivrede.stat.gov.rs (2026-12-05): stranica /sr-Latn/rezultati/ vraca 404. Rezultati popisa su vec preuzeti (2 ok reda u manifestu za ovaj skup); HTML stranica je kesirana u raw/.

## `urban_lab_db/raw/wave2_xl/eurostat_avia_paoa.json`

- url: https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/avia_paoa?format=JSON&lang=EN&unit=PAS&tra_meas=PAS_CRD&geo=HR&geo=RS&sinceTimePeriod=2019
- grad/sloj: common / wave2_xl_eurostat
- prethodna greska: HTTPError: HTTP Error 413: Request Entity Too Large
- sonda (2026-12-05T01:41:28+00:00): `{"http": 413}` · origin: `{"http": 200}`
- razlog: Eurostat dissemination API (2026-12-05): zahtev sa vise geo + celim periodom prelazi limit servera — u replayu (krug 40) 413 Request Entity Too Large, sonda 2026-12-05 takodje ne uspeva (timeout pri citanju). Fajl je vec u raw/ (ok red); manji upit prolazi ali daje drugi sadrzaj.

## `urban_lab_db/raw/wave5/procurement/ted_v3_awards_zg_srb_bih.json`

- url: https://api.ted.europa.eu/v3/notices/search
- grad/sloj: common / wave5_procurement
- prethodna greska: HTTPError: HTTP Error 405: Method Not Allowed
- sonda (2026-12-05T01:41:29+00:00): `{"http": 405}` · origin: `{"http": 200}`
- razlog: api.ted.europa.eu (2026-12-05): /v3/notices/search odbija replay zahtev sa 405 Method Not Allowed (endpoint je POST-only sa JSON telom; GET varijanta koju replay bez tela salje je neispravna). Nalogi su vec preuzeti POST-om (ok redovi u manifestu) i sacuvani u raw/.

## `urban_lab_db/raw/wave5/serbia_permits/rzs_permits_dwellings.csv`

- url: https://opendata.stat.gov.rs/data/WcfJsonRestService.Service1.svc/dataset/050204IND01/1/csv
- grad/sloj: common / wave5_serbia_permits
- prethodna greska: TimeoutError: The read operation timed out
- sonda (2026-12-05T01:41:44+00:00): `{"greska": "TimeoutError: The read operation timed out"}`
- razlog: opendata.stat.gov.rs (2026-12-05): WCF dataset 050204IND01 (csv) ne odgovara — timeout i sa duzim rokom (krug 40 retry + ova sonda). Drugi dataseti istog servisa odgovaraju (npr. 050202IND01), pa je u pitanju taj dataset, ne ceo servis. CSV je vec u raw/ (ok red).

