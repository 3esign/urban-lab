"""48 - F3n dopuna 5 (2026-12-04): metapodaci.ippfbih.gov.ba - procitano svih 404 zapisa upita any=Sarajevo (ranije 100), polje legalConstraints.
Preuzimanje: 48_ippfbih_svi_zapisi.py (@maxPageSize=100, strane 1-100, 101-200, 201-300, 301-400, 401-404; po zapisu uuid, 404 jedinstvena).
Razvrstavanje legalConstraints po zapisu (najstroza oznaka): ograniceno/na zahtjev 370, naknada 8, tajnost 3, otvoreno za uvid 15, u skladu sa propisima 5, neodredjeno 1, bez polja 2 (zbir 404).
Menja curated/analysis/prava_izvora.json (idempotentno po oznaci); zatim pokrenuti 41_prava_izvora.py."""
import json
from _paths import DB_DIR

P = DB_DIR / "curated/analysis/prava_izvora.json"
OZN = "[F3n5 404]"
USLOVI = (" " + OZN + " PROCITANO SVIH 404 zapisa (2026-12-04; raniji tekst o 100 zapisa je zamenjen). Katalog nema opste uslove; uslovi su po zapisu (legalConstraints). "
          "Po zapisu, najstroza oznaka: 370 zapisa ograniceno korisenje ili izdavanje na zahtjev (npr. 'Vektorski podaci imaju ogranicen pristup i izdaju se na zahtjev'), "
          "8 izdavanje uz naknadu, 3 zasticeno tajnoscu, 1 'nisu dostupni za javni pregled ... ne ustupaju se trecim licima' (JP Autoceste FBiH), "
          "15 samo 'nema ogranicenja javnom uvidu/pristupu', 5 'u skladu sa vazecim propisima', 2 bez polja. "
          "301 zapis je mesovit: pdf tekstualni i graficki dio plana 'nema ogranicenja javnom pristupu' (uvid), a vektorski/dwg dio ogranicen. "
          "'Nema ogranicenja javnom pristupu' je uslov pristupa (uvid), ne licenca za ponovnu upotrebu; nijedan zapis ne daje otvorenu licencu (CC/ODbL).")
POS = ("Preuzeti su samo metapodaci kataloga (404 zapisa), ne sami skupovi. Vektorske/dwg skupove NE preuzimati ni objavljivati bez pisanog odobrenja vlasnika zapisa (uglavnom opcine KS i FGU); "
       "pdf planove samo za uvid i citiranje uz izvor. Metapodaci se u radu koriste kao popis i upucivanje (naslov, vlasnik, identifikator), uz 'Izvor: IPP FBiH, metapodaci.ippfbih.gov.ba'. "
       "Sam tekst metapodataka nema izricit uslov ponovne upotrebe - ne objavljivati ih u celosti.")


def main():
    d = json.loads(P.read_text(encoding="utf-8"))
    promene = []
    for e in d["izvori"]:
        if e["host"] == "metapodaci.ippfbih.gov.ba" and OZN not in e["uslovi"]:
            e["uslovi"] += USLOVI
            e["licenca"] = "nema licence na nivou kataloga; po zapisu: 370/404 ograniceno ili na zahtjev, 8 uz naknadu, 3 tajnost; otvorena licenca ni u jednom"
            e["status"] = "potvrdjeno"
            e["provereno"] = "2026-12-04"
            e["dokaz_url"] = "urban_lab_db/raw/sarajevo/ippfbih_records_sarajevo_*.json (6 fajlova, 404 zapisa, polje legalConstraints)"
            e["posledica"] = POS
            promene.append("metapodaci.ippfbih.gov.ba: 404/404 zapisa procitano -> potvrdjeno")
    P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"promene": promene}, ensure_ascii=False))


main()
