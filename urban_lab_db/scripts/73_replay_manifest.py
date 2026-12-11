"""Urban Lab — ponovljivost gradnje od nule: replay manifest.jsonl.

Cita manifest.jsonl (dnevnik, samo citanje), bira poslednji ok red po local_path
(na disku je samo poslednje preuzimanje po putanji), ponovo preuzima svaki URL u
poseban folder (--out, podrazumevano .scratch/replay — nikad ne dira raw/) i proverava
bytes i SHA-256 prema manifestu. POST zahtevi (request_body, npr. Overpass) se salju
ponovo istim telom. Tokovi bez local_path (strimovi) se preskacu i broje.

Izlaz: JSON izvestaj (--report, podrazumevano curated/analysis/replay_manifest.json)
i kratak .md pored njega. Pokretanje:

  python 73_replay_manifest.py --dry-run                 # samo izbor ciljeva
  python 73_replay_manifest.py --limit 20                # prvih 20 po putanji
  python 73_replay_manifest.py --sample 12 --max-bytes 50000000   # uzorak za brzu proveru
  python 73_replay_manifest.py                           # PUNA provera svih ciljeva
  python 73_replay_manifest.py --mode static-only        # samo staticni izvori (SHA se ponavlja)

--mode static-only preskace dinamicke izvore (API-jevi ciji se SHA menja izmedju
preuzimanja, plus mrtvi endpointi) koristeci postojece nalaze iz
curated/analysis/replay_manifest.json, replay_permanentne.json i replay_retry.json
(--findings-dir). Na HTTP 429/503 radi backoff (Retry-After ili 2s,4s,8s,16s) umesto pada.
Offline regresioni test: python test_73_replay_static_only.py (bez mreze).
"""
import argparse
import hashlib
import json
import random
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qsl, quote, urlencode, urlsplit, urlunsplit

from _paths import DB_DIR, SCRATCH_DIR
from common_net import DEFAULT_HEADERS, OVERPASS_UA, OPENALEX_UA

MANIFEST = DB_DIR / "manifest.jsonl"

# Zamenjive u testovima (offline): pravi poziv i pravo cekanje.
def _urlopen(req, timeout):
    return urllib.request.urlopen(req, timeout=timeout)


_sleep = time.sleep


def ucitaj_ciljeve(manifest_path=MANIFEST):
    """Poslednji ok red po local_path; tokovi bez local_path idu u posebnu listu."""
    poslednji = {}
    tokovi = []
    for l in open(manifest_path, encoding="utf-8"):
        l = l.strip()
        if not l:
            continue
        r = json.loads(l)
        if not r.get("ok"):
            continue
        if not r.get("local_path"):
            tokovi.append(r)
            continue
        poslednji[r["local_path"]] = r  # manifest je dnevnik: poslednji red pobedjuje
    return poslednji, tokovi


def ucitaj_dinamicki_skup(findings_dir):
    """Skup local_path-ova za koje je vec utvrdjeno da se SHA menja izmedju preuzimanja
    (dinamicki API-jevi: razlikuje_se/greska u replay nalazima) ili da endpoint vise ne
    odgovara (permanentne greske). Izvor nalaza: replay_manifest.json, replay_permanentne.json,
    replay_retry.json iz --findings-dir (podrazumevano curated/analysis)."""
    din = set()
    fd = Path(findings_dir)

    def dodaj(ime_fajla, statusi):
        p = fd / ime_fajla
        if not p.exists():
            return
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        for r in d.get("rezultati") or []:
            if r.get("status") in statusi and r.get("local_path"):
                din.add(r["local_path"])
        for r in d.get("permanentne") or []:
            if r.get("local_path"):
                din.add(r["local_path"])

    neponovljivi = ("razlikuje_se", "greska", "greska_permanentna")
    dodaj("replay_manifest.json", neponovljivi)
    dodaj("replay_permanentne.json", neponovljivi)
    dodaj("replay_retry.json", neponovljivi)
    return din


