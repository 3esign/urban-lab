# Literatura K48 — preostale stavke „samo u pretrazi“ u fajlovima 02–04 + sadržaj PDF-a D7

Datum: 2026-12-05 · Sveži krug 22 (profil GRADNJA, cilj: istrazuj teoriju literaturu knjige) · Model: mistral-large-4

## Šta je urađeno

Nastavak K47 (docs/13) istim načinom — nezavisni javni API-ji bez otvaranja blokirajućih stranica izdavača,
plus direktno preuzimanje PDF-ova koji su slobodni:

- novi alat u sesiji: `alati/samo-u-pretrazi-k48.cjs` (Crossref, Open Library search + ISBN lookup, OpenAlex,
  Google Books, doi.org, World Bank WDS, COBISS plus-legacy, direktni URL-ovi) + dopunski prolazi
  (`inventar-sirovo/k48/dopuna-pdf.cjs`, `drugi-prolaz.cjs`, `treci-prolaz.cjs`, `cetvrti-prolaz.cjs`,
  `peti-prolaz.cjs`, `sesti-prolaz.cjs`, `a5-probe.cjs`, `a5b-probe.cjs`);
- sirovi HTTP odgovori, preuzeti PDF-ovi (sa sha256) i izvučeni tekst (pdftotext): `inventar-sirovo/k48/`
  (`k48-samo-u-pretrazi.json/.md`, `k48-direktni-url.json`, `k48b/c/d/e/f-*.json`, `pdf/` — D7, C5, C6,
  `glasila/` — Sl. novine SBK 7/2017, 10/2023, hronološki registar 2023);
- literatura fajlovi ažurirani: `literatura/01` (D7), `02` (4 stavke), `03` (3 stavke), `04` (A5, C5, C6) + README
  (tabela fajlova, otvorene stavke, sekcija K48); nova oznaka **[O-K48]** u fajlu 04.

## Rezultat po stavkama

**Fajl 02 (sve 4 potvrđene preko API-ja):**
- #3 Heckmann & Schneider, *Floor plan manual housing* — Crossref DOI 10.1515/9783035611496 → De Gruyter, 2017 (doi.org→200);
- #4 a+t, *Why density?* — Open Library ISBN 978-84-606-5751-4 → A+t architecture publishers;
- #10 Gehl, *Cities for People* — Crossref DOI 10.2307/jj.41003893 (Jan Gehl, Princeton UP, 2013, JSTOR) + Open Library
  2010, Island Press, ISBN 978-1-59726-573-7; srpski prevod *Gradovi za ljude* (ISBN 978-86-84865-14-6) nije u OL (404),
  kataloška potvrda ostaje COBISS.SR 254032396 (CIP NBS);
- #25 Davoudian (ed.), *Urban lighting for people* — Crossref DOI 10.4324/9780367814588 (Routledge, 2019; pogl. 5
  „Wayfinding and the hierarchy of urban elements at night" — potvrđuje tvrdnju iz teksta) + OL ISBN 978-1-85946-821-0.

**Fajl 03:**
- #2 Kropf, *The handbook of urban morphology* — OL ISBN 978-1-118-74769-8 (Wiley) + Crossref DOI 10.1002/9781118747711 (2017) — potvrđeno;
- #11 SUMP guidelines 2. izd. 2019 — direktni PDF i dalje 403 (bot-blok); OL/CR bez zapisa; postojanje samo preko domena
  EC (urban-mobility-observatory.transport.ec.europa.eu) — **sadržaj ostaje nepročitan** (granica provere);
- #26 GFDRR *BiH floods 2014: Recovery needs assessment* — gfdrr.org PDF 403 (bot-blok); World Bank Documents API v3
  potvrđuje projekat BiH Floods Emergency Recovery Project P151157 (2014, 6 dokumenata); Crossref beleži srodne procene
  (npr. SIGMA 10.1787/5jm0xw4qn45f-en) — **sadržaj ostaje nepročitan** (granica provere).

**Fajl 04 (sve 3 zatvorene, [O-K48] — primarni PDF-ovi preuzeti i pročitani):**
- A5 — „Sl. novine SBK" br. 7/2017 (2,6 MB) i br. 10/2023 (7,7 MB) sa www.sbk-ksb.gov.ba/index.php/dokumenti; u tekstu 10/2023:
  PP SBK/KSB 2005–2025 („Sl. novine SBK/KSB" br. 2/06) + „Izmjena i dopuna Prostornog plana" sa produženjem na 2005–2030;
  Scribd kopija više nije potrebna;
- C5 — Strategija razvoja turizma Opštine Travnik 2018–2022, sogfbih.ba PDF, HTTP 200, 7 046 124 B,
  sha256 6268171a683e8960…, 517 KB teksta, „2018–2022" i 738× „Travnik";
- C6 — Elaborat zaštite izvorišta Plava voda, jprvplavavoda.ba PDF, HTTP 200, 4 738 932 B, sha256 ac76e1bcfcb4b6b6…,
  222 KB teksta, I/II/III zaštitne zone.

**D7 (fajl 01) — sadržaj PDF-a pročitan:** af.unsa.ba PDF, HTTP 200, 18 359 572 B, sha256 19e3f0c689bc23e3…, 238 KB teksta:
„Brownfield Development in Sarajevo: Sarajevo Brownfield Urban Regeneration Project", ur. Roland Krebs i Andrea Pavlović,
izdavač University of Sarajevo, Faculty of Architecture; tekst potvrđuje „identification of 24 brownfield sites in the City
of Sarajevo" i izbor dve lokacije višekriterijumskom analizom — Kvadrant B (Marijn Dvor) i Centralna železnička radionica
Vaso Miskin Crni (Novo Sarajevo). Podaci iz D7 više nisu [V].

## Doslednost

Lanac regenerisan: `registar.cjs` (481 zapis, bez promene broja), `mapa.cjs`, `pojmovnik.cjs` (0 grešaka),
kapija `alati/kriterijum.cjs .` → **PADA 0**. Audit 37 `--brzo`: 731 red, **0 neuspelih**, 97 raw bez manifesta
(sa zabeleženim poreklom). Kriterijum gotovog plana ostaje ispunjen (alat 83, docs/12).

## Granica provere

OpenAlex i Google Books vraćaju 429 bez API ključa (isto kao K47) — za knjige korišćeni Crossref + Open Library.
Direktni PDF-ovi SUMP 2019 (EC) i GFDRR RNA 2014 vraćaju 403 bot-blok; ReliefWeb blokira bot sa 406. Njihov sadržaj
ostaje nepročitan i to je zabeleženo u fajlu 03. Tekstovi knjiga iz fajla 02 nisu otvarani (izdavači blokiraju);
za citiranje u nastavnom tekstu i dalje važi pravilo „proveriti na izvoru pre citiranja“.
