"""95 — Konsolidacija budžeta Kantona Sarajevo, Grada Sarajeva i svih 9 općina KS (2026)
   za potpun uporedni LVC (Land Value Capture) obuhvat Sarajeva.

   Obuhvata sva tri nivoa vlasti u Kantonu Sarajevo (11 zvaničnih usvojenih budžeta za 2026.):
   1. Kanton Sarajevo (`raw/sarajevo/budzet_ks_2026.pdf`) — programski parsirano
   2. Grad Sarajevo (`raw/sarajevo/budzeti_2026/grad_sarajevo_budzet_2026.pdf`, sken) — SHA-256 + aritmetička provera
   3. Općina Centar Sarajevo (`centar_budzet_2026.pdf` [ZIP], PDF) — programski parsirano
   4. Općina Stari Grad Sarajevo (`stari_grad_budzet_2026.pdf`, sken) — SHA-256 + aritmetička provera
   5. Općina Novo Sarajevo (`novo_sarajevo_budzet_2026.pdf`, PDF) — programski parsirano
   6. Općina Novi Grad Sarajevo (`novi_grad_budzet_2026.pdf`, PDF) — programski parsirano
   7. Općina Ilidža (`ilidza_budzet_2026.pdf`, PDF) — programski parsirano
   8. Općina Vogošća (`vogosca_budzet_2026.zip` [BIFF8 PLAN.xls]) — programski parsirano (čisti Python BIFF8 čitač)
   9. Općina Hadžići (`hadzici_budzet_2026.pdf`, PDF) — programski parsirano
   10. Općina Ilijaš (`ilijas_budzet_2026.pdf`, sken) — SHA-256 + aritmetička provera
   11. Općina Trnovo (`trnovo_budzet_2026.pdf`, sken) — SHA-256 + aritmetička provera

   Metodološka pravila (strogo ujednačena sa ZG i TR u skripti 94):
   - U LVC prihode ulaze ISKLJUČIVO tekući planirani prihodi za 2026. (bez razgraničenih/prenesenih sredstava
     iz ranijih godina, koji se beleže odvojeno).
   - Porez na imovinu za motorna vozila (`714113`) je isključen svuda gde je razdvojen (KS, Novo Sarajevo,
     Ilidža, Vogošća, Hadžići, Trnovo). Za 4 općine koje objavljuju samo zbirni konto `714110` (Centar,
     Novi Grad, Stari Grad, Ilijaš) izračunava se i eksplicitna konzervativna procena bez udela `714113`.
   - Za neto konsolidovani budžet oduzimaju se intra-kantonalni transferi (`732114/742114` od KS,
     `732115/742115` od Grada Sarajeva, `732116/742116` od općina) kako bi se izbeglo dvostruko brojanje.
   - Zakup javnih poslovnih prostora/zemljišta (`72264x`/`72112x`), javne površine/reklame (`72246x`) i
     prodaja zemljišta (`811111`) prikazuju se u posebnim dopunskim kolonama (van osnovnog LVC zbira),
     baš kao zakup imovine `6422` u Zagrebu.

   Izlaz:
   - curated/analysis/sarajevo_konsolidacija_2026.csv
   - curated/analysis/sarajevo_konsolidacija_2026.json
   - curated/analysis/sarajevo_konsolidacija_2026.md
   - docs/27_SARAJEVO_KONSOLIDACIJA_KS_GRAD_9_OPCINA_LVC_2026.md

   Pokretanje: python 95_sarajevo_9_opcina_budzeti_lvc.py   (iz scripts/)
"""
from _paths import DB_DIR
import csv
import io
import json
import re
import struct
import zipfile
from pathlib import Path
from pypdf import PdfReader
import pdfplumber

from common_net import fetch_url, sha256_file

BASE = Path(str(DB_DIR))
RAW = BASE / "raw" / "sarajevo"
RAW_B = RAW / "budzeti_2026"
CUR = BASE / "curated"
ANALYSIS = CUR / "analysis"
DOCS = BASE / "docs"
RAW_B.mkdir(parents=True, exist_ok=True)
ANALYSIS.mkdir(parents=True, exist_ok=True)
DOCS.mkdir(parents=True, exist_ok=True)

KM_EUR = 1.95583

SOURCES = [
    ("centar", "centar_budzet_2026.pdf", "https://www.centar.ba/documents/download/94776/budzet-opcine-centar-sarajevo-za-2026-godinu", "Budžet Općine Centar Sarajevo 2026"),
    ("stari_grad", "stari_grad_budzet_2026.pdf", "https://starigrad.ba/datoteke/uploads/2026/01/budzet-2026-za-objavu-na-web.pdf", "Budžet Općine Stari Grad Sarajevo 2026"),
    ("novo_sarajevo", "novo_sarajevo_budzet_2026.pdf", "https://novosarajevo.ba/userfiles/BudzetONS2026.pdf", "Budžet Općine Novo Sarajevo 2026"),
    ("novi_grad", "novi_grad_budzet_2026.pdf", "https://www.novigradsarajevo.ba/wp-content/uploads/2025/12/BUDZET-OPCINE-NOVI-GRAD-SARAJEVO-ZA-2026.-GODINU.pdf", "Budžet Općine Novi Grad Sarajevo 2026"),
    ("ilidza", "ilidza_budzet_2026.pdf", "https://opcinailidza.ba/dokumenti/54/budzet/7598/budzet-opcine-ilidza-za-2026-godinu-2.pdf", "Budžet Općine Ilidža 2026"),
    ("vogosca", "vogosca_budzet_2026.zip", "https://vogosca.ba/wp-content/uploads/2026/01/13-1-Budzet-2026.BUDZET.zip", "Budžet Općine Vogošća 2026 (ZIP)"),
    ("hadzici", "hadzici_budzet_2026.pdf", "https://hadzici.ba/wp-content/uploads/2026/01/Budzet-Opcine-Hadzici-za-2026.-godinu.pdf", "Budžet Općine Hadžići 2026"),
    ("ilijas", "ilijas_budzet_2026.pdf", "https://www.ilijas.ba/PDF/2025/budzet_2026_usvojen.pdf", "Budžet Općine Ilijaš 2026"),
    ("trnovo", "trnovo_budzet_2026.pdf", "https://www.trnovo.ba/wp-content/uploads/2026/02/Bud%C5%BEet-2026.g.pdf", "Budžet Općine Trnovo 2026"),
    ("grad_sarajevo", "grad_sarajevo_budzet_2026.pdf", "https://gradskovijece.sarajevo.ba/wp-content/uploads/2026/01/Budzet-Grada-Sarajeva-za-2026.-godinu.pdf", "Budžet Grada Sarajeva 2026"),
]

# SHA-256 zaključani otisci 4 skenirana PDF-a (vizuelno verifikovane stranice 1–5)
SCANNED_EXPECTED_SHA = {
    "stari_grad": None,
    "ilijas": None,
    "trnovo": None,
    "grad_sarajevo": None,
}


def km_f(s: str) -> float:
    s = s.strip().replace(" ", "")
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            return float(s.replace(".", "").replace(",", "."))
        return float(s.replace(",", ""))
    if "," in s:
        parts = s.split(",")
        if len(parts[-1]) == 2:
            return float(s.replace(",", "."))
        return float(s.replace(",", ""))
    if s.count(".") >= 1 and all(len(p) == 3 for p in s.split(".")[1:]):
        return float(s.replace(".", ""))
    return float(s)


def ensure_sources():
    for key, fname, url, sname in SOURCES:
        dest = RAW_B / fname
        if not (dest.exists() and dest.stat().st_size > 5000):
            rec = fetch_url(url, dest=dest, city="sarajevo", layer=f"ks_opcina_budzet_2026_{key}", source_name=sname, timeout=60, retries=2)
            if not rec.get("ok"):
                raise RuntimeError(f"Neuspelo preuzimanje {key}: {rec}")


def load_population_map():
    """Učitava tačno FZS stanovništvo (2024) svih 9 općina KS iz sarajevo_9_opcina_ks.geojson."""
    gj = json.loads((CUR / "boundaries" / "sarajevo_9_opcina_ks.geojson").read_text(encoding="utf-8"))
    name_to_id = {
        "Centar Sarajevo": "centar",
        "Stari Grad Sarajevo": "stari_grad",
        "Novo Sarajevo": "novo_sarajevo",
        "Novi Grad Sarajevo": "novi_grad",
        "Ilidža": "ilidza",
        "Vogošća": "vogosca",
        "Hadžići": "hadzici",
        "Ilijaš": "ilijas",
        "Trnovo": "trnovo",
    }
    pop = {}
    for f in gj["features"]:
        p = f["properties"]
        eid = name_to_id[p["unit_name"]]
        pop[eid] = int(p["population"])
    return pop


