# GHSL R2023A E2025 — gradijenti gustine za 5 gradova (K59, krug 35)

Izvor: GHSL R2023A GHS_POP_E2025_GLOBE_R2023A_4326_30ss V1-0 (JRC, CC BY 4.0), tiklovi R5_C20/R5_C21, preuzeti skriptom 87 (raw/common/ghsl/, manifest layer ghsl_pop_e2025_30ss)

Metod: mozaik tiklova -> maska granice -> pojasevi 1 km od CBD (haversina) -> gustina po pojasevima/prstenovima; dozivljena gustina = pop unutar r km / povrsina naseljenih celija (pop>0) unutar r km; log-linearni fit ln(gustina)~udaljenost (po pojasevima i po celijama)

## Rezultati po gradu

- Beograd: GHSL E2025 u granici 1885469 stan (popis 1681405 iz 2022, odnos 1.121); gradijent ln(gustina) b = -0.2023 1/km (R2=0.9518); dozivljena gustina r1/r5/r10 km = 14651/6527/4159 st/km2
- Zagreb: GHSL E2025 u granici 776965 stan (popis 767131 iz 2021, odnos 1.013); gradijent ln(gustina) b = -0.3016 1/km (R2=0.9074); dozivljena gustina r1/r5/r10 km = 13076/5038/2624 st/km2
- Sarajevo: GHSL E2025 u granici 339482 stan (popis 421531 iz 2024, odnos 0.805); gradijent ln(gustina) b = -0.2448 1/km (R2=0.9564); dozivljena gustina r1/r5/r10 km = 6850/2522/1714 st/km2
- Novi Pazar: GHSL E2025 u granici 120135 stan (popis 106720 iz 2022, odnos 1.126); gradijent ln(gustina) b = -0.1702 1/km (R2=0.4417); dozivljena gustina r1/r5/r10 km = 11546/1342/444 st/km2
- Travnik: GHSL E2025 u granici 54515 stan (popis 50970 iz 2024, odnos 1.07); gradijent ln(gustina) b = -0.1905 1/km (R2=0.7186); dozivljena gustina r1/r5/r10 km = 2937/468/278 st/km2

## Medjugradski

- Spearman pop(popis) x dozivljena gustina r10km: **1.0**; r5km: **1.0**
- Svi gradijenti negativni (monocentricki opadajuci): **True**
- Gradijent b (1/km) po gradu: beograd=-0.2023, zagreb=-0.3016, sarajevo=-0.2448, novi_pazar=-0.1702, travnik=-0.1905

## Ograničenja

- GHSL populacija je nocna (stambena) raspodela na izgradjeno zemljiste, ne popisno prebivaliste; odnos prema popisu je samo indikativan (granice: grad/kanton/opcina razlicitog obuhvata).
- Granice gradova su administrativne (ne fizicke); prsten 15+ km za male gradove (NP, TR) obuhvata i ruralno okruzenje.
- Monocentricki fit pretpostavlja jedan CBD; policentricnost (Bertaudovo upozorenje, teza 8) se vidi po prstenima, ne po pravoj.
- Rezolucija 30ss (~0.6-0.9 km) — gradijent u centru (0-1 km) je aproksimacija jednom celijom.

*Celija: 147 redova u CSV. Kreiran: 2026-12-05T06:23:54Z*
