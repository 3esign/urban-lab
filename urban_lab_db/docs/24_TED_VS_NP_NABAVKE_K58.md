# 24 — Analiza K58 (sveži krug 34): TED/EJN vs NP — struktura javnih nabavki (otvoreno pitanje 5 iz sinteze)

Datum: 05.12.2026 · Sesija: c1795903849537sm4w · Faza iz cilja: analiza po otvorenim pitanjima fajla `literatura/10` (posle K55 sinteze, K56/OP3, K57/OP4)

## Šta je urađeno

1. **Zatvoreno otvoreno pitanje 5** iz `literatura/10-sinteza-ekonomija-grada.md` §5 (teza 10 — javne nabavke kao signal ekonomije grada): nova skripta `scripts/86_ted_vs_np_nabavke_struktura.py` upoređuje strukturu nabavki ostalih gradova iz baze v4.2 sa strukturom Novog Pazara.
   - Izvori (samo lokalno, **bez preuzimanja** — manifest nepromenjen, 758 redova):
     - `curated/urban_lab_5cities_v4.sqlite` tabela `domain_signals_procurement` (1850 redova): **Beograd 200** (TED 2020-01..2021-09, vrednosti 0 — samo CPV/postupak), **Zagreb 300** (TED 2023-12..2025-01, 469,04 mln EUR, 202 pobednika), **Sarajevo 1050** (EJN BiH + TED, 2020-01..2026-11, 15,92 mln EUR, 850 sa brojem ponudilaca), **Travnik 300** (EJN BiH, 2026-10..2026-11, 2,57 mln EUR).
     - `curated/analysis/novi_pazar_oglasi_nabavki_2018_2020.json` (data.gov.rs skup 58ac73db, licenca sodl): **854 NP oglasa 2018-2020** (368/282/204), bez vrednosti (oglasi, ne ugovori).
   - CPV konvencija: numerička divizija 45=radovi, 01-44 i 48=dobara, 46/47/49-98=usluge; EJN BiH čuva tekstualni naziv CPV grupe („Kupovina“, „Ostale usluge“, „Izgradnja cijele građevine…“) — mapirano po ključnim rečima.
   - Metrike po gradu: struktura po kategoriji (broj i vrednost, udeli), single-bidder udeo (gde postoji broj ponudilaca), udeo otvorenih postupaka, koncentracija pobednika CR3/HHI po vrednosti (samo Zagreb ima i vrednosti i pobednike).
2. **Rezultat** (`curated/analysis/ted_vs_np_nabavke_struktura.csv` / `.json` / `.md`) — struktura po broju (dobara/usluge/radovi):
   - **Novi Pazar 59,0% / 23,9% / 17,1%** (854 oglasa; dominantna vrsta postupka id=7 — 74,0%).
   - **Zagreb 51,3% / 41,7% / 7,0%** po broju, ali **po vrednosti radovi 31,5%** (469 mln EUR; CPV 45 = 147,7 mln); otvoreni postupci 88,3%; **CR3 pobednika 35,2% (HHI 0,062)** — umerena koncentracija.
   - **Sarajevo 46,2% / 45,8% / 8,0%** po broju (po vrednosti radovi 44,0%); otvoreni samo 24,5% (Direktni sporazum 651/1050); **single-bidder 12,7%** (108/850 sa podatkom).
   - **Travnik 47,3% / 40,7% / 12,0%** po broju (po vrednosti radovi 41,7%); otvoreni 12,7%; **single-bidder 8,7%** (26/300).
   - **Beograd 23,5% / 49,5% / 27,0%** po broju (TED uzorak 200 ugovora 2020-21 bez vrednosti); otvoreni 62,0%.
3. **Zaključak za tezu 10:** struktura nabavki zaista razlikuje gradove — NP dominiraju dobara (59%, „mala nabavka“), Beograd usluge+radovi, Zagreb uravnoteženiji sa velikim udelom radova po vrednosti; BiH gradovi (EJN) imaju visok udeo direktnih sporazuma (SA 62%, TR 80%) i single-bidder 8,7-12,7% — slabija konkurencija nego u Zagrebu (88% otvorenih, CR3 35%). Uporedivo po strukturi (udeli), ne po apsolutnim vrednostima.

## Ograničenja

Periodi se ne poklapaju (NP 2018-2020 oglasi bez vrednosti; BG TED 2020-2021 bez vrednosti; ZG TED 2023-2025; EJN SA 2020-2026, TR samo 2026-10..11 — mali uzorak). NP skup ima samo oglase (nema ugovorene vrednosti). CR3/HHI samo za Zagreb (pobednici linkovani samo u TED delu).

## Provera

- Bez preuzimanja: `manifest.jsonl` nepromenjen (758 redova); `37_audit_manifest.py --brzo` — **0 otvorenih neuspelih**, 97/97 poreklo.
- `83_kriterijum_gotovog.py` — ISPUNJEN (A:0, B:97/97, C:true, D:provereno).
- Skripta ponovljiva: `python 86_ted_vs_np_nabavke_struktura.py` iz `scripts/` (stdlib only, read-only nad bazom i analizom).

## Sledeće

- Preostala otvorena pitanja iz fajla 10: **OP1 GHSL R2023A gradijenti gustine za 5 gradova** (preuzimanje + manifest red), **OP2 poreske zone ZA/SA/TR** iz službenih glasila.
- Licenca koda čeka Semirovu odluku (`docs/10_LICENCA_PREDLOG.md`).
