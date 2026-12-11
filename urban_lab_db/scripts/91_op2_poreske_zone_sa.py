"""91 — OP2 krug 1/3 (Sarajevo, SA): poreske/zemljišne zone iz službenih akata
   objavljenih u "Službene novine Kantona Sarajevo" (2026), preko aktio.ba (pun tekst akata).

   Akti (svi preuzeti preko common_net.fetch_url -> red u manifest.jsonl sa SHA-256):
   - Općina Centar,    Sl. novine KS 24/2026, aktio.ba/act/113930, broj 01-27-172/26 od 04.06.2026
       "Odluka o utvrđivanju visine naknade za građevinsko, poljoprivredno i gradsko građevinsko
        zemljište u 2026. godini" — tabela ZONA | ULICA | TRŽIŠNA VRIJEDNOST (EKSTRA, I–IV zona)
   - Općina Stari Grad, Sl. novine KS 14/2026, aktio.ba/act/112801, broj 02-45-178/26 od 26.03.2026
       "Odluka o utvrđivanju visine naknade za građevinsko, poljoprivredno i gradsko građevinsko
        zemljište na području Općine Stari Grad Sarajevo u 2026. godini" — tabela ZONA | TRŽIŠNA CIJENA (I–VI)
   - Općina Novi Grad, Sl. novine KS 15/2026, aktio.ba/act/113374, broj 01-02-8773/26 od 06.04.2026
       "Odluka o utvrđivanju visine naknade za gradsko građevinsko, ostalo građevinsko i
        poljoprivredno zemljište za 2026. godinu po 1 m²" — član 3, tabela Zona | Naselje | Tržišna
        vrijednost (II A, II B, III, IV A, IV B, V); član 4: šumsko/neplodno 4–10 KM
   - Općina Ilijaš,    Sl. novine KS 8/2026,  aktio.ba/act/39877, broj 01/1-02-398-14/26 od 16.02.2026
       "Odluka o utvrđivanju raspona cijena za neizgrađeno građevinsko zemljište prema zonama
        građevinskog zemljišta u općini Ilijaš za 2026. godinu" — član 1: zona III 95–120, IV 50–95,
        V 25–50, VI 5–25 KM/m²

   Izlaz:
   - curated/analysis/bid_rent_tax_zones_sa_2026.csv  (iste kolone kao bid_rent_tax_zones_bg_np_2026.csv
     + izvor_akt + izvor_strana; gradj_zem_eur_m2 = sredina raspona KM/m² / 1.95583)
   - curated/analysis/bid_rent_tax_zones_sa_2026_obuhvat.json (obuhvat zona: ulice/naselja, raspon KM, akt)
   - curated/analysis/op2_sa_2026.md/.json (akti sa naziv/broj glasila/datum/URL + ograničenja)
   - raw/sarajevo/op2/act_<id>.html + act_<id>.txt (sačuvani izvod za offline test)

   Pokretanje: python 91_op2_poreske_zone_sa.py   (iz scripts/)
   Offline test: python test_91_op2_sa_offline.py (bez mreže, nad sačuvanim izvodom)
"""
from _paths import DB_DIR, rel
import csv
import html
import json
import re
import sys
from pathlib import Path

from common_net import fetch_url, append_manifest, sha256_file

BASE = Path(str(DB_DIR))
RAW = BASE / "raw" / "sarajevo" / "op2"
CUR = BASE / "curated" / "analysis"
RAW.mkdir(parents=True, exist_ok=True)
CUR.mkdir(parents=True, exist_ok=True)

KM_EUR = 1.95583  # fiksni kurs BAM/EUR

