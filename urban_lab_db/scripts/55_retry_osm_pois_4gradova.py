"""Urban Lab — ponovni pokusaj OSM ekonomskih POI za 4 grada (Overpass je POST, pa ga 38_retry_failed.py ne moze ponoviti).
Isti upit i isti radijusi kao 04d_collect_osm_alt.py; razlika: Overpass UA ispravljen u common_net (406 -> 200),
duzi rok (timeout:90), redom ogledala (overpass-api.de, kumi.systems, maps.mail.ru, private.coffee).
Telo se proverava (JSON sa `elements`): ogledala vracaju HTTP 200 + HTML 'OSM3S runtime error', to je neuspeh, a ne preuzimanje.
Odrediste je isto (raw/<grad>/osm_economic_pois_<grad>.json); ako vec postoji (>2000 B) grad se preskace.
Pokretanje: python 55_retry_osm_pois_4gradova.py [grad ...]
"""
import json, sys, time, urllib.parse
from _paths import DB_DIR
from common_net import fetch_url, append_manifest, rel

MIRRORS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter",
           "https://maps.mail.ru/osm/tools/overpass/api/interpreter", "https://overpass.private.coffee/api/interpreter"]
TARGETS = [("travnik", "Travnik", 44.2264, 17.6658, 3500), ("novi_pazar", "Novi Pazar", 43.1367, 20.5122, 4000),
           ("sarajevo", "Sarajevo", 43.8590, 18.4290, 6500), ("zagreb", "Zagreb", 45.8131, 15.9775, 5500)]
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
izbor = set(sys.argv[1:])
for cid, cname, lat, lon, rad in TARGETS:
    if izbor and cid not in izbor: continue
    dest = DB_DIR / "raw" / cid / f"osm_economic_pois_{cid}.json"
    if dest.exists() and dest.stat().st_size > 2000:
        print(cid, "vec postoji", dest.stat().st_size); continue
    a = f"(around:{rad},{lat},{lon})"
    ql = (f'[out:json][timeout:90];\n(\n  node["shop"]{a};\n  node["office"]{a};\n  node["craft"]{a};\n'
          f'  node["amenity"~"^(restaurant|cafe|bar|fast_food|bank|atm|school|university|hospital|clinic|pharmacy|townhall|post_office|bus_station)$"]{a};\n'
          f'  node["tourism"~"^(hotel|hostel|museum)$"]{a};\n  node["railway"~"^(station|tram_stop)$"]{a};\n);\nout tags;')
    payload = urllib.parse.urlencode({"data": ql}).encode("utf-8")
    for ep in MIRRORS:
        r = fetch_url(ep, dest=None, save_manifest=False, city=cid, layer="osm_economic_pois",
                      source_name=f"OSM Overpass Economic POIs ({cname}, r={rad}m)", timeout=100,
                      headers={"Content-Type": "application/x-www-form-urlencoded"}, data=payload, retries=0)
        raw = r.pop("_bytes", None)
        n = None
        if r.get("ok") and raw:
            try: n = len(json.loads(raw.decode("utf-8"))["elements"])
            except Exception:
                r.update(ok=False, error="HTTP 200 ali telo nije JSON sa elements (OSM3S: " + raw.decode("utf-8", "replace").split("Error</strong>:")[-1].split("</p>")[0].strip()[:90] + ")")
                for k in ("bytes", "sha256", "final_url", "content_type"): r.pop(k, None)
        if r.get("ok") and n is not None:
            dest.parent.mkdir(parents=True, exist_ok=True); dest.write_bytes(raw)
            r["local_path"] = rel(dest)
            append_manifest(r)
            print(f"OK   {cid} {n} POI ({len(raw):,} B) {ep}", flush=True); break
        r["local_path"] = rel(dest); r["url"] = ep
        append_manifest(r)
        print(f"FAIL {cid} {ep} {r.get('error')}", flush=True); time.sleep(5)
    time.sleep(3)
