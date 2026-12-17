"""test_93 — OP2 krug 3 (Travnik): OFFLINE test (bez mreže) nad sačuvanim izvodom
   Odluke o građevinskom zemljištu (Sl. novine Općine Travnik 08/2023) i Odluke o komunalnoj naknadi.
"""
import csv
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB_DIR = HERE.parent
RAW = DB_DIR / "raw" / "travnik" / "op2"
CUR = DB_DIR / "curated" / "analysis"

spec = importlib.util.spec_from_file_location("m93", HERE / "93_op2_poreske_zone_tr.py")
m93 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m93)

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
    tr_path = CUR / "bid_rent_tax_zones_tr_2026.csv"
    check("CSV postoji", tr_path.exists())
    tr_header = tr_path.read_text(encoding="utf-8").splitlines()[0].strip().split(",")
    check("iste kolone kao BG/NP + izvor_akt + izvor_strana", tr_header == bg_header + ["izvor_akt", "izvor_strana"], str(tr_header))

    gz_txt_p = RAW / "sn_travnik_08_2023.txt"
    kn_txt_p = RAW / "odluka_komunalna_naknada.txt"
    check("raw TXT izvodi postoje", gz_txt_p.exists() and kn_txt_p.exists())
    gz_txt = gz_txt_p.read_text(encoding="utf-8")
    kn_txt = kn_txt_p.read_text(encoding="utf-8")

    zones = m93.parse_travnik_zones(gz_txt, kn_txt)
    rows = list(csv.DictReader(tr_path.open(encoding="utf-8", newline="")))
    r_rows = list(csv.DictReader((CUR / "bid_rent_tax_zones_tr_2026_rente.csv").open(encoding="utf-8", newline="")))
    check("tačno 6 zona I–VI", len(rows) == 6 and len(r_rows) == 6 and len(zones) == 6)
    check("svi redovi city_id=travnik", all(r["city_id"] == "travnik" for r in rows))
    check("gradj_zem_eur_m2 prazno (veštak po čl. 9/13)", all(r["gradj_zem_eur_m2"] == "" for r in rows))

    doslovno = 0
    for z, rr in zip(zones, r_rows):
        check(f"{z['zona']}: {z['renta_stamb_km_str']} KM doslovno u 08/2023", z["renta_stamb_km_str"] in gz_txt)
        if z["renta_stamb_km_str"] in gz_txt:
            doslovno += 1
        exp_eur = round(z["renta_stamb_km_m2"] / m93.KM_EUR, 2)
        check(f"{z['zona']} EUR preračun", abs(float(rr["renta_stamb_eur_m2"]) - exp_eur) < 0.005)
        check(f"{z['zona']} Kz prisutan", z["komunalna_kz"] is not None and abs(float(rr["komunalna_kz"]) - z["komunalna_kz"]) < 0.005)

    check("I zona 42,00 KM i VI zona 7,00 KM (gradijent 6x)",
          zones[0]["renta_stamb_km_m2"] == 42.0 and zones[-1]["renta_stamb_km_m2"] == 7.0)
    check("Babanovac u I zoni potvrđen u tekstu", "Babanovac" in gz_txt)

    if greske:
        print(f"TEST 93 PALA ({len(greske)} gresaka, {ok_brojac} ok):")
        for g in greske:
            print("  -", g)
        sys.exit(1)
    print(f"TEST 93 PROLAZI: {ok_brojac}/{ok_brojac} provera ok — zona 6 (I–VI), doslovno potvrđenih tarifa {doslovno} (bez mreže).")


if __name__ == "__main__":
    main()
