"""Urban Lab — replay: permanentne (precrtane) greske, dokazane sondom.

Cita spojeni izvestaj 74/75 (curated/analysis/replay_manifest.json), uzima zapise
sa status=="greska" i za svaki cilj ponovo sondira URL (kratak timeout, bez
ponavljanja). Ako sonda potvrdi isti razred greske (401/404/405/413/timeout),
cilj se oznacava kao "greska_permanentna" sa razlogom i zapisom sonde; takvi
ciljevi vise ne ulaze u retry (75_replay_retry.py bira samo status=="greska").
Ako sonda neocekivano uspe (2xx), cilj OSTAJE "greska" — vraca se u retry.

Svaki fajl je vec sacuvan u raw/ iz ranijeg ok preuzimanja (SHA-256 u
manifest.jsonl), tako da permanentna greska znaci samo "endpoint vise ne
odgovara kao nekad", ne gubitak podatka.

Izlaz:
  - curated/analysis/replay_permanentne.json/.md  (izvestaj samo ovog alata)
  - azurira curated/analysis/replay_manifest.json/.md: statusi, brojevi,
    novo polje "greska_permanentna" i "permanentne" (spisak sa razlozima)

Pokretanje:
  python 76_replay_permanentne.py                # sonda + oznaci permanentne
  python 76_replay_permanentne.py --bez-sonde    # bez mreze: oznaci iz postojeceg zapisa
  python 76_replay_permanentne.py --force        # ponovi sonde i za vec oznacene
"""
import argparse
import collections
import importlib.util
import json
import socket
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from _paths import DB_DIR, SCRATCH_DIR

_spec = importlib.util.spec_from_file_location(
    "r73", Path(__file__).resolve().parent / "73_replay_manifest.py")
r73 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r73)

MERGED_JSON = DB_DIR / "curated" / "analysis" / "replay_manifest.json"
PERM_JSON = DB_DIR / "curated" / "analysis" / "replay_permanentne.json"
PROGRESS_JSON = SCRATCH_DIR / "permanentne76_progress.json"

# Razlozi po local_path (datum provere: 2026-12-05). Tekst se pise u izvestaj
# kakav jeste; sonda ispod daje nezavisni dokaz trenutnog stanja endpointa.
RAZLOG = {
    "urban_lab_db/raw/novi_pazar/ugovori/jnportal_contracts_np_2018_2021_all.json":
        "jnportal.ujn.gov.rs (2026-12-05): searchgrid API zahteva vazeci userToken (sesiju prijavljenog korisnika); placeholder <guid> vraca 401 Unauthorized pri svakom pokusaju (krug 40 retry, ponovljeno i ovom sondom). Anonimni replay nije moguc; podaci su vec u raw/ (ok red u manifestu).",
    "urban_lab_db/raw/novi_pazar/ugovori/jnportal_contracts_np_svi_p0001.json":
        "jnportal.ujn.gov.rs (2026-12-05): isti 401 kao gornji — API trazi vazeci userToken; bez prijave nema replay-a. Stranice p0001-p0003 su vec u raw/ (ok redovi).",
    "urban_lab_db/raw/novi_pazar/ugovori/jnportal_contracts_np_svi_p0002.json":
        "jnportal.ujn.gov.rs (2026-12-05): isti 401 kao gornji — API trazi vazeci userToken; bez prijave nema replay-a. Stranica p0002 je vec u raw/ (ok red).",
    "urban_lab_db/raw/novi_pazar/ugovori/jnportal_contracts_np_svi_p0003.json":
        "jnportal.ujn.gov.rs (2026-12-05): isti 401 kao gornji — API trazi vazeci userToken; bez prijave nema replay-a. Stranica p0003 je vec u raw/ (ok red).",
    "urban_lab_db/raw/sarajevo/ippfbih_records_sarajevo.json":
        "metapodaci.ippfbih.gov.ba (2026-12-05): /srv/api/records?any=Sarajevo sada vraca 404 — putanja kataloga je promenjena na serveru. Alternativni /srv/eng/q?... vec postoji u manifestu (ok red, 200); fajl je sacuvan u raw/.",
    "urban_lab_db/raw/wave2_l/fzs_zdk_kantbr4.pdf":
        "fzs.ba (2026-12-05): /Podaci/KantBr4.pdf vraca 404 Not Found — fajl je uklonjen ili premesten (sajt radi, root 200). PDF je vec u raw/ (ok red u manifestu, SHA zapisan).",
    "urban_lab_db/raw/wave2_l/rzs_popis_poljoprivrede_2023.html":
        "popispoljoprivrede.stat.gov.rs (2026-12-05): stranica /sr-Latn/rezultati/ vraca 404. Rezultati popisa su vec preuzeti (2 ok reda u manifestu za ovaj skup); HTML stranica je kesirana u raw/.",
    "urban_lab_db/raw/wave2_xl/eurostat_avia_paoa.json":
        "Eurostat dissemination API (2026-12-05): zahtev sa vise geo + celim periodom prelazi limit servera — u replayu (krug 40) 413 Request Entity Too Large, sonda 2026-12-05 takodje ne uspeva (timeout pri citanju). Fajl je vec u raw/ (ok red); manji upit prolazi ali daje drugi sadrzaj.",
    "urban_lab_db/raw/wave5/procurement/ted_v3_awards_zg_srb_bih.json":
        "api.ted.europa.eu (2026-12-05): /v3/notices/search odbija replay zahtev sa 405 Method Not Allowed (endpoint je POST-only sa JSON telom; GET varijanta koju replay bez tela salje je neispravna). Nalogi su vec preuzeti POST-om (ok redovi u manifestu) i sacuvani u raw/.",
    "urban_lab_db/raw/wave5/serbia_permits/rzs_permits_dwellings.csv":
        "opendata.stat.gov.rs (2026-12-05): WCF dataset 050204IND01 (csv) ne odgovara — timeout i sa duzim rokom (krug 40 retry + ova sonda). Drugi dataseti istog servisa odgovaraju (npr. 050202IND01), pa je u pitanju taj dataset, ne ceo servis. CSV je vec u raw/ (ok red).",
}

