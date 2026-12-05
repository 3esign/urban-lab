"""86 - K58 (svezi krug 34, 2026-12-05): analiza otvorenog pitanja 5 iz literatura/10 (teza 10,
javne nabavke kao signal ekonomije grada): uporediti strukturu nabavki ostalih gradova
(TED/EJN, vec u bazi v4.2) sa strukturom Novog Pazara (UJN oglasi 2018-2020).

Izvor podataka (samo lokalno, bez preuzimanja - manifest se ne dira):
  curated/urban_lab_5cities_v4.sqlite, tabela domain_signals_procurement (1850 redova):
    beograd 200 (TED 2020-01..2021-09, vrednosti 0/bez - samo CPV/postupak),
    zagreb  300 (TED 2023-12..2025-01, 469,0 mln EUR, 202 pobednika),
    sarajevo 1050 (EJN BiH + TED, 2020-01..2026-11, 15,9 mln EUR, 850 sa brojem ponudilaca),
    travnik 300 (EJN BiH, 2026-10..2026-11, 2,6 mln EUR, 300 sa brojem ponudilaca)
  curated/analysis/novi_pazar_oglasi_nabavki_2018_2020.json (data.gov.rs skup 58ac73db,
    licenca sodl): 854 NP oglasa 2018-2020 (368/282/204), po_vrsti_predmeta
    dobara 504 / usluge 204 / radovi 146; vrednosti NEMA u skupu oglasa.

CPV konvencija (dokumentuje se u izlazu): radovi = divizija 45; dobara = divizije 01-44 i 48
(softverski paketi); usluge = 46, 47, 49-98. NP vec ima svoju klasifikaciju vrste predmeta.

Metrike po gradu:
  - struktura po kategoriji (broj i vrednost EUR, udeo u % unutar grada);
  - single-bidder udeo (gde bidders_count postoji);
  - udeo otvorenih postupaka (open/OpenProcedure) u svim postupcima;
  - koncentracija pobednika CR3 i HHI po vrednosti (gde postoje vrednosti i pobednici - samo zagreb).

Izlaz (izvedeno, ne dira raw/):
  curated/analysis/ted_vs_np_nabavke_struktura.csv  - grad x kategorija (broj, EUR, udeli)
  curated/analysis/ted_vs_np_nabavke_struktura.json - kompletan rezultat + zakljucci
  curated/analysis/ted_vs_np_nabavke_struktura.md   - citljivi nalaz

Pokretanje: python 86_ted_vs_np_nabavke_struktura.py   (iz scripts/)
"""

import csv
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from _paths import DB_DIR

CURATED = Path(str(DB_DIR)) / "curated"
ANALYSIS = CURATED / "analysis"
DB_V4 = CURATED / "urban_lab_5cities_v4.sqlite"
NP_OGLASI = ANALYSIS / "novi_pazar_oglasi_nabavki_2018_2020.json"

OUT_CSV = ANALYSIS / "ted_vs_np_nabavke_struktura.csv"
OUT_JSON = ANALYSIS / "ted_vs_np_nabavke_struktura.json"
OUT_MD = ANALYSIS / "ted_vs_np_nabavke_struktura.md"

CITY_LABEL = {
    "beograd": "Beograd (SRB, TED)",
    "zagreb": "Zagreb (HRV, TED)",
    "sarajevo": "Sarajevo (BIH, EJN+TED)",
    "travnik": "Travnik (BIH, EJN)",
    "novi_pazar": "Novi Pazar (SRB, UJN oglasi 2018-2020)",
}

OPEN_TYPES = {"open", "openprocedure"}


def cpv_kategorija(div):
    """CPV -> dobara/usluge/radovi. Numericka divizija (prve 2 cifre): 45=radovi,
    01-44 i 48=dobara, 46/47/49-98=usluge. EJN BiH umesto cifre cuva tekstualni naziv
    CPV grupe (npr. 'Kupovina', 'Ostale usluge', 'Izgradnja cijele gradevine...') —
    mapira se po kljucnim recima."""
    if not div:
        return "nepoznato"
    s = str(div).strip()
    try:
        d = int(s[:2])
    except ValueError:
        t = s.lower()
        if "uslug" in t:
            return "usluge"
        if ("kupovin" in t or "leasing" in t or "zakup" in t):
            return "dobara"
        if ("građevin" in t or "gradjev" in t or "izgradnj" in t or "gradilišt" in t
                or "gradilist" in t or "radov" in t):
            return "radovi"
        return "nepoznato"
    if d == 45:
        return "radovi"
    if d <= 44 or d == 48:
        return "dobara"
    return "usluge"


