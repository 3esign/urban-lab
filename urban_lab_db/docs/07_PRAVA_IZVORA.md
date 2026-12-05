# Urban Lab - prava izvora (generisano)

Generisano skriptom `scripts/41_prava_izvora.py` iz `curated/analysis/prava_izvora.json` i `manifest.jsonl`. Ne uredjuje se rucno - dopuni JSON.

## Zbir

| Mera | Vrednost |
|---|---:|
| Hostova sa uspesnim preuzimanjem | 58 |
| Zapisa u registru | 49 |
| od toga potvrdjeno na izvoru | 38 |
| od toga procitano, bez licence (podrazumevano autorsko pravo) | 11 |
| od toga nepotvrdjeno (nije citano) | 0 |
| Hostova bez ikakvog zapisa (nije proveren) | 0 |

## Potvrdjeno

### OpenStreetMap (Geofabrik izvodi), takodje maps.mail.ru/overpass zrcala
- Host: `download.geofabrik.de; overpass-api.de; lz4.overpass-api.de; overpass.kumi.systems; overpass.private.coffee; maps.mail.ru`
- Licenca: **ODbL**
- Uslovi: Navesti OpenStreetMap kao izvor; izvedena baza ide pod istom licencom (share-alike). Overpass zrcala (overpass-api.de, lz4.overpass-api.de, overpass.kumi.systems, overpass.private.coffee, maps.mail.ru) poslužuju iste OSM podatke pod ODbL; njihov usage policy uređuje opterećenje servera, ne licencu podataka (provereno 2026-12-05: overpass-api.de/api/status odgovara). Overpass zrcala (overpass-api.de, lz4.overpass-api.de, overpass.kumi.systems, overpass.private.coffee, maps.mail.ru) poslužuju iste OSM podatke pod ODbL; njihov usage policy uređuje opterećenje servera, ne licencu podataka (provereno 2026-12-05: overpass-api.de/api/status odgovara).
- Posledica: Izvedeni OSM slojevi (zgrade, landuse, POI) objavljivati pod ODbL uz atribuciju.
- Dokaz: https://www.openstreetmap.org/copyright (2026-12-04; zrcala 2026-12-05)

### Eurostat
- Host: `ec.europa.eu`
- Licenca: **CC BY 4.0**
- Uslovi: Navesti izvor i naznaciti izmene; komercijalna i nekomercijalna ponovna upotreba dozvoljena; izuzeti podaci trecih strana i podaci za zemlje van EU/EFTA 'mogu ne biti za komercijalnu upotrebu'.
- Posledica: Srpski/bosanski redovi Eurostata (zemlje van EU/EFTA) - komercijalna upotreba nije sigurna; za nastavu OK uz atribuciju.
- Dokaz: https://ec.europa.eu/eurostat/web/main/help/copyright-notice (2026-12-04)

### World Bank indikatori
- Host: `api.worldbank.org`
- Licenca: **CC BY 4.0 (World Development Indicators i skupovi Svetske banke po defaultu); izuzeci po skupu**
- Uslovi: datacatalog.worldbank.org/public-licenses: Svetska banka licencira skupove podataka pod CC BY 4.0 (default za skupove koje sama proizvodi) - kopiranje, izmena i distribucija u bilo koju svrhu, ukljucujuci komercijalnu; obaveza samo da se navede izvor i naznace izmene. Izuzeci: ODbL (kad to trazi izvorni davalac), Microdata Research License, spoljne i posebne licence u metapodacima skupa. Stranica skupa WDI (0037712): 'Licensed under Creative Commons Attribution 4.0'. Svih 10 indikatora u manifestu (NY.GDP.PCAP.*, FP.CPI.TOTL.ZG, SL.UEM.TOTL.ZS, PA.NUS.FCRF, BX.*, NE.TRD.GNFS.ZS, NV.*) su WDI serije; licenca po pojedinacnom indikatoru (neki potiču od MMF/UN) nije proveravana.
- Posledica: WDI indikatori smeju u izvedenu bazu i objavu (i komercijalno) uz atribuciju Svetske banke i oznaku izmena. Raniji URL 'terms-of-use-for-datasets' nije bio citljiv; tacna adresa je /public-licenses.
- Dokaz: https://datacatalog.worldbank.org/public-licenses ; https://datacatalog.worldbank.org/search/dataset/0037712/world-development-indicators (2026-12-04)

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
- Posledica: Skupovi sa data.gov.rs se smeju koristiti uz atribuciju; skupovi koji nose drugu licenciju na stranici skupa idu po njoj (nije proveravano po skupu). [F3n10 sodl] Po skupu provereno za Grad Novi Pazar: 6 budzetskih skupova 2019-2024, svi license='sodl' (API); 19 fajlova preuzeto.
- Dokaz: https://data.gov.rs/terms (2026-12-04)

### Otvoreni podaci Grada Zagreba (CKAN)
- Host: `data.zagreb.hr`
- Licenca: **Otvorena dozvola (OD) - 14 od 15 skupova; 1 skup bez licence u metapodacima**
- Uslovi: package_show za svih 15 skupova iz manifesta (39 fajlova u manifestu po skupovima; 38 u 14 skupova + 1 fajl): 14 nose license_id open-license ('Otvorena dozvola (OD)'). Skup 8b8bc69a (Katastarska opcina - dkp_k_opcina.csv, 1 fajl) ima prazno polje licence. Tekst OD v. zapis data.gov.hr.
- Posledica: 14 skupova se sme koristiti i komercijalno uz izjavu o izvoru (Grad Zagreb, poveznica, datum izmene), oznaku izmena i poveznicu na dozvolu. Katastarska opcina (dkp_k_opcina.csv): licenca NIJE potvrdjena - ne objavljivati dok se ne potvrdi; upit Gradu Zagrebu ili DGU.
- Dokaz: curated/analysis/zagreb_licence_po_skupu.json (skripta 42_zagreb_licence_po_skupu.py, CKAN package_show po skupu) (2026-12-04)

### Portal otvorenih podataka RH
- Host: `data.gov.hr`
- Licenca: **Otvorena dozvola RH (Pravilnik MU, 29.6.2017, Prilog I.)**
- Uslovi: Tekst Prilog I citan iz PDF-a Pravilnika (kopija na sudovi.hr; sama stranica data.gov.hr je JS aplikacija bez teksta u paketu). Prostorno i vremenski neogranicena, besplatna, neiskljuciva uporaba; komercijalna i nekomercijalna; obaveze: izjava o izvoru + datum zadnje izmene (ili 'Sadrzi informacije tijela javne vlasti u skladu s Otvorenom dozvolom' uz poveznicu), poveznica na skup (URI), izmene moraju biti naznacene; zabranjeno nagovestavati sluzbenu podrsku pruzatelja. Cl. 4(4): podaci na portalu objavljuju se uz OD; metapodaci uvek uz OD. Cl. 6(3): dodatni uslovi ne mogu zabraniti komercijalnu uporabu. Broj NN (67/17) potice iz pretrage, nije u procitanom PDF-u.
- Posledica: OD se po sadrzaju priblizava CC BY. Za sve skupove sa license_id open-license navesti izvor, datum izmene, poveznicu na dozvolu; naznaciti izmene.
- Dokaz: https://sudovi.hr/sites/default/files/dokumenti/2023-02/Pravilnik%20o%20vrstama%20i%20sadr%C5%BEaju%20dozvola%20kojima%20se%20ure%C4%91uju%20uvjeti%20ponovne%20uporabe%20informacija.pdf; CKAN license_list data.gov.hr -> open-license = https://data.gov.hr/id/licence/otvorena-dozvola-rh (2026-12-04)

### RZS Srbije - opsta pravila sajta i portal otvorenih podataka
- Host: `opendata.stat.gov.rs; www.stat.gov.rs`
- Licenca: **Slobodna ponovna upotreba uz izvor (bez oznake standardne licence); RZS zadrzava autorska prava**
- Uslovi: stat.gov.rs/sr-Latn/copyright: podaci i fajlovi se mogu preuzimati, reprodukovati, distribuirati, deliti i koristiti komercijalno i nekomercijalno 'uz obavezno navodjenje RZS kao izvora'; izmene jasno naznaciti (ko i sta je menjao; predlozeni oblik 'Izvor: RZS; Preracunao/Modifikovao: ...; Napomena o izmeni: ...'); izuzeci gde je 'drugacije naznaceno' (fotografije sa Shutterstock/Pixabay). opendata.stat.gov.rs (Uslovi koriscenja): kopirati, distribuirati, prilagodjavati, menjati za bilo koju svrhu; svaki put oznaciti izvor, datum preuzimanja i izmene. Procitan je prvi deo stranice portala (100000 od ~187000 znakova).
- Posledica: RZS tabele u bazi smeju u izvedenu bazu i objavu (i komercijalno) uz 'Izvor: RZS', datum preuzimanja i oznaku izmena. Podsajtovi popisa i GIS nisu citani - v. sledeci zapis.
- Dokaz: https://www.stat.gov.rs/sr-Latn/copyright ; https://opendata.stat.gov.rs/odatasdgun/?id=sr-lat (2026-12-04)

