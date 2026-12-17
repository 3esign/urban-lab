# Urban Lab „Ekonomija grada“

Uporedna prostorno-ekonomska baza, web GIS i nastavni materijali za pet gradova: **Beograd, Zagreb, Sarajevo, Novi Pazar i Travnik**.
Cilj je laboratorija u kojoj se isti podaci gledaju kroz različite ekonomske modele i skale, od parcele do makro-regiona.

- **2D/3D GIS uživo:** https://3esign.github.io/urban-lab/
- **Prezentacije za projekciju (PDF 01–03):** https://3esign.github.io/urban-lab/projekcija/
- **Predavanje 1 (HTML + Atlas 40 primera):** https://3esign.github.io/urban-lab/predavanje/
- **Predavanje 2 — Svetski primeri (HTML):** https://3esign.github.io/urban-lab/svet/

*Comparative spatial-economics database, web GIS, and lecture decks for five cities in Serbia, Croatia and Bosnia and Herzegovina. Documentation is in Serbian.*

## Stanje

| Deo | Stanje |
|---|---|
| Baza v4.2 (SQLite) | 86 tabela, 28 pogleda, 418 dosijea zona; gradi se skriptama iz javnih izvora |
| 3D osnove zgrada | Prave OSM osnove za **32.351 / 32.385 zgrada (99,9%)** u bazi (`docs/09`, `osnove_pokrivenost.md`); izvezene i u javni statički GIS (`docs/data/city/*/buildings3d.geojson`) |
| Analitičke studije (OP1–OP5) | Sve zatvorene: **OP1** GHSL gustina (`docs/25`), **OP2** poreske/zemljišne zone za svih 5 gradova (BG/NP + SA/ZG/TR, `docs/26`), **OP3** centralnost × pekare (`docs/22`), **OP4** LVC analiza 5 gradova (`docs/23`, `docs/26`), **OP5** TED/EJN vs NP nabavke (`docs/24`) |
| API server | radi; samo čita bazu, bez npm zavisnosti |
| Web interfejs (mapa 2D/3D) | statički sajt u `docs/`, objavljen preko GitHub Pages; radi bez servera i bez baze |
| Ponovljivost i audit | `scripts/83_kriterijum_gotovog.py` ispunjen (`docs/12`: 0 otvorenih neuspelih, 97/97 poreklo raw fajlova); `scripts/73_replay_manifest.py --mode static-only` sa offline testovima |

## Šta je u repozitorijumu

| Putanja | Sadržaj |
|---|---|
| `docs/` | GitHub Pages sajt: 2D/3D GIS (`index.html`, `app.js`, `styles.css`, `data/` ~40,7 MB) + prezentacije (`projekcija/`, `predavanje/`, `svet/`) |
| `urban_lab_app/` | `server.mjs` (Node 24, ugrađeni `node:sqlite`), `tools/export_static.mjs`, `tests/` |
| `urban_lab_db/scripts/` | 94 Python skripte + offline testovi: sakupljanje, obrada, gradnja baze, analize; redosled u `INDEX.md` |
| `urban_lab_db/schema_v4/` | šema v4, migracija v4.2, JSON ugovor NLP→GIS |
| `urban_lab_db/manifest.jsonl` | poreklo svakog preuzimanja: URL, SHA-256, status, relativna putanja |
| `urban_lab_db/curated/boundaries/` | GeoJSON slojevi (granice, zone, landuse, koridori, prave OSM osnove zgrada) |
| `urban_lab_db/curated/tables/`, `analysis/` | CSV izvozi, metrike, matrice prava i OP1–OP5 studije |
| `urban_lab_db/docs/` | dokumenti `00`–`26` po redosledu nastanka (`00_INVENTAR.md` je generisan popis) |

## Šta nije u repozitorijumu

- `urban_lab_db/raw/` — sirovi preuzeti fajlovi (u `.gitignore`, 0 fajlova u git-u).
- `urban_lab_db/curated/*.sqlite` — baze v3 i v4.2 (iznad GitHub granice od 100 MB po fajlu; u `.gitignore`).

