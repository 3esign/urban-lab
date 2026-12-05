# Urban Lab - nacrti pisanih upita o pravima ponovne upotrebe (F3n)

Status: **nacrti, nista nije poslano.** Slanje i potpis su Semirovi (ime, e-adresa, univerzitet). Kontakt adrese nisu navedene
jer nisu proverene u ovom krugu - uzeti ih sa stranice "Kontakt" svakog izdavaca ili iz zahteva za slobodan pristup informacijama.
Osnov za javne organe: zahtev za slobodan pristup informacijama (BiH/FBiH/KS: zakoni o slobodi pristupa informacijama; Srbija: Zakon o slobodnom pristupu
informacijama od javnog znacaja; tacne clanove i rokove proveriti pre slanja - nisu citani u ovom krugu). Ovo nije pravni savet.

Izvor stanja: `07_PRAVA_IZVORA.md` (generisano iz `curated/analysis/prava_izvora.json`). Ovde su samo zapisi sa statusom **nepotvrdjeno**.

## Zajednicki obrazac (prilagoditi po primaocu)

> **Predmet:** Upit o uslovima ponovne upotrebe podataka - nastavni/istrazivacki projekat (Univerzitet u Travniku)
>
> Postovani,
>
> Radim na nastavnom istrazivackom projektu "Urban Lab - Ekonomija grada" (predmet Urbanisticko projektiranje 2, Univerzitet u Travniku), u kojem
> uporedjujemo ekonomiju gradova (Beograd, Zagreb, Sarajevo, Travnik, Novi Pazar). Koristimo javno dostupan dokument/podatke: **[NAZIV, URL, datum preuzimanja]**.
>
> Molimo Vas da potvrdite:
> 1. Pod kojim uslovima smemo da koristimo i objavimo ove podatke (citiranje, tabele, grafikone, izvedene racune) u nastavnom materijalu i
>    javnom repozitorijumu projekta?
> 2. Da li je potrebno posebno odobrenje ili naknada za nekomercijalnu, obrazovnu upotrebu?
> 3. Kako zelite da se izvor navodi (tekst atribucije)?
> 4. Da li postoji licenca (npr. CC BY, Open Data licenca) koja vazi za ovaj skup, i gde je objavljena?
>
> Podaci se prikazuju sa jasnom oznakom izvora; izvedene vrednosti oznacavamo kao nase. Hvala unapred.
>
> [Ime i prezime, funkcija, kontakt]

## Po primaocu (specificnosti za tacku "Koristimo...")

