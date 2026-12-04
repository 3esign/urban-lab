"""42 - licenca po skupu za data.zagreb.hr: package_show za svaki skup ciji je fajl u manifest.jsonl,
plus license_list sa data.zagreb.hr i data.gov.hr (da se vidi sta znaci 'open-license').
Pise curated/analysis/zagreb_licence_po_skupu.json. Samo cita manifest + GET na CKAN API; ne menja manifest."""
import json, re, time, urllib.request, collections
from urllib.parse import urlparse
from _paths import DB_DIR

UA = {"User-Agent": "UrbanLab-research/1.0 (nastava, Univerzitet u Travniku)"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
        return json.loads(r.read().decode("utf-8"))


skupovi = collections.OrderedDict()
for l in (DB_DIR / "manifest.jsonl").read_text(encoding="utf-8").splitlines():
    r = json.loads(l)
    if not r.get("ok") or urlparse(r["url"]).netloc != "data.zagreb.hr":
        continue
    m = re.search(r"/dataset/([0-9a-f-]{36})/", r["url"])
    if m:
        skupovi.setdefault(m.group(1), []).append(r["url"].rsplit("/", 1)[-1])

out = {"provereno": time.strftime("%Y-%m-%d"), "skupova": len(skupovi), "skupovi": [], "greske": []}
for sid, fajlovi in skupovi.items():
    try:
        p = get(f"https://data.zagreb.hr/api/3/action/package_show?id={sid}")["result"]
        out["skupovi"].append({"id": sid, "naslov": p.get("title"), "license_id": p.get("license_id"),
                               "license_title": p.get("license_title"), "license_url": p.get("license_url"),
                               "organizacija": (p.get("organization") or {}).get("title"),
                               "fajlova_u_manifestu": len(fajlovi), "fajlovi": fajlovi})
    except Exception as e:
        out["greske"].append({"id": sid, "greska": repr(e), "fajlovi": fajlovi})
    time.sleep(0.5)
for ime, base in (("zagreb", "https://data.zagreb.hr/api/3/action/license_list"),
                  ("gov_hr", "https://data.gov.hr/ckan/api/3/action/license_list")):
    try:
        out["license_list_" + ime] = [{k: x.get(k) for k in ("id", "title", "url")} for x in get(base)["result"]]
    except Exception as e:
        out["greske"].append({"license_list": ime, "greska": repr(e)})
(DB_DIR / "curated/analysis/zagreb_licence_po_skupu.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
zbir = collections.Counter((s["license_id"], s["license_title"], s["license_url"]) for s in out["skupovi"])
print(json.dumps({"skupova": len(skupovi), "ok": len(out["skupovi"]), "greske": len(out["greske"]),
                  "licence": [{"id": k[0], "title": k[1], "url": k[2], "skupova": v} for k, v in zbir.items()]},
                 ensure_ascii=False, indent=1))
