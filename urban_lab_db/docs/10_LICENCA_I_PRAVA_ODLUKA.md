# 10 — Konačna odluka o licenci i matrici prava (zatvaranje pravnog bloka)

Datum odluke: **2026-12-17** (zatvara predlog iz `10_LICENCA_PREDLOG.md` i svih 31 izvor grupe C iz `curated/analysis/PRAVA_IZVORA_MATRICA.md`).

## 1. Odluka za kod i repozitorijum

1. **Licenca koda:** **MIT** — upisano u koren repozitorijuma (`LICENSE`, nosilac: Semir Poturak, 2026).
2. **Sirovi podaci (`urban_lab_db/raw/`) i SQLite baze (`*.sqlite`):** ostaju trajno u `.gitignore` (**0 praćenih fajlova** u javnom Git repozitorijumu). Ponovljivost obezbeđuju `manifest.jsonl` (SHA-256 + URL) i `scripts/73_replay_manifest.py --mode static-only`.
3. **Izvedeni slojevi (`curated/`, `docs/data/`):** ostaju pod licencama svojih izvora (vidi `NOTICE.md`):
   - OSM izvedeni slojevi (3D osnove zgrada, namena zemljišta, pekare/POI, prevoz): **ODbL 1.0** uz `© OpenStreetMap contributors`.
   - Otvoreni statistički i prostorni slojevi (World Bank, Eurostat, CORDIS, GHSL, geoBoundaries, data.gov.rs, APR, data.zagreb.hr 14/15, DZS, RZS, OpenAlex): **CC0 / CC BY 4.0 / OD RH / SODL RS** uz atribuciju i oznaku izmena.
   - Paket `docs/data/` kao celina objavljuje se za **nastavu, istraživanje i nekomercijalnu javnu upotrebu** zbog uključenih NC slojeva (Ookla `CC BY-NC-SA 4.0`, RIK `CC BY-NC-ND 3.0 RS`).

## 2. Odluka za svih 31 izvor grupe C (`PRAVA_IZVORA_MATRICA.md`)

Svaki od 31 izvora grupe C razvrstan je u jedan od tri operativna podrežima (bez naknadnog objavljivanja tuđeg zaštićenog sadržaja):

### Podrežim C1 — Isključivo lokalno u `raw/`, zabranjena redistribucija fajlova i tekstova (17 izvora)

| # | Izvor (host) | Razlog iz registra | Operativno pravilo |
|---:|---|---|---|
| 1 | Paragraf demo (`demo.paragraf.rs`) | Sva prava zadržana; samo direktno čitanje | Ostaje u `raw/` (van gita); u radu se citira isključivo Službeni list BG/NP (propisi nisu autorsko delo po ZASP čl. 6). |
| 2 | FGU RCN Izvještaj 2024 (`www.katastar.ba`) | Sva prava zadržana; ograničenje namene | PDF ostaje u `raw/`; ne redistribuiraju se PDF ni cele tabele; dozvoljen samo citat pojedinačnih činjeničnih proseka uz „Izvor: FGU RCN 2024“. |
| 3 | IPP FBiH katalog (`metapodaci.ippfbih.gov.ba`) | 370/404 ograničeno ili na zahtev | Katalog JSON ostaje u `raw/`; ne preuzimaju se vektorski skupovi; metapodaci se ne objavljuju u celosti. |
| 4 | IUS-INFO (`www.iusinfo.hr`) | Sva prava zadržana; zabranjena distribucija | Ostaje u `raw/`; za budžet Zagreba koristi se isključivo službeni CSV `data.zagreb.hr`. |
| 5–17 | 13 RSS medija (`www.danas.rs`, `n1info.rs`, `freemedia.rs`, `novaekonomija.rs`, `drukciji.ba`, `www.fokus.ba`, `www.poslovni.hr`, `www.zagreb.info`, `rtvnp.rs`, `radiostoplus.com`, `www.biznisinfo.ba`, `tntportal.ba`, `travnik-grad.info`) | Autorska prava medija / ograničeno preuzimanje | Sirovi RSS XML fajlovi ostaju u `raw/` (van gita). U javnom `search.json` stoje isključivo bibliografski pokazivači (naslov, datum, link ka originalu), bez tela članka i bez fotografija. |

