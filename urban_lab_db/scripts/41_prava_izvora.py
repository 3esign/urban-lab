"""41 - registar prava izvora: spaja curated/analysis/prava_izvora.json sa hostovima iz manifest.jsonl
i pise docs/07_PRAVA_IZVORA.md. Samo cita manifest; nista ne preuzima.
Host bez zapisa u registru ostaje 'nije proveren' - nikad se ne pretpostavlja licenca."""
import json, collections
from urllib.parse import urlparse
from _paths import DB_DIR

reg = json.loads((DB_DIR / "curated/analysis/prava_izvora.json").read_text(encoding="utf-8"))
pokriveno = set()
for z in reg["izvori"]:
    for h in z["host"].split(";"):
        pokriveno.add(h.strip().split(" ")[0])
hosts = collections.defaultdict(lambda: [0, 0])
for l in (DB_DIR / "manifest.jsonl").read_text(encoding="utf-8").splitlines():
    r = json.loads(l)
    if r.get("ok"):
        h = urlparse(r["url"]).netloc.lower()
        if not h:
            h = "raw"  # file:// i lokalno: redovi -> lokalno izvedeni fajlovi, zapis 'raw'
        hosts[h][0] += 1
        hosts[h][1] += r.get("bytes") or 0
# zrcala Overpass i maps.mail.ru pokriva OSM zapis
alias = {"maps.mail.ru": "download.geofabrik.de", "overpass.kumi.systems": "download.geofabrik.de",
         "overpass-api.de": "download.geofabrik.de", "lz4.overpass-api.de": "download.geofabrik.de",
         "overpass.private.coffee": "download.geofabrik.de",
         "github.com": "www.geoboundaries.org"}
nepokriveni = {h: v for h, v in hosts.items() if h not in pokriveno and alias.get(h) not in pokriveno}
potv = [z for z in reg["izvori"] if z["status"] == "potvrdjeno"]
bl = [z for z in reg["izvori"] if z["status"] == "procitano-bez-licence"]
nep = [z for z in reg["izvori"] if z["status"] not in ("potvrdjeno", "procitano-bez-licence")]
out = ["# Urban Lab - prava izvora (generisano)", "",
       "Generisano skriptom `scripts/41_prava_izvora.py` iz `curated/analysis/prava_izvora.json` i `manifest.jsonl`. Ne uredjuje se rucno - dopuni JSON.", "",
       "## Zbir", "", "| Mera | Vrednost |", "|---|---:|",
       f"| Hostova sa uspesnim preuzimanjem | {len(hosts)} |",
       f"| Zapisa u registru | {len(reg['izvori'])} |",
       f"| od toga potvrdjeno na izvoru | {len(potv)} |",
       f"| od toga procitano, bez licence (podrazumevano autorsko pravo) | {len(bl)} |",
       f"| od toga nepotvrdjeno (nije citano) | {len(nep)} |",
       f"| Hostova bez ikakvog zapisa (nije proveren) | {len(nepokriveni)} |", "",
       "## Potvrdjeno", ""]
for z in potv:
    out += [f"### {z['izvor']}", f"- Host: `{z['host']}`", f"- Licenca: **{z['licenca']}**", f"- Uslovi: {z['uslovi']}",
            f"- Posledica: {z['posledica']}", f"- Dokaz: {z['dokaz_url']} ({z['provereno']})", ""]
out += ["## Procitano, bez licence (izvor procitan, dozvola ne postoji - pisani upit: docs/08)", ""]
for z in bl:
    out += [f"### {z['izvor']}", f"- Host: `{z['host']}`", f"- Stanje: {z['uslovi']}", f"- Posledica: {z['posledica']}", ""]
out += ["## Nepotvrdjeno (zapis postoji, uslov nije procitan)", ""]
for z in nep:
    out += [f"### {z['izvor']}", f"- Host: `{z['host']}`", f"- Stanje: {z['uslovi']}", f"- Posledica: {z['posledica']}", ""]
out += ["## Hostovi bez zapisa - sledeci za proveru (po broju fajlova)", "", "| Host | Fajlova | KB |", "|---|---:|---:|"]
for h, (n, b) in sorted(nepokriveni.items(), key=lambda x: (-x[1][0], x[0])):
    out.append(f"| {h} | {n} | {b // 1024} |")
# pokrovnost po slojevima (generise 77_prava_izvora_slojevi.py)
slojevi_path = DB_DIR / "curated/analysis/prava_izvora_slojevi.json"
if slojevi_path.exists():
    sl = json.loads(slojevi_path.read_text(encoding="utf-8"))
    m = sl["meta"]
    out += ["", "## Pokrovnost po slojevima (manifest.jsonl, ok redovi)", "",
            f"Generisano skriptom `scripts/77_prava_izvora_slojevi.py` ({m['generisano'][:10]}): "
            f"**{m['slojeva_pokriveno']}/{m['slojeva_ukupno']} slojeva pokriveno** zapisom u registru iznad. "
            "Status sloja je najlosiji status njegovih hostova; 'nepokriveno' znaci da bar jedan host nema zapis - "
            "licenca se nikad ne pretpostavlja. Redovi bez http(s) url (file://, lokalno:) idu na zapis `raw`.", "",
            "| Sloj | Fajlova | KB | Hostovi | Status | Licenca (kratko) |", "|---|---:|---:|---|---|---|"]
    for s in sl["slojevi"]:
        lic = (s.get("licenca") or "").split("(")[0].strip()
        if len(lic) > 60:
            lic = lic[:57] + "..."
        hs = ", ".join(f"`{h}`" for h in s["hostovi"])
        out.append(f"| {s['sloj']} | {s['fajlova']} | {s['bajtova'] // 1024} | {hs} | {s['status']} | {lic} |")
(DB_DIR / "docs/07_PRAVA_IZVORA.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print(json.dumps({"hostova": len(hosts), "potvrdjeno": len(potv), "procitano_bez_licence": len(bl), "nepotvrdjeno": len(nep), "bez_zapisa": len(nepokriveni),
                  "slojeva_pokriveno": sl["meta"]["slojeva_pokriveno"] if slojevi_path.exists() else None}))
