# TED/EJN vs NP — struktura javnih nabavki (K58, OP5 iz fajla 10, teza 10)

Datum: 2026-12-05 · Alat: `scripts/86_ted_vs_np_nabavke_struktura.py` · Bez preuzimanja (manifest nepromenjen).

Izvori: `curated/urban_lab_5cities_v4.sqlite:domain_signals_procurement` (BG/ZG TED, SA/TR EJN BiH) i `curated/analysis/novi_pazar_oglasi_nabavki_2018_2020.json` (UJN, data.gov.rs, sodl). CPV: 45=radovi, 01-44+48=dobara, ostalo=usluge.

## Struktura po gradu (broj / vrednost)

| grad | period | ugovora | EUR ukupno | dobara %br/%vr | usluge %br/%vr | radovi %br/%vr | single-bidder | otvoreni % | CR3/HHI |
|---|---|---|---|---|---|---|---|---|---|
| Beograd (SRB, TED) | 2020-01-02 .. 2021-09-21 | 200 | 0.00 | 23.5/— | 49.5/— | 27.0/— | nema podatka | 62.0% | nema (bez vrednosti/pobednika) |
| Zagreb (HRV, TED) | 2023-12-15 .. 2025-01-30 | 300 | 469038758.13 | 51.3/42.8 | 41.7/25.7 | 7.0/31.5 | nema podatka | 88.3% | 35.2% / 0.062 |
| Sarajevo (BIH, EJN+TED) | 2020-01-02 .. 2026-11-19 | 1050 | 15923308.58 | 46.2/47.4 | 45.8/8.6 | 8.0/44.0 | 12.7% | 24.5% | nema (bez vrednosti/pobednika) |
| Travnik (BIH, EJN) | 2026-10-13 .. 2026-11-18 | 300 | 2568119.94 | 47.3/38.0 | 40.7/20.3 | 12.0/41.7 | 8.7% | 12.7% | nema (bez vrednosti/pobednika) |
| Novi Pazar (SRB, UJN oglasi 2018-2020) | 2018-2020 | 854 | nema (oglasi) | 59.0/— | 23.9/— | 17.1/— | nema | dominantna id=7 74.0% | nema |

## Zaključci

- NP (UJN oglasi 2018-2020, 854): dobara 59.0% / usluge 23.9% / radovi 17.1% po broju; dominantna vrsta postupka id=7 (74.0%). Vrednosti nisu u skupu oglasa.
- Zagreb (HRV, TED) (2023-12-15 .. 2025-01-30, 300 ugovora): po broju dobara/usluge/radovi 51.3/41.7/7.0%; po vrednosti 42.8/25.7/31.5%; otvoreni postupci 88.3%; CR3 pobednika po vrednosti 35.2%, HHI 0.062
- Sarajevo (BIH, EJN+TED) (2020-01-02 .. 2026-11-19, 1050 ugovora): po broju dobara/usluge/radovi 46.2/45.8/8.0%; po vrednosti 47.4/8.6/44.0%; otvoreni postupci 24.5%; single-bidder 12.7% (od 850 sa podatkom)
- Travnik (BIH, EJN) (2026-10-13 .. 2026-11-18, 300 ugovora): po broju dobara/usluge/radovi 47.3/40.7/12.0%; po vrednosti 38.0/20.3/41.7%; otvoreni postupci 12.7%; single-bidder 8.7% (od 300 sa podatkom)
- Beograd (SRB, TED) (2020-01-02 .. 2021-09-21, 200 ugovora): po broju dobara/usluge/radovi 23.5/49.5/27.0%; vrednosti nedostaju (0); otvoreni postupci 62.0%
- Ogranicenja: periodi se ne poklapaju (NP oglasi 2018-2020 bez vrednosti; BG TED 2020-2021 bez vrednosti; ZG TED 2023-2025 sa vrednostima; BiH EJN 2020-2026 SA / 2026 TR); CPV konvencija 45=radovi, 01-44+48=dobara, ostalo=usluge; NP ima sopstvenu klasifikaciju iz skupa. Uporedivo po strukturi (udeli kategorija i postupaka), ne po apsolutnim vrednostima.

