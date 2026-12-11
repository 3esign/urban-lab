"""90 — PRAVA_IZVORA_MATRICA: matrica prava svih izvora iz postojeceg registra.

Cita postojeci registar curated/analysis/prava_izvora.json (49 izvora: host, izvor,
licenca, uslovi, dokaz_url, provereno, status, posledica) i manifest.jsonl (samo citanje)
i za svaki izvor broji koliko manifest redova pripada njegovim host-ovima (netloc ==
token ili poddomen), koje gradove i slojeve pokrivaju. Bez mreze; nista se ne preuzima.

PODELE U GRUPE A/B/C (ispravka iz svezenog kruga): polje `status` se NE koristi za
odluku — `potvrdjeno` znaci samo "uslovi su procitani", ne "izvor je otvoren".
O odlucivanju odlucuje ISKLJUCIVO tekst polja `licenca` i `uslovi`. Svaki izvor dobija
tacno jednu grupu; prvo pravilo koje se poklopi odozgo nadole pobedjuje:

  C) CEKA_SEMIRA — ako licenca sama kaze da je nema / nije procitana ("nepotvrdjeno",
     "nema licence", "nije nadjena/navedena", ... na pocetku polja licenca), ILI tekst
     licence/uslova sadrzi ogranicenje: sva prava zadrzana/pridrzana, all rights reserved,
     370/404, ograniceno/ogranicenje, na zahtjev, uz naknadu, tajnost, -NC (nekomercijalno),
     samo za citanje, bez kopiranja/saglasnosti/dozvole, zabranjeno, ne redistribuirati,
     nepregledano, krsenje. (Ako nije prepoznato ni otvoreno ni izricito, podrazumevano C.)
  B) OTVORENO_UZ_USLOVE — CC BY, ODbL, otvorena dozvola, slobodna ponovna upotreba /
     slobodan pristup, ponovna upotreba uz navodjenje izvora, dozvoljeno
     preuzimanje/kopiranje uz izvor, atribucija, share-alike, "unlimited and
     unrestricted use" uz citiranje.
  A) OTVORENO_BEZ_USLOVA — CC0, public domain, "nije autorsko delo" / javno dobro.

Izlaz:
  curated/analysis/PRAVA_IZVORA_MATRICA.json / .md

Pokretanje: python 90_prava_izvora_matrica.py
"""
import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from _paths import DB_DIR

ANALYSIS_DIR = DB_DIR / "curated" / "analysis"
REGISTAR = ANALYSIS_DIR / "prava_izvora.json"
MANIFEST = DB_DIR / "manifest.jsonl"

# C) CEKA_SEMIRA — (1) polje licenca na pocetku kaze da licence nema / nije procitana
C_NEMA_LICENCE = [
    "nepotvrdjeno",
    "nema licence",
    "nema izricite licence",
    "nema izjave o licenci",
    "nije navedena",
    "nije nadjena",
    "bez licence",
]
# C) CEKA_SEMIRA — (2) ogranicenje u kombinovanom tekstu licenca + uslovi.
# "ograniceno/ogranicenje" sa negativnim lookbehindom da "ne ogranicenje" (odnosno
# "bez ogranicenja") NE hvata — "ogranicenja" ionako nije podstring tih pravila.
C_OGRANICENJA = [
    "sva prava zadrzana",
    "sva prava pridrzana",
    "all rights reserved",
    "370/404",
    r"(?<!ne )ograniceno",
    r"(?<!ne )ogranicenje",
    "na zahtjev",
    "uz naknadu",
    "tajnoscu",
    "-nc",
    "samo nekomercijalno",
    "samo za citanje",
    "samo za direktno citanje",
    "bez kopiranja",
    "bez saglasnosti",
    "uz saglasnost",
    "prethodno odobrenje",
    "bez dozvole",
    "ne redistribuirati",
    "nepregledano",
    "krsenje",
]
# B) OTVORENO_UZ_USLOVE — otvorena licenca ili dozvoljena ponovna upotreba uz uslov
B_USLOVI = [
    "cc by",
    "odbl",
    "otvorena dozvola",
    "otvorena licenca",
    "slobodna ponovna upotreba",
    "slobodna ponovna uporaba",
    "slobodan pristup",
    "ponovna upotreba",
    "ponovna uporaba",
    "licenca za koriscenje podataka",
    "licenca za otvorene podatke",
    "otvoreni podaci",
    "unlimited and unrestricted use",
    "dozvoljeno preuzimanje",
    "dozvoljeno kopiranje",
    "navodjenje izvora",
    "uz navodjenje",
    "navesti izvor",
    "share-alike",
    "slobodnu upotrebu",
    "slobodnu uporabu",
]
# A) OTVORENO_BEZ_USLOVA — bez ikakvih obaveza
A_BEZ_USLOVA = [
    "cc0",
    "public domain",
    "nije autorsko delo",
    "javno dobro",
]

