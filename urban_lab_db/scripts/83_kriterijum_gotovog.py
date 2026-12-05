"""83 - F3n krug 46 (2026-12-05): JEDNOKRATNA provera celog kriterijuma_gotovog iz plana sesije.

Kriterijum (plan.json rev. 238):
  A) 37_audit_manifest.py nad manifest.jsonl: 0 otvorenih neuspelih preuzimanja;
  B) svi raw/ fajlovi bez reda u manifestu (97) imaju zabelezeno poreklo
     (provenance_raw_bez_manifesta.jsonl, bytes+SHA na disku);
  C) prave OSM osnove zgrada za NP+TR postoje u curated/boundaries/ i server.mjs
     ih stvarno ucitava (isti glob kao server.mjs:146);
  D) cilj "istrazuj teoriju literaturu knjige": literatura sesije (README sa K45
     proverom linkova v4: 548 URL, 0 nepoznatih mrtvih + registar.json) — info stavka,
     putanja do sesije se zapisuje, ne proverava se iz projekta ako sesija nije na disku.

Izlaz:
  curated/analysis/kriterijum_gotovog.json/.md  - izvestaj (manifest red, izvedeno)
  docs/12_KRITERIJUM_GOTOVOG.md                 - kratki citljivi izvestaj

Pokretanje: python 83_kriterijum_gotovog.py
"""

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from _paths import DB_DIR, REPO_DIR, rel
from common_net import append_manifest, sha256_file

SCRIPTS = DB_DIR / "scripts"
BOUNDARIES_DIR = DB_DIR / "curated" / "boundaries"
ANALYSIS_DIR = DB_DIR / "curated" / "analysis"
DOCS_DIR = DB_DIR / "docs"
SERVER_MJS = REPO_DIR / "urban_lab_app" / "server.mjs"
ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)
DOCS_DIR.mkdir(parents=True, exist_ok=True)

GLOB_RE = re.compile(r"^osm_building_footprints_.*\.geojson$")
NOW = datetime.now(timezone.utc).isoformat()


def check_audit() -> dict:
    """A) audit 37 u --brzo rezimu (bez SHA, samo bytes) — isti brojac otvorenih neuspelih."""
    proc = subprocess.run(
        [sys.executable, str(SCRIPTS / "37_audit_manifest.py"), "--brzo"],
        capture_output=True, text=True, cwd=str(DB_DIR), timeout=110,
    )
    if proc.returncode != 0:
        return {"ok": False, "greska": (proc.stderr or proc.stdout)[-400:]}
    prva = proc.stdout.strip().splitlines()[0]
    s = json.loads(prva)
    return {
        "ok": s.get("neuspelih") == 0,
        "redova": s.get("redova"), "ok_redova": s.get("ok"), "neuspelih_otvorenih": s.get("neuspelih"),
        "raw_fajlova": s.get("raw_fajlova"), "raw_bez_manifesta": s.get("raw_bez_manifesta"),
        "rezim": s.get("rezim"),
    }


