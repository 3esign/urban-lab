# Sonde licenci - krug 43 (F3n43, 2026-12-05)

Alat `scripts/78_probe_licenci_krug43.py`. Cilj: za zapise 'procitano-bez-licence' potraziti izricitu licencu preko portala otvorenih podataka (data.gov.rs) i direktnih stranica izvora.

Zapisa u registru: 49 | potvrdjeno: 38 | procitano-bez-licence: 11

## Promene statusa

| Host | Novi status | Licenca |
|---|---|---|
| open.ejn.gov.ba | procitano-bez-licence | nepotvrdjeno |
| gis.stat.gov.rs | procitano-bez-licence | nepotvrdjeno |
| fzs.ba; www.fzs.ba | procitano-bez-licence | nema izricite licence; samo zahtev za navodjenje izvora |
| mf.ks.gov.ba | procitano-bez-licence | nema izricite licence; samo napomena o autorskom pravu |
| zpr.ks.gov.ba | procitano-bez-licence | nema izricite licence; samo napomena o autorskom pravu |
| opcinatravnik.com.ba | procitano-bez-licence | nije navedena |
| www.novipazar.rs | procitano-bez-licence | nije nadjena na sajtu; budzeti 2019-2024 jesu na data.gov.rs pod licencom portala (sodl), budzet 2026 PDF nije |
| www.biznisinfo.ba | procitano-bez-licence | sva prava pridrzana (Agencija Number One, Sarajevo) |
| tntportal.ba | procitano-bez-licence | nije navedena |
| travnik-grad.info | procitano-bez-licence | sva prava zadrzana (podnozje) |

## Sonde

| Host | Sonda | Status | Nalaz |
|---|---|---|---|
| open.ejn.gov.ba | dgrs-datasets-q `https://data.gov.rs/api/1/datasets/?q=javne%20nabavke&page_size=30` | 200 |  |
| open.ejn.gov.ba | swagger-info `https://open.ejn.gov.ba/docs` | 200 |  |
| gis.stat.gov.rs | opendata-korijen `https://opendata.stat.gov.rs/` | 200 |  |
| gis.stat.gov.rs | gis-rest-katalog `https://gis.stat.gov.rs/server/rest/services?f=json` | 200 |  |
| gis.stat.gov.rs | stat-korijen `https://www.stat.gov.rs/sr-Latn/` | 200 |  |
| fzs.ba; www.fzs.ba | dgrs-datasets-q `https://data.gov.rs/api/1/datasets/?q=zavod%20za%20statistiku&page_siz` | 200 |  |
| fzs.ba; www.fzs.ba | otvoreni-podaci `https://www.fzs.ba/otvoreni-podaci` | 404 |  |
| fzs.ba; www.fzs.ba | korijen `https://www.fzs.ba/` | 200 |  |
| mf.ks.gov.ba | dgrs-datasets-q `https://data.gov.rs/api/1/datasets/?q=kanton%20sarajevo&page_size=30` | 200 |  |
| mf.ks.gov.ba | otvoreni-podaci `https://mf.ks.gov.ba/otvoreni-podaci` | 404 |  |
| mf.ks.gov.ba | korijen `https://mf.ks.gov.ba/` | 200 |  |
| zpr.ks.gov.ba | dgrs-datasets-q `https://data.gov.rs/api/1/datasets/?q=kanton%20sarajevo&page_size=30` | 200 |  |
| zpr.ks.gov.ba | otvoreni-podaci `https://zpr.ks.gov.ba/otvoreni-podaci` | 404 |  |
| zpr.ks.gov.ba | korijen `https://zpr.ks.gov.ba/` | 200 |  |
| opcinatravnik.com.ba | dgrs-datasets-q `https://data.gov.rs/api/1/datasets/?q=travnik&page_size=30` | 200 |  |
| opcinatravnik.com.ba | otvoreni-podaci `https://opcinatravnik.com.ba/otvoreni-podaci` | 302 |  |
| opcinatravnik.com.ba | uslovi `https://opcinatravnik.com.ba/uslovi-koristenja` | 302 |  |
| opcinatravnik.com.ba | korijen `https://opcinatravnik.com.ba/` | 200 |  |
| www.novipazar.rs | dgrs-datasets-q `https://data.gov.rs/api/1/datasets/?q=novi%20pazar&page_size=100` | 200 |  |
| www.novipazar.rs | dgrs-org-slug `https://data.gov.rs/api/1/organizations/grad-novi-pazar/` | 200 |  |
| www.novipazar.rs | dgrs-datasets-org `https://data.gov.rs/api/1/datasets/?organization=grad-novi-pazar&page_` | 400 |  |
| www.novipazar.rs | dgrs-datasets-orgid `https://data.gov.rs/api/1/datasets/?organization=5c8124e3cbe3c8656e506` | 200 | {'sodl': 67} |
| www.biznisinfo.ba | uslovi `https://www.biznisinfo.ba/uslovi-koristenja` | 404 |  |
| www.biznisinfo.ba | o-nama `https://www.biznisinfo.ba/o-nama` | 404 |  |
| www.biznisinfo.ba | korijen `https://www.biznisinfo.ba/` | 200 |  |
| tntportal.ba | impressum `https://tntportal.ba/impressum` | 200 |  |
| tntportal.ba | uslovi `https://tntportal.ba/uslovi-koristenja` | 200 |  |
| tntportal.ba | korijen `https://tntportal.ba/` | 200 |  |
| travnik-grad.info | impressum `https://travnik-grad.info/impressum` | 404 |  |
| travnik-grad.info | uslovi `https://travnik-grad.info/uslovi` | 404 |  |
| travnik-grad.info | korijen `https://travnik-grad.info/` | 200 | tle="Travnik-grad.info"><span>Travnik-grad.info</span></a>. All rights reserved.<br>Theme: <a href="https://themegrill.com/themes/colormag" target="_blank" title="ColorMag" rel="no |