STRUKTURA_GRUPA = {
    "A": "A_OTVORENO_BEZ_USLOVA (CC0 / javno dobro — bez obaveza)",
    "B": "B_OTVORENO_UZ_USLOVE (CC BY / ODbL / otvorena dozvola / ponovna upotreba uz navodjenje izvora)",
    "C": "C_CEKA_SEMIRA (sva prava zadrzana / bez licence / nekomercijalno / ograniceno / nepotvrdjeno)",
}


def grupa_izvora(licenca, uslovi):
    """Grupa A/B/C po TEKSTU polja licenca i uslovi. Polje status se NE koristi za odluku.

    Prvo pravilo koje se poklopi odozgo nadole pobedjuje: C, pa B, pa A;
    ako nista nije prepoznato, podrazumevano C (CEKA_SEMIRA).
    Vraca (grupa, pravilo) gde je pravilo kratak opis koje je pravilo pogodjeno.
    """
    lic = (licenca or "").strip().lower()
    txt = (lic + "\n" + (uslovi or "")).lower()
    for p in C_NEMA_LICENCE:
        if lic.startswith(p):
            return "C", "C: polje licenca kaze da licence nema/nije procitana (%r)" % p
    for p in C_OGRANICENJA:
        if re.search(p, txt):
            return "C", "C: ogranicenje u tekstu licence/uslova (%r)" % p
    for p in B_USLOVI:
        if p in txt:
            return "B", "B: otvoreno uz uslove (%r)" % p
    for p in A_BEZ_USLOVA:
        if p in txt:
            return "A", "A: otvoreno bez uslova (%r)" % p
    return "C", "C: podrazumevano (nije prepoznato otvoreno) -> CEKA_SEMIRA"


def host_tokeni(host_polje):
    """'a.b; c.d, e.f' -> ['a.b', 'c.d', 'e.f'] (bez praznih)."""
    return [t.strip().lower() for t in host_polje.replace(",", ";").split(";") if t.strip()]