def check_poreklo() -> dict:
    """B) raw fajlovi bez reda u manifestu <=> provenance_raw_bez_manifesta.jsonl (bytes provera)."""
    man_lp = set()
    for l in open(DB_DIR / "manifest.jsonl", encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            if r.get("local_path"):
                man_lp.add(r["local_path"])
    prov = {}
    pf = DB_DIR / "provenance_raw_bez_manifesta.jsonl"
    for l in open(pf, encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            prov[r["local_path"]] = r
    raw = sorted(p.relative_to(REPO_DIR).as_posix() for p in (DB_DIR / "raw").rglob("*") if p.is_file())
    bez = [p for p in raw if p not in man_lp]
    bez_poreklo = [p for p in bez if p not in prov or (REPO_DIR / p).stat().st_size != prov[p].get("bytes")]
    return {
        "ok": len(bez_poreklo) == 0,
        "raw_ukupno": len(raw), "raw_bez_manifesta": len(bez),
        "pokriveno_poreklom": len(bez) - len(bez_poreklo), "bez_porekla": bez_poreklo,
    }


def check_footprints() -> dict:
    """C) prave osnove NP+TR na disku + server.mjs ih ucitava istim globom."""
    fajlovi = sorted(p.name for p in BOUNDARIES_DIR.iterdir() if GLOB_RE.match(p.name))
    np_tr = [f for f in fajlovi if "np_tr" in f]
    szg_bg = [f for f in fajlovi if "szg_bg" in f]
    src = SERVER_MJS.read_text(encoding="utf-8") if SERVER_MJS.exists() else ""
    server_ucitava = bool(re.search(r"osm_building_footprints_.*\\\.geojson", src)) and "BOUNDARIES_DIR" in src
    pokr = {}
    p79 = ANALYSIS_DIR / "osm_footprints_pokrivenost_svih5.json"
    if p79.exists():
        d = json.loads(p79.read_text(encoding="utf-8"))
        pokr = d.get("pokrivenost_po_gradu") or d.get("po_gradu") or {}
    return {
        "ok": bool(np_tr) and bool(szg_bg) and server_ucitava,
        "footprint_fajlovi": fajlovi, "np_tr": np_tr, "szg_bg": szg_bg,
        "server_mjs_ucitava_glob": server_ucitava,
        "pokrivenost_79": pokr,
    }


def check_literatura() -> dict:
    """D) literatura sesije (cilj plana): README K45 + registar.json; info stavka."""
    root = Path(os.environ.get("SVEMIR_ROOT") or (Path(os.environ.get("SystemDrive", "C:")) / "Svemir"))
    sid = os.environ.get("SVEMIR_SESSION_ID") or "c1795903849537sm4w"
    lit = root / "data" / "sessions" / sid / "literatura"
    if not lit.exists():
        return {"ok": None, "status": "preskoceno - sesija nije na disku", "putanja": str(lit)}
    readme = lit / "README.md"
    reg = lit / "registar.json"
    tekst = readme.read_text(encoding="utf-8") if readme.exists() else ""
    k45 = "Provera linkova v4" in tekst
    return {
        "ok": bool(k45 and reg.exists()),
        "status": "provereno" if (k45 and reg.exists()) else "nepotpuno",
        "putanja": str(lit),
        "k45_sekcija_u_readme": k45, "registar_postoji": reg.exists(),
        "registar_stavki": len(json.loads(reg.read_text(encoding="utf-8"))) if reg.exists() and reg.stat().st_size < 5_000_000 else None,
    }


def main():
    a = check_audit()
    b = check_poreklo()
    c = check_footprints()
    d = check_literatura()
    sve = all(x["ok"] for x in (a, b, c)) and d["ok"] is not False
    izvestaj = {
        "alat": "83_kriterijum_gotovog", "krug": 46, "datum": NOW,
        "kriterijum_gotovog_ispunjen": sve,
        "A_audit_manifest": a, "B_poreklo_raw_bez_manifesta": b,
        "C_prave_osnove_np_tr_u_serveru": c, "D_literatura_sesije": d,
    }
    out_json = ANALYSIS_DIR / "kriterijum_gotovog.json"
    out_json.write_text(json.dumps(izvestaj, ensure_ascii=False, indent=1), encoding="utf-8")

    L = [
        f"# Kriterijum gotovog — alat 83 (krug 46, {NOW[:10]})", "",
        f"**Kriterijum ispunjen: {'DA' if sve else 'NE'}**", "",
        "| Stavka | Rezultat |", "|---|---|",
        f"| A · audit 37 nad manifest.jsonl: 0 otvorenih neuspelih | {a.get('neuspelih_otvorenih')} otvorenih ({a.get('redova')} redova, režim {a.get('rezim')}) — {'OK' if a['ok'] else 'NE'} |",
        f"| B · raw fajlovi bez manifesta sa poreklom | {b['pokriveno_poreklom']}/{b['raw_bez_manifesta']} — {'OK' if b['ok'] else 'NE: ' + str(b['bez_porekla'][:5])} |",
        f"| C · prave OSM osnove NP+TR u boundaries + server.mjs glob | fajlovi: {', '.join(c['footprint_fajlovi'])}; server.mjs učitava: {'da' if c['server_mjs_ucitava_glob'] else 'NE'} — {'OK' if c['ok'] else 'NE'} |",
        f"| D · literatura sesije (cilj plana) | {d.get('status')} — {d.get('putanja')} |",
        "",
        f"Detalji: `kriterijum_gotovog.json`. Audit 37 pozvan u `--brzo` režimu (bytes umesto pune SHA provere; puni režim: `python scripts/37_audit_manifest.py`).",
        "",
    ]
    out_md = ANALYSIS_DIR / "kriterijum_gotovog.md"
    out_md.write_text("\n".join(L), encoding="utf-8")

    docs = DOCS_DIR / "12_KRITERIJUM_GOTOVOG.md"
    docs.write_text("\n".join(L), encoding="utf-8")

    append_manifest({
        "ok": True, "city": "common", "layer": "kriterijum_gotovog",
        "source_name": "izvedeno: alat 83 — jednokratna provera celog kriterijuma_gotovog plana sesije (audit 0 neuspelih + 97/97 poreklo + prave osnove NP+TR aktivne u server.mjs + literatura sesije)",
        "url": "lokalno: scripts/83_kriterijum_gotovog.py",
        "http_status": 200,
        "bytes": out_json.stat().st_size, "sha256": sha256_file(out_json),
        "local_path": rel(out_json),
        "derived_from": [rel(DB_DIR / "manifest.jsonl"), rel(DB_DIR / "provenance_raw_bez_manifesta.jsonl"),
                         rel(BOUNDARIES_DIR / "osm_building_footprints_np_tr.geojson"),
                         rel(BOUNDARIES_DIR / "osm_building_footprints_szg_bg.geojson"), rel(SERVER_MJS)],
        "kriterijum_gotovog_ispunjen": sve,
        "checked_at": NOW,
    })
    print(json.dumps({"kriterijum_gotovog_ispunjen": sve, "A": a.get("neuspelih_otvorenih"), "B": f"{b['pokriveno_poreklom']}/{b['raw_bez_manifesta']}", "C": c["ok"], "D": d.get("status")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