# akti: (aktio_id, opcina, glasilo KS, broj akta, datum akta, naziv akta, clan/tabela, nacin_parsjanja)
AKTI = [
    dict(id=113930, opcina="Centar", glasilo="24/2026", issue=24, broj="01-27-172/26", datum="2026-06-04",
         naziv="Odluka o utvrđivanju visine naknade za građevinsko, poljoprivredno i gradsko građevinsko zemljište u 2026. godini (Općina Centar Sarajevo)",
         clan="član 2, tabela (ZONA | ULICA | TRŽIŠNA VRIJEDNOST)", nacin="tabela"),
    dict(id=112801, opcina="Stari Grad", glasilo="14/2026", issue=14, broj="02-45-178/26", datum="2026-03-26",
         naziv="Odluka o utvrđivanju visine naknade za građevinsko, poljoprivredno i gradsko građevinsko zemljište na području Općine Stari Grad Sarajevo u 2026. godini",
         clan="tabela (ZONA | TRŽIŠNA CIJENA)", nacin="tabela"),
    dict(id=113374, opcina="Novi Grad", glasilo="15/2026", issue=15, broj="01-02-8773/26", datum="2026-04-06",
         naziv="Odluka o utvrđivanju visine naknade za gradsko građevinsko, ostalo građevinsko i poljoprivredno zemljište za 2026. godinu po 1 m² (Općina Novi Grad Sarajevo)",
         clan="član 3, tabela (Zona | Naselje | Tržišna vrijednost)", nacin="tabela"),
    dict(id=39877, opcina="Ilijaš", glasilo="8/2026", issue=8, broj="01/1-02-398-14/26", datum="2026-02-16",
         naziv="Odluka o utvrđivanju raspona cijena za neizgrađeno građevinsko zemljište prema zonama građevinskog zemljišta u općini Ilijaš za 2026. godinu",
         clan="član 1, stavovi (1)-(4)", nacin="tekst"),
]

ROMAN = {"EKSTRA": 0, "I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8}


def zone_rank(zona_label: str) -> int:
    m = re.match(r"\s*(EKSTRA|I{1,3}V?|IV|V?I{0,3})\b", zona_label.upper().replace("ZONA", "").strip())
    base = re.match(r"(EKSTRA|[IVX]+)", zona_label.upper().replace("ZONA", "").strip())
    if not base:
        return 9
    return ROMAN.get(base.group(1), 9)


def km_number(s: str) -> float:
    """'1.701,00' -> 1701.00 ; '800,00' -> 800.0"""
    s = s.strip().replace(".", "").replace(",", ".")
    return float(s)


def parse_range(text: str):
    """Iz teksta izvuci prvi raspon 'lo – hi KM' (dozvoljava 'od lo do hi KM', 'lo-hi KM', 'lo KM – hi KM')."""
    nums = re.findall(r"\d[\d.]*\,\d{2}", text)
    if len(nums) >= 2:
        return km_number(nums[0]), km_number(nums[1]), f"{nums[0]} – {nums[1]} KM/m²"
    if len(nums) == 1:
        return km_number(nums[0]), km_number(nums[0]), f"{nums[0]} KM/m²"
    return None, None, None


def html_to_text(s: str) -> str:
    s = re.sub(r"<script.*?</script>", "", s, flags=re.S)
    s = re.sub(r"<style.*?</style>", "", s, flags=re.S)
    s = re.sub(r"<[^>]+>", "\n", s)
    return html.unescape(s)


def table_rows(s: str):
    """Sve tabele iz HTML-a kao liste redova (liste ćelija, očišćene)."""
    out = []
    for tm in re.finditer(r"<table[^>]*>(.*?)</table>", s, flags=re.S):
        rows = []
        for r in re.findall(r"<tr[^>]*>(.*?)</tr>", tm.group(1), flags=re.S):
            cells = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip()
                     for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, flags=re.S)]
            if any(cells):
                rows.append(cells)
        if rows:
            out.append(rows)
    return out


def parse_tabela_zona(akt, html_src):
    """Tabela zona za akte sa tabelom: vrati listu dict(zona, obuhvat, lo, hi, raspon)."""
    zones = []
    for rows in table_rows(html_src):
        header = " ".join(rows[0]).upper() if rows else ""
        if "ZONA" not in header:
            continue
        for r in rows[1:]:
            cells = [c for c in r if c]
            if len(cells) < 2:
                continue
            zona = cells[0]
            # raspon je u poslednjoj ćeliji koja sadrži KM
            raspon_cell = ""
            for c in reversed(cells):
                if "KM" in c.upper():
                    raspon_cell = c
                    break
            lo, hi, raspon = parse_range(raspon_cell)
            if lo is None:
                continue
            obuhvat = "; ".join(cells[1:-1]) if len(cells) > 2 else ""
            if "KM" in obuhvat.upper():
                obuhvat = ""
            zones.append(dict(zona=zona.strip(), obuhvat=obuhvat, lo=lo, hi=hi, raspon=raspon))
    return zones


