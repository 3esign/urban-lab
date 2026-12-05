# Urban Lab — audit manifesta (generisano)

Generisano: 2026-12-04T23:53:25+00:00 · skripta `scripts/37_audit_manifest.py` · režim: pun (SHA-256). Samo čita; ne uređuje se ručno.

## Zbir

| Mera | Vrednost |
|---|---:|
| Redova u manifestu | 646 |
| Uspešnih preuzimanja (`ok`) | 479 |
| Neuspelih redova (ukupno) | 167 |
| od toga isti URL ili isto odrediste kasnije uspelo | 142 |
| Neuspelih otvorenih (URL nikad nije uspeo, bez rucno precrtanih) | 0 |
| Rucno precrtano sa razlogom | 7 |
| Uspešni red: sha_ok | 452 |
| Uspešni red: tok_bez_fajla | 2 |
| Uspešni red: zamenjen_novijim_redom | 25 |
| Isti `local_path` iz više redova | 20 |
| Fajlova u `raw/` | 545 |
| Fajlova u `raw/` bez reda u manifestu | 97 |
| od toga poreklo zabeleženo (`provenance_raw_bez_manifesta.jsonl`, SHA se poklapa) | 97 |
| od toga bez zabeleženog porekla | 0 |

## Otvorena neuspela preuzimanja po uzroku

| Uzrok | Broj | Popravka |
|---|---:|---|

## Rucno precrtano (7)

- `common` · `rzs_agri2023_tables` · https://popispoljoprivrede.stat.gov.rs/media/31161/табела-43-живина-по-врстама-на-дан-30-септембра-2023.xlsx — popispoljoprivrede.stat.gov.rs (2026-12-04): adresa je na stranici /sr-Cyrl/tabele/ ali server je odbija (HTTP 403, i sa Referer/UA); ostale tabele (npr. tabela-41) rade sa istim zaglavljima; zastita ne sme da se zaobilazi; zamena: trazena tabela zivine nije kriticna, vratiti se ako RZS otvori fajl
- `common` · `wave4_elections_bih` · https://www.izbori.ba/api_2018/race5_electoralunit/WebResult_2024MUNIP1_2026_2_11_13_38_50/1 — izbori.ba (2026-12-04): server vraca SQL gresku 'Invalid object name ...Race_5.ElectoralUnit' - snimak MUNIP1_2026_2_11 vise ne postoji; i u konacnom snimku MUNI_2024_9_19 race5 daje isti 500, a race9 radi (15991 B, ok u manifestu)
- `common` · `wave4_elections_bih` · https://www.izbori.ba/api_2018/race9_electoralunit/WebResult_2024MUNIP1_2026_2_11_13_38_50/1 — izbori.ba (2026-12-04): stari snimak MUNIP1_2026_2_11 ne postoji (SQL 'Invalid object name'); isti race9 u konacnom snimku MUNI_2024_9_19 uspeo (15991 B)
- `sarajevo` · `wave4_news_rss` · https://www.indikator.ba/index.php?format=feed&type=rss — indikator.ba (2026-12-04): sajt radi (200), RSS adresa i /feed, /feed/ vracaju 404, naslovna nema <link rel=alternate> feed
- `travnik` · `wave2_l_fiscal` · https://sbk-ksb.gov.ba/hr/dokumenti/budzet-proracun.html — sbk-ksb.gov.ba (2026-12-04): sajt radi (200), stranica proracuna ne postoji; naslovna nema veze na proracun/budzet; drugi izvor za fiskalne podatke Travnika je potreban
- `travnik` · `wave4_news_gdelt` · https://api.gdeltproject.org/api/v2/doc/doc?query=Travnik+%28Bosnia+OR+economy+OR+investment+OR+road+OR+municipality+OR+tourism%29&mode=artlist&maxrecords=40&timespan=3m&format=json — api.gdeltproject.org (2026-12-04): HTTP 429 u 13 pokusaja kroz vise krugova, i posle pauze od 30 s (56_retry_gdelt_travnik.py); zamenski upit bez 'municipality' prosao (gdelt_artlist_travnik_retry.json, 1172 B) ali vraca 2 clanka iz SAD (Abraham, hometownsource.com) - nema vrednosti za Travnik; GDELT pokriva Beograd, Zagreb, Sarajevo i Novi Pazar
- `zagreb` · `wave4_news_rss` · https://lidermedia.hr/rss/ — lidermedia.hr (2026-12-04): sajt radi (200), /rss/, /rss, /feed, /feed/, /feed/rss vracaju 404, naslovna nema feed

## Fajlovi u raw/ bez reda u manifestu

| Grad (folder) | Broj |
|---|---:|
| common | 1 |
| novi_pazar | 1 |
| wave2_l | 7 |
| wave3 | 7 |
| wave4 | 79 |
| wave5 | 2 |

| Vrsta (po poreklu) | Broj |
|---|---:|
| probe | 58 |
| izvedeno | 36 |
| preuzeto | 3 |

| Ekstenzija | Broj |
|---|---:|
| .json | 48 |
| .bin | 39 |
| .zip | 3 |
| .js | 3 |
| .txt | 2 |
| .html | 2 |

## Tokovi bez sačuvanog fajla (2)

Zabeleženi samo veličina i SHA-256 (strim, bez `local_path`). Ponovljivost: provereno 2026-12-04 (`59_apr_stream_sha_check.py`): oba strima danas daju DRUGAČIJI SHA (companies 57 715 910 → 57 911 375 B; financial-statements 56 946 109 → 56 962 427 B) jer APR osvežava snimak. Trajan zapis su izvedeni fajlovi u `raw/` (`apr_*_companies.jsonl`, `apr_*_hinterland*.jsonl`, presek 2026-10-31), ne sirovi strim.

- `companies_raw_stream` · https://openapi.apr.gov.rs/api/opendata/companies · 57715910 B · sha256 `9e22b54254f442e0…`
- `companies_fi_raw_stream` · https://openapi.apr.gov.rs/api/opendata/companies/financial-statements · 56946109 B · sha256 `fa0933ca595715da…`

## Ponovljivost (replay) — stanje 2026-12-05T00:11Z

Puni replay `manifest.jsonl` (452 cilja, alat `73_replay_manifest.py` + `74_replay_merge.py`): 193 ok (SHA+bytes), 133 razlikuje se (dinamički izvori: OSM/Overpass, senzori, procurement BIH, RSS/GDELT, APR strim), 126 greska. Sirovi replay isečci (`*.json`) više nisu u gitu — premešteni u `urban_lab_db/curated/raw/replay_slices/` (pravilo mase); `.md` rezimi ostaju u `curated/analysis/replay_slices/`. Retry (`75_replay_retry.py`, resumable preko `.scratch/retry75_progress.json`, `--samo-merge` primenjuje progress kad krug preseče): 116/137 palih ponovljeno, 11 prešlo u razlikuje_se, 126 ostaje greska (80 OpenAlex: 53x HTTP 400 posle normalizacije, 26x jos 429, 3 uspesna; ostatak Overpass/TED/RZS/CORDIS/UJN/GDELT, uglavnom veliki fajlovi ili trajni 4xx/5xx). Detalji: `curated/analysis/replay_manifest.md` i `replay_retry.md`.
