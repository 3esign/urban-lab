# NOTICE — Licenciranje koda, atribucija izvora i režim podataka

Urban Lab „Ekonomija grada“ razdvaja licencu sopstvenog koda od prava nad podacima trećih strana.

## 1. Autorski kod i alati

Sav originalni kod (`urban_lab_app/`, `urban_lab_db/scripts/`, `urban_lab_db/schema_v4/`, `docs/app.js`, `docs/styles.css`, `docs/index.html`, prezentacioni alati) objavljen je pod **MIT licencom** ([LICENSE](LICENSE)).

## 2. Otvoreni podaci (grupe A i B — 18 izvora)

- **OpenAlex** (`api.openalex.org`) — **CC0 1.0** (bibliografski podaci; navodimo OpenAlex kao izvor).
- **OpenStreetMap** (Geofabrik izvodi, Overpass API) — **ODbL 1.0**. Izvedeni OSM slojevi (`osm_building_footprints_*.geojson`, `landuse.geojson`, `bakeries.geojson`, `transit.geojson`, `buildings3d.geojson`) objavljuju se pod **ODbL 1.0** uz obaveznu atribuciju: *© OpenStreetMap contributors* (https://www.openstreetmap.org/copyright).
- **Eurostat** (`ec.europa.eu`), **World Bank WDI** (`api.worldbank.org`), **CORDIS** (`cordis.europa.eu`), **GHSL R2023A** (JRC European Commission) — **CC BY 4.0** (uz napomenu za non-EU/EFTA redove Eurostata).
- **geoBoundaries gbOpen** (`www.geoboundaries.org`) — **CC BY 4.0 / ODbL** (Runfola et al., 2020).
- **Otvoreni podaci Republike Srbije** (`data.gov.rs`, `openapi.apr.gov.rs`) — **Srpska licenca za otvorene podatke (SODL, čl. 26 Zakona o elektronskoj upravi)**.
- **Republički zavod za statistiku (RZS)** (`stat.gov.rs`, `opendata.stat.gov.rs`, `popis2022.stat.gov.rs`, `popispoljoprivrede.stat.gov.rs`) — slobodna ponovna upotreba uz navođenje „Izvor: RZS“ i oznaku izmena.
- **Otvoreni podaci Republike Hrvatske i Grada Zagreba** (`data.gov.hr`, `data.zagreb.hr` 14/15 skupova, `podaci.dzs.hr`, `opendata.arcgis.com` Geoportal gradske tržnice) — **Otvorena dozvola RH (OD)** (izuzetak: skup `dkp_k_opcina.csv` bez potvrđene licence ostaje van javnog repozitorijuma).
- **TED EU** (`api.ted.europa.eu`), **APPRRR** (`apprrr.hr`), **GDELT Project** (`api.gdeltproject.org`), **SandzakPRESS** (`sandzakpress.net`) — ponovna upotreba uz obavezno navođenje izvora i linka.

## 3. Izvori sa ograničenjima ili bez izričite licence (grupa C — 31 izvor)

Svi sirovi preuzeti fajlovi (`urban_lab_db/raw/`) i SQLite baze (`*.sqlite`) nalaze se u `.gitignore` i **nisu deo javnog Git repozitorijuma**. Za svih 31 izvor grupe C iz `PRAVA_IZVORA_MATRICA.md` primenjuju se tri stroga podrežima (detaljna tabela u `urban_lab_db/docs/10_LICENCA_I_PRAVA_ODLUKA.md`):

1. **Podrežim C1 — Isključivo lokalno u `raw/`, bez redistribucije teksta i fajlova (17 izvora):**
   13 RSS medija (`danas.rs`, `n1info.rs`, `freemedia.rs`, `novaekonomija.rs`, `drukciji.ba`, `fokus.ba`, `poslovni.hr`, `zagreb.info`, `rtvnp.rs`, `radiostoplus.com`, `biznisinfo.ba`, `tntportal.ba`, `travnik-grad.info`), `demo.paragraf.rs`, `www.iusinfo.hr`, `www.katastar.ba` (FGU RCN PDF) i `metapodaci.ippfbih.gov.ba` (katalog GeoNetwork). Javni indeks sadrži samo bibliografske pokazivače (naslov, datum, izvorni URL) bez prenosa teksta.
2. **Podrežim C2 — Samo za nekomercijalnu nastavu i istraživanje (NC), uz atribuciju (3 izvora):**
   - **Ookla Open Data** (`docs/data/city/*/ookla.geojson`): **CC BY-NC-SA 4.0**. *Speedtest® by Ookla Global Fixed and Mobile Network Performance Maps*, pristup preko AWS Open Data; komercijalna upotreba zabranjena; izvedeni sloj deli se pod istom licencom.
   - **Open-Meteo**: **CC BY 4.0** (besplatni API isključivo za nekomercijalnu upotrebu).
   - **RIK / rezultatiizbora.rs** (`docs/data/city/*/elections.geojson` za BG/NP): **CC BY-NC-ND 3.0 RS** (izvor RIK; kod agregatora MIT). Isključivo nekomercijalna nastava/istraživanje; kartografski prikaz je nezavisna analiza Urban Lab-a, ne zvanični proizvod RIK-a.
3. **Podrežim C3 — Javni propisi, budžeti i državni portali bez izričite licence: samo činjenične vrednosti i gradski agregati uz navođenje izvora (11 izvora):**
   `fzs.ba`, `mf.ks.gov.ba`, `zpr.ks.gov.ba`, `opcinatravnik.com.ba`, `www.novipazar.rs` (budžet 2026 PDF), `www.zagreb.hr` (Popis 2021 / Izvješće o tržištu nekretnina), `www.izbori.ba` (CIK BiH — ZOSPI BiH), `gis.stat.gov.rs` (RZS GIS REST — samo izvedeni pokazatelji uz „Izvor: RZS“), `open.ejn.gov.ba` i `jnportal.ujn.gov.rs` (samo gradski agregati u `procurement.geojson`, bez objave sirovih pojedinačnih ugovora), te službeni propisi BG/NP/SA/TR (nisu autorsko delo po ZASP čl. 6; sirove kopije ostaju u `raw/`).

**Napomena o komercijalnoj upotrebi celog statičkog izvoza (`docs/data/`):** Zbog uključenih slojeva podrežima C2 (`ookla.geojson`, `elections.geojson` RS) i ODbL slojeva OSM, celokupan javni statički paket `docs/data/` namenjen je **nastavi, istraživanju i nekomercijalnoj javnoj upotrebi**. Za eventualnu komercijalnu upotrebu potrebno je ukloniti C2 (NC) slojeve i ispoštovati ODbL / CC BY / OD / SODL uslove za preostale slojeve.

## 4. Fontovi u prezentacijama

Prezentacije koriste lokalno ugrađene fontove **Space Grotesk** i **JetBrains Mono** pod **SIL Open Font License 1.1** (`OFL-spacegrotesk.txt`, `OFL-jetbrainsmono.txt`).