def main():
    reg = json.loads(REGISTAR.read_text(encoding="utf-8"))
    izvori = reg.get("izvori", [])

    # priprema: za svaki izvor skup tokena i index
    for i, z in enumerate(izvori):
        z["_tokeni"] = host_tokeni(z.get("host", ""))
        z["_idx"] = i

    def izvor_za_netloc(netloc):
        netloc = (netloc or "").lower()
        if not netloc:
            return None
        for z in izvori:
            for t in z["_tokeni"]:
                if netloc == t or netloc.endswith("." + t):
                    return z["_idx"]
        return None

    # manifest: samo citanje; broji se samo ok redovi sa local_path (isti izbor kao 73)
    po_izvoru = defaultdict(lambda: {"redova": 0, "gradovi": set(), "slojevi": set(), "url_primeri": []})
    bez_izvora = 0
    ukupno_redova = 0
    for line in open(MANIFEST, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        if not r.get("ok") or not r.get("local_path"):
            continue
        ukupno_redova += 1
        idx = izvor_za_netloc(urlsplit(r.get("url", "")).netloc)
        if idx is None:
            bez_izvora += 1
            continue
        d = po_izvoru[idx]
        d["redova"] += 1
        if r.get("city"):
            d["gradovi"].add(r["city"])
        if r.get("layer"):
            d["slojevi"].add(r["layer"])
        if len(d["url_primeri"]) < 2:
            d["url_primeri"].append(r["url"][:160])

    matrica = []
    for z in izvori:
        d = po_izvoru.get(z["_idx"], {"redova": 0, "gradovi": set(), "slojevi": set(), "url_primeri": []})
        grupa, pravilo = grupa_izvora(z.get("licenca"), z.get("uslovi"))
        matrica.append({
            "host": z.get("host"),
            "izvor": z.get("izvor"),
            "licenca": z.get("licenca"),
            "status": z.get("status"),
            "grupa": grupa,
            "pravilo": pravilo,
            "provereno": z.get("provereno"),
            "dokaz_url": z.get("dokaz_url"),
            "posledica": z.get("posledica"),
            "manifest_redova": d["redova"],
            "gradovi": sorted(d["gradovi"]),
            "slojevi": sorted(d["slojevi"]),
            "url_primeri": d["url_primeri"],
        })

    statusi = defaultdict(int)
    grupe = {g: [] for g in ("A", "B", "C")}
    for z in matrica:
        statusi[z["status"]] += 1
        grupe[z["grupa"]].append(z)
    izvestaj = {
        "alat": "90_prava_izvora_matrica.py",
        "pokrenuto": datetime.now(timezone.utc).isoformat(),
        "izvor_podataka": "postojeci registar curated/analysis/prava_izvora.json + manifest.jsonl (samo citanje, bez mreze)",
        "napomena_registra": reg.get("napomena"),
        "pravilo_podele": (
            "Grupa A/B/C se odredjuje ISKLJUCIVO iz teksta polja licenca i uslovi; "
            "polje status se NE koristi za odluku (potvrdjeno = samo 'uslovi procitani'). "
            "Prvo pravilo koje se poklopi odozgo nadole: C) CEKA_SEMIRA (licenca nema / "
            "sva prava zadrzana / -NC nekomercijalno / 370-404 ograniceno / samo citanje / "
            "bez licence...), B) OTVORENO_UZ_USLOVE (CC BY, ODbL, otvorena dozvola, "
            "ponovna upotreba uz navodjenje izvora), A) OTVORENO_BEZ_USLOVA (CC0, javno dobro). "
            "Nerazvrstano ide podrazumevano u C."
        ),
        "struktura_grupa": STRUKTURA_GRUPA,
        "izvora_ukupno": len(matrica),
        "statusi": dict(statusi),
        "grupe_broj": {g: len(grupe[g]) for g in ("A", "B", "C")},
        "manifest_ok_redova_sa_fajlom": ukupno_redova,
        "manifest_redova_bez_prepoznatog_izvora": bez_izvora,
        "matrica": matrica,
    }
    jp = ANALYSIS_DIR / "PRAVA_IZVORA_MATRICA.json"
    jp.write_text(json.dumps(izvestaj, ensure_ascii=False, indent=1), encoding="utf-8")

    def kratko(s, n=90):
        s = (s or "").replace("\n", " ")
        return s if len(s) <= n else s[: n - 1] + "…"

    md = ANALYSIS_DIR / "PRAVA_IZVORA_MATRICA.md"
    with open(md, "w", encoding="utf-8") as f:
        f.write(f"# Matrica prava izvora ({izvestaj['pokrenuto'][:10]})\n\n")
        f.write("Podela u grupe A/B/C je po **tekstu polja licenca i uslovi** (prvo pravilo odozgo nadole: "
                "C pa B pa A); polje `status` se ne koristi za odluku — `potvrdjeno` znaci samo da su uslovi procitani. "
                f"Iz {len(matrica)} izvora registra: " +
                ", ".join(f"{g} = {len(grupe[g])}" for g in ("A", "B", "C")) +
                f". Manifest ok redova sa fajlom: {ukupno_redova}, bez prepoznatog izvora: {bez_izvora}.\n\n")
        for g in ("A", "B", "C"):
            f.write(f"## {STRUKTURA_GRUPA[g]} — {len(grupe[g])} izvora\n\n")
            f.write("| izvor (host) | licenca | status | pravilo | manifest redova | gradovi | dokaz |\n")
            f.write("|---|---|---|---|---|---|---|\n")
            for z in sorted(grupe[g], key=lambda x: -(x["manifest_redova"] or 0)):
                gradovi = ",".join(z["gradovi"][:6]) + ("…" if len(z["gradovi"]) > 6 else "")
                f.write(f"| {kratko(z['izvor'] or z['host'], 60)} (`{kratko(z['host'], 50)}`) "
                        f"| {kratko(z['licenca'], 70)} | {z['status']} | {kratko(z['pravilo'], 60)} "
                        f"| {z['manifest_redova']} | {gradovi or '-'} | {kratko(z['dokaz_url'], 50)} |\n")
            f.write("\n")
        f.write("Napomena registra: " + (reg.get("napomena") or "") + "\n")
    print(json.dumps({"izvora": len(matrica), "statusi": dict(statusi),
                      "grupe_broj": izvestaj["grupe_broj"],
                      "manifest_redova_bez_izvora": bez_izvora}, ensure_ascii=False))


if __name__ == "__main__":
    main()
