# Konsolidacija budžeta Kantona Sarajevo (KS + Grad Sarajevo + 9 općina, 2026) — potpuni LVC

Skripta: `scripts/95_sarajevo_9_opcina_budzeti_lvc.py`. Spaja svih **11 zvaničnih usvojenih budžeta za 2026. godinu** na teritoriji Kantona Sarajevo: Kanton Sarajevo, Grad Sarajevo i svih 9 općina (Centar, Stari Grad, Novo Sarajevo, Novi Grad, Ilidža, Vogošća, Hadžići, Ilijaš, Trnovo). Svi izvorni fajlovi su u `raw/sarajevo/` sa SHA-256 otiscima u `manifest.jsonl`.

## Ključni rezultat konsolidacije

- **Raniji parcijalni obuhvat (samo budžet KS):** `10,37 mln KM` (**5,30 mln €**, **0,52%** budžeta KS, **12,6 €/stan**).
- **Pun konsolidovani LVC paket (KS + Grad + 9 općina, tekući prihodi 2026):** **107.67 mln KM** (**55.05 mln €**) — **10.4× više** od samog kantonalnog poreza!
- **Udeo u neto konsolidovanom budžetu KS** (`2374.43 mln KM` = `1214.03 mln €`, posle odbitka `58.63 mln KM` intra-kantonalnih transfera): **4.53%** (bruto zbir `2433.06 mln KM`: **4.43%**). Na nivou samih **9 općina**, LVC čini čak **21.59%** zbirnih općinskih budžeta (`88.17` od `408.32 mln KM`)!
- **LVC prihod po stanovniku (421.531 stan.):** **130.6 €/stan** (rekurentni stalni porez `23.0 €/stan`; sa naknadama za javne površine `72246x` ukupno `57.96 mln €` = `137.5 €/stan`).

## Pregled svih 11 budžeta Kantona Sarajevo (2026, u hiljadama KM)

| Nivo / Općina | Stan. (2024) | Budžet 2026 (k KM) | Intra-KS transf. (k KM) | Stalni `71411` | Promet+naslj. `71412/13` | Kom. takse `72232` | Renta `722435` | Uređenje `722433` | Dodjela `722431/34/37` | **LVC ukupno (k KM)** | **LVC % budž.** | **LVC €/stan** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Kanton Sarajevo (kantonalni nivo) | 421,531 | 1,998,591.1 | 0.0 | 10,370.8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | **10,370.8** | **0.52%** | **12.6** |
| Grad Sarajevo (gradska uprava, 4 gradske općine) | 271,484 | 26,154.7 | 1,560.0 | 0.0 | 9,100.0 | 30.0 | 0.0 | 0.0 | 0.0 | **9,130.0** | **34.91%** | **17.2** |
| Općina Centar Sarajevo | 51,919 | 87,780.0 | 6,033.9 | 2,200.0 | 7,000.0 | 500.0 | 3,500.0 | 1,100.0 | 300.0 | **14,600.0** | **16.63%** | **143.8** |
| Općina Stari Grad Sarajevo | 33,534 | 37,583.0 | 5,477.1 | 510.0 | 2,400.0 | 400.0 | 350.0 | 0.0 | 250.0 | **3,910.0** | **10.40%** | **59.6** |
| Općina Novo Sarajevo | 62,463 | 70,200.0 | 10,866.0 | 1,010.0 | 4,950.0 | 465.0 | 2,500.0 | 1.0 | 100.0 | **9,026.0** | **12.86%** | **73.9** |
| Općina Novi Grad Sarajevo | 123,568 | 67,280.0 | 3,600.0 | 2,400.0 | 8,400.0 | 1,550.0 | 9,350.0 | 10.0 | 5,030.0 | **26,740.0** | **39.74%** | **110.6** |
| Općina Ilidža | 72,818 | 60,000.0 | 18,717.2 | 1,300.0 | 8,316.6 | 431.0 | 6,000.0 | 2.0 | 427.5 | **16,477.1** | **27.46%** | **115.7** |
| Općina Vogošća | 29,807 | 24,470.0 | 4,024.3 | 257.0 | 2,000.0 | 7.0 | 1,120.3 | 1,900.0 | 2.0 | **5,286.3** | **21.60%** | **90.7** |
| Općina Hadžići | 24,526 | 18,100.0 | 2,380.0 | 245.0 | 2,005.0 | 290.0 | 0.0 | 1,200.0 | 0.0 | **3,740.0** | **20.66%** | **78.0** |
| Općina Ilijaš | 21,124 | 32,070.9 | 5,440.9 | 316.0 | 2,700.0 | 60.0 | 870.0 | 1,535.0 | 20.0 | **5,501.0** | **17.15%** | **133.2** |
| Općina Trnovo | 1,772 | 10,832.9 | 530.0 | 361.0 | 735.0 | 0.0 | 331.0 | 1,464.0 | 0.0 | **2,891.0** | **26.69%** | **834.2** |
| **KONSOLIDOVANO KS (neto, 11 budžeta)** | **421,531** | **2,374,433.1** | *(-58,629.5)* | **18,969.9** | **47,606.6** | **3,733.0** | **24,021.3** | **7,212.0** | **6,129.5** | **107,672.3** | **4.53%** | **130.6** |

