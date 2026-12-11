"""test_91 — OP2 krug 1 (Sarajevo): OFFLINE test (bez mreže) nad sačuvanim izvodom akata.

Proverava, samo iz lokalnih fajlova (raw/sarajevo/op2/ + curated/analysis/):
  1. bid_rent_tax_zones_sa_2026.csv ima iste kolone kao bid_rent_tax_zones_bg_np_2026.csv + izvor_akt + izvor_strana
  2. broj zona u CSV == broj zona parsiranih iz sačuvanih izvoda akata (raw/sarajevo/op2/act_<id>.html/.txt)
  3. bar dve vrednosti po gradu (sarajevo) poklapaju se doslovno sa tekstom akta:
     za svaku zonu proverava se da oba broja raspona (KM/m²) postoje u izvodu akta,
     i da je gradj_zem_eur_m2 == sredina raspona / 1,95583 (zaokruženo na 2 dec)
  4. svaki red ima izvor_akt (naziv+broj glasila+datum+URL) i izvor_strana (član/tabela + raspon)

Pokretanje: python test_91_op2_sa_offline.py   (iz scripts/; izlaz 0 = prolazi)
"""
import csv
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB_DIR = HERE.parent
RAW = DB_DIR / "raw" / "sarajevo" / "op2"
CUR = DB_DIR / "curated" / "analysis"

spec = importlib.util.spec_from_file_location("m91", HERE / "91_op2_poreske_zone_sa.py")
m91 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m91)  # __main__ guard sprečava mrežu

greske = []
ok_brojac = 0


def check(label, cond, detail=""):
    global ok_brojac
    if cond:
        ok_brojac += 1
    else:
        greske.append(label + (": " + detail if detail else ""))


def km_str(x: float) -> str:
    """1701.0 -> '1.701,00' (format kakav je u aktu)."""
    s = f"{x:.2f}"
    intpart, dec = s.split(".")
    intpart = f"{int(intpart):,}".replace(",", ".")
    return f"{intpart},{dec}"


def main():
    bg_header = (CUR / "bid_rent_tax_zones_bg_np_2026.csv").read_text(encoding="utf-8-sig").splitlines()[0].strip().split(",")
    sa_path = CUR / "bid_rent_tax_zones_sa_2026.csv"
    check("CSV postoji", sa_path.exists())
    sa_header = sa_path.read_text(encoding="utf-8").splitlines()[0].strip().split(",")
    check("iste kolone kao BG/NP + izvor_akt + izvor_strana",
          sa_header == bg_header + ["izvor_akt", "izvor_strana"], str(sa_header))

    rows = list(csv.DictReader(sa_path.open(encoding="utf-8", newline="")))
    check("svi redovi city_id=sarajevo", all(r["city_id"] == "sarajevo" for r in rows), f"{len(rows)} redova")

    # parsiraj zone iz sačuvanih izvoda akata (HTML za tabele, TXT za tekst) i uporedi
    total_izvoda = 0
    vrednosti_doslovno = 0
    for akt in m91.AKTI:
        html_p = RAW / f"act_{akt['id']}.html"
        txt_p = RAW / f"act_{akt['id']}.txt"
        check(f"izvod akta {akt['id']} postoji (html+txt)", html_p.exists() and txt_p.exists())
        src = html_p.read_text(encoding="utf-8", errors="replace") if html_p.exists() else ""
        txt = txt_p.read_text(encoding="utf-8", errors="replace") if txt_p.exists() else ""
        zones = m91.parse_tabela_zona(akt, src) if akt["nacin"] == "tabela" else m91.parse_tekst_zona(akt, txt)
        csv_rows = [r for r in rows if f"act/{akt['id']}" in r["izvor_akt"]]
        check(f"broj zona {akt['opcina']} (akt {akt['id']}): CSV {len(csv_rows)} == izvod {len(zones)}",
              len(csv_rows) == len(zones) and len(zones) > 0, f"csv={len(csv_rows)} izvod={len(zones)}")
        total_izvoda += len(zones)
        for z in zones:
            zlabel = z["zona"] if z["zona"].upper().endswith("ZONA") else f"{z['zona']} zona"
            match = [r for r in csv_rows if r["zone_name"] == f"{akt['opcina']} — {zlabel}"]
            check(f"zona {akt['opcina']}/{z['zona']} ima red", len(match) == 1)
            if not match:
                continue
            r = match[0]
            # doslovna provera: oba broja raspona moraju postojati u izvodu akta
            lo_s, hi_s = km_str(z["lo"]), km_str(z["hi"])
            check(f"raspon {lo_s}–{hi_s} doslovno u aktu {akt['id']}", lo_s in txt and hi_s in txt,
                  f"lo={lo_s} hi={hi_s}")
            if lo_s in txt and hi_s in txt:
                vrednosti_doslovno += 1
            mid = round((z["lo"] + z["hi"]) / 2, 2)
            exp_eur = round(mid / m91.KM_EUR, 2)
            check(f"eur preračun {akt['opcina']}/{z['zona']}", abs(float(r["gradj_zem_eur_m2"]) - exp_eur) < 0.005,
                  f"csv={r['gradj_zem_eur_m2']} expected={exp_eur}")
            check(f"izvor_akt ima glasilo+broj+datum+URL {akt['opcina']}/{z['zona']}",
                  all(s in r["izvor_akt"] for s in (akt["glasilo"], akt["broj"], akt["datum"], f"act/{akt['id']}")))
            check(f"izvor_strana ima clan+raspon {akt['opcina']}/{z['zona']}",
                  akt["clan"].split(",")[0] in r["izvor_strana"] and "KM" in r["izvor_strana"])

    check("ukupan broj zona: CSV == zbir iz svih akata", len(rows) == total_izvoda,
          f"csv={len(rows)} izvodi={total_izvoda}")
    check("bar dve vrednosti po gradu doslovno potvrđene", vrednosti_doslovno >= 2, f"{vrednosti_doslovno}")

    ob = json.loads((CUR / "bid_rent_tax_zones_sa_2026_obuhvat.json").read_text(encoding="utf-8"))
    check("obuhvat json ima sve zone", len(ob["zone"]) == len(rows), f"{len(ob['zone'])} vs {len(rows)}")

    if greske:
        print(f"TEST 91 PALA ({len(greske)} gresaka, {ok_brojac} ok):")
        for g in greske:
            print("  -", g)
        sys.exit(1)
    print(f"TEST 91 PROLAZI: {ok_brojac}/{ok_brojac} provera ok — zona {len(rows)}, doslovno potvrđenih vrednosti {vrednosti_doslovno} (bez mreže).")


if __name__ == "__main__":
    main()
