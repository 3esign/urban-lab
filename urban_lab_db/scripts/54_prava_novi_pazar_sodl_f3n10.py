"""54 - F3n dopuna 10 (2026-12-04): Novi Pazar budzeti 2019-2024 (data.gov.rs, 'sodl') preuzeti skriptom 53; dopuna registra prava.
Procitano: (1) data.gov.rs API /api/1/datasets/licenses/: sodl = 'Српска лиценца за отворене податке', maintainer ITE, flags generic, url=null
(nema posebne stranice teksta); (2) cl. 26 Zakona o elektronskoj upravi (Sl. glasnik RS 27/2018, PDF mduls.gov.rs, procitan u celini)
= sadrzaj 'slobodne licence'; (3) api skup po skup: svih 6 skupova budzeta (2019-2024) license='sodl'.
Status zapisa novipazar.rs (PDF budzet 2026) se NE menja: taj dokument nije medju skupovima. Idempotentno; zatim 41_prava_izvora.py."""
import json
from _paths import DB_DIR

P = DB_DIR / "curated/analysis/prava_izvora.json"
OZN = "[F3n10 sodl]"
NP = ("Preuzeto 19 xlsx resursa 6 skupova 'Буџет града Новог Пазара' 2019-2024 (raw/novi_pazar/budzet_sodl/<godina>/, skripta 53; svi fajlovi "
      "otvoreni i velicinom se poklapaju sa API-jem; sva 6 skupa license='sodl' po data.gov.rs API-ju). Tekst: sodl nema vlastitu stranicu "
      "(API licenses: url=null, maintainer ITE, generic); sadrzaj 'slobodne licence' je cl. 26 Zakona o elektronskoj upravi (27/2018): "
      "komercijalna i nekomercijalna ponovna upotreba, preuzimanje/distribucija/prilagodjavanje/povezivanje/izmene, uz obavezno navodjenje "
      "organa, datuma preuzimanja, adrese i jasnu oznaku izmena; share-alike nema. Cl. 25 st. 5 t. 3 izuzima podatke sa iskljucivim pravom "
      "intelektualne svojine. Nije proveren prociscen tekst posle izmena iz 2026 (Sl. glasnik 80/2026).")
DG = (" [F3n10 sodl] Po skupu provereno za Grad Novi Pazar: 6 budzetskih skupova 2019-2024, svi license='sodl' (API); 19 fajlova preuzeto.")


def main():
    d = json.loads(P.read_text(encoding="utf-8"))
    n = 0
    for e in d["izvori"]:
        if e["host"] == "www.novipazar.rs" and OZN not in e["uslovi"]:
            e["uslovi"] += " " + OZN + " " + NP
            e["posledica"] = ("Sacuvani budzet 2026 (PDF) i gradjanski vodic: bez licence, upit gradu (docs/08). Budzeti 2019-2024 (xlsx, "
                              "raw/novi_pazar/budzet_sodl/) su pod 'sodl': smeju u analizu i objavu, i komercijalno, uz 'Grad Novi Pazar, "
                              "Portal otvorenih podataka, datum preuzimanja, adresa skupa' i oznaku izmena.")
            n += 1
        if e["host"] == "data.gov.rs" and OZN not in e["posledica"]:
            e["posledica"] += DG
            n += 1
    P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"izmenjeno_zapisa": n}))


main()
