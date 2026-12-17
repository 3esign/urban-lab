"""94 — OP2 + OP4 sinteza: uporedna LVC (Land Value Capture) analiza svih 5 gradova
   (Beograd, Zagreb, Sarajevo, Novi Pazar, Travnik) za 2026. godinu.

   Spaja rezultate:
   - BG + NP: curated/analysis/lvc_analiza_bg_np.json (skripta 85, Sl. list BG 82/2025, NP 14/2025)
   - SA (OP2 1/3): curated/analysis/bid_rent_tax_zones_sa_2026.csv + raw/sarajevo/budzet_ks_2026.pdf
   - ZG (OP2 2/3): curated/analysis/bid_rent_tax_zones_zg_2026.csv + _naselja.csv
                   + raw/zagreb/proracun-grada-zagreba-2026_2e8a08fd_konsolidirani-plan-prihodi-2026-csv.csv
   - TR (OP2 3/3): curated/analysis/bid_rent_tax_zones_tr_2026_rente.csv
                   + raw/travnik/travnik_budzet_2026.pdf
   - Budžeti/stanovništvo: curated/tables/fiscal_budgets_2025_2026.csv

   Samo lokalno (bez mreže; manifest se ne menja).

   Izlaz:
   - curated/analysis/lvc_analiza_5_gradova.csv
   - curated/analysis/lvc_analiza_5_gradova.json
   - curated/analysis/lvc_analiza_5_gradova.md
   - docs/26_OP2_ZAGREB_TRAVNIK_I_LVC_5_GRADOVA.md

   Pokretanje: python 94_lvc_analiza_5_gradova.py   (iz scripts/)
"""
from _paths import DB_DIR
import csv
import json
import re
from pathlib import Path
from pypdf import PdfReader

BASE = Path(str(DB_DIR))
CUR = BASE / "curated"
TABLES = CUR / "tables"
ANALYSIS = CUR / "analysis"
DOCS = BASE / "docs"
RAW = BASE / "raw"

KM_EUR = 1.95583


def parse_zagreb_budget_lvc():
    """Čita zvanični konsolidirani plan prihoda Grada Zagreba 2026 (data.zagreb.hr CSV)."""
    p = RAW / "zagreb" / "proracun-grada-zagreba-2026_2e8a08fd_konsolidirani-plan-prihodi-2026-csv.csv"
    acc_sum = {}
    total = 0.0
    with open(p, encoding="utf-8-sig", errors="replace") as f:
        for row in csv.DictReader(f, delimiter=";"):
            acc = (row.get("OznakaOdjeljka") or "").strip()
            sk = (row.get("NazivSkupine") or "").strip()
            val_s = (row.get("Plan") or "0").replace(".", "").replace(",", ".").strip()
            try:
                v = float(val_s)
            except Exception:
                v = 0.0
            total += v
            acc_sum[acc] = acc_sum.get(acc, 0.0) + v
            if acc == "6423" and "SPOMENIČK" in sk.upper():
                acc_sum["6423_spomenicka"] = acc_sum.get("6423_spomenicka", 0.0) + v
    return {
        "total_budget_eur": round(total, 2),
        "stalni_porez_nekretnine_6131_eur": round(acc_sum.get("6131", 0.0), 2),
        "promet_nekretnina_6134_eur": round(acc_sum.get("6134", 0.0), 2),
        "nasljedstva_darovi_6132_eur": round(acc_sum.get("6132", 0.0), 2),
        "komunalna_naknada_6532_eur": round(acc_sum.get("6532", 0.0), 2),
        "komunalni_doprinos_6531_eur": round(acc_sum.get("6531", 0.0), 2),
        "spomenicka_renta_6423_eur": round(acc_sum.get("6423_spomenicka", 0.0), 2),
        "zakup_imovine_6422_eur": round(acc_sum.get("6422", 0.0), 2),
        "izvor": "data.zagreb.hr konsolidirani-plan-prihodi-2026 CSV",
    }


