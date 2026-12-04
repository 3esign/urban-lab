"""45 - F3n dopuna 2: gis.stat.gov.rs (copyrightText po sloju, citano 2026-12-04) i open.ejn.gov.ba (/terms-and-conditions je CMS).
Menja curated/analysis/prava_izvora.json (idempotentno po oznaci u polju 'uslovi'); zatim pokrenuti 41_prava_izvora.py.
Statusi ostaju 'nepotvrdjeno': prazan copyrightText nije licenca. Samo cita REST JSON sa gis.stat.gov.rs (dokaz: docs/07 + ovaj skript kroz 'uslovi')."""
import json
from _paths import DB_DIR

P = DB_DIR / "curated/analysis/prava_izvora.json"
OZN_GIS = "[F3n2 REST pregled]"
OZN_EJN = "[F3n2 CMS]"

GIS_DOP = (" " + OZN_GIS + " Procitano 2026-12-04: REST katalog /server/rest/services ima 21 uslugu (5 MapServer MIL*, GeoRS/kosovo_i_metohija i GeoRS/republika_2022 "
           "Feature+MapServer, 11 Hosted FeatureServer slojeva popisa 2022 i popisa poljoprivrede 2023, 1 GPServer). Polje copyrightText je prazno ('') u svih 21; "
           "description/serviceDescription su prazni; licenseInfo/accessInformation ne postoje u odgovorima; documentInfo.Author prazan. "
           "Dakle servis ne nosi nikakvu naznaku prava, ni ogranicenje ni licencu. To nije licenca - pa status ostaje nepotvrdjeno. "
           "Bazi koristene usluge: Hosted/Indikatori_Popis_stanovistva_grid_4, Indikatori_popis_stanivnistva_2022_1 (slojevi 24 i 29), Opstine_dashboard, Popis_poljoprivrede_2023_Opstine.")
EJN_DOP = (" " + OZN_EJN + " /terms-and-conditions na next.ejn.gov.ba je Angular SPA (main-UN6EKBQT.js, 122 KB); statican HTML vraca samo ljusku (isti za svaku putanju, i za api.next.ejn.gov.ba/), "
           "link 'Terms and conditions' postoji u podnozju ali tekst se ucitava iz CMS-a preko API-ja bez javno dokumentovane putanje; pokusaj statickog citanja ne daje tekst. "
           "Potrebno: pregledac (JS) ili pisani odgovor Agencije za javne nabavke BiH.")


def main():
    d = json.loads(P.read_text(encoding="utf-8"))
    promene = []
    for e in d["izvori"]:
        if e["host"] == "gis.stat.gov.rs" and OZN_GIS not in e["uslovi"]:
            e["uslovi"] += GIS_DOP
            e["posledica"] = ("Servis ne nosi licencu ni ogranicenje (copyrightText prazan u 21 usluzi). Nastavna upotreba uz 'Izvor: RZS'; "
                              "izvedene/preracunate vrednosti oznaciti kao izmenjene (uslovi RZS); sirove granice ne objavljivati dok RZS ne odgovori. Nacrt upita: docs/08_NACRTI_UPITA_PRAVA.md.")
            promene.append("gis.stat.gov.rs: copyrightText prazan u 21/21")
        if e["host"] == "open.ejn.gov.ba" and OZN_EJN not in e["uslovi"]:
            e["uslovi"] += EJN_DOP
            promene.append("open.ejn.gov.ba: terms su CMS/SPA, staticki nedostupni")
    P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"promene": promene}, ensure_ascii=False))


main()
