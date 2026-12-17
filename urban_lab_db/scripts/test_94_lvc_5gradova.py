"""test_94 — OFFLINE provera uporedne LVC analize svih 5 gradova (OP2 + OP4)."""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE.parent
ANALYSIS = DB / "curated" / "analysis"
DOCS = DB / "docs"

greske = []
ok = 0


def check(lbl, cond, det=""):
    global ok
    if cond:
        ok += 1
    else:
        greske.append(lbl + (f": {det}" if det else ""))


def main():
    jp = ANALYSIS / "lvc_analiza_5_gradova.json"
    cp = ANALYSIS / "lvc_analiza_5_gradova.csv"
    mp = ANALYSIS / "lvc_analiza_5_gradova.md"
    dp = DOCS / "26_OP2_ZAGREB_TRAVNIK_I_LVC_5_GRADOVA.md"
    for p in (jp, cp, mp, dp):
        check(f"{p.name} postoji", p.exists() and p.stat().st_size > 200)

    data = json.loads(jp.read_text(encoding="utf-8"))
    rows = list(csv.DictReader(cp.open(encoding="utf-8", newline="")))
    ids = [r["city_id"] for r in rows]
    check("svih 5 gradova prisutno", set(ids) == {"beograd", "zagreb", "sarajevo", "novi_pazar", "travnik"}, str(ids))

    by = {c["city_id"]: c for c in data["gradovi"]}
    check("ZG širi LVC = 214,5 mln EUR", abs(by["zagreb"]["lvc_broad_rev_eur"] - 214500000) < 1000)
    check("ZG rekurentni = 120,0 mln EUR", abs(by["zagreb"]["recurrent_property_rev_eur"] - 120000000) < 1000)
    check("TR renta 6,806,535 KM potvrđena", abs(data["budzeti_detalj"]["travnik"]["renta_722435_km"] - 6806535.0) < 1.0)
    check("TR LVC udeo > 25%", by["travnik"]["lvc_broad_budget_share_pct"] > 25.0)
    check("SA KS stalni porez = 10,370,842 KM", abs(data["budzeti_detalj"]["sarajevo_ks"]["stalni_porez_nekretnine_km"] - 10370842.0) < 1.0)
    check("SA konsolidovano 11 budžeta prisutno u budzeti_detalj", data["budzeti_detalj"].get("sarajevo_konsolidovano_11", {}).get("entities_count") == 11)
    check("SA širi LVC konsolidovano > 55 mln EUR (> 130 EUR/stan)", by["sarajevo"]["lvc_broad_rev_eur"] > 55000000 and by["sarajevo"]["lvc_broad_per_capita_eur"] > 130.0)
    check("BG/NP zadržali efektivnu stopu iz skripte 85",
          abs(by["beograd"]["effective_tax_rate_on_land_pct"] - 0.098) < 0.001
          and abs(by["novi_pazar"]["effective_tax_rate_on_land_pct"] - 0.010) < 0.001)

    if greske:
        print(f"TEST 94 PALA ({len(greske)} gresaka, {ok} ok):")
        for g in greske:
            print("  -", g)
        sys.exit(1)
    print(f"TEST 94 PROLAZI: {ok}/{ok} provera ok — svih 5 gradova (BG, ZG, SA, NP, TR) zatvoreno.")


if __name__ == "__main__":
    main()
