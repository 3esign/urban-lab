# Literatura K47 — verifikacija stavki „samo u pretrazi“ u fajlu 01 (ekonomija grada)

Datum: 2026-12-05 · Sveži krug 21 (profil GRADNJA, cilj: istrazuj teoriju literaturu knjige) · Model: mistral-large-4

## Šta je urađeno

Fajl `literatura/01-ekonomija-grada.md` (temelj Urban Lab — ekonomija grada, nedelje 4 i 10) imao je 13 stavki
sa oznakom **[V]** „samo u pretrazi“. Sve su proverene preko nezavisnih javnih API-ja, bez otvaranja
blokirajućih stranica izdavača:

- novi alati u sesiji: `alati/samo-u-pretrazi-k47.cjs` (Crossref + OpenAlex + Google Books + doi.org) i
  `alati/samo-u-pretrazi-k47b.cjs` (dodati Open Library search, OpenAlex title.search, ISBN lookup);
- sirovi HTTP odgovori i presek: `inventar-sirovo/k47/` (`k47-samo-u-pretrazi.json`, `k47b-samo-u-pretrazi.json`,
  `k47-samo-u-pretrazi.md`, pojedinačni `<ID>-<api>*.json`);
- nova oznaka **[VA]** u legendi fajla 01 = postojanje potvrđeno preko nezavisnog API-ja 05.12.2026 (K47).

## Rezultat

**12/13 potvrđeno ([VA]):** A1 O'Sullivan *Urban economics* 9. izd. (Open Library ISBN 9780078021787 →
OL38263158M, McGraw-Hill; OpenAlex W139928268), A7 Glaeser *Triumph of the City* 2011 (OL, ISBN 9780143120549;
OpenAlex W1527166640), B1 Huff 1964 (Crossref DOI 10.1177/002224296402800307, J. Marketing 28(3) 34–38 —
sveska 3 potvrđena), C1 Grant 2002 (**novi DOI** 10.1080/01944360208977192, JAPA 68(1) 71–84), C3 Ferm & Jones
(DOI 10.1177/0042098016668778, Urban Studies 54(14) 3380–3398), C6 Jocić 2020 (DOI 10.3390/urbansci4030035),
E2 Hirt & Stanilov 2009 (OpenAlex W87776884), E3 Sýkora & Bouzarovski (DOI 10.1177/0042098010397402),
E4 Zeković i dr. (DOI 10.1016/j.habitatint.2015.03.010, Habitat International 48, 65–78), E8 Pobrić & Robinson
(DOI 10.1016/j.cities.2019.03.001, Cities 89, 281–295), E10 UNECE *Self-made cities* (OpenAlex W3113018679 +
UN 2013 DOI 10.18356/b38f6f47-en), F1 OECD/Lincoln *Global compendium of LVC* (DOI 10.1787/4f9559ee-en,
OECD Publishing 2022). Svi DOI-jevi rezolvuju (doi.org→200) gde postoje.

**D7 (EBRD/superwien/Osnap/Colliers, Sarajevo Brownfield):** postojanje potvrđeno preko 5 nezavisnih izvora
(superwien.com, osnap.at, colliers.com, centar.ba, ResearchGate 374062330); sadržaj PDF-a (>10 MB) još nije
pročitan — podaci iz dokumenta ostaju [V].

## Doslednost

Lanac regenerisan: `registar.cjs` (481 zapis, bez promene broja), `mapa.cjs`, `pojmovnik.cjs` (177 pojmova,
0 grešaka), kapija `alati/kriterijum.cjs .` → **PADA 0**. README literatura ažuriran (tabela fajlova,
otvorene stavke, nova sekcija K47). Preostale „samo u pretrazi“ stavke: 02 (4), 03 (3), 04 (3).

## Granica provere

Provereno je postojanje i bibliografski identitet (DOI/ISBN, časopis, godina, strane); tekstovi knjiga
A1/A7 i PDF-ovi izvestaja nisu otvarani (bot-blokada/veličina) — za citiranje u nastavnom tekstu i dalje
vredi pravilo „proveriti na izvoru pre citiranja“. Google Books i Semantic Scholar bez API ključa vraćaju
429; za knjige korišćeni Open Library i OpenAlex kao nezavisni izvori.
