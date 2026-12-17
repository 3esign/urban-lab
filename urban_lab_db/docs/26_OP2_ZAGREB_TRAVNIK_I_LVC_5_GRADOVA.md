# Uporedna LVC analiza svih 5 gradova (2026) — zatvaranje OP2 + OP4

Skripta: `scripts/94_lvc_analiza_5_gradova.py` (lokalno, bez mreže). Spaja poreske/zemljišne zone BG (14), NP (7), SA (21 u 4 općine, OP2 1/3), ZG (8 zakonskih GZ zona + 53 naselja, OP2 2/3) i TR (6 zona rente/komunalne, OP2 3/3) sa zvaničnim budžetima za 2026.

## Uporedna tabela (5 gradova, 2026)

| Grad | Zone (OP2) | Raspon cene zemljišta (EUR/m²) | Gradijent | Rekurentni porez/naknada (mln €) | Širi LVC paket (mln €) | Udeo u budžetu (rek. / širi) | Po stanovniku (rek. / širi EUR) |
|---|---:|---|---:|---:|---:|---:|---:|
| **Beograd** | 14 | 8.33 – 688.55 | **82.7×** | 195.56 | 195.56 | 11.14% / **11.14%** | 116.3 / **116.3** |
| **Zagreb** | 8 | 107.50 – 3750.00 | **34.9×** | 120.00 | 214.50 | 3.80% / **6.80%** | 156.4 / **279.6** |
| **Sarajevo** | 21 | 7.67 – 1355.18 | **176.7×** | 9.70 | 55.05 | 0.80% / **4.53%** | 23.0 / **130.6** |
| **Novi Pazar** | 7 | 31.32 – 326.79 | **10.4×** | 3.85 | 3.85 | 8.57% / **8.57%** | 36.0 / **36.0** |
| **Travnik** | 6 | veštak (renta 3,58–21,47) | **6.0×** | 0.59 | 5.51 | 2.89% / **26.98%** | 11.6 / **108.2** |

## Struktura LVC prihoda u budžetima 2026 (novo izvučeno za ZG, SA, TR)

- **Zagreb** (konsolidirani plan 3.154,95 mln €): stalni porez na nekretnine `6131` **10,0 mln €** · komunalna naknada `6532` **110,0 mln €** · porez na promet nekretnina `6134` **56,5 mln €** · komunalni doprinos `6531` **38,0 mln €** · spomenička renta `6423` **3,5 mln €** · zakup imovine `6422` **24,1 mln €**.
- **Travnik** (budžet 20,43 mln € / 39,96 mln KM): stalni porez na imovinu `714110` **1,155 mln KM** (0,59 mln €) · porez na promet nepokretnosti `714130` **1,540 mln KM** (0,79 mln €) · nasljeđe `714121` **0,130 mln KM** · **građevinska renta `722435` 6,807 mln KM (3,48 mln €, 17,0% budžeta!)** · uređenje zemljišta `722433` **0,150 mln KM** · općinske komunalne takse `722321` **1,000 mln KM**.
- **Sarajevo (konsolidovano: KS + Grad Sarajevo + 9 općina, neto budžet 1.214,03 mln € / 2.374,43 mln KM, bez 58,63 mln KM intra-KS transfera):** stalni porez na imovinu `71411x` **18,97 mln KM** (9,70 mln €; od toga KS 10,37M + općine 8,60M; isključena prijavljena motorna vozila `714113`) · porez na promet nepokretnosti i nasljeđe `71412x+71413x` **47,61 mln KM** (24,34 mln €, od čega Grad Sarajevo 9,10M) · građevinska renta `722435` (tekuća 2026) **24,02 mln KM** (12,28 mln €) · uređenje zemljišta `722433` **7,21 mln KM** · dodjela/zemljište `722431/34/37` **6,13 mln KM** · komunalne takse `72232x` **3,73 mln KM** — ukupno **107,67 mln KM (55,05 mln €, 4,53% neto konsolidovanog budžeta, 21,59% zbirnih budžeta 9 općina, 130,6 €/stan)**. Dopunski van LVC zbira: zakup poslovnih prostora/zemljišta **20,57 mln KM** (Stari Grad 9,82M, Centar 6,80M), javne površine `72246x` **5,69 mln KM**, prodaja zemljišta `811111` **4,91 mln KM**. Detalji u `docs/27_SARAJEVO_KONSOLIDACIJA_KS_GRAD_9_OPCINA_LVC_2026.md`.
- **Beograd / Novi Pazar** (iz `85_lvc_analiza_bg_np.py`): jedini sa potpunim GIS poligonima poreskih zona — efektivna stopa na ukupnu vrednost zemljišta **0,098%** (BG, payback 1.022 god) i **0,010%** (NP, payback 10.228 god).

