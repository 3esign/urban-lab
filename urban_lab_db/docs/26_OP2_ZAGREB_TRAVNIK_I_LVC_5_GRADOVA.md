# Uporedna LVC analiza svih 5 gradova (2026) — zatvaranje OP2 + OP4

Skripta: `scripts/94_lvc_analiza_5_gradova.py` (lokalno, bez mreže). Spaja poreske/zemljišne zone BG (14), NP (7), SA (21 u 4 općine, OP2 1/3), ZG (8 zakonskih GZ zona + 53 naselja, OP2 2/3) i TR (6 zona rente/komunalne, OP2 3/3) sa zvaničnim budžetima za 2026.

## Uporedna tabela (5 gradova, 2026)

| Grad | Zone (OP2) | Raspon cene zemljišta (EUR/m²) | Gradijent | Rekurentni porez/naknada (mln €) | Širi LVC paket (mln €) | Udeo u budžetu (rek. / širi) | Po stanovniku (rek. / širi EUR) |
|---|---:|---|---:|---:|---:|---:|---:|
| **Beograd** | 14 | 8.33 – 688.55 | **82.7×** | 195.56 | 195.56 | 11.14% / **11.14%** | 116.3 / **116.3** |
| **Zagreb** | 8 | 107.50 – 3750.00 | **34.9×** | 120.00 | 214.50 | 3.80% / **6.80%** | 156.4 / **279.6** |
| **Sarajevo** | 21 | 7.67 – 1355.18 | **176.7×** | 5.30 | 5.30 | 0.52% / **0.52%** | 12.6 / **12.6** |
| **Novi Pazar** | 7 | 31.32 – 326.79 | **10.4×** | 3.85 | 3.85 | 8.57% / **8.57%** | 36.0 / **36.0** |
| **Travnik** | 6 | veštak (renta 3,58–21,47) | **6.0×** | 0.59 | 5.51 | 2.89% / **26.98%** | 11.6 / **108.2** |

## Struktura LVC prihoda u budžetima 2026 (novo izvučeno za ZG, SA, TR)

- **Zagreb** (konsolidirani plan 3.154,95 mln €): stalni porez na nekretnine `6131` **10,0 mln €** · komunalna naknada `6532` **110,0 mln €** · porez na promet nekretnina `6134` **56,5 mln €** · komunalni doprinos `6531` **38,0 mln €** · spomenička renta `6423` **3,5 mln €** · zakup imovine `6422` **24,1 mln €**.
- **Travnik** (budžet 20,43 mln € / 39,96 mln KM): stalni porez na imovinu `714110` **1,155 mln KM** (0,59 mln €) · porez na promet nepokretnosti `714130` **1,540 mln KM** (0,79 mln €) · nasljeđe `714121` **0,130 mln KM** · **građevinska renta `722435` 6,807 mln KM (3,48 mln €, 17,0% budžeta!)** · uređenje zemljišta `722433` **0,150 mln KM** · općinske komunalne takse `722321` **1,000 mln KM**.
- **Sarajevo (Kanton)** (budžet 1.021,86 mln €): stalni porez na imovinu fizičkih i pravnih osoba `714111+714112` **10,371 mln KM** (5,30 mln €; isključeno `714113` motorna vozila 5,622 mln KM). Općinske rente i porez na promet nekretnina su u budžetima 9 općina KS.
- **Beograd / Novi Pazar** (iz `85_lvc_analiza_bg_np.py`): jedini sa potpunim GIS poligonima poreskih zona — efektivna stopa na ukupnu vrednost zemljišta **0,098%** (BG, payback 1.022 god) i **0,010%** (NP, payback 10.228 god).

## Ključni zaključci

1. Pet gradova pokazuje tri različita fiskalna modela hvatanja vrednosti zemljišta (LVC): (1) Srbija (BG, NP) se oslanja na ad-valorem godišnji porez na imovinu po poreskim zonama (11,1% budžeta u BG, 8,6% u NP); (2) Hrvatska (ZG) kombinuje niski paušalni porez na nekretnine (10 mln €, bez zona) sa snažnom zonskom komunalnom naknadom (110 mln €), porezom na promet nekretnina (56,5 mln €) i komunalnim doprinosom (38 mln €) — ukupno 214,5 mln € (279,6 €/stan, najviše među 5 gradova); (3) FBiH (SA, TR) ima vrlo nizak godišnji porez na imovinu (~12 €/stan), ali u Travniku jednokratna građevinska renta (6,81 mln KM = 3,48 mln €, podstaknuta I zonom koja uključuje i centar i Babanovac/Vlašić) donosi 17,0% celog budžeta, pa širi LVC paket doseže čak 27,0% budžeta (108,2 €/stan).
2. Gradijenti vrednosti zemljišta i naknada potvrđuju tezu 1 (veći grad = strmiji prostorni gradijent): Sarajevo (4 općine KS: Centar Ekstra vs Ilijaš VI) 176,7×; Beograd 82,7×; Zagreb 34,9× po sredinama 8 GZ kategorija (32,0× po 53 naselja, do 400× ekstrem 6.000/15 €/m²); Novi Pazar 10,4×; Travnik 6,0× na zakonskoj renti (2,0× na komunalnoj Kz).
3. Zemlja-po-zemljište uporedivost zahteva oprez: samo Beograd i Novi Pazar imaju potpunu GIS geometriju poreskih zona nad celom administrativnom površinom, pa su efektivna stopa na ukupnu vrednost zemljišta (BG 0,098%, NP 0,010%) i LVC payback (BG 1.022 god, NP 10.228 god) izračunati samo za njih; za Zagreb, Sarajevo i Travnik zone su tekstualno/planski definisane bez javnih GIS poligona, pa se porede preko gradijenta, budžetskog udela i prihoda po stanovniku.
4. Za Sarajevo ostaje institucionalna podeljenost budžeta: 714111+714112 (5,30 mln €) je samo kantonalni stalni porez na imovinu bez općinskih renti i poreza na promet nekretnina u 9 općina KS; konsolidacija svih 9 općinskih budžeta KS podigla bi sarajevski LVC udeo znatno iznad 0,52%.

## Fajlovi i testovi
- `curated/analysis/op2_sa_2026.md` + `bid_rent_tax_zones_sa_2026.csv` (`91` + `test_91`)
- `curated/analysis/op2_zg_2026.md` + `bid_rent_tax_zones_zg_2026.csv` + `_naselja.csv` (`92` + `test_92`)
- `curated/analysis/op2_tr_2026.md` + `bid_rent_tax_zones_tr_2026.csv` + `_rente.csv` (`93` + `test_93`)
- `curated/analysis/lvc_analiza_5_gradova.csv/.json/.md` (`94` + `test_94`)
