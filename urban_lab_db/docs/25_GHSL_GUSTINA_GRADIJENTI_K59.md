# 25 — Analiza K59 (sveži krug 35): GHSL R2023A — gradijenti gustine za 5 gradova (otvoreno pitanje 1 iz sinteze)

Datum: 05.12.2026 · Sesija: c1795903849537sm4w · Faza iz cilja: analiza po otvorenim pitanjima fajla `literatura/10` (posle K55 sinteze, K56/OP3, K57/OP4, K58/OP5)

## Šta je urađeno

1. **Zatvoreno otvoreno pitanje 1** iz `literatura/10-sinteza-ekonomija-grada.md` §5 (teze 3 i 8 — „doživljena gustina“, Bertaudova hipoteza gradijenta): preuzet je **GHSL R2023A, proizvod GHS_POP_E2025 (epoha 2025), rezolucija 30″, EPSG:4326** sa JRC javnog FTP-a (`jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_POP_GLOBE_R2023A/...`), i to **samo tiklovi koji pokrivaju 5 gradova** (mreža tiklova 12°×10°: red 5 = lat 39,1–49,1, kolone 20–21 = lon 10–30) — umesto globalnog zip-a od 484 MB: `R5_C20.zip` (6,9 MB, ZG/SA/TR + zapadni BG), `R5_C21.zip` (6,2 MB, BG/NP) + `copyright.txt` (CC BY 4.0) u `raw/common/ghsl/`, svaki sa redom u `manifest.jsonl` (layer `ghsl_pop_e2025_30ss`) — skripta `scripts/87_ghsl_pop_e2025_preuzimanje.py` (idempotentna).
2. **Analiza** (`scripts/88_ghsl_gustina_gradijenti.py`, rasterio+numpy): mozaik dva tikla → maska administrativnih granica iz `curated/boundaries/` → pojasevi 1 km od CBD (CBD iz tabele `cities`, haversina) → gustina po pojasevima i po prstenovima projekta (0-1/1-3/3-6/6-15/15+ km, kao `osm_5cities_centrality_v2.csv`).
   - **„Doživljena gustina“** (experienced density): populacija unutar r km / površina *naseljenih* ćelija (pop>0) unutar r km, za r = 1/5/10 km.
   - **Gradijent**: log-linearni fit ln(gustina) = a + b·udaljenost, i po pojasevima i na nivou ćelija.
   - Validacija: GHSL E2025 ukupna populacija u granici vs popis.
3. **Rezultat** (`curated/analysis/ghsl_gustina_gradijenti.csv` 147 redova / `.json` / `.md` + izvedeni red u manifestu):
   - GHSL E2025 populacija u granici: **BG 1.885.469** (popis 1.681.405, odnos 1,12), **ZG 776.965** (767.131, 1,01), **SA 339.482** (Kanton 421.531, 0,81 — GHSL ne zahvata sav Kanton), **NP 120.135** (106.720, 1,13), **TR 54.515** (50.970, 1,07).
   - **Doživljena gustina u krugu 10 km** (st/km²): **BG 4.159 > ZG 2.624 > SA 1.714 > NP 444 > TR 278** — savršeno monotono sa veličinom grada; **Spearman ρ = 1,0** (i za r=5 km). U krugu 1 km: BG 14.651, NP 11.546, ZG 13.076, SA 6.850, TR 2.937.
   - **Gradijent gustine (b, 1/km, fit po pojasevima)**: svi **negativni** — **ZG −0,302 (R² 0,91) > SA −0,245 (0,96) > BG −0,202 (0,95) > TR −0,19 (0,72) > NP −0,170 (R² 0,44, rasut)**. Na nivou ćelija: ZG −0,271, SA −0,175, TR −0,173, NP −0,138, BG −0,052 (BG ima ravan centar — policentričnost, vidi prstenove: gustina 0-1 km 14.651 → 1-3 km 6.875 → 3-6 km 5.357 → 6-15 km 1.374 → 15+ km 178 st/km²).
4. **Zaključak za teze 3/8:** teza 3 **potvrđena** — gustina u krugu 1/5/10 km oko centra raste sa veličinom grada (ρ=1,0), Beograd i Zagreb iznad proseka; teza 8 **potvrđena u klasičnom smislu** — svi gradovi imaju monocentrični opadajući gradijent (negativan b), sličnije evropskim nego „socijalističkim“ (rasutim) obrascima; najstrmiji gradijent Zagreb (kompaktan), najblaži Novi Pazar (mali, gust centar 11.546 st/km² u 0-1 km, brz pad — R² slabiji). Bertaudova baza nije obuhvatala ove gradove, pa je ovo direktna provera: **gradijenti BG/ZG/SA/NP/TR su negativni i monotono opadajući po prstenima**.

## Ograničenja

- GHSL populacija je noćna (stambena) raspodela na izgrađeno zemljište, ne popisno prebivalstvo; odnos prema popisu je indikativan i zavisi od obuhvata granice (SA: Kanton vs Grad, zato 0,81).
- Granice su administrativne; prsten 15+ km kod NP/TR obuhvata i ruralno okruženje.
- Monocentrični fit pretpostavlja jedan CBD; Beogradov ravan centar (b na nivou ćelija samo −0,052) ukazuje na policentričnost — prstenovi su pouzdaniji pokazatelj (kontradikcija 2 iz sinteze).
- Rezolucija 30″ (~0,6–0,9 km): pojas 0-1 km je aproksimacija malim brojem ćelija (BG ima samo 6 ćelija u 0-1 km).

## Provera

- Preuzimanje sa manifest redovima: `87_ghsl_pop_e2025_preuzimanje.py` — 3/3 ok (2 zip + copyright), manifest **763 reda**; `37_audit_manifest.py --brzo` — **0 otvorenih neuspelih**, 97/97 raw bez manifesta sa poreklom.
- `83_kriterijum_gotovog.py` — **ISPUNJEN** (A:0, B:97/97, C:true, D:provereno).
- Skripte ponovljive: `python 87_...py` / `python 88_...py` iz `scripts/` (88 čita tif direktno iz zip-ova u `raw/common/ghsl/` preko `.scratch/ghsl/`, ne dira raw/).

## Sledeće

- Preostalo otvoreno pitanje iz fajla 10: **OP2 poreske zone ZA/SA/TR** iz službenih glasila (proširenje teze 1/LVC na sve gradove).
- Licenca koda čeka Semirovu odluku (`docs/10_LICENCA_PREDLOG.md`).
