"""47 - F3n dopuna 4 (2026-12-04): demo.paragraf.rs - uslovi PROCITANI (JS alert pri ulasku, uhvacen headless Chrome-om, vidi 47_cdp_paragraf_dijalog.cjs);
open.ejn.gov.ba - /terms-and-conditions otvoren u Chrome-u sa JS-om: ruta se menja ali stranica prikazuje istu ljusku portala (778 znakova), tekst uslova se ne prikazuje.
Menja curated/analysis/prava_izvora.json (idempotentno po oznaci u 'uslovi'); zatim pokrenuti 41_prava_izvora.py."""
import json
from _paths import DB_DIR

P = DB_DIR / "curated/analysis/prava_izvora.json"
OZN_PAR = "[F3n4 alert]"
OZN_EJN = "[F3n4 chrome]"

PAR_USLOVI = (" " + OZN_PAR + " PROCITANO (headless Chrome, 2026-12-04): pri ulasku na http://demo.paragraf.rs/WebParagrafDemo/ izdavac prikazuje JS upozorenje: "
              "'Svi dokumenti koji se nalaze u Paragraf Lex Demo verziji su pod autorsko pravnom zastitom i ne smeju se, bez dozvole Paragraf Lex d.o.o, kopirati ili umnozavati, "
              "niti koristiti u bilo koje svrhe osim za direktno citanje. Paragraf Lex d.o.o. zadrzava sva autorska prava na svim dokumentima, graficka resenja i funkcionalnosti iz Paragraf Lex Demo verzije. "
              "Tipovi dokumenata: Propisi, Vesti i Obrasci se mogu citati bez naknade. Ostalim dokumentima mozete pristupiti ukoliko se pretplatite na pravnu bazu Paragraf Lex. "
              "Paragraf Lex d.o.o. zadrzava pravo promene obima pristupa dokumentima.' Popup 'Informacije o licenci' nema dodatni tekst u prikazu.")
EJN_DOP = (" " + OZN_EJN + " Headless Chrome sa JS-om: klik na 'Terms and conditions' menja URL u /terms-and-conditions, ali telo stranice ostaje isto kao na pocetnoj (778 znakova, "
           "app-root/app-public-root); tekst uslova se ne prikazuje (isto i za /privacy-policy). CMS sadrzaj ili ne postoji ili se ne ucitava bez prijave. Ostaje: pisani upit Agenciji za javne nabavke BiH (docs/08).")


def main():
    d = json.loads(P.read_text(encoding="utf-8"))
    promene = []
    for e in d["izvori"]:
        if e["host"] == "demo.paragraf.rs" and OZN_PAR not in e["uslovi"]:
            e["uslovi"] += PAR_USLOVI
            e["licenca"] = "sva prava zadrzana (Paragraf Lex d.o.o.); Propisi, Vesti i Obrasci samo za direktno citanje, bez kopiranja/umnozavanja"
            e["status"] = "potvrdjeno"
            e["provereno"] = "2026-12-04"
            e["posledica"] = ("Ne kopirati, ne umnozavati i ne redistribuirati tekst, HTML ni prikaz iz Paragrafa; koristiti samo za direktno citanje. "
                              "Sami propisi nisu autorsko delo (ZASP cl. 6): za citiranje i objavu uzeti tekst iz sluzbenog lista (Sl. list grada Beograda / Novog Pazara), ne iz Paragrafa. "
                              "Sacuvani demo fajlovi ostaju samo u raw/ (interna upotreba), van svake objave.")
            promene.append("demo.paragraf.rs: uslovi procitani (JS alert) -> potvrdjeno, sva prava zadrzana")
        if e["host"] == "open.ejn.gov.ba" and OZN_EJN not in e["uslovi"]:
            e["uslovi"] += EJN_DOP
            promene.append("open.ejn.gov.ba: terms ruta u Chrome-u prikazuje samo ljusku, ostaje nepotvrdjeno")
    P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"promene": promene}, ensure_ascii=False))


main()
