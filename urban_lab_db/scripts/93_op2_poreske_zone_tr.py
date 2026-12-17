"""93 — OP2 krug 3/3 (Travnik, TR): zvanične građevinske i komunalne zone Općine Travnik
   iz primarnih općinskih akata objavljenih na opcinatravnik.com.ba.

   Akti (svi preuzeti preko common_net.fetch_url -> red u manifest.jsonl sa SHA-256):
   - Odluka o građevinskom zemljištu Općine Travnik, Službene novine Općine Travnik br. 08/2023,
     broj 01-1-01-3-7-31/22 od 16.02.2023. (ukida raniju Odluku 2/15 i 10/17):
     - Član 8: 6 stambeno-poslovnih zona (I–VI ZONA)
     - Član 9 i 13: tržišna cijena prenosa vlasništva građevinskog zemljišta utvrđuje se
       pojedinačno na osnovu nalaza sudskog vještaka građevinske struke (nema fiksne tabele cena zemljišta)
     - Član 16: renta za stambene/ostale objekte (osnovica 700,00 KM/m², 6%→1%):
       I: 42,00 · II: 35,00 · III: 28,00 · IV: 21,00 · V: 14,00 · VI: 7,00 KM/m²
     - Član 17: renta za proizvodnu/industrijsku/poljoprivrednu djelatnost (osnovica 500,00 KM/m²):
       I: 30,00 · II: 25,00 · III: 20,00 · IV: 15,00 · V: 10,00 · VI: 5,00 KM/m²
     - Član 18: renta za objekte na koje se ne primjenjuje čl. 61 ZGZ FBiH (osnovica 800,00 KM/m²):
       I: 48,00 · II: 40,00 · III: 32,00 · IV: 24,00 · V: 16,00 · VI: 8,00 KM/m²
   - Odluka o komunalnoj naknadi Općine Travnik (opcinatravnik.com.ba/images/doc/odluke/odluka_komunalna_naknada.pdf):
     - Član 14: 6 zona sa koeficijentom zone Kz: I=1,00 · II=0,90 · III=0,80 · IV=0,70 · V=0,60 · VI=0,50

   Izlaz:
   - curated/analysis/bid_rent_tax_zones_tr_2026.csv        (iste kolone kao BG/NP + izvor_akt + izvor_strana;
                                                             gradj_zem_eur_m2 prazno jer čl. 9/13 cenu utvrđuje veštak)
   - curated/analysis/bid_rent_tax_zones_tr_2026_rente.csv  (6 zona: renta stamb/proizv/posl KM i EUR/m² + Kz komunalne)
   - curated/analysis/bid_rent_tax_zones_tr_2026_obuhvat.json
   - curated/analysis/op2_tr_2026.md / .json
   - raw/travnik/op2/sn_travnik_08_2023.pdf/.txt + odluka_komunalna_naknada.pdf/.txt

   Pokretanje: python 93_op2_poreske_zone_tr.py   (iz scripts/)
   Offline test: python test_93_op2_tr_offline.py (bez mreže, nad sačuvanim izvodom)
"""
from _paths import DB_DIR, rel
import csv
import json
import re
from pathlib import Path
from pypdf import PdfReader

from common_net import fetch_url, append_manifest, sha256_file

BASE = Path(str(DB_DIR))
RAW = BASE / "raw" / "travnik" / "op2"
CUR = BASE / "curated" / "analysis"
RAW.mkdir(parents=True, exist_ok=True)
CUR.mkdir(parents=True, exist_ok=True)

KM_EUR = 1.95583

URL_GZ = "https://opcinatravnik.com.ba/images/doc/sluzbene_novine/2023/Slu%C5%BEbene_novine_Travnik_08-2023.pdf"
URL_KN = "https://opcinatravnik.com.ba/images/doc/odluke/odluka_komunalna_naknada.pdf"

AKT_GZ = (
    "Odluka o građevinskom zemljištu Općine Travnik; Općinsko vijeće Travnik, "
    "broj 01-1-01-3-7-31/22 od 2023-02-16, objavljeno u \"Službene novine Općine Travnik\" br. 08/2023; "
    f"URL {URL_GZ}"
)
AKT_KN = (
    "Odluka o komunalnoj naknadi Općine Travnik (član 14, koeficijenti zona Kz I–VI); "
    f"URL {URL_KN}"
)

