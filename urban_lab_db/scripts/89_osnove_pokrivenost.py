"""89 — izvestaj pokrivenosti PRAVIH OSM osnova zgrada (3D sloj) za svih 5 gradova.

Ista logika kao urban_lab_app/server.mjs:146-153 — ucitavaju se SVI
curated/boundaries/osm_building_footprints_*.geojson (glob, first-wins), kljucevi
`building_uid` + `alias_uids` idu u mapu; zgrada sa pogodnim uid-om se crta kao pravi
poligon umesto bbox kvadra. Ovaj alat broji nad xs_buildings_3d (v4 sqlite, read-only)
koliko redova po gradu ima pravu osnovu, a koliko ostaje kvadar, plus koliko ima
visinu (height_m) za 3D ekstruziju.

Bez mreze i bez preuzimanja; baza se cita read-only; manifest se ne dira.

Izlaz:
  curated/analysis/osnove_pokrivenost.json / .md

Pokretanje: python 89_osnove_pokrivenost.py
"""
import json
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from _paths import DB_DIR

BOUNDARIES_DIR = DB_DIR / "curated" / "boundaries"
ANALYSIS_DIR = DB_DIR / "curated" / "analysis"
DB_SQLITE = DB_DIR / "curated" / "urban_lab_5cities_v4.sqlite"
GLOB_RE = re.compile(r"^osm_building_footprints_.*\.geojson$")

GRADOVI = ["beograd", "zagreb", "sarajevo", "novi_pazar", "travnik"]


def main():
    # 1) footprint mapa — isto kao server.mjs (glob, first-wins, building_uid + alias_uids)
    files = sorted(p for p in BOUNDARIES_DIR.iterdir() if GLOB_RE.match(p.name))
    footprint_by_uid = {}
    fajlovi = {}
    for fp in files:
        data = json.loads(fp.read_text(encoding="utf-8"))
        n_feat = len(data.get("features", []))
        n_alias = 0
        for f in data.get("features", []):
            p = f.get("properties") or {}
            uid = p.get("building_uid")
            if uid and uid not in footprint_by_uid:
                footprint_by_uid[uid] = fp.name
            for a in p.get("alias_uids") or []:
                n_alias += 1
                if a not in footprint_by_uid:
                    footprint_by_uid[a] = fp.name
        fajlovi[fp.name] = {"features": n_feat, "alias_uidova": n_alias, "bytes": fp.stat().st_size}

    # 2) xs_buildings_3d read-only
    con = sqlite3.connect(f"file:{DB_SQLITE}?mode=ro", uri=True)
    cur = con.cursor()
    po_gradu = {}
    for grad in GRADOVI:
        red = cur.execute(
            "SELECT building_uid, height_m FROM xs_buildings_3d WHERE city_id = ?", (grad,)
        ).fetchall()
        sa_osnovom = 0
        izvori = {}
        sa_visinom = 0
        bez_primeri = []
        for uid, h in red:
            if uid in footprint_by_uid:
                sa_osnovom += 1
                izvori[footprint_by_uid[uid]] = izvori.get(footprint_by_uid[uid], 0) + 1
            else:
                if len(bez_primeri) < 3:
                    bez_primeri.append(uid)
            if h:
                sa_visinom += 1
        ukupno = len(red)
        po_gradu[grad] = {
            "xs_buildings_3d_redova": ukupno,
            "sa_pravom_osnovom": sa_osnovom,
            "bez_osnove_kvadar": ukupno - sa_osnovom,
            "pokrivenost_pct": round(100.0 * sa_osnovom / ukupno, 1) if ukupno else None,
            "sa_visinom_height_m": sa_visinom,
            "izvor_fajlovi": izvori,
            "bez_osnove_primeri": bez_primeri,
        }
    con.close()

    ukupno_red = sum(v["xs_buildings_3d_redova"] for v in po_gradu.values())
    ukupno_sa = sum(v["sa_pravom_osnovom"] for v in po_gradu.values())
    izvestaj = {
        "alat": "89_osnove_pokrivenost.py",
        "pokrenuto": datetime.now(timezone.utc).isoformat(),
        "namena": "pokrivenost pravih OSM osnova zgrada (3D sloj buildings3d) po gradu; zgrada bez osnove ostaje bbox kvadar",
        "logika": "ista kao urban_lab_app/server.mjs:146-153 (glob osm_building_footprints_*.geojson, first-wins, building_uid + alias_uids)",
        "baza": "urban_lab_5cities_v4.sqlite (read-only), tabela xs_buildings_3d",
        "footprint_fajlovi": fajlovi,
        "osnova_u_mapi_ukupno": len(footprint_by_uid),
        "po_gradu": po_gradu,
        "ukupno": {
            "xs_buildings_3d_redova": ukupno_red,
            "sa_pravom_osnovom": ukupno_sa,
            "bez_osnove_kvadar": ukupno_red - ukupno_sa,
            "pokrivenost_pct": round(100.0 * ukupno_sa / ukupno_red, 1) if ukupno_red else None,
        },
    }
    ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)
    jp = ANALYSIS_DIR / "osnove_pokrivenost.json"
    jp.write_text(json.dumps(izvestaj, ensure_ascii=False, indent=1), encoding="utf-8")
    md = ANALYSIS_DIR / "osnove_pokrivenost.md"
    with open(md, "w", encoding="utf-8") as f:
        u = izvestaj["ukupno"]
        f.write(f"# Osnove zgrada — pokrivenost za 5 gradova ({izvestaj['pokrenuto'][:10]})\n\n")
        f.write(f"Logika ista kao `server.mjs` (glob `osm_building_footprints_*.geojson`, "
                f"`building_uid` + `alias_uids`, first-wins). Baza v4 read-only. "
                f"Ukupno: **{u['sa_pravom_osnovom']}/{u['xs_buildings_3d_redova']}** zgrada ima pravu osnovu "
                f"(**{u['pokrivenost_pct']}%**), {u['bez_osnove_kvadar']} ostaje kvadar.\n\n")
        f.write("| grad | zgrada (xs_buildings_3d) | sa pravom osnovom | kvadar | pokrivenost | sa visinom | izvor |\n")
        f.write("|---|---|---|---|---|---|---|\n")
        for g in GRADOVI:
            v = po_gradu[g]
            f.write(f"| {g} | {v['xs_buildings_3d_redova']} | {v['sa_pravom_osnovom']} | {v['bez_osnove_kvadar']} "
                    f"| {v['pokrivenost_pct']}% | {v['sa_visinom_height_m']} | {', '.join(v['izvor_fajlovi']) or '-'} |\n")
        f.write("\nFootprint fajlovi: " + "; ".join(f"`{k}` ({v['features']} poligona, {v['alias_uidova']} aliasa)"
                                                   for k, v in fajlovi.items()) + "\n")
    print(json.dumps({"ukupno": izvestaj["ukupno"],
                      "po_gradu": {g: {"pokrivenost_pct": v["pokrivenost_pct"],
                                       "sa_pravom_osnovom": v["sa_pravom_osnovom"],
                                       "redova": v["xs_buildings_3d_redova"]} for g, v in po_gradu.items()}},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