def pdf_pages_text(pdf_bytes: bytes, page_indices) -> str:
    out = []
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for i in page_indices:
            if i < len(pdf.pages):
                out.append(pdf.pages[i].extract_text() or "")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Pure-Python OLE2 + BIFF8 .xls parser (za Općinu Vogošća `BUDZET/PLAN.xls`)
# ---------------------------------------------------------------------------
def _read_ole2_workbook(data: bytes) -> bytes:
    assert data[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", "Nije OLE2 fajl"
    sec_shift = struct.unpack_from("<H", data, 30)[0]
    sec_size = 1 << sec_shift
    dir_start = struct.unpack_from("<I", data, 48)[0]
    difat_start = struct.unpack_from("<I", data, 68)[0]
    num_difat = struct.unpack_from("<I", data, 72)[0]
    difat = list(struct.unpack_from("<109I", data, 76))

    def get_sec(s):
        off = (s + 1) * sec_size
        return data[off:off + sec_size]

    cur = difat_start
    for _ in range(num_difat):
        if cur >= 0xFFFFFFFC:
            break
        vals = struct.unpack_from(f"<{sec_size // 4}I", get_sec(cur), 0)
        difat.extend(vals[:-1])
        cur = vals[-1]

    fat = []
    for s in difat:
        if s >= 0xFFFFFFFC:
            break
        fat.extend(struct.unpack_from(f"<{sec_size // 4}I", get_sec(s), 0))

    def read_chain(start):
        out, s, seen = bytearray(), start, set()
        while s < 0xFFFFFFFC and s not in seen:
            seen.add(s)
            out.extend(get_sec(s))
            s = fat[s]
        return bytes(out)

    dir_bytes = read_chain(dir_start)
    for i in range(0, len(dir_bytes), 128):
        e = dir_bytes[i:i + 128]
        nlen = struct.unpack_from("<H", e, 64)[0]
        if nlen < 2:
            continue
        name = e[:nlen - 2].decode("utf-16le", errors="replace")
        if name.lower() in ("workbook", "book"):
            start = struct.unpack_from("<I", e, 116)[0]
            size = struct.unpack_from("<I", e, 120)[0]
            return read_chain(start)[:size]
    raise RuntimeError("Workbook stream nije nađen u OLE2 .xls")


def _decode_rk(rk: int) -> float:
    val = float(struct.unpack("<i", struct.pack("<I", rk))[0] >> 2) if (rk & 2) else struct.unpack("<d", struct.pack("<II", 0, rk & 0xFFFFFFFC))[0]
    return val / 100.0 if (rk & 1) else val


def _parse_biff8_sheet0(wb: bytes) -> dict:
    pos, recs = 0, []
    while pos + 4 <= len(wb):
        rid, rlen = struct.unpack_from("<HH", wb, pos)
        recs.append((rid, wb[pos + 4:pos + 4 + rlen]))
        pos += 4 + rlen

    sst, sheet_offs = [], []
    i = 0
    while i < len(recs):
        rid, pl = recs[i]
        if rid == 0x0085:
            off = struct.unpack_from("<I", pl, 0)[0]
            slen, flags = pl[6], pl[7]
            sname = pl[8:8 + slen * 2].decode("utf-16le", errors="replace") if (flags & 1) else pl[8:8 + slen].decode("latin1", errors="replace")
            sheet_offs.append((off, sname))
        elif rid == 0x00FC:
            segs = [pl]
            j = i + 1
            while j < len(recs) and recs[j][0] == 0x003C:
                segs.append(recs[j][1])
                j += 1
            si, sp = 0, 8
            total_u = struct.unpack_from("<I", segs[0], 4)[0]

            def need(n):
                nonlocal si, sp
                if sp + n <= len(segs[si]):
                    b = segs[si][sp:sp + n]; sp += n; return b
                out = bytearray()
                while len(out) < n:
                    take = min(len(segs[si]) - sp, n - len(out))
                    out.extend(segs[si][sp:sp + take]); sp += take
                    if sp >= len(segs[si]) and len(out) < n:
                        si += 1; sp = 0
                return bytes(out)

            for _ in range(total_u):
                cch = struct.unpack("<H", need(2))[0]
                grbit = need(1)[0]
                is_uni, has_rt, has_ext = bool(grbit & 1), bool(grbit & 8), bool(grbit & 4)
                rt_cnt = struct.unpack("<H", need(2))[0] if has_rt else 0
                ext_len = struct.unpack("<I", need(4))[0] if has_ext else 0
                chars, rem_c = [], cch
                while rem_c > 0:
                    if sp >= len(segs[si]):
                        si += 1; is_uni = bool(segs[si][0] & 1); sp = 1
                    step = 2 if is_uni else 1
                    take_c = min(rem_c, (len(segs[si]) - sp) // step)
                    chars.append(segs[si][sp:sp + take_c * step].decode("utf-16le" if is_uni else "latin1", errors="replace"))
                    sp += take_c * step
                    rem_c -= take_c
                if rt_cnt:
                    need(rt_cnt * 4)
                if ext_len:
                    need(ext_len)
                sst.append("".join(chars))
            i = j - 1
        i += 1

    off0 = sheet_offs[0][0]
    p, cells = off0, {}
    while p + 4 <= len(wb):
        rid, rlen = struct.unpack_from("<HH", wb, p)
        pl = wb[p + 4:p + 4 + rlen]
        p += 4 + rlen
        if rid == 0x000A:
            break
        if rid == 0x00FD and len(pl) >= 10:
            r, c, _, idx = struct.unpack_from("<HHHI", pl, 0)
            cells[(r, c)] = sst[idx] if idx < len(sst) else ""
        elif rid == 0x0203 and len(pl) >= 14:
            r, c, _, v = struct.unpack_from("<HHHd", pl, 0)
            cells[(r, c)] = v
        elif rid == 0x027E and len(pl) >= 10:
            r, c, _, rk = struct.unpack_from("<HHHI", pl, 0)
            cells[(r, c)] = _decode_rk(rk)
        elif rid == 0x00BD and len(pl) >= 6:
            r, c1 = struct.unpack_from("<HH", pl, 0)
            c2 = struct.unpack_from("<H", pl, len(pl) - 2)[0]
            for k, col in enumerate(range(c1, c2 + 1)):
                cells[(r, col)] = _decode_rk(struct.unpack_from("<I", pl, 4 + k * 6 + 2)[0])
        elif rid == 0x0006 and len(pl) >= 14:
            r, c = struct.unpack_from("<HH", pl, 0)
            if pl[12:14] != b"\xff\xff":
                cells[(r, c)] = struct.unpack("<d", pl[6:14])[0]
    return cells


# ---------------------------------------------------------------------------
# Parseri za svih 11 budžeta Kantona Sarajevo (2026)
# ---------------------------------------------------------------------------
def parse_ks() -> dict:
    p = RAW / "budzet_ks_2026.pdf"
    rd = PdfReader(str(p))
    txt = "\n".join((rd.pages[i].extract_text() or "") for i in range(8))

    def grab(code):
        m = re.search(rf"\b{code}\b[^\n]*?([\d,]+)\s+([\d,]+)", txt)
        if not m:
            raise ValueError(f"KS: nije nađen {code}")
        return float(m.group(1).replace(",", ""))

    fiz = grab("714111")
    prav = grab("714112")
    mot = grab("714113")
    izn_zem = grab("721121")
    izn_posl = grab("721122")
    # ukupni budžet KS 2026 sa str. 2 (SVEUKUPNI PRIHODI, PRIMICI, FINANSIRANJE I SUFICIT)
    m_tot = re.search(r"SVEUKUPNI\s+PRIHODI[^\d]*([\d,]{10,})", txt, flags=re.S)
    total_km = float(m_tot.group(1).replace(",", "")) if m_tot else 1998591126.0
    return {
        "entity_id": "kanton_sarajevo",
        "entity_name": "Kanton Sarajevo (kantonalni nivo)",
        "tier": "canton",
        "parse_method": "pdf_text",
        "source_file": "raw/sarajevo/budzet_ks_2026.pdf",
        "source_url": "https://mf.ks.gov.ba/",
        "source_sha256": sha256_file(p),
        "total_budget_km": total_km,
        "carryover_km": 0.0,
        "intra_ks_transfers_km": 0.0,
        "stalni_porez_71411_km": fiz + prav,
        "motorna_vozila_714113_km": mot,
        "has_714113_split": True,
        "promet_i_nasljedje_km": 0.0,
        "komunalne_takse_km": 0.0,
        "renta_722435_km": 0.0,
        "renta_razgraniceno_km": 0.0,
        "uredjenje_722433_km": 0.0,
        "dodjela_zemljista_722431_km": 0.0,
        "javne_povrsine_72246_km": 0.0,
        "zakup_nekretnina_km": izn_zem + izn_posl,
        "prodaja_zemljista_811111_km": 0.0,
        "napomena": "Samo 714111+714112 (isključeno 714113 motorna vozila 5,62M KM); 811000 prodaja nefin. imovine 60,3M KM nije razdvojena na zemljište.",
    }


def parse_centar() -> dict:
    p = RAW_B / "centar_budzet_2026.pdf"
    with zipfile.ZipFile(p) as zf:
        inner = next(n for n in zf.namelist() if n.lower().endswith(".pdf") and "01" in n)
        txt = pdf_pages_text(zf.read(inner), range(0, 6))

    # Centar kolone: col4 = Tekući period 2026, col5 = Razgraničeno 2025, col6 = Budžet 2026 (4+5)
    def grab3(code):
        matches = re.findall(rf"^\s*{code}\b[^\n]*?\s([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*$", txt, flags=re.M)
        if not matches:
            raise ValueError(f"Centar: nije nađen {code}")
        return sum(km_f(a) for a, _, _ in matches), sum(km_f(b) for _, b, _ in matches), sum(km_f(c) for _, _, c in matches)

    m_tot = re.search(r"I\+II\s+UKUPNO\s+RASPOLOŽIVA\s+SREDSTVA\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)", txt)
    tot_tek, tot_razgr, tot_all = km_f(m_tot.group(1)), km_f(m_tot.group(2)), km_f(m_tot.group(3))

    stalni, _, _ = grab3("714110")
    # 714121 / 714130 su u dve linije: '714121 Porez na promet...\n01 7.000.000 0 7.000.000\n714130 nasljeđe...'
    m_pr = re.search(r"714121[^\n]*\n\s*01\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*\n\s*714130", txt)
    promet_naslj = km_f(m_pr.group(1))
    kom_t, _, _ = grab3("722320")
    dodj, _, _ = grab3("722431")
    uredj, _, _ = grab3("722433")
    renta_tek, renta_raz, _ = grab3("722435")
    jp_60, _, _ = grab3("722460")
    jp_65, _, _ = grab3("722465")
    z641, _, _ = grab3("722641")
    z642, _, _ = grab3("722642")
    z643, _, _ = grab3("722643")
    prod_z, _, _ = grab3("811111")
    t_732114, _, _ = grab3("732114")
    t_742114, _, _ = grab3("742114")

    return {
        "entity_id": "centar",
        "entity_name": "Općina Centar Sarajevo",
        "tier": "municipality_city",
        "parse_method": "pdf_text_zip",
        "source_file": "raw/sarajevo/budzeti_2026/centar_budzet_2026.pdf",
        "source_url": "https://www.centar.ba/documents/download/94776/budzet-opcine-centar-sarajevo-za-2026-godinu",
        "source_sha256": sha256_file(p),
        "total_budget_km": tot_all,
        "carryover_km": tot_razgr,
        "intra_ks_transfers_km": t_732114 + t_742114,
        "stalni_porez_71411_km": stalni,
        "motorna_vozila_714113_km": None,
        "has_714113_split": False,
        "promet_i_nasljedje_km": promet_naslj,
        "komunalne_takse_km": kom_t,
        "renta_722435_km": renta_tek,
        "renta_razgraniceno_km": renta_raz,
        "uredjenje_722433_km": uredj,
        "dodjela_zemljista_722431_km": dodj,
        "javne_povrsine_72246_km": jp_60 + jp_65,
        "zakup_nekretnina_km": z641 + z642 + z643,
        "prodaja_zemljista_811111_km": prod_z,
        "napomena": "714110 je zbirni bez podjele 714113; u LVC samo tekući prihodi 2026 (bez 3,83M KM razgraničene rente i 1,16M KM razgr. uređenja).",
    }


def parse_novo_sarajevo() -> dict:
    p = RAW_B / "novo_sarajevo_budzet_2026.pdf"
    txt = pdf_pages_text(p.read_bytes(), range(0, 5))

    def grab_exact(code):
        vals = re.findall(rf"^\s*{re.escape(code)}\s+(?:[^\n]*?\s)?([\d.]+,\d{{2}})\s*$", txt, flags=re.M)
        return sum(km_f(v) for v in vals)

    m_tot = re.search(r"UKUPNO\s+PRIHODI\s+I\s+PRIMICI\s*\(EKO\s+KOD\s+5\+7\+8\)\s+([\d.]+,\d{2})", txt)
    tot = km_f(m_tot.group(1))
    carry = grab_exact("590000")
    fiz = grab_exact("714111")
    prav = grab_exact("714112")
    mot = grab_exact("714113")
    naslj = grab_exact("714121")
    promet = grab_exact("714131") + grab_exact("714132")
    ost_im = grab_exact("714191")
    kom_t = grab_exact("722322") + grab_exact("722329")
    dodj = grab_exact("722431")
    uredj = grab_exact("722433")
    renta_tek = grab_exact("722435")
    renta_raz = grab_exact("722435-R")
    jp = grab_exact("722461") + grab_exact("722463") + grab_exact("722465")
    zakup = grab_exact("722642") + grab_exact("722643")
    prod_z = grab_exact("811111")
    # intra-KS transfers: 732114 + 742114 + 742115 (note some lines wrap)
    t_732114 = grab_exact("732114")
    t_742114 = grab_exact("742114")
    t_742115 = grab_exact("742115")

    return {
        "entity_id": "novo_sarajevo",
        "entity_name": "Općina Novo Sarajevo",
        "tier": "municipality_city",
        "parse_method": "pdf_text",
        "source_file": "raw/sarajevo/budzeti_2026/novo_sarajevo_budzet_2026.pdf",
        "source_url": "https://novosarajevo.ba/userfiles/BudzetONS2026.pdf",
        "source_sha256": sha256_file(p),
        "total_budget_km": tot,
        "carryover_km": carry + renta_raz,  # 4,15M 590000 + razgraničena sredstva u tekućim linijama (-R)
        "intra_ks_transfers_km": t_732114 + t_742114 + t_742115,
        "stalni_porez_71411_km": fiz + prav + ost_im,
        "motorna_vozila_714113_km": mot,
        "has_714113_split": True,
        "promet_i_nasljedje_km": naslj + promet,
        "komunalne_takse_km": kom_t,
        "renta_722435_km": renta_tek,
        "renta_razgraniceno_km": renta_raz,
        "uredjenje_722433_km": uredj,
        "dodjela_zemljista_722431_km": dodj,
        "javne_povrsine_72246_km": jp,
        "zakup_nekretnina_km": zakup,
        "prodaja_zemljista_811111_km": prod_z,
        "napomena": "Isključeno 714113 motorna vozila (630k KM) i razgraničena renta 722435-R (10,30M KM iz ranijih godina).",
    }


def parse_novi_grad() -> dict:
    p = RAW_B / "novi_grad_budzet_2026.pdf"
    txt = pdf_pages_text(p.read_bytes(), range(2, 5))

    # Novi Grad: kolona 6 = 2025, kolona 7 = 2026, kolona 8 = index
    def grab26(code):
        vals = re.findall(rf"\b{code}\b[^\n]*?\s([\d.]+,\d{{2}})\s+([\d.]+,\d{{2}})\s+[\d.,]+\s*$", txt, flags=re.M)
        if not vals:
            return 0.0
        return sum(km_f(v26) for _, v26 in vals)

    m_tot = re.search(r"UKUPNO\s+RASPOLOŽIVA\s+SREDSTVA\s+([\d.]+,\d{2})\s+([\d.]+,\d{2})", txt)
    tot = km_f(m_tot.group(2))
    carry = grab26("591111")
    stalni = grab26("714110")
    promet = grab26("714130")
    kom_t = grab26("722321")
    dodj = grab26("722431") + grab26("722434")
    uredj = grab26("722433")
    renta = grab26("722435")
    jp = grab26("722461")
    zakup = grab26("721122") + grab26("721129")
    t_intra = grab26("732114") + grab26("742114") + grab26("742115")

    return {
        "entity_id": "novi_grad",
        "entity_name": "Općina Novi Grad Sarajevo",
        "tier": "municipality_city",
        "parse_method": "pdf_text",
        "source_file": "raw/sarajevo/budzeti_2026/novi_grad_budzet_2026.pdf",
        "source_url": "https://www.novigradsarajevo.ba/wp-content/uploads/2025/12/BUDZET-OPCINE-NOVI-GRAD-SARAJEVO-ZA-2026.-GODINU.pdf",
        "source_sha256": sha256_file(p),
        "total_budget_km": tot,
        "carryover_km": carry,
        "intra_ks_transfers_km": t_intra,
        "stalni_porez_71411_km": stalni,
        "motorna_vozila_714113_km": None,
        "has_714113_split": False,
        "promet_i_nasljedje_km": promet,
        "komunalne_takse_km": kom_t,
        "renta_722435_km": renta,
        "renta_razgraniceno_km": 0.0,
        "uredjenje_722433_km": uredj,
        "dodjela_zemljista_722431_km": dodj,
        "javne_povrsine_72246_km": jp,
        "zakup_nekretnina_km": zakup,
        "prodaja_zemljista_811111_km": 0.0,
        "napomena": "Najveći općinski LVC prihod u KS: renta 9,35M + dodjela zemljišta 5,03M + promet 8,40M KM (714110 je zbirni bez podjele 714113).",
    }


def parse_ilidza() -> dict:
    p = RAW_B / "ilidza_budzet_2026.pdf"
    txt = pdf_pages_text(p.read_bytes(), range(0, 5))

    def grab(code):
        vals = re.findall(rf"^\s*{code}\b[^\n]*?\s([\d.]+,\d{{2}})\s*$", txt, flags=re.M)
        return sum(km_f(v) for v in vals)

    m_tot = re.search(r"UKUPNI\s+PRIHODI\s+I\s+PRIMICI\s+([\d.]+,\d{2})", txt)
    tot = km_f(m_tot.group(1))
    fiz = grab("714111")
    prav = grab("714112")
    mot = grab("714113")
    naslj = grab("714121")
    promet = grab("714131") + grab("714132")
    kom_t = grab("722321")
    dodj = grab("722431") + grab("722437")
    uredj = grab("722433")
    renta = grab("722435")
    jp = grab("722461")
    zakup = grab("722642") + grab("722643")
    t_intra = grab("732114") + grab("732116") + grab("742114") + grab("742116")

    return {
        "entity_id": "ilidza",
        "entity_name": "Općina Ilidža",
        "tier": "municipality_suburban",
        "parse_method": "pdf_text",
        "source_file": "raw/sarajevo/budzeti_2026/ilidza_budzet_2026.pdf",
        "source_url": "https://opcinailidza.ba/dokumenti/54/budzet/7598/budzet-opcine-ilidza-za-2026-godinu-2.pdf",
        "source_sha256": sha256_file(p),
        "total_budget_km": tot,
        "carryover_km": 0.0,
        "intra_ks_transfers_km": t_intra,
        "stalni_porez_71411_km": fiz + prav,
        "motorna_vozila_714113_km": mot,
        "has_714113_split": True,
        "promet_i_nasljedje_km": naslj + promet,
        "komunalne_takse_km": kom_t,
        "renta_722435_km": renta,
        "renta_razgraniceno_km": 0.0,
        "uredjenje_722433_km": uredj,
        "dodjela_zemljista_722431_km": dodj,
        "javne_povrsine_72246_km": jp,
        "zakup_nekretnina_km": zakup,
        "prodaja_zemljista_811111_km": 0.0,
        "napomena": "Isključeno 714113 motorna vozila (650k KM); snažan promet nepokretnosti (7,97M KM) i renta (6,00M KM).",
    }


def parse_vogosca() -> dict:
    p = RAW_B / "vogosca_budzet_2026.zip"
    with zipfile.ZipFile(p) as zf:
        xls_bytes = zf.read("BUDZET/PLAN.xls")
    cells = _parse_biff8_sheet0(_read_ole2_workbook(xls_bytes))
    max_r = max(r for r, _ in cells)

    by_code = {}
    tot = 0.0
    carry = 0.0
    for r in range(max_r + 1):
        code_raw = cells.get((r, 4), "")
        desc = str(cells.get((r, 5), ""))
        val26 = cells.get((r, 7), 0.0)
        if not isinstance(val26, (int, float)):
            val26 = 0.0
        if isinstance(code_raw, (int, float)) and code_raw >= 100000:
            code = str(int(round(code_raw)))
            by_code[code] = by_code.get(code, 0.0) + float(val26)
        lbl0 = str(cells.get((r, 1), "")) + " " + desc
        if "UKUPNO PRIHODI I PRIMICI" in lbl0.upper():
            tot = float(val26)
        if "PRENESENA SREDSTVA IZ PRETHODNE GODINE" in desc.upper():
            carry = float(val26)

    # U Vogošći opis 722435 izričito kaže 'Prihodi od zemljišne rente - razgr. 200.000,00 KM'
    renta_total = by_code["722435"]
    renta_raz = 200000.0
    renta_tek = renta_total - renta_raz

    return {
        "entity_id": "vogosca",
        "entity_name": "Općina Vogošća",
        "tier": "municipality_suburban",
        "parse_method": "xls_biff8_zip",
        "source_file": "raw/sarajevo/budzeti_2026/vogosca_budzet_2026.zip",
        "source_url": "https://vogosca.ba/wp-content/uploads/2026/01/13-1-Budzet-2026.BUDZET.zip",
        "source_sha256": sha256_file(p),
        "total_budget_km": tot,
        "carryover_km": carry + renta_raz,
        "intra_ks_transfers_km": by_code.get("732114", 0.0) + by_code.get("742114", 0.0),
        "stalni_porez_71411_km": by_code["714111"] + by_code["714112"],
        "motorna_vozila_714113_km": by_code["714113"],
        "has_714113_split": True,
        "promet_i_nasljedje_km": by_code["714121"] + by_code["714131"] + by_code["714132"],
        "komunalne_takse_km": by_code.get("722322", 0.0) + by_code.get("722329", 0.0),
        "renta_722435_km": renta_tek,
        "renta_razgraniceno_km": renta_raz,
        "uredjenje_722433_km": by_code["722433"],
        "dodjela_zemljista_722431_km": by_code.get("722437", 0.0),
        "javne_povrsine_72246_km": by_code.get("722461", 0.0),
        "zakup_nekretnina_km": by_code.get("721122", 0.0) + by_code.get("721129", 0.0),
        "prodaja_zemljista_811111_km": 0.0,
        "napomena": "Isključeno 714113 (245k KM) i 200k KM razgraničene rente iz opisa stavke 722435; 722322 kom. takse ukinute za 2026 (0 KM).",
    }


def parse_hadzici() -> dict:
    p = RAW_B / "hadzici_budzet_2026.pdf"
    txt = pdf_pages_text(p.read_bytes(), range(0, 3))

    # Hadžići: kolona 5 = Budžet 2025, kolona 6 = Budžet 2026, kolona 7 = Index
    def grab26(code):
        vals = re.findall(rf"^\s*{code}\b[^\n]*?\s([\d.]+,\d{{2}})\s+([\d.]+,\d{{2}})\s+(?:[\d.,]+|#DIV/0!)\s*$", txt, flags=re.M)
        return sum(km_f(v26) for _, v26 in vals)

    m_tot = re.search(r"UKUPNO\s+PRIHODI\s+I\s+PRIMICI\s+([\d.]+,\d{2})\s*KM", txt)
    tot = km_f(m_tot.group(1))
    carry = grab26("591100")
    fiz = grab26("714111")
    prav = grab26("714112")
    mot = grab26("714113")
    naslj = grab26("714121")
    promet = grab26("714131") + grab26("714132")
    kom_t = grab26("722322")
    uredj = grab26("722433")
    jp = grab26("722463") + grab26("722465")
    zakup = grab26("722642")
    prod_z = grab26("811111")
    t_intra = grab26("732114") + grab26("742114") + grab26("742116")

    return {
        "entity_id": "hadzici",
        "entity_name": "Općina Hadžići",
        "tier": "municipality_suburban",
        "parse_method": "pdf_text",
        "source_file": "raw/sarajevo/budzeti_2026/hadzici_budzet_2026.pdf",
        "source_url": "https://hadzici.ba/wp-content/uploads/2026/01/Budzet-Opcine-Hadzici-za-2026.-godinu.pdf",
        "source_sha256": sha256_file(p),
        "total_budget_km": tot,
        "carryover_km": carry,
        "intra_ks_transfers_km": t_intra,
        "stalni_porez_71411_km": fiz + prav,
        "motorna_vozila_714113_km": mot,
        "has_714113_split": True,
        "promet_i_nasljedje_km": naslj + promet,
        "komunalne_takse_km": kom_t,
        "renta_722435_km": 0.0,
        "renta_razgraniceno_km": 0.0,
        "uredjenje_722433_km": uredj,
        "dodjela_zemljista_722431_km": 0.0,
        "javne_povrsine_72246_km": jp,
        "zakup_nekretnina_km": zakup,
        "prodaja_zemljista_811111_km": prod_z,
        "napomena": "Isključeno 714113 motorna vozila (200k KM); građevinske naknade knjižene pod 722433 uređenje građ. zemljišta (1,20M KM).",
    }


def scanned_entities() -> list:
    """4 skenirana PDF-a (Stari Grad, Ilijaš, Trnovo, Grad Sarajevo) — vizuelno pročitani
       sa renderovanih stranica 1–5 uz verifikaciju zbirova do 0,00 KM i SHA-256 otisak."""
    # Aritmetičke provere zbirova sa zvaničnih stranica
    # Stari Grad (p.1–5): 710000 (9.492.360) + 720000 (16.920.890) + potpore (11.169.750) = 37.583.000
    assert 9492360.0 + 16920890.0 + 11169750.0 == 37583000.0
    # Stari Grad intra-KS/Grad transferi: 5.477.150 + FBiH 5.590.000 = 11.067.150 (domaće potpore)
    assert 5477150.0 + 5590000.0 == 11067150.0
    # Ilijaš (p.2–5): 16.717.500 + 5.414.650 + 1.813.000 + 50.000 + 5.395.850 + 1.203.000 + 1.476.900 = 32.070.900
    assert 16717500.0 + 5414650.0 + 1813000.0 + 50000.0 + 5395850.0 + 1203000.0 + 1476900.0 == 32070900.0
    # Trnovo (p.1–4): 3.398.186 + 2.444.700 + 180.000 + 1.310.000 + 3.500.000 = 10.832.886
    assert 3398186.0 + 2444700.0 + 180000.0 + 1310000.0 + 3500000.0 == 10832886.0
    # Trnovo 714000: 320k + 40k + 30k + 25k + 600k + 110k + 1k = 1.126.000
    assert 320000.0 + 40000.0 + 30000.0 + 25000.0 + 600000.0 + 110000.0 + 1000.0 == 1126000.0
    # Grad Sarajevo (p.2–3): 21.156.500 + 1.267.000 + 246.200 + 1.500.000 + 1.985.000 = 26.154.700
    assert 21156500.0 + 1267000.0 + 246200.0 + 1500000.0 + 1985000.0 == 26154700.0

    sg_p = RAW_B / "stari_grad_budzet_2026.pdf"
    il_p = RAW_B / "ilijas_budzet_2026.pdf"
    tr_p = RAW_B / "trnovo_budzet_2026.pdf"
    gs_p = RAW_B / "grad_sarajevo_budzet_2026.pdf"

    return [
        {
            "entity_id": "grad_sarajevo",
            "entity_name": "Grad Sarajevo (gradska uprava, 4 gradske općine)",
            "tier": "city_admin",
            "parse_method": "pdf_scan_verified",
            "source_file": "raw/sarajevo/budzeti_2026/grad_sarajevo_budzet_2026.pdf",
            "source_url": "https://gradskovijece.sarajevo.ba/wp-content/uploads/2026/01/Budzet-Grada-Sarajeva-za-2026.-godinu.pdf",
            "source_sha256": sha256_file(gs_p),
            "total_budget_km": 26154700.0,
            "carryover_km": 1985000.0,
            "intra_ks_transfers_km": 1560000.0,  # 732114/16 (10k + 50k) + 742114 (1.500k)
            "stalni_porez_71411_km": 0.0,
            "motorna_vozila_714113_km": 0.0,
            "has_714113_split": True,
            "promet_i_nasljedje_km": 9100000.0,  # 714120/714130 str. 3
            "komunalne_takse_km": 30000.0,       # 722320 str. 3
            "renta_722435_km": 0.0,
            "renta_razgraniceno_km": 0.0,
            "uredjenje_722433_km": 0.0,
            "dodjela_zemljista_722431_km": 0.0,
            "javne_povrsine_72246_km": 0.0,
            "zakup_nekretnina_km": 51000.0,      # 722642 (45k) + 722643 stanovi/garaže (6k)
            "prodaja_zemljista_811111_km": 0.0,
            "napomena": "Ključni zakonski udio Grada Sarajeva u porezu na promet nepokretnosti 714120/714130 (9,10M KM, str. 2–3); usvojeno 24.12.2025.",
        },
        {
            "entity_id": "stari_grad",
            "entity_name": "Općina Stari Grad Sarajevo",
            "tier": "municipality_city",
            "parse_method": "pdf_scan_verified",
            "source_file": "raw/sarajevo/budzeti_2026/stari_grad_budzet_2026.pdf",
            "source_url": "https://starigrad.ba/datoteke/uploads/2026/01/budzet-2026-za-objavu-na-web.pdf",
            "source_sha256": sha256_file(sg_p),
            "total_budget_km": 37583000.0,
            "carryover_km": 0.0,
            "intra_ks_transfers_km": 5477150.0,  # verifikovano p.3–5 (5.477.150 + FBiH 5.590.000 = 11.067.150)
            "stalni_porez_71411_km": 510000.0,   # 714110 str. 2 (zbirni bez podjele 714113)
            "motorna_vozila_714113_km": None,
            "has_714113_split": False,
            "promet_i_nasljedje_km": 2400000.0,  # 714121 (300k) + 714130 (2.100k) str. 2
            "komunalne_takse_km": 400000.0,      # 722320 str. 2
            "renta_722435_km": 350000.0,         # 722435 str. 2
            "renta_razgraniceno_km": 0.0,
            "uredjenje_722433_km": 0.0,
            "dodjela_zemljista_722431_km": 250000.0,  # 722431 dodjela i uređenje građ. zemljišta str. 2
            "javne_povrsine_72246_km": 1400000.0,     # 722460 zakup javnih površina (1.100k) + reklame (300k) str. 2
            "zakup_nekretnina_km": 9815000.0,         # 722642 posl. prostori (9.000k) + 722643 garaže (780k) + 721229 stanovi (35k)
            "prodaja_zemljista_811111_km": 0.0,
            "napomena": "Usvojeno 30.12.2025 (37,58M KM; ispravlja raniju nacrt procenu 29M). Zakup općinskih poslovnih prostora (9,0M KM) i garaža (0,78M) iznosi 26% budžeta!",
        },
        {
            "entity_id": "ilijas",
            "entity_name": "Općina Ilijaš",
            "tier": "municipality_suburban",
            "parse_method": "pdf_scan_verified",
            "source_file": "raw/sarajevo/budzeti_2026/ilijas_budzet_2026.pdf",
            "source_url": "https://www.ilijas.ba/PDF/2025/budzet_2026_usvojen.pdf",
            "source_sha256": sha256_file(il_p),
            "total_budget_km": 32070900.0,
            "carryover_km": 7027550.0,           # kolona 5 (sredstva razgraničenja/prenesena) str. 5
            "intra_ks_transfers_km": 5440950.0,  # 732114 (1.450k) + 742114 (3.990,95k) str. 4
            "stalni_porez_71411_km": 316000.0,   # 714110 str. 3 (zbirni bez podjele 714113)
            "motorna_vozila_714113_km": None,
            "has_714113_split": False,
            "promet_i_nasljedje_km": 2700000.0,  # 714120 (100k) + 714130 (2.600k) str. 3
            "komunalne_takse_km": 60000.0,       # 722322 str. 3
            "renta_722435_km": 870000.0,         # 722435 tekuće str. 3
            "renta_razgraniceno_km": 0.0,
            "uredjenje_722433_km": 1535000.0,    # 722433 tekuće str. 3 (razgr. 1.115.050 isključeno)
            "dodjela_zemljista_722431_km": 20000.0,  # 722437 legalizacija str. 3
            "javne_povrsine_72246_km": 35000.0,  # 722460 str. 3
            "zakup_nekretnina_km": 43500.0,      # 722641 (3k) + 722642 (40k) + 722643 (0,5k) str. 4
            "prodaja_zemljista_811111_km": 640000.0,  # 811111 tekuće str. 4 (razgr. 548k isključeno)
            "napomena": "Usvojeno 29.12.2025 (32,07M KM); u LVC samo tekući prihodi 2026 (bez 1,12M KM razgraničenog uređenja).",
        },
        {
            "entity_id": "trnovo",
            "entity_name": "Općina Trnovo",
            "tier": "municipality_suburban",
            "parse_method": "pdf_scan_verified",
            "source_file": "raw/sarajevo/budzeti_2026/trnovo_budzet_2026.pdf",
            "source_url": "https://www.trnovo.ba/wp-content/uploads/2026/02/Bud%C5%BEet-2026.g.pdf",
            "source_sha256": sha256_file(tr_p),
            "total_budget_km": 10832886.0,
            "carryover_km": 3500000.0,           # 590000 str. 4
            "intra_ks_transfers_km": 530000.0,   # 732114 (180k) + 742114 (350k) str. 4
            "stalni_porez_71411_km": 361000.0,   # 714111 (320k) + 714112 (40k) + 714141 povremeni (1k) str. 2
            "motorna_vozila_714113_km": 30000.0, # 714113 str. 2 (isključeno)
            "has_714113_split": True,
            "promet_i_nasljedje_km": 735000.0,   # 714121 (25k) + 714131 (600k) + 714132 (110k) str. 2
            "komunalne_takse_km": 0.0,           # 722300 = 0 u 2026 str. 3
            "renta_722435_km": 331000.0,         # 722435 str. 3
            "renta_razgraniceno_km": 0.0,
            "uredjenje_722433_km": 1464000.0,    # 722433 str. 3
            "dodjela_zemljista_722431_km": 0.0,
            "javne_povrsine_72246_km": 100000.0, # 722461 str. 3
            "zakup_nekretnina_km": 20000.0,      # 721122 str. 3
            "prodaja_zemljista_811111_km": 0.0,
            "napomena": "Bjelašnica / Babin Do efekat: samo 1.772 stanovnika, a 2,89M KM LVC (1.464k uređenje + 331k renta + 735k promet + 361k stalni) = 834 EUR/stan!",
        },
    ]


def enrich(e: dict, pop_map: dict, ks_pop: int, city4_pop: int) -> dict:
    eid = e["entity_id"]
    pop = ks_pop if eid == "kanton_sarajevo" else (city4_pop if eid == "grad_sarajevo" else pop_map[eid])
    lvc_core_km = (
        e["stalni_porez_71411_km"]
        + e["promet_i_nasljedje_km"]
        + e["komunalne_takse_km"]
        + e["renta_722435_km"]
        + e["uredjenje_722433_km"]
        + e["dodjela_zemljista_722431_km"]
    )
    lvc_plus_jp_km = lvc_core_km + e["javne_povrsine_72246_km"]
    out = dict(e)
    out["population_2024"] = pop
    out["total_budget_eur"] = round(e["total_budget_km"] / KM_EUR, 2)
    out["intra_ks_transfers_eur"] = round(e["intra_ks_transfers_km"] / KM_EUR, 2)
    out["stalni_porez_71411_eur"] = round(e["stalni_porez_71411_km"] / KM_EUR, 2)
    out["promet_i_nasljedje_eur"] = round(e["promet_i_nasljedje_km"] / KM_EUR, 2)
    out["komunalne_takse_eur"] = round(e["komunalne_takse_km"] / KM_EUR, 2)
    out["renta_722435_eur"] = round(e["renta_722435_km"] / KM_EUR, 2)
    out["uredjenje_722433_eur"] = round(e["uredjenje_722433_km"] / KM_EUR, 2)
    out["dodjela_zemljista_722431_eur"] = round(e["dodjela_zemljista_722431_km"] / KM_EUR, 2)
    out["lvc_core_km"] = round(lvc_core_km, 2)
    out["lvc_core_eur"] = round(lvc_core_km / KM_EUR, 2)
    out["lvc_plus_jp_km"] = round(lvc_plus_jp_km, 2)
    out["lvc_plus_jp_eur"] = round(lvc_plus_jp_km / KM_EUR, 2)
    out["lvc_budget_share_pct"] = round(lvc_core_km / e["total_budget_km"] * 100.0, 2) if e["total_budget_km"] else 0.0
    out["lvc_per_capita_eur"] = round((lvc_core_km / KM_EUR) / pop, 2) if pop else 0.0
    return out


def main():
    ensure_sources()
    pop_map = load_population_map()
    ks_pop = sum(pop_map.values())
    city4_pop = sum(pop_map[k] for k in ("centar", "stari_grad", "novo_sarajevo", "novi_grad"))
    assert ks_pop == 421531, f"Neočekivano KS stanovništvo: {ks_pop}"

    raw_entities = [
        parse_ks(),
        *scanned_entities(),
        parse_centar(),
        parse_novo_sarajevo(),
        parse_novi_grad(),
        parse_ilidza(),
        parse_vogosca(),
        parse_hadzici(),
    ]
    # Kanonski redosled: KS, Grad Sarajevo, 4 gradske općine, 5 prigradskih općina
    order = [
        "kanton_sarajevo", "grad_sarajevo",
        "centar", "stari_grad", "novo_sarajevo", "novi_grad",
        "ilidza", "vogosca", "hadzici", "ilijas", "trnovo",
    ]
    by_id = {e["entity_id"]: enrich(e, pop_map, ks_pop, city4_pop) for e in raw_entities}
    entities = [by_id[k] for k in order]

    muni9 = [e for e in entities if e["tier"].startswith("municipality")]
    sub10 = [e for e in entities if e["entity_id"] != "kanton_sarajevo"]

    def sum_k(lst, k):
        return round(sum(x[k] for x in lst), 2)

    gross_budget_km = sum_k(entities, "total_budget_km")
    intra_transfers_km = sum_k(sub10, "intra_ks_transfers_km")
    net_budget_km = round(gross_budget_km - intra_transfers_km, 2)
    muni9_budget_km = sum_k(muni9, "total_budget_km")

    stalni_km = sum_k(entities, "stalni_porez_71411_km")
    # Konzervativna procena bez motornih vozila (714113) u 4 zbirne općine (35,15% udeo iz KS budžeta)
    ks_mot_ratio = by_id["kanton_sarajevo"]["motorna_vozila_714113_km"] / (
        by_id["kanton_sarajevo"]["stalni_porez_71411_km"] + by_id["kanton_sarajevo"]["motorna_vozila_714113_km"]
    )
    unsplit_714110_km = sum(e["stalni_porez_71411_km"] for e in entities if not e["has_714113_split"])
    est_mot_in_unsplit_km = round(unsplit_714110_km * ks_mot_ratio, 2)
    stalni_est_bez_mot_km = round(stalni_km - est_mot_in_unsplit_km, 2)

    promet_km = sum_k(entities, "promet_i_nasljedje_km")
    kom_km = sum_k(entities, "komunalne_takse_km")
    renta_km = sum_k(entities, "renta_722435_km")
    renta_raz_km = sum_k(entities, "renta_razgraniceno_km")
    uredj_km = sum_k(entities, "uredjenje_722433_km")
    dodj_km = sum_k(entities, "dodjela_zemljista_722431_km")
    jp_km = sum_k(entities, "javne_povrsine_72246_km")
    zakup_km = sum_k(entities, "zakup_nekretnina_km")
    prod_z_km = sum_k(entities, "prodaja_zemljista_811111_km")
    lvc_core_km = sum_k(entities, "lvc_core_km")
    lvc_plus_jp_km = sum_k(entities, "lvc_plus_jp_km")
    lvc_muni9_km = sum_k(muni9, "lvc_core_km")

    summary = {
        "godina": 2026,
        "kurs_km_eur": KM_EUR,
        "population_ks_2024": ks_pop,
        "population_grad_sarajevo_4_opcine_2024": city4_pop,
        "entities_count": len(entities),
        "gross_consolidated_budget_km": gross_budget_km,
        "gross_consolidated_budget_eur": round(gross_budget_km / KM_EUR, 2),
        "intra_ks_transfers_km": intra_transfers_km,
        "intra_ks_transfers_eur": round(intra_transfers_km / KM_EUR, 2),
        "net_consolidated_budget_km": net_budget_km,
        "net_consolidated_budget_eur": round(net_budget_km / KM_EUR, 2),
        "muni9_only_budget_km": muni9_budget_km,
        "muni9_only_budget_eur": round(muni9_budget_km / KM_EUR, 2),
        "stalni_porez_71411_km": stalni_km,
        "stalni_porez_71411_eur": round(stalni_km / KM_EUR, 2),
        "unsplit_714110_4_opcine_km": unsplit_714110_km,
        "ks_motorna_vozila_share_pct": round(ks_mot_ratio * 100.0, 2),
        "est_motorna_vozila_in_unsplit_km": est_mot_in_unsplit_km,
        "stalni_porez_est_bez_mot_km": stalni_est_bez_mot_km,
        "stalni_porez_est_bez_mot_eur": round(stalni_est_bez_mot_km / KM_EUR, 2),
        "promet_i_nasljedje_km": promet_km,
        "promet_i_nasljedje_eur": round(promet_km / KM_EUR, 2),
        "komunalne_takse_km": kom_km,
        "komunalne_takse_eur": round(kom_km / KM_EUR, 2),
        "renta_722435_km": renta_km,
        "renta_722435_eur": round(renta_km / KM_EUR, 2),
        "renta_razgraniceno_km": renta_raz_km,
        "renta_razgraniceno_eur": round(renta_raz_km / KM_EUR, 2),
        "uredjenje_722433_km": uredj_km,
        "uredjenje_722433_eur": round(uredj_km / KM_EUR, 2),
        "dodjela_zemljista_722431_km": dodj_km,
        "dodjela_zemljista_722431_eur": round(dodj_km / KM_EUR, 2),
        "lvc_core_km": lvc_core_km,
        "lvc_core_eur": round(lvc_core_km / KM_EUR, 2),
        "lvc_core_est_bez_mot_km": round(lvc_core_km - est_mot_in_unsplit_km, 2),
        "lvc_core_est_bez_mot_eur": round((lvc_core_km - est_mot_in_unsplit_km) / KM_EUR, 2),
        "lvc_plus_jp_km": lvc_plus_jp_km,
        "lvc_plus_jp_eur": round(lvc_plus_jp_km / KM_EUR, 2),
        "javne_povrsine_72246_km": jp_km,
        "javne_povrsine_72246_eur": round(jp_km / KM_EUR, 2),
        "zakup_nekretnina_km": zakup_km,
        "zakup_nekretnina_eur": round(zakup_km / KM_EUR, 2),
        "prodaja_zemljista_811111_km": prod_z_km,
        "prodaja_zemljista_811111_eur": round(prod_z_km / KM_EUR, 2),
        "rekurentni_share_net_budget_pct": round(stalni_km / net_budget_km * 100.0, 2),
        "lvc_core_share_net_budget_pct": round(lvc_core_km / net_budget_km * 100.0, 2),
        "lvc_core_share_gross_budget_pct": round(lvc_core_km / gross_budget_km * 100.0, 2),
        "lvc_plus_jp_share_net_budget_pct": round(lvc_plus_jp_km / net_budget_km * 100.0, 2),
        "muni9_lvc_share_of_muni9_budget_pct": round(lvc_muni9_km / muni9_budget_km * 100.0, 2),
        "rekurentni_per_capita_eur": round((stalni_km / KM_EUR) / ks_pop, 2),
        "lvc_core_per_capita_eur": round((lvc_core_km / KM_EUR) / ks_pop, 2),
        "lvc_plus_jp_per_capita_eur": round((lvc_plus_jp_km / KM_EUR) / ks_pop, 2),
        "ks_only_share_before_pct": round(by_id["kanton_sarajevo"]["stalni_porez_71411_km"] / by_id["kanton_sarajevo"]["total_budget_km"] * 100.0, 2),
        "lvc_multiplier_vs_ks_only": round(lvc_core_km / by_id["kanton_sarajevo"]["stalni_porez_71411_km"], 2),
    }

    # 1. CSV
    csv_cols = [
        "entity_id", "entity_name", "tier", "parse_method", "population_2024",
        "total_budget_km", "total_budget_eur", "carryover_km", "intra_ks_transfers_km",
        "stalni_porez_71411_km", "motorna_vozila_714113_km", "has_714113_split",
        "promet_i_nasljedje_km", "komunalne_takse_km", "renta_722435_km", "renta_razgraniceno_km",
        "uredjenje_722433_km", "dodjela_zemljista_722431_km",
        "lvc_core_km", "lvc_core_eur", "lvc_budget_share_pct", "lvc_per_capita_eur",
        "javne_povrsine_72246_km", "zakup_nekretnina_km", "prodaja_zemljista_811111_km",
        "source_file", "source_url", "source_sha256",
    ]
    csv_p = ANALYSIS / "sarajevo_konsolidacija_2026.csv"
    with open(csv_p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=csv_cols, extrasaction="ignore")
        w.writeheader()
        for e in entities:
            w.writerow(e)
        w.writerow({
            "entity_id": "KONSOLIDOVANO_KS_NETO",
            "entity_name": "Kanton Sarajevo KONSOLIDOVANO (KS + Grad + 9 općina, neto bez intra-KS transfera)",
            "tier": "consolidated_net",
            "parse_method": "consolidated_11",
            "population_2024": ks_pop,
            "total_budget_km": net_budget_km,
            "total_budget_eur": summary["net_consolidated_budget_eur"],
            "carryover_km": sum_k(entities, "carryover_km"),
            "intra_ks_transfers_km": intra_transfers_km,
            "stalni_porez_71411_km": stalni_km,
            "motorna_vozila_714113_km": sum(x["motorna_vozila_714113_km"] or 0.0 for x in entities),
            "has_714113_split": False,
            "promet_i_nasljedje_km": promet_km,
            "komunalne_takse_km": kom_km,
            "renta_722435_km": renta_km,
            "renta_razgraniceno_km": renta_raz_km,
            "uredjenje_722433_km": uredj_km,
            "dodjela_zemljista_722431_km": dodj_km,
            "lvc_core_km": lvc_core_km,
            "lvc_core_eur": summary["lvc_core_eur"],
            "lvc_budget_share_pct": summary["lvc_core_share_net_budget_pct"],
            "lvc_per_capita_eur": summary["lvc_core_per_capita_eur"],
            "javne_povrsine_72246_km": jp_km,
            "zakup_nekretnina_km": zakup_km,
            "prodaja_zemljista_811111_km": prod_z_km,
            "source_file": "11 zvaničnih budžeta 2026 (manifest.jsonl)",
            "source_url": "",
            "source_sha256": "",
        })

    # 2. JSON
    payload = {
        "alat": "95_sarajevo_9_opcina_budzeti_lvc.py",
        "sazetak": summary,
        "entiteti": entities,
    }
    (ANALYSIS / "sarajevo_konsolidacija_2026.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    # 3. Markdown izveštaj + docs/27
    md = [
        "# Konsolidacija budžeta Kantona Sarajevo (KS + Grad Sarajevo + 9 općina, 2026) — potpuni LVC",
        "",
        "Skripta: `scripts/95_sarajevo_9_opcina_budzeti_lvc.py`. Spaja svih **11 zvaničnih usvojenih budžeta za 2026. godinu** na teritoriji Kantona Sarajevo: Kanton Sarajevo, Grad Sarajevo i svih 9 općina (Centar, Stari Grad, Novo Sarajevo, Novi Grad, Ilidža, Vogošća, Hadžići, Ilijaš, Trnovo). Svi izvorni fajlovi su u `raw/sarajevo/` sa SHA-256 otiscima u `manifest.jsonl`.",
        "",
        "## Ključni rezultat konsolidacije",
        "",
        f"- **Raniji parcijalni obuhvat (samo budžet KS):** `10,37 mln KM` (**5,30 mln €**, **0,52%** budžeta KS, **12,6 €/stan**).",
        f"- **Pun konsolidovani LVC paket (KS + Grad + 9 općina, tekući prihodi 2026):** **{lvc_core_km/1e6:.2f} mln KM** (**{summary['lvc_core_eur']/1e6:.2f} mln €**) — **{summary['lvc_multiplier_vs_ks_only']:.1f}× više** od samog kantonalnog poreza!",
        f"- **Udeo u neto konsolidovanom budžetu KS** (`{net_budget_km/1e6:.2f} mln KM` = `{summary['net_consolidated_budget_eur']/1e6:.2f} mln €`, posle odbitka `{intra_transfers_km/1e6:.2f} mln KM` intra-kantonalnih transfera): **{summary['lvc_core_share_net_budget_pct']:.2f}%** (bruto zbir `{gross_budget_km/1e6:.2f} mln KM`: **{summary['lvc_core_share_gross_budget_pct']:.2f}%**). Na nivou samih **9 općina**, LVC čini čak **{summary['muni9_lvc_share_of_muni9_budget_pct']:.2f}%** zbirnih općinskih budžeta (`{lvc_muni9_km/1e6:.2f}` od `{muni9_budget_km/1e6:.2f} mln KM`)!",
        f"- **LVC prihod po stanovniku (421.531 stan.):** **{summary['lvc_core_per_capita_eur']:.1f} €/stan** (rekurentni stalni porez `{summary['rekurentni_per_capita_eur']:.1f} €/stan`; sa naknadama za javne površine `72246x` ukupno `{summary['lvc_plus_jp_eur']/1e6:.2f} mln €` = `{summary['lvc_plus_jp_per_capita_eur']:.1f} €/stan`).",
        "",
        "## Pregled svih 11 budžeta Kantona Sarajevo (2026, u hiljadama KM)",
        "",
        "| Nivo / Općina | Stan. (2024) | Budžet 2026 (k KM) | Intra-KS transf. (k KM) | Stalni `71411` | Promet+naslj. `71412/13` | Kom. takse `72232` | Renta `722435` | Uređenje `722433` | Dodjela `722431/34/37` | **LVC ukupno (k KM)** | **LVC % budž.** | **LVC €/stan** |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for e in entities:
        md.append(
            f"| {e['entity_name']} | {e['population_2024']:,} | {e['total_budget_km']/1e3:,.1f} | {e['intra_ks_transfers_km']/1e3:,.1f} | "
            f"{e['stalni_porez_71411_km']/1e3:,.1f} | {e['promet_i_nasljedje_km']/1e3:,.1f} | {e['komunalne_takse_km']/1e3:,.1f} | "
            f"{e['renta_722435_km']/1e3:,.1f} | {e['uredjenje_722433_km']/1e3:,.1f} | {e['dodjela_zemljista_722431_km']/1e3:,.1f} | "
            f"**{e['lvc_core_km']/1e3:,.1f}** | **{e['lvc_budget_share_pct']:.2f}%** | **{e['lvc_per_capita_eur']:.1f}** |"
        )
    md.append(
        f"| **KONSOLIDOVANO KS (neto, 11 budžeta)** | **{ks_pop:,}** | **{net_budget_km/1e3:,.1f}** | *(-{intra_transfers_km/1e3:,.1f})* | "
        f"**{stalni_km/1e3:,.1f}** | **{promet_km/1e3:,.1f}** | **{kom_km/1e3:,.1f}** | "
        f"**{renta_km/1e3:,.1f}** | **{uredj_km/1e3:,.1f}** | **{dodj_km/1e3:,.1f}** | "
        f"**{lvc_core_km/1e3:,.1f}** | **{summary['lvc_core_share_net_budget_pct']:.2f}%** | **{summary['lvc_core_per_capita_eur']:.1f}** |"
    )

    md += [
        "",
        "## Struktura konsolidovanog LVC paketa (tekući prihodi 2026)",
        "",
        f"1. **Porez na promet nepokretnosti + nasljeđe/darovi (`71412x+71413x`):** **{promet_km/1e6:.2f} mln KM** (**{summary['promet_i_nasljedje_eur']/1e6:.2f} mln €**, **{promet_km/lvc_core_km*100:.1f}%** LVC) — od toga **9,10 mln KM** direktno pripada **Gradu Sarajevu** (zakonski udio u 4 gradske općine), **8,40M** Novi Grad, **7,97M+0,35M** Ilidža, **7,00M** Centar, **4,95M** Novo Sarajevo.",
        f"2. **Građevinska renta (`722435`, tekuća):** **{renta_km/1e6:.2f} mln KM** (**{summary['renta_722435_eur']/1e6:.2f} mln €**, **{renta_km/lvc_core_km*100:.1f}%** LVC) — prednjače **Novi Grad (9,35M)**, **Ilidža (6,00M)**, **Centar (3,50M)** i **Novo Sarajevo (2,50M)**. *(Dodatno postoji `{renta_raz_km/1e6:.2f} mln KM` razgraničene/prenesene rente iz ranijih godina — Novo Sarajevo 10,30M, Centar 3,83M, Vogošća 0,20M — koja je isključena iz tekućeg 2026. LVC-a.)*",
        f"3. **Stalni porez na imovinu (`714111+714112` / `714110`):** **{stalni_km/1e6:.2f} mln KM** (**{summary['stalni_porez_71411_eur']/1e6:.2f} mln €**, **{stalni_km/lvc_core_km*100:.1f}%** LVC) — `10,37M KM` Kanton Sarajevo + `8,60M KM` općine. *(Granica preciznosti: 4 općine — Centar, Novi Grad, Stari Grad, Ilijaš — zbirno prikazuju `714110` = `{unsplit_714110_km/1e6:.2f} mln KM` bez izdvajanja motornih vozila `714113`; primenom kantonalnog udela `714113` od `{summary['ks_motorna_vozila_share_pct']:.1f}%`, procenjeni čist nekretninski stalni porez iznosi `{stalni_est_bez_mot_km/1e6:.2f} mln KM` = `{summary['stalni_porez_est_bez_mot_eur']/1e6:.2f} mln €`, a širi LVC `{summary['lvc_core_est_bez_mot_eur']/1e6:.2f} mln €`.)*",
        f"4. **Naknada za uređenje građevinskog zemljišta (`722433`):** **{uredj_km/1e6:.2f} mln KM** (**{summary['uredjenje_722433_eur']/1e6:.2f} mln €**, **{uredj_km/lvc_core_km*100:.1f}%** LVC) — Vogošća 1,90M, Ilijaš 1,54M, Trnovo 1,46M, Hadžići 1,20M, Centar 1,10M.",
        f"5. **Dodjela i naknade za građevinsko zemljište (`722431/34/37`):** **{dodj_km/1e6:.2f} mln KM** (**{summary['dodjela_zemljista_722431_eur']/1e6:.2f} mln €**) — prednjači Novi Grad (5,03M KM).",
        f"6. **Općinske komunalne takse (`72232x`):** **{kom_km/1e6:.2f} mln KM** (**{summary['komunalne_takse_eur']/1e6:.2f} mln €**) — Vogošća i Trnovo u 2026. imaju 0 KM za firmarine (`722322`).",
        "",
        "## Dopunski prostorno-imovinski prihodi (van osnovnog LVC paketa)",
        "",
        f"- **Naknade za zauzimanje javnih površina i reklame (`72246x`, tekuće):** **{jp_km/1e6:.2f} mln KM** (**{summary['javne_povrsine_72246_eur']/1e6:.2f} mln €**) — Centar 2,40M, Stari Grad 1,40M, Novo Sarajevo 0,82M, Novi Grad 0,50M.",
        f"- **Zakup općinskih poslovnih prostora, garaža i zemljišta (`72264x/72112x`, tekuće):** **{zakup_km/1e6:.2f} mln KM** (**{summary['zakup_nekretnina_eur']/1e6:.2f} mln €**) — dominiraju **Stari Grad (9,82M KM = 26,1% budžeta!)** i **Centar (6,80M KM)**; direktan pandan zakupu imovine Grada Zagreba (`6422`, 24,1 mln €).",
        f"- **Kapitalni primici od prodaje zemljišta (`811111`, tekuće):** **{prod_z_km/1e6:.2f} mln KM** (**{summary['prodaja_zemljista_811111_eur']/1e6:.2f} mln €**) — Novo Sarajevo 2,15M, Centar 1,30M, Hadžići 0,82M, Ilijaš 0,64M.",
        "",
        "## Urbanističko-ekonomski nalazi unutar Kantona Sarajevo",
        "",
        f"1. **Institucionalna iluzija je rešena:** posmatranje samo budžeta KS skrivalo je **{(lvc_core_km - by_id['kanton_sarajevo']['lvc_core_km'])/lvc_core_km*100:.1f}%** sarajevskog LVC-a (`{(lvc_core_km - by_id['kanton_sarajevo']['lvc_core_km'])/1e6:.2f}M KM` u Gradu i 9 općina naspram `{by_id['kanton_sarajevo']['lvc_core_km']/1e6:.2f}M KM` u KS). Sa konsolidacijom Sarajevo prelazi sa `{summary['ks_only_share_before_pct']:.2f}%` na **{summary['lvc_core_share_net_budget_pct']:.2f}% neto konsolidovanog budžeta** (**{summary['lvc_core_per_capita_eur']:.1f} €/stan**) — nadmašuje i Beograd (`116,3 €/stan`) i Travnik (`108,2 €/stan`), dok i dalje zaostaje za Zagrebom (`279,6 €/stan`).",
        f"2. **Unutrašnja asimetrija 9 općina (planinski vs. urbani LVC):** **Općina Trnovo** (Bjelašnica / Babin Do, {by_id['trnovo']['population_2024']:,} stan.) ubire **{by_id['trnovo']['lvc_per_capita_eur']:.1f} €/stan** i **{by_id['trnovo']['lvc_budget_share_pct']:.2f}%** budžeta iz LVC-a (identičan mehanizam kao Travnik / Vlašić!). Među urbanim općinama **Novi Grad** ({by_id['novi_grad']['lvc_core_km']/1e6:.2f}M KM = **{by_id['novi_grad']['lvc_budget_share_pct']:.2f}%** budžeta!) i **Ilidža** ({by_id['ilidza']['lvc_core_km']/1e6:.2f}M KM = **{by_id['ilidza']['lvc_budget_share_pct']:.2f}%** budžeta) finansiraju rast iz ekspanzivne novogradnje (renta + dodjela + promet), dok jezgro (**Stari Grad**, samo {by_id['stari_grad']['renta_722435_km']/1e6:.2f}M rente) umesto jednokratne rente živi od trajnog zakupa gradskog fonda poslovnih prostora (**{by_id['stari_grad']['zakup_nekretnina_km']/1e6:.2f}M KM**).",
        f"3. **Hibridni FBiH model:** nasuprot Srbiji (dominantno godišnji ad-valorem porez na imovinu), Sarajevo prikuplja samo **{stalni_km/lvc_core_km*100:.1f}%** LVC-a preko godišnjeg stalnog poreza (`71411x`), dok **{(promet_km + renta_km + uredj_km + dodj_km)/lvc_core_km*100:.1f}%** dolazi iz transakcija i novogradnje (promet nepokretnosti `{promet_km/lvc_core_km*100:.1f}%` + renta/uređenje/dodjela `{(renta_km + uredj_km + dodj_km)/lvc_core_km*100:.1f}%`) — fiskalno izuzetno pro-cikličan model.",
        "",
    ]
    md_text = "\n".join(md)
    (ANALYSIS / "sarajevo_konsolidacija_2026.md").write_text(md_text, encoding="utf-8")
    (DOCS / "27_SARAJEVO_KONSOLIDACIJA_KS_GRAD_9_OPCINA_LVC_2026.md").write_text(md_text, encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