HEADER = [
    "city_id", "zone_name", "zone_rank", "polygon_count", "total_area_km2", "pop_2022_settlements",
    "stan_eur_m2", "kuca_eur_m2", "poslovne_eur_m2", "gradj_zem_eur_m2", "polj_zem_eur_m2", "sumsko_zem_eur_m2",
    "geometry_bases", "geojson_file", "eff_dist_km", "centroid_dist_km", "mean_vertex_dist_km", "min_dist_km",
    "max_dist_km", "poly_count", "dist_method", "ratio_poslovno_stan", "ratio_gradj_polj", "land_share_apt_pct",
    "izvor_akt", "izvor_strana",
]

ZONE_OBUHVAT = {
    "I": "Uže gradsko područje Travnik (Bosanska, Aleja Konzula, Plava Voda, M-5); Uže rekreaciono područje Babanovac (Vlašić: RP Babanovac-Vlašić, Babanovac-Istok, Kukotnica, Kolibe)",
    "II": "Ostalo uže gradsko područje Travnika (Pirota–M-5); Uže urbano područje Turbe; Uže rekreaciono područje Gostilj; Uže rekreaciono područje Galica",
    "III": "Uže urbano područje Travnik (van II zone); Turbe III zona; Šire rekreaciono područje Gostilj i Galica; Građevinsko zemljište Mudrike, Ovčarevo, Han Bila/Orahovo; Šire rekreaciono područje Dukat–Vitovlje",
    "IV": "Urbano područje Travnika (jug i sjever: Miškovića brdo, Šipovik, Grahovik, Dolac na Lašvi, Malta-Bunar, Lovrići, Tepedžik); Đelilovac 1–3; Šire urbano područje Turbe (Novo Naselje, Varošluk–Tvornička, Bazen); Uže građevinsko zemljište Dolac–Bila i Baje; Uže urbano područje Guča Gora",
    "V": "Šire građevinsko zemljište Dolac–Bila, Baje, Alihodže, Karahodže, Brajići; Prošireno urbano područje Han Bila i Mehurići; Šire urbano područje Guča Gora; Ostala urbana područja Travnika, Nove Bile, Grahovika i Heldova",
    "VI": "Ostala naselja općine Travnik van zona I–V; obuhvati postojećih i planiranih poslovnih/proizvodnih i industrijskih zona (Rudnik/Luke 52,74 ha, Bazimice 76,79 ha, ostale poslovne zone 19,05 ha)",
}

ROMAN_ORDER = [("I", 1, 6), ("II", 2, 5), ("III", 3, 4), ("IV", 4, 3), ("V", 5, 2), ("VI", 6, 1)]


def km_num(s: str) -> float:
    return float(s.strip().replace(".", "").replace(",", "."))


def extract_pdf_text(pdf_path: Path) -> str:
    rd = PdfReader(str(pdf_path))
    return "\n".join(f"\n=== PAGE {i} ===\n" + (pg.extract_text() or "") for i, pg in enumerate(rd.pages, 1))


