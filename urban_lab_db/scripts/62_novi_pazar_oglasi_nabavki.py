"""62 - F3n krug 27 (2026-12-04): oglasi javnih nabavki Novog Pazara iz raw/common/ujn_oglasi (2018 csv, 2019-2020 xlsx; skripta 61).
Izvor je OGLAS (poziv/obavestenje), ne ugovor: nema ugovorene vrednosti u kolonama - broji se broj oglasa po narucioci/vrsti/postupku.
Prepoznavanje: (a) naziv narucioca sadrzi 'Нови Пазар' (cir/lat), (b) IdOpstina narucioca = IdOpstina Grada N. Pazara (utvrdjuje se iz (a)).
Izlaz: curated/analysis/novi_pazar_oglasi_nabavki_2018_2020.json. Pokretanje: python 62_novi_pazar_oglasi_nabavki.py"""
import csv, json, sys, collections
import openpyxl
from _paths import DB_DIR

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
D = DB_DIR / "raw/common/ujn_oglasi"
csv.field_size_limit(10**8)


def redovi(god):
    if god == 2018:
        with open(D / "opendata-2018.csv", encoding="utf-8-sig", newline="") as f:
            yield from csv.DictReader(f)
    else:
        wb = openpyxl.load_workbook(D / f"opendata-{god}.xlsx", read_only=True, data_only=True)
        ws = wb[wb.sheetnames[0]]
        it = ws.iter_rows(values_only=True)
        h = [str(x) if x is not None else "" for x in next(it)]
        for r in it:
            yield dict(zip(h, ["" if x is None else str(x) for x in r]))


def jeNP(naz):
    n = naz.lower()
    return "нови пазар" in n or "novi pazar" in n or "novog pazara" in n or "новог пазара" in n


out = {"izvor": "data.gov.rs skup 58ac73dbcbe3c810aa69cd4d (licenca sodl)", "godine": {}}
svi = collections.defaultdict(list)
opstine = collections.Counter()
for god in (2018, 2019, 2020):
    n = 0  # 2019/2020 xlsx: jedan oglas moze imati vise redova (verzije, AktuelnaVerzija/Parent_DokumentID) - broje se redovi, ne jedinstveni predmeti
    for r in redovi(god):
        n += 1
        r["_god"] = god
        # 2018 csv i 2019-2020 xlsx imaju razlicite nazive kolona (xlsx: ID_Dokument, Naziv, Opstina_ID, VrstaPostupka_ID, bez VrstaPredmeta)
        for a, b in (("SifraNabavke", "ID_Dokument"), ("NazivNarucioca", "Naziv"), ("IdOpstina", "Opstina_ID"), ("IdVrstaPostupka", "VrstaPostupka_ID")):
            if a not in r and b in r:
                r[a] = r[b]
        svi[god].append({k: r.get(k, "") for k in ("SifraNabavke", "NazivDokumenta", "NazivNarucioca", "MaticniBroj", "PIB", "IdOpstina",
                         "IdVrstaPostupka", "PredmetNabavke", "PredmetNabavke_ID", "VrstaPredmeta", "DatumPoslednjeIzmene", "Link")})
        if jeNP(r.get("NazivNarucioca", "")):
            opstine[r.get("IdOpstina", "")] += 1
    out["godine"][god] = {"redova_ukupno": n}
print("IdOpstina uz naziv NP:", opstine.most_common(5))
id_np = opstine.most_common(1)[0][0] if opstine else None
out["IdOpstina_NP_iz_naziva"] = id_np
rows = []
for god in svi:
    for r in svi[god]:
        po_nazivu = jeNP(r["NazivNarucioca"])
        po_opstini = id_np is not None and r["IdOpstina"] == id_np
        if po_nazivu or po_opstini:
            r["_god"] = god; r["_po_nazivu"] = po_nazivu; r["_po_opstini"] = po_opstini
            rows.append(r)
    out["godine"][god]["np_oglasa"] = sum(1 for r in rows if r["_god"] == god)
out["np_oglasa_ukupno"] = len(rows)
out["po_narucioc"] = collections.Counter(r["NazivNarucioca"] for r in rows).most_common(40)
out["po_vrsti_predmeta"] = collections.Counter(r["VrstaPredmeta"] for r in rows).most_common()
out["po_vrsti_postupka_id"] = collections.Counter(r["IdVrstaPostupka"] for r in rows).most_common()
# dedup: SifraNabavke jedinstvena po godini; 2019/2020 jos i samo AktuelnaVerzija=1 (u izlaz se nije prenosila, pa samo jedinstvene sifre)
out["jedinstvenih_sifri_po_godini"] = {str(g): len({r["SifraNabavke"] for r in rows if r["_god"] == g}) for g in (2018, 2019, 2020)}
out["radovi_po_narucioc"] = collections.Counter(r["NazivNarucioca"].strip() for r in rows if r["VrstaPredmeta"] == "радови").most_common(15)
_kljuc = ("урбанист", "планск", "пројект", "изградњ", "реконструкц", "путев", "улиц", "канализац", "водовод", "зграда", "објекат")
out["radovi_i_usluge_urbanisticki_kljucne_reci"] = {k: sum(1 for r in rows if k in r["PredmetNabavke"].lower() or k in r.get("NazivDokumenta", "").lower()) for k in _kljuc}
out["samo_po_opstini_nije_po_nazivu"] = sum(1 for r in rows if r["_po_opstini"] and not r["_po_nazivu"])
out["uzorak"] = sorted(({k: r[k] for k in ("_god", "SifraNabavke", "NazivNarucioca", "PredmetNabavke", "VrstaPredmeta", "DatumPoslednjeIzmene")} for r in rows),
                       key=lambda x: (x["_god"], x["SifraNabavke"]))[:15]
(DB_DIR / "curated/analysis/novi_pazar_oglasi_nabavki_2018_2020.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: out[k] for k in ("godine", "np_oglasa_ukupno", "IdOpstina_NP_iz_naziva", "po_vrsti_predmeta", "samo_po_opstini_nije_po_nazivu")}, ensure_ascii=False))
print(out["po_narucioc"][:12])
