"""92 — OP2 krug 2/3 (Zagreb, ZG): zvanične zone cena građevinskog zemljišta iz
   "Izvješća o tržištu nekretnina za područje Grada Zagreba za 2025. godinu"
   (Procjeniteljsko povjerenstvo Grada Zagreba, objavljeno 2026., Zakon o procjeni
   vrijednosti nekretnina NN 78/15), uz povezane naseljske cene (stan, poslovni prostor,
   građevinsko, poljoprivredno i šumsko zemljište) i referentne fiskalne akte Grada Zagreba.

   Izvor (preuzet preko common_net.fetch_url -> red u manifest.jsonl sa SHA-256):
   - Grad Zagreb, Procjeniteljsko povjerenstvo: Izvješće o tržištu nekretnina Grada Zagreba za 2025. godinu
     URL: https://www.zagreb.hr/UserDocsImages/segi/Izvjesce%20o%20trzistu%20nekretnina_Grad%20Zagreb_%202025.pdf
     Poglavlja: 3.2.12 GZ raspon kupoprodajnih cijena prema namjeni i mogućnosti gradnje (8 zona),
                3.2.14 GZ kupoprodaja po naselju (52 naselja),
                3.2.4 stanovi po naselju, 3.2.11 poslovni prostori, 3.2.15-17 poljoprivredno, 3.2.18-20 šumsko.
   - Fiskalni kontekst (Grad Zagreb, Službeni glasnik Grada Zagreba):
     - Odluka o lokalnim porezima Grada Zagreba (Sl. gl. GZ 42/23; izmjena 32/26 — porez na nekretnine 5,00 EUR/m² u 2025-2026, 8,00 EUR/m² od 01.01.2027, jedinstvena stopa bez zona)
     - Odluka o komunalnoj naknadi (Sl. gl. GZ 4/19, 11/20, 29/22, 3/23, 33/23 — 9 zona I–IX)
     - Odluka o komunalnom doprinosu (Sl. gl. GZ 4/19, 22/20, 42/23 — zone I–IV + V/VI, 18,35 / 18,00 / 16,00 / 12,00 EUR/m³)

   Izlaz:
   - curated/analysis/bid_rent_tax_zones_zg_2026.csv        (iste kolone kao bid_rent_tax_zones_bg_np_2026.csv + izvor_akt + izvor_strana; 8 zakonskih GZ zona namene/položaja)
   - curated/analysis/bid_rent_tax_zones_zg_2026_naselja.csv (52 naselja Grada Zagreba iz pogl. 3.2.14 sa ukrštenim stan/PP/PZ/ŠZ cenama)
   - curated/analysis/bid_rent_tax_zones_zg_2026_obuhvat.json
   - curated/analysis/op2_zg_2026.md / .json
   - raw/zagreb/op2/izvjesce_trziste_nekretnina_zg_2025.pdf + .txt

   Pokretanje: python 92_op2_poreske_zone_zg.py   (iz scripts/)
   Offline test: python test_92_op2_zg_offline.py (bez mreže, nad sačuvanim izvodom)
"""
from _paths import DB_DIR, rel
import csv
import json
import re
from pathlib import Path
from pypdf import PdfReader

from common_net import fetch_url, append_manifest, sha256_file

BASE = Path(str(DB_DIR))
RAW = BASE / "raw" / "zagreb" / "op2"
CUR = BASE / "curated" / "analysis"
RAW.mkdir(parents=True, exist_ok=True)
CUR.mkdir(parents=True, exist_ok=True)

PDF_URL = "https://www.zagreb.hr/UserDocsImages/segi/Izvjesce%20o%20trzistu%20nekretnina_Grad%20Zagreb_%202025.pdf"
AKT_NAZIV = "Izvješće o tržištu nekretnina za područje Grada Zagreba za 2025. godinu (Procjeniteljsko povjerenstvo Grada Zagreba, objavljeno 2026.; Zakon o procjeni vrijednosti nekretnina NN 78/15)"