def parse_travnik_zones(gz_txt: str, kn_txt: str) -> list:
    """Parsira iznose rente iz čl. 16, 17, 18 Odluke 08/2023 i Kz iz čl. 14 Odluke o komunalnoj naknadi."""
    # Član 16: 'Visina naknade za <ROM> ZONU iznosi <XX,XX> KM'
    stamb = {}
    for rom, _, _ in ROMAN_ORDER:
        m = re.search(rf"Visina\s+naknade\s+za\s+{rom}\s+ZONU\s+iznosi\s+([\d.,]+)\s*KM", gz_txt, flags=re.I)
        if not m:
            raise ValueError(f"Nije nađena visina naknade (čl. 16) za {rom} zonu")
        stamb[rom] = (km_num(m.group(1)), m.group(1))

    # Član 17 (proizvodna, osnovica 500 KM) i Član 18 (poslovna/čl.61, osnovica 800 KM)
    m17 = re.search(r"Član\s*17\.(.*?)Član\s*18\.", gz_txt, flags=re.S)
    m18 = re.search(r"Član\s*18\.(.*?)Član\s*19\.", gz_txt, flags=re.S)
    if not m17 or not m18:
        raise ValueError("Nisu nađeni članovi 17 i 18 u tekstu Odluke 08/2023")

    def parse_inline_zones(block):
        res = {}
        for rom, _, _ in ROMAN_ORDER:
            mm = re.search(rf"\b{rom}\.?\s*Zona\s*,?\s*([\d.,]+)\s*KM", block, flags=re.I)
            if not mm:
                raise ValueError(f"Nije nađena {rom} zona u bloku")
            res[rom] = (km_num(mm.group(1)), mm.group(1))
        return res

    proizv = parse_inline_zones(m17.group(1))
    posl = parse_inline_zones(m18.group(1))

    # Komunalna naknada Član 14: Kz po zonama I–VI (pypdf nekad spaja ćelije: '1.I zona1,002.II zona0,90...')
    m14 = re.search(r"Član\s*14\.(.*?)Član\s*15\.", kn_txt, flags=re.S)
    kz = {}
    if m14:
        for rom, _, _ in ROMAN_ORDER:
            mk = re.search(rf"(?<![IVX]){rom}\s+zona\s*(\d+,\d{{2}})", m14.group(1), flags=re.I)
            if mk:
                kz[rom] = km_num(mk.group(1))

    zones = []
    for rom, rank, pct in ROMAN_ORDER:
        s_km, s_str = stamb[rom]
        pr_km, pr_str = proizv[rom]
        po_km, po_str = posl[rom]
        zones.append({
            "zona": f"{rom} zona",
            "roman": rom,
            "zone_rank": rank,
            "procenat_osnovice": pct,
            "renta_stamb_km_m2": s_km,
            "renta_stamb_km_str": s_str,
            "renta_stamb_eur_m2": round(s_km / KM_EUR, 2),
            "renta_proizv_km_m2": pr_km,
            "renta_proizv_km_str": pr_str,
            "renta_proizv_eur_m2": round(pr_km / KM_EUR, 2),
            "renta_posl_km_m2": po_km,
            "renta_posl_km_str": po_str,
            "renta_posl_eur_m2": round(po_km / KM_EUR, 2),
            "komunalna_kz": kz.get(rom),
            "obuhvat": ZONE_OBUHVAT[rom],
        })
    return zones


def fetch_sources():
    gz_pdf = RAW / "sn_travnik_08_2023.pdf"
    gz_txt_p = RAW / "sn_travnik_08_2023.txt"
    kn_pdf = RAW / "odluka_komunalna_naknada.pdf"
    kn_txt_p = RAW / "odluka_komunalna_naknada.txt"

    for url, dest, layer, sname in [
        (URL_GZ, gz_pdf, "op2_tr_zone_gradj_zemljiste_2023", "Službene novine Općine Travnik br. 08/2023 — Odluka o građevinskom zemljištu"),
        (URL_KN, kn_pdf, "op2_tr_zone_komunalna_naknada", "Općina Travnik — Odluka o komunalnoj naknadi"),
    ]:
        if not (dest.exists() and dest.stat().st_size > 10000):
            rec = fetch_url(url, dest=dest, city="travnik", layer=layer, source_name=sname, timeout=60, retries=2)
            print("fetch", dest.name, rec.get("ok"), rec.get("http_status"), rec.get("bytes"), flush=True)
            if not rec.get("ok"):
                raise RuntimeError(f"Neuspelo preuzimanje {url}: {rec}")

    gz_txt = extract_pdf_text(gz_pdf)
    kn_txt = extract_pdf_text(kn_pdf)
    gz_txt_p.write_text(gz_txt, encoding="utf-8")
    kn_txt_p.write_text(kn_txt, encoding="utf-8")

    for src_pdf, out_txt, layer in [
        (gz_pdf, gz_txt_p, "op2_tr_zone_gradj_zemljiste_2023_izvod"),
        (kn_pdf, kn_txt_p, "op2_tr_zone_komunalna_naknada_izvod"),
    ]:
        append_manifest({
            "ok": True,
            "city": "travnik",
            "layer": layer,
            "source_name": f"izvedeno: ekstrakcija teksta iz {src_pdf.name} (alat 93, OP2 krug 3)",
            "url": f"file://raw/travnik/op2/{src_pdf.name}",
            "http_status": 200,
            "bytes": out_txt.stat().st_size,
            "sha256": sha256_file(out_txt),
            "local_path": rel(out_txt),
        })
    return gz_txt, kn_txt