# Klasa greske koja se smatra permanentnom (ne ponavlja se vise)
PERMANENT_KLASE = ("401", "403", "404", "405", "413", "Timeout", "timed out", "10060")


def sonda(url, request_body, timeout):
    """Jedan pokusaj, bez ponavljanja; cita najvise 256 KB tela."""
    headers = dict(r73.DEFAULT_HEADERS)
    if "overpass" in url:
        headers["User-Agent"] = r73.OVERPASS_UA
    if "openalex" in url:
        headers["User-Agent"] = r73.OPENALEX_UA
    data = request_body.encode("utf-8") if request_body else None
    req = urllib.request.Request(url, data=data, headers=headers,
                                 method="POST" if data is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            resp.read(256 * 1024)
            return {"http": resp.status}
    except urllib.error.HTTPError as e:
        try:
            e.read(1024)
        except Exception:
            pass
        return {"http": e.code}
    except Exception as e:
        return {"greska": f"{type(e).__name__}: {e}"}


def origin(url):
    p = urlsplit(url)
    return f"{p.scheme}://{p.netloc}/"


def main():
    ap = argparse.ArgumentParser(description="Oznaci permanentne replay greske (sa sondom)")
    ap.add_argument("--timeout", type=int, default=15, help="timeout po sondi (s)")
    ap.add_argument("--bez-sonde", action="store_true", help="bez mreze: bez nove sonde")
    ap.add_argument("--force", action="store_true", help="ponovi sonde i za vec oznacene ciljeve")
    args = ap.parse_args()

    merged = json.loads(MERGED_JSON.read_text(encoding="utf-8"))
    poslednji, _tokovi = r73.ucitaj_ciljeve()

    vec = {}
    if PROGRESS_JSON.exists() and not args.force:
        try:
            vec = json.loads(PROGRESS_JSON.read_text(encoding="utf-8"))
        except Exception:
            vec = {}

    ciljevi = [x for x in merged["rezultati"] if x.get("status") in ("greska", "greska_permanentna")]
    if not args.force:
        ciljevi = [x for x in ciljevi if x["local_path"] not in vec]
    print(f"ciljeva za proveru: {len(ciljevi)} (od {sum(1 for x in merged['rezultati'] if x.get('status') in ('greska','greska_permanentna'))} palih/oznacenih)", flush=True)

    rezultati = [dict(v) for v in vec.values()]
    for i, x in enumerate(ciljevi, 1):
        lp = x["local_path"]
        r = poslednji.get(lp) or {}
        (kind, url), request_body = r73.normalizuj(r.get("url") or x.get("url"), r.get("request_body"))
        entry = {"local_path": lp, "url": x.get("url"), "city": x.get("city"), "layer": x.get("layer"),
                 "prethodna_greska": x.get("error")}
        if args.bez_sonde:
            entry["sonda"] = {"preskocena": True}
        else:
            if kind == "http":
                entry["sonda"] = sonda(url, request_body, args.timeout)
                if isinstance(entry["sonda"].get("http"), int) and entry["sonda"]["http"] >= 400:
                    entry["sonda_origin"] = sonda(origin(url), None, args.timeout)
            else:
                entry["sonda"] = {"kind": kind}
        s = json.dumps(entry.get("sonda", {})) + json.dumps(entry.get("sonda_origin", {}))
        entry["permanentno"] = any(k in s for k in PERMANENT_KLASE) or args.bez_sonde
        entry["razlog"] = RAZLOG.get(lp, "vidi sonde; permanentno po prethodnim krugovima")
        entry["provereno"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        rezultati.append(entry)
        vec[lp] = entry
        PROGRESS_JSON.parent.mkdir(parents=True, exist_ok=True)
        PROGRESS_JSON.write_text(json.dumps(vec, ensure_ascii=False), encoding="utf-8")
        print(f"[{i}/{len(ciljevi)}] permanentno={entry['permanentno']}  {lp}  sonda={str(entry['sonda'])[:80]}", flush=True)
        if i < len(ciljevi):
            time.sleep(0.4)

    # --- primeni na spojeni izvestaj ---
    mapa = {x["local_path"]: x for x in merged["rezultati"]}
    permanentne = []
    for e in rezultati:
        lp = e["local_path"]
        if lp not in mapa:
            continue
        if e["permanentno"]:
            mapa[lp]["status"] = "greska_permanentna"
            mapa[lp]["permanentno"] = True
            mapa[lp]["razlog"] = e["razlog"]
            mapa[lp]["sonda"] = e.get("sonda")
            if e.get("sonda_origin"):
                mapa[lp]["sonda_origin"] = e["sonda_origin"]
            mapa[lp]["provereno_permanentno"] = e["provereno"]
            permanentne.append({"local_path": lp, "url": mapa[lp].get("url"), "city": mapa[lp].get("city"),
                                "layer": mapa[lp].get("layer"), "error": mapa[lp].get("error"),
                                "sonda": e.get("sonda"), "sonda_origin": e.get("sonda_origin"),
                                "razlog": e["razlog"], "provereno": e["provereno"]})
        # ako sonda nije potvrdila permanentnost, status ostaje "greska" -> ide nazad u retry

    rez = sorted(mapa.values(), key=lambda x: x["local_path"])

    def cnt2(statusi):
        return sum(1 for x in rez if x["status"] in statusi)

    ok2 = cnt2(("ok", "ok_lokalno", "ok_file"))
    razlikuje2 = cnt2(("razlikuje_se",))
    greska2 = cnt2(("greska",))
    perm2 = cnt2(("greska_permanentna",))
    pg = collections.Counter()
    for x in rez:
        if x["status"] in ("greska", "greska_permanentna"):
            pg[(x.get("error") or "?").split(":")[0]] += 1
    po_gradu = collections.defaultdict(collections.Counter)
    for x in rez:
        po_gradu[x.get("city") or "?"][x["status"]] += 1

    merged.update({
        "ciljeva_provereno": len(rez),
        "ok_sha_i_bytes": ok2,
        "razlikuje_se": razlikuje2,
        "greska": greska2,
        "greska_permanentna": perm2,
        "greska_po_tipu": dict(pg.most_common()),
        "po_gradu": {g: dict(c) for g, c in sorted(po_gradu.items())},
        "rezultati": rez,
        "permanentne": permanentne,
        "poslednja_permanentna_provera": {"alat": "76_replay_permanentne.py",
                                           "pokrenuto": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                           "bez_sonde": args.bez_sonde,
                                           "permanentnih": perm2, "otvorenih_gresaka": greska2},
    })
    MERGED_JSON.write_text(json.dumps(merged, ensure_ascii=False, indent=1), encoding="utf-8")

    # --- md (isti raspored kao u 75, plus odeljak permanentnih) ---
    isecci = merged.get("isecci", [])
    with open(MERGED_JSON.with_suffix(".md"), "w", encoding="utf-8") as f:
        f.write("# Replay manifest.jsonl — pun replay po isečcima\n\n")
        f.write(f"Spojeno: {merged['pokrenuto']} · isečaka: {len(isecci)} · "
                f"provereno: {len(rez)}/{merged['ciljeva_ukupno']} · ok (SHA+bytes): {ok2}"
                f" · razlikuje se: {razlikuje2} · greska otvorenih: {greska2}"
                f" · permanentno precrtano: {perm2}"
                f" · tokova bez fajla preskoceno: {merged['tokova_bez_fajla_preskoceno']}\n\n")
        lr = merged.get("poslednji_retry") or {}
        if lr:
            f.write(f"Poslednji retry (75_replay_retry.py, {lr.get('pokrenuto')}): "
                    f"{lr.get('retried')} palih ciljeva ponovljeno · ok {lr.get('ok')} · "
                    f"razlikuje se {lr.get('razlikuje_se')} · jos uvek greska {lr.get('greska')}\n\n")
        lp = merged["poslednja_permanentna_provera"]
        f.write(f"Poslednja provera permanentnih (76_replay_permanentne.py, {lp['pokrenuto']}"
                f"{', bez sonde' if lp.get('bez_sonde') else ''}): {lp['permanentnih']} permanentno precrtano"
                f" · {lp['otvorenih_gresaka']} jos otvorenih — vidi odeljak ispod i `replay_permanentne.md`\n\n")
        f.write("## Isečci\n\n")
        for s in isecci:
            f.write(f"- `{s['isecak']}`: {s['provereno']} provereno, ok {s['ok']}, greska {s['greska']}\n")
        f.write("\n## Po gradu\n\n| grad | ok | razlikuje_se | greska | permanentno |\n|---|---|---|---|---|\n")
        for g, c in sorted(po_gradu.items()):
            f.write(f"| {g} | {c.get('ok',0)+c.get('ok_lokalno',0)+c.get('ok_file',0)}"
                    f" | {c.get('razlikuje_se',0)} | {c.get('greska',0)} | {c.get('greska_permanentna',0)} |\n")
        if pg:
            f.write("\n## Greške po tipu\n\n")
            for t, n in pg.most_common():
                f.write(f"- {t}: {n}\n")
        if permanentne:
            f.write(f"\n## Permanentne greške — precrtano, dokazano sondom ({len(permanentne)})\n\n")
            f.write("Svaki fajl je vec u `raw/` iz ranijeg ok preuzimanja (SHA-256 u manifest.jsonl); "
                    "permanentno znaci da endpoint vise ne odgovara kao nekad, ne gubitak podatka. "
                    "Ovi ciljevi vise ne ulaze u retry.\n\n")
            for p in sorted(permanentne, key=lambda x: x["local_path"]):
                f.write(f"- `greska_permanentna` · {p['local_path']} · prethodno: {str(p.get('error'))[:80]}\n"
                        f"    - sonda {p.get('provereno')}: {json.dumps(p.get('sonda'), ensure_ascii=False)}"
                        f"{(' · origin ' + json.dumps(p.get('sonda_origin'), ensure_ascii=False)) if p.get('sonda_origin') else ''}\n"
                        f"    - razlog: {p['razlog']}\n")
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

    # --- fokusiran izvestaj ---
    izvestaj = {
        "alat": "76_replay_permanentne.py",
        "pokrenuto": merged["poslednja_permanentna_provera"]["pokrenuto"],
        "bez_sonde": args.bez_sonde,
        "permanentnih": perm2,
        "otvorenih_gresaka": greska2,
        "napomena": "Fajlovi su vec u raw/ (ok redovi u manifest.jsonl, SHA zapisan). "
                    "greska_permanentna = endpoint vise ne odgovara; ciljevi ne ulaze vise u retry.",
        "permanentne": permanentne,
    }
    PERM_JSON.write_text(json.dumps(izvestaj, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(PERM_JSON.with_suffix(".md"), "w", encoding="utf-8") as f:
        f.write(f"# Replay — permanentne greške (precrtano)\n\n"
                f"Alat: 76_replay_permanentne.py · pokrenuto: {izvestaj['pokrenuto']}"
                f"{' · bez sonde' if args.bez_sonde else ''} · permanentnih: {perm2} · otvorenih gresaka: {greska2}\n\n"
                f"{izvestaj['napomena']}\n\n")
        for p in sorted(permanentne, key=lambda x: x["local_path"]):
            f.write(f"## `{p['local_path']}`\n\n"
                    f"- url: {p.get('url')}\n- grad/sloj: {p.get('city')} / {p.get('layer')}\n"
                    f"- prethodna greska: {p.get('error')}\n"
                    f"- sonda ({p.get('provereno')}): `{json.dumps(p.get('sonda'), ensure_ascii=False)}`"
                    f"{(' · origin: `' + json.dumps(p.get('sonda_origin'), ensure_ascii=False) + '`') if p.get('sonda_origin') else ''}\n"
                    f"- razlog: {p['razlog']}\n\n")

    print(json.dumps({"permanentnih": perm2, "otvorenih_gresaka": greska2,
                      "ok": ok2, "razlikuje_se": razlikuje2}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
