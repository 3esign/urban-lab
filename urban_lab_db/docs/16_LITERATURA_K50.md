# Literatura K50 — glasilo FBiH 72/24 (primarni PDF) i regulacioni plan KZZ Travnika (nađen na sajtu Opštine)

Datum: 2026-12-05 · Sveži krug 25 (profil GRADNJA, cilj: istrazuj teoriju literaturu knjige) · Model: mistral-large-4

## Šta je urađeno

K50 je zatvorio poslednje dve otvorene stavke literature (fajl 04): "glasilo FBiH 72/24 pre objave" i
"regulacioni plan KZZ Travnika". Oba nalaza su primarni izvori, preuzeti i registrovani.

### 1. Službene novine FBiH br. 72/24 — primarni PDF pročitan [O-K50]

- Zvanični portal `www.sluzbenenovine.ba` postoji (200), ali `/Docs/index/fbih` traži prijavu; primarni PDF je na sajtu
  **FMPU** (Federalno ministarstvo prostornog uređenja):
  `https://fmpu.gov.ba/wp-content/uploads/2024/09/Zakon_prostorno_izmjene_i_dopune_72-24.pdf`
  — HTTP 200, 364 475 B, **sha256 `05ac839eab8b14e2456ed5dd2cfde604838b0da84f52b613a885cf226bc658e6`**, ponovo preuzet uživo 05.12.2026 (isti hash).
- Naslov u glasilu: SN FBiH, Godina XXXI, **Broj 72, petak 13. 9. 2024**, ISSN 1512-7079; Ukaz br. 01-02-1-398-01/24
  (Lidija Bradara, 10. 9. 2024); PD usvojio 24. 7. 2024, Dom naroda 5. 9. 2024; stupa na snagu 8. dana od objave.
- **Sadržaj (13 članova), pročitan iz PDF-a (pdftotext, 41 400 B):** novo poglavlje VIa **e-dozvole** (čl. 81c–81g,
  Vlada FBiH ima 3 mjeseca za Uredbu); kraći rokovi **30→15** i **20→15** dana; **lokacijska informacija u roku od 10 dana**,
  osnova = usvojeni detaljni planski dokumenti (zoning plan i/ili **regulacioni plan** i/ili urbanistički projekat); brisanje
  čl. 46b/46c/46d/46e; građevinski otpad; i **čl. 40. st. 1. nova t. 8: za područja proglašena historijskim urbanim
  krajolicima Federalno ministarstvo donosi rješenje o urbanističkoj saglasnosti na osnovu pozitivnog mišljenja nadležne
  općinske/gradske službe i Povjerenstva za očuvanje nacionalnih spomenika** — direktna veza sa KZZ Travnik (KONS 39/14).
- **Ispravka:** ranija tvrdnja da 72/24 sadrži "Komoru inženjera" bila je netačna — u tekstu glasila toga nema; fajl 04 ispravljen.

### 2. Regulacioni plan zone „KIZ" Travnik — nađen na zvaničnom sajtu Opštine [O-K50]

- Zvanični sajt je `https://opcinatravnik.com.ba` (stari pokušaji: `opcina-travnik.ba` → 406 i bez Wayback arhive;
  `travnik.gov.ba` ne razrešava DNS).
- Kategorija `/ba/dokumenti/prostorno-planska-dokumentacija/2483-regulacioni-planovi` ("Regulacioni planovi") sadrži
  **`RP_KIZ_MEDRESA_Layout1.pdf`** — HTTP 200, 926 614 B, **sha256 `b0619aa9649afbb4832a536a9a5e25cd21dccc094997469c99ab2a85dc8d6e94`**.
- Naslov u PDF-u: **„REGULACIONI PLAN 'KIZ' TRAVNIK"**, MJ 1:1000, **elaborat RP34/06, februar 2007**, investitor Općina
  Travnik, projektant Alija Gafi dipl. ing. arh., izvođač „GAMES" d.o.o. Travnik.
- Registri Službenih novina Općine Travnik 2008–2025 (preuzeti u sesiju) potvrđuju lokalitetne izmene RP „KIZ":
  **Donja Čaršija** i **Tafi/Taffi** (2009, pristupanje; 2024, usvajanje izmjene lokalitet Taffi), **Medresa**, Taffi i
  jugoistočni dio (2025).
- **Granica:** na sajtu je kao PDF objavljen samo lokalitet Medresa; kompletan konsolidovani tekst RP KIZ (svi lokaliteti)
  nije na mreži — za njega Služba za urbanizam Općine. U kategoriji 2482 („Prostorni planovi") postoji i
  `PP_Prirodne_kulturne_i_historijske_vrijednosti.pdf` (zaštitne zone u PP).

## Registracija i provera

- Novi fajlovi u `urban_lab_db/raw/travnik/`: `sn_fbih_72_24_zakon_prostorno_planiranje_2024.pdf`,
  `opcina_travnik_rp_kiz_medresa_layout1.pdf`; **+2 reda u `manifest.jsonl`** (734 ukupno, oba ok sa url/sha256).
- Audit 37 `--brzo`: **734 reda, 0 otvorenih neuspelih**, 97/97 raw fajlova bez manifesta sa zabeleženim poreklom.
- Alat 83 (jednokratna provera kriterijuma): **ISPUNJEN** — A: 0 neuspelih, B: 97/97 poreklo, C: prave OSM osnove
  NP+TR aktivne u server.mjs, D: literatura sesije proverena.
- Literatura sesije ažurirana: `literatura/04-bih-okvir-region-travnik.md` (oznaka [O-K50], stavke 1c i 8, pregled,
  kontradikcije 1 i 9) i `literatura/README.md`; sirovi dokazi u sesiji `inventar-sirovo/k50/` (`k50-nalaz.md`,
  `pdf/`, `opcina/` sa ppd stranicama, registrima 2008–2025 i RP KIZ PDF-om).

## Granica provere

- Portal glasila `sluzbenenovine.ba` za FBiH izdanja traži prijavu; PDF je verifikovan preko sajta FMPU (ministarstvo
  koje objavljuje glasilo) — hash ponovljen uživo.
- RP KIZ: samo lokalitet Medresa objavljen kao PDF; ostali lokaliteti dokumentovani kroz registre SN Općine, ne kroz fajlove.
- Licenca koda projekta i dalje čeka Semirovu odluku (predlog u docs/10).
