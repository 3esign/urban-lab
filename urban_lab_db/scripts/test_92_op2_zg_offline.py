"""test_92 — OP2 krug 2 (Zagreb): OFFLINE test (bez mreže) nad sačuvanim izvodom
   Izvješća o tržištu nekretnina Grada Zagreba za 2025. godinu.

Proverava:
  1. bid_rent_tax_zones_zg_2026.csv ima iste kolone kao bid_rent_tax_zones_bg_np_2026.csv + izvor_akt + izvor_strana
  2. svih 8 GZ zona iz PDF izvoda je u CSV i oba broja raspona postoje doslovno u tekstu PDF-a
  3. gradj_zem_eur_m2 == sredina raspona (zaokruženo na 2 dec)
  4. naselja CSV ima >= 45 naselja, uključujući ZAGREB (189,28 €/m²) i SESVETE (87,52 €/m²) doslovno potvrđene u tekstu
"""
import csv
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB_DIR = HERE.parent
RAW = DB_DIR / "raw" / "zagreb" / "op2"
CUR = DB_DIR / "curated" / "analysis"

spec = importlib.util.spec_from_file_location("m92", HERE / "92_op2_poreske_zone_zg.py")
m92 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m92)

greske = []
ok_brojac = 0


def check(label, cond, detail=""):
    global ok_brojac
    if cond:
        ok_brojac += 1
    else:
        greske.append(label + (": " + detail if detail else ""))


def main():
    bg_header = (CUR / "bid_rent_tax_zones_bg_np_2026.csv").read_text(encoding="utf-8-sig").splitlines()[0].strip().split(",")
    zg_path = CUR / "bid_rent_tax_zones_zg_2026.csv"
    check("CSV postoji", zg_path.exists())
    zg_header = zg_path.read_text(encoding="utf-8").splitlines()[0].strip().split(",")
    check("iste kolone kao BG/NP + izvor_akt + izvor_strana", zg_header == bg_header + ["izvor_akt", "izvor_strana"], str(zg_header))

    pdf_p = RAW / "izvjesce_trziste_nekretnina_zg_2025.pdf"
    txt_p = RAW / "izvjesce_trziste_nekretnina_zg_2025.txt"
    check("raw PDF + TXT postoje", pdf_p.exists() and txt_p.exists())
    txt = txt_p.read_text(encoding="utf-8")

    zones = m92.parse_gz_zones(txt)
    rows = list(csv.DictReader(zg_path.open(encoding="utf-8", newline="")))
    check("broj GZ zona == 8", len(rows) == 8 and len(zones) == 8, f"csv={len(rows)} pdf={len(zones)}")
    check("svi redovi city_id=zagreb", all(r["city_id"] == "zagreb" for r in rows))

    vrednosti = 0
    for z, r in zip(zones, rows):
        check(f"raspon {z['lo_str']}–{z['hi_str']} doslovno u PDF-u", z["lo_str"] in txt and z["hi_str"] in txt)
        if z["lo_str"] in txt and z["hi_str"] in txt:
            vrednosti += 1
        exp = round((z["lo_eur_m2"] + z["hi_eur_m2"]) / 2, 2)
        check(f"sredina {z['zone_name'][:25]}", abs(float(r["gradj_zem_eur_m2"]) - exp) < 0.005, f"{r['gradj_zem_eur_m2']} vs {exp}")
        check(f"izvor_akt sadrži URL", "zagreb.hr" in r["izvor_akt"])
        check(f"izvor_strana sadrži pogl. 3.2.12", "3.2.12" in r["izvor_strana"])

    nas_path = CUR / "bid_rent_tax_zones_zg_2026_naselja.csv"
    nas_rows = list(csv.DictReader(nas_path.open(encoding="utf-8", newline="")))
    check("naselja >= 45", len(nas_rows) >= 45, str(len(nas_rows)))
    by_n = {r["naselje"]: r for r in nas_rows}
    check("ZAGREB 189.28 doslovno", "ZAGREB" in by_n and abs(float(by_n["ZAGREB"]["gradj_zem_eur_m2"]) - 189.28) < 0.01 and "189,28" in txt)
    check("SESVETE 87.52 doslovno", "SESVETE" in by_n and abs(float(by_n["SESVETE"]["gradj_zem_eur_m2"]) - 87.52) < 0.01 and "87,52" in txt)

    if greske:
        print(f"TEST 92 PALA ({len(greske)} gresaka, {ok_brojac} ok):")
        for g in greske:
            print("  -", g)
        sys.exit(1)
    print(f"TEST 92 PROLAZI: {ok_brojac}/{ok_brojac} provera ok — GZ zona {len(rows)}, naselja {len(nas_rows)}, doslovnih raspona {vrednosti} (bez mreže).")


if __name__ == "__main__":
    main()