def load_db_cities():
    db = sqlite3.connect(str(DB_V4))
    db.row_factory = sqlite3.Row
    c = db.cursor()
    c2 = db.cursor()
    cities = {}
    for row in c.execute(
        "SELECT city_id, country_iso3, COUNT(*) n, MIN(award_date) dmin, MAX(award_date) dmax, "
        "SUM(contract_value_eur) vsum, AVG(contract_value_eur) vavg, "
        "SUM(CASE WHEN bidders_count IS NOT NULL THEN 1 ELSE 0 END) n_bid, "
        "SUM(COALESCE(single_bidder_flag,0)) n_single, AVG(bidders_count) avg_bid, "
        "SUM(CASE WHEN lower(procedure_type) IN ('open','openprocedure') THEN 1 ELSE 0 END) n_open "
        "FROM domain_signals_procurement GROUP BY city_id, country_iso3"
    ):
        cid = row["city_id"]
        cats = {}
        for cr in c2.execute(
            "SELECT cpv_division, COUNT(*) n, SUM(contract_value_eur) v "
            "FROM domain_signals_procurement WHERE city_id=? GROUP BY cpv_division",
            (cid,),
        ):
            k = cpv_kategorija(cr["cpv_division"])
            a = cats.setdefault(k, {"n": 0, "v": 0.0})
            a["n"] += cr["n"]
            a["v"] += cr["v"] or 0.0
        procs = {}
        for pr in c2.execute(
            "SELECT procedure_type, COUNT(*) n FROM domain_signals_procurement "
            "WHERE city_id=? GROUP BY procedure_type ORDER BY n DESC",
            (cid,),
        ):
            procs[pr["procedure_type"] or "?"] = pr["n"]
        # koncentracija pobednika po vrednosti (samo gde postoje vrednosti i pobednici)
        cr3 = hhi = None
        winners = c2.execute(
            "SELECT winner_entity_id, SUM(contract_value_eur) v FROM domain_signals_procurement "
            "WHERE city_id=? AND winner_entity_id IS NOT NULL AND contract_value_eur>0 "
            "GROUP BY winner_entity_id ORDER BY v DESC",
            (cid,),
        ).fetchall()
        if winners and sum(w["v"] for w in winners) > 0:
            tot = sum(w["v"] for w in winners)
            top3 = sum(w["v"] for w in winners[:3])
            cr3 = round(top3 / tot, 4)
            hhi = round(sum((w["v"] / tot) ** 2 for w in winners), 4)
        cities[cid] = {
            "country_iso3": row["country_iso3"],
            "n": row["n"],
            "period": f"{row['dmin']} .. {row['dmax']}",
            "value_eur_total": round(row["vsum"] or 0.0, 2),
            "value_eur_avg": round(row["vavg"] or 0.0, 2),
            "kategorije": cats,
            "n_sa_brojem_ponudilaca": row["n_bid"],
            "single_bidder_n": row["n_single"],
            "single_bidder_udeo": round(row["n_single"] / row["n_bid"], 4) if row["n_bid"] else None,
            "avg_bidders": round(row["avg_bid"], 3) if row["avg_bid"] is not None else None,
            "open_udeo": round(row["n_open"] / row["n"], 4),
            "postupci": procs,
            "winner_cr3_value": cr3,
            "winner_hhi_value": hhi,
        }
    db.close()
    return cities


def load_np():
    raw = NP_OGLASI.read_bytes().decode("utf-8-sig")
    d = json.loads(raw)
    vrste = {k: v for k, v in d.get("po_vrsti_predmeta", [])}  # cirilica: добра/услуге/радови
    kat = {
        "dobara": vrste.get("добра", 0),
        "usluge": vrste.get("услуге", 0),
        "radovi": vrste.get("радови", 0),
    }
    n = d.get("np_oglasa_ukupno") or sum(kat.values())
    postupci = {k: v for k, v in d.get("po_vrsti_postupka_id", [])}
    dominant = max(postupci.items(), key=lambda kv: kv[1]) if postupci else (None, 0)
    return {
        "n": n,
        "period": "2018-01-01 .. 2020-12-31 (oglasi; vrednosti nisu u skupu)",
        "godine": {g: v.get("np_oglasa") for g, v in (d.get("godine") or {}).items()},
        "kategorije": {k: {"n": v, "v": None} for k, v in kat.items()},
        "postupci_vrsta_id": postupci,
        "dominantna_vrsta_postupka": {"id": dominant[0], "n": dominant[1],
                                      "udeo": round(dominant[1] / n, 4) if n else None},
        "napomena": "UJN oglasi (ne ugovori) - nema vrednosti; klasifikacija po vrsti predmeta iz samog skupa",
    }


