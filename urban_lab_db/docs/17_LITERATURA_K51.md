# 17 — Literatura K51 (sveži krug 26): preuzimanja otvorenih PDF-ova, pravac T

Datum: 05.12.2026 · Sesija: c1795903849537sm4w · Faza iz cilja: preuzimanja (posle ključnih pojmova i prevoda)

## Šta je preuzeto

Pet legalno otvorenih dela iz pravca **T — zelena i plava infrastruktura, voda, klima i zdravlje**
(sedmica 7, direktno vezana za Travnik: Lašva, Plava voda, klizišta, poplave 2014) preuzeto je u
`urban_lab_db/raw/common/literatura_t/` i registrovano u `manifest.jsonl` (740 redova):

| Delo | Izvor | Fajl | Bajtova | sha256 (prvih 12) |
|---|---|---|---:|---|
| IUCN, *Global Standard for Nature-based Solutions*, 1. izd. 2020 | portals.iucn.org (DOI 10.2305/IUCN.CH.2020.08.en → node 49070) | `iucn_nbs_global_standard_2020.pdf` | 3 050 676 | 93752e03b83a |
| Kabisch i dr. 2016, *Ecology and Society* 21(2):39 | ecologyandsociety.org (OA, Resilience Alliance) | `kabisch_2016_nbs_urban_ecology_society_21_2_39.pdf` | 3 324 172 | 362e6e0fbb9d |
| Konijnendijk 2023, pravilo 3–30–300, *J. For. Res.* 34:821–830 | link.springer.com (OA CC BY, DOI 10.1007/s11676-022-01523-z) | `konijnendijk_2023_3-30-300_jfr_34_821.pdf` | 623 170 | aa8305464b1e |
| Hansen & Pauleit 2014, *Ambio* 43(4):516–529 | link.springer.com (OA, DOI 10.1007/s13280-014-0510-2) | `hansen_pauleit_2014_multifunctionality_ambio_43.pdf` | 567 262 | 14f681e66325 |
| WHO Europe 2016, *Urban green spaces and health* | WHO IRIS handle 10665/345751 (CC BY-NC-SA 3.0 IGO) | `who_europe_2016_urban_green_spaces_health.pdf` | 4 326 133 | 9798c6465319 |

Sadržaj proveren (pdftotext, prvih stranica): naslovi, autori i DOI-jevi se poklapaju sa stavkama u
`literatura/08-teorija-sira.md` (kolona „Lokalno" ažurirana, oznaka [O-K51], u sesiji i u usvojenoj
kopiji `Univerzitet/nastava/travnik/up2/literatura/`).

## Provera

- `37_audit_manifest.py --brzo`: 740 redova, **0 neuspelih**, raw fajlova 553, bez manifesta 97.
- `83_kriterijum_gotovog.py`: **ISPUNJEN** — A: 0 otvorenih neuspelih, B: 97/97 poreklo, C: prave osnove NP+TR aktivne u server.mjs, D: literatura sesije.

## Nisu uspela (ostaju [V], postojanje potvrđeno preko nezavisnog API-ja)

- Tzoulas i dr. 2007 (DOI 10.1016/j.landurbplan.2007.02.001): e-space.mmu.ac.uk vraća HTTP 202 (u obradi),
  usir.salford.ac.uk vraća HTML umesto PDF-a; Unpaywall/S2 potvrđuju green OA postojanje.
- Zevenbergen i dr. 2018, *Water* 10(9):1230 (DOI 10.3390/w10091230): MDPI `/pdf` blokira 403 (bot),
  PMC nema zapis; Unpaywall/S2 potvrđuju gold CC BY na MDPI.

## Sledeće (K52)

- Preostala preuzimanja iz pravca T (14 od 19 „otvorenih" stavki još bez lokalnog fajla) i po potrebi
  pravci D, G, I, L, M (0 BHS prevoda, få otvorenih).
- BHS prevodi: pretraga COBISS.SR/BH/CG, KGZ, NSK za preostala strana dela u 08.
- K51-licenca koda projekta i dalje čeka Semirovu odluku (predlog `docs/10_LICENCA_PREDLOG.md`).
