"""51 - F3n dopuna 8 (2026-12-04): sacuvani PDF-ovi budzeta/izvestaja PROCITANI pdftotext-om u potrazi za napomenom o pravima.
Rezultat je negativan: nijedan dokument ne sadrzi autorsko-pravnu napomenu, zabranu umnozavanja ni uslov ponovne upotrebe
(pogoci samo za budzetske stavke 'autorska prava'/'licence' i opis posla). Status se NE menja (nema licence = nepotvrdjeno); dopisuje se dokaz.
Menja curated/analysis/prava_izvora.json (idempotentno); zatim 41_prava_izvora.py."""
import json
from _paths import DB_DIR

P = DB_DIR / "curated/analysis/prava_izvora.json"
OZN = "[F3n8 PDF]"
DOPUNE = {
    "mf.ks.gov.ba": (" " + OZN + " Budzet KS 2026 (raw/sarajevo/budzet_ks_2026.pdf, 302 str., 1,24 M znakova teksta, pdftotext) procitan: nema napomene o autorskom pravu, zabrani "
                     "umnozavanja ni uslovu navodjenja izvora; pogoci 'autorska prava/licence' su iskljucivo budzetske stavke prihoda/rashoda. Odsustvo napomene nije licenca - status ostaje nepotvrdjeno."),
    "zpr.ks.gov.ba": (" " + OZN + " Izvjestaj o razvoju KS za 2025 (raw/sarajevo/zpr_ks_izvjestaj_razvoj_2025.pdf, 178 str.) procitan: nema autorsko-pravne napomene ni uslova ponovne upotrebe. "
                      "Tabele nose 'Izvor: ...' (npr. 'Zavod za planiranje razvoja KS na osnovu Mjesecnog statistickog biltena FZZS', 'Izvjestaja o razvoju FBiH') - za te brojeve vazi uslov izvornog izdavaoca. "
                      "Odsustvo napomene nije licenca - status ostaje nepotvrdjeno."),
    "opcinatravnik.com.ba": (" " + OZN + " Budzet 2026 i rebalans 2026 (raw/travnik/travnik_budzet_2026.pdf, travnik_rebalans_2026.pdf, po 56 str.) procitani pdftotext-om: nema autorsko-pravne napomene ni uslova ponovne upotrebe. "
                             "Odsustvo napomene nije licenca - status ostaje nepotvrdjeno. travnik_dug_2026.xlsx i travnik_izvrsenje_2025.xls nisu citani u pogledu napomena."),
}


def main():
    d = json.loads(P.read_text(encoding="utf-8"))
    promene = []
    for e in d["izvori"]:
        dop = DOPUNE.get(e["host"])
        if dop and OZN not in e["uslovi"]:
            e["uslovi"] += dop
            promene.append(e["host"] + ": dopisan dokaz iz PDF-a (status nepromenjen: " + e["status"] + ")")
    P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"promene": promene}, ensure_ascii=False))


main()
