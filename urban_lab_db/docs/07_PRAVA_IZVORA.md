# Urban Lab - prava izvora (generisano)

Generisano skriptom `scripts/41_prava_izvora.py` iz `curated/analysis/prava_izvora.json` i `manifest.jsonl`. Ne uredjuje se rucno - dopuni JSON.

## Zbir

| Mera | Vrednost |
|---|---:|
| Hostova sa uspesnim preuzimanjem | 54 |
| Zapisa u registru | 13 |
| od toga potvrdjeno na izvoru | 9 |
| od toga nepotvrdjeno | 4 |
| Hostova bez ikakvog zapisa (nije proveren) | 37 |

## Potvrdjeno

### OpenStreetMap (Geofabrik izvodi), takodje maps.mail.ru/overpass zrcala
- Host: `download.geofabrik.de`
- Licenca: **ODbL**
- Uslovi: Navesti OpenStreetMap kao izvor; izvedena baza ide pod istom licencom (share-alike).
- Posledica: Izvedeni OSM slojevi (zgrade, landuse, POI) objavljivati pod ODbL uz atribuciju.
- Dokaz: https://www.openstreetmap.org/copyright (2026-12-04)

### Eurostat
- Host: `ec.europa.eu`
- Licenca: **CC BY 4.0**
- Uslovi: Navesti izvor i naznaciti izmene; komercijalna i nekomercijalna ponovna upotreba dozvoljena; izuzeti podaci trecih strana i podaci za zemlje van EU/EFTA 'mogu ne biti za komercijalnu upotrebu'.
- Posledica: Srpski/bosanski redovi Eurostata (zemlje van EU/EFTA) - komercijalna upotreba nije sigurna; za nastavu OK uz atribuciju.
- Dokaz: https://ec.europa.eu/eurostat/web/main/help/copyright-notice (2026-12-04)

### Open-Meteo
- Host: `air-quality-api.open-meteo.com; archive-api.open-meteo.com`
- Licenca: **CC BY 4.0 (podaci iz API-ja); besplatni API samo nekomercijalno**
- Uslovi: Atribucija; 'You may only use the free API services for non-commercial purposes'. Licence nizvodnih izvora (npr. ERA5/CAMS) nisu citane.
- Posledica: Nastava/istrazivanje OK; komercijalna upotreba trazi placeni plan.
- Dokaz: https://open-meteo.com/en/terms (2026-12-04)

### Ookla Open Data
- Host: `ookla-open-data.s3.amazonaws.com`
- Licenca: **CC BY-NC-SA 4.0**
- Uslovi: Atribucija po predlosku ('Speedtest by Ookla Global Fixed and Mobile Network Performance Maps was accessed on [datum] from AWS' ...), nekomercijalno, share-alike.
- Posledica: Ookla slojevi ne smeju u komercijalni proizvod; izvedeni materijal pod istom licencom.
- Dokaz: https://github.com/teamookla/ookla-open-data (2026-12-04)

### geoBoundaries gbOpen
- Host: `www.geoboundaries.org; github.com (geoBoundaries)`
- Licenca: **CC BY 4.0 / ODbL (po granici, zapis svake granice ima svoju licencu)**
- Uslovi: Atribucija geoBoundaries + link www.geoboundaries.org; citat Runfola et al. 2020; proveriti zapis svake granice pre ponovne distribucije.
- Posledica: U README navesti citat; zapise BIH ADM2/ADM3 proveriti pojedinacno (nije jos).
- Dokaz: https://www.geoboundaries.org/index.html#usage (2026-12-04)

### OpenAlex
- Host: `api.openalex.org`
- Licenca: **CC0 (podaci); API pod posebnim uslovima usluge**
- Uslovi: Svaki zapis pod CC0, atribucija nije obavezna ('Data from OpenAlex (openalex.org), CC0'). Uslovi usluge (API kljuc, budzet $1/dan besplatno) uredjuju pristup, ne ponovnu upotrebu podataka. Tekst uslova usluge nije citan.
- Posledica: Bibliografski podaci smeju u izvedenu bazu; navesti OpenAlex iz uljudnosti. Pri masovnom preuzimanju poštovati dnevni budzet API-ja.
- Dokaz: https://help.openalex.org/hc/en-us/articles/24397762024087-Pricing (2026-12-04)

### TED (javne nabavke EU)
- Host: `api.ted.europa.eu`
- Licenca: **Slobodna ponovna upotreba (Odluka Komisije od 12.12.2011); urednicki sadrzaj CC BY 4.0; metapodaci CC0**
- Uslovi: Obavestenja o nabavkama: 'can be freely reused, for commercial or non-commercial purposes' osim ako nije drugacije navedeno. Logo TED-a i prava trecih strana iskljuceni.
- Posledica: Podaci o nabavkama mogu u analizu i objavu; bez TED logotipa; navesti izvor.
- Dokaz: https://ted.europa.eu/en/legal-notice (2026-12-04)