def main():
    gz_txt, kn_txt = fetch_sources()
    zones = parse_travnik_zones(gz_txt, kn_txt)

    # 1. Glavni OP2 CSV (identična šema kao BG/NP/SA/ZG; gradj_zem_eur_m2 prazno jer cena zemljišta ide po veštaku čl. 9/13)
    rows = []
    for z in zones:
        rows.append({
            "city_id": "travnik",
            "zone_name": f"Travnik — {z['zona']}",
            "zone_rank": z["zone_rank"],
            "polygon_count": "", "total_area_km2": "", "pop_2022_settlements": "",
            "stan_eur_m2": "", "kuca_eur_m2": "", "poslovne_eur_m2": "",
            "gradj_zem_eur_m2": "",
            "polj_zem_eur_m2": "", "sumsko_zem_eur_m2": "",
            "geometry_bases": "zone_obuhvat_katastarske_parcele_iz_akta_bez_gis_poligona",
            "geojson_file": "",
            "eff_dist_km": "", "centroid_dist_km": "", "mean_vertex_dist_km": "",
            "min_dist_km": "", "max_dist_km": "", "poly_count": "", "dist_method": "",
            "ratio_poslovno_stan": "", "ratio_gradj_polj": "", "land_share_apt_pct": "",
            "izvor_akt": AKT_GZ,
            "izvor_strana": (
                f"čl. 8, 9, 13, 16–18 (Sl. novine Općine Travnik 08/2023, str. 2–21); "
                f"renta {z['procenat_osnovice']}% = {z['renta_stamb_km_str']} KM/m² ({z['renta_stamb_eur_m2']:.2f} EUR/m²) "
                f"[proizv. {z['renta_proizv_km_str']}, posl./čl.18 {z['renta_posl_km_str']} KM/m²]; "
                f"komunalna Kz={z['komunalna_kz']:.2f}"
            ),
        })

    csv_path = CUR / "bid_rent_tax_zones_tr_2026.csv"
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEADER)
        w.writeheader()
        w.writerows(rows)

    # 2. Detaljna tabela zona rente i komunalne naknade
    rente_csv = CUR / "bid_rent_tax_zones_tr_2026_rente.csv"
    rente_cols = [
        "city_id", "zone_rank", "zona", "procenat_osnovice",
        "renta_stamb_km_m2", "renta_stamb_eur_m2",
        "renta_proizv_km_m2", "renta_proizv_eur_m2",
        "renta_posl_km_m2", "renta_posl_eur_m2",
        "komunalna_kz", "obuhvat",
    ]
    with open(rente_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rente_cols)
        w.writeheader()
        for z in zones:
            w.writerow({k: ("travnik" if k == "city_id" else z[k]) for k in rente_cols})

    obuhvat = {
        "city_id": "travnik",
        "krug": "OP2 3/3",
        "godina_primene": 2026,
        "kurs_km_eur": KM_EUR,
        "osnovice_km_m2": {"stambeno_cl16": 700.0, "proizvodnja_cl17": 500.0, "poslovno_cl18": 800.0},
        "akti": [
            {"naziv": "Odluka o građevinskom zemljištu Općine Travnik", "glasilo": "Službene novine Općine Travnik br. 08/2023", "broj": "01-1-01-3-7-31/22", "datum": "2023-02-16", "url": URL_GZ},
            {"naziv": "Odluka o komunalnoj naknadi Općine Travnik", "glasilo": "Općina Travnik (odluke)", "url": URL_KN},
        ],
        "gradijent_renta_x": round(zones[0]["renta_stamb_km_m2"] / zones[-1]["renta_stamb_km_m2"], 2),
        "gradijent_komunalna_kz_x": round(zones[0]["komunalna_kz"] / zones[-1]["komunalna_kz"], 2),
        "napomena_trzisna_cijena_zemljista": "Članovi 9 i 13 Odluke 08/2023 propisuju da se tržišna cijena prenosa vlasništva građevinskog zemljišta utvrđuje pojedinačno nalazom sudskog vještaka građevinske struke — Općina Travnik nema zonsku tabelu cijena zemljišta. Prostorno zoniranje (I–VI) zakonski postoji za rentu (čl. 16–18) i komunalnu naknadu (čl. 14). Posebna prostorno-ekonomska odlika Travnika: I ZONA obuhvata i centar Travnika i turistički centar Babanovac (Vlašić), što objašnjava zašto prihod od rente u budžetu 2026 iznosi 6,81 mln KM (17,0% ukupnog budžeta).",
        "zone": zones,
    }
    (CUR / "bid_rent_tax_zones_tr_2026_obuhvat.json").write_text(json.dumps(obuhvat, ensure_ascii=False, indent=2), encoding="utf-8")
    (CUR / "op2_tr_2026.json").write_text(json.dumps({
        "city_id": "travnik",
        "krug": "OP2 3/3",
        "godina": 2026,
        "kurs_km_eur": KM_EUR,
        "broj_zona": len(zones),
        "gradijent_renta_x": obuhvat["gradijent_renta_x"],
        "gradijent_komunalna_kz_x": obuhvat["gradijent_komunalna_kz_x"],
        "csv": "curated/analysis/bid_rent_tax_zones_tr_2026.csv",
        "csv_rente": "curated/analysis/bid_rent_tax_zones_tr_2026_rente.csv",
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    md = [
        "# OP2 — Travnik (TR), krug 3/3: građevinske i komunalne zone iz Službenih novina Općine Travnik",
        "",
        f"Izvori (preuzeti preko `common_net.fetch_url` sa SHA-256 u `manifest.jsonl`, kurs 1 EUR = {KM_EUR} KM):",
        f"- **Odluka o građevinskom zemljištu Općine Travnik** — Službene novine Općine Travnik br. **08/2023**, broj `01-1-01-3-7-31/22` od `16.02.2023.` (ukida 2/15 i 10/17). URL: {URL_GZ}",
        f"- **Odluka o komunalnoj naknadi Općine Travnik** (član 14, koeficijenti zona `Kz`). URL: {URL_KN}",
        "",
        "## 6 zvaničnih zona Općine Travnik (`bid_rent_tax_zones_tr_2026_rente.csv`)",
        "",
        "| Zona | % osnovice | Renta stamb. (čl. 16, osn. 700 KM) | Renta proizv. (čl. 17, osn. 500 KM) | Renta posl./čl.18 (osn. 800 KM) | Komunalna Kz | Glavni prostorni obuhvat |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for z in zones:
        md.append(
            f"| **{z['zona']}** | {z['procenat_osnovice']}% | {z['renta_stamb_km_str']} KM ({z['renta_stamb_eur_m2']:.2f} €) | "
            f"{z['renta_proizv_km_str']} KM ({z['renta_proizv_eur_m2']:.2f} €) | {z['renta_posl_km_str']} KM ({z['renta_posl_eur_m2']:.2f} €) | "
            f"{z['komunalna_kz']:.2f} | {z['obuhvat'][:95]}… |"
        )

    md += [
        "",
        "## Ključni prostorno-ekonomski nalaz za Travnik",
        "- **Dvojni centar I zone (grad + planina):** U I ZONU (42 KM/m² = 21,47 EUR/m²) svrstani su istovremeno **uže gradsko jezgro Travnika** i **turističko-rekreaciono područje Babanovac (Vlašić)**. Zbog gradnje apartmana na Vlašiću, prihod općine od rente (`722435` u budžetu 2026) iznosi **6.806.535 KM (3,48 mln EUR)**, odnosno **17,0% celog budžeta Općine Travnik** — 2,4× više od ukupnih poreza na imovinu i promet nekretnina (`714000` = 2,825 mln KM).",
        "- **Gradijent:** zakonska renta pada **6,0×** od I ka VI zoni (42 → 7 KM/m²), a komunalna naknada **2,0×** (Kz 1,00 → 0,50).",
        "",
        "## Ograničenja",
        "- Članovi 9 i 13 Odluke 08/2023 propisuju da se tržišna vrednost građevinskog zemljišta pri prenosu vlasništva utvrđuje pojedinačno po nalazu sudskog veštaka; zato u `bid_rent_tax_zones_tr_2026.csv` kolona `gradj_zem_eur_m2` ostaje prazna (ne mešamo rentu po m² korisne površine objekta sa cenom m² zemljišta).",
        "- Obuhvati zona definisani su spiskovima katastarskih parcela (k.p.br.) u tekstu Odluke; GIS poligoni nisu objavljeni u glasilu.",
        "- Proverom Službenih novina Općine Travnik br. 01–06/2026, 01–05/2025 i 01–03/2024 nije pronađena novija izmena osnovice rente od 700 KM/m² iz 08/2023 (izdanje 01/2025 odnosi se na komunalne delatnosti).",
        "",
    ]
    (CUR / "op2_tr_2026.md").write_text("\n".join(md), encoding="utf-8")
    print(f"[SAVED] {rel(csv_path)} + {rel(rente_csv)} + op2_tr_2026.md/.json ({len(zones)} zona)", flush=True)
    print("DONE 93_op2_poreske_zone_tr.py", flush=True)


if __name__ == "__main__":
    main()