## Ključni zaključci

1. Pet gradova pokazuje tri različita fiskalna modela hvatanja vrednosti zemljišta (LVC): (1) Srbija (BG, NP) se oslanja na ad-valorem godišnji porez na imovinu po poreskim zonama (11,1% budžeta u BG, 8,6% u NP); (2) Hrvatska (ZG) kombinuje niski paušalni porez na nekretnine (10 mln €, bez zona) sa snažnom zonskom komunalnom naknadom (110 mln €), porezom na promet nekretnina (56,5 mln €) i komunalnim doprinosom (38 mln €) — ukupno 214,5 mln € (279,6 €/stan, najviše među 5 gradova); (3) FBiH (SA, TR) ima nizak godišnji stalni porez na imovinu (23,0 €/stan u konsolidovanom SA; 11,6 €/stan u TR), ali snažne transakcione i građevinske naknade: konsolidovano Sarajevo (KS + Grad + 9 općina) prikuplja 107,67 mln KM (55,05 mln €, 130,6 €/stan — iznad Beograda 116,3 €/stan!), dok u Travniku građevinska renta (6,81 mln KM = 17,0% budžeta, Vlašić/Babanovac) diže širi LVC na 27,0% budžeta (108,2 €/stan).
2. Gradijenti vrednosti zemljišta i naknada potvrđuju tezu 1 (veći grad = strmiji prostorni gradijent): Sarajevo (4 općine KS: Centar Ekstra vs Ilijaš VI) 176,7×; Beograd 82,7×; Zagreb 34,9× po sredinama 8 GZ kategorija (32,0× po 53 naselja, do 400× ekstrem 6.000/15 €/m²); Novi Pazar 10,4×; Travnik 6,0× na zakonskoj renti (2,0× na komunalnoj Kz).
3. Zemlja-po-zemljište uporedivost zahteva oprez: samo Beograd i Novi Pazar imaju potpunu GIS geometriju poreskih zona nad celom administrativnom površinom, pa su efektivna stopa na ukupnu vrednost zemljišta (BG 0,098%, NP 0,010%) i LVC payback (BG 1.022 god, NP 10.228 god) izračunati samo za njih; za Zagreb, Sarajevo i Travnik zone su tekstualno/planski definisane bez javnih GIS poligona, pa se porede preko gradijenta, budžetskog udela i prihoda po stanovniku.
4. Konsolidacija svih 11 budžeta u Kantonu Sarajevo (`95_sarajevo_9_opcina_budzeti_lvc.py`, `docs/27`) rešila je raniju institucionalnu iluziju: sam budžet KS (10,37M KM = 5,30M €, 0,52%) pokrivao je samo 9,6% sarajevskog LVC-a, dok je 90,4% (97,30M KM) bilo u budžetima Grada Sarajeva (9,10M KM prometa) i 9 općina (LVC čini čak 21,6% zbirnih općinskih budžeta; Novi Grad 39,7%, Ilidža 27,5%, Trnovo/Bjelašnica 26,7% i 834 €/stan).

## Fajlovi i testovi
- `curated/analysis/op2_sa_2026.md` + `bid_rent_tax_zones_sa_2026.csv` (`91` + `test_91`)
- `curated/analysis/op2_zg_2026.md` + `bid_rent_tax_zones_zg_2026.csv` + `_naselja.csv` (`92` + `test_92`)
- `curated/analysis/op2_tr_2026.md` + `bid_rent_tax_zones_tr_2026.csv` + `_rente.csv` (`93` + `test_93`)
- `curated/analysis/lvc_analiza_5_gradova.csv/.json/.md` (`94` + `test_94`)
- `curated/analysis/sarajevo_konsolidacija_2026.csv/.json/.md` + `docs/27_SARAJEVO_KONSOLIDACIJA_KS_GRAD_9_OPCINA_LVC_2026.md` (`95` + `test_95`)