def main():
    db_cities = load_db_cities()
    np = load_np()

    # CSV: grad x kategorija
    csv_rows = []
    all_cities = {**{k: v for k, v in db_cities.items()}, "novi_pazar": np}
    for cid, g in all_cities.items():
        n = g["n"]
        vtot = g.get("value_eur_total")
        for k in ("dobara", "usluge", "radovi", "nepoznato"):
            a = g["kategorije"].get(k)
            if not a:
                continue
            csv_rows.append({
                "city_id": cid,
                "grad": CITY_LABEL[cid],
                "kategorija": k,
                "broj": a["n"],
                "broj_udeo_pct": round(100.0 * a["n"] / n, 2) if n else None,
                "vrednost_eur": round(a["v"], 2) if a["v"] is not None else None,
                "vrednost_udeo_pct": round(100.0 * a["v"] / vtot, 2) if (a["v"] is not None and vtot) else None,
            })
    with open(OUT_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)

    # poredjenje NP vs gradova po strukturi (broj)
    np_kat = {k: v["n"] for k, v in np["kategorije"].items()}
    np_share = {k: round(v / np["n"], 4) for k, v in np_kat.items()}
    usporedba = []
    for cid, g in db_cities.items():
        row = {"city_id": cid, "np_share": np_share}
        for k in ("dobara", "usluge", "radovi"):
            a = g["kategorije"].get(k, {"n": 0, "v": 0.0})
            row[f"{k}_broj"] = a["n"]
            row[f"{k}_udeo_broj"] = round(a["n"] / g["n"], 4)
            row[f"{k}_udeo_vrednost"] = round(a["v"] / g["value_eur_total"], 4) if g["value_eur_total"] else None
        usporedba.append(row)

    zakljucci = []
    np_d = np_share.get("dobara"); np_u = np_share.get("usluge"); np_r = np_share.get("radovi")
    zakljucci.append(
        "NP (UJN oglasi 2018-2020, 854): dobara {:.1f}% / usluge {:.1f}% / radovi {:.1f}% po broju; "
        "dominantna vrsta postupka id={} ({:.1f}%). Vrednosti nisu u skupu oglasa.".format(
            100 * np_d, 100 * np_u, 100 * np_r, np["dominantna_vrsta_postupka"]["id"],
            100 * (np["dominantna_vrsta_postupka"]["udeo"] or 0)))
    for cid in ("zagreb", "sarajevo", "travnik", "beograd"):
        g = db_cities[cid]
        kat = g["kategorije"]
        sh = {k: round(100.0 * kat.get(k, {"n": 0})["n"] / g["n"], 1) for k in ("dobara", "usluge", "radovi")}
        vs = {k: round(100.0 * kat.get(k, {"v": 0})["v"] / g["value_eur_total"], 1)
              for k in ("dobara", "usluge", "radovi")} if g["value_eur_total"] else None
        extra = []
        if g["single_bidder_udeo"] is not None:
            extra.append("single-bidder {:.1f}% (od {} sa podatkom)".format(
                100 * g["single_bidder_udeo"], g["n_sa_brojem_ponudilaca"]))
        if g["winner_cr3_value"] is not None:
            extra.append("CR3 pobednika po vrednosti {:.1f}%, HHI {:.3f}".format(
                100 * g["winner_cr3_value"], g["winner_hhi_value"]))
        nep = kat.get("nepoznato", {"n": 0})["n"]
        nep_txt = "; nepoznato {:.1f}%".format(100.0 * nep / g["n"]) if nep else ""
        zakljucci.append(
            "{} ({}, {} ugovora): po broju dobara/usluge/radovi {}/{}/{}%{}; {}; otvoreni postupci "
            "{:.1f}%{}".format(
                CITY_LABEL[cid], g["period"], g["n"],
                sh["dobara"], sh["usluge"], sh["radovi"], nep_txt,
                ("po vrednosti {}/{}/{}%".format(vs["dobara"], vs["usluge"], vs["radovi"])
                 if vs else "vrednosti nedostaju (0)"),
                100 * g["open_udeo"],
                ("; " + "; ".join(extra)) if extra else ""))
    zakljucci.append(
        "Ogranicenja: periodi se ne poklapaju (NP oglasi 2018-2020 bez vrednosti; BG TED 2020-2021 "
        "bez vrednosti; ZG TED 2023-2025 sa vrednostima; BiH EJN 2020-2026 SA / 2026 TR); CPV "
        "konvencija 45=radovi, 01-44+48=dobara, ostalo=usluge; NP ima sopstvenu klasifikaciju iz skupa. "
        "Uporedivo po strukturi (udeli kategorija i postupaka), ne po apsolutnim vrednostima.")

    result = {
        "alat": "86_ted_vs_np_nabavke_struktura.py",
        "krug": "K58 (svezi krug 34)",
        "datum": datetime.now(timezone.utc).date().isoformat(),
        "otvoreno_pitanje": "OP5 iz literatura/10 (teza 10 - javne nabavke kao signal ekonomije grada): "
                            "TED/EJN ostalih gradova (v4.2) vs NP struktura",
        "cpv_konvencija": "radovi=45; dobara=01-44 i 48; usluge=46,47,49-98",
        "izvori": {
            "baza": "curated/urban_lab_5cities_v4.sqlite:domain_signals_procurement (1850 redova; "
                    "BG 200 TED, ZG 300 TED, SA 1050 EJN+TED, TR 300 EJN)",
            "np_oglasi": "curated/analysis/novi_pazar_oglasi_nabavki_2018_2020.json (data.gov.rs 58ac73db, "
                         "sodl; 854 oglasa 2018-2020, bez vrednosti)",
            "preuzimanje": "nema — manifest nepromenjen",
        },
        "gradovi_db": db_cities,
        "novi_pazar": np,
        "usporedba_strukture": usporedba,
        "zakljucci": zakljucci,
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")

    L = []
    L.append("# TED/EJN vs NP — struktura javnih nabavki (K58, OP5 iz fajla 10, teza 10)")
    L.append("")
    L.append("Datum: {} · Alat: `scripts/86_ted_vs_np_nabavke_struktura.py` · Bez preuzimanja "
             "(manifest nepromenjen).".format(result["datum"]))
    L.append("")
    L.append("Izvori: `curated/urban_lab_5cities_v4.sqlite:domain_signals_procurement` (BG/ZG TED, "
             "SA/TR EJN BiH) i `curated/analysis/novi_pazar_oglasi_nabavki_2018_2020.json` "
             "(UJN, data.gov.rs, sodl). CPV: 45=radovi, 01-44+48=dobara, ostalo=usluge.")
    L.append("")
    L.append("## Struktura po gradu (broj / vrednost)")
    L.append("")
    L.append("| grad | period | ugovora | EUR ukupno | dobara %br/%vr | usluge %br/%vr | radovi %br/%vr | "
             "single-bidder | otvoreni % | CR3/HHI |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for cid in ("beograd", "zagreb", "sarajevo", "travnik"):
        g = db_cities[cid]
        kat = g["kategorije"]
        def cell(k):
            a = kat.get(k, {"n": 0, "v": 0.0})
            br = round(100.0 * a["n"] / g["n"], 1)
            if g["value_eur_total"]:
                vr = round(100.0 * a["v"] / g["value_eur_total"], 1)
                return "{}/{}".format(br, vr)
            return "{}/—".format(br)
        sb = "{:.1f}%".format(100 * g["single_bidder_udeo"]) if g["single_bidder_udeo"] is not None else "nema podatka"
        cr3 = "{:.1f}% / {:.3f}".format(100 * g["winner_cr3_value"], g["winner_hhi_value"]) \
            if g["winner_cr3_value"] is not None else "nema (bez vrednosti/pobednika)"
        L.append("| {} | {} | {} | {:.2f} | {} | {} | {} | {} | {:.1f}% | {} |".format(
            CITY_LABEL[cid], g["period"], g["n"], g["value_eur_total"],
            cell("dobara"), cell("usluge"), cell("radovi"), sb, 100 * g["open_udeo"], cr3))
    npk = np["kategorije"]
    L.append("| {} | {} | {} | nema (oglasi) | {}/— | {}/— | {}/— | nema | dominantna id={} {:.1f}% | nema |".format(
        CITY_LABEL["novi_pazar"], "2018-2020", np["n"],
        round(100 * npk["dobara"]["n"] / np["n"], 1), round(100 * npk["usluge"]["n"] / np["n"], 1),
        round(100 * npk["radovi"]["n"] / np["n"], 1),
        np["dominantna_vrsta_postupka"]["id"], 100 * (np["dominantna_vrsta_postupka"]["udeo"] or 0)))
    L.append("")
    L.append("## Zaključci")
    L.append("")
    for z in zakljucci:
        L.append("- " + z)
    L.append("")
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")

    print(json.dumps({
        "ok": True, "csv_redova": len(csv_rows),
        "gradovi": {cid: {"n": g["n"], "value_eur_total": g["value_eur_total"],
                          "single_bidder_udeo": g["single_bidder_udeo"],
                          "cr3": g["winner_cr3_value"]} for cid, g in db_cities.items()},
        "np": {"n": np["n"], "share": np_share},
        "izlaz": [str(OUT_CSV), str(OUT_JSON), str(OUT_MD)],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