### RZS Srbije - podsajtovi (popis poljoprivrede, popis 2022, publikacije)
- Host: `popispoljoprivrede.stat.gov.rs; popis2022.stat.gov.rs; publikacije.stat.gov.rs`
- Licenca: **Uslovi RZS: preuzimanje, umnozavanje, distribucija i upotreba (i komercijalna) uz navodjenje RZS kao izvora, osim ako nije drugacije naznaceno; bez imenovane licence**
- Uslovi: Podnozje popispoljoprivrede.stat.gov.rs i popis2022.stat.gov.rs: 'Uslovi koriscenja' vodi na www.stat.gov.rs/sr-cyrl/copyright/ (isti uslovi vaze). Uslovi RZS: datoteke i statisticki podaci smeju se preuzimati, umnozavati, distribuirati i koristiti komercijalno i nekomercijalno uz navodjenje RZS kao izvora; izmenjene/preracunate podatke treba jasno oznaciti kao izmenjene, uz izvor, naziv ko je menjao i opis izmene; fotografije su sa Shutterstock/Pixabay pod njihovim pravilima. Publikacije: lokalni PDF 'Opstine i regioni u Republici Srbiji 2025' (raw/common/rzs_opstine_i_regioni_2025.pdf) kaze 'Prilikom koriscenja podataka objavljenih u ovoj publikaciji obavezno je navesti izvor.' publikacije.stat.gov.rs vraca HTTP 403 iz ovog okruzenja, pa je njegova naslovna stranica nepregledana; zakljucak o njemu se oslanja na tekst publikacije i opste uslove RZS.
- Posledica: RZS podaci (popis 2022, popis poljoprivrede, publikacije) smeju u izvedenu bazu i objavu uz 'Izvor: RZS'; preracunate vrednosti oznaciti kao izmenjene (ko i sta). Fotografije sa sajta ne koristiti.
- Dokaz: https://www.stat.gov.rs/sr-Latn/copyright ; https://popispoljoprivrede.stat.gov.rs/ ; https://popis2022.stat.gov.rs/sr-Latn/ (2026-12-04)

### DZS Hrvatska (podaci.dzs.hr)
- Host: `podaci.dzs.hr`
- Licenca: **Otvorena dozvola (OD) - po izjavi DZS-a za sve skupove na njihovim stranicama**
- Uslovi: dzs.gov.hr/o-zavodu/pravo-na-pristup-informacijama/otvoreni-podaci/1812: 'svi skupovi podataka objavljeni na internetskim stranicama DZS-a dostupni su bez ogranicenja i za slobodnu upotrebu uz Otvorenu dozvolu'; podaci namijenjeni ponovnoj uporabi za komercijalnu ili nekomercijalnu svrhu. Tekst OD v. zapis data.gov.hr (izjava o izvoru, datum, naznaka izmena). Sam podaci.dzs.hr (pocetna) nema licencnu izjavu osim 'Copyright 2026 Republika Hrvatska - DZS'; izjava o odricanju odgovornosti ne sadrzi uslove ponovne uporabe (datoteke za javnu uporabu 'na vlastitu odgovornost'). Pojedinacni PDF-ovi (statisticke razglednice gradova, 15 MB) nisu posebno proveravani.
- Posledica: DZS tabele se smeju koristiti i komercijalno uz navodjenje 'Drzavni zavod za statistiku' kao izvora, datum i oznaku izmena. Pokrivenost izjave za podaci.dzs.hr domen izvedena je iz stranice dzs.gov.hr, ne sa podaci.dzs.hr.
- Dokaz: https://dzs.gov.hr/o-zavodu/pravo-na-pristup-informacijama/otvoreni-podaci/1812 (2026-12-04)

### APR Srbija - Open Data API (privredna drustva, finansijski izvestaji)
- Host: `openapi.apr.gov.rs`
- Licenca: **Srpska licenca za otvorene podatke (po data.gov.rs)**
- Uslovi: Obe stranice skupa na data.gov.rs (API za Registar privrednih drustava; API za Registar finansijskih izvestaja), izdavac Agencija za privredne registre: polje licence 'Српска лиценца за отворене податке'; stranice upucuju na data.gov.rs/terms (Licenca za koriscenje podataka, cl. 26 Zakona o elektronskoj upravi) - tekst v. zapis data.gov.rs: komercijalna i nekomercijalna upotreba, izvor + datum + adresa, naznaka izmena. Bez PIB, ulice, osnivaca i izbrisanih drustava u otvorenom API-ju (sekundarni izvor, nije proveravano ovde).
- Posledica: Skupovi APR u bazi (privredna drustva, RGFI; 160 MB) smeju u izvedenu bazu i objavu uz 'Agencija za privredne registre, Open Data API, datum preuzimanja, adresa'; izmene naznaciti. Opsti uslovi sajta apr.gov.rs nisu citani (starija UNDP ocena navodi nekomercijalni limit za opste uslove sajta) - vazi licenca skupa, ne sajta.
- Dokaz: https://data.gov.rs/sr/datasets/api-za-registar-privrednikh-drushtava/ ; https://data.gov.rs/sr/datasets/api-za-registar-finansijskikh-izveshtaja-baza-fi-za-privredna-drushtva/ (2026-12-04)

### Federalna uprava za geodetske i imovinsko-pravne poslove (FGU) - Registar cijena nekretnina, Izvjestaj 2024
- Host: `www.katastar.ba`
- Licenca: **sva prava zadrzana (naslovna), uz ogranicenje namene za geodetsku dokumentaciju**
- Uslovi: Podnozje naslovne: '© 2015 - Sva prava su zadržana'. Stranica /koristenje: 'Geodetska dokumentacija može se koristi samo za namjene za koje je izdata'; za podatke premjera, katastra nekretnina i zemljišta 'plaća se naknada'. Stranica izricito ne govori o autorskom pravu, ponovnoj upotrebi, navodjenju izvora ni o RCN izvestajima; nije jasno da li se odredbe odnose na javno dostupan PDF izvestaja. Geoportal RCN trazi registrovan nalog. [F3n9 status] Uslovi izricito procitani (stranica /koristenje + podnozje).
- Posledica: Najstroziji uslovi u registru. Javno preuzeti PDF koristiti samo za analizu i nastavu uz 'Izvor: FGU, Registar cijena nekretnina, Izvjestaj 2024'; ne preobjavljivati izvestaj ni izvedene tabele celih serija; ne uzimati podatke iz Geoportala. Pre objave upit FGU.
- Dokaz: https://www.katastar.ba/koristenje (2026-12-04)

### Grad Zagreb - Popis 2021 konacni rezultati (PDF, Gradski ured za gospodarstvo)
- Host: `www.zagreb.hr`
- Licenca: **Uvjeti koristenja www.zagreb.hr: ponovna upotreba uz navodjenje izvora (bez imenovane licence)**
- Uslovi: Stranica /uvjeti-koristenja/2048 (29.12.2020): dokumenti 'mogu se preuzimati bez ogranicenja, uz obvezno navodjenje izvora s linkom na www.zagreb.hr'; 'Ponovna upotreba podataka dopustena je, dakle, uz uvjet navodjenja njihova izvora.' Iskljuceni su sluzbene oznake Grada Zagreba i sadrzaj preuzet iz drugih izvora; korisnicima se savjetuje provjera obavijesti o autorskim pravima pojedinih dokumenata. Podnozje: 'Copyright 2026. Grad Zagreb, sva prava pridrzana.' PDF (popis 2021) nosi oznaku 'Izvor: DZS; obrada: GUGEOSP' i nema posebne obavijesti o autorskom pravu (pdftotext, trazeno izvor/autorsk/copyright/prava).
- Posledica: Sme se koristiti i prenositi uz 'Izvor: Grad Zagreb (GUGEOSP, obrada DZS Popis 2021), www.zagreb.hr' i link. Brojevi izvorno poticu od DZS - uz to navesti DZS; DZS Otvorena dozvola je potvrdjena u zapisu podaci.dzs.hr. Ostale dokumente sa www.zagreb.hr proveriti pojedinacno.
- Dokaz: https://www.zagreb.hr/uvjeti-koristenja/2048 (2026-12-04)

### APPRRR - Upisnik poljoprivrednika, broj PG-a 31.12.2021 i 2022 (XLSX)
- Host: `www.apprrr.hr`
- Licenca: **Otvoreni podaci APPRRR (Zakon o pravu na pristup informacijama) - slobodan pristup, ponovna uporaba komercijalna i nekomercijalna; imenovana licenca nije navedena**
- Uslovi: Dokument 'Otvoreni-podaci-APPRRR.docx' (stranica Pristup informacijama): 'Otvoreni podaci su podaci koji su javno i besplatno dostupni, a namijenjeni su ponovnoj uporabi u komercijalnu ili nekomercijalnu svrhu'; 'Pristup podacima: slobodan'; ucestalost godisnja. Dokument nabraja izdanje 'Upisnik_poljoprivrednika_broj_PG-a_31.12.2025.'; preuzeta izdanja 2021 i 2022 u dokumentu nisu imenovana - da vaze i za starija izdanja iste serije je zakljucak, ne citat. Podnozje: 'Copyright 2026. Agencija za placanja u poljoprivredi, ribarstvu i ruralnom razvoju'. Stranica Upisnik poljoprivrednika nema posebnu izjavu o licenci.
- Posledica: Analiza, nastava i objava izvedenih agregata uz 'Izvor: APPRRR, Upisnik poljoprivrednika'. Nema tekstualnog zahteva za navodjenje izvora ni imenovane licence - navesti ga svejedno. Za izdanja 2021/2022 po potrebi potvrda APPRRR (info@apprrr.hr).
- Dokaz: https://www.apprrr.hr/wp-content/uploads/2026/06/Otvoreni-podaci-APPRRR.docx (2026-12-04)