| # | Primalac (host) | Sta koristimo | Sta konkretno pitati | Zasto je nepotvrdjeno |
|---:|---|---|---|---|
| 1 | **DGU / FGU** (www.katastar.ba) | Registar cijena nekretnina, Izvjestaj 2024 (PDF) | Smemo li objaviti tabele/serije iz izvestaja u nastavnom materijalu i repozitorijumu; da li se zabrana iz stranice "koristenje" odnosi na RCN izvestaje? | "(c) Sva prava zadrzana"; geodetska dokumentacija samo za namenu izdavanja; naknada za premjer/katastar |
| 2 | **FZS FBiH** (fzs.ba) | Kantoni u brojkama (KS, SBK), Popis 2013 konacni rezultati | Dozvola za ponovnu objavu tabela uz navodjenje izvora; format atribucije | Samo "navedite izvor", bez licence |
| 3 | **ZPR KS** (zpr.ks.gov.ba) | Izvjestaj o razvoju KS za 2025 | Ponovna objava grafikona i tabela uz izvor | Nema stranice uslova |
| 4 | **MF KS** (mf.ks.gov.ba) | Budzet KS 2026 | Ponovna objava budzetskih tabela (cinjenice) uz izvor | Samo politika privatnosti |
| 5 | **CIK BiH** (www.izbori.ba) | Rezultati lokalnih izbora 2024 (API JSON) | Uslovi automatizovanog preuzimanja (API) i ponovne objave rezultata po opstinama | Nema podnozja ni uslova; /Documents/ suspendovan |
| 6 | **IPP FBiH** (metapodaci.ippfbih.gov.ba) | Samo metapodaci kataloga (404 zapisa upita 'Sarajevo') | Smemo li objaviti izvod metapodataka; koji skupovi su otvoreni bez naknade | `legalConstraints`: vektorski podaci na zahtev, uz saglasnost/naknadu |
| 7 | **Opcina Travnik** (opcinatravnik.com.ba) | Budzet 2026, rebalans, izvrsenje 2025, podaci o dugu | Ponovna objava budzetskih tabela; **dodatno:** zahtev za podatke o nabavkama (v. dole) | Nema uslova ni licence |
| 8 | **Grad Novi Pazar** (www.novipazar.rs) | Budzet 2026 (PDF), gradjanski vodic | Licenca skupova na data.gov.rs (organizacija grad-novi-pazar); budzet 2026 nije tamo licenciran | "Copyright 2020 Novi Pazar", bez uslova |
| 9 | **Grad Zagreb - ArcGIS** (opendata.arcgis.com item 55461536...) | Geoportal gradske trznice (Feature Layer) | Uslovi koriscenja sloja (licenseInfo prazan); preporuka: data.zagreb.hr | Prazni licenseInfo/accessInformation |
| 10 | **Agencija za javne nabavke BiH** (open.ejn.gov.ba) | OData e-Nabavke (ugovori) | Tekst "Terms and conditions" i licenca OData-e; smemo li objaviti agregate po gradu i pojedinacne ugovore | Terms su JS/CMS stranica, staticki nedostupna |
| 11 | **RZS Srbije - GIS** (gis.stat.gov.rs) | Hosted slojevi popisa 2022 i poljoprivrede 2023 (REST) | Da li opsti uslovi RZS vaze i za GIS servise; smemo li objaviti izvedene GeoJSON | `copyrightText` prazan u 21/21 usluga; bez podnozja |
| 12 | **TNT d.o.o.** (tntportal.ba), **BiznisInfo.ba**, **Travnik-grad.info** | RSS naslovi i linkovi | Dozvola za indeksiranje naslova + link; kratak sazetak u nastavnoj bazi | Samo "Sva prava pridrzana" / impressum |
| 13 | **Uprava za javne nabavke RS** (jnportal.ujn.gov.rs) | Registar ugovora (javni deo portala, API searchgrid) za narucioca Grad Novi Pazar 2018-2020 | Da li registar ugovora kao javni akt (ZJN RS) podrazumeva slobodnu ponovnu upotrebu u strukturisanom obliku; koji su uslovi portala; da li postoji licenca skupa na data.gov.rs | Naslovna bez licence, robots.txt 'Disallow: /', /legal-base bez teksta o ponovnoj upotrebi, /uslovi-koristenja 404; nije na data.gov.rs (procitano 2026-12-05) |

## Dodatni sadrzaj - zahtev Opcini Travnik (nabavke)

Pored uslova za budzetske dokumente trazimo (zahtev za pristup informacijama): spisak ugovora o javnim nabavkama za 2024-2026 sa vrednoscu i vrstom
(roba/usluge/radovi), kako bi se moglo uporediti sa podacima e-Nabavki (open.ejn.gov.ba). Ako je dostupno u strukturisanom obliku (XLSX/CSV), poslati taj format.

## Pravila ponasanja dok odgovor ne stigne

- Objavljivati samo ono sto je potvrdjeno u `07_PRAVA_IZVORA.md` (posledica po zapisu).
- Nepotvrdjeno: analiza i nastava uz "Izvor: ...", bez ponovne objave celih tabela, PDF-ova i sirovih slojeva.
- Kada stigne odgovor: upisati ga u `curated/analysis/prava_izvora.json` (dokaz_url = kopija odgovora u `raw/odgovori/`, status = potvrdjeno), pokrenuti `41_prava_izvora.py`.
