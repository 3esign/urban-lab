# 10 — Predlog licence projekta (čeka Semirovu odluku, krug 44)

Status: **PRELOG** — nijedan LICENSE fajl nije dodat; odluka je Semirova. Ovaj dokument
samo skuplja činjenice iz `07_PRAVA_IZVORA.md` i predlaže šta bi fajl `LICENSE` mogao da kaže.

## Šta projekat sadrži

| Deo | Šta je | Predlog licence |
|---|---|---|
| Kod (skripte `urban_lab_db/scripts/*.py`, `urban_lab_app/server.mjs`, testovi, alati) | naš autorski rad | **MIT** ili **CC0 1.0** (vidi predlog ispod) |
| Sirovi podaci (`urban_lab_db/raw/**`) | tuđi sadržaj preuzet sa izvora | **ostaju pod licencom izvora** — ne menjamo; detaljno u `07_PRAVA_IZVORA.md` (49 zapisa: 38 potvrđeno otvoreno, 11 bez licence) |
| Izvedeni slojevi (`curated/**`) | naši derivati nad izvorima | po licenci izvora: OSM slojevi pod **ODbL** uz atribuciju © OpenStreetMap contributors; World Bank **CC BY 4.0**; OpenAlex **CC0**; data.gov.rs skupovi **SODL / open-license**; CORDIS/Eurostat/TED po sopstvenim uslovima |
| Literatura (`literatura/00–09`, registar, pojmovnik) | citati, rezimei i reference, ne redistribuira tekstove | citiramo izvore; bez redistributcije tuđih tekstova |

## Predlog za kod

- **MIT** — najšira kompatibilnost, zadržava obavezu navođenja autora (Semir Poturak i projektni saradnici); standard za akademski alat.
- **CC0 1.0** — bez ikakvih obaveza, najlakše za ponovnu upotrebu u drugim projektima; gubi formalnu atribuciju.

Preporuka: **MIT za kod** (kod je naš, atribucija je jeftina), a **podaci ostaju po licencama izvora** — to je već dokumentovano u `07_PRAVA_IZVORA.md` i ne može da se "pojednostavi" u jednu licencu jer 11 izvora nema otvorenu licencu (njihovi fajlovi se ne objavljuju dalje bez dozvole).

## Šta bi odluka dodala na disk

1. `LICENSE` (MIT ili CC0 tekst) u korenu `urban-lab`.
2. `NOTICE` ili odeljak u `README.md`: zahvalnost izvorima podataka + spisak licenci po sloju (već postoji u `docs/07_PRAVA_IZVORA.md`).
3. Red u `LOG.md` sa odlukom i datumom.

## Otvorena pitanja za Semira

- MIT ili CC0 za kod?
- Da li objavljujemo ceo `raw/` (veliki fajlovi, tuđi sadržaj) ili samo manifest + upute za ponovno preuzimanje (`73_replay_manifest.py` to već omogućava)?
- Da li izvedene `curated/` tabele idu pod ODbL (zbog OSM izvedenih slojeva) ili ih držimo internačno dok se ne razdvoje OSM derivati?
