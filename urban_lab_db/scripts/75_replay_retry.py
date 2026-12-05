"""Urban Lab — replay ponovljivosti: RETRY samo ciljeva koji su pali u punom replay-u.

Cita curated/analysis/replay_manifest.json (spojeni izvestaj alata 74), uzima
zapise sa status=="greska", nadji odgovarajuce poslednje ok redove u
manifest.jsonl (po local_path) i ponovo ih preuzima istom logikom kao
73_replay_manifest.py (normalizuj + fetch), uz sporiji ritam (--delay izmedju
zahteva) i ponavljanja samo na prolazne greske (429/5xx/timeout, --retries puta
sa --backoff razmakom). Trajne greske (400/401/404/405/413) se ne ponavljaju.

Izlaz:
  - curated/analysis/replay_retry.json/.md  (izvestaj samo ovog retry kruga)
  - azurira curated/analysis/replay_manifest.json/.md: statusi zamenjeni,
    brojevi prebrojani, dodato polje "poslednji_retry"; ostali unosi netaknuti.

Pokretanje:
  python 75_replay_retry.py --dry-run          # samo izlistaj ciljeve za retry
  python 75_replay_retry.py                    # retry svih palih ciljeva
  python 75_replay_retry.py --delay 1.0 --retries 3 --backoff 15
"""
import argparse
import collections
import hashlib
import importlib.util
import json
import socket
import time
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

from _paths import DB_DIR, SCRATCH_DIR

# 73_replay_manifest.py (ime pocinje cifrom — ucitaj preko specifikacije)
_spec = importlib.util.spec_from_file_location(
    "r73", Path(__file__).resolve().parent / "73_replay_manifest.py")
r73 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r73)

MERGED_JSON = DB_DIR / "curated" / "analysis" / "replay_manifest.json"
RETRY_JSON = DB_DIR / "curated" / "analysis" / "replay_retry.json"
PROGRESS_JSON = SCRATCH_DIR / "retry75_progress.json"

PROLAZNE = {429, 500, 502, 503, 504}


def klasifikuj_gresku(e):
    if isinstance(e, urllib.error.HTTPError):
        return e.code in PROLAZNE
    if isinstance(e, (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError)):
        return True
    return False


