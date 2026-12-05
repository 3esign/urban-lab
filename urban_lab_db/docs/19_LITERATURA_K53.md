# 19 — Literatura K53 (sveži krug 29): BHS pretraga po naslovu za K/L/M/O/T + ponovna provera [V] stavki

Datum: 05.12.2026 · Sesija: c1795903849537sm4w · Faza iz cilja: provera BHS prevoda (posle K52)

## Šta je urađeno

1. **Dublja BHS pretraga po naslovu (kw)** u plus-legacy COBISS.SR (`sr/sr_latn`), COBISS.BH (`bh/bs`),
   COBISS.CG (`cg/cnr_latn`), KGZ (`katalog.kgz.hr`) i NSK (javni Alma SRU) nad svim stranim delima
   pravaca **K, L, M, O, T** iz `literatura/08-teorija-sira.md` — 59 naslova, svi upiti HTTP 200,
   **0 pogodaka** (`inventar-sirovo/bhs-naslovi-K53-KLM.json`, `bhs-naslovi-K53-v2-O.json`,
   `bhs-naslovi-K53-v2-OT.json`, alat `alati/k53-bhs-naslovi.cjs`). Zaključno: nijedno delo iz tih
   pravaca nema BHS prevod. Nalaz upisan u kolonu „BHS prevod“ 52 reda u `_sirovo/08-*.md`
   (`alati/k53-upis-bhs.cjs`), 08 regenerisan (`slozi08.cjs` sa ažuriranim uvodom i sekcijom
   „Otvoreno“); 5 redova su domaća dela (Cvejić, Marić, Stojić, MPGI, UNDP) — bez prevoda.
   Kriterijum sesije (`alati/kriterijum.cjs`): **PADA 0**.

2. **Ponovna provera [V] stavki pravca T preko novih OA ruta** — bez legalnog otvorenog PDF-a,
   ostaju [V] (postojanje potvrđeno preko Unpaywall/OpenAlex/S2/Crossref):
   - Gómez-Baggethun i Barton 2013 (DOI 10.1016/j.ecolecon.2012.08.019): OpenAlex content proxy
     `content.openalex.org/works/W1967360446.pdf` → 429; Wayback CDX nad NTNU (filter `*3036001*`)
     i `hdl.handle.net/11250/3036001*` → 0 PDF capture-a; direktni PDF blokiran bot-proverom.
   - Wong i Brown 2009 (DOI 10.2166/wst.2009.436) i Brown, Keath i Wong 2009 (DOI 10.2166/wst.2009.029):
     iwaponline.com 403 botu; Wayback CDX nad `iwaponline.com/wst/article-pdf/60/3/673/*`,
     `.../59/5/847/*` i article stranicama → 0 PDF capture-a.
   - Cvejić i dr. 2011 (monografija AF Beograd, ISBN 978-86-7924-093-4): Wayback nad `sfb.bg.ac.rs/*`
     daje samo druge publikacije (provereno pdftotext-om, bez Cvejić poglavlja — odbačeno); OL 404,
     GB 429, IA bez zapisa.
   - Nalazi: `inventar-sirovo/k53/v-ponovno.json`, `v-pdf.json`, `v-pdf2.json`; alati
     `alati/k53-v-ponovno.cjs`, `k53-v-pdf.cjs`, `k53-v-pdf2.cjs`. Kolona „Lokalno“ u pravcu T
     ažurirana (`alati/k53-lokalno-08.cjs`): 11 [O-K52] + 4 [V] sa napomenom „ponovljeno 05.12.2026
     (K53) … ostaje [V]“.

## Provera

- Nema novih preuzimanja — `manifest.jsonl` ostaje **753 reda**; `37_audit_manifest.py --brzo`:
  **0 neuspelih**, 564 raw fajla, 97/97 poreklo.
- `83_kriterijum_gotovog.py`: **ISPUNJEN** — A: 0, B: 97/97, C: true (prave OSM osnove NP+TR aktivne
  u server.mjs), D: proveren literatura sloj.
- Literatura živi u sesiji c1795903849537sm4w (`literatura/`, uz usvojenu kopiju na Univerzitetu);
  sirovi dokaz: `inventar-sirovo/k53/k53-nalaz.md`.

## Sledeće

- Licenca koda projekta čeka Semirovu odluku (predlog `docs/10_LICENCA_PREDLOG.md`).
- Ostalo otvoreno iz cilja: prava izvora jedan po jedan, ponovljivost gradnje od nule, 87 neuspelih
  preuzimanja, Novi Pazar bez nabavki, prave osnove zgrada umesto kvadra.
