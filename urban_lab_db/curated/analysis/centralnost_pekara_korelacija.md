# Centralnost x pekare — K56 (sveži krug 32, 2026-12-05)

Otvoreno pitanje 3 iz `literatura/10-sinteza-ekonomija-grada.md` §5 (teza 5, Sevtsuk 2014, 01 B2 [P]): da li se maloprodaja (pekara kao marker) grupiše uz mrežu/centralnost, a ne samo uz gustinu.

**Operacionalizacija:** u bazi nema betweenness-a ulične mreže, pa je centralnost aproksimirana udaljenošću od CBD (isti pokazatelj kao prstenovi projekta). Izvor: `osm_pois` tabela (`urban_lab_5cities_v4.sqlite`, 77 330 POI, read-only) + `osm_5cities_centrality_v2.csv`. Bez preuzimanja — manifest nepromenjen.

## Rezultati po gradu (Spearman rho, udeo pekara u svim POI po pojasevima/prstenovima od CBD)

| grad | pekara / POI | pojasevi rho (p) | prstenovi rho (p) | udeo pekara u 0–1 km | gradijent |
|---|---|---|---|---|---|
| beograd | 575 / 33388 | -0.7912 (0.000107) | -1.0 (0.0) | 0.1287 | negativan (grupisanje u centru) |
| novi_pazar | 9 / 1031 | 0.0051 (0.985291) | 0.1118 (0.873844) | 0.0 | slab/bez naznacenog gradijenta |
| sarajevo | 134 / 8876 | -0.7345 (0.000715) | -0.9 (0.037339) | 0.1791 | negativan (grupisanje u centru) |
| travnik | 26 / 1844 | 0.2181 (0.424092) | -0.0513 (0.942115) | 0.2692 | slab/bez naznacenog gradijenta |
| zagreb | 426 / 32191 | 0.0529 (0.848478) | -0.7 (0.219992) | 0.115 | slab/bez naznacenog gradijenta |

**Skupno (25 prstenova, 5 gradova):** Spearman rho = -0.441 (p = 0.026366), Pearson r = -0.2838 (p = 0.171084), n = 25.

## Tumačenje

- Negativan gradijent (pekara procentualno više u centru nego na periferiji): beograd, sarajevo.
- Kod gradova sa slabim gradijentom (npr. Novi Pazar: samo 9 pekara u bazi, 0 u prstenu 0–1 km) rezultat je osetljiv na mali broj — vidi `centralnost_pekara_korelacija.csv` po pojasevima.
- Razlika u broju pekara baze i `s_scale_bakeries_markets_5cities.geojson` (npr. NP 9 vs 21): geojson je wave2 geofabrik upit šireg obuhvata; baza `osm_pois` je kanon.
- Ograničenje: bez betweenness-a mreže ovo je aproksimacija „centralnosti kao udaljenosti od CBD“; pravi Sevtsukov efekat mreže zahteva ulični graf (naredni krug, ako se preuzme OSM putna mreža).

Izlaz: `centralnost_pekara_korelacija.csv` (po pojasevima), `.json` (svi koeficijenti), ovaj `.md`. Skripta: `scripts/84_centralnost_pekara_korelacija.py`.