Bez baze v4.2 ne rade lokalni API server i ponovni izvoz; sajt u `docs/` radi i bez nje jer čita izvezene fajlove. `manifest.jsonl` čuva URL i SHA-256 svakog sirovog fajla; alat za proveru ponovljivosti je `urban_lab_db/scripts/73_replay_manifest.py --mode static-only`.

## Pokretanje

Potrebni su Node 24+ i Python 3.12+, i baza na putanji `urban_lab_db/curated/urban_lab_5cities_v4.sqlite`.

```
npm start          # server na http://127.0.0.1:8787
npm test           # provera svih API ruta za pet gradova
npm run export     # baza → statički fajlovi u docs/data/ (posle svake promene baze)
npm run test:site  # provera sajta u headless Chrome-u; prima i URL, npr. adresu na Pages
python urban_lab_db/scripts/36_build_inventory.py   # osvežava inventar
```

Promenljive okruženja: `URBAN_LAB_DB` (putanja baze za server), `PORT`, `HOST`, `URBAN_LAB_DB_DIR` (koren podataka za skripte), `URBAN_LAB_SCRATCH` (privremeni arhivi; podrazumevano `.scratch/`).

## Interfejs (GitHub Pages)

Pages ne pokreće server, pa sajt ne zove API: `export_static.mjs` podiže `server.mjs`, snima svaki sloj kao GeoJSON, dosije za 418 zona i indeks pretrage u `docs/data/`. Lokalni server služi isti `docs/` folder, pa je lokalni prikaz isti kao objavljeni.

- **Gradovi i skale:** pet gradova; XS–XL uključuje odgovarajuće slojeve i zum.
- **Slojevi:** opštine/četvrti, mjesni odbori i naselja, poreske zone, mreža 1 km, Ookla, pekare i pijace, 3D zgrade (prave OSM osnove), rent-gap parcele, javni prevoz, izbori, nabavke, zaleđe, dnevne migracije, namena zemljišta, koridori.
- **Sočivo:** boji zone po izabranom pokazatelju, na skali zajedničkoj za svih pet gradova.
- **Nivo poverenja (A1–D):** filtrira objekte na mapi i redove u dosijeu.
- **Dosije zone:** pregled, prostor, politika, dokazi.
- **Donja tabla:** uporedna tabela, šta-ako model pekare, studije događaja, izvori i granice.

Granice statičkog izdanja: filter poverenja u dosijeu uklanja redove iz lista, ali zbirni brojevi ostaju nad svim nivoima; za Novi Pazar je izvezeno 8.000 najviših od 17.200 zgrada; 3D zgrade u `docs/data/` koriste prave OSM poligone (11.162 složenih poligona >5 temena među 23.185 izvezenih zgrada; preostalih 34 zgrada bez OSM podudaranja u bazi su kvadri). Podloga mape su OpenStreetMap pločice, a MapLibre GL se učitava sa unpkg.com.

## Skale

Podaci su organizovani po skalama: **XS** (parcela, zgrada), **S** (ulica, kvart, lokalni lanci snabdevanja), **M** (grad i opštine), **L** (zaleđe i dnevne migracije), **XL** (koridori, makro-region). Opis je u `urban_lab_db/docs/01_ARHITEKTURA_BAZA_I_INTERFEJSA_SMLXL.md`.

## Licence, izvori i prava

- **Kod i alati:** **MIT licenca** ([LICENSE](LICENSE)).
- **Podaci i slojevi:** svaki izvor je proveren (`urban_lab_db/docs/07_PRAVA_IZVORA.md`, `curated/analysis/PRAVA_IZVORA_MATRICA.md`) i pokriven operativnom odlukom ([NOTICE.md](NOTICE.md), `urban_lab_db/docs/10_LICENCA_I_PRAVA_ODLUKA.md`). Izvedeni OSM slojevi idu pod **ODbL 1.0** (*© OpenStreetMap contributors*), a javni statički paket `docs/data/` kao celina namenjen je **nastavi, istraživanju i nekomercijalnoj javnoj upotrebi** zbog uključenih NC slojeva (Ookla `CC BY-NC-SA 4.0`, RIK `CC BY-NC-ND 3.0 RS`).
- **Prezentacioni fontovi:** Space Grotesk i JetBrains Mono pod **SIL OFL 1.1**.