### CIK BiH - rezultati lokalnih izbora 2024 (API JSON)
- Host: `www.izbori.ba`
- Licenca: **nema licence na stranici; pravo ponovne upotrebe po ZOSPI BiH (Vodic CIK BiH pogl. 5): komercijalno i nekomercijalno, bez takse/naknade za objavljene dokumente**
- Uslovi: Naslovna stranica ima samo izbor jezika (bosanski, hrvatski, srpski, engleski); nema podnozja, uslova koristenja ni obavestenja o autorskom pravu. Stranica /Documents/ vraca 'This Web Page is suspended'. Uslovi nisu nadjeni - to nije dokaz da ih nema. [F3n6 vodic] PROCITANO (2026-12-04): stranica nema uslove koristenja ni oznaku autorskog prava (podnozje samo adresa CIK-a). Naslovna ima samo izbor jezika; nakon izbora jezika (/?Lang=3) stoji meni 'Pristup informacijama' (Default.aspx?CategoryID=65) sa Vodicem, Odlukom o visini naknade, Obrascem 2 'Zahtjev za ponovnu upotrebu dokumenata'. Vodic (pogl. 5, str. 16-18): 'Pravo na ponovnu upotrebu dokumenata u komercijalne ili nekomercijalne svrhe ... ima svaki korisnik prava na slobodan pristup informacijama' (ZOSPI); 'Institucija BiH ne naplacuje administrativnu taksu i naknadu za ponovnu upotrebu dokumenata kad dokumente objavljuje na sluzbenoj internet stranici'; zahtjev na Obrascu 2 podnosi se za dokumente koji nisu objavljeni, rjesenje u roku 15 dana; institucija 'daje podatke ... bez ogranicenja, za slobodnu upotrebu i u otvorenom formatu', uslove moze odrediti samo u opravdanim slucajevima i ne smiju biti diskriminirajuci; podaci zasticeni Zakonom o zastiti licnih podataka nisu otvoreni podaci. Odluka o visini naknade je skenirani PDF (bez tekstualnog sloja, nije procitana). Ogranicenje dokaza: Vodic je opsti propis o ponovnoj upotrebi, ne licenca za konkretan API; da li je JSON API (izbori.ba) 'sluzbena objava' nije izricito navedeno.
- Posledica: Rezultati izbora koje CIK BiH objavljuje na sluzbenoj stranici mogu se koristiti i u nastavi i u objavi (ZOSPI, komercijalno i nekomercijalno, bez naknade) uz navodjenje 'Izvor: CIK BiH, www.izbori.ba'; ne uzimati licne podatke osim imena kandidata iz objavljenih rezultata. Za dokumente koji nisu objavljeni: Obrazac 2. Pre objave sadrzaja iz API-ja koji nema stranicu na sajtu, nepotvrdjeno da je 'sluzbena objava' - u radu navesti da je preuzeto sa sluzbenog API-ja i drzati uz objavljene 'Potvrdjene rezultate'.
- Dokaz: https://www.izbori.ba/Documents/press/pristup_informacijama/vodic_za_pristup_informacijama-bos.pdf (raw/common/izbori_ba/izbori_vodic_pristup_informacijama.pdf) (2026-12-04)

### IPP FBiH - katalog metapodataka (GeoNetwork), upit 'Sarajevo'
- Host: `metapodaci.ippfbih.gov.ba`
- Licenca: **nema licence na nivou kataloga; po zapisu: 370/404 ograniceno ili na zahtjev, 8 uz naknadu, 3 tajnost; otvorena licenca ni u jednom**
- Uslovi: Naslovna stranica nema uslova. Sacuvani odgovor sadrzi 100 od 404 zapisa; polje legalConstraints u njima daje 147 navoda, vecinom ogranicenja, npr. 'Vektorski podaci imaju ograničeno koristenje i izdaju se na zahtjev' (21+10+7), 'ima ogranicenja javnom pristupu' (studije), 'Upotreba podataka dozvoljena je ... uz saglasnost Ministarstva kojom ce biti utvrdjena i naknada' (4), 'izdaje se na zahtjev uz naknadu' (6). Pdf tekstualni i graficki deo planova u 31 navodu 'nema ogranicenja javnom pristupu'. Ostalih 304 zapisa nisu citani. [F3n5 404] PROCITANO SVIH 404 zapisa (2026-12-04; raniji tekst o 100 zapisa je zamenjen). Katalog nema opste uslove; uslovi su po zapisu (legalConstraints). Po zapisu, najstroza oznaka: 370 zapisa ograniceno korisenje ili izdavanje na zahtjev (npr. 'Vektorski podaci imaju ogranicen pristup i izdaju se na zahtjev'), 8 izdavanje uz naknadu, 3 zasticeno tajnoscu, 1 'nisu dostupni za javni pregled ... ne ustupaju se trecim licima' (JP Autoceste FBiH), 15 samo 'nema ogranicenja javnom uvidu/pristupu', 5 'u skladu sa vazecim propisima', 2 bez polja. 301 zapis je mesovit: pdf tekstualni i graficki dio plana 'nema ogranicenja javnom pristupu' (uvid), a vektorski/dwg dio ogranicen. 'Nema ogranicenja javnom pristupu' je uslov pristupa (uvid), ne licenca za ponovnu upotrebu; nijedan zapis ne daje otvorenu licencu (CC/ODbL).
- Posledica: Preuzeti su samo metapodaci kataloga (404 zapisa), ne sami skupovi. Vektorske/dwg skupove NE preuzimati ni objavljivati bez pisanog odobrenja vlasnika zapisa (uglavnom opcine KS i FGU); pdf planove samo za uvid i citiranje uz izvor. Metapodaci se u radu koriste kao popis i upucivanje (naslov, vlasnik, identifikator), uz 'Izvor: IPP FBiH, metapodaci.ippfbih.gov.ba'. Sam tekst metapodataka nema izricit uslov ponovne upotrebe - ne objavljivati ih u celosti.
- Dokaz: urban_lab_db/raw/sarajevo/ippfbih_records_sarajevo_*.json (6 fajlova, 404 zapisa, polje legalConstraints) (2026-12-04)

### GDELT Project (DOC 2.0 API, upiti po gradovima)
- Host: `api.gdeltproject.org`
- Licenca: **nije imenovana licenca; 'unlimited and unrestricted use' uz obavezno citiranje**
- Uslovi: gdeltproject.org/about.html: 'all datasets released by the GDELT Project are available for unlimited and unrestricted use ... for any academic, commercial, or governmental use of any kind without fee'; 'You may redistribute, rehost, republish, and mirror any of the GDELT datasets in any form'; 'any use or redistribution of the data must include a citation to the GDELT Project and a link to this website'. Stranica ne imenuje CC ili drugu licencu (samo '(c) The GDELT Project 2013-2022'). Blog post o GDELT 2.0 nema uslova.
- Posledica: Metapodaci clanaka (naslov, URL, domen, ton) smeju u bazu i objavu uz citat 'GDELT Project' i link gdeltproject.org. Naslovi i tekstovi samih clanaka pripadaju izdavacima - ova izjava ih ne pokriva; ne objavljivati njihove tekstove.
- Dokaz: https://www.gdeltproject.org/about.html (2026-12-04)

### Danas (RSS rubrike ekonomija i beograd)
- Host: `www.danas.rs`
- Licenca: **dozvoljeno preuzimanje teksta uz navodjenje izvora; fotografije i kolumne uz saglasnost**
- Uslovi: danas.rs/uslovi-koriscenja/: tekstovi se mogu preuzimati 'uz obavezno navodjenje izvora'; izuzetak 'Kolumne' i 'Licni stavovi' (potrebno 'prethodno odobrenje redakcije'); 'Fotografije nije dozvoljeno preuzimati bez prethodne saglasnosti'. Naslovna stranica: samo 'Copyright 1995-2025, dnevni list Danas'. Citano preko sazetka alata za citanje stranica, ne direktnim tekstom stranice - pre objave dosledno proveriti formulaciju.
- Posledica: RSS naslovi/sazetci za analizu OK uz navodjenje 'Danas'; ne preuzimati fotografije; kolumne i licne stavove ne reprodukovati bez odobrenja.
- Dokaz: https://www.danas.rs/uslovi-koriscenja/ (2026-12-04)

### Paragraf - demo izdanje propisa (BG/NP sluzbeni listovi)
- Host: `demo.paragraf.rs`
- Licenca: **sva prava zadrzana (Paragraf Lex d.o.o.); Propisi, Vesti i Obrasci samo za direktno citanje, bez kopiranja/umnozavanja**
- Uslovi: Stranica nije dostupna iz ovog okruzenja (ECONNREFUSED 46.4.52.202:443), uslovi nisu procitani. Pet sacuvanih fajlova su 'demo' izdanja komercijalnog izdavaca pravnih propisa. [F3n3 http] Ispravka: sajt JESTE dostupan - http://demo.paragraf.rs/ vraca 302 na /WebParagrafDemo/ (200, 202 KB, 'Paragraf Lex Demo'); raniji ECONNREFUSED bio je samo za https:443 (https nema slusaoca). Stranica je ICEfaces aplikacija; 'Informacije o licenci' je popup (accountPopup) ciji se tekst ne ucitava u statickom HTML-u, pa uslovi izdavaca i dalje nisu procitani. Potrebno: pregledac sa JS-om ili pisani upit izdavacu. [F3n4 alert] PROCITANO (headless Chrome, 2026-12-04): pri ulasku na http://demo.paragraf.rs/WebParagrafDemo/ izdavac prikazuje JS upozorenje: 'Svi dokumenti koji se nalaze u Paragraf Lex Demo verziji su pod autorsko pravnom zastitom i ne smeju se, bez dozvole Paragraf Lex d.o.o, kopirati ili umnozavati, niti koristiti u bilo koje svrhe osim za direktno citanje. Paragraf Lex d.o.o. zadrzava sva autorska prava na svim dokumentima, graficka resenja i funkcionalnosti iz Paragraf Lex Demo verzije. Tipovi dokumenata: Propisi, Vesti i Obrasci se mogu citati bez naknade. Ostalim dokumentima mozete pristupiti ukoliko se pretplatite na pravnu bazu Paragraf Lex. Paragraf Lex d.o.o. zadrzava pravo promene obima pristupa dokumentima.' Popup 'Informacije o licenci' nema dodatni tekst u prikazu.
- Posledica: Ne kopirati, ne umnozavati i ne redistribuirati tekst, HTML ni prikaz iz Paragrafa; koristiti samo za direktno citanje. Sami propisi nisu autorsko delo (ZASP cl. 6): za citiranje i objavu uzeti tekst iz sluzbenog lista (Sl. list grada Beograda / Novog Pazara), ne iz Paragrafa. Sacuvani demo fajlovi ostaju samo u raw/ (interna upotreba), van svake objave.
- Dokaz: http://demo.paragraf.rs/ (2026-12-04)

