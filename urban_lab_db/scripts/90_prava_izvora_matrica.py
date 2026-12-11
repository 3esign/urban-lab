"""90 — PRAVA_IZVORA_MATRICA: matrica prava svih izvora iz postojeceg registra.

Cita postojeci registar curated/analysis/prava_izvora.json (49 izvora: host, izvor,
licenca, uslovi, dokaz_url, provereno, status, posledica) i manifest.jsonl (samo citanje)
i za svaki izvor broji koliko manifest redova pripada njegovim host-ovima (netloc ==
token ili poddomen), koje gradove i slojeve pokrivaju. Bez mreze; nista se ne preuzima.

Statusi registra: potvrdjeno = tekst licence/uslova procitan na izvoru;
procitano-bez-licence = izvor procitan, licence nema (podrazumevano autorsko pravo);
nepotvrdjeno = jos nije citano.

Izlaz:
  curated/analysis/PRAVA_IZVORA_MATRICA.json / .md

Pokretanje: python 90_prava_izvora_matrica.py
"""
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from _paths import DB_DIR

ANALYSIS_DIR = DB_DIR / "curated" / "analysis"
REGISTAR = ANALYSIS_DIR / "prava_izvora.json"
MANIFEST = DB_DIR / "manifest.jsonl"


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
        matrica.append({
            "host": z.get("host"),
            "izvor": z.get("izvor"),
            "licenca": z.get("licenca"),
            "status": z.get("status"),
            "provereno": z.get("provereno"),
            "dokaz_url": z.get("dokaz_url"),
            "posledica": z.get("posledica"),
            "manifest_redova": d["redova"],
            "gradovi": sorted(d["gradovi"]),
            "slojevi": sorted(d["slojevi"]),
            "url_primeri": d["url_primeri"],
        })

    statusi = defaultdict(int)
    for z in matrica:
        statusi[z["status"]] += 1
    izvestaj = {
        "alat": "90_prava_izvora_matrica.py",
        "pokrenuto": datetime.now(timezone.utc).isoformat(),
        "izvor_podataka": "postojeci registar curated/analysis/prava_izvora.json + manifest.jsonl (samo citanje, bez mreze)",
        "napomena_registra": reg.get("napomena"),
        "izvora_ukupno": len(matrica),
        "statusi": dict(statusi),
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
        f.write(f"Iz {len(matrica)} izvora registra: " +
                ", ".join(f"{k} = {v}" for k, v in sorted(statusi.items())) +
                f". Manifest ok redova sa fajlom: {ukupno_redova}, bez prepoznatog izvora: {bez_izvora}.\n\n")
        f.write("| izvor (host) | licenca | status | manifest redova | gradovi | dokaz |\n")
        f.write("|---|---|---|---|---|---|\n")
        for z in sorted(matrica, key=lambda x: (x["status"] != "potvrdjeno", -(x["manifest_redova"] or 0))):
            gradovi = ",".join(z["gradovi"][:6]) + ("…" if len(z["gradovi"]) > 6 else "")
            f.write(f"| {kratko(z['izvor'] or z['host'], 60)} (`{kratko(z['host'], 50)}`) "
                    f"| {kratko(z['licenca'], 70)} | {z['status']} | {z['manifest_redova']} "
                    f"| {gradovi or '-'} | {kratko(z['dokaz_url'], 50)} |\n")
        f.write("\nNapomena registra: " + (reg.get("napomena") or "") + "\n")
    print(json.dumps({"izvora": len(matrica), "statusi": dict(statusi),
                      "manifest_redova_bez_izvora": bez_izvora}, ensure_ascii=False))


if __name__ == "__main__":
    main()
