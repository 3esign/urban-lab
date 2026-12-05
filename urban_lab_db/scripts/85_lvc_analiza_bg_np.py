"""85 - K57 (svezi krug 33, 2026-12-05): analiza otvorenog pitanja 4 iz literatura/10 (teza 9,
LVC - povrat vrednosti zemljista, 01 F: UN-Habitat Leveraging Land, OECD; Srbija konverzija
2009 bez naknade, 01 E4): uporediti poreske prihode BG/NP sa procenjenom vrednoscu zemljista
u zonama.

Izvor podataka (samo lokalno, bez preuzimanja - manifest se ne dira):
  curated/tables/bg_np_property_tax_zones_gis_2026.csv  - poreske zone BG (14) i NP (7):
    povrsina (total_area_km2) i zvanicne prosecne cene po m2 (gradjevinsko/poljoprivredno/
    sumsko zemljiste; stan/kuca/poslovne) iz sluzbenih glasila 2026 (Sl. list BG 82/2025,
    Sl. list NP 14/2025)
  curated/tables/fiscal_budgets_2025_2026.csv           - budzeti 2026: property_tax_rev_local,
    total_budget_local, population_ref (Sl. list grada Beograda 6/2026; novipazar.rs budzet 2026)

Metrike (LVC okvir):
  - vrednost zemljista po zoni = povrsina_m2 x cena_eur_m2, po kategoriji i ukupno;
  - vrednost zemljista grada = suma zona (administrativna teritorija grada);
  - efektivna godisnja stopa poreza na zemljiste = property_tax_rev_eur / vrednost zemljista
    (GORNJA GRANICA: poreska osnovica obuhvata i objekte, ne samo zemljiste);
  - LVC payback = vrednost zemljista / godisnji prihod poreza (koliko godina poreza
    "hvata" punu vrednost zemljista);
  - udeo poreza na nekretnine u ukupnom budzetu (%) i per capita (EUR/stanovniku);
  - gradijent cene gradjevinskog zemljista (max/min zona) - jacina bid-rent gradijenta.

Izlaz (izvedeno, ne dira raw/):
  curated/analysis/lvc_analiza_bg_np_zone.csv  - vrednost zemljista po zonama (BG+NP)
  curated/analysis/lvc_analiza_bg_np.csv       - summary po gradu (sve LVC metrike)
  curated/analysis/lvc_analiza_bg_np.json      - kompletan rezultat + zakljucci
  curated/analysis/lvc_analiza_bg_np.md        - citljivi nalaz

Pokretanje: python 85_lvc_analiza_bg_np.py   (iz scripts/)
"""

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

from _paths import DB_DIR

CURATED = Path(str(DB_DIR)) / "curated"
TABLES = CURATED / "tables"
ANALYSIS = CURATED / "analysis"

ZONES_CSV = TABLES / "bg_np_property_tax_zones_gis_2026.csv"
FISCAL_CSV = TABLES / "fiscal_budgets_2025_2026.csv"

YEAR = 2026
# entity_level koji se uzima iz fiscal_budgets po gradu (konsolidovani gradski nivo)
CITY_LEVEL = {"beograd": "city_consolidated", "novi_pazar": "city"}

LAND_COLS = ["gradj_zem_eur_m2", "polj_zem_eur_m2", "sumsko_zem_eur_m2"]
LAND_LABEL = {
    "gradj_zem_eur_m2": "gradjevinsko",
    "polj_zem_eur_m2": "poljoprivredno",
    "sumsko_zem_eur_m2": "sumsko",
}


def fnum(v):
    if v is None or v == "":
        return None
    return float(v)