def parse_tekst_zona(akt, text):
    """Član 1 sa stavovima 'zona III - cijena od 95,00 do 120,00 KM po 1 m2'."""
    zones = []
    for m in re.finditer(r"zona\s+([IVX]+)\s*[-–]\s*cijena od\s*([\d.]*\,\d{2})\s*(?:KM\s*)?do\s*([\d.]*\,\d{2})\s*KM", text, flags=re.I):
        zona = m.group(1).upper()
        lo, hi = km_number(m.group(2)), km_number(m.group(3))
        zones.append(dict(zona=zona, obuhvat="", lo=lo, hi=hi, raspon=f"{m.group(2)} – {m.group(3)} KM/m²"))
    return zones


def fetch_all():
    """Preuzmi akte i sadržaje brojeva glasila preko common_net.fetch_url (manifest + SHA).
    Ako je izvod već sačuvan (html+txt), preskače se ponovno preuzimanje (manifest je dnevnik)."""
    saved = {}
    for akt in AKTI:
        html_p = RAW / f"act_{akt['id']}.html"
        txt_p = RAW / f"act_{akt['id']}.txt"
        iss_p = RAW / f"ks_2026_{akt['issue']:02d}_sadrzaj.html"
        if not (html_p.exists() and html_p.stat().st_size > 1000):
            rec = fetch_url(f"https://aktio.ba/act/{akt['id']}", dest=html_p, city="sarajevo",
                            layer="op2_sa_zone_akte_2026",
                            source_name=(f"Sl. novine KS {akt['glasilo']} — {akt['naziv']} "
                                         f"(broj {akt['broj']} od {akt['datum']}) — aktio.ba/act/{akt['id']}"),
                            timeout=40, retries=1)
            print("akt", akt["id"], akt["opcina"], rec.get("ok"), rec.get("http_status"), rec.get("bytes"), flush=True)
        if not (iss_p.exists() and iss_p.stat().st_size > 1000):
            rec2 = fetch_url(f"https://aktio.ba/browse/ks/2026/{akt['issue']}", dest=iss_p, city="sarajevo",
                             layer="op2_sa_zone_akte_2026",
                             source_name=f"aktio.ba sadržaj broja {akt['glasilo']} Sl. novina KS (spisak akata)",
                             timeout=40, retries=1)
            print("  issue", akt["issue"], rec2.get("ok"), flush=True)
        src = html_p.read_text(encoding="utf-8", errors="replace") if html_p.exists() else ""
        txt = html_to_text(src)
        txt_p.write_text(txt, encoding="utf-8")
        # izvedeni fajl (ekstrakcija teksta) dobija svoj manifest red, kao u 15b za geojson
        append_manifest({
            "ok": True, "city": "sarajevo", "layer": "op2_sa_zone_akte_2026_izvod",
            "source_name": f"izvedeno: ekstrakcija teksta iz act_{akt['id']}.html (alat 91, OP2 krug 1)",
            "url": f"file://raw/sarajevo/op2/act_{akt['id']}.html",
            "http_status": 200, "bytes": txt_p.stat().st_size, "sha256": sha256_file(txt_p),
            "local_path": rel(txt_p),
        })
        saved[akt["id"]] = (src, txt)
    return saved


