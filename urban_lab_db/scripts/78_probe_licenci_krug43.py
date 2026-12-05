"""78 - krug 43: sonde licenci za zapise 'procitano-bez-licence'.

Ideja: izvor moze biti bez licence na svom sajtu, ali ISTI podaci mogu biti
objavljeni pod otvorenom licencom na nacionalnom portalu otvorenih podataka
(data.gov.rs = platforma data.gouv.fr; licenca 'sodl' = Srpska otvorena dozvola
za podatke). Zato se za svaki zapis 'procitano-bez-licence' radi sonda:
  1. data.gov.rs API (datasets search + organization) - polje 'license' svakog skupa;
  2. direktne stranice izvora (/otvoreni-podaci, /uslovi-koristenja, /impressum, korijen).

Ako je izricita licenca nadjena (license polje u API-ju, ili CC/SODL/ODbL/'dozvola
za ponovnu upotrebu' u tekstu) -> status 'potvrdjeno'. Ako je nadjeno izricito
ogranicenje ('sva prava zadrzana', 'bez dozvole') ili nista -> ostaje
'procitano-bez-licence', a dokaz se dopunjava oznakom [F3n43 ...].
jnportal.ujn.gov.rs se preskace (kompletno proveren u krugu 42, bez licence,
robots Disallow, nije na data.gov.rs).

Izlaz:
  - azurira curated/analysis/prava_izvora.json (status/licenca/uslovi/dokaz_url/provereno)
  - curated/analysis/probe_licenci_krug43.json/.md (izvestaj svih sondi)
Pokretanje:
  python 78_probe_licenci_krug43.py               # sonde + azuriranje
  python 78_probe_licenci_krug43.py --bez-mreze   # samo izvestaj, bez izmena
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from _paths import DB_DIR

REG_PATH = DB_DIR / "curated" / "analysis" / "prava_izvora.json"
OUT_JSON = DB_DIR / "curated" / "analysis" / "probe_licenci_krug43.json"
OUT_MD = DB_DIR / "curated" / "analysis" / "probe_licenci_krug43.md"
DANAS = datetime.now(timezone.utc).date().isoformat()
OZN = "[F3n43 sonda " + DANAS + "]"

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
      "Accept": "text/html,application/json,*/*",
      "Accept-Language": "sr,en;q=0.9"}

# Sonde po hostu: (label, url, tip). Tip 'json' = API odgovor sa poljem license.
SONDE = {
    "www.novipazar.rs": [
        ("dgrs-datasets-q", "https://data.gov.rs/api/1/datasets/?q=novi%20pazar&page_size=100", "json"),
        ("dgrs-org-slug", "https://data.gov.rs/api/1/organizations/grad-novi-pazar/", "json"),
        ("dgrs-datasets-org", "https://data.gov.rs/api/1/datasets/?organization=grad-novi-pazar&page_size=100", "json"),
        ("dgrs-datasets-orgid", "https://data.gov.rs/api/1/datasets/?organization=5c8124e3cbe3c8656e50603d&page_size=100", "json"),
    ],
    "opcinatravnik.com.ba": [
        ("dgrs-datasets-q", "https://data.gov.rs/api/1/datasets/?q=travnik&page_size=30", "json"),
        ("otvoreni-podaci", "https://opcinatravnik.com.ba/otvoreni-podaci", "html"),
        ("uslovi", "https://opcinatravnik.com.ba/uslovi-koristenja", "html"),
        ("korijen", "https://opcinatravnik.com.ba/", "html"),
    ],
    "fzs.ba; www.fzs.ba": [
        ("dgrs-datasets-q", "https://data.gov.rs/api/1/datasets/?q=zavod%20za%20statistiku&page_size=30", "json"),
        ("otvoreni-podaci", "https://www.fzs.ba/otvoreni-podaci", "html"),
        ("korijen", "https://www.fzs.ba/", "html"),
    ],
    "mf.ks.gov.ba": [
        ("dgrs-datasets-q", "https://data.gov.rs/api/1/datasets/?q=kanton%20sarajevo&page_size=30", "json"),
        ("otvoreni-podaci", "https://mf.ks.gov.ba/otvoreni-podaci", "html"),
        ("korijen", "https://mf.ks.gov.ba/", "html"),
    ],
    "zpr.ks.gov.ba": [
        ("dgrs-datasets-q", "https://data.gov.rs/api/1/datasets/?q=kanton%20sarajevo&page_size=30", "json"),
        ("otvoreni-podaci", "https://zpr.ks.gov.ba/otvoreni-podaci", "html"),
        ("korijen", "https://zpr.ks.gov.ba/", "html"),
    ],
    "open.ejn.gov.ba": [
        ("dgrs-datasets-q", "https://data.gov.rs/api/1/datasets/?q=javne%20nabavke&page_size=30", "json"),
        ("swagger-info", "https://open.ejn.gov.ba/docs", "html"),
    ],
    "gis.stat.gov.rs": [
        ("opendata-korijen", "https://opendata.stat.gov.rs/", "html"),
        ("gis-rest-katalog", "https://gis.stat.gov.rs/server/rest/services?f=json", "json"),
        ("stat-korijen", "https://www.stat.gov.rs/sr-Latn/", "html"),
    ],
    "www.biznisinfo.ba": [
        ("uslovi", "https://www.biznisinfo.ba/uslovi-koristenja", "html"),
        ("o-nama", "https://www.biznisinfo.ba/o-nama", "html"),
        ("korijen", "https://www.biznisinfo.ba/", "html"),
    ],
    "tntportal.ba": [
        ("impressum", "https://tntportal.ba/impressum", "html"),
        ("uslovi", "https://tntportal.ba/uslovi-koristenja", "html"),
        ("korijen", "https://tntportal.ba/", "html"),
    ],
    "travnik-grad.info": [
        ("impressum", "https://travnik-grad.info/impressum", "html"),
        ("uslovi", "https://travnik-grad.info/uslovi", "html"),
        ("korijen", "https://travnik-grad.info/", "html"),
    ],
}
PREKOCI = {"jnportal.ujn.gov.rs"}  # kompletno proveren krug 42

# Rucne ispravke posle sondi (dokaz iznad samih sondi): www.novipazar.rs ima na
# data.gov.rs license='sodl' na 67/67 skupova, ALI to su budzeti 2019-2024 i drugi
# skupovi portala; budzet 2026 PDF preuzet sa www.novipazar.rs NIJE medju njima.
# Skupovi na data.gov.rs vec su pokriveni zapisom 'data.gov.rs' (potvrdjeno), pa
# zapis za sam sajt ostaje 'procitano-bez-licence' - bez precrtavanja dokaza.
ISPRAVKE = {
    "www.novipazar.rs": {
        "status": "procitano-bez-licence",
        "licenca": "nije nadjena na sajtu; budzeti 2019-2024 jesu na data.gov.rs pod licencom portala (sodl), budzet 2026 PDF nije",
        "napomena": ("[F3n43] ponovna sonda 2026-12-05: data.gov.rs API license='sodl' na 67/67 skupova "
                     "organizacije grad-novi-pazar (budzeti 2019-2024 medju njima); budzet 2026 PDF sa "
                     "www.novipazar.rs nije medju skupovima - preuzeti dokument ostaje bez licence; skupovi "
                     "na data.gov.rs vec pokriveni zapisom 'data.gov.rs' (potvrdjeno)."),
    },
}

POZ_RE = re.compile(r"(?i)(creative commons|cc-by|cc by|cc0|odbl|sodl|licence ouverte|lov2|"
                    r"open data licen[cs]e|open government licen[cs]e|otvorena dozvola|"
                    r"dozvola (za )?ponovn\w+ upotrebu|dozvoljen\w+ .*upotreba podatka)")
NEG_RE = re.compile(r"(?i)(sva prava (zadrzana|pridrzana)|all rights reserved|zabranjen\w+ .*prenos|"
                    r"bez pisane dozvole|bez prethodne dozvole)")
# lažni pozitivi iz CSS/JS koda (npr. 'cc0' u hex boji): licenca mora biti u
# vidljivom tekstu i u istom prozoru mora stajati 'licen' ili 'dozvol'
SCRIPT_STYLE_RE = re.compile(r"(?is)<(script|style)\b.*?</\1>")
KONTXT_RE = re.compile(r"(?i)(licen|dozvol)")


def cisti_html(body):
    return SCRIPT_STYLE_RE.sub(" ", body)


def get(url, timeout=10, max_bytes=400_000):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(max_bytes).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        try:
            return e.code, e.read(2000).decode("utf-8", "replace")
        except Exception:
            return e.code, ""
    except Exception as e:
        return "ERR", str(e)[:120]


def analizuj_json(body):
    """Vraca (license_counter, ukupno_skupova, org_naziv) iz data.gouv.fr API odgovora."""
    try:
        d = json.loads(body)
    except Exception:
        return None, 0, ""
    data = d.get("data")
    if isinstance(data, list):  # datasets search
        lic = Counter(str(x.get("license")) for x in data)
        orgs = Counter()
        for x in data:
            o = x.get("organization")
            if isinstance(o, dict):
                orgs[o.get("name") or o.get("id") or ""] += 1
            elif o:
                orgs[str(o)] += 1
        return lic, len(data), "; ".join(f"{k} ({v})" for k, v in orgs.most_common(3))
    if isinstance(d, dict) and "package_count" in d:  # organization_show
        return Counter(), int(d.get("package_count") or 0), str(d.get("title") or d.get("name") or "")
    return Counter(), 0, ""


def snippet(body, rx, width=140):
    m = rx.search(body)
    if not m:
        return ""
    i = m.start()
    return re.sub(r"\s+", " ", body[max(0, i - 60):i + width]).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bez-mreze", action="store_true")
    args = ap.parse_args()

    reg = json.loads(REG_PATH.read_text(encoding="utf-8"))
    ciljevi = [z for z in reg["izvori"] if z["status"] == "procitano-bez-licence" and z["host"] not in PREKOCI]
    izvestaj = {"generisano": datetime.now(timezone.utc).isoformat(), "krug": "F3n43", "bez_mreze": args.bez_mreze,
                "sonde": [], "promene": []}

    for z in ciljevi:
        host = z["host"]
        nalaz_lic, nalaz_neg, dokazi = [], [], []
        for label, url, tip in SONDE.get(host, []):
            if args.bez_mreze:
                continue
            s, b = get(url)
            rec = {"host": host, "label": label, "url": url, "status": s, "bytes": len(b)}
            if s == 200 and tip == "json":
                lic, n, org = analizuj_json(b)
                if lic is not None and n:
                    rec["skupova"] = n
                    rec["licence"] = dict(lic.most_common(6))
                    rec["organizacije"] = org
                    for k, v in lic.items():
                        if k and k.lower() not in ("none", "null", ""):
                            nalaz_lic.append(f"{url} -> license={k} na {v}/{n} skupova")
                elif n:
                    rec["skupova"] = n
                    rec["organizacije"] = org
            elif s == 200:
                vidljiv = cisti_html(b)
                for m in POZ_RE.finditer(vidljiv):
                    prozor = vidljiv[max(0, m.start() - 200):m.end() + 200]
                    if KONTXT_RE.search(prozor):
                        p = snippet(vidljiv, POZ_RE)
                        rec["poz"] = p[:200]
                        nalaz_lic.append(f"{url} :: {p[:120]}")
                        break
                n = snippet(vidljiv, NEG_RE)
                if n:
                    rec["neg"] = n[:200]
                    nalaz_neg.append(f"{url} :: {n[:120]}")
            izvestaj["sonde"].append(rec)
            dokazi.append(url)

        if args.bez_mreze:
            continue
        # odluka
        if nalaz_lic:
            z["status"] = "potvrdjeno"
            z["licenca"] = "Otvorena licenca potvrdjena preko portala otvorenih podataka: " + " | ".join(nalaz_lic[:3])
            z["uslovi"] += " " + OZN + " Nadjena izricita licenca: " + " | ".join(nalaz_lic[:2])
            z["posledica"] += " [F3n43] Ponovna upotreba dozvoljena pod navedenom licencom uz navodjenje izvora."
        else:
            if nalaz_neg:
                z["uslovi"] += " " + OZN + " Ponovo sondirano; nadjeno izricito ogranicenje ili bez licence: " + " | ".join(nalaz_neg[:2])
            else:
                z["uslovi"] += " " + OZN + " Ponovo sondirano (" + str(len(dokazi)) + " URL-ova); izricita licenca nije nadjena - ostaje podrazumevano autorsko pravo."
        if dokazi:
            z["dokaz_url"] = (z.get("dokaz_url") or "") + " ; " + " ; ".join(dokazi)
        z["provereno"] = DANAS + " (krug 43)"
        if host in ISPRAVKE:
            z["status"] = ISPRAVKE[host]["status"]
            z["licenca"] = ISPRAVKE[host]["licenca"]
            z["uslovi"] += " " + ISPRAVKE[host]["napomena"]
        izvestaj["promene"].append({"host": host, "status": z["status"], "licenca": z["licenca"][:160]})

    if not args.bez_mreze:
        REG_PATH.write_text(json.dumps(reg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    OUT_JSON.write_text(json.dumps(izvestaj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    potv = [z for z in reg["izvori"] if z["status"] == "potvrdjeno"]
    bl = [z for z in reg["izvori"] if z["status"] == "procitano-bez-licence"]
    md = ["# Sonde licenci - krug 43 (F3n43, " + DANAS + ")", "",
          "Alat `scripts/78_probe_licenci_krug43.py`. Cilj: za zapise 'procitano-bez-licence' potraziti izricitu licencu "
          "preko portala otvorenih podataka (data.gov.rs) i direktnih stranica izvora.", "",
          f"Zapisa u registru: {len(reg['izvori'])} | potvrdjeno: {len(potv)} | procitano-bez-licence: {len(bl)}", "",
          "## Promene statusa", "", "| Host | Novi status | Licenca |", "|---|---|---|"]
    for p in izvestaj["promene"]:
        md.append(f"| {p['host']} | {p['status']} | {p['licenca']} |")
    md += ["", "## Sonde", "", "| Host | Sonda | Status | Nalaz |", "|---|---|---|---|"]
    for r in izvestaj["sonde"]:
        nalaz = r.get("licence") or r.get("poz") or r.get("neg") or (f"skupova: {r['skupova']}" if r.get("skupova") else "")
        md.append(f"| {r['host']} | {r['label']} `{r['url'][:70]}` | {r['status']} | {str(nalaz)[:180]} |")
    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps({"sonde": len(izvestaj["sonde"]), "promene": izvestaj["promene"],
                      "potvrdjeno": len(potv), "bez_licence": len(bl)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