def normalizuj(url, request_body):
    """Manifest ponekad cuva upit unutar url-a ('... POST data=...'); request_body
    polje je merodavno kad postoji. file:// i 'lokalno:' pseudo-url-ovi se razdvajaju."""
    if " POST data=" in url:
        url, rep = url.split(" POST data=", 1)
        if not request_body:
            request_body = rep
    elif " POST " in url and not request_body:
        url, request_body = url.split(" POST ", 1)
        if not request_body.startswith("data="):
            # Overpass ocekuje form-polje data= (ili sirovi upit); bez prefiksa mirrori vracaju 400
            request_body = "data=" + quote(request_body, safe="")
    if url.startswith("file://"):
        return ("file", url[len("file://"):]), request_body
    if url.startswith("lokalno:"):
        return ("lokalno", None), request_body
    if url.startswith("/"):
        url = "https://overpass-api.de" + url
    if any(ord(c) > 127 for c in url):
        p0 = urlsplit(url)
        url = urlunsplit((p0.scheme, p0.netloc,
                          quote(p0.path, safe="/%:"),
                          quote(p0.query, safe="=&?/:;,@+$%"), p0.fragment))
    parts = urlsplit(url)
    if parts.query and parts.netloc == "api.openalex.org":
        # OpenAlex je uklonio `grants` iz select polja i `grants.*` iz filtera (HTTP 400);
        # bez njih upit prolazi, a odgovor se razlikuje od manifest SHA -> razlikuje_se
        q = parse_qsl(parts.query, keep_blank_values=True)
        def ocisti(k, v):
            if k == "select" and "grants" in v:
                return v.replace("grants,", "").replace(",grants", "").replace("grants", "")
            if k == "filter" and "grants." in v:
                return ",".join(p for p in v.split(",") if not p.startswith("grants."))
            return v
        q2 = [(k, ocisti(k, v)) for k, v in q]
        if q2 != q:
            url = urlunsplit((parts.scheme, parts.netloc, parts.path,
                              urlencode(q2), parts.fragment))
            parts = urlsplit(url)
    if parts.query and "overpass" in parts.netloc and "data=" in parts.query:
        query = urlencode(parse_qsl(parts.query, keep_blank_values=True))
        url = urlunsplit((parts.scheme, parts.netloc, parts.path, query, parts.fragment))
    elif parts.query:
        url = urlunsplit((parts.scheme, parts.netloc, parts.path,
                          quote(parts.query, safe="=&?/:;,@+$%"), parts.fragment))
    return ("http", url), request_body


def fetch(url, request_body, timeout, max_pokusaja=5):
    """GET/POST. Na HTTP 429/503 radi backoff umesto pada: cekanje je max(Retry-After,
    eksponencijalno 2s, 4s, 8s, 16s) i ponovni pokusaj; tek posle max_pokusaja baca dalje."""
    headers = dict(DEFAULT_HEADERS)
    if "overpass" in url:
        headers["User-Agent"] = OVERPASS_UA
    if "openalex" in url:
        headers["User-Agent"] = OPENALEX_UA
    data = request_body.encode("utf-8") if request_body else None
    req = urllib.request.Request(url, data=data, headers=headers,
                                 method="POST" if data is not None else "GET")
    for pokusaj in range(max_pokusaja):
        try:
            with _urlopen(req, timeout) as resp:
                return resp.status, resp.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and pokusaj < max_pokusaja - 1:
                cekaj = 0.0
                try:
                    ra = e.headers.get("Retry-After") if e.headers else None
                    if ra:
                        cekaj = float(ra)
                except (TypeError, ValueError):
                    cekaj = 0.0
                cekaj = max(cekaj, 2.0 * (2 ** pokusaj))
                _sleep(cekaj)
                continue
            raise