def build_rows(saved):
    rows = []
    obuhvat = []
    for akt in AKTI:
        src, txt = saved[akt["id"]]
        zones = parse_tabela_zona(akt, src) if akt["nacin"] == "tabela" else parse_tekst_zona(akt, txt)
        print(f"{akt['opcina']}: {len(zones)} zona iz akta {akt['id']}", flush=True)
        for z in zones:
            mid_km = round((z["lo"] + z["hi"]) / 2, 2)
            eur = round(mid_km / KM_EUR, 2)
            izvor_akt = (f"{akt['naziv']}; Općinsko vijeće {akt['opcina']}, broj {akt['broj']} od {akt['datum']}, "
                         f"objavljeno u \"Službene novine Kantona Sarajevo\" br. {akt['glasilo']}; "
                         f"URL https://aktio.ba/act/{akt['id']}")
            izvor_strana = f"{akt['clan']}; raspon {z['raspon']} (aktio.ba/act/{akt['id']})"
            zlabel = z["zona"] if z["zona"].upper().endswith("ZONA") else f"{z['zona']} zona"
            rows.append({
                "city_id": "sarajevo",
                "zone_name": f"{akt['opcina']} — {zlabel}",
                "zone_rank": zone_rank(z["zona"]),
                "polygon_count": "", "total_area_km2": "", "pop_2022_settlements": "",
                "stan_eur_m2": "", "kuca_eur_m2": "", "poslovne_eur_m2": "",
                "gradj_zem_eur_m2": f"{eur:.2f}",
                "polj_zem_eur_m2": "", "sumsko_zem_eur_m2": "",
                "geometry_bases": "zone_obuhvat_iz_akta_ulice_naselja_bez_gis_poligona",
                "geojson_file": "",
                "eff_dist_km": "", "centroid_dist_km": "", "mean_vertex_dist_km": "",
                "min_dist_km": "", "max_dist_km": "", "poly_count": "", "dist_method": "",
                "ratio_poslovno_stan": "", "ratio_gradj_polj": "", "land_share_apt_pct": "",
                "izvor_akt": izvor_akt,
                "izvor_strana": izvor_strana,
            })
            obuhvat.append({
                "city_id": "sarajevo", "opcina": akt["opcina"], "zona": z["zona"],
                "zone_rank": zone_rank(z["zona"]),
                "obuhvat_ulice_naselja": z["obuhvat"],
                "raspon_km_m2": [z["lo"], z["hi"]], "raspon_doslovno": z["raspon"],
                "sredina_km_m2": mid_km, "gradj_zem_eur_m2": eur,
                "akt": {"aktio_id": akt["id"], "url": f"https://aktio.ba/act/{akt['id']}",
                        "glasilo": f"Službene novine Kantona Sarajevo br. {akt['glasilo']}",
                        "broj": akt["broj"], "datum": akt["datum"], "naziv": akt["naziv"], "clan": akt["clan"]},
            })
    return rows, obuhvat


HEADER = ["city_id", "zone_name", "zone_rank", "polygon_count", "total_area_km2", "pop_2022_settlements",
          "stan_eur_m2", "kuca_eur_m2", "poslovne_eur_m2", "gradj_zem_eur_m2", "polj_zem_eur_m2", "sumsko_zem_eur_m2",
          "geometry_bases", "geojson_file", "eff_dist_km", "centroid_dist_km", "mean_vertex_dist_km", "min_dist_km",
          "max_dist_km", "poly_count", "dist_method", "ratio_poslovno_stan", "ratio_gradj_polj", "land_share_apt_pct",
          "izvor_akt", "izvor_strana"]