### N1 Srbija - RSS Biznis
- Host: `n1info.rs`
- Licenca: **sva prava zadrzana (bez licence)**
- Uslovi: Pravila koriscenja: sadrzaj se ne sme reprodukovati, distribuirati ni koristiti u komercijalne svrhe bez izricitog pristanka N1 portala.
- Posledica: raw/ je u .gitignore - RSS ostaje lokalno, nije u javnom repozitorijumu; u radu navoditi samo naslov, datum i link uz izvor; ne prenositi tekst; redistribucija nije dozvoljena.
- Dokaz: https://n1info.rs/pravila-koriscenja/ (2026-12-04)

### Free Media (Novi Pazar) - RSS
- Host: `freemedia.rs`
- Licenca: **autorska prava portala; uslovi preuzimanja navedeni**
- Uslovi: Internet sajtovi smeju bez saglasnosti preuzeti najvise prvih 200 karaktera, kompletan naslov i jednu fotografiju do 120x120 px, uz vidljiv izvor (Freemedia.rs) i pun URL bez nofollow.
- Posledica: raw/ je u .gitignore - RSS ostaje lokalno, nije u javnom repozitorijumu; citirati naslov + do 200 znakova + link; ne objavljivati cele tekstove.
- Dokaz: https://freemedia.rs/uslovi-koriscenja/ (2026-12-04)

### Nova ekonomija - RSS
- Host: `novaekonomija.rs`
- Licenca: **sva prava zadrzana (Business Info group d.o.o.)**
- Uslovi: Pravila koriscenja (sablon internet prodavnice): sadrzaj je vlasnistvo Business Info group; informacije su informativne i ne smeju se koristiti u komercijalne svrhe niti distribuirati trecim licima.
- Posledica: raw/ je u .gitignore - RSS ostaje lokalno, nije u javnom repozitorijumu; samo naslov + link uz izvor; bez redistribucije.
- Dokaz: https://novaekonomija.rs/pravila-koriscenja (2026-12-04)

### Drukciji radio 94.7 (Novi Travnik) - RSS
- Host: `drukciji.ba`
- Licenca: **autorska prava portala; pravila prenosenja sadrzaja**
- Uslovi: Dozvoljeno prenositi informacije iz clanaka samo bez prenosa delova originalnog teksta, uz obavezan izvor i link na originalni clanak; krsenje vodi pravnom postupku.
- Posledica: raw/ je u .gitignore - RSS ostaje lokalno, nije u javnom repozitorijumu; prepricavati cinjenice uz izvor i link; ne prenositi recenice iz teksta (lokalni izvor za Travnik).
- Dokaz: https://drukciji.ba/pravila-prenosenja-sadrzaja/ (2026-12-04)

### Fokus.ba - RSS biznis
- Host: `www.fokus.ba`
- Licenca: **autorska prava (Zakon o autorskom i srodnim pravima BiH, Sl. glasnik BiH 63/2010)**
- Uslovi: Uslovi koristenja: tekstualni, vizuelni i audio sadrzaji zasticeni; neovlasteno koristenje bez dozvole je krsenje; sadrzaj samo za licnu upotrebu.
- Posledica: raw/ je u .gitignore - RSS ostaje lokalno, nije u javnom repozitorijumu; samo naslov + link uz izvor; bez redistribucije teksta.
- Dokaz: https://www.fokus.ba/uslovi-koristenja/ (2026-12-04)

### Poslovni dnevnik - RSS
- Host: `www.poslovni.hr`
- Licenca: **sva prava pridrzana (Vecernji list d.o.o. / Styria)**
- Uslovi: Uvjeti koristenja: clanci o tekucim politickim, gospodarskim ili vjerskim pitanjima smeju se prenositi samo do 600 znakova, uz integritet izvora, ime izvora/autora i direktan link na originalni clanak.
- Posledica: raw/ je u .gitignore - RSS ostaje lokalno, nije u javnom repozitorijumu; citat do 600 znakova uz izvor, autora i link.
- Dokaz: https://www.poslovni.hr/uvjeti-koristenja (2026-12-04)

### Zagreb.info - RSS
- Host: `www.zagreb.info`
- Licenca: **sva prava zadrzana (Motus Media d.o.o.)**
- Uslovi: Uvjeti koristenja: zabranjeno javno prikazivanje, objavljivanje, prenosenje, reproduciranje, distribucija i izrada kopija sadrzaja ili dela bez izricitog pismenog dopustenja portala; sadrzaj samo za individualne potrebe.
- Posledica: raw/ je u .gitignore - RSS ostaje lokalno, nije u javnom repozitorijumu; najstroziji medij u registru: u radu samo naslov + link uz izvor; ne prenositi tekst.
- Dokaz: https://www.zagreb.info/uvjeti-koristenja (2026-12-04)

### RTV Novi Pazar - RSS
- Host: `rtvnp.rs`
- Licenca: **sva prava zadrzana**
- Uslovi: Uslovi koriscenja i politika privatnosti: RTV Novi Pazar ima autorska prava na sav sadrzaj (tekst, vizuelni, audio, baze, kod); neovlasceno koriscenje bilo kog dela je krsenje autorskih prava.
- Posledica: raw/ je u .gitignore - RSS ostaje lokalno, nije u javnom repozitorijumu; samo naslov + link uz izvor; dozvole za prenos nema.
- Dokaz: https://rtvnp.rs/politika-privatnosti-privacy-policy (2026-12-04)

### SandzakPRESS - RSS
- Host: `sandzakpress.net`
- Licenca: **dozvoljeno kopiranje uz navodjenje linka (rec izdavaca, bez imenovane licence)**
- Uslovi: Podnozje sajta: 'Dozvoljeno kopiranje uz navodjenje linka.' Nema zasebne stranice uslova; obim kopiranja nije definisan.
- Posledica: raw/ je u .gitignore - RSS ostaje lokalno, nije u javnom repozitorijumu; uz link na originalni clanak sme se citirati; autorski tekstovi/kolumne (/AutorskiRadovi/) pripadaju autorima - ne kopirati u celosti.
- Dokaz: https://www.sandzakpress.net/ (2026-12-04)

### Radio Sto plus (Novi Pazar) - RSS
- Host: `radiostoplus.com`
- Licenca: **autorska prava portala; uslovi preuzimanja navedeni**
- Uslovi: Internet sajtovi smeju bez saglasnosti preuzeti najvise prvih 200 karaktera, naslov i jednu fotografiju do 120x120 px, uz vidljiv izvor (Sto plus) i pun URL bez nofollow; radio/stampa celu vest uz izvor u prvim recenicama.
- Posledica: raw/ je u .gitignore - RSS ostaje lokalno, nije u javnom repozitorijumu; citirati naslov + do 200 znakova + link.
- Dokaz: https://www.radiostoplus.com/uslovi-koriscenja/ (2026-12-04)

### IUS-INFO - clanak o proracunu Zagreba
- Host: `www.iusinfo.hr`
- Licenca: **sva prava zadrzana (baze zasticene autorskim pravom)**
- Uslovi: Uvjeti koristenja: baze i pojedinacni clanci samo za vlastite potrebe; distribucija, objava na internet stranicama i reproduciranje u knjizi izricito zabranjeni.
- Posledica: Ne objavljivati i ne redistribuirati tekst clanka; za proracun grada Zagreba koristiti sluzbeni izvor (zagreb.hr / Sluzbeni glasnik).
- Dokaz: https://www.iusinfo.hr/o-tvrtki/uvjeti-koristenja (2026-12-04)

### Rezultati izbora RS 2023 po birackim mestima (rezultatiizbora.rs, podaci RIK)
- Host: `rezultatiizbora.rs; rik.parlament.gov.rs`
- Licenca: **CC BY-NC-ND 3.0 RS (izvor RIK); kod agregatora MIT**
- Uslovi: rezultatiizbora.rs: podaci su sluzbeni podaci RIK-a, JSON je javan, kod MIT. RIK (rik.parlament.gov.rs, podnozje): veb prezentacija je licencirana CC Autorstvo-Nekomercijalno-Bez prerada 3.0 Srbija; komercijalna upotreba trazi dozvolu RIK-a. Geokodiranje preko OSM/Nominatim.
- Posledica: Nastava je nekomercijalna - dopusteno uz navodjenje RIK-a kao izvora. ND: izvedene tabele/karte oznaciti kao nasu analizu, ne kao RIK-ov proizvod; bez komercijalne upotrebe; sloj 'biracki odbori 2026' (imena osoba) ne uzimati.
- Dokaz: https://rezultatiizbora.rs/o-sajtu.html ; https://www.rik.parlament.gov.rs/ (2026-12-04)

