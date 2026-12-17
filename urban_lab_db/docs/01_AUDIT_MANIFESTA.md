# Urban Lab — audit manifesta (generisano)

Generisano: 2026-12-17T15:47:07+00:00 · skripta `scripts/37_audit_manifest.py` · režim: brzo (bez SHA). Samo čita; ne uređuje se ručno.

## Zbir

| Mera | Vrednost |
|---|---:|
| Redova u manifestu | 905 |
| Uspešnih preuzimanja (`ok`) | 716 |
| Neuspelih redova (ukupno) | 189 |
| od toga isti URL ili isto odrediste kasnije uspelo | 142 |
| Neuspelih otvorenih (URL nikad nije uspeo, bez rucno precrtanih) | 0 |
| Rucno precrtano sa razlogom | 16 |
| Uspešni red: tok_bez_fajla | 62 |
| Uspešni red: velicina_ok | 574 |
| Uspešni red: velicina_razlicita | 2 |
| Uspešni red: zamenjen_novijim_redom | 78 |
| Isti `local_path` iz više redova | 44 |
| Fajlova u `raw/` | 664 |
| Fajlova u `raw/` bez reda u manifestu | 97 |
| od toga poreklo zabeleženo (`provenance_raw_bez_manifesta.jsonl`, SHA se poklapa) | 97 |
| od toga bez zabeleženog porekla | 0 |

## Otvorena neuspela preuzimanja po uzroku

| Uzrok | Broj | Popravka |
|---|---:|---|

## Rucno precrtano (16)

- `common` · `rzs_agri2023_tables` · https://popispoljoprivrede.stat.gov.rs/media/31161/табела-43-живина-по-врстама-на-дан-30-септембра-2023.xlsx — popispoljoprivrede.stat.gov.rs (2026-12-04): adresa je na stranici /sr-Cyrl/tabele/ ali server je odbija (HTTP 403, i sa Referer/UA); ostale tabele (npr. tabela-41) rade sa istim zaglavljima; zastita ne sme da se zaobilazi; zamena: trazena tabela zivine nije kriticna, vratiti se ako RZS otvori fajl
- `common` · `wave4_elections_bih` · https://www.izbori.ba/api_2018/race5_electoralunit/WebResult_2024MUNIP1_2026_2_11_13_38_50/1 — izbori.ba (2026-12-04): server vraca SQL gresku 'Invalid object name ...Race_5.ElectoralUnit' - snimak MUNIP1_2026_2_11 vise ne postoji; i u konacnom snimku MUNI_2024_9_19 race5 daje isti 500, a race9 radi (15991 B, ok u manifestu)
- `common` · `wave4_elections_bih` · https://www.izbori.ba/api_2018/race9_electoralunit/WebResult_2024MUNIP1_2026_2_11_13_38_50/1 — izbori.ba (2026-12-04): stari snimak MUNIP1_2026_2_11 ne postoji (SQL 'Invalid object name'); isti race9 u konacnom snimku MUNI_2024_9_19 uspeo (15991 B)
- `novi_pazar` · `nabavke_sonda_2021plus` · https://jnportal.ujn.gov.rs/open-data — jnportal.ujn.gov.rs (2026-12-05, sonda 82 krug 45): /open-data vraca HTTP 404 - nema open-data sekcije; nalaz sonde, vidi docs/11
- `novi_pazar` · `nabavke_sonda_2021plus` · https://jnportal.ujn.gov.rs/api/ — jnportal.ujn.gov.rs (2026-12-05, sonda 82 krug 45): /api/ vraca HTTP 401 - nema otvorenog API-ja; ovo je nalaz sonde (nabavke 2021+ nisu otvoreno objavljene), ne greska preuzimanja
- `novi_pazar` · `nabavke_sonda_2021plus` · https://jnportal.ujn.gov.rs/OpenD/ — jnportal.ujn.gov.rs (2026-12-05, sonda 82 krug 45): /OpenD/ vraca HTTP 404; naslovna / je 200, ali nema otvorenih podataka - nalaz sonde, vidi docs/11
- `sarajevo` · `op2_probe` · https://tin.ks.gov.ba/View1View/57?showdetail= — tin.ks.gov.ba (2026-12-11, OP2 krug 1 sesija c1797014879543rr2m): host nedostupan sa ovog tela (WinError 10060 connection timeout, vise pokusaja 20-60 s); CDX upit web.archive.org bez snimka za ceo host; sadrzaj Registra taksi i naknada KS zamenjen aktio.ba punim tekstom akata iz Sl. novina KS (npr. act/113374)
- `sarajevo` · `op2_probe` · https://tin.ks.gov.ba/View1View/58?showdetail= — tin.ks.gov.ba (2026-12-11, OP2 krug 1): isti host kao View1View/57 - nedostupan (10060), bez wayback snimka; zamena aktio.ba
- `sarajevo` · `op2_probe` · https://tin.ks.gov.ba/View1View/76?export=print — tin.ks.gov.ba (2026-12-11, OP2 krug 1): isti host - nedostupan (10060), bez wayback snimka; zamena aktio.ba
- `sarajevo` · `op2_probe` · https://tin.ks.gov.ba/View1List?start=146 — tin.ks.gov.ba (2026-12-11, OP2 krug 1): isti host - nedostupan (10060), bez wayback snimka; zamena aktio.ba
- `sarajevo` · `op2_probe` · https://propisi.ks.gov.ba/sites/propisi.ks.gov.ba/files/zakon_o_gradjevinskom_zemljistu_gg23_0.pdf — propisi.ks.gov.ba (2026-12-11, OP2 krug 1): fajl vraca HTTP 404 pod tim imenom i nema wayback snimka; sadrzaj Zakona o gradjevinskom zemljistu KS dolazi iz aktio.ba (pun tekst akata iz Sl. novina KS) i propisi.ks.gov.ba content strana
- `sarajevo` · `op2_probe` · https://www.zik.ks.gov.ba/propisi?page=19 — zik.ks.gov.ba (2026-12-11, OP2 krug 1): SSL CERTIFICATE_VERIFY_FAILED sa ovog tela, bez wayback snimka; zamena aktio.ba (sadrzaj brojeva Sl. novina KS)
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

