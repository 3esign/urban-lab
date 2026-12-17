"""test_95 — OFFLINE provera konsolidacije 11 budžeta Kantona Sarajevo (KS + Grad Sarajevo + 9 općina, 2026)."""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE.parent
ANALYSIS = DB / "curated" / "analysis"
DOCS = DB / "docs"
RAW_B = DB / "raw" / "sarajevo" / "budzeti_2026"

greske = []
ok = 0


def check(lbl, cond, det=""):
    global ok
    if cond:
        ok += 1
    else:
        greske.append(lbl + (f": {det}" if det else ""))


def main():
    jp = ANALYSIS / "sarajevo_konsolidacija_2026.json"
    cp = ANALYSIS / "sarajevo_konsolidacija_2026.csv"
    mp = ANALYSIS / "sarajevo_konsolidacija_2026.md"
    dp = DOCS / "27_SARAJEVO_KONSOLIDACIJA_KS_GRAD_9_OPCINA_LVC_2026.md"
    for p in (jp, cp, mp, dp):
        check(f"{p.name} postoji", p.exists() and p.stat().st_size > 500)

    data = json.loads(jp.read_text(encoding="utf-8"))
    s = data["sazetak"]
    ents = data["entiteti"]
    by = {e["entity_id"]: e for e in ents}

    expected_ids = {
        "kanton_sarajevo", "grad_sarajevo",
        "centar", "stari_grad", "novo_sarajevo", "novi_grad",
        "ilidza", "vogosca", "hadzici", "ilijas", "trnovo",
    }
    check("svih 11 entiteta prisutno", set(by.keys()) == expected_ids, str(sorted(by.keys())))
    check("stanovništvo 9 općina == 421.531 (KS)", s["population_ks_2024"] == 421531)
    check(
        "zbir stanovništva 9 općina == KS",
        sum(e["population_2024"] for e in ents if e["tier"].startswith("municipality")) == 421531,
    )

    # Svi izvorni fajlovi imaju SHA-256 i postoje na disku
    for e in ents:
        check(f"{e['entity_id']} ima 64-hex SHA-256", len(e.get("source_sha256", "")) == 64)
        fp = DB / e["source_file"]
        check(f"{e['entity_id']} raw fajl na disku", fp.exists() and fp.stat().st_size > 5000, str(fp))

    # Aritmetički identiteti za konsolidaciju
    gross = round(sum(e["total_budget_km"] for e in ents), 2)
    intra = round(sum(e["intra_ks_transfers_km"] for e in ents if e["entity_id"] != "kanton_sarajevo"), 2)
    check("bruto zbir budžeta tačan", abs(s["gross_consolidated_budget_km"] - gross) < 0.05)
    check("intra-KS transferi tačni", abs(s["intra_ks_transfers_km"] - intra) < 0.05)
    check("neto budžet == bruto - intra-KS", abs(s["net_consolidated_budget_km"] - (gross - intra)) < 0.05)

    # Novo Sarajevo 732114 == 2.300.000 (uključujući prelomljeni red 59.000 KM) -> intra_ks == 10.866.000
    check("Novo Sarajevo intra-KS transferi == 10.866.000 KM", abs(by["novo_sarajevo"]["intra_ks_transfers_km"] - 10866000.0) < 1.0, str(by["novo_sarajevo"]["intra_ks_transfers_km"]))

    # Ključni verifikovani LVC iznosi iz primarnih budžeta
    check("KS stalni porez 714111+714112 == 10.370.842 KM", abs(by["kanton_sarajevo"]["stalni_porez_71411_km"] - 10370842.0) < 1.0)
    check("Grad Sarajevo promet nepokretnosti == 9.100.000 KM", abs(by["grad_sarajevo"]["promet_i_nasljedje_km"] - 9100000.0) < 1.0)
    check("Novi Grad renta 722435 == 9.350.000 KM", abs(by["novi_grad"]["renta_722435_km"] - 9350000.0) < 1.0)
    check("Ilidža renta 722435 == 6.000.000 KM", abs(by["ilidza"]["renta_722435_km"] - 6000000.0) < 1.0)
    check("Centar tekuća renta == 3.500.000 KM (razgr. 3.828.000 isključeno)", abs(by["centar"]["renta_722435_km"] - 3500000.0) < 1.0 and abs(by["centar"]["renta_razgraniceno_km"] - 3828000.0) < 1.0)
    check("Novo Sarajevo tekuća renta == 2.500.000 KM (razgr. 10.300.000 isključeno)", abs(by["novo_sarajevo"]["renta_722435_km"] - 2500000.0) < 1.0 and abs(by["novo_sarajevo"]["renta_razgraniceno_km"] - 10300000.0) < 1.0)
    check("Vogošća tekuća renta == 1.120.341,47 KM (razgr. 200.000 isključeno)", abs(by["vogosca"]["renta_722435_km"] - 1120341.47) < 0.05)
    check("Trnovo uređenje 722433 == 1.464.000 KM i per capita > 800 EUR", abs(by["trnovo"]["uredjenje_722433_km"] - 1464000.0) < 1.0 and by["trnovo"]["lvc_per_capita_eur"] > 800.0)
    check("Stari Grad usvojeni budžet == 37.583.000 KM i zakup > 9,8M KM", abs(by["stari_grad"]["total_budget_km"] - 37583000.0) < 1.0 and by["stari_grad"]["zakup_nekretnina_km"] > 9800000.0)

    # Konsolidovani zbir LVC == zbir svih 11 entiteta
    lvc_sum = round(sum(e["lvc_core_km"] for e in ents), 2)
    check("konsolidovani LVC == zbir 11 entiteta", abs(s["lvc_core_km"] - lvc_sum) < 0.05)
    check("konsolidovani LVC > 100 mln KM (> 50 mln EUR)", s["lvc_core_km"] > 100e6 and s["lvc_core_eur"] > 50e6)
    check("LVC multiplikator vs KS-only > 10x", s["lvc_multiplier_vs_ks_only"] > 10.0)

    # CSV ima 11 entiteta + 1 zbirni red = 12 redova
    rows = list(csv.DictReader(cp.open(encoding="utf-8", newline="")))
    check("CSV ima 12 redova (11 entiteta + 1 konsolidovani)", len(rows) == 12, str(len(rows)))

    if greske:
        print(f"TEST 95 PALA ({len(greske)} gresaka, {ok} ok):")
        for g in greske:
            print("  -", g)
        sys.exit(1)
    print(f"TEST 95 PROLAZI: {ok}/{ok} provera ok — svih 11 budžeta KS (Kanton + Grad + 9 općina) verifikovano.")


if __name__ == "__main__":
    main()
