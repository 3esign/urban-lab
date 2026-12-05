"""84 - K56 (svezi krug 32, 2026-12-05): analiza otvorenog pitanja 3 iz literatura/10 (teza 5,
Sevtsuk 2014, 01 B2): korelacija centralnosti x broj pekara za 5 gradova.

Izvor podataka (samo lokalno, bez preuzimanja - manifest se ne dira):
  curated/urban_lab_5cities_v4.sqlite, tabela osm_pois (77330 redova: city_id, category,
  dist_cbd_km, ring, lat, lon) i curated/tables/osm_5cities_centrality_v2.csv (prstenovi).

Operacionalizacija "centralnosti": u bazi ne postoji betweenness ulične mreže, pa se centralnost
meri kao udaljenost od CBD (isti pokazatelj kao ringovi u projektu). Meri se gradijent
koncentracije pekara (food_bakery) po pojasevima od 1 km oko CBD, po gradu:
  - broj pekara, udeo pekara u svim POI, udeo pekara na 1000 POI, uporedo udeo maloprodaje
    (retail_general+retail_grocery+retail_major+food_retail+food_market) i hrane
    (food_bakery+food_market+food_retail+hospitality) u istom pojasevaju;
  - Spearman i Pearson korelacija izmedju sredine pojasa (km) i udela pekara (po pojasevima,
    po prstenovima iz centrality_v2, i skupno 25 prstenova 5 gradova);
  - koncentracija u CBD: udeo pekara grada u prstenu 0-1 km.

Izlaz (izvedeno, ne dira raw/):
  curated/analysis/centralnost_pekara_korelacija.csv   - po pojasevima, svi gradovi
  curated/analysis/centralnost_pekara_korelacija.json  - koeficijenti i zakljucci po gradu
  curated/analysis/centralnost_pekara_korelacija.md    - citljivi nalaz

Pokretanje: python 84_centralnost_pekara_korelacija.py   (iz scripts/)
"""

import csv
import json
import math
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from _paths import DB_DIR

CURATED = Path(str(DB_DIR)) / "curated"
ANALYSIS = CURATED / "analysis"
DB_PATH = CURATED / "urban_lab_5cities_v4.sqlite"
CENTRALITY_CSV = CURATED / "tables" / "osm_5cities_centrality_v2.csv"

BAKERY = "food_bakery"
RETAIL_CATS = {"retail_general", "retail_grocery", "retail_major", "food_retail", "food_market"}
FOOD_CATS = RETAIL_CATS | {BAKERY, "hospitality"}

RING_ORDER = [
    "0-1 km (CBD)",
    "1-3 km (Inner)",
    "3-6 km (Urban)",
    "6-15 km (Suburban)",
    "15+ km (Hinterland L)",
]
BAND_KM = 1.0
BAND_MAX = 15.0  # sve preko 15 km ide u poslednji pojas (Hinterland L)


def ranks(xs):
    """Rangovi sa prosecima za vezane vrednosti."""
    n = len(xs)
    order = sorted(range(n), key=lambda i: xs[i])
    r = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            r[order[k]] = avg
        i = j + 1
    return r