HEADER = [
    "city_id", "zone_name", "zone_rank", "polygon_count", "total_area_km2", "pop_2022_settlements",
    "stan_eur_m2", "kuca_eur_m2", "poslovne_eur_m2", "gradj_zem_eur_m2", "polj_zem_eur_m2", "sumsko_zem_eur_m2",
    "geometry_bases", "geojson_file", "eff_dist_km", "centroid_dist_km", "mean_vertex_dist_km", "min_dist_km",
    "max_dist_km", "poly_count", "dist_method", "ratio_poslovno_stan", "ratio_gradj_polj", "land_share_apt_pct",
    "izvor_akt", "izvor_strana",
]

# 8 zakonskih GZ kategorija iz pogl. 3.2.12 (str. 17 dokumenta / PDF str. 22), rangirano od najskupljeg centra ka obodu
GZ_ZONES_SPEC = [
    (1, "M1 — visoka gradnja, središnji dio grada", r"M1\s*[–-]\s*MJEŠOVITA\s+NAMJENA\s*[–-]\s*visoka\s+gradnja,\s*SREDIŠNJI\s+DIO\s+GRADA"),
    (2, "S — stambena visoka gradnja, središnji dio grada", r"S\s*[–-]\s*STAMBENA\s+NAMJENA\s*[–-]\s*visoka\s+gradnja,\s*SREDIŠNJI\s+DIO\s+GRADA"),
    (3, "M1, M2 — mješovita visoka gradnja (širi grad)", r"M1,\s*M2\s*[–-]\s*MJEŠOVITA\s+NAMJENA\s*[–-]\s*visoka\s+gradnja"),
    (4, "S, M1, M2 — stambena i mješovita niska gradnja", r"S,\s*M1,\s*M2\s*[–-]\s*STAMBENA\s+I\s+MJEŠOVITA\s+NAMJENA\s*[–-]\s*niska\s+gradnja"),
    (5, "K, K1, K2 — poslovna i trgovačka namjena", r"K,\s*K1,\s*K2\s*[–-]\s*POSLOVNA\s+I\s+TRGOVAČKA\s+NAMJENA"),
    (6, "G — gospodarska namjena", r"G\s*[–-]\s*GOSPODARSKA\s+NAMJENA"),
    (7, "I — proizvodna namjena", r"I\s*[–-]\s*PROIZVODNA\s+NAMJENA3?"),
    (8, "GP — građevinsko područje (PPGZ obod)", r"GP_IZGRAĐENO\s+I\s+NEIZGRAĐENO\s+GRAĐEVINSKO\s+PODRUČJE\s*\(PPGZ\)"),
]


def eur_num(s: str) -> float:
    return float(s.strip().replace(".", "").replace(",", "."))


def extract_pdf_text(pdf_path: Path) -> str:
    rd = PdfReader(str(pdf_path))
    parts = []
    for i, pg in enumerate(rd.pages, 1):
        parts.append(f"\n=== PAGE {i} ===\n" + (pg.extract_text() or ""))
    return "\n".join(parts)


def parse_city_averages(txt: str) -> dict:
    """Izvuci gradske ukupne proseke iz pogl. 3.2.1, 3.2.8, 3.2.12, 3.2.15, 3.2.18."""
    body = txt[txt.find("=== PAGE 6 ==="):] if "=== PAGE 6 ===" in txt else txt
    def grab(pattern):
        m = re.search(pattern, body, flags=re.S)
        if not m:
            return None
        return {
            "count": int(m.group(1).replace(".", "")),
            "value_eur": eur_num(m.group(2)),
            "area_m2": eur_num(m.group(3)),
            "avg_eur_m2": eur_num(m.group(4)),
        }

    num = r"([\d.]+,\d{2})"
    return {
        "stan": grab(r"3\.2\.1\.\s*STAN/APARTMAN.*?(\d[\d.]*)\s+" + num + r"\s*€\s+" + num + r"\s*m²\s+" + num + r"\s*€/m²"),
        "poslovni": grab(r"3\.2\.8\.\s*PP\s*[–-]\s*POSLOVNI PROSTOR.*?(\d[\d.]*)\s+" + num + r"\s*€\s+" + num + r"\s*m²\s+" + num + r"\s*€/m²"),
        "gradj_zem": grab(r"3\.2\.12\.\s*GZ\s*[–-]\s*GRAĐEVINSKO ZEMLJIŠTE.*?(\d[\d.]*)\s+" + num + r"\s*€\s+" + num + r"\s*m²\s+" + num + r"\s*€/m²"),
        "polj_zem": grab(r"3\.2\.15\.\s*PZ\s*[–-]\s*POLJOPRIVREDNO ZEMLJIŠTE.*?(\d[\d.]*)\s+" + num + r"\s*€\s+" + num + r"\s*m²\s+" + num + r"\s*€/m²"),
        "sumsko_zem": grab(r"3\.2\.18\.\s*ŠZ\s*[–-]\s*ŠUMSKO ZEMLJIŠTE.*?(\d[\d.]*)\s+" + num + r"\s*€\s+" + num + r"\s*m²\s+" + num + r"\s*€/m²"),
    }


