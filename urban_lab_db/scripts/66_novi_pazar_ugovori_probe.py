"""66 - F3n krug 31 (2026-12-04): Novi Pazar UGOVORENE VREDNOSTI javnih nabavki - sonda izvora.
Krug 28 (62) je brojao OGLASE (854, bez vrednosti). Pitanje ovog kruga: gde su UGOVORI sa
ugovorenom cenom za narucioca Grad Novi Pazar?
(1) data.gov.rs: organizacija Kancalarija za javne nabavke (iz skupa oglasa 58ac73db) - svi skupovi,
    trazi se skup 'Podaci iz Ugovora o javnim nabavkama sa Portala javnih nabavki' ili slicno;
(2) data.gov.rs pretraga q=ugovor/уговор javnih nabavki;
(3) jnportal.ujn.gov.rs direktno - open data putanje (OpenD, /open-data, /api) samo status.
Izlaz: curated/analysis/novi_pazar_ugovori_sonda.json.
Pokretanje: python 66_novi_pazar_ugovori_probe.py"""
import json, sys, time, urllib.parse, urllib.request
from _paths import DB_DIR

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"}
OGLASI_SKUP = "58ac73dbcbe3c810aa69cd4d"


def api(u, n=40):
    r = urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=n)
    return json.load(r)


def get(u, n=30, nb=3000):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=n)
        return r.status, r.headers.get("Content-Type", ""), r.read(nb)
    except urllib.error.HTTPError as e:
        return e.code, (e.headers.get("Content-Type", "") if e.headers else ""), b""
    except Exception as e:
        return None, type(e).__name__ + ": " + str(e)[:120], b""


def main():
    out = {"datum": "2026-12-04", "org": {}, "skupovi_org": [], "pretrage": {}, "jnportal": {}}
    # (1) organizacija iz skupa oglasa
    try:
        d = api(f"https://data.gov.rs/api/1/datasets/{OGLASI_SKUP}")
        org = d.get("organization") or {}
        out["org"] = {"id": org.get("id"), "name": org.get("name"), "title": org.get("title")}
        oid = org.get("id")
        if oid:
            p = 1
            while True:
                r = api(f"https://data.gov.rs/api/1/datasets/?organization={oid}&page_size=100&page={p}")
                for dd in r["data"]:
                    out["skupovi_org"].append({
                        "id": dd["id"], "title": dd.get("title"), "license": dd.get("license"),
                        "formati": sorted({x.get("format", "") for x in dd.get("resources", [])}),
                        "n_res": len(dd.get("resources", [])),
                        "resursi": [{"url": x.get("url", "")[:160], "format": x.get("format"), "name": (x.get("name") or "")[:80]}
                                    for x in dd.get("resources", [])][:12],
                    })
                if not r.get("next_page"):
                    break
                p += 1
                time.sleep(0.4)
    except Exception as e:
        out["org"]["greska"] = str(e)[:200]
    # (2) pretrage
    for q in ["podaci iz ugovora o javnim nabavkama", "уговора о javним набавкама", "ugovori javnih nabavki portal",
              "уговори javних набавки", "OpenData ugovori", "opendata ugovori"]:
        try:
            r = api("https://data.gov.rs/api/1/datasets/?page_size=30&q=" + urllib.parse.quote(q))
            out["pretrage"][q] = {"ukupno": r.get("total"),
                                  "prvih": [{"id": dd["id"], "title": dd.get("title", "")[:110],
                                             "org": (dd.get("organization") or {}).get("name"),
                                             "license": dd.get("license"),
                                             "formati": sorted({x.get("format", "") for x in dd.get("resources", [])})}
                                           for dd in r["data"][:10]]}
        except Exception as e:
            out["pretrage"][q] = {"greska": str(e)[:150]}
        time.sleep(0.4)
    # (3) jnportal direktno
    for u in ["https://jnportal.ujn.gov.rs/OpenD/", "https://jnportal.ujn.gov.rs/open-data/",
              "https://jnportal.ujn.gov.rs/api/public/", "https://jnportal.ujn.gov.rs/api/opendata",
              "https://jnportal.ujn.gov.rs/OpenData/", "https://jnportal.ujn.gov.rs/ugovori",
              "https://jnportal.ujn.gov.rs/sr/open-data"]:
        s, ct, b = get(u)
        out["jnportal"][u] = {"status": s, "ct": ct[:60], "pocetak": b[:200].decode("utf-8", "replace") if b else ""}
        time.sleep(0.4)
    dst = DB_DIR / "curated/analysis/novi_pazar_ugovori_sonda.json"
    dst.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({
        "org": out["org"],
        "skupova_org": len(out["skupovi_org"]),
        "skupovi_ugovori": [s["title"][:90] for s in out["skupovi_org"] if "ugovor" in (s["title"] or "").lower() or "уговор" in (s["title"] or "").lower()],
        "pretrage_ukupno": {k: (v.get("ukupno") if isinstance(v, dict) else v) for k, v in out["pretrage"].items()},
        "jnportal_statusi": {k: v["status"] for k, v in out["jnportal"].items()},
    }, ensure_ascii=False, indent=1))


main()