def pearson(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx == 0 or syy == 0:
        return None
    return sxy / math.sqrt(sxx * syy)


def spearman(xs, ys):
    return pearson(ranks(xs), ranks(ys))


def p_approx(r, n):
    """Dvostrana p-vrednost preko Fišerove z-transformacije i normalne aproksimacije."""
    if r is None or n < 4:
        return None
    r = max(-0.999999, min(0.999999, r))
    z = 0.5 * math.log((1 + r) / (1 - r)) * math.sqrt(n - 3)
    return math.erfc(abs(z) / math.sqrt(2))


def corr_block(xs, ys):
    n = len(xs)
    pr = pearson(xs, ys)
    sr = spearman(xs, ys)
    return {
        "n": n,
        "pearson_r": round(pr, 4) if pr is not None else None,
        "pearson_p": round(p_approx(pr, n), 6) if pr is not None else None,
        "spearman_rho": round(sr, 4) if sr is not None else None,
        "spearman_p": round(p_approx(sr, n), 6) if sr is not None else None,
    }


def main():
    con = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    rows = con.execute(
        "SELECT city_id, category, dist_cbd_km, ring FROM osm_pois"
    ).fetchall()
    con.close()

    cities = sorted({r[0] for r in rows})

    # Pojasevi od 1 km do 15 km, poslednji pojas "15+ km"
    def band_of(d):
        if d >= BAND_MAX:
            return int(BAND_MAX)
        return int(d // BAND_KM)

    band_rows = []  # csv redovi
    per_city = {}
    for city in cities:
        crows = [r for r in rows if r[0] == city]
        bands = {}
        for _, cat, dist, ring in crows:
            b = band_of(dist or 0.0)
            bd = bands.setdefault(b, {"poi": 0, "bakery": 0, "retail": 0, "food": 0, "sum_d": 0.0})
            bd["poi"] += 1
            bd["sum_d"] += dist or 0.0
            if cat == BAKERY:
                bd["bakery"] += 1
            if cat in RETAIL_CATS:
                bd["retail"] += 1
            if cat in FOOD_CATS:
                bd["food"] += 1
        blist = []
        for b in sorted(bands):
            bd = bands[b]
            mid = (b + 0.5) if b < BAND_MAX else BAND_MAX + 2.5
            label = f"{b}-{b + 1} km" if b < BAND_MAX else "15+ km"
            blist.append({
                "city_id": city,
                "band": label,
                "band_mid_km": round(mid, 2),
                "poi_count": bd["poi"],
                "bakery_count": bd["bakery"],
                "bakery_share_poi": round(bd["bakery"] / bd["poi"], 6) if bd["poi"] else 0.0,
                "bakery_per_1000_poi": round(1000.0 * bd["bakery"] / bd["poi"], 3) if bd["poi"] else 0.0,
                "retail_share_poi": round(bd["retail"] / bd["poi"], 6) if bd["poi"] else 0.0,
                "food_share_poi": round(bd["food"] / bd["poi"], 6) if bd["poi"] else 0.0,
                "avg_dist_km": round(bd["sum_d"] / bd["poi"], 3) if bd["poi"] else 0.0,
            })
        band_rows.extend(blist)

        tot_bakery = sum(b["bakery_count"] for b in blist)
        cbd = next((b for b in blist if b["band"] == "0-1 km"), None)
        cbd_share = (cbd["bakery_count"] / tot_bakery) if tot_bakery else None

        # Korelacije po pojasevima (samo pojasevi sa POI)
        xs = [b["band_mid_km"] for b in blist if b["poi_count"] > 0]
        ys_bak = [b["bakery_share_poi"] for b in blist if b["poi_count"] > 0]
        ys_ret = [b["retail_share_poi"] for b in blist if b["poi_count"] > 0]
        per_city[city] = {
            "total_pois": len(crows),
            "total_bakeries": tot_bakery,
            "cbd_0_1km_bakery_share": round(cbd_share, 4) if cbd_share is not None else None,
            "bands": blist,
            "corr_band_bakery_share": corr_block(xs, ys_bak),
            "corr_band_retail_share": corr_block(xs, ys_ret),
        }

    # Prstenovi iz centrality_v2 (ukrštena provera sa bazom)
    ring_rows = []
    with open(CENTRALITY_CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            ring_rows.append(r)
    per_city_ring = {}
    pooled_x, pooled_y = [], []
    for city in cities:
        rr = [r for r in ring_rows if r["city_id"] == city]
        rr.sort(key=lambda r: RING_ORDER.index(r["ring"]))
        idx = list(range(len(rr)))
        share = [float(r["bakeries"]) / float(r["total_pois"]) for r in rr]
        per_city_ring[city] = {
            "rings": [
                {"ring": r["ring"], "total_pois": int(r["total_pois"]), "bakeries": int(r["bakeries"]),
                 "bakery_share": round(s, 6)}
                for r, s in zip(rr, share)
            ],
            "corr_ring_bakery_share": corr_block([float(i) for i in idx], share),
        }
        pooled_x.extend(float(i) for i in idx)
        pooled_y.extend(share)

    pooled = corr_block(pooled_x, pooled_y)

    out_json = {
        "alat": "84_centralnost_pekara_korelacija.py",
        "krug": "K56 (svezi krug 32)",
        "datum": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "pitanje": "literatura/10 §5 stavka 3 (teza 5, Sevtsuk 2014): korelacija centralnosti x broj pekara",
        "operacionalizacija": "centralnost = udaljenost od CBD (betweenness mreze nije u bazi); pojasevi 1 km, prstenovi iz osm_5cities_centrality_v2.csv",
        "izvor": "curated/urban_lab_5cities_v4.sqlite osm_pois (77330 redova, read-only) + curated/tables/osm_5cities_centrality_v2.csv; bez preuzimanja, manifest nepromenjen",
        "gradovi": per_city,
        "prstenovi_centrality_v2": per_city_ring,
        "skupno_25_prstenova": pooled,
    }

    # Zakljucci po gradu: negativan gradijent = pekare koncentrisane u centru (saglasno tezi 5)
    zakljucci = {}
    for city in cities:
        c = per_city[city]["corr_band_bakery_share"]
        cr = per_city_ring[city]["corr_ring_bakery_share"]
        rho = c["spearman_rho"]
        zakljucci[city] = {
            "spearman_po_pojasevima": rho,
            "spearman_po_prstenima": cr["spearman_rho"],
            "cbd_0_1km_udeo_pekara": per_city[city]["cbd_0_1km_bakery_share"],
            "gradijent": ("negativan (grupisanje u centru)" if (rho is not None and rho < -0.3)
                          else "slab/bez naznacenog gradijenta" if rho is not None else "nema dovoljno pojaseva"),
        }
    out_json["zakljucci"] = zakljucci

    ANALYSIS.mkdir(parents=True, exist_ok=True)

    csv_path = ANALYSIS / "centralnost_pekara_korelacija.csv"
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(band_rows[0].keys()))
        w.writeheader()
        w.writerows(band_rows)

    json_path = ANALYSIS / "centralnost_pekara_korelacija.json"
    json_path.write_text(json.dumps(out_json, ensure_ascii=False, indent=2), encoding="utf-8")

    # MD nalaz
    lines = []
    lines.append("# Centralnost x pekare — K56 (sveži krug 32, 2026-12-05)")
    lines.append("")
    lines.append("Otvoreno pitanje 3 iz `literatura/10-sinteza-ekonomija-grada.md` §5 (teza 5, Sevtsuk 2014, 01 B2 [P]): "
                 "da li se maloprodaja (pekara kao marker) grupiše uz mrežu/centralnost, a ne samo uz gustinu.")
    lines.append("")
    lines.append("**Operacionalizacija:** u bazi nema betweenness-a ulične mreže, pa je centralnost aproksimirana "
                 "udaljenošću od CBD (isti pokazatelj kao prstenovi projekta). Izvor: `osm_pois` tabela "
                 "(`urban_lab_5cities_v4.sqlite`, 77 330 POI, read-only) + `osm_5cities_centrality_v2.csv`. "
                 "Bez preuzimanja — manifest nepromenjen.")
    lines.append("")
    lines.append("## Rezultati po gradu (Spearman rho, udeo pekara u svim POI po pojasevima/prstenovima od CBD)")
    lines.append("")
    lines.append("| grad | pekara / POI | pojasevi rho (p) | prstenovi rho (p) | udeo pekara u 0–1 km | gradijent |")
    lines.append("|---|---|---|---|---|---|")
    for city in cities:
        c = per_city[city]
        cb = c["corr_band_bakery_share"]
        cr = per_city_ring[city]["corr_ring_bakery_share"]
        z = zakljucci[city]
        fmt = lambda b: f"{b['spearman_rho']} ({b['spearman_p']})" if b["spearman_rho"] is not None else "—"
        lines.append(f"| {city} | {c['total_bakeries']} / {c['total_pois']} | {fmt(cb)} | {fmt(cr)} | "
                     f"{z['cbd_0_1km_udeo_pekara']} | {z['gradijent']} |")
    lines.append("")
    lines.append(f"**Skupno (25 prstenova, 5 gradova):** Spearman rho = {pooled['spearman_rho']} "
                 f"(p = {pooled['spearman_p']}), Pearson r = {pooled['pearson_r']} (p = {pooled['pearson_p']}), n = {pooled['n']}.")
    lines.append("")
    lines.append("## Tumačenje")
    lines.append("")
    neg = [c for c in cities if zakljucci[c]["spearman_po_pojasevima"] is not None and zakljucci[c]["spearman_po_pojasevima"] < -0.3]
    lines.append(f"- Negativan gradijent (pekara procentualno više u centru nego na periferiji): {', '.join(neg) if neg else 'nijedan grad izrazito'}.")
    lines.append("- Kod gradova sa slabim gradijentom (npr. Novi Pazar: samo 9 pekara u bazi, 0 u prstenu 0–1 km) "
                 "rezultat je osetljiv na mali broj — vidi `centralnost_pekara_korelacija.csv` po pojasevima.")
    lines.append("- Razlika u broju pekara baze i `s_scale_bakeries_markets_5cities.geojson` (npr. NP 9 vs 21): "
                 "geojson je wave2 geofabrik upit šireg obuhvata; baza `osm_pois` je kanon.")
    lines.append("- Ograničenje: bez betweenness-a mreže ovo je aproksimacija „centralnosti kao udaljenosti od CBD“; "
                 "pravi Sevtsukov efekat mreže zahteva ulični graf (naredni krug, ako se preuzme OSM putna mreža).")
    lines.append("")
    lines.append("Izlaz: `centralnost_pekara_korelacija.csv` (po pojasevima), `.json` (svi koeficijenti), ovaj `.md`. "
                 "Skripta: `scripts/84_centralnost_pekara_korelacija.py`.")
    md_path = ANALYSIS / "centralnost_pekara_korelacija.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"OK: {len(band_rows)} pojaseva, gradovi: {', '.join(cities)}")
    for city in cities:
        z = zakljucci[city]
        print(f"  {city}: pojasevi rho={z['spearman_po_pojasevima']} prstenovi rho={z['spearman_po_prstenima']} "
              f"CBD udeo={z['cbd_0_1km_udeo_pekara']} -> {z['gradijent']}")
    print(f"  skupno 25 prstenova: rho={pooled['spearman_rho']} p={pooled['spearman_p']}")
    print(f"Izlaz: {csv_path.name}, {json_path.name}, {md_path.name} u curated/analysis/")


if __name__ == "__main__":
    main()
