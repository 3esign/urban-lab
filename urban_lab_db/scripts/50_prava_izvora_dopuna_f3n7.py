"""50 - F3n dopuna 7 (2026-12-04): opendata.arcgis.com (Geoportal gradske trznice) - licenca NADJENA u CKAN metapodacima data.zagreb.hr.
Skup 'geoportal-gradske-trznice' (id 3e30556f-d724-40b5-b0d7-d951fda23321, organizacija Grad Zagreb) nosi license_id open-license
('Otvorena dozvola (OD)', http://data.gov.hr/otvorena-dozvola), metadata_modified 2024-02-28. Svih 5 resursa skupa (CSV/KML/SHP/GeoJSON/FGDB) su
upravo opendata.arcgis.com/api/v3/datasets/55461536..._0/downloads URL-ovi - isti kao preuzeti fajl u manifest.jsonl (ckan_zagreb_trznice.json u raw/wave2_l).
Tekst OD (Pravilnik MU, Prilog I.) vec procitan u zapisu data.gov.hr. Menja curated/analysis/prava_izvora.json (idempotentno); zatim 41_prava_izvora.py."""
import json
from _paths import DB_DIR

P = DB_DIR / "curated/analysis/prava_izvora.json"
OZN = "[F3n7 CKAN]"
USLOVI = (" " + OZN + " PROCITANO (2026-12-04, package_show ponovljen uzivo): CKAN skup 'geoportal-gradske-trznice' (Grad Zagreb, id 3e30556f-d724-40b5-b0d7-d951fda23321) "
          "ima license_id=open-license, 'Otvorena dozvola (OD)', license_url http://data.gov.hr/otvorena-dozvola, metadata_modified 2024-02-28. "
          "Svih 5 resursa tog skupa (CSV, KML, SHP, GeoJSON, FGDB) su opendata.arcgis.com/api/v3/datasets/55461536a14e46a69c81a0a67e56c53f_0/downloads URL-ovi - "
          "isti kao preuzeti fajl u manifestu. Dakle licenca izdavaoca je izricita za bas ovaj sloj; prazno licenseInfo na ArcGIS itemu je samo odsustvo kopije, ne ogranicenje. "
          "Tekst OD citan u zapisu 'Portal otvorenih podataka RH' (komercijalno i nekomercijalno, izjava o izvoru + datum izmene, naznaka izmena).")
POS = ("Sme se koristiti i objavljivati, i komercijalno, uz izjavu o izvoru ('Grad Zagreb, Geoportal gradske trznice, izmenjeno 2024-02-28', poveznica na skup "
       "https://data.zagreb.hr/dataset/geoportal-gradske-trznice), oznaku izmena i poveznicu na dozvolu; ne nagovestavati sluzbenu podrsku Grada Zagreba. "
       "Ogranicenje: licenca je na CKAN zapisu, ne na samom ArcGIS itemu - u radu citirati CKAN zapis.")


def main():
    d = json.loads(P.read_text(encoding="utf-8"))
    promene = []
    for e in d["izvori"]:
        if e["host"] == "opendata.arcgis.com" and OZN not in e["uslovi"]:
            e["uslovi"] += USLOVI
            e["licenca"] = "Otvorena dozvola (OD, RH) - po CKAN metapodacima data.zagreb.hr za skup geoportal-gradske-trznice"
            e["status"] = "potvrdjeno"
            e["provereno"] = "2026-12-04"
            e["dokaz_url"] = "https://data.zagreb.hr/api/3/action/package_show?id=3e30556f-d724-40b5-b0d7-d951fda23321 (raw/wave2_l/ckan_zagreb_trznice.json); https://data.gov.hr/otvorena-dozvola"
            e["posledica"] = POS
            promene.append("opendata.arcgis.com: licenca nadjena u CKAN-u (OD) -> potvrdjeno")
    P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"promene": promene}, ensure_ascii=False))


main()