def parse_gz_zones(txt: str) -> list:
    """Parsira tabelu iz pogl. 3.2.12 (PDF str. 22 / dok. str. 17): 8 GZ zona sa min/max EUR/m2."""
    m = re.search(r"=== PAGE 22 ===(.*?)=== PAGE 23 ===", txt, flags=re.S)
    sec = m.group(1) if m else txt
    # normalizuj višeredne ćelije u jedan tok
    flat = re.sub(r"\s+", " ", sec)
    # pronađi sve parove MIN € / MAX € u tabeli (pre "Grafikon 10")
    tab = flat.split("Grafikon 10")[0]
    zones = []
    for rank, label, pat in GZ_ZONES_SPEC:
        # u PDF-u ponekad brojevi stoje između redova naziva (npr. GP_IZGRAĐENO... 15,00 €/m² 200,00 €/m² PODRUČJE)
        # zato tražimo kontekst oko početka obrasca ili punog obrasca
        m_full = re.search(pat + r"\s*([\d.]+,\d{2})\s*€/m²\s*([\d.]+,\d{2})\s*€/m²", tab)
        if not m_full:
            # za višeredni slučaj gde brojevi dolaze usred naziva (GP_IZGRAĐENO, S/M1/M2 niska, S visoka, M1 visoka)
            key = pat.split(r"\s*")[0] if rank == 8 else None
            # fleksibilno uparivanje: dozvoli da par cena stoji bilo gde između delova naziva ili odmah posle
            if rank == 8:
                m_full = re.search(r"GP_IZGRAĐENO I NEIZGRAĐENO GRAĐEVINSKO\s+([\d.]+,\d{2})\s*€/m²\s*([\d.]+,\d{2})\s*€/m²\s+PODRUČJE\s*\(PPGZ\)", tab)
            elif rank == 4:
                m_full = re.search(r"S,\s*M1,\s*M2\s*[–-]\s*STAMBENA I MJEŠOVITA NAMJENA\s*[–-]\s*niska\s+([\d.]+,\d{2})\s*€/m²\s*([\d.]+,\d{2})\s*€/m²\s+gradnja", tab)
            elif rank == 2:
                m_full = re.search(r"S\s*[–-]\s*STAMBENA NAMJENA\s*[–-]\s*visoka gradnja,\s*SREDIŠNJI\s+([\d.]+,\d{2})\s*€/m²\s*([\d.]+,\d{2})\s*€/m²\s+DIO GRADA", tab)
            elif rank == 1:
                m_full = re.search(r"M1\s*[–-]\s*MJEŠOVITA NAMJENA\s*[–-]\s*visoka gradnja,\s*SREDIŠNJI\s+([\d.]+,\d{2})\s*€/m²\s*([\d.]+,\d{2})\s*€/m²\s+DIO GRADA", tab)
        if not m_full:
            raise ValueError(f"Nije pronađen raspon za GZ zonu rank={rank} ({label})")
        lo_s, hi_s = m_full.group(1), m_full.group(2)
        lo, hi = eur_num(lo_s), eur_num(hi_s)
        zones.append({
            "zone_rank": rank,
            "zone_name": label,
            "lo_eur_m2": lo,
            "hi_eur_m2": hi,
            "mid_eur_m2": round((lo + hi) / 2, 2),
            "raspon_doslovno": f"{lo_s} – {hi_s} €/m²",
            "lo_str": lo_s,
            "hi_str": hi_s,
        })
    return zones