def main():
    saved = fetch_all()
    rows, obuhvat = build_rows(saved)

    csv_path = CUR / "bid_rent_tax_zones_sa_2026.csv"
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEADER)
        w.writeheader()
        w.writerows(rows)
    print(f"[SAVED] {rel(csv_path)}: {len(rows)} redova zona", flush=True)

    obuhvat_path = CUR / "bid_rent_tax_zones_sa_2026_obuhvat.json"
    obuhvat_path.write_text(json.dumps({
        "city_id": "sarajevo", "godina": 2026, "kurs_km_eur": KM_EUR,
        "napomena": "Zone iz službenih akata u Sl. novinama KS 2026 (aktio.ba pun tekst). gradj_zem_eur_m2 = sredina raspona KM/m² / 1,95583. Obuhvati (ulice/naselja) su tekstualni iz akta; GIS poligoni nisu deo akta.",
        "akti": [{k: a[k] for k in ("id", "opcina", "glasilo", "broj", "datum", "naziv", "clan")} for a in AKTI],
        "zone": obuhvat,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[SAVED] {rel(obuhvat_path)}: {len(obuhvat)} zona", flush=True)

    # kratki izvestaj
    po_opcini = {}
    for r in rows:
        po_opcini.setdefault(r["zone_name"].split(" — ")[0], []).append(r)
    md = ["# OP2 — Sarajevo (SA), krug 1/3: zone naknade za zemljište iz Sl. novina KS 2026",
          "",
          "Datum: 2026-12-11 · Sesija: c1797014879543rr2m · Izvor: aktio.ba (pun tekst akata iz Službenih novina Kantona Sarajevo),",
          "svaki preuzet preko common_net.fetch_url sa redom u manifest.jsonl (SHA-256). Kurs 1 EUR = 1,95583 KM.",
          "",
          "## Akti (naziv, broj glasila, datum, URL)",
          ""]
    for a in AKTI:
        md.append(f"- **{a['opcina']}** — {a['naziv']}")
        md.append(f"  - glasilo: Službene novine Kantona Sarajevo br. **{a['glasilo']}**; akt broj {a['broj']} od {a['datum']}; URL https://aktio.ba/act/{a['id']}")
    md += ["", "## Zone digitalizovane (bid_rent_tax_zones_sa_2026.csv)", "",
           "| Općina | Zone | Rasponi KM/m² |", "|---|---|---|"]
    for opc, rs in po_opcini.items():
        md.append(f"| {opc} | {len(rs)} ({', '.join(r['zone_name'].split(' — ')[1].replace(' zona','') for r in rs)}) | "
                  + "; ".join(json.loads(json.dumps(r)) and r["izvor_strana"].split("; raspon ")[1].split(" (")[0] for r in rs) + " |")
    md += ["", "## Ograničenja",
           "- Zone su definisane tekstualno u aktu (ulice/naselja); GIS poligoni ne postoje u aktu — geometry kolone ostaju prazne.",
           "- Akti daju raspon tržišne vrijednosti zemljišta (KM/m²); u CSV je sredina raspona / 1,95583 (gradj_zem_eur_m2).",
           "- Općine Ilidža, Novo Sarajevo, Vogošća, Hadžići, Trnovo u 2026. imaju akte o renti po zonama (procenat građevinske cijene),",
           "  ali nije nađen akt o rasponu cijena zemljišta po zonama u svih 48 brojeva KS 2026 (skenirano preko aktio.ba) — te općine nisu u CSV;",
           "  njihove rente po zonama: Novi Grad 15/2026 (act/113373), Stari Grad 14/2026 (act/112802), Ilidža 14/2026 (act/112791),",
           "  Novo Sarajevo 17/2026 (act/113141), Trnovo 12/2026 (act/106624).",
           "- Porez na nekretnine (godišnji) u KS nema zone u aktu — osnovica je prometna vrijednost koju utvrđuje komisija (Zakon o porezu na promet",
           "  nekretnina i naslijeđe i poklone KS 28/18); zone postoje za naknade za zemljište (ovde korišćene).",
           ""]
    md_path = CUR / "op2_sa_2026.md"
    md_path.write_text("\n".join(md), encoding="utf-8")
    (CUR / "op2_sa_2026.json").write_text(json.dumps({
        "city_id": "sarajevo", "krug": "OP2 1/3", "godina": 2026, "kurs_km_eur": KM_EUR,
        "akti": [{k: a[k] for k in ("id", "opcina", "glasilo", "issue", "broj", "datum", "naziv", "clan")} for a in AKTI],
        "broj_zona": len(rows), "po_opcini": {k: len(v) for k, v in po_opcini.items()},
        "csv": "curated/analysis/bid_rent_tax_zones_sa_2026.csv",
        "obuhvat": "curated/analysis/bid_rent_tax_zones_sa_2026_obuhvat.json",
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[SAVED] {rel(md_path)} + op2_sa_2026.json", flush=True)
    print("DONE 91_op2_poreske_zone_sa.py", flush=True)


if __name__ == "__main__":
    main()
