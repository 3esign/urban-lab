"""69 - F3n krug 31 (2026-12-04): Novi Pazar UGOVORENE VREDNOSTI - preuzimanje sa UJN portala.
Krug 31 sonda (66/68) nasla: jnportal.ujn.gov.rs je SPA; javni grid ugovora je
  GET /api/searchgrid/VContractRegisterPublic/get?take=N&skip=N&userToken=<GUID iz /contracts>&filter=<JSON>
(userToken = ctl00$uiUserToken hidden field sveze stranice /contracts; bez njega 401/403).
Polja: CAName, CAIdentificationNumber, ContractNo, ContractDate, TenderName, ContractorName,
TotalValue, TotalValueVat, InitialValue, ...

Ova skripta preuzima SVE ugovore narucioca GRAD NOVI PAZAR (PIB 104004496) za 2018-01-01..2021-01-01,
paginacija take=500, cuva raw JSON stranice + sumu u curated/analysis.

Izlaz:
  raw/novi_pazar/ugovori/jnportal_contracts_np_2018_2020_pXXXX.json   (stranice po 500)
  raw/novi_pazar/ugovori/jnportal_contracts_np_2018_2020_all.json     (spojeno)
  curated/analysis/novi_pazar_ugovori_2018_2020.json                  (suma: broj, vrednosti, po godinama, top10)

Pokretanje: python 69_novi_pazar_ugovori_preuzmi.py [--godina-od 2018] [--godina-do 2021] [--take 500]"""
import json
import sys
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

from _paths import DB_DIR, rel
from common_net import append_manifest, sha256_file

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
     "Accept": "application/json, text/plain, */*",
     "Accept-Language": "sr,en;q=0.8"}
BASE = "https://jnportal.ujn.gov.rs"
GRID = BASE + "/api/searchgrid/VContractRegisterPublic/get"
OUT = DB_DIR / "raw" / "novi_pazar" / "ugovori"
OUT.mkdir(parents=True, exist_ok=True)
SUMMARY = DB_DIR / "curated" / "analysis" / "novi_pazar_ugovori_2018_2020.json"

PIB_NP = "104004496"
GOD_OD, GOD_DO, TAKE = 2018, 2021, 500
for i, a in enumerate(sys.argv):
    if a == "--godina-od": GOD_OD = int(sys.argv[i + 1])
    if a == "--godina-do": GOD_DO = int(sys.argv[i + 1])
    if a == "--take": TAKE = int(sys.argv[i + 1])


class Sesija:
    def __init__(self):
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor())
        self.token = None

    def get(self, u, n=40):
        r = self.opener.open(urllib.request.Request(u, headers=H), timeout=n)
        return r.read()

    def ucitaj_token(self):
        html = self.get(BASE + "/contracts").decode("utf-8", "replace")
        import re
        m = re.search(r'name="ctl00\$uiUserToken"[^>]*value="([^"]*)"', html)
        self.token = m.group(1) if m else None
        return self.token

    def grid(self, flt, take, skip):
        q = {"take": take, "skip": skip, "userToken": self.token}
        if flt:
            q["filter"] = json.dumps(flt, ensure_ascii=False)
        u = GRID + "?" + urllib.parse.urlencode(q)
        b = self.get(u, 60)
        return json.loads(b.decode("utf-8"))