## Tokovi bez sačuvanog fajla (62)

Zabeleženi samo veličina i SHA-256 (strim, bez `local_path`). Ponovljivost: provereno 2026-12-04 (`59_apr_stream_sha_check.py`): oba strima danas daju DRUGAČIJI SHA (companies 57 715 910 → 57 911 375 B; financial-statements 56 946 109 → 56 962 427 B) jer APR osvežava snimak. Trajan zapis su izvedeni fajlovi u `raw/` (`apr_*_companies.jsonl`, `apr_*_hinterland*.jsonl`, presek 2026-10-31), ne sirovi strim.

- `companies_raw_stream` · https://openapi.apr.gov.rs/api/opendata/companies · 57715910 B · sha256 `9e22b54254f442e0…`
- `companies_fi_raw_stream` · https://openapi.apr.gov.rs/api/opendata/companies/financial-statements · 56946109 B · sha256 `fa0933ca595715da…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?organization=5c8124e3cbe3c8656e50603d&page_size=100&page=1 · 379214 B · sha256 `4c57df3a12a6297a…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/58ac73dbcbe3c810aa69cd4d · 15574 B · sha256 `beafd8b92fe643a8…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?organization=58590bf3cbe3c816ac018e69&page_size=100&page=1 · 28084 B · sha256 `eb15d87024c8d7a4…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=%D1%98%D0%B0%D0%B2%D0%BD%D0%B8%D1%85%20%D0%BD%D0%B0%D0%B1%D0%B0%D0%B2%D0%BA%D0%B8 · 27095 B · sha256 `b3b8f3125128916c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=%D0%BD%D0%B0%D0%B1%D0%B0%D0%B2%D0%BA%D0%B8 · 27095 B · sha256 `b3b8f3125128916c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javnih%20nabavki · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=nabavke · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=ugovori%20o%20javnim%20nabavkama · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%202021 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%202022 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%202023 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%202024 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%202025 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%202026 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=plan%20javnih%20nabavki%202026 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=%D0%BF%D0%BB%D0%B0%D0%BD%20%D0%BD%D0%B0%D0%B1%D0%B0%D0%B2%D0%BA%D0%B8%202026 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=%D1%83%D0%B3%D0%BE%D0%B2%D0%BE%D1%80%D0%B8%20%D0%BE%20%D1%98%D0%B0%D0%B2%D0%BD%D0%B8%D0%BC%20%D0%BD%D0%B0%D0%B1%D0%B0%D0%B2%D0%BA%D0%B0%D0%BC%D0%B0 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%20Novi%20Pazar · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=%D0%9D%D0%BE%D0%B2%D0%B8%20%D0%9F%D0%B0%D0%B7%D0%B0%D1%80%20%D0%BD%D0%B0%D0%B1%D0%B0%D0%B2%D0%BA%D0%B5 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://jnportal.ujn.gov.rs/ · 126255 B · sha256 `557dc53523708e70…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?organization=5c8124e3cbe3c8656e50603d&page_size=100&page=1 · 379214 B · sha256 `4c57df3a12a6297a…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/58ac73dbcbe3c810aa69cd4d · 15574 B · sha256 `beafd8b92fe643a8…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?organization=58590bf3cbe3c816ac018e69&page_size=100&page=1 · 28084 B · sha256 `eb15d87024c8d7a4…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=%D1%98%D0%B0%D0%B2%D0%BD%D0%B8%D1%85%20%D0%BD%D0%B0%D0%B1%D0%B0%D0%B2%D0%BA%D0%B8 · 27095 B · sha256 `b3b8f3125128916c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=%D0%BD%D0%B0%D0%B1%D0%B0%D0%B2%D0%BA%D0%B8 · 27095 B · sha256 `b3b8f3125128916c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javnih%20nabavki · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=nabavke · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=ugovori%20o%20javnim%20nabavkama · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%202021 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%202022 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%202023 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%202024 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%202025 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%202026 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=plan%20javnih%20nabavki%202026 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=%D0%BF%D0%BB%D0%B0%D0%BD%20%D0%BD%D0%B0%D0%B1%D0%B0%D0%B2%D0%BA%D0%B8%202026 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=%D1%83%D0%B3%D0%BE%D0%B2%D0%BE%D1%80%D0%B8%20%D0%BE%20%D1%98%D0%B0%D0%B2%D0%BD%D0%B8%D0%BC%20%D0%BD%D0%B0%D0%B1%D0%B0%D0%B2%D0%BA%D0%B0%D0%BC%D0%B0 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%20Novi%20Pazar · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=%D0%9D%D0%BE%D0%B2%D0%B8%20%D0%9F%D0%B0%D0%B7%D0%B0%D1%80%20%D0%BD%D0%B0%D0%B1%D0%B0%D0%B2%D0%BA%D0%B5 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://jnportal.ujn.gov.rs/ · 126255 B · sha256 `23ade796def35a5c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?organization=5c8124e3cbe3c8656e50603d&page_size=100&page=1 · 379214 B · sha256 `4c57df3a12a6297a…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/58ac73dbcbe3c810aa69cd4d · 15574 B · sha256 `beafd8b92fe643a8…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?organization=58590bf3cbe3c816ac018e69&page_size=100&page=1 · 28084 B · sha256 `eb15d87024c8d7a4…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=%D1%98%D0%B0%D0%B2%D0%BD%D0%B8%D1%85%20%D0%BD%D0%B0%D0%B1%D0%B0%D0%B2%D0%BA%D0%B8 · 27095 B · sha256 `b3b8f3125128916c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=%D0%BD%D0%B0%D0%B1%D0%B0%D0%B2%D0%BA%D0%B8 · 27095 B · sha256 `b3b8f3125128916c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javnih%20nabavki · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=nabavke · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=ugovori%20o%20javnim%20nabavkama · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%202021 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%202022 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%202023 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%202024 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%202025 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%202026 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=plan%20javnih%20nabavki%202026 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=%D0%BF%D0%BB%D0%B0%D0%BD%20%D0%BD%D0%B0%D0%B1%D0%B0%D0%B2%D0%BA%D0%B8%202026 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=%D1%83%D0%B3%D0%BE%D0%B2%D0%BE%D1%80%D0%B8%20%D0%BE%20%D1%98%D0%B0%D0%B2%D0%BD%D0%B8%D0%BC%20%D0%BD%D0%B0%D0%B1%D0%B0%D0%B2%D0%BA%D0%B0%D0%BC%D0%B0 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=javne%20nabavke%20Novi%20Pazar · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://data.gov.rs/api/1/datasets/?page_size=30&q=%D0%9D%D0%BE%D0%B2%D0%B8%20%D0%9F%D0%B0%D0%B7%D0%B0%D1%80%20%D0%BD%D0%B0%D0%B1%D0%B0%D0%B2%D0%BA%D0%B5 · 94 B · sha256 `445e552ad81b4a9c…`
- `nabavke_sonda_2021plus` · https://jnportal.ujn.gov.rs/ · 126255 B · sha256 `2e70ccd272567c86…`

## Problemi uspešnih redova

- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/curated/analysis/ghsl_gustina_gradijenti.json", "manifest": 11947, "disk": 11533}
- {"vrsta": "velicina_razlicita", "local_path": "urban_lab_db/curated/analysis/kriterijum_gotovog.json", "manifest": 1091, "disk": 1047}
