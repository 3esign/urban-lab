"""61 - F3n krug 27 (2026-12-04): Oglasi javnih nabavki sa Portala javnih nabavki (data.gov.rs, skup 58ac73dbcbe3c810aa69cd4d, licenca sodl).
Skup pokriva 2013-2020 (zip 2013-2017, csv 2018, xlsx 2019-2020) + 'tekuci mesec' (isti fajl kao 2020, portal.ujn.gov.rs/OpenD/OpenData_2020.xlsx).
Preuzimaju se tri najnovije godine (2018-2020); starije se ne vuku dok se ne vidi da li ima Novog Pazara. Idempotentno (preskace ok URL).
Pokretanje: python 61_ujn_oglasi_preuzmi.py"""
import json, sys
from _paths import DB_DIR
from common_net import fetch_url

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = "https://data.gov.rs/s/resources/podatsi-iz-oglasa-javnikh-nabavki-sa-portala-javnikh-nabavki/"
STAVKE = [("2020", B + "20261020-112423/opendata-2020.xlsx"), ("2019", B + "20261020-112425/opendata-2019.xlsx"),
          ("2018", B + "20261020-112555/opendata-2018.csv")]
uspeli = {json.loads(l)["url"] for l in open(DB_DIR / "manifest.jsonl", encoding="utf-8") if l.strip() and json.loads(l).get("ok")}
for god, u in STAVKE:
    if u in uspeli:
        print(god, "vec ok"); continue
    r = fetch_url(u, dest=DB_DIR / "raw/common/ujn_oglasi" / u.rsplit("/", 1)[1], city="common", layer="procurement_rs_ujn_oglasi",
                  source_name=f"Portal javnih nabavki - oglasi {god} (data.gov.rs, sodl)", timeout=100, retries=1)
    print(god, r.get("ok"), r.get("bytes"), r.get("error"))