def parse_ks_budget_lvc():
    """Čita konto 714111/714112/714113 iz zvaničnog Budžeta Kantona Sarajevo za 2026. (PDF)."""
    p = RAW / "sarajevo" / "budzet_ks_2026.pdf"
    rd = PdfReader(str(p))
    txt = "\n".join((rd.pages[i].extract_text() or "") for i in range(min(8, len(rd.pages))))

    def grab_ks(code):
        m = re.search(rf"\b{code}\b[^\n]*?([\d,]+)\s+([\d,]+)", txt)
        if not m:
            raise ValueError(f"KS budžet: nije nađen konto {code}")
        return float(m.group(1).replace(",", ""))

    fiz = grab_ks("714111")
    prav = grab_ks("714112")
    mot = grab_ks("714113")
    nekretnine_km = fiz + prav
    return {
        "porez_imovina_fiz_714111_km": fiz,
        "porez_imovina_prav_714112_km": prav,
        "porez_motorna_vozila_714113_km": mot,
        "stalni_porez_nekretnine_km": nekretnine_km,
        "stalni_porez_nekretnine_eur": round(nekretnine_km / KM_EUR, 2),
        "izvor": "mf.ks.gov.ba budzet_ks_2026.pdf (str. 3; bez 714113 motornih vozila i bez općinskih renti/prometa)",
    }


def parse_travnik_budget_lvc():
    """Čita 714110, 714121, 714130, 722321, 722433, 722435 iz Budžeta Općine Travnik 2026 (PDF)."""
    p = RAW / "travnik" / "travnik_budzet_2026.pdf"
    rd = PdfReader(str(p))
    txt = "\n".join((rd.pages[i].extract_text() or "") for i in range(min(5, len(rd.pages))))
    # u Travnik PDF-u kolona nacrt i prijedlog/usvojeno su dve cifre tipa 1.155.000,00; uzimamo drugu (usvojeni plan 2026)
    # koristimo pdfplumber ako pypdf razbije linije — probamo regex po kodu na celom bloku, pa pdfplumber fallback
    def km_f(s):
        return float(s.replace(".", "").replace(",", "."))

    import pdfplumber
    lines = []
    with pdfplumber.open(p) as pdf:
        for i in range(4):
            lines.extend((pdf.pages[i].extract_text() or "").splitlines())
    joined = "\n".join(lines)

    def grab_tr(code):
        m = re.search(rf"\b{code}\b[^\n]*?(\d[\d.]*,\d{{2}})\s+(\d[\d.]*,\d{{2}})", joined)
        if not m:
            raise ValueError(f"Travnik budžet: nije nađen konto {code}")
        return km_f(m.group(2))

    p_imovina = grab_tr("714110")
    p_naslj = grab_tr("714121")
    p_promet = grab_tr("714130")
    kom_takse = grab_tr("722321")
    uredjenje = grab_tr("722433")
    renta = grab_tr("722435")
    return {
        "stalni_porez_imovina_714110_km": p_imovina,
        "nasljedje_darovi_714121_km": p_naslj,
        "promet_nepokretnosti_714130_km": p_promet,
        "porez_imovina_ukupno_714000_km": p_imovina + p_naslj + p_promet,
        "komunalne_takse_722321_km": kom_takse,
        "uredjenje_zemljista_722433_km": uredjenje,
        "renta_722435_km": renta,
        "stalni_porez_imovina_eur": round(p_imovina / KM_EUR, 2),
        "promet_nepokretnosti_eur": round(p_promet / KM_EUR, 2),
        "renta_eur": round(renta / KM_EUR, 2),
        "lvc_paket_km": p_imovina + p_naslj + p_promet + kom_takse + uredjenje + renta,
        "lvc_paket_eur": round((p_imovina + p_naslj + p_promet + kom_takse + uredjenje + renta) / KM_EUR, 2),
        "izvor": "opcinatravnik.com.ba travnik_budzet_2026.pdf (str. 1–3)",
    }


