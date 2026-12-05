# 23 — Analiza K57 (sveži krug 33): LVC analiza BG/NP (otvoreno pitanje 4 iz sinteze)

Datum: 05.12.2026 · Sesija: c1795903849537sm4w · Faza iz cilja: analiza po otvorenim pitanjima fajla `literatura/10` (posle K55 sinteze, K56/OP3)

## Šta je urađeno

1. **Zatvoreno otvoreno pitanje 4** iz `literatura/10-sinteza-ekonomija-grada.md` §5 (teza 9 — LVC/povrat vrednosti zemljišta, 01 F: UN-Habitat *Leveraging Land*, OECD kompendijum; 01 E4: Srbija konverzija 2009 bez naknade): nova skripta `scripts/85_lvc_analiza_bg_np.py` upoređuje poreske prihode BG/NP (budžeti 2026) sa procenjenom vrednošću zemljišta u poreskim zonama.
   - Izvor (samo lokalno, **bez preuzimanja** — manifest nepromenjen, 757 redova): `curated/tables/bg_np_property_tax_zones_gis_2026.csv` (21 zona: BG 14, NP 7 — površina + zvanične prosečne cene po m² iz Sl. list BG 82/2025 i Sl. list NP 14/2025) + `curated/tables/fiscal_budgets_2025_2026.csv` (2026: `city_consolidated` BG, `city` NP; kurs iz reda budžeta).
   - Metrike: vrednost zemljišta po zoni i gradu (površina × cena, gradjevinsko/poljoprivredno/šumsko), efektivna godišnja stopa poreza na vrednost zemljišta (`property_tax_rev_eur / land_value`), LVC payback (godina), udeo poreza u budžetu, per capita, gradijent cene građevinskog zemljišta (max/min zona).
2. **Rezultat** (`curated/analysis/lvc_analiza_bg_np_zone.csv` / `lvc_analiza_bg_np.csv` / `.json` / `.md`):
   - Vrednost zemljišta zona: **BG ~199,7 mld EUR** (3593,79 km², od toga građevinsko 189,6 mld), **NP ~39,1 mld EUR** (786,28 km², građevinsko 38,1 mld) — BG ima ~5,1x veću bazu, ali **NP ima veću vrednost zemljišta per capita** (366.164 EUR/stan vs 118.742 u BG — mnogo ruralnog zemljišta).
   - **Efektivna stopa poreza na vrednost zemljišta: BG 0,098% vs NP 0,010% (~10x više u BG)**; LVC payback 1021 god (BG) vs 10160 god (NP). BG „hvata“ znatno veći udeo godišnje vrednosti zemljišta.
   - Porez na nekretnine u budžetu: BG **11,14%** vs NP **8,57%**; per capita **116,30 EUR** vs **36,04 EUR** (3,2x) — posledica više efektivne stope, ne veće osnovice per capita.
   - Bid-rent gradijent cene građevinskog zemljišta: **BG 82,7x** (689 → 8,33 EUR/m²), **NP 10,4x** (327 → 31,32 EUR/m²) — jači gradijent u većem gradu, saglasno sa tezom 1.
3. **Zaključak za tezu 9:** poreski sistem BG je „jača“ aproksimacija LVC — viša efektivna stopa na vrednost zemljišta i veći udeo u budžetu; NP ima nižu stopu uprkos većoj vrednosti zemljišta per capita. Ograničenja zabeležena: cene su poreske osnovice (ne tržišne), porez obuhvata i objekte (pa je stopa na samo zemljište niža), zone su cele administrativne površine. ZA/SA/TR nemaju zone (OP2 ostaje otvoren).

## Provera

- Bez preuzimanja: `manifest.jsonl` nepromenjen (757 redova); `37_audit_manifest.py --brzo` — **0 otvorenih neuspelih**, 97/97 poreklo.
- `83_kriterijum_gotovog.py` — ISPUNJEN (A:0, B:97/97, C:true, D:provereno).
- Skripta ponovljiva: `python 85_lvc_analiza_bg_np.py` iz `scripts/` daje isti izlaz (deterministički, stdlib only, read-only nad tabelama).

## Sledeće

- Preostala otvorena pitanja iz fajla 10: GHSL gradijenti gustine (OP1, zahteva preuzimanje + manifest red), poreske zone ZA/SA/TR (OP2), TED vs NP nabavke (OP5).
- Licenca koda čeka Semirovu odluku (`docs/10_LICENCA_PREDLOG.md`).
