"""68 - F3n krug 31 (2026-12-04): Novi Pazar UGOVORENE VREDNOSTI - drugi izvori (sonda izvora 2).
Krug 31 sonda (66) pokazala: data.gov.rs ima samo OGLASE (skup 58ac73db, org Kancalarija za javne
nabavke); pretrage za 'ugovor' na data.gov.rs = 0; jnportal.ujn.gov.rs/ugovori je ASP.NET WebForms
(POST + __VIEWSTATE), api endpointe vraca 401.

Ova skripta sondira:
(1) data.gov.rs package_search sa ciriniznim i latincnim upitima (ugovor, zakljuceni ugovori,
    javne nabavke, novi pazar) - mozda neki drugi org objavljuje ugovore;
(2) data.gov.rs organization_list q=pazar / novi pazar - organizacije koje mozda imaju skupove;
(3) sajt Grada Novog Pazara (gradnovipazar.rs.ba) - stranica Javne nabavke, registar
    zakljucenih ugovora (cesto excel/pdf po godinama);
(4) jnportal GET varijante pretrage (ako postoji query-string pretraga mimo WebForms POST-a).

Izlaz: raw/novi_pazar/ugovori_sonda2/* (html/json snimci) + curated/analysis/novi_pazar_ugovori_sonda2.json
Pokretanje: python 68_novi_pazar_ugovori_izvori.py"""
import json, re, sys, urllib.parse, urllib.request
from pathlib import Path

from _paths import DB_DIR, rel
from common_net import append_manifest, sha256_file

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
     "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
     "Accept-Language": "sr,en;q=0.8"}
OUT = DB_DIR / "raw" / "novi_pazar" / "ugovori_sonda2"
OUT.mkdir(parents=True, exist_ok=True)
SONDA = DB_DIR / "curated" / "analysis" / "novi_pazar_ugovori_sonda2.json"


def get(u, n=25):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=n)
        return r.status, r.read(), r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, b"", u
    except Exception as e:
        return None, str(e).encode(), u


def api(u, n=25):
    s, b, _ = get(u, n)
    if s == 200:
        try:
            return json.loads(b.decode("utf-8"))
        except Exception:
            return None
    return None


def snimi(name, data: bytes, url, ok=True):
    p = OUT / name
    p.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
    if ok and data:
        append_manifest({
            "ok": True, "city": "novi_pazar", "layer": "nabavke_ugovori_sonda2",
            "source_name": "sonda izvora ugovora 68: " + url[:120],
            "url": url, "http_status": 200, "bytes": p.stat().st_size,
            "sha256": sha256_file(p), "local_path": rel(p),
        })
    return p


