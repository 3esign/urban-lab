# LVC analiza BG/NP — K57 (svezi krug 33): povrat vrednosti zemljista (OP4, teza 9)

Datum: 2026-12-05 · Sesija: c1795903849537sm4w · Izvori: `bg_np_property_tax_zones_gis_2026.csv` (zone+cene, Sl. list BG 82/2025, Sl. list NP 14/2025) + `fiscal_budgets_2025_2026.csv` (budzeti 2026). Bez preuzimanja — manifest nepromenjen.

## Metrike po gradu (2026)

| metrika | Beograd | Novi Pazar |
|---|---|---|
| zona / povrsina (km2) | 14 / 3593.79 | 7 / 786.28 |
| vrednost zemljista ukupno (mld EUR) | 199.7 | 39.1 |
| — od toga gradjevinsko (mld EUR) | 189.6 | 38.1 |
| prosecna cena zemljista (EUR/m2) | 55.55 | 49.70 |
| gradijent cene gradj. zemljista (max/min) | 82.7x (689 -> 8.33 EUR/m2) | 10.4x (327 -> 31.32 EUR/m2) |
| prihod poreza na nekretnine (mln EUR) | 195.6 | 3.8 |
| udeo poreza u budzetu (%) | 11.14 | 8.57 |
| porez per capita (EUR) | 116.30 | 36.04 |
| efektivna stopa na vrednost zemljista (%) | 0.098 | 0.010 |
| LVC payback (godina) | 1021.0 | 10160.0 |

## Zakljucci

1. BG: vrednost zemljista zona ~199.7 mld EUR (gradjevinsko 189.6 mld), NP ~39.1 mld EUR (gradjevinsko 38.1 mld) — BG ima ~5.1x vecu bazu vrednosti zemljista po administrativnoj teritoriji, ali NP ima VECU vrednost zemljista per capita (366164 EUR/stan vs 118742 u BG — NP ima mnogo vise ruralnog zemljista nize cene po stanovniku).
2. Efektivna godisnja stopa poreza na vrednost zemljista (gornja granica — osnovica obuhvata i objekte): BG 0.098% (payback 1021 god), NP 0.010% (payback 10160 god) — BG 'hvata' ~10.0x veci udeo vrednosti zemljista godisnje od NP (visa efektivna stopa, iako je osnovica slicna).
3. Porez na nekretnine ucestvuje u budzetu: BG 11.1% vs NP 8.6%; per capita BG 116 EUR vs NP 36 EUR (~3.2x vise u BG — posledica vise efektivne stope, jer je vrednost zemljista per capita u NP zapravo veca).
4. Bid-rent gradijent cene gradjevinskog zemljista: BG 83x (Prva ekstra zona 689 EUR/m2 vs Osma zona 8.33 EUR/m2), NP 10.4x (I zona 327 vs VII zona 31 EUR/m2) — gradijent jaci u BG, saglasno sa tezom 1 (veci grad, visi nivo i jaci gradijent).
5. Ogranicenja: cene su zvanicne prosecne poreske osnovice (ne trzisne); povrsine zona su cele administrativne povrsine (ukljucujuci poljoprivredno/sumsko zemljiste nize cene); porez na nekretnine se placa na objektima i zemljistu, pa je efektivna stopa na samo zemljiste niza od izracunate. ZA/SA/TR nemaju digitalizovane zone (OP2 ostaje otvoren).

## Fajlovi

- `lvc_analiza_bg_np_zone.csv` — vrednost zemljista po zonama (21 red)
- `lvc_analiza_bg_np.csv` — summary po gradu
- `lvc_analiza_bg_np.json` — kompletan rezultat
- skripta: `scripts/85_lvc_analiza_bg_np.py` (stdlib only, deterministicka)