### Podrežim C2 — Samo nekomercijalna nastava i istraživanje (NC), uz obaveznu atribuciju (3 izvora)

| # | Izvor (host) | Licenca | Operativno pravilo |
|---:|---|---|---|
| 18 | Ookla Open Data (`ookla-open-data.s3.amazonaws.com`) | `CC BY-NC-SA 4.0` | Ostaje u `docs/data/city/*/ookla.geojson` za nekomercijalnu nastavu/istraživanje uz obaveznu Ookla atribuciju u `NOTICE.md`; za eventualnu komercijalnu verziju sloj se isključuje. |
| 19 | Open-Meteo (`air-quality-api.open-meteo.com`, `archive-api.open-meteo.com`) | `CC BY 4.0` (besplatni API samo NC) | Samo nastava i istraživanje uz atribuciju Open-Meteo; komercijalna upotreba zahteva komercijalnu licencu API-ja. |
| 20 | Rezultati izbora RS 2023 (`rezultatiizbora.rs; rik.parlament.gov.rs`) | `CC BY-NC-ND 3.0 RS` (RIK) / MIT (kod) | Ostaje u `docs/data/city/{beograd,novi_pazar}/elections.geojson` za nekomercijalnu nastavu/istraživanje, jasno označeno kao nezavisna analiza Urban Lab-a; bez imena članova biračkih odbora. |

### Podrežim C3 — Javni propisi, budžeti i državni portali bez izričite licence: samo činjenice i agregati uz izvor (11 izvora)

| # | Izvor (host) | Status / osnova | Operativno pravilo |
|---:|---|---|---|
| 21 | Lokalne kopije odluka o zonama BG/NP (`raw`) | Propisi nisu autorsko delo (ZASP čl. 6) | Sirove HTML kopije ostaju u `raw/`; izvedeni GeoJSON i tabele cena objavljuju se uz punu referencu na Službeni list BG (82/2025, 96/2022) i NP (14/2025, 4/2026). |
| 22 | e-Javne nabavke BiH (`open.ejn.gov.ba`) | Pročitano, bez licence | Sirovi OData zapisi ugovora ostaju u `raw/` (van gita); u javnom `docs/data/city/*/procurement.geojson` i studiji `docs/24` objavljuju se **isključivo gradski zbirovi i agregati** (bez pojedinačnih ugovora/firmi) uz „Izvor: AJN BiH e-Nabavke“. |
| 23 | Portal javnih nabavki RS (`jnportal.ujn.gov.rs`) | Pročitano, bez licence | Sirovi zapisi ostaju u `raw/`; javno samo agregati broja oglasa (2018–2020) uz navođenje UJN / `data.gov.rs` (SODL). |
| 24 | RZS Srbije — GIS (`gis.stat.gov.rs`) | Pročitano, `copyrightText` prazan | Sirove REST datoteke ostaju u `raw/`; izvedeni pokazatelji (mreža 1 km, naselja) koriste se za nastavu/istraživanje uz „Izvor: RZS, Preračunao: Urban Lab“ (nacrt upita u `docs/08`). |
| 25 | FZS FBiH (`fzs.ba; www.fzs.ba`) | Bez izričite licence; traži izvor | PDF-ovi ostaju u `raw/`; u bazi i analizama koriste se samo pojedinačne činjenične statističke vrednosti uz „Izvor: FZS FBiH“. |
| 26 | Ministarstvo finansija KS (`mf.ks.gov.ba`) | Bez izričite licence | Budžet KS 2026 PDF ostaje u `raw/`; javno samo budžetske cifre kao javne činjenice uz „Izvor: MF KS, Budžet 2026“. |
| 27 | ZPR KS (`zpr.ks.gov.ba`) | Bez izričite licence | PDF ostaje u `raw/`; javno samo pojedinačni pokazatelji uz navođenje ZPR KS i izvornog organa. |
| 28 | Općina Travnik (`opcinatravnik.com.ba`) | Bez izričite licence | PDF-ovi budžeta i službenih novina ostaju u `raw/`; javno samo budžetske cifre i zakonske zone (Sl. novine Općine Travnik 08/2023) uz punu referencu. |
| 29 | Grad Novi Pazar — budžet 2026 (`www.novipazar.rs`) | Bez izričite licence (2019–2024 su SODL na data.gov.rs) | PDF ostaje u `raw/`; javno samo usvojene budžetske cifre uz „Izvor: Grad Novi Pazar, Budžet 2026“. |
| 30 | CIK BiH (`www.izbori.ba`) | ZOSPI BiH (ponovna upotreba bez naknade za objavljene dokumente) | Sirovi JSON ostaje u `raw/`; agregirani rezultati izbora po jedinicama u bazi uz „Izvor: CIK BiH, www.izbori.ba“. |
| 31 | Grad Zagreb — Popis 2021 PDF (`www.zagreb.hr`) | Ponovna upotreba uz navođenje izvora i linka (`uvjeti-koristenja/2048`), podaci DZS (OD) | PDF ostaje u `raw/`; podaci se koriste uz „Izvor: Grad Zagreb (GUGEOSP, obrada DZS Popis 2021), www.zagreb.hr“. |

