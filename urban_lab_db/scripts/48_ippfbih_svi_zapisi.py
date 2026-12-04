"""F3n5: IPP FBiH GeoNetwork - preuzima SVE zapise upita any=Sarajevo (404 zapisa, @maxPageSize=100, pa se strana od 100 stranicenjem).
Prvi pokusaj (to=200/400/500) vratio je samo 100 zapisa po pozivu: from=1 -> 1-100, from=201 -> 201-300, from=401 -> 401-404;
ti fajlovi (ippfbih_records_sarajevo_001_200/201_400/401_500.json) ostaju u manifestu. Ovde se dopunjuju strane 101-200 i 301-400.
Samo metapodaci kataloga (nema preuzimanja samih skupova). Upis kroz fetch_url -> manifest.jsonl."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common_net import fetch_url, RAW_DIR
BASE = "https://metapodaci.ippfbih.gov.ba/srv/eng/q?any=Sarajevo&_content_type=json&fast=index"
for a, b in [(101, 200), (301, 400)]:
    r = fetch_url(f"{BASE}&from={a}&to={b}", dest=RAW_DIR / "sarajevo" / f"ippfbih_records_sarajevo_str_{a:03d}_{b:03d}.json",
                  city="common", layer="ippfbih_meta", source_name="IPP FBiH metapodaci (straniceno po 100)", headers={"Accept": "application/json"})
    print(a, b, "ok=", r.get("ok"), "bytes=", r.get("bytes"), r.get("error"))