def load_zones():
    zones = []
    with open(ZONES_CSV, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            z = {
                "city_id": row["city_id"],
                "zone_name": row["zone_name"],
                "zone_rank": int(row["zone_rank"]),
                "polygon_count": int(row["polygon_count"]),
                "area_km2": float(row["total_area_km2"]),
                "pop_2022": fnum(row["pop_2022_settlements"]),
            }
            for c in ["stan_eur_m2", "kuca_eur_m2", "poslovne_eur_m2"] + LAND_COLS:
                z[c] = fnum(row[c])
            z["area_m2"] = z["area_km2"] * 1e6
            # vrednost zemljista zone po kategoriji (EUR)
            lv = {}
            for c in LAND_COLS:
                lv[c] = (z[c] * z["area_m2"]) if z[c] is not None else 0.0
            z["land_value"] = lv
            z["land_value_total_eur"] = sum(lv.values())
            zones.append(z)
    return zones


def load_fiscal():
    out = {}
    with open(FISCAL_CSV, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if int(row["year"]) != YEAR:
                continue
            cid = row["city_id"]
            if cid in CITY_LEVEL and row["entity_level"] == CITY_LEVEL[cid]:
                kurs = None
                if row["total_budget_local"] and row["total_budget_eur"]:
                    kurs = float(row["total_budget_local"]) / float(row["total_budget_eur"])
                out[cid] = {
                    "entity_name": row["entity_name"],
                    "currency": row["currency"],
                    "total_budget_local": fnum(row["total_budget_local"]),
                    "total_budget_eur": fnum(row["total_budget_eur"]),
                    "property_tax_rev_local": fnum(row["property_tax_rev_local"]),
                    "income_tax_rev_local": fnum(row["income_tax_rev_local"]),
                    "population_ref": fnum(row["population_ref"]),
                    "kurs": kurs,
                    "source_doc": row["source_doc"],
                }
    return out


def main():
    zones = load_zones()
    fiscal = load_fiscal()

    zone_rows = []
    city_summary = {}

    for city in ["beograd", "novi_pazar"]:
        cz = [z for z in zones if z["city_id"] == city]
        cz.sort(key=lambda z: z["zone_rank"])
        fs = fiscal[city]
        kurs = fs["kurs"]
        ptax_eur = fs["property_tax_rev_local"] / kurs if kurs else None

        area_km2 = sum(z["area_km2"] for z in cz)
        area_m2 = sum(z["area_m2"] for z in cz)
        lv_cat = {c: sum(z["land_value"][c] for z in cz) for c in LAND_COLS}
        lv_total = sum(lv_cat.values())

        gradj_prices = [z["gradj_zem_eur_m2"] for z in cz if z["gradj_zem_eur_m2"] is not None]
        grad_max, grad_min = max(gradj_prices), min(gradj_prices)
        zone_max = next(z for z in cz if z["gradj_zem_eur_m2"] == grad_max)
        zone_min = next(z for z in cz if z["gradj_zem_eur_m2"] == grad_min)

        eff_rate_pct = (ptax_eur / lv_total * 100.0) if (ptax_eur and lv_total) else None
        payback_years = (lv_total / ptax_eur) if ptax_eur else None
        budget_share_pct = (
            fs["property_tax_rev_local"] / fs["total_budget_local"] * 100.0
            if fs["property_tax_rev_local"] and fs["total_budget_local"]
            else None
        )
        per_capita_eur = ptax_eur / fs["population_ref"] if ptax_eur else None
        avg_land_price = lv_total / area_m2 if area_m2 else None

        for z in cz:
            share = z["land_value_total_eur"] / lv_total * 100.0 if lv_total else 0.0
            zone_rows.append({
                "city_id": city,
                "zone_name": z["zone_name"],
                "zone_rank": z["zone_rank"],
                "area_km2": round(z["area_km2"], 2),
                "area_m2": round(z["area_m2"], 0),
                "gradj_zem_eur_m2": z["gradj_zem_eur_m2"],
                "polj_zem_eur_m2": z["polj_zem_eur_m2"],
                "sumsko_zem_eur_m2": z["sumsko_zem_eur_m2"],
                "land_value_gradj_eur": round(z["land_value"]["gradj_zem_eur_m2"], 0),
                "land_value_polj_eur": round(z["land_value"]["polj_zem_eur_m2"], 0),
                "land_value_sumsko_eur": round(z["land_value"]["sumsko_zem_eur_m2"], 0),
                "land_value_total_eur": round(z["land_value_total_eur"], 0),
                "share_of_city_land_value_pct": round(share, 3),
            })

        city_summary[city] = {
            "entity_name": fs["entity_name"],
            "year": YEAR,
            "zones_count": len(cz),
            "area_km2": round(area_km2, 2),
            "land_value_gradj_eur": round(lv_cat["gradj_zem_eur_m2"], 0),
            "land_value_polj_eur": round(lv_cat["polj_zem_eur_m2"], 0),
            "land_value_sumsko_eur": round(lv_cat["sumsko_zem_eur_m2"], 0),
            "land_value_total_eur": round(lv_total, 0),
            "avg_land_price_eur_m2": round(avg_land_price, 2) if avg_land_price else None,
            "gradj_price_max_eur_m2": grad_max,
            "gradj_price_max_zone": zone_max["zone_name"],
            "gradj_price_min_eur_m2": grad_min,
            "gradj_price_min_zone": zone_min["zone_name"],
            "land_price_gradient_x": round(grad_max / grad_min, 2) if grad_min else None,
            "property_tax_rev_local": fs["property_tax_rev_local"],
            "currency": fs["currency"],
            "kurs_local_per_eur": round(kurs, 4) if kurs else None,
            "property_tax_rev_eur": round(ptax_eur, 0) if ptax_eur else None,
            "total_budget_eur": fs["total_budget_eur"],
            "budget_share_pct": round(budget_share_pct, 2) if budget_share_pct else None,
            "property_tax_per_capita_eur": round(per_capita_eur, 2) if per_capita_eur else None,
            "population_ref": fs["population_ref"],
            "effective_tax_rate_on_land_pct": round(eff_rate_pct, 4) if eff_rate_pct else None,
            "lvc_payback_years": round(payback_years, 1) if payback_years else None,
            "source_doc": fs["source_doc"],
        }

    bg, np_ = city_summary["beograd"], city_summary["novi_pazar"]
    compare = {
        "land_value_total_ratio_bg_over_np": round(
            bg["land_value_total_eur"] / np_["land_value_total_eur"], 2),
        "effective_rate_ratio_bg_over_np": round(
            bg["effective_tax_rate_on_land_pct"] / np_["effective_tax_rate_on_land_pct"], 2)
        if np_["effective_tax_rate_on_land_pct"] else None,
        "per_capita_ratio_bg_over_np": round(
            bg["property_tax_per_capita_eur"] / np_["property_tax_per_capita_eur"], 2)
        if np_["property_tax_per_capita_eur"] else None,
        "land_price_gradient_bg_x": bg["land_price_gradient_x"],
        "land_price_gradient_np_x": np_["land_price_gradient_x"],
        "budget_share_bg_pct": bg["budget_share_pct"],
        "budget_share_np_pct": np_["budget_share_pct"],
    }

    land_per_cap_bg = bg["land_value_total_eur"] / bg["population_ref"]
    land_per_cap_np = np_["land_value_total_eur"] / np_["population_ref"]
    zakljucci = [
        "BG: vrednost zemljista zona ~{:.1f} mld EUR (gradjevinsko {:.1f} mld), NP ~{:.1f} mld EUR "
        "(gradjevinsko {:.1f} mld) — BG ima ~{:.1f}x vecu bazu vrednosti zemljista po administrativnoj "
        "teritoriji, ali NP ima VECU vrednost zemljista per capita ({:.0f} EUR/stan vs {:.0f} u BG — "
        "NP ima mnogo vise ruralnog zemljista nize cene po stanovniku).".format(
            bg["land_value_total_eur"] / 1e9, bg["land_value_gradj_eur"] / 1e9,
            np_["land_value_total_eur"] / 1e9, np_["land_value_gradj_eur"] / 1e9,
            compare["land_value_total_ratio_bg_over_np"],
            land_per_cap_np, land_per_cap_bg),
        "Efektivna godisnja stopa poreza na vrednost zemljista (gornja granica — osnovica obuhvata i "
        "objekte): BG {:.3f}% (payback {:.0f} god), NP {:.3f}% (payback {:.0f} god) — BG 'hvata' "
        "~{:.1f}x veci udeo vrednosti zemljista godisnje od NP (visa efektivna stopa, iako je osnovica "
        "slicna).".format(
            bg["effective_tax_rate_on_land_pct"], bg["lvc_payback_years"],
            np_["effective_tax_rate_on_land_pct"], np_["lvc_payback_years"],
            compare["effective_rate_ratio_bg_over_np"] or 0),
        "Porez na nekretnine ucestvuje u budzetu: BG {:.1f}% vs NP {:.1f}%; per capita BG {:.0f} EUR vs "
        "NP {:.0f} EUR (~{:.1f}x vise u BG — posledica vise efektivne stope, jer je vrednost zemljista "
        "per capita u NP zapravo veca).".format(
            bg["budget_share_pct"], np_["budget_share_pct"],
            bg["property_tax_per_capita_eur"], np_["property_tax_per_capita_eur"],
            compare["per_capita_ratio_bg_over_np"] or 0),
        "Bid-rent gradijent cene gradjevinskog zemljista: BG {:.0f}x (Prva ekstra zona {:.0f} EUR/m2 vs "
        "Osma zona {:.2f} EUR/m2), NP {:.1f}x (I zona {:.0f} vs VII zona {:.0f} EUR/m2) — gradijent "
        "jaci u BG, saglasno sa tezom 1 (veci grad, visi nivo i jaci gradijent).".format(
            bg["land_price_gradient_x"], bg["gradj_price_max_eur_m2"], bg["gradj_price_min_eur_m2"],
            np_["land_price_gradient_x"], np_["gradj_price_max_eur_m2"], np_["gradj_price_min_eur_m2"]),
        "Ogranicenja: cene su zvanicne prosecne poreske osnovice (ne trzisne); povrsine zona su cele "
        "administrativne povrsine (ukljucujuci poljoprivredno/sumsko zemljiste nize cene); porez na "
        "nekretnine se placa na objektima i zemljistu, pa je efektivna stopa na samo zemljiste niza od "
        "izracunate. ZA/SA/TR nemaju digitalizovane zone (OP2 ostaje otvoren).",
    ]

    result = {
        "alat": "85_lvc_analiza_bg_np.py",
        "krug": "K57 (svezi krug 33)",
        "datum": datetime.now(timezone.utc).date().isoformat(),
        "otvoreno_pitanje": "OP4 iz literatura/10 (teza 9 — LVC/povrat vrednosti zemljista, 01 F + 01 E4)",
        "izvori": {
            "zone": "curated/tables/bg_np_property_tax_zones_gis_2026.csv (21 zona: BG 14, NP 7)",
            "budzeti": "curated/tables/fiscal_budgets_2025_2026.csv (2026, city_consolidated BG / city NP)",
            "preuzimanje": "nema — manifest nepromenjen",
        },
        "zone": zone_rows,
        "gradovi": city_summary,
        "poredjenje": compare,
        "zakljucci": zakljucci,
    }

    ANALYSIS.mkdir(parents=True, exist_ok=True)

    with open(ANALYSIS / "lvc_analiza_bg_np_zone.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(zone_rows[0].keys()))
        w.writeheader()
        w.writerows(zone_rows)

    sum_cols = ["city_id", "entity_name", "year", "zones_count", "area_km2",
                "land_value_gradj_eur", "land_value_polj_eur", "land_value_sumsko_eur",
                "land_value_total_eur", "avg_land_price_eur_m2",
                "gradj_price_max_eur_m2", "gradj_price_max_zone",
                "gradj_price_min_eur_m2", "gradj_price_min_zone", "land_price_gradient_x",
                "property_tax_rev_local", "currency", "kurs_local_per_eur", "property_tax_rev_eur",
                "total_budget_eur", "budget_share_pct", "property_tax_per_capita_eur",
                "population_ref", "effective_tax_rate_on_land_pct", "lvc_payback_years", "source_doc"]
    sum_rows = []
    for cid in ["beograd", "novi_pazar"]:
        r = {"city_id": cid}
        r.update(city_summary[cid])
        sum_rows.append(r)
    with open(ANALYSIS / "lvc_analiza_bg_np.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=sum_cols)
        w.writeheader()
        w.writerows(sum_rows)

    with open(ANALYSIS / "lvc_analiza_bg_np.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    md = []
    md.append("# LVC analiza BG/NP — K57 (svezi krug 33): povrat vrednosti zemljista (OP4, teza 9)")
    md.append("")
    md.append("Datum: {} · Sesija: c1795903849537sm4w · Izvori: `bg_np_property_tax_zones_gis_2026.csv` "
              "(zone+cene, Sl. list BG 82/2025, Sl. list NP 14/2025) + `fiscal_budgets_2025_2026.csv` "
              "(budzeti 2026). Bez preuzimanja — manifest nepromenjen.".format(result["datum"]))
    md.append("")
    md.append("## Metrike po gradu (2026)")
    md.append("")
    md.append("| metrika | Beograd | Novi Pazar |")
    md.append("|---|---|---|")
    def g(c, k):
        return city_summary[c][k]
    rows = [
        ("zona / povrsina (km2)", "{} / {:.2f}".format(g("beograd", "zones_count"), g("beograd", "area_km2")),
         "{} / {:.2f}".format(g("novi_pazar", "zones_count"), g("novi_pazar", "area_km2"))),
        ("vrednost zemljista ukupno (mld EUR)", "{:.1f}".format(g("beograd", "land_value_total_eur") / 1e9),
         "{:.1f}".format(g("novi_pazar", "land_value_total_eur") / 1e9)),
        ("— od toga gradjevinsko (mld EUR)", "{:.1f}".format(g("beograd", "land_value_gradj_eur") / 1e9),
         "{:.1f}".format(g("novi_pazar", "land_value_gradj_eur") / 1e9)),
        ("prosecna cena zemljista (EUR/m2)", "{:.2f}".format(g("beograd", "avg_land_price_eur_m2")),
         "{:.2f}".format(g("novi_pazar", "avg_land_price_eur_m2"))),
        ("gradijent cene gradj. zemljista (max/min)", "{:.1f}x ({:.0f} -> {:.2f} EUR/m2)".format(
            g("beograd", "land_price_gradient_x"), g("beograd", "gradj_price_max_eur_m2"),
            g("beograd", "gradj_price_min_eur_m2")),
         "{:.1f}x ({:.0f} -> {:.2f} EUR/m2)".format(
             g("novi_pazar", "land_price_gradient_x"), g("novi_pazar", "gradj_price_max_eur_m2"),
             g("novi_pazar", "gradj_price_min_eur_m2"))),
        ("prihod poreza na nekretnine (mln EUR)", "{:.1f}".format(g("beograd", "property_tax_rev_eur") / 1e6),
         "{:.1f}".format(g("novi_pazar", "property_tax_rev_eur") / 1e6)),
        ("udeo poreza u budzetu (%)", "{:.2f}".format(g("beograd", "budget_share_pct")),
         "{:.2f}".format(g("novi_pazar", "budget_share_pct"))),
        ("porez per capita (EUR)", "{:.2f}".format(g("beograd", "property_tax_per_capita_eur")),
         "{:.2f}".format(g("novi_pazar", "property_tax_per_capita_eur"))),
        ("efektivna stopa na vrednost zemljista (%)", "{:.3f}".format(g("beograd", "effective_tax_rate_on_land_pct")),
         "{:.3f}".format(g("novi_pazar", "effective_tax_rate_on_land_pct"))),
        ("LVC payback (godina)", "{:.1f}".format(g("beograd", "lvc_payback_years")),
         "{:.1f}".format(g("novi_pazar", "lvc_payback_years"))),
    ]
    for name, b, n in rows:
        md.append("| {} | {} | {} |".format(name, b, n))
    md.append("")
    md.append("## Zakljucci")
    md.append("")
    for i, z in enumerate(zakljucci, 1):
        md.append("{}. {}".format(i, z))
    md.append("")
    md.append("## Fajlovi")
    md.append("")
    md.append("- `lvc_analiza_bg_np_zone.csv` — vrednost zemljista po zonama (21 red)")
    md.append("- `lvc_analiza_bg_np.csv` — summary po gradu")
    md.append("- `lvc_analiza_bg_np.json` — kompletan rezultat")
    md.append("- skripta: `scripts/85_lvc_analiza_bg_np.py` (stdlib only, deterministicka)")
    md.append("")
    (ANALYSIS / "lvc_analiza_bg_np.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print(json.dumps({
        "zone_redova": len(zone_rows),
        "gradovi": {c: {"land_value_total_eur": city_summary[c]["land_value_total_eur"],
                       "effective_rate_pct": city_summary[c]["effective_tax_rate_on_land_pct"],
                       "payback_god": city_summary[c]["lvc_payback_years"],
                       "per_capita_eur": city_summary[c]["property_tax_per_capita_eur"]}
                   for c in city_summary},
        "poredjenje": compare,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