## 3. Novi izvori iz OP2 (krugovi 1–3)

- `aktio.ba` (pun tekst službenih akata iz Službenih novina KS 2026 — propisi općina Centar, Stari Grad, Novi Grad, Ilijaš): sirovi HTML/TXT ostaju u `raw/sarajevo/op2/`; javno idu izvedeni CSV/JSON/MD uz referencu na glasilo i URL.
- `www.zagreb.hr` (*Izvješće o tržištu nekretnina Grada Zagreba za 2025. godinu*, objavljeno 2026.): zakonski javni dokument po NN 78/15; PDF ostaje u `raw/zagreb/op2/`; javno idu izvedene tabele (`bid_rent_tax_zones_zg_2026.csv`, `_naselja.csv`) uz „Izvor: Grad Zagreb, Procjeniteljsko povjerenstvo, www.zagreb.hr“.
- `opcinatravnik.com.ba` (*Službene novine Općine Travnik br. 08/2023* i *Odluka o komunalnoj naknadi*): općinski propisi; PDF-ovi ostaju u `raw/travnik/op2/`; javno idu izvedene tabele uz punu referencu na glasilo.

## 4. Novi izvori iz konsolidacije Kantona Sarajevo (skripta 95)

- Zvanični usvojeni budžeti za 2026. godinu Grada Sarajeva (`gradskovijece.sarajevo.ba`) i svih 9 općina KS (`centar.ba`, `starigrad.ba`, `novosarajevo.ba`, `novigradsarajevo.ba`, `opcinailidza.ba`, `vogosca.ba`, `hadzici.ba`, `ilijas.ba`, `trnovo.ba`): podrežim **C3** (službeni javni budžeti — nisu autorsko delo); izvorni PDF/ZIP fajlovi ostaju isključivo u `raw/sarajevo/budzeti_2026/` (van gita, sa SHA-256 u `manifest.jsonl`), a javno idu konsolidovane tabele (`sarajevo_konsolidacija_2026.csv/.json/.md`, `docs/27`) uz punu referencu na svaki organ i URL.

*Napomena: Ovaj dokument beleži operativnu politiku projekta i ne zamenjuje formalni pravni savet.*
