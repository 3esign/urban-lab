# 11 — Nabavke Novog Pazara za 2021+: sonda izvora i zatvaranje stavke (krug 45, 2026-12-05)

Pitanje koje je ostalo otvoreno posle kruga 28: imamo UJN **oglase** javnih nabavki
Novog Pazara za **2018–2020** (854 oglasa, data.gov.rs skup `58ac73dbcbe3c810aa69cd4d`,
licenca **sodl**, skripte `61`/`62`) — bez ugovorenih vrednosti, jer oglas ≠ ugovor.
Da li za **2021+** postoji ijedan otvoreni skup? Sonda: skripta
`scripts/82_novi_pazar_nabavke_2021plus_sonda.py`, izlaz
`curated/analysis/novi_pazar_nabavke_2021plus_sonda.json/.md` (API pozivi zabeleženi u
`manifest.jsonl` kao tokovi bez fajla).

## Nalaz sonde (2026-12-05)

| Provera | Rezultat |
|---|---|
| Svi skupovi organizacije **Grad Novi Pazar** na data.gov.rs (api/1, `organization=5c8124e3…`) | **67 skupova**, nijedan sa ključnim rečima nabavke/ugovori/tender (lat + cir) |
| UJN skup „Подаци из Огласа јавних набавки са Портала јавних набавки" (`58ac73dbcbe3c810aa69cd4d`, sodl) | **9 resursa, godine 2013–2020** (zip 2013–2017, csv 2018, xlsx 2019–2020 + ogledalo `OpenData_2020.xlsx` na portal.ujn.gov.rs) — **nema 2021+** |
| Svi skupovi organizacije **Kancalarija za javne nabavke** (`58590bf3…`) | **2 skupa**: oglasi javnih nabavki (gore) + „Шифарници" (šifarnici) |
| Globalna pretraga data.gov.rs api/1, 16 upita (javne nabavke 2021–2026, plan nabavki 2026, уговори…, lat + cir) | samo **4 pogotka**, i to UJN oglasi skup + SDG indikator 12.7.1 — **nijedan skup za 2021+** |
| `jnportal.ujn.gov.rs` | `/` = 200; `/api/` = **401**, `/open-data` = **404**, `/OpenD/` = **404** — nema otvorenog API-ja ni open-data sekcije |

## Zaključak

**Nabavke Novog Pazara za 2021+ nisu dostupne kao otvoreni podaci (sodl) na data.gov.rs**,
a Portal javnih nabavki nema otvoren API. Stavka „Novi Pazar bez nabavki" iz početnog
spiska zatvara se na nivou dostupnih otvorenih podataka:

- otvoreno (sodl): **854 oglasa 2018–2020** (`novi_pazar_oglasi_nabavki_2018_2020.json`),
  bez ugovorenih vrednosti (oglas nema te kolone);
- budžeti 2019–2024 jesu otvoreni (sodl, skripta `53`), budžet 2026 PDF sa sajta grada
  nije na portalu i nema licencu (vidi `07_PRAVA_IZVORA.md`);
- **2021+ nabavke: nije objavljeno otvoreno** — jedini put je zahtev za pristup
  informacijama od javnog značaja (ZOSPI), što je van okvira baze.

Ako se kasnije pojavi skup za 2021+ (npr. KJN proširi skup ili portal otvori API),
skripta `82` se pokreće ponovo i sama će ga prepoznati; do tada je nalaz deterministički
zabeležen sa datumom i API pozivima u manifestu.
