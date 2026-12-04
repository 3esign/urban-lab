"""46 - F3n dopuna 3 (2026-12-04): demo.paragraf.rs radi preko http (ranije samo https probano, ECONNREFUSED :443);
novipazar.rs: data.gov.rs API pokazuje licencu 'sodl' (Srpska licenca za otvorene podatke) na budzetima 2019-2024.
Menja curated/analysis/prava_izvora.json (idempotentno po oznaci u 'uslovi'); zatim pokrenuti 41_prava_izvora.py.
Statusi ostaju 'nepotvrdjeno': ni uslovi Paragrafa (ICEfaces popup) ni licenca budzeta 2026 nisu procitani."""
import json
from _paths import DB_DIR

P = DB_DIR / "curated/analysis/prava_izvora.json"
OZN_PAR = "[F3n3 http]"
OZN_NP = "[F3n3 sodl]"

PAR_DOP = (" " + OZN_PAR + " Ispravka: sajt JESTE dostupan - http://demo.paragraf.rs/ vraca 302 na /WebParagrafDemo/ (200, 202 KB, 'Paragraf Lex Demo'); raniji ECONNREFUSED "
           "bio je samo za https:443 (https nema slusaoca). Stranica je ICEfaces aplikacija; 'Informacije o licenci' je popup (accountPopup) ciji se tekst ne ucitava u statickom HTML-u, "
           "pa uslovi izdavaca i dalje nisu procitani. Potrebno: pregledac sa JS-om ili pisani upit izdavacu.")
NP_DOP = (" " + OZN_NP + " data.gov.rs API (/api/1/datasets/?organization=<id>): 67 skupova Grada Novog Pazara, svi sa license='sodl' (Srpska licenca za otvorene podatke, "
          "generic, maintainer ITE; /api/1/datasets/licenses/ ne daje url teksta). Budzeti 2019-2024 (xlsx, planirani prihodi/rashodi) imaju tu licencu; budzet 2026 (PDF sa novipazar.rs) i "
          "gradjanski vodic NISU medju skupovima. Dakle licenca postoji za ranije godine, ne za sacuvani dokument; zato ostaje nepotvrdjeno. Tekst licence 'sodl' nije procitan.")


def main():
    d = json.loads(P.read_text(encoding="utf-8"))
    promene = []
    for e in d["izvori"]:
        if e["host"] == "demo.paragraf.rs" and OZN_PAR not in e["uslovi"]:
            e["uslovi"] += PAR_DOP
            e["posledica"] = ("Ne objavljivati i ne redistribuirati HTML/prikaz iz Paragrafa (uslovi izdavaca nisu procitani - licencni popup je dinamicki). "
                              "Sami propisi nisu autorsko delo (ZASP cl. 6), pa za citiranje navoditi sluzbeni list (Sl. list grada Beograda / Novog Pazara); vidi zapis 'raw' za brojeve.")
            promene.append("demo.paragraf.rs: dostupan preko http, uslovi u JS popupu")
        if e["host"] == "www.novipazar.rs" and OZN_NP not in e["uslovi"]:
            e["uslovi"] += NP_DOP
            e["posledica"] = ("Budzetski dokumenti su javni akti; licenca 'sodl' postoji za budzete 2019-2024 na data.gov.rs, ne za sacuvani budzet 2026. "
                              "Za objavu navesti izvor; za licencom pokriven uporedni niz koristiti data.gov.rs xlsx 2022-2024; za 2026 upit gradu (docs/08).")
            promene.append("novipazar.rs: data.gov.rs sodl za 2019-2024, 2026 nije pokriven")
    P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"promene": promene}, ensure_ascii=False))


main()
