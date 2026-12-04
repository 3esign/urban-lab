"""Urban Lab — spaja replay isečke (curated/raw/replay_slices/*.json, van gita) u jedan
pun izveštaj replay_manifest.json/.md (isti šema kao 73_replay_manifest.py).

Puni replay 452 cilja traje dugo, pa se 73_replay_manifest.py pušta po isečcima
(--city/--layer/--skip-layer, svaki sa svojim --report); ovaj alat ih spaja po
local_path (poslednji zapis pobedjuje) i pravi rezime: ukupno, ok (sha+bytes),
razlikuje_se (dinamički izvori), greska (po tipu greške), tabela po gradu.

Pokretanje:
  python 74_replay_merge.py
"""
import collections
import json
from datetime import datetime, timezone
from pathlib import Path

from _paths import DB_DIR

# Sirovi replay isečci žive van gita (pravilo mase); .md rezimi ostaju u analysis/
SLICES_RAW = DB_DIR / "curated" / "raw" / "replay_slices"
SLICES_OLD = DB_DIR / "curated" / "analysis" / "replay_slices"
SLICES = SLICES_RAW if SLICES_RAW.exists() else SLICES_OLD
OUT_JSON = DB_DIR / "curated" / "analysis" / "replay_manifest.json"
MANIFEST = DB_DIR / "manifest.jsonl"


def broj_ciljeva():
    poslednji = {}
    tokovi = 0
    for l in open(MANIFEST, encoding="utf-8"):
        l = l.strip()
        if not l:
            continue
        r = json.loads(l)
        if not r.get("ok"):
            continue
        if not r.get("local_path"):
            tokovi += 1
        else:
            poslednji[r["local_path"]] = r
    return len(poslednji), tokovi


def main():
    ukupno, tokovi = broj_ciljeva()
    rezultati = {}
    isecci = []
    for s in sorted(SLICES.glob("*.json")):
        d = json.loads(s.read_text(encoding="utf-8"))
        n = 0
        for r in d.get("rezultati", []):
            rezultati[r["local_path"]] = r
            n += 1
        isecci.append({"isecak": s.name, "provereno": n,
                       "ok": d.get("ok_sha_i_bytes"), "greska": d.get("greska")})
    rez = sorted(rezultati.values(), key=lambda x: x["local_path"])
    if len(rez) != ukupno:
        print(f"UPOZORENJE: spojeno {len(rez)} jedinstvenih putanja, manifest ima {ukupno}")

    def cnt(statusi):
        return sum(1 for x in rez if x["status"] in statusi)

    ok = cnt(("ok", "ok_lokalno", "ok_file"))
    razlikuje = cnt(("razlikuje_se",))
    greska = cnt(("greska",))
    po_greski = collections.Counter()
    for x in rez:
        if x["status"] == "greska":
            e = (x.get("error") or "?").split(":")[0]
            po_greski[e] += 1
    po_gradu = collections.defaultdict(lambda: collections.Counter())
    for x in rez:
        po_gradu[x.get("city") or "?"][x["status"]] += 1

    izvestaj = {
        "alat": "74_replay_merge.py (spajanje 73_replay_manifest.py isečaka)",
        "pokrenuto": datetime.now(timezone.utc).isoformat(),
        "rezim": "pun (po isečcima)",
        "isecci": isecci,
        "ciljeva_ukupno": ukupno,
        "tokova_bez_fajla_preskoceno": tokovi,
        "ciljeva_provereno": len(rez),
        "ok_sha_i_bytes": ok,
        "razlikuje_se": razlikuje,
        "greska": greska,
        "greska_po_tipu": dict(po_greski.most_common()),
        "po_gradu": {g: dict(c) for g, c in sorted(po_gradu.items())},
        "rezultati": rez,
    }
    OUT_JSON.write_text(json.dumps(izvestaj, ensure_ascii=False, indent=1), encoding="utf-8")

    md = OUT_JSON.with_suffix(".md")
    with open(md, "w", encoding="utf-8") as f:
        f.write(f"# Replay manifest.jsonl — pun replay po isečcima\n\n")
        f.write(f"Spojeno: {izvestaj['pokrenuto']} · isečaka: {len(isecci)} · "
                f"provereno: {len(rez)}/{ukupno} · ok (SHA+bytes): {ok}"
                f" · razlikuje se: {razlikuje} · greska: {greska}"
                f" · tokova bez fajla preskoceno: {tokovi}\n\n")
        f.write("## Isečci\n\n")
        for s in isecci:
            f.write(f"- `{s['isecak']}`: {s['provereno']} provereno, ok {s['ok']}, greska {s['greska']}\n")
        f.write("\n## Po gradu\n\n| grad | ok | razlikuje_se | greska |\n|---|---|---|---|\n")
        for g, c in sorted(po_gradu.items()):
            f.write(f"| {g} | {c.get('ok',0)+c.get('ok_lokalno',0)+c.get('ok_file',0)}"
                    f" | {c.get('razlikuje_se',0)} | {c.get('greska',0)} |\n")
        if po_greski:
            f.write("\n## Greške po tipu\n\n")
            for t, n in po_greski.most_common():
                f.write(f"- {t}: {n}\n")
        f.write("\n## Nepoklapanja i greške (svi ne-ok zapisi)\n\n")
        for x in rez:
            if x["status"] in ("ok", "ok_lokalno", "ok_file"):
                continue
            extra = x.get("error") or (f"http {x.get('http_status')} sha_ok={x.get('sha_ok')} bytes_ok={x.get('bytes_ok')}")
            f.write(f"- `{x['status']}` · {x['local_path']} · {str(extra)[:140]} · {x['url'][:110]}\n")
    print(json.dumps({k: v for k, v in izvestaj.items() if k not in ("rezultati", "isecci", "po_gradu")},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
