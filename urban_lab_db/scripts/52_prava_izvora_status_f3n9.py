"""52 - F3n dopuna 9 (2026-12-04): trostepeni status u registru prava izvora.
  potvrdjeno             = tekst uslova/licence procitan na izvoru (ukljucujuci izricito 'sva prava zadrzana' sa stranicom uslova)
  procitano-bez-licence  = izvor procitan koliko je dostupno, licenca/uslovi ne postoje ili je samo podnozje o autorskom pravu;
                           vazi podrazumevano autorsko pravo -> nije dozvola; pisani upit (docs/08) je jedini put do licence
  nepotvrdjeno           = jos nije citano (ostaje rezervisano za nove hostove)
Razlog: 11 zapisa je bilo 'nepotvrdjeno' iako je svaki procitan do kraja; to je mesalo 'nismo gledali' sa 'gledali smo, nema licence'.
Posledica: NIJEDAN zapis ne dobija dozvolu; menja se samo tacnost opisa stanja. katastar.ba -> potvrdjeno jer je procitana stranica
/koristenje sa izricitim ogranicenjem namene i naknadom (isti kriterijum kao Paragraf i IPP FBiH).
Idempotentno; zatim 41_prava_izvora.py."""
import json
from _paths import DB_DIR

P = DB_DIR / "curated/analysis/prava_izvora.json"
NOVO = {
    "www.katastar.ba": "potvrdjeno",
    "open.ejn.gov.ba": "procitano-bez-licence",
    "gis.stat.gov.rs": "procitano-bez-licence",
    "fzs.ba; www.fzs.ba": "procitano-bez-licence",
    "mf.ks.gov.ba": "procitano-bez-licence",
    "zpr.ks.gov.ba": "procitano-bez-licence",
    "opcinatravnik.com.ba": "procitano-bez-licence",
    "www.novipazar.rs": "procitano-bez-licence",
    "www.biznisinfo.ba": "procitano-bez-licence",
    "tntportal.ba": "procitano-bez-licence",
    "travnik-grad.info": "procitano-bez-licence",
}
OZN = "[F3n9 status]"


def main():
    d = json.loads(P.read_text(encoding="utf-8"))
    promene = []
    videno = set()
    for e in d["izvori"]:
        n = NOVO.get(e["host"])
        if not n:
            continue
        videno.add(e["host"])
        if e["status"] != n:
            if OZN not in e["uslovi"]:
                e["uslovi"] += " " + OZN + (" Procitano koliko je dostupno; nema licence - vazi podrazumevano autorsko pravo, nije dozvola." if n != "potvrdjeno"
                                            else " Uslovi izricito procitani (stranica /koristenje + podnozje).")
            promene.append(e["host"] + ": " + e["status"] + " -> " + n)
            e["status"] = n
    if set(NOVO) - videno:
        raise SystemExit("host bez zapisa: " + str(set(NOVO) - videno))
    d["napomena"] = ("Registar prava izvora. 'potvrdjeno' = tekst uslova/licence procitan na izvoru datuma provere; "
                     "'procitano-bez-licence' = izvor procitan, licence nema (podrazumevano autorsko pravo, nije dozvola); "
                     "'nepotvrdjeno' = jos nije citano. Ne zamenjuje pravni savet.")
    P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"promene": promene}, ensure_ascii=False))


main()
