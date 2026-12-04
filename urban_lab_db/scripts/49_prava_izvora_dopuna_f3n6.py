"""49 - F3n dopuna 6 (2026-12-04): www.izbori.ba - uslovi ponovne upotrebe PROCITANI u zvanicnom Vodicu za pristup informacijama CIK BiH (pogl. 5, str. 16-18):
ponovna upotreba po ZOSPI, komercijalna i nekomercijalna; dokumenti objavljeni na sluzbenoj stranici bez takse i naknade; Obrazac 2 samo za neobjavljeno.
Stranica 'Pristup informacijama' (CategoryID=65) nadjena klikom na jezik (49_cdp_tekst_stranice.cjs), preuzeto 49_izbori_pristup_informacijama.py.
Menja curated/analysis/prava_izvora.json (idempotentno); zatim 41_prava_izvora.py."""
import json
from _paths import DB_DIR

P = DB_DIR / "curated/analysis/prava_izvora.json"
OZN = "[F3n6 vodic]"
USLOVI = (" " + OZN + " PROCITANO (2026-12-04): stranica nema uslove koristenja ni oznaku autorskog prava (podnozje samo adresa CIK-a). Naslovna ima samo izbor jezika; nakon izbora jezika (/?Lang=3) stoji meni "
          "'Pristup informacijama' (Default.aspx?CategoryID=65) sa Vodicem, Odlukom o visini naknade, Obrascem 2 'Zahtjev za ponovnu upotrebu dokumenata'. Vodic (pogl. 5, str. 16-18): "
          "'Pravo na ponovnu upotrebu dokumenata u komercijalne ili nekomercijalne svrhe ... ima svaki korisnik prava na slobodan pristup informacijama' (ZOSPI); "
          "'Institucija BiH ne naplacuje administrativnu taksu i naknadu za ponovnu upotrebu dokumenata kad dokumente objavljuje na sluzbenoj internet stranici'; "
          "zahtjev na Obrascu 2 podnosi se za dokumente koji nisu objavljeni, rjesenje u roku 15 dana; institucija 'daje podatke ... bez ogranicenja, za slobodnu upotrebu i u otvorenom formatu', "
          "uslove moze odrediti samo u opravdanim slucajevima i ne smiju biti diskriminirajuci; podaci zasticeni Zakonom o zastiti licnih podataka nisu otvoreni podaci. "
          "Odluka o visini naknade je skenirani PDF (bez tekstualnog sloja, nije procitana). Ogranicenje dokaza: Vodic je opsti propis o ponovnoj upotrebi, ne licenca za konkretan API; "
          "da li je JSON API (izbori.ba) 'sluzbena objava' nije izricito navedeno.")
POS = ("Rezultati izbora koje CIK BiH objavljuje na sluzbenoj stranici mogu se koristiti i u nastavi i u objavi (ZOSPI, komercijalno i nekomercijalno, bez naknade) uz navodjenje 'Izvor: CIK BiH, www.izbori.ba'; "
       "ne uzimati licne podatke osim imena kandidata iz objavljenih rezultata. Za dokumente koji nisu objavljeni: Obrazac 2. Pre objave sadrzaja iz API-ja koji nema stranicu na sajtu, "
       "nepotvrdjeno da je 'sluzbena objava' - u radu navesti da je preuzeto sa sluzbenog API-ja i drzati uz objavljene 'Potvrdjene rezultate'.")


def main():
    d = json.loads(P.read_text(encoding="utf-8"))
    promene = []
    for e in d["izvori"]:
        if e["host"] == "www.izbori.ba" and OZN not in e["uslovi"]:
            e["uslovi"] += USLOVI
            e["licenca"] = "nema licence na stranici; pravo ponovne upotrebe po ZOSPI BiH (Vodic CIK BiH pogl. 5): komercijalno i nekomercijalno, bez takse/naknade za objavljene dokumente"
            e["status"] = "potvrdjeno"
            e["provereno"] = "2026-12-04"
            e["dokaz_url"] = "https://www.izbori.ba/Documents/press/pristup_informacijama/vodic_za_pristup_informacijama-bos.pdf (raw/common/izbori_ba/izbori_vodic_pristup_informacijama.pdf)"
            e["posledica"] = POS
            promene.append("www.izbori.ba: uslovi ponovne upotrebe procitani (Vodic CIK, ZOSPI) -> potvrdjeno")
    P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"promene": promene}, ensure_ascii=False))


main()