def load_fiscal_base():
    out = {}
    with open(TABLES / "fiscal_budgets_2025_2026.csv", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if int(r["year"]) != 2026:
                continue
            key = (r["city_id"], r["entity_level"])
            out[key] = {
                "entity_name": r["entity_name"],
                "total_budget_eur": float(r["total_budget_eur"]),
                "population_ref": float(r["population_ref"]),
                "source_doc": r["source_doc"],
            }
    return out


def main():
    bg_np = json.loads((ANALYSIS / "lvc_analiza_bg_np.json").read_text(encoding="utf-8"))
    sa_rows = list(csv.DictReader((ANALYSIS / "bid_rent_tax_zones_sa_2026.csv").open(encoding="utf-8", newline="")))
    zg_rows = list(csv.DictReader((ANALYSIS / "bid_rent_tax_zones_zg_2026.csv").open(encoding="utf-8", newline="")))
    zg_nas = list(csv.DictReader((ANALYSIS / "bid_rent_tax_zones_zg_2026_naselja.csv").open(encoding="utf-8", newline="")))
    tr_rente = list(csv.DictReader((ANALYSIS / "bid_rent_tax_zones_tr_2026_rente.csv").open(encoding="utf-8", newline="")))

    fiscal = load_fiscal_base()
    zg_b = parse_zagreb_budget_lvc()
    ks_b = parse_ks_budget_lvc()
    tr_b = parse_travnik_budget_lvc()
    sa_kons_p = ANALYSIS / "sarajevo_konsolidacija_2026.json"
    sa_kons = json.loads(sa_kons_p.read_text(encoding="utf-8"))["sazetak"] if sa_kons_p.exists() else None

    # Sarajevo zone min/max (EUR/m2 sredine raspona)
    sa_vals = [float(r["gradj_zem_eur_m2"]) for r in sa_rows]
    sa_max, sa_min = max(sa_vals), min(sa_vals)
    sa_max_z = next(r["zone_name"] for r in sa_rows if float(r["gradj_zem_eur_m2"]) == sa_max)
    sa_min_z = next(r["zone_name"] for r in sa_rows if float(r["gradj_zem_eur_m2"]) == sa_min)

    # Zagreb GZ zone min/max
    zg_vals = [float(r["gradj_zem_eur_m2"]) for r in zg_rows]
    zg_max, zg_min = max(zg_vals), min(zg_vals)
    zg_nas_vals = [float(r["gradj_zem_eur_m2"]) for r in zg_nas]

    # Travnik renta min/max
    tr_vals = [float(r["renta_stamb_eur_m2"]) for r in tr_rente]
    tr_max, tr_min = max(tr_vals), min(tr_vals)

    bg = bg_np["gradovi"]["beograd"]
    np_ = bg_np["gradovi"]["novi_pazar"]
    f_zg = fiscal[("zagreb", "city_county_consolidated")]
    f_sa = fiscal[("sarajevo", "canton")]
    f_tr = fiscal[("travnik", "municipality")]

    zg_rec_eur = zg_b["stalni_porez_nekretnine_6131_eur"] + zg_b["komunalna_naknada_6532_eur"]
    zg_lvc_eur = (
        zg_b["stalni_porez_nekretnine_6131_eur"]
        + zg_b["promet_nekretnina_6134_eur"]
        + zg_b["komunalna_naknada_6532_eur"]
        + zg_b["komunalni_doprinos_6531_eur"]
    )

    cities = [
        {
            "city_id": "beograd",
            "city_name": "Beograd",
            "fiscal_level": bg["entity_name"],
            "population_ref": int(bg["population_ref"]),
            "total_budget_eur": round(bg["total_budget_eur"], 0),
            "zones_count": bg["zones_count"],
            "zone_basis": "poreske osnovice tržišne vrednosti (Sl. list BG 82/2025)",
            "land_price_max_eur_m2": bg["gradj_price_max_eur_m2"],
            "land_price_min_eur_m2": bg["gradj_price_min_eur_m2"],
            "zone_gradient_x": bg["land_price_gradient_x"],
            "gradient_metric": "cena građ. zemljišta (max/min poreska zona)",
            "recurrent_property_rev_eur": round(bg["property_tax_rev_eur"], 0),
            "recurrent_property_label": "porez na imovinu",
            "lvc_broad_rev_eur": round(bg["property_tax_rev_eur"], 0),
            "lvc_broad_label": "porez na imovinu (izdvojeno u budžetu)",
            "recurrent_budget_share_pct": round(bg["budget_share_pct"], 2),
            "lvc_broad_budget_share_pct": round(bg["budget_share_pct"], 2),
            "recurrent_per_capita_eur": round(bg["property_tax_per_capita_eur"], 2),
            "lvc_broad_per_capita_eur": round(bg["property_tax_per_capita_eur"], 2),
            "effective_tax_rate_on_land_pct": bg["effective_tax_rate_on_land_pct"],
            "lvc_payback_years": bg["lvc_payback_years"],
            "gis_zone_polygons": True,
        },
        {
            "city_id": "zagreb",
            "city_name": "Zagreb",
            "fiscal_level": f_zg["entity_name"],
            "population_ref": int(f_zg["population_ref"]),
            "total_budget_eur": round(zg_b["total_budget_eur"], 0),
            "zones_count": len(zg_rows),
            "zone_basis": "8 zakonskih GZ zona namene + 53 naselja (Izvješće o tržištu 2025, NN 78/15)",
            "land_price_max_eur_m2": zg_max,
            "land_price_min_eur_m2": zg_min,
            "zone_gradient_x": round(zg_max / zg_min, 2),
            "gradient_metric": "sredina GZ zona (3.750 / 107,5 €/m²; naselja 32,0×; ekstrem 400×)",
            "recurrent_property_rev_eur": round(zg_rec_eur, 0),
            "recurrent_property_label": "porez na nekretnine 6131 (10M) + komunalna naknada 6532 (110M)",
            "lvc_broad_rev_eur": round(zg_lvc_eur, 0),
            "lvc_broad_label": "6131 (10M) + 6532 kom. naknada (110M) + 6134 promet (56,5M) + 6531 kom. doprinos (38M)",
            "recurrent_budget_share_pct": round(zg_rec_eur / zg_b["total_budget_eur"] * 100.0, 2),
            "lvc_broad_budget_share_pct": round(zg_lvc_eur / zg_b["total_budget_eur"] * 100.0, 2),
            "recurrent_per_capita_eur": round(zg_rec_eur / f_zg["population_ref"], 2),
            "lvc_broad_per_capita_eur": round(zg_lvc_eur / f_zg["population_ref"], 2),
            "effective_tax_rate_on_land_pct": None,
            "lvc_payback_years": None,
            "gis_zone_polygons": False,
        },
        {
            "city_id": "sarajevo",
            "city_name": "Sarajevo",
            "fiscal_level": (
                "Kanton Sarajevo + Grad Sarajevo + 9 općina (neto konsolidovano; 4/9 općina za zone)"
                if sa_kons else f_sa["entity_name"] + " (4/9 općina za zone)"
            ),
            "population_ref": int(sa_kons["population_ks_2024"] if sa_kons else f_sa["population_ref"]),
            "total_budget_eur": round(sa_kons["net_consolidated_budget_eur"] if sa_kons else f_sa["total_budget_eur"], 0),
            "zones_count": len(sa_rows),
            "zone_basis": "21 zona naknade za zemljište (4 općine KS, Sl. novine KS 2026)",
            "land_price_max_eur_m2": sa_max,
            "land_price_min_eur_m2": sa_min,
            "zone_gradient_x": round(sa_max / sa_min, 2),
            "gradient_metric": f"sredina raspona ({sa_max_z} vs {sa_min_z})",
            "recurrent_property_rev_eur": round(
                sa_kons["stalni_porez_71411_eur"] if sa_kons else ks_b["stalni_porez_nekretnine_eur"], 0
            ),
            "recurrent_property_label": (
                "KS + 9 općina stalni porez na imovinu 714111+714112/714110 (18,97M KM; procena bez 714113 ~17,06M KM)"
                if sa_kons else "KS porez na imovinu 714111+714112 (bez mot. vozila i općinskih renti)"
            ),
            "lvc_broad_rev_eur": round(
                sa_kons["lvc_core_eur"] if sa_kons else ks_b["stalni_porez_nekretnine_eur"], 0
            ),
            "lvc_broad_label": (
                "KS + Grad + 9 općina: 71411 stalni (18,97M KM) + 71412/13 promet (47,61M) + 722435 renta (24,02M) + 722433 uređenje (7,21M) + 722431 dodjela (6,13M) + 72232 kom. takse (3,73M)"
                if sa_kons else "samo kantonalni 714111+714112 (općinske rente/promet nisu konsolidovani u KS budžetu)"
            ),
            "recurrent_budget_share_pct": (
                sa_kons["rekurentni_share_net_budget_pct"]
                if sa_kons else round(ks_b["stalni_porez_nekretnine_eur"] / f_sa["total_budget_eur"] * 100.0, 2)
            ),
            "lvc_broad_budget_share_pct": (
                sa_kons["lvc_core_share_net_budget_pct"]
                if sa_kons else round(ks_b["stalni_porez_nekretnine_eur"] / f_sa["total_budget_eur"] * 100.0, 2)
            ),
            "recurrent_per_capita_eur": (
                sa_kons["rekurentni_per_capita_eur"]
                if sa_kons else round(ks_b["stalni_porez_nekretnine_eur"] / f_sa["population_ref"], 2)
            ),
            "lvc_broad_per_capita_eur": (
                sa_kons["lvc_core_per_capita_eur"]
                if sa_kons else round(ks_b["stalni_porez_nekretnine_eur"] / f_sa["population_ref"], 2)
            ),
            "effective_tax_rate_on_land_pct": None,
            "lvc_payback_years": None,
            "gis_zone_polygons": False,
        },
        {
            "city_id": "novi_pazar",
            "city_name": "Novi Pazar",
            "fiscal_level": np_["entity_name"],
            "population_ref": int(np_["population_ref"]),
            "total_budget_eur": round(np_["total_budget_eur"], 0),
            "zones_count": np_["zones_count"],
            "zone_basis": "poreske osnovice tržišne vrednosti (Sl. list NP 14/2025)",
            "land_price_max_eur_m2": np_["gradj_price_max_eur_m2"],
            "land_price_min_eur_m2": np_["gradj_price_min_eur_m2"],
            "zone_gradient_x": np_["land_price_gradient_x"],
            "gradient_metric": "cena građ. zemljišta (max/min poreska zona)",
            "recurrent_property_rev_eur": round(np_["property_tax_rev_eur"], 0),
            "recurrent_property_label": "porez na imovinu",
            "lvc_broad_rev_eur": round(np_["property_tax_rev_eur"], 0),
            "lvc_broad_label": "porez na imovinu (izdvojeno u budžetu)",
            "recurrent_budget_share_pct": round(np_["budget_share_pct"], 2),
            "lvc_broad_budget_share_pct": round(np_["budget_share_pct"], 2),
            "recurrent_per_capita_eur": round(np_["property_tax_per_capita_eur"], 2),
            "lvc_broad_per_capita_eur": round(np_["property_tax_per_capita_eur"], 2),
            "effective_tax_rate_on_land_pct": np_["effective_tax_rate_on_land_pct"],
            "lvc_payback_years": np_["lvc_payback_years"],
            "gis_zone_polygons": True,
        },
        {
            "city_id": "travnik",
            "city_name": "Travnik",
            "fiscal_level": f_tr["entity_name"],
            "population_ref": int(f_tr["population_ref"]),
            "total_budget_eur": round(f_tr["total_budget_eur"], 0),
            "zones_count": len(tr_rente),
            "zone_basis": "6 zakonskih zona rente/komunalne (Sl. novine Travnik 08/2023; cena zemljišta po veštaku)",
            "land_price_max_eur_m2": None,
            "land_price_min_eur_m2": None,
            "zone_gradient_x": round(tr_max / tr_min, 2),
            "gradient_metric": "zakonska renta po m² objekta (42 → 7 KM/m²; komunalna Kz 2,0×)",
            "recurrent_property_rev_eur": round(tr_b["stalni_porez_imovina_eur"], 0),
            "recurrent_property_label": "stalni porez na imovinu 714110 (1,155M KM)",
            "lvc_broad_rev_eur": round(tr_b["lvc_paket_eur"], 0),
            "lvc_broad_label": "714000 imovina+promet (2,83M KM) + 722435 renta (6,81M KM) + 722433 uređenje (0,15M) + 722321 kom. takse (1,0M)",
            "recurrent_budget_share_pct": round(tr_b["stalni_porez_imovina_eur"] / f_tr["total_budget_eur"] * 100.0, 2),
            "lvc_broad_budget_share_pct": round(tr_b["lvc_paket_eur"] / f_tr["total_budget_eur"] * 100.0, 2),
            "recurrent_per_capita_eur": round(tr_b["stalni_porez_imovina_eur"] / f_tr["population_ref"], 2),
            "lvc_broad_per_capita_eur": round(tr_b["lvc_paket_eur"] / f_tr["population_ref"], 2),
            "effective_tax_rate_on_land_pct": None,
            "lvc_payback_years": None,
            "gis_zone_polygons": False,
        },
    ]

    # CSV
    csv_path = ANALYSIS / "lvc_analiza_5_gradova.csv"
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cities[0].keys()))
        w.writeheader()
        w.writerows(cities)

    zakljucci = [
        "Pet gradova pokazuje tri različita fiskalna modela hvatanja vrednosti zemljišta (LVC): (1) Srbija (BG, NP) se oslanja na ad-valorem godišnji porez na imovinu po poreskim zonama (11,1% budžeta u BG, 8,6% u NP); (2) Hrvatska (ZG) kombinuje niski paušalni porez na nekretnine (10 mln €, bez zona) sa snažnom zonskom komunalnom naknadom (110 mln €), porezom na promet nekretnina (56,5 mln €) i komunalnim doprinosom (38 mln €) — ukupno 214,5 mln € (279,6 €/stan, najviše među 5 gradova); (3) FBiH (SA, TR) ima nizak godišnji stalni porez na imovinu (23,0 €/stan u konsolidovanom SA; 11,6 €/stan u TR), ali snažne transakcione i građevinske naknade: konsolidovano Sarajevo (KS + Grad + 9 općina) prikuplja 107,67 mln KM (55,05 mln €, 130,6 €/stan — iznad Beograda 116,3 €/stan!), dok u Travniku građevinska renta (6,81 mln KM = 17,0% budžeta, Vlašić/Babanovac) diže širi LVC na 27,0% budžeta (108,2 €/stan).",
        "Gradijenti vrednosti zemljišta i naknada potvrđuju tezu 1 (veći grad = strmiji prostorni gradijent): Sarajevo (4 općine KS: Centar Ekstra vs Ilijaš VI) 176,7×; Beograd 82,7×; Zagreb 34,9× po sredinama 8 GZ kategorija (32,0× po 53 naselja, do 400× ekstrem 6.000/15 €/m²); Novi Pazar 10,4×; Travnik 6,0× na zakonskoj renti (2,0× na komunalnoj Kz).",
        "Zemlja-po-zemljište uporedivost zahteva oprez: samo Beograd i Novi Pazar imaju potpunu GIS geometriju poreskih zona nad celom administrativnom površinom, pa su efektivna stopa na ukupnu vrednost zemljišta (BG 0,098%, NP 0,010%) i LVC payback (BG 1.022 god, NP 10.228 god) izračunati samo za njih; za Zagreb, Sarajevo i Travnik zone su tekstualno/planski definisane bez javnih GIS poligona, pa se porede preko gradijenta, budžetskog udela i prihoda po stanovniku.",
        "Konsolidacija svih 11 budžeta u Kantonu Sarajevo (`95_sarajevo_9_opcina_budzeti_lvc.py`, `docs/27`) rešila je raniju institucionalnu iluziju: sam budžet KS (10,37M KM = 5,30M €, 0,52%) pokrivao je samo 9,6% sarajevskog LVC-a, dok je 90,4% (97,30M KM) bilo u budžetima Grada Sarajeva (9,10M KM prometa) i 9 općina (LVC čini čak 21,6% zbirnih općinskih budžeta; Novi Grad 39,7%, Ilidža 27,5%, Trnovo/Bjelašnica 26,7% i 834 €/stan).",
    ]

    payload = {
        "alat": "94_lvc_analiza_5_gradova.py",
        "godina": 2026,
        "op2_status": "ZATVORENO (3/3: Sarajevo 21 zona, Zagreb 8 GZ zona + 53 naselja, Travnik 6 zona; uz postojeće BG 14 + NP 7; Sarajevo konsolidovano 11/11 budžeta)",
        "budzeti_detalj": {"zagreb": zg_b, "sarajevo_ks": ks_b, "sarajevo_konsolidovano_11": sa_kons, "travnik": tr_b},
        "gradovi": cities,
        "zakljucci": zakljucci,
    }
    (ANALYSIS / "lvc_analiza_5_gradova.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    md = [
        "# Uporedna LVC analiza svih 5 gradova (2026) — zatvaranje OP2 + OP4",
        "",
        "Skripta: `scripts/94_lvc_analiza_5_gradova.py` (lokalno, bez mreže). Spaja poreske/zemljišne zone BG (14), NP (7), SA (21 u 4 općine, OP2 1/3), ZG (8 zakonskih GZ zona + 53 naselja, OP2 2/3) i TR (6 zona rente/komunalne, OP2 3/3) sa zvaničnim budžetima za 2026.",
        "",
        "## Uporedna tabela (5 gradova, 2026)",
        "",
        "| Grad | Zone (OP2) | Raspon cene zemljišta (EUR/m²) | Gradijent | Rekurentni porez/naknada (mln €) | Širi LVC paket (mln €) | Udeo u budžetu (rek. / širi) | Po stanovniku (rek. / širi EUR) |",
        "|---|---:|---|---:|---:|---:|---:|---:|",
    ]
    for c in cities:
        rng = (
            f"{c['land_price_min_eur_m2']:.2f} – {c['land_price_max_eur_m2']:.2f}"
            if c["land_price_max_eur_m2"] is not None
            else "veštak (renta 3,58–21,47)"
        )
        md.append(
            f"| **{c['city_name']}** | {c['zones_count']} | {rng} | **{c['zone_gradient_x']:.1f}×** | "
            f"{c['recurrent_property_rev_eur']/1e6:.2f} | {c['lvc_broad_rev_eur']/1e6:.2f} | "
            f"{c['recurrent_budget_share_pct']:.2f}% / **{c['lvc_broad_budget_share_pct']:.2f}%** | "
            f"{c['recurrent_per_capita_eur']:.1f} / **{c['lvc_broad_per_capita_eur']:.1f}** |"
        )

    md += [
        "",
        "## Struktura LVC prihoda u budžetima 2026 (novo izvučeno za ZG, SA, TR)",
        "",
        f"- **Zagreb** (konsolidirani plan 3.154,95 mln €): stalni porez na nekretnine `6131` **10,0 mln €** · komunalna naknada `6532` **110,0 mln €** · porez na promet nekretnina `6134` **56,5 mln €** · komunalni doprinos `6531` **38,0 mln €** · spomenička renta `6423` **3,5 mln €** · zakup imovine `6422` **24,1 mln €**.",
        f"- **Travnik** (budžet 20,43 mln € / 39,96 mln KM): stalni porez na imovinu `714110` **1,155 mln KM** (0,59 mln €) · porez na promet nepokretnosti `714130` **1,540 mln KM** (0,79 mln €) · nasljeđe `714121` **0,130 mln KM** · **građevinska renta `722435` 6,807 mln KM (3,48 mln €, 17,0% budžeta!)** · uređenje zemljišta `722433` **0,150 mln KM** · općinske komunalne takse `722321` **1,000 mln KM**.",
        f"- **Sarajevo (konsolidovano: KS + Grad Sarajevo + 9 općina, neto budžet 1.214,03 mln € / 2.374,43 mln KM, bez 58,63 mln KM intra-KS transfera):** stalni porez na imovinu `71411x` **18,97 mln KM** (9,70 mln €; od toga KS 10,37M + općine 8,60M; isključena prijavljena motorna vozila `714113`) · porez na promet nepokretnosti i nasljeđe `71412x+71413x` **47,61 mln KM** (24,34 mln €, od čega Grad Sarajevo 9,10M) · građevinska renta `722435` (tekuća 2026) **24,02 mln KM** (12,28 mln €) · uređenje zemljišta `722433` **7,21 mln KM** · dodjela/zemljište `722431/34/37` **6,13 mln KM** · komunalne takse `72232x` **3,73 mln KM** — ukupno **107,67 mln KM (55,05 mln €, 4,53% neto konsolidovanog budžeta, 21,59% zbirnih budžeta 9 općina, 130,6 €/stan)**. Dopunski van LVC zbira: zakup poslovnih prostora/zemljišta **20,57 mln KM** (Stari Grad 9,82M, Centar 6,80M), javne površine `72246x` **5,69 mln KM**, prodaja zemljišta `811111` **4,91 mln KM**. Detalji u `docs/27_SARAJEVO_KONSOLIDACIJA_KS_GRAD_9_OPCINA_LVC_2026.md`.",
        "- **Beograd / Novi Pazar** (iz `85_lvc_analiza_bg_np.py`): jedini sa potpunim GIS poligonima poreskih zona — efektivna stopa na ukupnu vrednost zemljišta **0,098%** (BG, payback 1.022 god) i **0,010%** (NP, payback 10.228 god).",
        "",
        "## Ključni zaključci",
        "",
    ]
    for i, z in enumerate(zakljucci, 1):
        md.append(f"{i}. {z}")
    md += [
        "",
        "## Fajlovi i testovi",
        "- `curated/analysis/op2_sa_2026.md` + `bid_rent_tax_zones_sa_2026.csv` (`91` + `test_91`)",
        "- `curated/analysis/op2_zg_2026.md` + `bid_rent_tax_zones_zg_2026.csv` + `_naselja.csv` (`92` + `test_92`)",
        "- `curated/analysis/op2_tr_2026.md` + `bid_rent_tax_zones_tr_2026.csv` + `_rente.csv` (`93` + `test_93`)",
        "- `curated/analysis/lvc_analiza_5_gradova.csv/.json/.md` (`94` + `test_94`)",
        "- `curated/analysis/sarajevo_konsolidacija_2026.csv/.json/.md` + `docs/27_SARAJEVO_KONSOLIDACIJA_KS_GRAD_9_OPCINA_LVC_2026.md` (`95` + `test_95`)",
        "",
    ]
    md_text = "\n".join(md)
    (ANALYSIS / "lvc_analiza_5_gradova.md").write_text(md_text, encoding="utf-8")
    (DOCS / "26_OP2_ZAGREB_TRAVNIK_I_LVC_5_GRADOVA.md").write_text(md_text, encoding="utf-8")
    print(f"[SAVED] lvc_analiza_5_gradova.csv/.json/.md + docs/26_OP2_ZAGREB_TRAVNIK_I_LVC_5_GRADOVA.md", flush=True)


if __name__ == "__main__":
    main()