def main():
    out = {"datum": "2026-12-04", "datagov_pretrage": {}, "datagov_org": [], "grad_np": {}, "jnportal_get": {}}

    # (1) data.gov.rs pretrage
    upiti = ["уговор", "уговори", "закључени уговори", "javne nabavke ugovori", "novi pazar",
             "регистар уговора", "registar ugovora"]
    for q in upiti:
        u = "https://data.gov.rs/api/3/action/package_search?q=" + urllib.parse.quote(q) + "&rows=20"
        d = api(u)
        if d and d.get("success"):
            r = d["result"]
            out["datagov_pretrage"][q] = {
                "ukupno": r.get("count"),
                "prvih": [{"name": p.get("name"), "title": (p.get("title") or "")[:80],
                           "org": ((p.get("organization") or {}).get("name") or "")} for p in r.get("results", [])[:12]],
            }
        else:
            out["datagov_pretrage"][q] = {"greska": "api neuspesan"}

    # (2) organizacije sa 'pazar' u imenu
    d = api("https://data.gov.rs/api/3/action/organization_list?q=pazar")
    if d and d.get("success"):
        out["datagov_org"] = d["result"][:20]
    for org in (out["datagov_org"] or [])[:6]:
        dd = api(f"https://data.gov.rs/api/3/action/organization_show?id={urllib.parse.quote(org)}")
        if dd and dd.get("success"):
            pkgs = [p.get("name") for p in (dd["result"].get("packages") or [])]
            out.setdefault("datagov_org_skupovi", {})[org] = pkgs

    # (3) sajt Grada Novog Pazara
    for base in ["https://gradnovipazar.rs.ba", "https://www.gradnovipazar.rs.ba", "http://gradnovipazar.rs.ba"]:
        s, b, final = get(base + "/", 20)
        if s == 200:
            out["grad_np"]["naslovna"] = {"base": base, "final": final, "bytes": len(b)}
            html = b.decode("utf-8", "replace")
            snimi("grad_np_naslovna.html", b, final)
            linkovi = re.findall(r'href="([^"]+)"[^>]*>([^<]{0,60})<', html, re.I)
            out["grad_np"]["linkovi_nabavke"] = [
                {"href": h, "tekst": t.strip()} for h, t in linkovi
                if re.search(r"nabavk|ugovor|javn", t + h, re.I)][:25]
            # prati linkove ka nabavkama (1 nivo)
            for h, t in linkovi:
                if re.search(r"nabavk", t + h, re.I) and h.startswith("/"):
                    u2 = base + h
                    s2, b2, f2 = get(u2, 20)
                    if s2 == 200:
                        snimi("grad_np_nabavke.html", b2, f2)
                        h2 = b2.decode("utf-8", "replace")
                        l2 = re.findall(r'href="([^"]+)"[^>]*>([^<]{0,80})<', h2, re.I)
                        out["grad_np"]["nabavke_stranica"] = {
                            "url": f2,
                            "linkovi_ugovori": [{"href": hh, "tekst": tt.strip()} for hh, tt in l2
                                                if re.search(r"ugovor|registar|zakljuc", tt + hh, re.I)][:30],
                            "svi_linkovi_broj": len(l2),
                        }
                        # prati i linkove sa 'ugovor' na toj stranici (jos 1 nivo)
                        for hh, tt in l2:
                            if re.search(r"ugovor|registar", tt + hh, re.I):
                                uu = hh if hh.startswith("http") else base + hh
                                s3, b3, f3 = get(uu, 20)
                                if s3 == 200:
                                    ext = uu.split("?")[0].split("#")[0]
                                    ext = ext[ext.rfind("/"):].lstrip("/") or "stranica.html"
                                    if not re.search(r"\.(html?|aspx?|php)", ext, re.I):
                                        ext += ".html"
                                    snimi("grad_np_" + ext.replace("/", "_")[:80], b3, f3)
                                    out["grad_np"].setdefault("ugovori_stranice", []).append({"url": f3, "bytes": len(b3)})
                    break
            break
        else:
            out["grad_np"]["naslovna"] = {"base": base, "status": s}

    # (4) jnportal GET varijante
    for u in [
        "https://jnportal.ujn.gov.rs/ugovori?search=Novi+Pazar",
        "https://jnportal.ujn.gov.rs/ugovori?narucilac=Novi+Pazar",
        "https://jnportal.ujn.gov.rs/pretraga-ugovora",
        "https://jnportal.ujn.gov.rs/api/ugovori?narucilac=Novi+Pazar",
        "https://jnportal.ujn.gov.rs/izvestaji",
        "https://jnportal.ujn.gov.rs/opendata",
    ]:
        s, b, f = get(u, 15)
        out["jnportal_get"][u] = {"status": s, "bytes": len(b)}
        if s == 200 and b:
            snimi("jnportal_" + u.split("jnportal.ujn.gov.rs/")[1].replace("/", "_").replace("?", "_")[:60] + ".html", b, f)

    SONDA.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: (len(v) if isinstance(v, (list, dict)) else v) for k, v in out.items()}, ensure_ascii=False))
    print("SONDA:", SONDA)


if __name__ == "__main__":
    main()