def main():
    ap = argparse.ArgumentParser(description="Retry palih ciljeva iz replay_manifest.json")
    ap.add_argument("--out", default=str(SCRATCH_DIR / "replay_retry"),
                    help="folder za ponovljena preuzimanja (van gita)")
    ap.add_argument("--delay", type=float, default=0.6, help="sekunde izmedju zahteva")
    ap.add_argument("--retries", type=int, default=3, help="ponavljanja na prolazne greske")
    ap.add_argument("--backoff", type=float, default=12.0, help="osnova razmaka za backoff (s)")
    ap.add_argument("--timeout", type=int, default=90, help="timeout po zahtevu (s)")
    ap.add_argument("--max-bytes", type=int, default=0, help="preskoci ciljeve vece od N bajtova")
    ap.add_argument("--limit", type=int, default=0, help="obradi najvise N jos-nepokrenutih ciljeva")
    ap.add_argument("--layer", default="", help="filter po sloju (zarez za vise)")
    ap.add_argument("--skip-layer", default="", help="preskoci slojeve (zarez za vise)")
    ap.add_argument("--dry-run", action="store_true", help="samo izlistaj ciljeve, bez preuzimanja")
    ap.add_argument("--samo-merge", action="store_true",
                    help="bez fetcha: samo primeni sacuvani progress fajl na replay_manifest.json/.md "
                         "(korisno kad je prethodni krug presecen pre finalizacije)")
    args = ap.parse_args()

    merged = json.loads(MERGED_JSON.read_text(encoding="utf-8"))
    pali = [x for x in merged["rezultati"] if x.get("status") == "greska"]
    if args.layer:
        slojevi = set(args.layer.split(","))
        pali = [x for x in pali if x.get("layer") in slojevi]
    if args.skip_layer:
        preskoci_slojevi = set(args.skip_layer.split(","))
        pali = [x for x in pali if x.get("layer") not in preskoci_slojevi]
    poslednji, _tokovi = r73.ucitaj_ciljeve()

    # nastavak: vec obradjeni ciljevi iz prethodnog pokretanja (process moze stati na kraju kruga)
    vec = {}
    if PROGRESS_JSON.exists():
        try:
            vec = json.loads(PROGRESS_JSON.read_text(encoding="utf-8"))
        except Exception:
            vec = {}

    ciljevi = []
    preskoceno = []
    for x in pali:
        lp = x.get("local_path")
        if lp in vec:
            continue  # vec zavrsen u prethodnom pokretanju
        r = poslednji.get(lp)
        if not r:
            preskoceno.append({"local_path": lp, "razlog": "nema ok reda u manifestu"})
            continue
        if args.max_bytes and (r.get("bytes") or 0) > args.max_bytes:
            preskoceno.append({"local_path": lp, "razlog": f"> {args.max_bytes} bajtova"})
            continue
        ciljevi.append(r)
    ciljevi.sort(key=lambda r: r["local_path"])
    if args.limit:
        ciljevi = ciljevi[: args.limit]

    print(f"retry ciljeva: {len(ciljevi)} jos-nepokrenutih od {len(pali)} palih "
          f"(vec zavrseno: {len(vec)}, preskoceno: {len(preskoceno)})", flush=True)
    if args.dry_run:
        for r in ciljevi:
            print(" ", r["local_path"], r.get("bytes"), r["url"][:100])
        return

    if args.samo_merge:
        # krug moze biti presecen pre finalizacije — progress fajl primeni bez novih zahteva
        ciljevi = []
        print(f"samo-merge: primenjujem {len(vec)} zapisa iz progress fajla na replay_manifest.json", flush=True)

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    rezultati = [dict(v) for v in vec.values()]
    for v in sorted(vec.values(), key=lambda x: x["local_path"]):
        print(f"[nastavljeno] {v['status']:>14}  {v['local_path']}", flush=True)
    for i, r in enumerate(ciljevi, 1):
        if r.get("derived_from") and not r.get("request_body"):
            # izvedeni artefakt (npr. spojeni Overpass otisci): pseudo-url se ne moze
            # ponoviti — proverava se samo fajl na disku (sha256 iz manifest reda)
            kind, url, request_body = "lokalno", None, None
        else:
            (kind, url), request_body = r73.normalizuj(r["url"], r.get("request_body"))
        lp = r["local_path"]
        entry = {"url": r["url"], "local_path": lp, "city": r.get("city"), "layer": r.get("layer"),
                 "bytes_manifest": r.get("bytes"), "sha256_manifest": r.get("sha256")}
        data = None
        try:
            if kind == "lokalno":
                src = DB_DIR.parent / lp
                if not src.exists():
                    raise FileNotFoundError(f"nema fajla na disku: {src}")
                data = src.read_bytes()
                entry["status"] = "ok_lokalno"
            elif kind == "file":
                src = DB_DIR / url
                if not src.exists():
                    raise FileNotFoundError(f"nema fajla na disku: {src}")
                data = src.read_bytes()
                entry["status"] = "ok_file"
            else:
                poslednja = None
                for pokusaj in range(args.retries + 1):
                    try:
                        status, data = r73.fetch(url, request_body, args.timeout)
                        entry["http_status"] = status
                        poslednja = None
                        break
                    except Exception as e:
                        poslednja = e
                        if pokusaj < args.retries and klasifikuj_gresku(e):
                            cekaj = args.backoff * (pokusaj + 1)
                            print(f"    [{i}/{len(ciljevi)}] {type(e).__name__} {e} — cekam {cekaj:.0f}s "
                                  f"(pokusaj {pokusaj + 1}/{args.retries})", flush=True)
                            time.sleep(cekaj)
                        else:
                            break
                if poslednja is not None:
                    raise poslednja
                entry["status"] = "ok"
            entry["bytes_got"] = len(data)
            entry["bytes_ok"] = (r.get("bytes") is None) or (len(data) == r["bytes"])
            sha = hashlib.sha256(data).hexdigest()
            entry["sha256_got"] = sha
            entry["sha_ok"] = (sha == r.get("sha256"))
            if entry["status"] in ("ok", "ok_lokalno", "ok_file"):
                if not (entry["bytes_ok"] and entry["sha_ok"]):
                    entry["status"] = "razlikuje_se"
                elif entry["status"] == "ok" and not (200 <= entry.get("http_status", 0) < 300):
                    entry["status"] = "razlikuje_se"
            if entry["status"] == "ok" and kind == "http":
                dest = out_dir / lp
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
        except Exception as e:
            entry["status"] = "greska"
            entry["error"] = f"{type(e).__name__}: {e}"
        rezultati.append(entry)
        vec[lp] = entry
        PROGRESS_JSON.parent.mkdir(parents=True, exist_ok=True)
        PROGRESS_JSON.write_text(json.dumps(vec, ensure_ascii=False), encoding="utf-8")
        print(f"[{i}/{len(ciljevi)}] {entry['status']:>14}  {lp}  {str(entry.get('error',''))[:80]}",
              flush=True)
        if i < len(ciljevi) and args.delay:
            time.sleep(args.delay)

    def cnt(statusi):
        return sum(1 for x in rezultati if x["status"] in statusi)

    ok = cnt(("ok", "ok_lokalno", "ok_file"))
    razlikuje = cnt(("razlikuje_se",))
    greska = cnt(("greska",))
    po_greski = collections.Counter()
    for x in rezultati:
        if x["status"] == "greska":
            po_greski[(x.get("error") or "?").split(":")[0]] += 1

    retry_izvestaj = {
        "alat": "75_replay_retry.py",
        "pokrenuto": datetime.now(timezone.utc).isoformat(),
        "rezim": f"retry palih ({args.retries}x ponavljanje na 429/5xx/timeout, delay {args.delay}s)",
        "ciljeva_palih_u_punom_replayu": len(pali),
        "ciljeva_retried": len(rezultati),
        "preskoceno": preskoceno,
        "ok_sha_i_bytes": ok,
        "razlikuje_se": razlikuje,
        "greska": greska,
        "greska_po_tipu": dict(po_greski.most_common()),
        "out_dir": str(out_dir),
        "rezultati": rezultati,
    }
    RETRY_JSON.write_text(json.dumps(retry_izvestaj, ensure_ascii=False, indent=1), encoding="utf-8")
    RETRY_JSON.with_suffix(".md").write_text(
        f"# Replay retry — ponovljeni pali ciljevi\n\n"
        f"Pokrenuto: {retry_izvestaj['pokrenuto']} · retried: {len(rezultati)}/{len(pali)} palih"
        f" · ok (SHA+bytes): {ok} · razlikuje se: {razlikuje} · greska: {greska}\n\n"
        + "".join(f"- `{x['status']}` · {x['local_path']} · {str(x.get('error') or '')[:120]}\n"
                  for x in rezultati),
        encoding="utf-8")

    # --- azuriraj spojeni izvestaj (samo poboljsava statuse) ---
    mapa = {x["local_path"]: x for x in merged["rezultati"]}
    for x in rezultati:
        mapa[x["local_path"]] = {**mapa.get(x["local_path"], {}), **x}
    rez = sorted(mapa.values(), key=lambda x: x["local_path"])

    def cnt2(statusi):
        return sum(1 for x in rez if x["status"] in statusi)

    ok2 = cnt2(("ok", "ok_lokalno", "ok_file"))
    razlikuje2 = cnt2(("razlikuje_se",))
    greska2 = cnt2(("greska",))
    pg = collections.Counter()
    for x in rez:
        if x["status"] == "greska":
            pg[(x.get("error") or "?").split(":")[0]] += 1
    po_gradu = collections.defaultdict(collections.Counter)
    for x in rez:
        po_gradu[x.get("city") or "?"][x["status"]] += 1

    merged.update({
        "ciljeva_provereno": len(rez),
        "ok_sha_i_bytes": ok2,
        "razlikuje_se": razlikuje2,
        "greska": greska2,
        "greska_po_tipu": dict(pg.most_common()),
        "po_gradu": {g: dict(c) for g, c in sorted(po_gradu.items())},
        "rezultati": rez,
        "poslednji_retry": {"alat": "75_replay_retry.py",
                             "pokrenuto": retry_izvestaj["pokrenuto"],
                             "retried": len(rezultati), "ok": ok, "razlikuje_se": razlikuje,
                             "greska": greska},
    })
    MERGED_JSON.write_text(json.dumps(merged, ensure_ascii=False, indent=1), encoding="utf-8")

    isecci = merged.get("isecci", [])
    with open(MERGED_JSON.with_suffix(".md"), "w", encoding="utf-8") as f:
        f.write(f"# Replay manifest.jsonl — pun replay po isečcima\n\n")
        f.write(f"Spojeno: {merged['pokrenuto']} · isečaka: {len(isecci)} · "
                f"provereno: {len(rez)}/{merged['ciljeva_ukupno']} · ok (SHA+bytes): {ok2}"
                f" · razlikuje se: {razlikuje2} · greska: {greska2}"
                f" · tokova bez fajla preskoceno: {merged['tokova_bez_fajla_preskoceno']}\n\n")
        lr = merged["poslednji_retry"]
        f.write(f"Poslednji retry (75_replay_retry.py, {lr['pokrenuto']}): "
                f"{lr['retried']} palih ciljeva ponovljeno · ok {lr['ok']} · "
                f"razlikuje se {lr['razlikuje_se']} · jos uvek greska {lr['greska']}\n\n")
        f.write("## Isečci\n\n")
        for s in isecci:
            f.write(f"- `{s['isecak']}`: {s['provereno']} provereno, ok {s['ok']}, greska {s['greska']}\n")
        f.write("\n## Po gradu\n\n| grad | ok | razlikuje_se | greska |\n|---|---|---|---|\n")
        for g, c in sorted(po_gradu.items()):
            f.write(f"| {g} | {c.get('ok',0)+c.get('ok_lokalno',0)+c.get('ok_file',0)}"
                    f" | {c.get('razlikuje_se',0)} | {c.get('greska',0)} |\n")
        if pg:
            f.write("\n## Greške po tipu\n\n")
            for t, n in pg.most_common():
                f.write(f"- {t}: {n}\n")
        f.write("\n## Nepoklapanja i greške (svi ne-ok zapisi)\n\n")
        for x in rez:
            if x["status"] in ("ok", "ok_lokalno", "ok_file"):
                continue
            if x.get("error"):
                extra = x["error"]
            elif x.get("http_status") is not None:
                extra = f"http {x['http_status']} sha_ok={x.get('sha_ok')} bytes_ok={x.get('bytes_ok')}"
            else:
                extra = "preuzeto, sadrzaj se razlikuje od manifest SHA"
            f.write(f"- `{x['status']}` · {x['local_path']} · {str(extra)[:140]} · {x['url'][:110]}\n")

    print(json.dumps({"retried": len(rezultati), "ok": ok, "razlikuje_se": razlikuje,
                      "jos_greska": greska, "ukupno_ok": ok2, "ukupno_greska": greska2},
                     ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