def main():
    s = Sesija()
    tok = s.ucitaj_token()
    print("userToken:", tok, flush=True)
    # Napomena (2026-12-04): filter na ContractDate kao string se na ovom gridu ignorise
    # (PIB + datum >=2018 daje isti totalCount kao samo PIB), pa se preuzimaju SVI ugovori za PIB,
    # a period GOD_OD..GOD_DO se izdvaja u summary-ju po godini ContractDate.
    flt = [["CAIdentificationNumber", "=", PIB_NP]]
    prvi = s.grid(flt, TAKE, 0)
    total = prvi.get("totalCount", len(prvi.get("data", [])))
    print(f"totalCount za Grad Novi Pazar {GOD_OD}-{GOD_DO}: {total}", flush=True)
    svi = list(prvi.get("data", []))
    # server ogranicava take na 100 bez obzira na zahtev, paginacija ide po skip=len(svi)
    p = 1
    while len(svi) < total and p < 200:
        d = s.grid(flt, TAKE, len(svi))
        data = d.get("data", [])
        if not data:
            break
        pj = OUT / f"jnportal_contracts_np_svi_p{p:04d}.json"
        pj.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        append_manifest({
            "ok": True, "city": "novi_pazar", "layer": "nabavke_ugovori_jnportal",
            "source_name": f"UJN Portal javnih nabavki - registar ugovora (VContractRegisterPublic), narucilac Grad Novi Pazar PIB {PIB_NP}, stranica {p} (skip={p*TAKE}, take={TAKE})",
            "url": GRID + "?" + urllib.parse.urlencode({"take": TAKE, "skip": str(len(svi)), "userToken": "<guid>", "filter": json.dumps(flt, ensure_ascii=False)}),
            "http_status": 200, "bytes": pj.stat().st_size, "sha256": sha256_file(pj), "local_path": rel(pj),
        })
        svi.extend(data)
        print(f"  stranica {p}: +{len(data)} (ukupno {len(svi)}/{total})", flush=True)
        p += 1
        if len(svi) % 5000 < TAKE:
            import time
            time.sleep(1.0)

    allp = OUT / f"jnportal_contracts_np_svi_all.json"
    payload = {"filter": flt, "totalCount": total, "preuzeto": len(svi), "data": svi}
    allp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    append_manifest({
        "ok": True, "city": "novi_pazar", "layer": "nabavke_ugovori_jnportal",
        "source_name": f"UJN Portal - svi ugovori Grad Novi Pazar PIB {PIB_NP} (spojeno, {len(svi)} redova)",
        "url": GRID + "?filter=" + urllib.parse.quote(json.dumps(flt, ensure_ascii=False)) + "&userToken=<guid>",
        "http_status": 200, "bytes": allp.stat().st_size, "sha256": sha256_file(allp), "local_path": rel(allp),
        "derived_from": [rel(p) for p in sorted(OUT.glob("jnportal_contracts_np_svi_p*.json"))],
    })

    # summary
    po_godini = defaultdict(lambda: {"broj": 0, "vrednost_bez_pdv": 0.0, "vrednost_pdv": 0.0})
    ukupno_bez, ukupno_pdv = 0.0, 0.0
    for r in svi:
        god = (r.get("ContractDate") or "?")[:4]
        v = float(r.get("TotalValue") or 0)
        vv = float(r.get("TotalValueVat") or 0)
        po_godini[god]["broj"] += 1
        po_godini[god]["vrednost_bez_pdv"] += v
        po_godini[god]["vrednost_pdv"] += vv
        ukupno_bez += v
        ukupno_pdv += vv
    per = [r for r in svi if (r.get("ContractDate") or "")[:4].isdigit() and GOD_OD <= int((r.get("ContractDate") or "9999")[:4]) < GOD_DO]
    per_bez = sum(float(r.get("TotalValue") or 0) for r in per)
    per_pdv = sum(float(r.get("TotalValueVat") or 0) for r in per)
    top10 = sorted(svi, key=lambda r: -(float(r.get("TotalValueVat") or 0)))[:10]
    summ = {
        "izvor": "jnportal.ujn.gov.rs - VContractRegisterPublic (javni registar ugovora)",
        "narucilac": {"CAName": "Град Нови Пазар", "PIB": PIB_NP},
        "period_ceo_registar": "svi dostupni ugovori (registar tece od ~2024)", "period_analize": f"{GOD_OD}-{GOD_DO}", "totalCount_api": total, "preuzeto": len(svi),
        "ukupno_bez_pdv_rsd": round(ukupno_bez, 2), "ukupno_sa_pdv_rsd": round(ukupno_pdv, 2),
        "po_godinama": {g: {"broj": v["broj"], "bez_pdv": round(v["vrednost_bez_pdv"], 2), "sa_pdv": round(v["vrednost_pdv"], 2)}
                        for g, v in sorted(po_godini.items())},
        "period_2018_2020": {"broj": len(per), "bez_pdv": round(per_bez, 2), "sa_pdv": round(per_pdv, 2)},
        "top10_po_vrednosti": [{"ContractNo": r.get("ContractNo"), "datum": (r.get("ContractDate") or "")[:10],
                                 "predmet": (r.get("TenderName") or "")[:100], "izvrsilac": (r.get("ContractorName") or "")[:80],
                                 "vrednost_sa_pdv": r.get("TotalValueVat")} for r in top10],
        "napomena": "filter: CAIdentificationNumber=104004496 (datum filter se na gridu ignorise); vrednosti u RSD (TotalValueCurrencyId=1); period 2018-2020 izdvojen u polju period_2018_2020",
    }
    SUMMARY.write_text(json.dumps(summ, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"preuzeto": len(svi), "totalCount": total, "ukupno_sa_pdv": round(ukupno_pdv, 2),
                      "po_godinama": {g: v["broj"] for g, v in sorted(po_godini.items())}}, ensure_ascii=False))
    print("SUMMARY:", SUMMARY)


if __name__ == "__main__":
    main()
