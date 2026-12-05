# 21 — Literatura K55 (sveži krug 31): sinteza teorije ekonomije grada za Urban Lab

Datum: 05.12.2026 · Sesija: c1795903849537sm4w · Faza iz cilja: prelaz literature iz sakupljanja u sintezu (posle K54)

## Šta je urađeno

Literatura sloj je zaključno obrađen u sakupljanju (K47–K54: 481 zapis, 20 pravaca A–T, BHS pretraga zaključno 0 pogodaka, 4 [V] stavke proverene u 3 kruga bez legalnog PDF-a). Krug 31 donosi most ka analizi:

1. **Novi fajl `literatura/10-sinteza-ekonomija-grada.md`** (u sesiji): 10 teza iz klastera ekonomije grada (01 A–F, 05 pravac F, 08 pravac S) prevedeno u merljive hipoteze za pet gradova i vezano za postojeće slojeve baze:
   - bid-rent gradijent → `curated/tables/property_zones_prices.csv`, `bg_np_property_tax_zones_gis_2026.csv`, poreske zone BG/NP (praznina: ZA/SA/TR nemaju zone)
   - aglomeracija (sharing/matching/learning) → `sector_structure_lq.csv` + `osm_5cities_centrality_v2.csv`
   - doživljena gustina → grid popisa BG/NP + GHSL R2023A (GHSL nije u bazi — praznina)
   - Huff model tržišnog područja → `s_bakery_5cities_model.csv` (pekara model već izgrađen; TR najniža cena hleba 0,92 €, 26 pekara)
   - grupisanje maloprodaje vs. mreža → centralnost × pekare (korelacija nije izračunata — zadatak)
   - mešovita namena → `osm_5cities_landuse_by_ring.csv` (svih 5 gradova)
   - brownfield barijere (vlasništvo, spor proces) → landuse prstenovi + D7 (SA, 24 lokacije, pročitano K48); katastar brownfield lokacija za 5 gradova — praznina
   - postsocijalistička tranzicija → otvoreno pitanje: gradijenti gustine BG/ZG/SA vs. Bertaud 2004
   - land value capture → poreske zone BG/NP + `fiscal_budgets_2025_2026.csv` + nabavke NP (UJN 2018–2020; sonda 2021+: NP nema otvorenih nabavki, docs/11)
   - nabavke kao signal → `novi_pazar_oglasi/ugovori_2018_2020.json`; TED 700 ugovora u v4.2
2. **Rezultat:** 6 teza potpuno pokriveno podacima, 3 delimično, 1 otvoreno; 5 otvorenih pitanja za sledeći krug analize (GHSL gradijenti, poreske zone ostalih gradova, centralnost×pekara, LVC analiza, TED uporedba) upisano u fajl 10.
3. **Kontradikcije** iz 01 prenete (gustina neto pozitivna/regresivna, monocentričnost vs. realnost, Bertaudova baza bez BG/ZG/SA, produktivni grad vs. inovacioni distrikt za Travnik).
4. `literatura/README.md` (sesija) dopunjen pasusom K55; plan sesije rev 264 (35 koraka, K55 gotovo); sirovi nalaz `inventar-sirovo/k55/k55-nalaz.md`.

## Provera

- Bez novih preuzimanja — `manifest.jsonl` nepromenjen (756 redova); `37_audit_manifest.py --brzo`: **0 neuspelih**, 97/97 poreklo.
- `83_kriterijum_gotovog.py`: ISPUNJEN (A:0, B:97/97, C:true, D:provereno).

## Sledeće

- Analiza po otvorenim pitanjima iz fajla 10 (GHSL gradijenti, poreske zone, centralnost×pekara, LVC, TED) — sledeći krug.
- Licenca koda čeka Semirovu odluku (`docs/10_LICENCA_PREDLOG.md`).
