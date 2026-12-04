"""60 - F3n krug 27 (2026-12-04): Novi Pazar javne nabavke - sonda izvora (bez preuzimanja velikih fajlova).
Pitanje: postoji li otvoren, ponovljiv izvor nabavki Grada Novog Pazara / srpskih naručilaca (docs/06 §3.1: UJN 401, data.gov.rs 0 skupova)?
Koraci: (1) data.gov.rs API pretraga q=<izraz> latinica+cirilica, (2) skupovi organizacije Grada Novog Pazara (ORG iz 53),
(3) UJN/Portal javnih nabavki adrese - samo status i prvi bajtovi. Izlaz: curated/analysis/novi_pazar_nabavke_sonda.json.
Pokretanje: python 60_novi_pazar_nabavke_probe.py"""
import json, sys, time, urllib.parse, urllib.request
from _paths import DB_DIR

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
H = {"User-Agent": "Mozilla/5.0"}
ORG = "5c8124e3cbe3c8656e50603d"
IZRAZI = ["javne nabavke", "javnim nabavkama", "nabavke", "набавке", "јавне набавке", "јавних набавки", "ugovori o javnim nabavkama",
          "plan javnih nabavki", "portal javnih nabavki", "Novi Pazar nabavke", "Нови Пазар набавке", "public procurement Serbia"]
UJN = ["https://jnportal.ujn.gov.rs/", "https://jnportal.ujn.gov.rs/open-data", "https://portal.ujn.gov.rs/",
       "https://jnportal.ujn.gov.rs/api/", "https://data.gov.rs/sr/organizations/uprava-za-javne-nabavke/",
       "https://data.gov.rs/api/1/organizations/?q=javne+nabavke", "https://ujn.gov.rs/"]


def get(u, n=40):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=n)
        b = r.read(4000)
        return r.status, r.headers.get("Content-Type", ""), b
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Type", "") if e.headers else "", b""
    except Exception as e:
        return None, type(e).__name__ + ": " + str(e)[:120], b""


def api(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=40))


def main():
    out = {"datum": "2026-12-04", "pretrage": {}, "org_np": [], "ujn": {}}
    vidjeni = {}
    for q in IZRAZI:
        try:
            r = api("https://data.gov.rs/api/1/datasets/?page_size=50&q=" + urllib.parse.quote(q))
        except Exception as e:
            out["pretrage"][q] = {"greska": str(e)[:150]}
            continue
        out["pretrage"][q] = {"ukupno": r.get("total"), "prvih": [d["title"][:90] for d in r["data"][:8]]}
        for d in r["data"]:
            vidjeni[d["id"]] = d
        time.sleep(0.5)
    # skupovi organizacije Novi Pazar
    p = 1
    while True:
        r = api(f"https://data.gov.rs/api/1/datasets/?organization={ORG}&page_size=100&page={p}")
        for d in r["data"]:
            out["org_np"].append({"id": d["id"], "title": d["title"], "license": d.get("license"),
                                  "formati": sorted({x["format"] for x in d["resources"]})})
        if not r.get("next_page"):
            break
        p += 1
    kljuc = ("набавк", "nabavk", "ugovor", "уговор", "tender", "procure")
    out["org_np_nabavke"] = [d for d in out["org_np"] if any(k in d["title"].lower() for k in kljuc)]
    out["pogodaka_nabavke_u_pretragama"] = [
        {"id": d["id"], "title": d["title"][:110], "org": (d.get("organization") or {}).get("name"), "license": d.get("license"),
         "formati": sorted({x["format"] for x in d["resources"]}), "n_res": len(d["resources"])}
        for d in vidjeni.values() if any(k in d["title"].lower() for k in kljuc)]
    for u in UJN:
        s, ct, b = get(u)
        out["ujn"][u] = {"status": s, "ct": ct[:80], "pocetak": b[:160].decode("utf-8", "replace") if b else ""}
        time.sleep(0.5)
    dst = DB_DIR / "curated/analysis/novi_pazar_nabavke_sonda.json"
    dst.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"pretrage": {k: v.get("ukupno", v) for k, v in out["pretrage"].items()},
                      "np_skupova": len(out["org_np"]), "np_nabavke": len(out["org_np_nabavke"]),
                      "pogodaka": len(out["pogodaka_nabavke_u_pretragama"]),
                      "ujn": {k: v["status"] for k, v in out["ujn"].items()}}, ensure_ascii=False, indent=1))


main()
