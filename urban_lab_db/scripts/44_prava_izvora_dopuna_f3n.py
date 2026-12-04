"""44 - F3n dopuna registra prava izvora: RZS podsajtovi (podela zapisa), poreklo raw/ iz manifesta, Paragraf.
Menja curated/analysis/prava_izvora.json (idempotentno: radi samo dok zapis RZS podsajtova nije vec podeljen),
zatim treba pokrenuti 41_prava_izvora.py. Nista ne preuzima; stranice su citane rucno 2026-12-04
(popis2022/popispoljoprivrede podnozje, RZS 'Uslovi koriscenja', lokalni PDF publikacije, ZASP cl. 6);
poreklo raw/ je proveravano nad manifest.jsonl (SHA256 lokalnih .htm fajlova se poklapa sa manifestom)."""
import json
from _paths import DB_DIR

P = DB_DIR / "curated/analysis/prava_izvora.json"
D = "2026-12-04"
STARI_RZS = "popispoljoprivrede.stat.gov.rs; gis.stat.gov.rs; popis2022.stat.gov.rs; publikacije.stat.gov.rs"
RZS_URL = "https://www.stat.gov.rs/sr-Latn/copyright"

RZS_OK = dict(
    host="popispoljoprivrede.stat.gov.rs; popis2022.stat.gov.rs; publikacije.stat.gov.rs",
    izvor="RZS Srbije - podsajtovi (popis poljoprivrede, popis 2022, publikacije)",
    licenca="Uslovi RZS: preuzimanje, umnozavanje, distribucija i upotreba (i komercijalna) uz navodjenje RZS kao izvora, osim ako nije drugacije naznaceno; bez imenovane licence",
    uslovi=("Podnozje popispoljoprivrede.stat.gov.rs i popis2022.stat.gov.rs: 'Uslovi koriscenja' vodi na www.stat.gov.rs/sr-cyrl/copyright/ "
            "(isti uslovi vaze). Uslovi RZS: datoteke i statisticki podaci smeju se preuzimati, umnozavati, distribuirati i koristiti komercijalno i nekomercijalno "
            "uz navodjenje RZS kao izvora; izmenjene/preracunate podatke treba jasno oznaciti kao izmenjene, uz izvor, naziv ko je menjao i opis izmene; "
            "fotografije su sa Shutterstock/Pixabay pod njihovim pravilima. Publikacije: lokalni PDF 'Opstine i regioni u Republici Srbiji 2025' "
            "(raw/common/rzs_opstine_i_regioni_2025.pdf) kaze 'Prilikom koriscenja podataka objavljenih u ovoj publikaciji obavezno je navesti izvor.' "
            "publikacije.stat.gov.rs vraca HTTP 403 iz ovog okruzenja, pa je njegova naslovna stranica nepregledana; zakljucak o njemu se oslanja na tekst publikacije i opste uslove RZS."),
    dokaz_url=RZS_URL + " ; https://popispoljoprivrede.stat.gov.rs/ ; https://popis2022.stat.gov.rs/sr-Latn/",
    provereno=D, status="potvrdjeno",
    posledica=("RZS podaci (popis 2022, popis poljoprivrede, publikacije) smeju u izvedenu bazu i objavu uz 'Izvor: RZS'; "
               "preracunate vrednosti oznaciti kao izmenjene (ko i sta). Fotografije sa sajta ne koristiti."))

RZS_GIS = dict(
    host="gis.stat.gov.rs",
    izvor="RZS Srbije - GIS (ArcGIS REST katalog slojeva)",
    licenca="nepotvrdjeno",
    uslovi=("Koren https://gis.stat.gov.rs/ vraca podrazumevanu IIS stranicu (703 bajta) bez podnozja, uslova i autorskih obavestenja; "
            "usluga je samo REST katalog (/server/rest/services). Opsti uslovi RZS (stat.gov.rs/copyright) ne pominju GIS izricito i vaze 'osim ako nije drugacije naznaceno'. "
            "Metapodaci pojedinih slojeva (copyrightText, licenseInfo) nisu citani."),
    dokaz_url="https://gis.stat.gov.rs/ ; " + RZS_URL,
    provereno=D, status="nepotvrdjeno",
    posledica=("Do citanja metapodataka sloja ili odgovora RZS: nastavna upotreba uz 'Izvor: RZS'; granice sa gis.stat.gov.rs ne objavljivati kao sirove fajlove, "
               "izvedene slojeve oznaciti kao izmenjene. Sledeci korak: citati copyrightText/description po sloju u REST JSON-u."))