def main(argv=None):
    ap = argparse.ArgumentParser(description="Replay manifest.jsonl sa SHA-256 proverom")
    ap.add_argument("--out", default=str(SCRATCH_DIR / "replay"), help="folder za ponovljena preuzimanja (van gita)")
    ap.add_argument("--report", default=str(DB_DIR / "curated" / "analysis" / "replay_manifest.json"))
    ap.add_argument("--manifest", default=str(MANIFEST), help="putanja do manifest.jsonl (testovi prosledjuju svoj)")
    ap.add_argument("--mode", choices=("full", "static-only"), default="full",
                    help="static-only: preskoci dinamicke izvore (SHA se menja) iz nalaza replay*.json")
    ap.add_argument("--findings-dir", default=str(DB_DIR / "curated" / "analysis"),
                    help="folder sa replay_manifest.json / replay_permanentne.json / replay_retry.json")
    ap.add_argument("--max-backoff-pokusaja", type=int, default=5,
                    help="maksimalno pokusaja na HTTP 429/503 sa backoff-om pre pada")
    ap.add_argument("--limit", type=int, default=0, help="prvih N ciljeva po putanji")
    ap.add_argument("--sample", type=int, default=0, help="nasumicni uzorak N ciljeva (seed 73)")
    ap.add_argument("--city", default="", help="filter po gradu (zarez za vise)")
    ap.add_argument("--layer", default="", help="filter po sloju (zarez za vise)")
    ap.add_argument("--skip-layer", default="", help="preskoci slojeve (zarez za vise)")
    ap.add_argument("--max-bytes", type=int, default=0, help="preskoci ciljeve vece od N bajtova (0 = bez ogranicenja)")
    ap.add_argument("--timeout", type=int, default=60)
    ap.add_argument("--dry-run", action="store_true", help="samo izlistaj ciljeve, bez preuzimanja")
    args = ap.parse_args(argv)

    poslednji, tokovi = ucitaj_ciljeve(args.manifest)
    ciljevi = sorted(poslednji.values(), key=lambda r: r["local_path"])
    dinamicki = set()
    preskoceno_dinamickih = 0
    if args.mode == "static-only":
        dinamicki = ucitaj_dinamicki_skup(args.findings_dir)
        pre = len(ciljevi)
        ciljevi = [r for r in ciljevi if r.get("local_path") not in dinamicki]
        preskoceno_dinamickih = pre - len(ciljevi)
        print(f"static-only: iz nalaza {args.findings_dir} dinamickih izvora: {len(dinamicki)}; "
              f"preskoceno iz izabranih ciljeva: {preskoceno_dinamickih} od {pre}")
    if args.city:
        gradovi = set(args.city.split(","))
        ciljevi = [r for r in ciljevi if r.get("city") in gradovi]
    if args.layer:
        slojevi = set(args.layer.split(","))
        ciljevi = [r for r in ciljevi if r.get("layer") in slojevi]
    if args.skip_layer:
        preskoci = set(args.skip_layer.split(","))
        ciljevi = [r for r in ciljevi if r.get("layer") not in preskoci]
    if args.max_bytes:
        ciljevi = [r for r in ciljevi if (r.get("bytes") or 0) <= args.max_bytes]
    if args.sample:
        ciljevi = random.Random(73).sample(ciljevi, min(args.sample, len(ciljevi)))
    elif args.limit:
        ciljevi = ciljevi[: args.limit]

    print(f"ciljeva za replay: {len(ciljevi)} od {len(poslednji)} (tokova bez fajla: {len(tokovi)})"
          + (f" [mode=static-only, preskoceno dinamickih: {preskoceno_dinamickih}]" if args.mode == "static-only" else ""))
    if args.dry_run:
        for r in ciljevi:
            print(" ", r["local_path"], r.get("bytes"), r["url"][:100])
        return

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    rezultati = []
    for i, r in enumerate(ciljevi, 1):
        (kind, url), request_body = normalizuj(r["url"], r.get("request_body"))
        lp = r["local_path"]
        dest = out_dir / lp
        entry = {"url": r["url"], "local_path": lp, "city": r.get("city"), "layer": r.get("layer"),
                 "bytes_manifest": r.get("bytes"), "sha256_manifest": r.get("sha256")}
        try:
            if kind == "lokalno":
                # izvedeno lokalno iz drugih ulaza — proveri samo postojanje i SHA na disku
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
                status, data = fetch(url, request_body, args.timeout, args.max_backoff_pokusaja)
                entry["http_status"] = status
                entry["status"] = "ok"
            entry["bytes_got"] = len(data)
            entry["bytes_ok"] = (r.get("bytes") is None) or (len(data) == r["bytes"])
            sha = hashlib.sha256(data).hexdigest()
            entry["sha256_got"] = sha
            entry["sha_ok"] = (sha == r.get("sha256"))
            if entry["status"] not in ("ok_lokalno", "ok_file"):
                entry["status"] = "ok" if (entry["bytes_ok"] and entry["sha_ok"] and 200 <= entry.get("http_status", 0) < 300) else "razlikuje_se"
            elif not (entry["bytes_ok"] and entry["sha_ok"]):
                entry["status"] = "razlikuje_se"
            if entry["status"] in ("ok", "ok_lokalno", "ok_file") and kind == "http":
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
        except Exception as e:
            entry["status"] = "greska"
            entry["error"] = f"{type(e).__name__}: {e}"
        rezultati.append(entry)
        print(f"[{i}/{len(ciljevi)}] {entry['status']:>14}  {lp}  {entry.get('error','')[:80]}")

    n_ok = sum(1 for x in rezultati if x["status"] in ("ok", "ok_lokalno", "ok_file"))
    izvestaj = {
        "alat": "73_replay_manifest.py",
        "pokrenuto": datetime.now(timezone.utc).isoformat(),
        "mode": args.mode,
        "rezim": ("static-only / " if args.mode == "static-only" else "") + ("uzorak" if args.sample else ("prvih " + str(args.limit) if args.limit else "pun")),
        "dinamickih_iz_nalaza": len(dinamicki),
        "preskoceno_dinamickih": preskoceno_dinamickih,
        "max_backoff_pokusaja_429": args.max_backoff_pokusaja,
        "ciljeva_ukupno": len(poslednji),
        "tokova_bez_fajla_preskoceno": len(tokovi),
        "ciljeva_provereno": len(rezultati),
        "ok_sha_i_bytes": n_ok,
        "razlikuje_se": sum(1 for x in rezultati if x["status"] == "razlikuje_se"),
        "greska": sum(1 for x in rezultati if x["status"] == "greska"),
        "out_dir": str(out_dir),
        "rezultati": rezultati,
    }
    rep = Path(args.report)
    rep.parent.mkdir(parents=True, exist_ok=True)
    with open(rep, "w", encoding="utf-8") as f:
        json.dump(izvestaj, f, ensure_ascii=False, indent=1)
    md = rep.with_suffix(".md")
    with open(md, "w", encoding="utf-8") as f:
        f.write(f"# Replay manifest.jsonl — {izvestaj['rezim']}\n\n")
        if izvestaj["mode"] == "static-only":
            f.write(f"**static-only**: preskoceno dinamickih izvora (SHA se menja / mrtav endpoint, "
                    f"po nalazima replay_manifest/replay_permanentne/replay_retry): **{izvestaj['preskoceno_dinamickih']}** "
                    f"(dinamickih u skupu nalaza: {izvestaj['dinamickih_iz_nalaza']}). Na 429/503 backoff do "
                    f"{izvestaj['max_backoff_pokusaja_429']} pokusaja umesto pada.\n\n")
        f.write(f"Pokrenuto: {izvestaj['pokrenuto']} · ciljeva provereno: {izvestaj['ciljeva_provereno']}"
                f"/{izvestaj['ciljeva_ukupno']} · ok (SHA+bytes): {izvestaj['ok_sha_i_bytes']}"
                f" · razlikuje se: {izvestaj['razlikuje_se']} · greska: {izvestaj['greska']}"
                f" · tokova bez fajla preskoceno: {izvestaj['tokova_bez_fajla_preskoceno']}\n\n")
        for x in rezultati:
            if x["status"] != "ok":
                f.write(f"- `{x['status']}` · {x['local_path']} · {x.get('error') or (str(x.get('http_status')) + ' sha_ok=' + str(x.get('sha_ok')) + ' bytes_ok=' + str(x.get('bytes_ok')))} · {x['url'][:120]}\n")
    print(json.dumps({k: v for k, v in izvestaj.items() if k != "rezultati"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
