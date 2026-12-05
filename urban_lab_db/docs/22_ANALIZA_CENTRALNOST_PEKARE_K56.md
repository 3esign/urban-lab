# 22 — Analiza K56 (sveži krug 32): centralnost × pekare (otvoreno pitanje 3 iz sinteze)

Datum: 05.12.2026 · Sesija: c1795903849537sm4w · Faza iz cilja: analiza po otvorenim pitanjima fajla `literatura/10` (posle K55 sinteze)

## Šta je urađeno

1. **Zatvoreno otvoreno pitanje 3** iz `literatura/10-sinteza-ekonomija-grada.md` §5 (teza 5 — Sevtsuk 2014, 01 B2 [P]: grupisanje maloprodaje uz mrežu/centralnost): nova skripta `scripts/84_centralnost_pekara_korelacija.py` meri gradijent koncentracije pekara (`food_bakery`) po pojasevima od 1 km oko CBD i po prstenovima, za svih 5 gradova.
   - Izvor (samo lokalno, **bez preuzimanja** — manifest nepromenjen, 756 redova): tabela `osm_pois` u `curated/urban_lab_5cities_v4.sqlite` (77 330 POI sa `dist_cbd_km`, `ring`, `category`; otvorena read-only) + `curated/tables/osm_5cities_centrality_v2.csv`.
   - Operationalizacija: u bazi ne postoji betweenness ulične mreže, pa je centralnost aproksimirana udaljenošću od CBD (isti pokazatelj kao prstenovi projekta) — ograničenje zabeleženo u nalazu.
   - Mera: Spearman i Pearson korelacija između udaljenosti od centra i udela pekara u svim POI, po pojasevima (1 km) i po prstenima, plus udeo pekara grada u prstenu 0–1 km.
2. **Rezultat** (`curated/analysis/centralnost_pekara_korelacija.csv/.json/.md`):
   - **Skupno (25 prstenova, 5 gradova): Spearman rho = −0.441, p = 0.026** — značajno negativan gradijent: pekare se procentualno grupišu u centru.
   - Beograd: pojasevi rho = −0.79 (p = 0.0001), prstenovi rho = −1.0; Sarajevo: −0.73 (p = 0.0007) / −0.9; Zagreb: prstenovi −0.7 (pojasevi do 15 km ravni — pad u hinterlandu 15+ km).
   - Novi Pazar (9 pekara u bazi, 0 u prstenu 0–1 km) i Travnik (26) — mali uzorak, bez naznačenog gradijenta; saglasno sa Huffovim modelom malog tržišta (najniža cena hleba, najmanji broj pekara).
   - Razlika u odnosu na `s_scale_bakeries_markets_5cities.geojson` (NP 21 pekara): geojson je wave2 geofabrik upit šireg obuhvata; baza `osm_pois` je kanon.
3. **Zaključak za tezu 5:** hipoteza „grupisanje uz centralnost" potvrđena na nivou prstenova (skupno značajno negativno), ali sa jakom heterogenosti po gradovima; pravi Sevtsukov efekat mreže (betweenness) ostaje otvoren — zahteva preuzimanje OSM putne mreže (sledeći krug, uz manifest red).

## Provera

- Bez preuzimanja: `manifest.jsonl` nepromenjen (756 redova); `37_audit_manifest.py --brzo` — **0 otvorenih neuspelih**, 97/97 poreklo.
- `83_kriterijum_gotovog.py` — ISPUNJEN (A:0, B:97/97, C:true, D:provereno).
- Skripta ponovljiva: `python 84_centralnost_pekara_korelacija.py` iz `scripts/` daje isti izlaz (deterministički, stdlib only).

## Sledeće

- Preostala otvorena pitanja iz fajla 10: GHSL gradijenti gustine (OP1), poreske zone ZA/SA/TR (OP2), LVC analiza BG/NP (OP4), TED vs NP nabavke (OP5).
- Licenca koda čeka Semirovu odluku (`docs/10_LICENCA_PREDLOG.md`).
