# 20 — Literatura K54 (sveži krug 30): poslednja tura novih OA ruta za 4 [V] stavke pravca T

Datum: 05.12.2026 · Sesija: c1795903849537sm4w · Faza iz cilja: provera [V] stavki (posle K53)

## Šta je urađeno

1. **Treća uzastopna provera 4 [V] stavki pravca T preko ruta koje K52/K53 nisu dirao**
   (alat `alati/k54-v-nove-rute.cjs`, sirovi nalaz `inventar-sirovo/k54/v-nove-rute.json`):
   - **handle.net API** za `11250/3036001`: handle sada razrešava na novi **NVA Sikt** (`nva.sikt.no/registration/0198cc867309-…`);
     API host `api.nva.unit.no` vraća **403 bez autentikacije** — green OA kopija (CC-BY-NC-ND) postoji, ali je fajl iza prijave.
   - **doi.org content-negotiation** (`Accept: application/pdf`): V-T1 → Elsevier linkinghub HTML (paywall); V-T2/V-T3 → 403.
   - **Semantic Scholar** (`openAccessPdf`, `/pdf` endpoint), **Unpaywall SVE oa_locations** i **OpenAlex SVE pdf lokacije** sa HEAD proverom svakog PDF-a:
     V-T1 jedina lokacija NTNU/NVA (auth), V-T3 jedina lokacija iwaponline PDF → **403 i uz kompletne browser headere** (curl Chrome UA).
   - **fatcat** nedostupan; **scholar.archive.org** iza Archive-It challenge-a; **BASE** i **ddd.uab.cat** iza bot-challenge-a (nije zaobiđeno).
   - Za Brown/Wong: **Monash Pure ws/api** 404, `research.monash.edu` 403, **figshare** search 400, **watersensitivecities.org.au** bez PDF-a.
   - Za Cvejić i dr. 2011 (ISBN 978-86-7924-093-4): **doiserbia** bez rezultata (search prazan/404, OAI 404), **Crossref** 0 pogodaka za poglavlje,
     **Google Books** API 429, **Open Library** ISBN 404, `arhiv.af.bg.ac.rs` DNS ne postoji.
   - **Zaključak: bez legalnog otvorenog PDF-a — sve 4 stavke ostaju [V]** (postojanje potvrđeno preko Crossref/OpenAlex/Unpaywall/S2).

2. **Upis u literatura/08** (`alati/k54-lokalno-08.cjs`): kolona „Lokalno" 4 [V] reda pravca T dopunjena napomenom
   „ponovljeno 05.12.2026 (K54) … ostaje [V]"; novi bullet „Zaključeno 05.12 (K54)" u sekciji „Otvoreno";
   `literatura/README.md` dopunjen K54 pasusom. Literatura živi u sesiji c1795903849537sm4w.

## Provera

- Nema novih preuzimanja — `manifest.jsonl` ostaje isti broj redova; `37_audit_manifest.py --brzo`: **0 neuspelih**, 564 raw fajla, **97/97 poreklo**.
- `83_kriterijum_gotovog.py`: **ISPUNJEN** — A: 0, B: 97/97, C: true (prave OSM osnove NP+TR aktivne u server.mjs), D: proveren literatura sloj.
- Sirovi dokaz: `inventar-sirovo/k54/k54-nalaz.md` + `v-nove-rute.json` (sesija).

## Sledeće

- Literatura sloj je zaključno obrađen: BHS pretraga (K53, 0 pogodaka zaključno), [V] stavke proverene u 3 kruga (K52/K53/K54, ~40 ruta) — bez legalnog PDF-a.
- Licenca koda projekta čeka Semirovu odluku (predlog `docs/10_LICENCA_PREDLOG.md`).
- Ostalo otvoreno iz cilja: prava izvora jedan po jedan, ponovljivost gradnje od nule, 87 neuspelih preuzimanja, Novi Pazar bez nabavki, prave osnove zgrada umesto kvadra.
