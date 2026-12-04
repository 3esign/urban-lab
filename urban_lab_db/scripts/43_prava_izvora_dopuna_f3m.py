"""43 - F3m dopuna registra prava izvora: mediji (RSS), rezultatiizbora.rs/RIK, ArcGIS Zagreb, raw/.
Dopisuje zapise u curated/analysis/prava_izvora.json (idempotentno: preskace host koji vec postoji),
zatim treba pokrenuti 41_prava_izvora.py. Nista ne preuzima; uslovi su procitani rucno 2026-12-04
sa navedenih dokaz_url stranica."""
import json
from _paths import DB_DIR

P = DB_DIR / "curated/analysis/prava_izvora.json"
D = "2026-12-04"
RAW = "raw/ je u .gitignore - RSS ostaje lokalno, nije u javnom repozitorijumu; "


def z(host, izvor, st, lic, usl, url, pos):
    return dict(host=host, izvor=izvor, licenca=lic, uslovi=usl, dokaz_url=url, provereno=D, status=st, posledica=pos)


N = [
    z("n1info.rs", "N1 Srbija - RSS Biznis", "potvrdjeno", "sva prava zadrzana (bez licence)",
      "Pravila koriscenja: sadrzaj se ne sme reprodukovati, distribuirati ni koristiti u komercijalne svrhe bez izricitog pristanka N1 portala.",
      "https://n1info.rs/pravila-koriscenja/",
      RAW + "u radu navoditi samo naslov, datum i link uz izvor; ne prenositi tekst; redistribucija nije dozvoljena."),
    z("freemedia.rs", "Free Media (Novi Pazar) - RSS", "potvrdjeno", "autorska prava portala; uslovi preuzimanja navedeni",
      "Internet sajtovi smeju bez saglasnosti preuzeti najvise prvih 200 karaktera, kompletan naslov i jednu fotografiju do 120x120 px, uz vidljiv izvor (Freemedia.rs) i pun URL bez nofollow.",
      "https://freemedia.rs/uslovi-koriscenja/",
      RAW + "citirati naslov + do 200 znakova + link; ne objavljivati cele tekstove."),
    z("novaekonomija.rs", "Nova ekonomija - RSS", "potvrdjeno", "sva prava zadrzana (Business Info group d.o.o.)",
      "Pravila koriscenja (sablon internet prodavnice): sadrzaj je vlasnistvo Business Info group; informacije su informativne i ne smeju se koristiti u komercijalne svrhe niti distribuirati trecim licima.",
      "https://novaekonomija.rs/pravila-koriscenja",
      RAW + "samo naslov + link uz izvor; bez redistribucije."),
    z("drukciji.ba", "Drukciji radio 94.7 (Novi Travnik) - RSS", "potvrdjeno", "autorska prava portala; pravila prenosenja sadrzaja",
      "Dozvoljeno prenositi informacije iz clanaka samo bez prenosa delova originalnog teksta, uz obavezan izvor i link na originalni clanak; krsenje vodi pravnom postupku.",
      "https://drukciji.ba/pravila-prenosenja-sadrzaja/",
      RAW + "prepricavati cinjenice uz izvor i link; ne prenositi recenice iz teksta (lokalni izvor za Travnik)."),
    z("www.fokus.ba", "Fokus.ba - RSS biznis", "potvrdjeno", "autorska prava (Zakon o autorskom i srodnim pravima BiH, Sl. glasnik BiH 63/2010)",
      "Uslovi koristenja: tekstualni, vizuelni i audio sadrzaji zasticeni; neovlasteno koristenje bez dozvole je krsenje; sadrzaj samo za licnu upotrebu.",
      "https://www.fokus.ba/uslovi-koristenja/",
      RAW + "samo naslov + link uz izvor; bez redistribucije teksta."),
    z("www.poslovni.hr", "Poslovni dnevnik - RSS", "potvrdjeno", "sva prava pridrzana (Vecernji list d.o.o. / Styria)",
      "Uvjeti koristenja: clanci o tekucim politickim, gospodarskim ili vjerskim pitanjima smeju se prenositi samo do 600 znakova, uz integritet izvora, ime izvora/autora i direktan link na originalni clanak.",
      "https://www.poslovni.hr/uvjeti-koristenja",
      RAW + "citat do 600 znakova uz izvor, autora i link."),
    z("www.zagreb.info", "Zagreb.info - RSS", "potvrdjeno", "sva prava zadrzana (Motus Media d.o.o.)",
      "Uvjeti koristenja: zabranjeno javno prikazivanje, objavljivanje, prenosenje, reproduciranje, distribucija i izrada kopija sadrzaja ili dela bez izricitog pismenog dopustenja portala; sadrzaj samo za individualne potrebe.",
      "https://www.zagreb.info/uvjeti-koristenja",
      RAW + "najstroziji medij u registru: u radu samo naslov + link uz izvor; ne prenositi tekst."),
    z("rtvnp.rs", "RTV Novi Pazar - RSS", "potvrdjeno", "sva prava zadrzana",
      "Uslovi koriscenja i politika privatnosti: RTV Novi Pazar ima autorska prava na sav sadrzaj (tekst, vizuelni, audio, baze, kod); neovlasceno koriscenje bilo kog dela je krsenje autorskih prava.",
      "https://rtvnp.rs/politika-privatnosti-privacy-policy",
      RAW + "samo naslov + link uz izvor; dozvole za prenos nema."),
    z("sandzakpress.net", "SandzakPRESS - RSS", "potvrdjeno", "dozvoljeno kopiranje uz navodjenje linka (rec izdavaca, bez imenovane licence)",
      "Podnozje sajta: 'Dozvoljeno kopiranje uz navodjenje linka.' Nema zasebne stranice uslova; obim kopiranja nije definisan.",
      "https://www.sandzakpress.net/",
      RAW + "uz link na originalni clanak sme se citirati; autorski tekstovi/kolumne (/AutorskiRadovi/) pripadaju autorima - ne kopirati u celosti."),
    z("radiostoplus.com", "Radio Sto plus (Novi Pazar) - RSS", "potvrdjeno", "autorska prava portala; uslovi preuzimanja navedeni",
      "Internet sajtovi smeju bez saglasnosti preuzeti najvise prvih 200 karaktera, naslov i jednu fotografiju do 120x120 px, uz vidljiv izvor (Sto plus) i pun URL bez nofollow; radio/stampa celu vest uz izvor u prvim recenicama.",
      "https://www.radiostoplus.com/uslovi-koriscenja/",
      RAW + "citirati naslov + do 200 znakova + link."),
    z("www.iusinfo.hr", "IUS-INFO - clanak o proracunu Zagreba", "potvrdjeno", "sva prava zadrzana (baze zasticene autorskim pravom)",
      "Uvjeti koristenja: baze i pojedinacni clanci samo za vlastite potrebe; distribucija, objava na internet stranicama i reproduciranje u knjizi izricito zabranjeni.",
      "https://www.iusinfo.hr/o-tvrtki/uvjeti-koristenja",
      "Ne objavljivati i ne redistribuirati tekst clanka; za proracun grada Zagreba koristiti sluzbeni izvor (zagreb.hr / Sluzbeni glasnik)."),
    z("rezultatiizbora.rs; rik.parlament.gov.rs", "Rezultati izbora RS 2023 po birackim mestima (rezultatiizbora.rs, podaci RIK)", "potvrdjeno",
      "CC BY-NC-ND 3.0 RS (izvor RIK); kod agregatora MIT",
      "rezultatiizbora.rs: podaci su sluzbeni podaci RIK-a, JSON je javan, kod MIT. RIK (rik.parlament.gov.rs, podnozje): veb prezentacija je licencirana CC Autorstvo-Nekomercijalno-Bez prerada 3.0 Srbija; komercijalna upotreba trazi dozvolu RIK-a. Geokodiranje preko OSM/Nominatim.",
      "https://rezultatiizbora.rs/o-sajtu.html ; https://www.rik.parlament.gov.rs/",
      "Nastava je nekomercijalna - dopusteno uz navodjenje RIK-a kao izvora. ND: izvedene tabele/karte oznaciti kao nasu analizu, ne kao RIK-ov proizvod; bez komercijalne upotrebe; sloj 'biracki odbori 2026' (imena osoba) ne uzimati."),
    z("opendata.arcgis.com", "Geoportal gradske trznice (ArcGIS Online Grada Zagreba)", "nepotvrdjeno", "nije navedena",
      "ArcGIS item 55461536... (Feature Layer, vlasnik kmudronja, ArcGIS Online Grada Zagreba, access public): polja licenseInfo i accessInformation su prazna. Uslovi za www.zagreb.hr su potvrdjeni, ali nisu izricito vezani za ovaj item.",
      "https://www.arcgis.com/sharing/rest/content/items/55461536a14e46a69c81a0a67e56c53f?f=json",
      "Koristiti u nastavi uz navodjenje Grada Zagreba kao izvora; pre javne objave potvrditi uslov kod Grada Zagreba ili na data.zagreb.hr."),
    z("www.biznisinfo.ba", "BiznisInfo.ba - RSS", "nepotvrdjeno", "sva prava pridrzana (Agencija Number One, Sarajevo)",
      "Podnozje: 'Sva prava pridrzana'; stranica uslova koristenja nije nadjena u navigaciji.",
      "https://www.biznisinfo.ba/",
      RAW + "samo naslov + link uz izvor; bez redistribucije."),
    z("tntportal.ba", "TNT Portal (Travnik) - RSS", "nepotvrdjeno", "nije navedena",
      "Procitan je samo Impressum (izdavac TNT d.o.o. Travnik); uslovi prenosa sadrzaja nisu nadjeni.",
      "https://tntportal.ba/impressum/",
      RAW + "samo naslov + link uz izvor; za duzi prenos pitati TNT d.o.o. Travnik."),
    z("travnik-grad.info", "Travnik-grad.info - RSS", "nepotvrdjeno", "sva prava zadrzana (podnozje)",
      "Podnozje: 'Copyright 2026 Travnik-grad.info. All rights reserved.'; stranica uslova nije nadjena.",
      "https://travnik-grad.info/",
      RAW + "samo naslov + link uz izvor; za duzi prenos pitati izdavaca."),
    z("raw", "Lokalne kopije gradskih odluka o zonama (Beograd, Novi Pazar) iz raw/", "nepotvrdjeno", "nije proverena",
      "Dva lokalna .htm fajla ('file://raw/...') sa gradskim odlukama o zonama; sluzbeni listovi nisu ponovo otvoreni u ovom koraku, pa tacan izvor preuzimanja i uslovi nisu potvrdjeni (moguce preko Paragraf demo izdanja - vidi zapis demo.paragraf.rs).",
      "(lokalno) urban_lab_db/raw/beograd/, raw/novi_pazar/",
      "Izvedeni GeoJSON poreskih zona (curated/boundaries) ne predstavljati kao 'sluzbeni' sloj dok se ne navede sluzbeni list; raw/ je van repa."),
]

d = json.loads(P.read_text(encoding="utf-8"))
postoje = {h.strip().split(" ")[0] for e in d["izvori"] for h in e["host"].split(";")}
dodato = [e for e in N if e["host"].split(";")[0].strip() not in postoje]
d["izvori"] += dodato
P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps({"dodato": len(dodato), "ukupno": len(d["izvori"])}))