### CORDIS (EU istrazivacki projekti)
- Host: `cordis.europa.eu`
- Licenca: **CC BY 4.0 (urednicki sadrzaj)**
- Uslovi: Navesti izvor i oznaciti izmene. Sadrzaj trecih strana i materijali korisnika grantova podlezu svojim uslovima; pojedinacna napomena o autorskom pravu ima prednost.
- Posledica: Podaci o projektima u izvedenoj bazi uz atribuciju i oznaku izmena. (Raniji URL /about/terms bio 404; tacna adresa je /about/legal.)
- Dokaz: https://cordis.europa.eu/about/legal (2026-12-04)

### Portal otvorenih podataka Srbije
- Host: `data.gov.rs`
- Licenca: **Licenca za koriscenje podataka (cl. 26 Zakona o elektronskoj upravi, Sl. glasnik 27/2018)**
- Uslovi: Komercijalna i nekomercijalna ponovna upotreba, bez naknade, neisključiva, bez vremenskog i teritorijalnog ogranicenja; pri svakoj upotrebi navesti izvor (izdavac, portal, datum preuzimanja, adresa); oznaciti izmene; podaci 'u originalnom obliku' bez garancije tacnosti.
- Posledica: Skupovi sa data.gov.rs se smeju koristiti uz atribuciju; skupovi koji nose drugu licenciju na stranici skupa idu po njoj (nije proveravano po skupu).
- Dokaz: https://data.gov.rs/terms (2026-12-04)

## Nepotvrdjeno (zapis postoji, uslov nije procitan)

### World Bank indikatori
- Host: `api.worldbank.org`
- Stanje: Opsti uslovi sajta trazi atribuciju i govori o nekomercijalnoj upotrebi 'ostalih materijala'; skupovi podataka imaju poseban dokument 'Terms of Use for Datasets' koji NIJE procitan (stranica vratila samo opste uslove).
- Posledica: Pre objave procitati stranicu Datasets terms/Data Catalog; do tada samo interna upotreba sa atribucijom.

### Otvoreni podaci Grada Zagreba (CKAN)
- Host: `data.zagreb.hr`
- Stanje: Naslovna ne navodi licencu. package_show za 'proracun' vraca license_id open-license, license_url data.gov.hr/otvorena-dozvola. Tekst dozvole NIJE citan (stranica nije vratila sadrzaj), ostalih skupova nema provere.
- Posledica: Sledece: package_show za svaki od preuzetih skupova (49 fajlova) pa tekst Otvorene dozvole sa data.gov.hr.

### Portal otvorenih podataka RH
- Host: `data.gov.hr`
- Stanje: Naslovna i /otvorena-dozvola nisu vratile tekst licence kroz alat za citanje (verovatno JS stranica).
- Posledica: Procitati tekst dozvole drugim putem (CKAN license_list ili PDF).

### e-Javne nabavke BiH (OData)
- Host: `open.ejn.gov.ba`
- Stanje: Korenski OData indeks ne sadrzi licencu niti uslove; link na uslove nije nadjen.
- Posledica: Do potvrde: ne objavljivati sirove zapise, samo agregate uz napomenu izvora; potraziti uslove na ejn.gov.ba.

## Hostovi bez zapisa - sledeci za proveru (po broju fajlova)

| Host | Fajlova | KB |
|---|---:|---:|
| popispoljoprivrede.stat.gov.rs | 21 | 1495 |
| openapi.apr.gov.rs | 14 | 159882 |
| gis.stat.gov.rs | 13 | 23456 |
| popis2022.stat.gov.rs | 7 | 1314 |
| api.gdeltproject.org | 6 | 86 |
| fzs.ba | 6 | 12621 |
| demo.paragraf.rs | 5 | 394 |
| opcinatravnik.com.ba | 5 | 2158 |
| mf.ks.gov.ba | 4 | 4171 |
| opendata.stat.gov.rs | 4 | 121375 |
| podaci.dzs.hr | 3 | 15095 |
| publikacije.stat.gov.rs | 3 | 8142 |
| www.izbori.ba | 3 | 30 |
| raw | 2 | 10674 |
| www.apprrr.hr | 2 | 19323 |
| www.danas.rs | 2 | 223 |
| www.novipazar.rs | 2 | 2247 |
| drukciji.ba | 1 | 40 |
| freemedia.rs | 1 | 113 |
| metapodaci.ippfbih.gov.ba | 1 | 795 |
| n1info.rs | 1 | 29 |
| novaekonomija.rs | 1 | 137 |
| opendata.arcgis.com | 1 | 6 |
| radiostoplus.com | 1 | 11 |
| rezultatiizbora.rs | 1 | 50180 |
| rtvnp.rs | 1 | 50 |
| sandzakpress.net | 1 | 50 |
| tntportal.ba | 1 | 98 |
| travnik-grad.info | 1 | 38 |
| www.biznisinfo.ba | 1 | 84 |
| www.fokus.ba | 1 | 34 |
| www.iusinfo.hr | 1 | 53 |
| www.katastar.ba | 1 | 2340 |
| www.poslovni.hr | 1 | 19 |
| www.zagreb.hr | 1 | 899 |
| www.zagreb.info | 1 | 151 |
| zpr.ks.gov.ba | 1 | 4146 |