## Struktura konsolidovanog LVC paketa (tekući prihodi 2026)

1. **Porez na promet nepokretnosti + nasljeđe/darovi (`71412x+71413x`):** **47.61 mln KM** (**24.34 mln €**, **44.2%** LVC) — od toga **9,10 mln KM** direktno pripada **Gradu Sarajevu** (zakonski udio u 4 gradske općine), **8,40M** Novi Grad, **7,97M+0,35M** Ilidža, **7,00M** Centar, **4,95M** Novo Sarajevo.
2. **Građevinska renta (`722435`, tekuća):** **24.02 mln KM** (**12.28 mln €**, **22.3%** LVC) — prednjače **Novi Grad (9,35M)**, **Ilidža (6,00M)**, **Centar (3,50M)** i **Novo Sarajevo (2,50M)**. *(Dodatno postoji `14.33 mln KM` razgraničene/prenesene rente iz ranijih godina — Novo Sarajevo 10,30M, Centar 3,83M, Vogošća 0,20M — koja je isključena iz tekućeg 2026. LVC-a.)*
3. **Stalni porez na imovinu (`714111+714112` / `714110`):** **18.97 mln KM** (**9.70 mln €**, **17.6%** LVC) — `10,37M KM` Kanton Sarajevo + `8,60M KM` općine. *(Granica preciznosti: 4 općine — Centar, Novi Grad, Stari Grad, Ilijaš — zbirno prikazuju `714110` = `5.43 mln KM` bez izdvajanja motornih vozila `714113`; primenom kantonalnog udela `714113` od `35.1%`, procenjeni čist nekretninski stalni porez iznosi `17.06 mln KM` = `8.72 mln €`, a širi LVC `54.08 mln €`.)*
4. **Naknada za uređenje građevinskog zemljišta (`722433`):** **7.21 mln KM** (**3.69 mln €**, **6.7%** LVC) — Vogošća 1,90M, Ilijaš 1,54M, Trnovo 1,46M, Hadžići 1,20M, Centar 1,10M.
5. **Dodjela i naknade za građevinsko zemljište (`722431/34/37`):** **6.13 mln KM** (**3.13 mln €**) — prednjači Novi Grad (5,03M KM).
6. **Općinske komunalne takse (`72232x`):** **3.73 mln KM** (**1.91 mln €**) — Vogošća i Trnovo u 2026. imaju 0 KM za firmarine (`722322`).

## Dopunski prostorno-imovinski prihodi (van osnovnog LVC paketa)

- **Naknade za zauzimanje javnih površina i reklame (`72246x`, tekuće):** **5.69 mln KM** (**2.91 mln €**) — Centar 2,40M, Stari Grad 1,40M, Novo Sarajevo 0,82M, Novi Grad 0,50M.
- **Zakup općinskih poslovnih prostora, garaža i zemljišta (`72264x/72112x`, tekuće):** **20.57 mln KM** (**10.52 mln €**) — dominiraju **Stari Grad (9,82M KM = 26,1% budžeta!)** i **Centar (6,80M KM)**; direktan pandan zakupu imovine Grada Zagreba (`6422`, 24,1 mln €).
- **Kapitalni primici od prodaje zemljišta (`811111`, tekuće):** **4.91 mln KM** (**2.51 mln €**) — Novo Sarajevo 2,15M, Centar 1,30M, Hadžići 0,82M, Ilijaš 0,64M.

## Urbanističko-ekonomski nalazi unutar Kantona Sarajevo

1. **Institucionalna iluzija je rešena:** posmatranje samo budžeta KS skrivalo je **90.4%** sarajevskog LVC-a (`97.30M KM` u Gradu i 9 općina naspram `10.37M KM` u KS). Sa konsolidacijom Sarajevo prelazi sa `0.52%` na **4.53% neto konsolidovanog budžeta** (**130.6 €/stan**) — nadmašuje i Beograd (`116,3 €/stan`) i Travnik (`108,2 €/stan`), dok i dalje zaostaje za Zagrebom (`279,6 €/stan`).
2. **Unutrašnja asimetrija 9 općina (planinski vs. urbani LVC):** **Općina Trnovo** (Bjelašnica / Babin Do, 1,772 stan.) ubire **834.2 €/stan** i **26.69%** budžeta iz LVC-a (identičan mehanizam kao Travnik / Vlašić!). Među urbanim općinama **Novi Grad** (26.74M KM = **39.74%** budžeta!) i **Ilidža** (16.48M KM = **27.46%** budžeta) finansiraju rast iz ekspanzivne novogradnje (renta + dodjela + promet), dok jezgro (**Stari Grad**, samo 0.35M rente) umesto jednokratne rente živi od trajnog zakupa gradskog fonda poslovnih prostora (**9.81M KM**).
3. **Hibridni FBiH model:** nasuprot Srbiji (dominantno godišnji ad-valorem porez na imovinu), Sarajevo prikuplja samo **17.6%** LVC-a preko godišnjeg stalnog poreza (`71411x`), dok **78.9%** dolazi iz transakcija i novogradnje (promet nepokretnosti `44.2%` + renta/uređenje/dodjela `34.7%`) — fiskalno izuzetno pro-cikličan model.
