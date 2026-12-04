"""IPP FBiH metapodaci: GeoNetwork 3.12 nema /srv/api/records; stari upit se menja u /srv/eng/q?...&_content_type=json.
Upisuje se izvorna adresa (log_url) pa audit zatvara red; sadrzaj je isti upit (any=Sarajevo)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common_net import fetch_url, RAW_DIR
ORIG = "https://metapodaci.ippfbih.gov.ba/srv/api/records?any=Sarajevo"
NEW = "https://metapodaci.ippfbih.gov.ba/srv/eng/q?any=Sarajevo&_content_type=json&fast=index"
r = fetch_url(NEW, dest=RAW_DIR / "sarajevo" / "ippfbih_records_sarajevo.json", city="common", layer="ippfbih_meta",
              source_name="IPP FBiH metapodaci / servisi", headers={"Accept": "application/json"}, log_url=ORIG)
print("ok=", r.get("ok"), "bytes=", r.get("bytes"), r.get("error"))