RAW_UPD = dict(
    licenca="Gradski propisi nisu autorsko delo (ZASP cl. 6 st. 2 t. 1 i 2); izvor je sluzbeni list grada, kopija je preuzeta preko Paragraf demo izdanja",
    uslovi=("Poreklo iz manifest.jsonl (SHA256 lokalnih fajlova se poklapa): "
            "raw/beograd/beograd_odluka_zone_granice.htm = Odluka o odredjivanju zona i najopremljenijih zona (Sl. list grada Beograda 55/2013, 87/2014, 69/2015, 78/2017, 96/2022), "
            "url http://demo.paragraf.rs/demo/combined/Old/t/t2022_11/BG_096_2022_005.htm; "
            "raw/beograd/beograd_poreske_zone_cene_2026.htm = Odluka o prosecnim cenama m2 za 2026 (Sl. list grada Beograda 82/2025 i 100/2025 - ispr.), BG_082_2025_002.htm; "
            "raw/novi_pazar/novi_pazar_odluka_zone_granice.htm = Odluka o odredjivanju zona i najopremljenije zone (Sl. list grada Novog Pazara 9/2015, 11/2016, 9/2021), NP_009_2021_002.htm; "
            "raw/novi_pazar/novi_pazar_poreske_zone_cene_2026.htm = Resenje o utvrdjivanju prosecnih cena m2 za 2026 (Sl. list grada Novog Pazara 14/2025 i 4/2026 - ispr.), NP_014_2025_002.htm. "
            "Zakon o autorskom i srodnim pravima cl. 6: 'Ne smatraju se autorskim delom: zakoni, podzakonski akti i drugi propisi; sluzbeni materijali drzavnih organa...' "
            "(tekst procitan na paragraf.rs/propisi/zakon_o_autorskom_i_srodnim_pravima.html). Ostaje nepregledano: uslovi Paragraf demo izdanja (sajt nedostupan), "
            "pa i prikaz/redakcija Paragrafa; autenticni tekst je u sluzbenom listu."),
    dokaz_url="manifest.jsonl (url + sha256 po fajlu) ; https://www.paragraf.rs/propisi/zakon_o_autorskom_i_srodnim_pravima.html",
    provereno=D, status="potvrdjeno",
    posledica=("Tekst odluka sme se citirati i navoditi uz oznaku sluzbenog lista (brojevi iznad); raw/ HTML kopije Paragrafa i dalje ne redistribuirati (van repa). "
               "Izvedeni GeoJSON poreskih zona sme se objaviti uz navedeni sluzbeni list kao izvor. "
               "Ispravke provereno: NP 4/2026 menja cenu poslovnih zgrada u II i III zoni na 178.230 i 142.583 RSD/m2 - te vrednosti su vec u raw tekstu i u izvedenom sloju "
               "(poslovne_eur_m2 1523.33 i 1218.66 pri kursu 117 RSD/EUR). BG 100/2025 brise iznose u koloni 'Drugo zemljište'; izvedeni sloj tu kolonu ne koristi."))

PARAGRAF_POS = ("Ne objavljivati i ne redistribuirati HTML/prikaz iz Paragrafa (uslovi izdavaca nepoznati, sajt nedostupan). Sami propisi nisu autorsko delo "
                "(ZASP cl. 6), pa za citiranje navoditi sluzbeni list (Sl. list grada Beograda / Novog Pazara); vidi zapis 'raw' za brojeve.")


def main():
    d = json.loads(P.read_text(encoding="utf-8"))
    izv = d["izvori"]
    promene = []
    for i, e in enumerate(izv):
        if e["host"] == STARI_RZS:
            izv[i] = RZS_OK
            izv.insert(i + 1, RZS_GIS)
            promene.append("RZS podeljen: 3 potvrdjeno + gis nepotvrdjeno")
            break
    for e in izv:
        if e["host"] == "raw" and e["posledica"] != RAW_UPD["posledica"]:
            e.update(RAW_UPD)
            promene.append("raw potvrdjeno (poreklo + ZASP cl. 6)")
        if e["host"] == "demo.paragraf.rs" and e["posledica"] != PARAGRAF_POS:
            e["posledica"] = PARAGRAF_POS
            promene.append("paragraf posledica dopunjena")
    P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"promene": promene, "ukupno": len(izv)}, ensure_ascii=False))


main()