def parse_settlement_table(txt: str, start_marker: str, end_marker: str) -> dict:
    """Parsira tabelu po naseljima: NASELJE BROJ VRIJEDNOST € POVRŠINA m² CIJENA €/m²."""
    body = txt[txt.find("=== PAGE 6 ==="):] if "=== PAGE 6 ===" in txt else txt
    m = re.search(start_marker + r"(.*?)" + end_marker, body, flags=re.S)
    if not m:
        return {}
    block = m.group(1)
    block = re.sub(r"=== PAGE \d+ ===", "\n", block)
    out = {}
    row_re = re.compile(
        r"^\s*([A-ZČĆŽŠĐ][A-ZČĆŽŠĐ0-9 \-/]+?)\s+(\d[\d.]*)\s+([\d.]+,\d{2})\s*€\s+([\d.]+,\d{2})\s*m²\s+([\d.]+,\d{2})\s*€/m²\s*$",
        flags=re.M,
    )
    for rm in row_re.finditer(block):
        nas = re.sub(r"\s+", " ", rm.group(1)).strip()
        if nas.startswith("UKUPNO") or nas.startswith("GRAD/"):
            continue
        out[nas] = {
            "count": int(rm.group(2).replace(".", "")),
            "value_eur": eur_num(rm.group(3)),
            "area_m2": eur_num(rm.group(4)),
            "avg_eur_m2": eur_num(rm.group(5)),
            "avg_str": rm.group(5),
        }
    return out


def fetch_source():
    pdf_p = RAW / "izvjesce_trziste_nekretnina_zg_2025.pdf"
    txt_p = RAW / "izvjesce_trziste_nekretnina_zg_2025.txt"
    if not (pdf_p.exists() and pdf_p.stat().st_size > 100000):
        rec = fetch_url(
            PDF_URL,
            dest=pdf_p,
            city="zagreb",
            layer="op2_zg_zone_trziste_2025",
            source_name=AKT_NAZIV,
            timeout=60,
            retries=2,
        )
        print("fetch zg pdf:", rec.get("ok"), rec.get("http_status"), rec.get("bytes"), flush=True)
        if not rec.get("ok"):
            raise RuntimeError(f"Neuspelo preuzimanje {PDF_URL}: {rec}")
    txt = extract_pdf_text(pdf_p)
    txt_p.write_text(txt, encoding="utf-8")
    append_manifest({
        "ok": True,
        "city": "zagreb",
        "layer": "op2_zg_zone_trziste_2025_izvod",
        "source_name": "izvedeno: ekstrakcija teksta iz izvjesce_trziste_nekretnina_zg_2025.pdf (alat 92, OP2 krug 2)",
        "url": "file://raw/zagreb/op2/izvjesce_trziste_nekretnina_zg_2025.pdf",
        "http_status": 200,
        "bytes": txt_p.stat().st_size,
        "sha256": sha256_file(txt_p),
        "local_path": rel(txt_p),
    })
    return pdf_p, txt_p, txt


