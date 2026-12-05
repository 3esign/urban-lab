# Literatura K49 — sadržaj PDF-ova SUMP 2019 (EC) i GFDRR RNA 2014 preko Wayback Machine ogledala

Datum: 2026-12-05 · Sveži krug 23 (profil GRADNJA, cilj: istrazuj teoriju literaturu knjige) · Model: mistral-large-4

## Šta je urađeno

K48 je ostavio dve stavke fajla 03 sa dokumentovanom granicom: direktni PDF-ovi vraćaju 403 bot-blok
(urban-mobility-observatory.transport.ec.europa.eu i gfdrr.org). K49 traži alternativna ogledala:

- novi alat u sesiji: `alati/k49-pdf-ogledala.cjs` (direktni URL-ovi, Wayback CDX otkrivanje, archive.org
  advancedsearch, World Bank WDS v3, ReliefWeb API v2) — sirovi odgovori u `inventar-sirovo/k49/`;
- **Wayback Machine ima capture oba PDF-a** (CDX, `application/pdf`, status 200); preuzeti `id_` verzijom:
  - F03-11 SUMP Guidelines 2. izd. 2019 — capture 20231213160104, 11 168 621 B,
    sha256 3fd1de6f244ff22eb88a41a01960ac99d0ef3b3cc63b7731dbc58178396da6a6, tekst 629 461 B;
  - F03-26 BiH Floods 2014 RNA — capture 20220119024452, 9 162 364 B,
    sha256 1fbd93e6ebae02dda45b6c0484817637a0212bbcbe838165243e6bcb966b5112, tekst 767 906 B;
  - fajlovi: `inventar-sirovo/k49/pdf/` (PDF + pdftotext .txt), dokaz `inventar-sirovo/k49/k49-pdf-ogledala.md`;
- literatura fajlovi ažurirani: `literatura/03` stavke 11 i 26 sa oznakom **[O-K49]** + ključni sadržaj,
  `literatura/README.md` (tabela fajlova, sekcija K47/K48/K49, provera-linkova napomena).

## Pročitan sadržaj — šta sada znamo iz primarnog teksta

**SUMP Guidelines 2019 (2. izd., Rupprecht Consult za EK, SUMPs-Up GA 690669, CC BY-NC-ND 4.0):**
SUMP ciklus = **4 faze × 3 koraka = 12 koraka**, razrađeno u **32 aktivnosti**; svaka faza počinje i završava
milestone-om. Faze: 1 Priprema i analiza, 2 Razvoj strategije, 3 Planiranje mera, 4 Implementacija i monitoring.
Milestoni: analiza problema i prilika zaključena → vizija/ciljevi/targeti dogovoreni → SUMP usvojen →
implementacija evaluirana. Time je potvrđena tvrdnja iz fajla 03 („SUMP ciklus: 4 faze, 12 koraka“).

**GFDRR RNA BiH 2014 (Vlada BiH, EU, UN, Svetska banka, GFDRR):**
- ukupan ekonomski uticaj poplava **2 037 380 549 EUR** (šteta 1 273 985 980 + gubici 763 394 569;
  FBiH 1,04 Mrd EUR, RS 968,30 Mil EUR, Brčko 29,60 Mil EUR; kurs 1 USD = 1,95583 BAM → oko 2,7–2,8 Mrd USD)
  — potvrđuje „oko 2,8 milijardi USD“ iz teksta fajla 03;
- izrična lokalna pouka: uz zaštitne radove moraju se usvojiti propisi o korišćenju zemljišta i prostornom
  planiranju „in parallel with flood protection activities“ — ograničenja gradnje u zonama sklonim poplavama,
  „decree on conditions and limitations regarding constructions and activities in flood risk areas“,
  preventivno prostorno planiranje i de-setiranje (primer Brčkog: 200 kuća iz plavne zone);
- dodatno: 70% plavne zone kontaminirano minama/NUS; nedovoljna ovlašćenja vodoprivrede da kontroliše
  korišćenje zemljišta (urbani razvoj, šumarstvo, poljoprivreda).

## Doslednost

Lanac regenerisan: `registar.cjs` (literatura/registar.json — 481 zapis iz 510 sirovih stavki), `mapa.cjs`,
`pojmovnik.cjs` (0 grešaka), kapija `alati/kriterijum.cjs` → **PADA 0**. Alat 83 (jednokratna provera celog
kriterijuma plana): **ISPUNJEN** — A: audit 37 `--brzo` 732 reda, 0 otvorenih neuspelih; B: 97/97 raw fajlova
bez manifesta sa zabeleženim poreklom; C: prave OSM osnove NP+TR aktivne u server.mjs; D: literatura sesije
provereno. Novi red u `manifest.jsonl` (alat 83), osveženi `audit_manifest.json` + `docs/01`, `docs/12`.

## Granica provere

Direktni sajtovi EC i GFDRR i dalje 403 za bota; ReliefWeb API v2 takođe blokira (403). Sadržaj je sada
pročitan preko Wayback Machine ogledala (javni arhivski servis, originalni digest iz CDX-a). Ostaju otvoreni:
licenca koda (čeka Semirovu odluku, predlog docs/10), glasilo FBiH 72/24 pre objave, regulacioni plan KZZ Travnika.
