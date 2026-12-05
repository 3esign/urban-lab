# 18 — Literatura K52 (sveži krug 27): preostala preuzimanja pravca T

Datum: 05.12.2026 · Sesija: c1795903849537sm4w · Faza iz cilja: preuzimanja (posle K51)

## Šta je preuzeto

Jedanaest od četrnaest preostalih stavki pravca **T — zelena i plava infrastruktura, voda, klima i
zdravlje** (sedmica 7; Travnik: Lašva, Plava voda, klizišta, poplave 2014) sa otvorenim legalnim putem
zatvoreno je lokalnim fajlom u `urban_lab_db/raw/common/literatura_t/` i registrovano u
`manifest.jsonl` (741 → 752 reda):

| Delo | Izvor | Fajl | Bajtova | sha256 (prvih 12) |
|---|---|---|---:|---|
| EC COM(2013) 249 final, *Green Infrastructure* (CELEX 52013DC0249) | EUR-Lex TXT (HTML izdanje, 200) | `ec_gi_com2013_249_final.html` | 193 092 | f6e8b8126312 |
| Tzoulas i dr. 2007, *LUP* 81(3):167–178, DOI 10.1016/j.landurbplan.2007.02.001 | Wayback ogledalo Salford USIR id/eprint/9497 (CC-BY; mmu e-space 202, salford direktno 403) | `tzoulas_2007_promoting_ecosystem_health_lup_81_3.pdf` | 968 819 | b64db0d50165 |
| Millennium Ecosystem Assessment 2005, *Ecosystems and Human Well-being: Synthesis* | millenniumassessment.org (PDF izdavača) | `ma_2005_ecosystems_human_wellbeing_synthesis.pdf` | 15 880 491 | c958329d7ea4 |
| Fletcher i dr. 2015, *Urban Water Journal* 12(7):525–542, DOI 10.1080/1573062X.2014.916314 | Wayback ogledalo DTU Orbit capture 20170922034005 (tandfonline 403) | `fletcher_2015_suds_lid_bmps_wsud_uwj_12_7.pdf` | 937 469 | ab85fd66ce6b |
| Hoyer, Dickhaut, Kronawitter, Weber 2011, *WSUD* priručnik (SWITCH FP6) | hcu-hamburg.de (PDF izdavača) | `hoyer_2011_wsud_manual_hcu_hamburg.pdf` | 7 163 981 | a5e4db8dea65 |
| Zevenbergen, Fu, Pathirana 2018, *Water* 10(9):1230, DOI 10.3390/w10091230 | mdpi-res.com d_attachment (mdpi.com /pdf 403 botu; gold OA CC-BY) | `zevenbergen_2018_sponge_cities_water_10_9_1230.pdf` | 814 120 | 9e753b9e6e53 |
| Wolch, Byrne, Newell 2014, *LUP* 125:234–244, DOI 10.1016/j.landurbplan.2014.01.017 | Wayback ogledalo Griffith bitstream 95867_1.pdf (CC-BY-NC-ND; hdl 10072/62481 → 403) | `wolch_2014_just_green_enough_lup_125.pdf` | 912 817 | d73591b6d6f3 |
| Marić, Crnčević, Cvejić 2015, *SPATIUM* 33:55–61, DOI 10.2298/SPAT1533055M | doiserbia.nb.rs (PDF izdavača) | `maric_2015_gi_cooling_spatium_33.pdf` | 409 553 | 12907dc1025b |
| Stojić, Andrić, Čukić (ur.) 2024, *Zelena infrastruktura u urbanističkom planiranju* | ministarstvoprostora.org (PDF izdavača) | `stojic_2024_zelena_infrastruktura_planiranje.pdf` | 7 188 896 | 8cb832ff2f41 |
| Vlada RH (MPGI) 2021, *Program razvoja ZI 2021–2030* | mpgi.gov.hr (PDF izdavača) | `mpgi_2021_program_zi_2021_2030.pdf` | 1 794 745 | a27ebfccf67e |
| BiH/UNDP 2021, *NAP — Plan prilagođavanja na klimatske promene BiH* | undp.org (PDF izdavača) | `nap_bih_2021_undp.pdf` | 5 444 215 | 5ae792dbab32 |

Sadržaj proveren (pdftotext, prve stranice): naslovi, autori i DOI-jevi se poklapaju sa stavkama u
`literatura/08-teorija-sira.md` (kolona „Lokalno" ažurirana, oznaka [O-K52]; literatura živi u sesiji
c1795903849537sm4w, uz usvojenu kopiju na Univerzitetu).

## Provera

- `37_audit_manifest.py --brzo`: 752 reda, **0 neuspelih**.
- `83_kriterijum_gotovog.py`: **ISPUNJEN** — A: 0, B: 97/97 poreklo, C: true (prave OSM osnove NP+TR aktivne u server.mjs), D: proveren literatura sloj.

## Nisu uspela (3) — ostaju [V], postojanje potvrđeno preko Unpaywall/OpenAlex/S2

- Gómez-Baggethun i Barton 2013, *Ecological Economics* 86:235–245 (DOI 10.1016/j.ecolecon.2012.08.019): green OA CC-BY-NC-ND na hdl 11250/3036001 (Sikt/NTNU), repozitorijum odbija automatizovani pristup, Wayback nema PDF capture.
- Brown, Keath, Wong 2009, *Water Sci. Technol.* 59(5):847–855 (DOI 10.2166/wst.2009.029): bronze OA, iwaponline.com 403 botu, Wayback ima samo HTML capture.
- Cvejić i dr. 2011 (monografija AF Beograd 2011, ISBN 978-86-7924-093-4, str. 83–109): bez DOI i otvorenog PDF-a; stranica izdavača sfb.bg.ac.rs potvrđuje bibliografiju.

## Sledeće (K53)

- BHS prevodi za preostala strana dela u 08: COBISS.SR/BH/CG, KGZ, NSK (pravci K, L, M, O, T nemaju potvrđen BHS prevod).
- Licenca koda projekta čeka Semirovu odluku (predlog `docs/10_LICENCA_PREDLOG.md`).