def main():
    pdf_p, txt_p, txt = fetch_source()
    avgs = parse_city_averages(txt)
    zones = parse_gz_zones(txt)
    gz_nas = parse_settlement_table(txt, r"3\.2\.14\.\s*Građevinsko zemljište", r"3\.2\.15\.\s*PZ")
    st_nas = parse_settlement_table(txt, r"3\.2\.4\.\s*Stan/apartman", r"3\.2\.5\.\s*OK")
    pp_nas = parse_settlement_table(txt, r"3\.2\.11\.\s*Poslovni prostor", r"3\.2\.12\.\s*GZ")
    pz_nas = parse_settlement_table(txt, r"3\.2\.17\.\s*Poljoprivredno zemljište", r"3\.2\.18\.\s*ŠZ")
    sz_nas = parse_settlement_table(txt, r"3\.2\.20\.\s*Šumsko zemljište", r"3\.3\.\s*PROMJENA")

    polj_city = avgs["polj_zem"]["avg_eur_m2"] if avgs["polj_zem"] else None
    sum_city = avgs["sumsko_zem"]["avg_eur_m2"] if avgs["sumsko_zem"] else None
    stan_city = avgs["stan"]["avg_eur_m2"] if avgs["stan"] else None
    pp_city = avgs["poslovni"]["avg_eur_m2"] if avgs["poslovni"] else None

    rows = []
    for z in zones:
        r_gp = round(z["mid_eur_m2"] / polj_city, 2) if polj_city else ""
        r_ps = round(pp_city / stan_city, 3) if (pp_city and stan_city) else ""
        ls_apt = round(z["mid_eur_m2"] / stan_city * 100.0, 2) if stan_city else ""
        rows.append({
            "city_id": "zagreb",
            "zone_name": z["zone_name"],
            "zone_rank": z["zone_rank"],
            "polygon_count": "",
            "total_area_km2": "",
            "pop_2022_settlements": "",
            "stan_eur_m2": f"{stan_city:.2f}" if stan_city else "",
            "kuca_eur_m2": "",
            "poslovne_eur_m2": f"{pp_city:.2f}" if pp_city else "",
            "gradj_zem_eur_m2": f"{z['mid_eur_m2']:.2f}",
            "polj_zem_eur_m2": f"{polj_city:.2f}" if polj_city else "",
            "sumsko_zem_eur_m2": f"{sum_city:.2f}" if sum_city else "",
            "geometry_bases": "zone_namene_i_polozaja_iz_izvjesca_trzista_2025_bez_gis_poligona",
            "geojson_file": "",
            "eff_dist_km": "", "centroid_dist_km": "", "mean_vertex_dist_km": "",
            "min_dist_km": "", "max_dist_km": "", "poly_count": "", "dist_method": "",
            "ratio_poslovno_stan": f"{r_ps}" if r_ps != "" else "",
            "ratio_gradj_polj": f"{r_gp}" if r_gp != "" else "",
            "land_share_apt_pct": f"{ls_apt}" if ls_apt != "" else "",
            "izvor_akt": f"{AKT_NAZIV}; URL {PDF_URL}",
            "izvor_strana": f"pogl. 3.2.12 (str. 17 / PDF str. 22); raspon {z['raspon_doslovno']}",
        })

    csv_path = CUR / "bid_rent_tax_zones_zg_2026.csv"
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEADER)
        w.writeheader()
        w.writerows(rows)

    # Tabela po naseljima (52 naselja iz 3.2.14 sa ukrštenim cenama)
    nas_rows = []
    for nas, g in sorted(gz_nas.items(), key=lambda kv: -kv[1]["avg_eur_m2"]):
        st = st_nas.get(nas)
        pp = pp_nas.get(nas)
        pz = pz_nas.get(nas)
        sz = sz_nas.get(nas)
        nas_rows.append({
            "city_id": "zagreb",
            "naselje": nas,
            "gz_transakcija": g["count"],
            "gz_vrednost_eur": round(g["value_eur"], 2),
            "gz_povrsina_m2": round(g["area_m2"], 2),
            "gradj_zem_eur_m2": round(g["avg_eur_m2"], 2),
            "stan_eur_m2": round(st["avg_eur_m2"], 2) if st else "",
            "poslovne_eur_m2": round(pp["avg_eur_m2"], 2) if pp else "",
            "polj_zem_eur_m2": round(pz["avg_eur_m2"], 2) if pz else "",
            "sumsko_zem_eur_m2": round(sz["avg_eur_m2"], 2) if sz else "",
            "ratio_gradj_polj": round(g["avg_eur_m2"] / pz["avg_eur_m2"], 2) if (pz and pz["avg_eur_m2"] > 0) else "",
        })
    nas_csv = CUR / "bid_rent_tax_zones_zg_2026_naselja.csv"
    with open(nas_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(nas_rows[0].keys()))
        w.writeheader()
        w.writerows(nas_rows)

    # Fiskalni akti Grada Zagreba (kontekst OP2 + LVC)
    fiskalni_akti = [
        {
            "naziv": "Odluka o lokalnim porezima Grada Zagreba (i Odluka o izmjenama)",
            "glasilo": "Službeni glasnik Grada Zagreba br. 42/23; izmjena br. 32/26 (usvojeno 16.10.2026)",
            "mehanizam": "Porez na nekretnine jedinstven za ceo grad bez prostornih zona: 5,00 EUR/m² (2025–2026), povećano na 8,00 EUR/m² korisne površine od 01.01.2027.",
        },
        {
            "naziv": "Odluka o komunalnoj naknadi Grada Zagreba (pročišćeni tekst)",
            "glasilo": "Službeni glasnik Grada Zagreba br. 4/19, 11/20, 29/22, 3/23, 33/23",
            "mehanizam": "9 zona (I–IX) po opremljenosti komunalnom infrastrukturom (Kz I zona = 1,00); godišnji prihod u proračunu 2026: 110,0 mln EUR (konto 6532).",
        },
        {
            "naziv": "Odluka o komunalnom doprinosu Grada Zagreba",
            "glasilo": "Službeni glasnik Grada Zagreba br. 4/19, 22/20, 42/23",
            "mehanizam": "Zone I–IV (+ V/VI): I. zona 18,35 EUR/m³, II. 18,00 EUR/m³, III. 16,00 EUR/m³, IV. 12,00 EUR/m³; prihod u proračunu 2026: 38,0 mln EUR (konto 6531).",
        },
    ]

    obuhvat = {
        "city_id": "zagreb",
        "krug": "OP2 2/3",
        "godina_izvjesca": 2025,
        "godina_objave": 2026,
        "izvor_pdf_url": PDF_URL,
        "izvor_akt": AKT_NAZIV,
        "gradski_proseci_2025": avgs,
        "gz_zone_namene": zones,
        "broj_naselja_gz": len(nas_rows),
        "naselja_top5": nas_rows[:5],
        "naselja_bottom5": nas_rows[-5:],
        "fiskalni_akti_zagreb": fiskalni_akti,
        "csv": "curated/analysis/bid_rent_tax_zones_zg_2026.csv",
        "csv_naselja": "curated/analysis/bid_rent_tax_zones_zg_2026_naselja.csv",
    }
    (CUR / "bid_rent_tax_zones_zg_2026_obuhvat.json").write_text(json.dumps(obuhvat, ensure_ascii=False, indent=2), encoding="utf-8")
    (CUR / "op2_zg_2026.json").write_text(json.dumps({
        "city_id": "zagreb",
        "krug": "OP2 2/3",
        "godina": 2026,
        "izvor_url": PDF_URL,
        "broj_gz_zona": len(zones),
        "broj_naselja_gz": len(nas_rows),
        "gradski_proseci_2025": avgs,
        "gradijent_gz_zona_mid_x": round(zones[0]["mid_eur_m2"] / zones[-1]["mid_eur_m2"], 2),
        "gradijent_gz_zona_max_min_x": round(zones[0]["hi_eur_m2"] / zones[-1]["lo_eur_m2"], 1),
        "gradijent_naselja_x": round(nas_rows[0]["gradj_zem_eur_m2"] / nas_rows[-1]["gradj_zem_eur_m2"], 2),
        "csv": "curated/analysis/bid_rent_tax_zones_zg_2026.csv",
        "csv_naselja": "curated/analysis/bid_rent_tax_zones_zg_2026_naselja.csv",
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    md = [
        "# OP2 — Zagreb (ZG), krug 2/3: zone cena građevinskog zemljišta iz Izvješća o tržištu nekretnina 2025 (objavljeno 2026)",
        "",
        f"Izvor: **{AKT_NAZIV}**, preuzet preko `common_net.fetch_url` sa SHA-256 zapisom u `manifest.jsonl`.",
        f"URL: {PDF_URL}",
        "",
        "## Gradske rekapitulacije (eNekretnine / ZKC 2025, pogl. 3.2)",
        "",
        "| Kategorija | Transakcija | Ukupna vrednost (EUR) | Površina (m²) | Prosečna cena (EUR/m²) |",
        "|---|---:|---:|---:|---:|",
    ]
    for k, lbl in [
        ("stan", "Stan / apartman (ST)"),
        ("poslovni", "Poslovni prostor (PP)"),
        ("gradj_zem", "Građevinsko zemljište (GZ)"),
        ("polj_zem", "Poljoprivredno zemljište (PZ)"),
        ("sumsko_zem", "Šumsko zemljište (ŠZ)"),
    ]:
        a = avgs[k]
        md.append(f"| {lbl} | {a['count']:,} | {a['value_eur']:,.2f} | {a['area_m2']:,.2f} | **{a['avg_eur_m2']:,.2f}** |")

    md += [
        "",
        "## 8 zakonskih GZ zona prema nameni i položaju (`bid_rent_tax_zones_zg_2026.csv`, pogl. 3.2.12)",
        "",
        "| Rang | Zona / Namena | Raspon (EUR/m²) | Sredina (EUR/m²) | Odnos GZ / polj. (7,06 €/m²) |",
        "|---:|---|---:|---:|---:|",
    ]
    for z in zones:
        rgp = round(z["mid_eur_m2"] / polj_city, 1) if polj_city else 0
        md.append(f"| {z['zone_rank']} | {z['zone_name']} | {z['raspon_doslovno']} | **{z['mid_eur_m2']:,.2f}** | {rgp:.1f}× |")

    md += [
        "",
        f"## Naseljski raspon (`bid_rent_tax_zones_zg_2026_naselja.csv`, {len(nas_rows)} naselja iz pogl. 3.2.14)",
        "",
        f"- **Najskuplja naselja (GZ):** " + ", ".join(f"{r['naselje']} ({r['gradj_zem_eur_m2']:.2f} €/m², n={r['gz_transakcija']})" for r in nas_rows[:5]),
        f"- **Najjeftinija naselja (GZ):** " + ", ".join(f"{r['naselje']} ({r['gradj_zem_eur_m2']:.2f} €/m², n={r['gz_transakcija']})" for r in nas_rows[-5:]),
        f"- **Gradijent:** 8 GZ zona (sredine) = **{round(zones[0]['mid_eur_m2']/zones[-1]['mid_eur_m2'], 1)}×** (ekstrem 6.000 / 15 = **400×**); po naseljima (Veliko Polje 210,78 vs Goranec 6,58 €/m²) = **{round(nas_rows[0]['gradj_zem_eur_m2']/nas_rows[-1]['gradj_zem_eur_m2'], 1)}×**.",
        "",
        "## Fiskalni okvir Grada Zagreba (zašto porez na nekretnine nema zone)",
        "",
        "- **Porez na nekretnine** (Sl. gl. GZ 42/23, izmjena 32/26) u Zagrebu je **jedinstven po m² bez prostornih zona** (5,00 EUR/m² u 2025–2026; 8,00 EUR/m² od 01.01.2027) i čini samo 10,0 mln EUR u proračunu 2026.",
        "- Glavni lokalni prostorno-fiskalni instrumenti u Zagrebu su **komunalna naknada** (9 zona I–IX, **110,0 mln EUR** u 2026), **porez na promet nekretnina** (**56,5 mln EUR**) i **komunalni doprinos** (zone I–IV 18,35–12,00 EUR/m³, **38,0 mln EUR**).",
        "",
        "## Ograničenja",
        "- Poreske zone ne postoje za godišnji porez na nekretnine u Zagrebu; stoga su korišćene zakonske zone vrednosti građevinskog zemljišta iz *Izvješća o tržištu nekretnina 2025* (Zakon o procjeni vrijednosti nekretnina NN 78/15), koje odražavaju stvarno realizovane tržišne cene (a ne poreske osnovice kao u BG/NP).",
        "- Cene u `bid_rent_tax_zones_zg_2026.csv` su sredine zakonskih raspona (EUR/m²); GIS poligoni cjenovnih blokova PPV nisu deo PDF izvješća (geometry kolone su prazne).",
        "",
    ]
    (CUR / "op2_zg_2026.md").write_text("\n".join(md), encoding="utf-8")
    print(f"[SAVED] {rel(csv_path)}: {len(rows)} GZ zona; {rel(nas_csv)}: {len(nas_rows)} naselja; op2_zg_2026.md/.json", flush=True)
    print("DONE 92_op2_poreske_zone_zg.py", flush=True)


if __name__ == "__main__":
    main()