### Geoportal gradske trznice (ArcGIS Online Grada Zagreba)
- Host: `opendata.arcgis.com`
- Licenca: **Otvorena dozvola (OD, RH) - po CKAN metapodacima data.zagreb.hr za skup geoportal-gradske-trznice**
- Uslovi: ArcGIS item 55461536... (Feature Layer, vlasnik kmudronja, ArcGIS Online Grada Zagreba, access public): polja licenseInfo i accessInformation su prazna. Uslovi za www.zagreb.hr su potvrdjeni, ali nisu izricito vezani za ovaj item. [F3n7 CKAN] PROCITANO (2026-12-04, package_show ponovljen uzivo): CKAN skup 'geoportal-gradske-trznice' (Grad Zagreb, id 3e30556f-d724-40b5-b0d7-d951fda23321) ima license_id=open-license, 'Otvorena dozvola (OD)', license_url http://data.gov.hr/otvorena-dozvola, metadata_modified 2024-02-28. Svih 5 resursa tog skupa (CSV, KML, SHP, GeoJSON, FGDB) su opendata.arcgis.com/api/v3/datasets/55461536a14e46a69c81a0a67e56c53f_0/downloads URL-ovi - isti kao preuzeti fajl u manifestu. Dakle licenca izdavaoca je izricita za bas ovaj sloj; prazno licenseInfo na ArcGIS itemu je samo odsustvo kopije, ne ogranicenje. Tekst OD citan u zapisu 'Portal otvorenih podataka RH' (komercijalno i nekomercijalno, izjava o izvoru + datum izmene, naznaka izmena).
- Posledica: Sme se koristiti i objavljivati, i komercijalno, uz izjavu o izvoru ('Grad Zagreb, Geoportal gradske trznice, izmenjeno 2024-02-28', poveznica na skup https://data.zagreb.hr/dataset/geoportal-gradske-trznice), oznaku izmena i poveznicu na dozvolu; ne nagovestavati sluzbenu podrsku Grada Zagreba. Ogranicenje: licenca je na CKAN zapisu, ne na samom ArcGIS itemu - u radu citirati CKAN zapis.
- Dokaz: https://data.zagreb.hr/api/3/action/package_show?id=3e30556f-d724-40b5-b0d7-d951fda23321 (raw/wave2_l/ckan_zagreb_trznice.json); https://data.gov.hr/otvorena-dozvola (2026-12-04)

### Lokalne kopije gradskih odluka o zonama (Beograd, Novi Pazar) iz raw/
- Host: `raw`
- Licenca: **Gradski propisi nisu autorsko delo (ZASP cl. 6 st. 2 t. 1 i 2); izvor je sluzbeni list grada, kopija je preuzeta preko Paragraf demo izdanja**
- Uslovi: Poreklo iz manifest.jsonl (SHA256 lokalnih fajlova se poklapa): raw/beograd/beograd_odluka_zone_granice.htm = Odluka o odredjivanju zona i najopremljenijih zona (Sl. list grada Beograda 55/2013, 87/2014, 69/2015, 78/2017, 96/2022), url http://demo.paragraf.rs/demo/combined/Old/t/t2022_11/BG_096_2022_005.htm; raw/beograd/beograd_poreske_zone_cene_2026.htm = Odluka o prosecnim cenama m2 za 2026 (Sl. list grada Beograda 82/2025 i 100/2025 - ispr.), BG_082_2025_002.htm; raw/novi_pazar/novi_pazar_odluka_zone_granice.htm = Odluka o odredjivanju zona i najopremljenije zone (Sl. list grada Novog Pazara 9/2015, 11/2016, 9/2021), NP_009_2021_002.htm; raw/novi_pazar/novi_pazar_poreske_zone_cene_2026.htm = Resenje o utvrdjivanju prosecnih cena m2 za 2026 (Sl. list grada Novog Pazara 14/2025 i 4/2026 - ispr.), NP_014_2025_002.htm. Zakon o autorskom i srodnim pravima cl. 6: 'Ne smatraju se autorskim delom: zakoni, podzakonski akti i drugi propisi; sluzbeni materijali drzavnih organa...' (tekst procitan na paragraf.rs/propisi/zakon_o_autorskom_i_srodnim_pravima.html). Ostaje nepregledano: uslovi Paragraf demo izdanja (sajt nedostupan), pa i prikaz/redakcija Paragrafa; autenticni tekst je u sluzbenom listu.
- Posledica: Tekst odluka sme se citirati i navoditi uz oznaku sluzbenog lista (brojevi iznad); raw/ HTML kopije Paragrafa i dalje ne redistribuirati (van repa). Izvedeni GeoJSON poreskih zona sme se objaviti uz navedeni sluzbeni list kao izvor. Ispravke provereno: NP 4/2026 menja cenu poslovnih zgrada u II i III zoni na 178.230 i 142.583 RSD/m2 - te vrednosti su vec u raw tekstu i u izvedenom sloju (poslovne_eur_m2 1523.33 i 1218.66 pri kursu 117 RSD/EUR). BG 100/2025 brise iznose u koloni 'Drugo zemljište'; izvedeni sloj tu kolonu ne koristi.
- Dokaz: manifest.jsonl (url + sha256 po fajlu) ; https://www.paragraf.rs/propisi/zakon_o_autorskom_i_srodnim_pravima.html (2026-12-04)

## Procitano, bez licence (izvor procitan, dozvola ne postoji - pisani upit: docs/08)

### e-Javne nabavke BiH (OData)
- Host: `open.ejn.gov.ba`
- Stanje: Procitano: korenski OData indeks i Swagger (open.ejn.gov.ba/docs) bez licence; www.ejn.gov.ba podnozje samo '2014 (c) Agencija za javne nabavke BiH'; stranica javnenabavke.gov.ba/news/378 kaze samo 'Otvoreni podaci (Open Data) predstavljaju podatke koji su dostupni siroj javnosti za koristenje i daljnju obradu' (nije licenca). next.ejn.gov.ba ima stranicu /terms-and-conditions, ali je klijentski renderovana (SPA) i tekst se ne moze procitati HTTP-om bez preglednika. Pravilnik o centralnom portalu otvorenih podataka institucija BiH (Sl. glasnik BiH 57/26, po sekundarnom izvoru) vazi za taj portal, ne za ejn. [F3n2 CMS] /terms-and-conditions na next.ejn.gov.ba je Angular SPA (main-UN6EKBQT.js, 122 KB); statican HTML vraca samo ljusku (isti za svaku putanju, i za api.next.ejn.gov.ba/), link 'Terms and conditions' postoji u podnozju ali tekst se ucitava iz CMS-a preko API-ja bez javno dokumentovane putanje; pokusaj statickog citanja ne daje tekst. Potrebno: pregledac (JS) ili pisani odgovor Agencije za javne nabavke BiH. [F3n4 chrome] Headless Chrome sa JS-om: klik na 'Terms and conditions' menja URL u /terms-and-conditions, ali telo stranice ostaje isto kao na pocetnoj (778 znakova, app-root/app-public-root); tekst uslova se ne prikazuje (isto i za /privacy-policy). CMS sadrzaj ili ne postoji ili se ne ucitava bez prijave. Ostaje: pisani upit Agenciji za javne nabavke BiH (docs/08). [F3n9 status] Procitano koliko je dostupno; nema licence - vazi podrazumevano autorsko pravo, nije dozvola. [F3n43 sonda 2026-12-05] Ponovo sondirano (2 URL-ova); izricita licenca nije nadjena - ostaje podrazumevano autorsko pravo.
- Posledica: Do citanja /terms-and-conditions u pregledniku ili odgovora Agencije: ne objavljivati sirove zapise ugovora, samo agregate (gradski zbirovi) uz 'Izvor: Agencija za javne nabavke BiH, e-Nabavke OData, datum preuzimanja'. Ugovori u bazi sadrze nazive pravnih lica - ne objavljivati pojedinacno.

### RZS Srbije - GIS (ArcGIS REST katalog slojeva)
- Host: `gis.stat.gov.rs`
- Stanje: Koren https://gis.stat.gov.rs/ vraca podrazumevanu IIS stranicu (703 bajta) bez podnozja, uslova i autorskih obavestenja; usluga je samo REST katalog (/server/rest/services). Opsti uslovi RZS (stat.gov.rs/copyright) ne pominju GIS izricito i vaze 'osim ako nije drugacije naznaceno'. Metapodaci pojedinih slojeva (copyrightText, licenseInfo) nisu citani. [F3n2 REST pregled] Procitano 2026-12-04: REST katalog /server/rest/services ima 21 uslugu (5 MapServer MIL*, GeoRS/kosovo_i_metohija i GeoRS/republika_2022 Feature+MapServer, 11 Hosted FeatureServer slojeva popisa 2022 i popisa poljoprivrede 2023, 1 GPServer). Polje copyrightText je prazno ('') u svih 21; description/serviceDescription su prazni; licenseInfo/accessInformation ne postoje u odgovorima; documentInfo.Author prazan. Dakle servis ne nosi nikakvu naznaku prava, ni ogranicenje ni licencu. To nije licenca - pa status ostaje nepotvrdjeno. Bazi koristene usluge: Hosted/Indikatori_Popis_stanovistva_grid_4, Indikatori_popis_stanivnistva_2022_1 (slojevi 24 i 29), Opstine_dashboard, Popis_poljoprivrede_2023_Opstine. [F3n9 status] Procitano koliko je dostupno; nema licence - vazi podrazumevano autorsko pravo, nije dozvola. [F3n43 sonda 2026-12-05] Ponovo sondirano (3 URL-ova); izricita licenca nije nadjena - ostaje podrazumevano autorsko pravo.
- Posledica: Servis ne nosi licencu ni ogranicenje (copyrightText prazan u 21 usluzi). Nastavna upotreba uz 'Izvor: RZS'; izvedene/preracunate vrednosti oznaciti kao izmenjene (uslovi RZS); sirove granice ne objavljivati dok RZS ne odgovori. Nacrt upita: docs/08_NACRTI_UPITA_PRAVA.md.

### Federalni zavod za statistiku FBiH - publikacije (Kantoni u brojkama, Popis 2013)
- Host: `fzs.ba; www.fzs.ba`
- Stanje: Procitano u vlastitim preuzetim PDF-ovima: kanton-sarajevo.pdf, srednjobosanski-kanton.pdf: 'Molimo korisnike da prilikom korisenja podataka navedu izvor.'; Konacni-rezultati-Popisa-2013.pdf: 'Molimo korisnike da prilikom korisenja navedu izvor'. Naslovna stranica fzs.ba nema podnozje o autorskim pravima ni uslovima (bez stranice o ponovnoj upotrebi); u meniju su Povjerljivost podataka, Pravni propisi, Principi zvanicne statistike - nisu citani. Tabele u PDF-ovima navode i originalne izvore (FHMZ, UINO BiH) - za njih vazi uslov originalnog izvora. Stranica je u trenutku citanja imala neobicnu stavku menija koja vodi na nepovezan spoljni sajt (moguce kompromitovan sajt) - ne otvarati. [F3n9 status] Procitano koliko je dostupno; nema licence - vazi podrazumevano autorsko pravo, nije dozvola. [F3n43 sonda 2026-12-05] Ponovo sondirano (3 URL-ova); izricita licenca nije nadjena - ostaje podrazumevano autorsko pravo.
- Posledica: Nije potvrdena licenca za ponovnu objavu. Do pisanog odgovora FZS-a: analiza i nastavna upotreba uz 'Izvor: Federalni zavod za statistiku FBiH, <publikacija, godina>'; ne ponovo objavljivati cele tabele ni PDF-ove; tabele preuzete od FHMZ/UINO navoditi sa originalnim izvorom.

### Ministarstvo finansija Kantona Sarajevo - budzet 2026 (stranice i PDF)
- Host: `mf.ks.gov.ba`
- Stanje: Podnozje na /pravila-o-privatnosti: '© Ministarstvo finansija Kantona Sarajevo 2023', izrada Zavod za informatiku i statistiku KS. Stranica o privatnosti (kolacici) ne sadrzi uslove ponovne upotrebe, licencu ni zahtev za navodjenje izvora. Dokument budzeta (PDF) nije posebno citan u pogledu autorskih napomena. [F3n8 PDF] Budzet KS 2026 (raw/sarajevo/budzet_ks_2026.pdf, 302 str., 1,24 M znakova teksta, pdftotext) procitan: nema napomene o autorskom pravu, zabrani umnozavanja ni uslovu navodjenja izvora; pogoci 'autorska prava/licence' su iskljucivo budzetske stavke prihoda/rashoda. Odsustvo napomene nije licenca - status ostaje nepotvrdjeno. [F3n9 status] Procitano koliko je dostupno; nema licence - vazi podrazumevano autorsko pravo, nije dozvola. [F3n43 sonda 2026-12-05] Ponovo sondirano (3 URL-ova); izricita licenca nije nadjena - ostaje podrazumevano autorsko pravo.
- Posledica: Licenca za ponovnu objavu nije potvrdjena. Budzetski brojevi kao cinjenice: analiza i nastava uz 'Izvor: Ministarstvo finansija KS, Budzet 2026'; ne ponovo objavljivati PDF-ove ni cele tabele bez pisanog odobrenja.

### Zavod za planiranje razvoja Kantona Sarajevo - Izvjestaj o razvoju KS za 2025 (PDF)
- Host: `zpr.ks.gov.ba`
- Stanje: Podnozje naslovne stranice: '© Zavod za planiranje razvoja Kantona Sarajevo 2025'. Nema linka na stranicu uslova ni licencu; link 'Propisi' vodi na zakonodavstvo, ne na uslove sajta. Pojedinacne PDF stranice uslova nisu citane. [F3n8 PDF] Izvjestaj o razvoju KS za 2025 (raw/sarajevo/zpr_ks_izvjestaj_razvoj_2025.pdf, 178 str.) procitan: nema autorsko-pravne napomene ni uslova ponovne upotrebe. Tabele nose 'Izvor: ...' (npr. 'Zavod za planiranje razvoja KS na osnovu Mjesecnog statistickog biltena FZZS', 'Izvjestaja o razvoju FBiH') - za te brojeve vazi uslov izvornog izdavaoca. Odsustvo napomene nije licenca - status ostaje nepotvrdjeno. [F3n9 status] Procitano koliko je dostupno; nema licence - vazi podrazumevano autorsko pravo, nije dozvola. [F3n43 sonda 2026-12-05] Ponovo sondirano (3 URL-ova); izricita licenca nije nadjena - ostaje podrazumevano autorsko pravo.
- Posledica: Licenca za ponovnu objavu nije potvrdjena. Analiza i nastava uz 'Izvor: ZPR KS, Izvjestaj o razvoju KS za 2025'; ne preobjavljivati PDF; upit ZPR-u pre javne objave.

### Opcina Travnik - budzet 2026, rebalans, izvrsenje 2025, podaci o dugu (PDF/XLS/XLSX)
- Host: `opcinatravnik.com.ba`
- Stanje: Podnozje naslovne stranice: '(c) 2026 Opcina Travnik'. Nema uslova koristenja ni licence. Stranica Pristup informacijama (vodic) spominje samo temu naknada za trazene informacije, bez iznosa i bez uslova ponovne upotrebe. Stranica /ba/dokumenti/budzet-2 i pojedinacni dokumenti nisu citani radi obavestenja o pravima. Politika kolacica i zastita licnih podataka nisu uslovi ponovne upotrebe. [F3n8 PDF] Budzet 2026 i rebalans 2026 (raw/travnik/travnik_budzet_2026.pdf, travnik_rebalans_2026.pdf, po 56 str.) procitani pdftotext-om: nema autorsko-pravne napomene ni uslova ponovne upotrebe. Odsustvo napomene nije licenca - status ostaje nepotvrdjeno. travnik_dug_2026.xlsx i travnik_izvrsenje_2025.xls nisu citani u pogledu napomena. [F3n9 status] Procitano koliko je dostupno; nema licence - vazi podrazumevano autorsko pravo, nije dozvola. [F3n43 sonda 2026-12-05] Ponovo sondirano (4 URL-ova); izricita licenca nije nadjena - ostaje podrazumevano autorsko pravo.
- Posledica: Licenca za ponovnu objavu nije potvrdjena. Budzetski dokumenti su javni akt; analiza i nastava uz 'Izvor: Opcina Travnik, naziv dokumenta'; ne preobjavljivati fajlove; upit Opcini pre javne objave.

### Grad Novi Pazar - budzet 2026 (PDF)
- Host: `www.novipazar.rs`
- Stanje: Naslovna stranica: samo 'Copyright 2020 Novi Pazar', bez uslova koriscenja. Link 'Otvoreni podaci' vodi na data.gov.rs/sr/organizations/grad-novi-pazar/ (67 skupova, vidljiva 4: budzeti 2021-2024); oznaka licence se na toj stranici ne vidi. Dva sacuvana PDF-a (budzet 2026 i gradjanski vodic) nisu na data.gov.rs stranici licencirana. [F3n3 sodl] data.gov.rs API (/api/1/datasets/?organization=<id>): 67 skupova Grada Novog Pazara, svi sa license='sodl' (Srpska licenca za otvorene podatke, generic, maintainer ITE; /api/1/datasets/licenses/ ne daje url teksta). Budzeti 2019-2024 (xlsx, planirani prihodi/rashodi) imaju tu licencu; budzet 2026 (PDF sa novipazar.rs) i gradjanski vodic NISU medju skupovima. Dakle licenca postoji za ranije godine, ne za sacuvani dokument; zato ostaje nepotvrdjeno. Tekst licence 'sodl' nije procitan. [F3n9 status] Procitano koliko je dostupno; nema licence - vazi podrazumevano autorsko pravo, nije dozvola. [F3n10 sodl] Preuzeto 19 xlsx resursa 6 skupova 'Буџет града Новог Пазара' 2019-2024 (raw/novi_pazar/budzet_sodl/<godina>/, skripta 53; svi fajlovi otvoreni i velicinom se poklapaju sa API-jem; sva 6 skupa license='sodl' po data.gov.rs API-ju). Tekst: sodl nema vlastitu stranicu (API licenses: url=null, maintainer ITE, generic); sadrzaj 'slobodne licence' je cl. 26 Zakona o elektronskoj upravi (27/2018): komercijalna i nekomercijalna ponovna upotreba, preuzimanje/distribucija/prilagodjavanje/povezivanje/izmene, uz obavezno navodjenje organa, datuma preuzimanja, adrese i jasnu oznaku izmena; share-alike nema. Cl. 25 st. 5 t. 3 izuzima podatke sa iskljucivim pravom intelektualne svojine. Nije proveren prociscen tekst posle izmena iz 2026 (Sl. glasnik 80/2026). [F3n43 sonda 2026-12-05] Nadjena izricita licenca: https://data.gov.rs/api/1/datasets/?organization=5c8124e3cbe3c8656e50603d&page_size=100 -> license=sodl na 67/67 skupova [F3n43] ponovna sonda 2026-12-05: data.gov.rs API license='sodl' na 67/67 skupova organizacije grad-novi-pazar (budzeti 2019-2024 medju njima); budzet 2026 PDF sa www.novipazar.rs nije medju skupovima - preuzeti dokument ostaje bez licence; skupovi na data.gov.rs vec pokriveni zapisom 'data.gov.rs' (potvrdjeno).
- Posledica: Sacuvani budzet 2026 (PDF) i gradjanski vodic: bez licence, upit gradu (docs/08). Budzeti 2019-2024 (xlsx, raw/novi_pazar/budzet_sodl/) su pod 'sodl': smeju u analizu i objavu, i komercijalno, uz 'Grad Novi Pazar, Portal otvorenih podataka, datum preuzimanja, adresa skupa' i oznaku izmena. [F3n43] Ponovna upotreba dozvoljena pod navedenom licencom uz navodjenje izvora.

### BiznisInfo.ba - RSS
- Host: `www.biznisinfo.ba`
- Stanje: Podnozje: 'Sva prava pridrzana'; stranica uslova koristenja nije nadjena u navigaciji. [F3n9 status] Procitano koliko je dostupno; nema licence - vazi podrazumevano autorsko pravo, nije dozvola. [F3n43 sonda 2026-12-05] Ponovo sondirano (3 URL-ova); izricita licenca nije nadjena - ostaje podrazumevano autorsko pravo.
- Posledica: raw/ je u .gitignore - RSS ostaje lokalno, nije u javnom repozitorijumu; samo naslov + link uz izvor; bez redistribucije.

### TNT Portal (Travnik) - RSS
- Host: `tntportal.ba`
- Stanje: Procitan je samo Impressum (izdavac TNT d.o.o. Travnik); uslovi prenosa sadrzaja nisu nadjeni. [F3n9 status] Procitano koliko je dostupno; nema licence - vazi podrazumevano autorsko pravo, nije dozvola. [F3n43 sonda 2026-12-05] Ponovo sondirano (3 URL-ova); izricita licenca nije nadjena - ostaje podrazumevano autorsko pravo.
- Posledica: raw/ je u .gitignore - RSS ostaje lokalno, nije u javnom repozitorijumu; samo naslov + link uz izvor; za duzi prenos pitati TNT d.o.o. Travnik.

### Travnik-grad.info - RSS
- Host: `travnik-grad.info`
- Stanje: Podnozje: 'Copyright 2026 Travnik-grad.info. All rights reserved.'; stranica uslova nije nadjena. [F3n9 status] Procitano koliko je dostupno; nema licence - vazi podrazumevano autorsko pravo, nije dozvola. [F3n43 sonda 2026-12-05] Ponovo sondirano; nadjeno izricito ogranicenje ili bez licence: https://travnik-grad.info/ :: tle="Travnik-grad.info"><span>Travnik-grad.info</span></a>. All rights reserved.<br>Theme: <a href="https://themegrill.c
- Posledica: raw/ je u .gitignore - RSS ostaje lokalno, nije u javnom repozitorijumu; samo naslov + link uz izvor; za duzi prenos pitati izdavaca.

### Portal javnih nabavki RS - Uprava za javne nabavke Republike Srpske (registar ugovora, oglasi)
- Host: `jnportal.ujn.gov.rs`
- Stanje: Procitano 2026-12-05: naslovna https://jnportal.ujn.gov.rs/ (200, navigacija bez stavke o uslovima/licenci); robots.txt kaze 'Disallow: /' za sve agente; /legal-base (200) daje listu pravnih osnova ali bez teksta o ponovnoj upotrebi u statickom HTML; /uslovi-koristenja, /uslovi, /pravila-privatnosti, /o-portalu vracaju 404; UJN nije izdavac ni na jednom skupu na data.gov.rs (organizations/?q=Uprava za javne nabavke -> 0). Registar ugovora je javan po Zakonu o javnim nabavkama RS, ali portal ne daje licencu za ponovnu upotrebu. [F3n42 status] Procitano koliko je dostupno; nema licence - vazi podrazumevano autorsko pravo, nije dozvola.
- Posledica: Podaci iz registra ugovora su javni akt (ZJN RS); analiza i agregati uz 'Izvor: Portal javnih nabavki RS (UJN), jnportal.ujn.gov.rs, datum preuzimanja'; masovna redistribucija sirovih zapisa (npr. svi ugovori jednog narucioca) bez pisanog odgovora UJN - ne; nacrt upita: docs/08.

## Nepotvrdjeno (zapis postoji, uslov nije procitan)

## Hostovi bez zapisa - sledeci za proveru (po broju fajlova)

| Host | Fajlova | KB |
|---|---:|---:|

## Pokrovnost po slojevima (manifest.jsonl, ok redovi)

Generisano skriptom `scripts/77_prava_izvora_slojevi.py` (2026-12-05): **98/98 slojeva pokriveno** zapisom u registru iznad. Status sloja je najlosiji status njegovih hostova; 'nepokriveno' znaci da bar jedan host nema zapis - licenca se nikad ne pretpostavlja. Redovi bez http(s) url (file://, lokalno:) idu na zapis `raw`.

| Sloj | Fajlova | KB | Hostovi | Status | Licenca (kratko) |
|---|---:|---:|---|---|---|
| admin_boundaries_geojson | 4 | 3547 | `github.com` | potvrdjeno | CC BY 4.0 / ODbL |
| admin_boundaries_meta | 4 | 6 | `www.geoboundaries.org` | potvrdjeno | CC BY 4.0 / ODbL |
| admin_boundaries_rzs | 2 | 508 | `gis.stat.gov.rs` | procitano-bez-licence | nepotvrdjeno |
| admin_boundaries_srb_all_rzs | 1 | 7591 | `gis.stat.gov.rs` | procitano-bez-licence | nepotvrdjeno |
| boundaries_gc_zip | 1 | 239 | `data.zagreb.hr` | potvrdjeno | Otvorena dozvola |
| budget | 2 | 1786 | `demo.paragraf.rs`, `www.novipazar.rs` | procitano-bez-licence | sva prava zadrzana |
| budget_2026_news | 1 | 53 | `www.iusinfo.hr` | potvrdjeno | sva prava zadrzana |
| budget_2026_pdf | 1 | 594 | `opcinatravnik.com.ba` | procitano-bez-licence | nije navedena |
| budget_exec_2025_xls | 1 | 583 | `opcinatravnik.com.ba` | procitano-bez-licence | nije navedena |
| budget_guide | 1 | 735 | `www.novipazar.rs` | procitano-bez-licence | nije nadjena na sajtu; budzeti 2019-2024 jesu na data.gov... |
| budget_ks_2026 | 1 | 40 | `mf.ks.gov.ba` | procitano-bez-licence | nema izricite licence; samo napomena o autorskom pravu |
| budget_ks_2026_node | 1 | 48 | `mf.ks.gov.ba` | procitano-bez-licence | nema izricite licence; samo napomena o autorskom pravu |
| budget_ks_2026_pdf | 1 | 4028 | `mf.ks.gov.ba` | procitano-bez-licence | nema izricite licence; samo napomena o autorskom pravu |
| budget_ks_page | 1 | 53 | `mf.ks.gov.ba` | procitano-bez-licence | nema izricite licence; samo napomena o autorskom pravu |
| budget_page | 1 | 43 | `opcinatravnik.com.ba` | procitano-bez-licence | nije navedena |
| budget_rebalans_2026_pdf | 1 | 892 | `opcinatravnik.com.ba` | procitano-bez-licence | nije navedena |
| budget_sodl | 19 | 494 | `data.gov.rs` | potvrdjeno | Licenca za koriscenje podataka |
| census_2021_pdf | 1 | 899 | `www.zagreb.hr` | potvrdjeno | Uvjeti koristenja www.zagreb.hr: ponovna upotreba uz navo... |
| census_2022_grid_1km | 2 | 1625 | `gis.stat.gov.rs` | procitano-bez-licence | nepotvrdjeno |
| census_2022_ops_rzs | 1 | 3156 | `gis.stat.gov.rs` | procitano-bez-licence | nepotvrdjeno |
| ckan_catalog | 6 | 237 | `data.zagreb.hr` | potvrdjeno | Otvorena dozvola |
| ckan_csv | 11 | 12083 | `data.zagreb.hr` | potvrdjeno | Otvorena dozvola |
| ckan_shp | 2 | 1035 | `data.zagreb.hr` | potvrdjeno | Otvorena dozvola |
| ckan_xlsx | 12 | 2720 | `data.zagreb.hr` | potvrdjeno | Otvorena dozvola |
| companies_apr_rgfi | 6 | 38903 | `openapi.apr.gov.rs` | potvrdjeno | Srpska licenca za otvorene podatke |
| companies_fi_raw_stream | 1 | 55611 | `openapi.apr.gov.rs` | potvrdjeno | Srpska licenca za otvorene podatke |
| companies_raw_stream | 1 | 56363 | `openapi.apr.gov.rs` | potvrdjeno | Srpska licenca za otvorene podatke |
| data_gov_hr_sudreg | 1 | 5 | `data.gov.hr` | potvrdjeno | Otvorena dozvola RH |
| debt_2026_xlsx | 1 | 44 | `opcinatravnik.com.ba` | procitano-bez-licence | nije navedena |
| dzs_2026_121605 | 1 | 99 | `podaci.dzs.hr` | potvrdjeno | Otvorena dozvola |
| dzs_cities_pdf | 1 | 14906 | `podaci.dzs.hr` | potvrdjeno | Otvorena dozvola |
| dzs_wages_2025 | 1 | 90 | `podaci.dzs.hr` | potvrdjeno | Otvorena dozvola |
| eurostat_urb_clivcon | 1 | 9 | `ec.europa.eu` | potvrdjeno | CC BY 4.0 |
| eurostat_urb_clma | 1 | 11 | `ec.europa.eu` | potvrdjeno | CC BY 4.0 |
| eurostat_urb_cpop1 | 1 | 15 | `ec.europa.eu` | potvrdjeno | CC BY 4.0 |
| fbih_popis_2013_pdf | 1 | 3552 | `fzs.ba` | procitano-bez-licence | nema izricite licence; samo zahtev za navodjenje izvora |
| fbih_rcn_2024_pdf | 1 | 2340 | `www.katastar.ba` | potvrdjeno | sva prava zadrzana |
| fzs_stats_2026_pdf | 1 | 1857 | `fzs.ba` | procitano-bez-licence | nema izricite licence; samo zahtev za navodjenje izvora |
| fzs_stats_sbk_2025_pdf | 1 | 1791 | `fzs.ba` | procitano-bez-licence | nema izricite licence; samo zahtev za navodjenje izvora |
| gis_catalog | 4 | 1 | `gis.stat.gov.rs` | procitano-bez-licence | nepotvrdjeno |
| hinterland_apr_pancevo | 1 | 34 | `openapi.apr.gov.rs` | potvrdjeno | Srpska licenca za otvorene podatke |
| hinterland_apr_rgfi | 2 | 3783 | `openapi.apr.gov.rs` | potvrdjeno | Srpska licenca za otvorene podatke |
| hinterland_apr_rgfi_v3_verified | 2 | 3792 | `openapi.apr.gov.rs` | potvrdjeno | Srpska licenca za otvorene podatke |
| ippfbih_meta | 6 | 3963 | `metapodaci.ippfbih.gov.ba` | potvrdjeno | nema licence na nivou kataloga; po zapisu: 370/404 ograni... |
| izbori_pravo | 4 | 712 | `www.izbori.ba` | potvrdjeno | nema licence na stranici; pravo ponovne upotrebe po ZOSPI... |
| macro_worldbank | 5 | 28 | `api.worldbank.org` | potvrdjeno | CC BY 4.0 |
| nabavke_ugovori_jnportal | 6 | 1121 | `jnportal.ujn.gov.rs` | procitano-bez-licence | Nije nadjena |
| nabavke_ugovori_sonda2 | 2 | 169 | `jnportal.ujn.gov.rs` | procitano-bez-licence | Nije nadjena |
| o-d-matrica-putovanja | 1 | 217 | `data.zagreb.hr` | potvrdjeno | Otvorena dozvola |
| osm_economic_pois | 6 | 12459 | `overpass.kumi.systems`, `overpass-api.de`, `maps.mail.ru` | potvrdjeno | ODbL |
| osm_geofabrik_landuse_geojson | 5 | 8826 | `download.geofabrik.de` | potvrdjeno | ODbL |
| osm_geofabrik_landuse_summary | 5 | 84 | `download.geofabrik.de` | potvrdjeno | ODbL |
| osm_geofabrik_pois_transport | 5 | 10572 | `download.geofabrik.de` | potvrdjeno | ODbL |
| osm_landuse_5cities_curated_geojson | 1 | 4398 | `download.geofabrik.de` | potvrdjeno | ODbL |
| procurement_rs_ujn_oglasi | 3 | 60620 | `data.gov.rs` | potvrdjeno | Licenca za koriscenje podataka |
| property_tax_zone_boundaries_decision | 2 | 93 | `demo.paragraf.rs` | potvrdjeno | sva prava zadrzana |
| property_tax_zones | 2 | 26 | `demo.paragraf.rs` | potvrdjeno | sva prava zadrzana |
| property_tax_zones_geojson | 2 | 10674 | `raw` | potvrdjeno | Gradski propisi nisu autorsko delo |
| rzs_agri2023_arcgis_ops | 1 | 48 | `gis.stat.gov.rs` | procitano-bez-licence | nepotvrdjeno |
| rzs_agri2023_index | 4 | 1001 | `popispoljoprivrede.stat.gov.rs` | potvrdjeno | Uslovi RZS: preuzimanje, umnozavanje, distribucija i upot... |
| rzs_agri2023_tables | 15 | 449 | `popispoljoprivrede.stat.gov.rs` | potvrdjeno | Uslovi RZS: preuzimanje, umnozavanje, distribucija i upot... |
| rzs_municipalities_stats | 1 | 7775 | `publikacije.stat.gov.rs` | potvrdjeno | Uslovi RZS: preuzimanje, umnozavanje, distribucija i upot... |
| rzs_prices_newbuild_html | 1 | 171 | `publikacije.stat.gov.rs` | potvrdjeno | Uslovi RZS: preuzimanje, umnozavanje, distribucija i upot... |
| rzs_wages_html | 1 | 195 | `publikacije.stat.gov.rs` | potvrdjeno | Uslovi RZS: preuzimanje, umnozavanje, distribucija i upot... |
| serbia_national_supply_chain_apr | 1 | 1394 | `openapi.apr.gov.rs` | potvrdjeno | Srpska licenca za otvorene podatke |
| settlements_popis2022 | 1 | 2294 | `gis.stat.gov.rs` | procitano-bez-licence | nepotvrdjeno |
| settlements_popis2022_rzs | 1 | 8229 | `gis.stat.gov.rs` | procitano-bez-licence | nepotvrdjeno |
| wave2_ckan | 6 | 152 | `data.zagreb.hr`, `data.gov.hr` | potvrdjeno | Otvorena dozvola |
| wave2_ckan_data | 8 | 41120 | `data.zagreb.hr`, `opendata.arcgis.com`, `data.gov.hr`, `www.apprrr.hr` | potvrdjeno | Otvorena dozvola |
| wave2_l | 4 | 174 | `popis2022.stat.gov.rs`, `popispoljoprivrede.stat.gov.rs`, `fzs.ba` | procitano-bez-licence | Uslovi RZS: preuzimanje, umnozavanje, distribucija i upot... |
| wave2_l_commuting | 6 | 1264 | `popis2022.stat.gov.rs` | potvrdjeno | Uslovi RZS: preuzimanje, umnozavanje, distribucija i upot... |
| wave2_l_hinterland | 2 | 5341 | `fzs.ba` | procitano-bez-licence | nema izricite licence; samo zahtev za navodjenje izvora |
| wave2_xl | 8 | 51 | `ec.europa.eu` | potvrdjeno | CC BY 4.0 |
| wave2_xl_eurostat | 9 | 80 | `ec.europa.eu` | potvrdjeno | CC BY 4.0 |
| wave2_xl_wb | 11 | 84 | `api.worldbank.org` | potvrdjeno | CC BY 4.0 |
| wave4_elections_bih | 3 | 30 | `www.izbori.ba` | potvrdjeno | nema licence na stranici; pravo ponovne upotrebe po ZOSPI... |
| wave4_elections_srb | 1 | 50180 | `rezultatiizbora.rs` | potvrdjeno | CC BY-NC-ND 3.0 RS |
| wave4_gtfs | 2 | 23101 | `data.gov.rs` | potvrdjeno | Licenca za koriscenje podataka |
| wave4_news_gdelt | 6 | 86 | `api.gdeltproject.org` | potvrdjeno | nije imenovana licenca; 'unlimited and unrestricted use' ... |
| wave4_news_rss | 15 | 1081 | `radiostoplus.com`, `freemedia.rs`, `rtvnp.rs`, `sandzakpress.net`, `travnik-grad.info`, `drukciji.ba`, `tntportal.ba`, `www.biznisinfo.ba`, `www.fokus.ba`, `www.poslovni.hr`, `www.zagreb.info`, `www.danas.rs`, `novaekonomija.rs`, `n1info.rs` | procitano-bez-licence | autorska prava portala; uslovi preuzimanja navedeni |
| wave4_official_extra | 2 | 312 | `data.gov.rs` | potvrdjeno | Licenca za koriscenje podataka |
| wave4_procurement_bih | 27 | 2270 | `open.ejn.gov.ba` | procitano-bez-licence | nepotvrdjeno |
| wave4_rzs_permits | 2 | 73682 | `opendata.stat.gov.rs` | potvrdjeno | Slobodna ponovna upotreba uz izvor |
| wave4_science_openalex | 90 | 58618 | `api.openalex.org` | potvrdjeno | CC0 |
| wave4_sensors | 21 | 6991 | `air-quality-api.open-meteo.com`, `archive-api.open-meteo.com`, `api.worldbank.org` | potvrdjeno | CC BY 4.0 |
| wave4_xs_3d_osm | 10 | 5360 | `maps.mail.ru` | potvrdjeno | ODbL |
| wave4_xs_3d_zg | 2 | 12208 | `data.zagreb.hr` | potvrdjeno | Otvorena dozvola |
| wave5_macro_nuts3 | 3 | 10 | `ec.europa.eu` | potvrdjeno | CC BY 4.0 |
| wave5_ookla | 1 | 1170 | `ookla-open-data.s3.amazonaws.com` | potvrdjeno | CC BY-NC-SA 4.0 |
| wave5_procurement | 3 | 7989 | `api.ted.europa.eu`, `open.ejn.gov.ba` | procitano-bez-licence | Slobodna ponovna upotreba |
| wave5_science_eu | 5 | 8520 | `cordis.europa.eu` | potvrdjeno | CC BY 4.0 |
| wave5_serbia_permits | 2 | 47693 | `opendata.stat.gov.rs` | potvrdjeno | Slobodna ponovna upotreba uz izvor |
| wave5_transit | 1 | 211 | `download.geofabrik.de` | potvrdjeno | ODbL |
| wave5_xs_3d | 1 | 10794 | `download.geofabrik.de` | potvrdjeno | ODbL |
| wave5_xs_3d_footprints | 37 | 210163 | `overpass.private.coffee`, `overpass-api.de`, `maps.mail.ru`, `lz4.overpass-api.de`, `raw` | potvrdjeno | ODbL |
| wave5_zagreb_market | 6 | 234 | `data.zagreb.hr` | potvrdjeno | Otvorena dozvola |
| zg3d-gradska-cetvrt-donji-grad-2022 | 2 | 5914 | `data.zagreb.hr` | potvrdjeno | Otvorena dozvola |
| zpr_dev_report_2025_pdf | 1 | 4146 | `zpr.ks.gov.ba` | procitano-bez-licence | nema izricite licence; samo napomena o autorskom pravu |
