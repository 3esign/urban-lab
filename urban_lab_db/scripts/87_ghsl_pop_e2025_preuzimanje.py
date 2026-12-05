"""87 - K59 (svezi krug 35, 2026-12-05): preuzimanje GHSL R2023A — GHS_POP_E2025 (epoch 2025),
rezolucija 30 ark-sekundi, EPSG:4326 — tiklova koji pokrivaju pet gradova Urban Lab-a.

Otvoreno pitanje 1 iz literatura/10 (teza 3/8, "dozivljena gustina", Bertaudova hipoteza):
potreban je GHSL R2023A za sve gradove da bi se izmerili gradijenti gustine.

Izvor: JRC GHSL Data Package 2023 (R2023A), proizvod
  GHS_POP_E2025_GLOBE_R2023A_4326_30ss, verzija V1-0, javni FTP:
  https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_POP_GLOBE_R2023A/GHS_POP_E2025_GLOBE_R2023A_4326_30ss/V1-0/
Mreza tiklova (provereno 2026-12-05 citanjem rasterskih granica):
  red 5 = lat 39.0996..49.0996 (pokriva sve gradove: BG 44.8, ZG 45.8, SA 43.9, NP 43.1, TR 44.2),
  kolona 20 = lon 9.992..19.992 (ZG, SA, TR), kolona 21 = lon 19.992..29.992 (BG, NP).
  Rezolucija tikla: 1/120 stepena (~30"), float64, bez nodata (negativne vrednosti = nema podataka).

Preuzimanje (idempotentno — postojeci fajl sa istim SHA se ne skida ponovo, ali red u manifestu
mora da postoji):
  - tiles/GHS_POP_E2025_GLOBE_R2023A_4326_30ss_V1_0_R5_C20.zip -> raw/common/ghsl/
  - tiles/GHS_POP_E2025_GLOBE_R2023A_4326_30ss_V1_0_R5_C21.zip -> raw/common/ghsl/
  - copyright.txt (licenca GHSL, CC BY 4.0)                     -> raw/common/ghsl/
Svaki preuzeti fajl dobija red u manifest.jsonl (layer "ghsl_pop_e2025_30ss", city "common").
.tif se NE ekstrahuje u raw/ — skripta 88 cita raster direktno iz zip-a (zip ostaje jedini artefakt).

Izlaz: urban_lab_db/raw/common/ghsl/*.zip + copyright.txt, novi redovi u manifest.jsonl.
Pokretanje: python 87_ghsl_pop_e2025_preuzimanje.py   (iz scripts/)
"""

import json
import sys
from pathlib import Path

from _paths import DB_DIR, rel
from common_net import MANIFEST_PATH, append_manifest, fetch_url, sha256_file

GHSL = DB_DIR / "raw" / "common" / "ghsl"
GHSL.mkdir(parents=True, exist_ok=True)

BASE = (
    "https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/"
    "GHS_POP_GLOBE_R2023A/GHS_POP_E2025_GLOBE_R2023A_4326_30ss/V1-0"
)
LAYER = "ghsl_pop_e2025_30ss"

TARGETS = [
    (
        f"{BASE}/tiles/GHS_POP_E2025_GLOBE_R2023A_4326_30ss_V1_0_R5_C20.zip",
        GHSL / "GHS_POP_E2025_GLOBE_R2023A_4326_30ss_V1_0_R5_C20.zip",
        "GHSL R2023A GHS_POP_E2025 30ss tikl R5_C20 (lat 39.1-49.1, lon 10.0-20.0) — ZG/SA/TR + zapadni BG",
    ),
    (
        f"{BASE}/tiles/GHS_POP_E2025_GLOBE_R2023A_4326_30ss_V1_0_R5_C21.zip",
        GHSL / "GHS_POP_E2025_GLOBE_R2023A_4326_30ss_V1_0_R5_C21.zip",
        "GHSL R2023A GHS_POP_E2025 30ss tikl R5_C21 (lat 39.1-49.1, lon 20.0-30.0) — BG/NP",
    ),
    (
        f"{BASE}/copyright.txt",
        GHSL / "copyright.txt",
        "GHSL Data Package 2023 — licenca i uslovi (CC BY 4.0), JRC",
    ),
]


def manifest_has_ok(local_path: str, url: str) -> bool:
    try:
        with open(MANIFEST_PATH, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if rec.get("ok") and rec.get("local_path") == local_path and rec.get("url") == url:
                    return True
    except FileNotFoundError:
        pass
    return False


def main():
    ukupno = 0
    for url, dest, source_name in TARGETS:
        lp = rel(dest)
        if dest.exists() and manifest_has_ok(lp, url):
            print(f"preskacem (vec u manifestu, ok): {dest.name} ({dest.stat().st_size} B)")
            ukupno += 1
            continue
        rec = fetch_url(
            url,
            dest=dest,
            city="common",
            layer=LAYER,
            source_name=source_name,
            timeout=240,
            retries=2,
        )
        if rec.get("ok"):
            print(f"ok: {dest.name} {rec['bytes']} B sha256={rec['sha256'][:16]}...")
            ukupno += 1
        else:
            print(f"NEUSPEH: {url} -> {rec.get('error')}")
    # dodatna provera: sha fajla na disku za vec postojece fajlove (audit mora da vidi poklapanje)
    for url, dest, _ in TARGETS:
        if dest.exists():
            print(f"na disku: {rel(dest)} {dest.stat().st_size} B sha256={sha256_file(dest)[:16]}...")
    print(f"gotovo: {ukupno}/{len(TARGETS)} preuzimanja ok")
    return 0 if ukupno == len(TARGETS) else 1


if __name__ == "__main__":
    sys.exit(main())
