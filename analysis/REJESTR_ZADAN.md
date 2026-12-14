# Rejestr zadań TDD Recoveris

Jedyne miejsce, w którym stan zadań jest wiarygodny. Stan na 15.12.2026.
Oznaczenia: **J** — źródła jawne (do zrobienia samodzielnie), **S** — wymaga spółki,
**R** — referencje/osoby trzecie, **P** — prawnik, **T** — przegląd techniczny, **DEC** — decyzja Invento.

## Przed spotkaniem (do 15.12.2026)

| ID | Zadanie | Typ | Status |
|---|---|---|---|
| T01 | Wysłać spółce prośbę: udział osoby kierującej inżynierią i osoby od AI; konto testowe; demo na żywo (dodatek „Pytania”, Q005–Q010) | S | otwarte |
| T02 | Wysłać spółce listę dokumentów (dodatek DRL) z prośbą o priorytet 1 na spotkanie lub do 19.12 | S | otwarte |
| T03 | Poprosić o raporty z TDD i prawnego DD z 07.2026 (DRL07, DRL08) przed spotkaniem | S | częściowo: 14.12 otrzymano raport TDD dla Aperture, dokumentację techniczną, diagram i list Sensiba; brak prawnego DD |
| T04 | Przeczytać profile LinkedIn: Zarakowski, Bieda (linkedin.com/in/roman-bieda-525733125), Prinz (linkedin.com/in/pprinz), Góra, Cinosi, Buonora; zapisać daty i role | J | otwarte |
| T05 | Sprawdzić „Arbitrade” w historii M. Zarakowskiego (LinkedIn, CB Insights) — czy chodzi o Arbitrade Ltd. z pozwu SEC 2022 | J | otwarte |
| T06 | Rejestr CFA Institute: P. Prinz | J | otwarte |
| T07 | Rejestr adwokatów (PL: rejestr adwokatów i aplikantów; CH: rejestr kantonalny) — M. Zarakowski | J | otwarte |
| T08 | Zefix: urzędowy wyciąg Recoveris AG i Token Recovery AG (zarząd, akcjonariusze w SHAB, zmiany od 2024) | J | otwarte |
| T09 | Chrome Web Store: odszukać Tracker (v1.11.0) w przeglądarce; zapisać ID, wydawcę, uprawnienia, liczbę użytkowników | J | otwarte |
| T10 | Sprawdzić my.recoveris.io pasywnie: certyfikat TLS, nagłówki bezpieczeństwa, polityka prywatności, informacja o AI (bez testów aktywnych) | J | otwarte |
| T11 | Wydrukować listę pytań (`doc/release/Recoveris_pytania_2026-12-15.docx`, wersja z 15.12 z Q144–Q176), zaznaczyć priorytet A | — | otwarte |

## Na spotkaniu 15.12.2026

| ID | Zadanie | Typ | Status |
|---|---|---|---|
| T12 | Demo według scenariusza Q005–Q010; notować, co pokazano na produkcji, a co na makietach | S | otwarte |
| T13 | Pytania priorytetu A (Q001–Q176); w pierwszej kolejności Q144 (CTO z raportu Aperture), Q156 (Intake Agent), Q160 (definicja dokładności), Q164 (Tracker a licencje) | S | otwarte |
| T14 | Uzyskać zgodę na: dostęp do repozytoriów (Q089), test ewaluacyjny CoTrace (Q070), rozmowy referencyjne (Q128) | S | otwarte |
| T15 | Ustalić osobę kontaktową i terminy dostarczenia dokumentów (Q140–Q143) | S | otwarte |

## Po spotkaniu

| ID | Zadanie | Typ | Status |
|---|---|---|---|
| T16 | Notatka ze spotkania; aktualizacja rejestru ryzyk i rozbieżności w raporcie | — | otwarte |
| T17 | Przegląd umów z dostawcami danych pod kątem AURA, Trackera i trenowania modeli (DRL16–DRL20) | P, T | otwarte |
| T18 | Przegląd cesji IP od wszystkich autorów kodu (DRL44–DRL47) | P | otwarte |
| T19 | Przegląd umów założycieli z Token Recovery, Coinfirm/Lukka, Bitcoin Association, Cybera (DRL48) | P | otwarte |
| T20 | Przegląd raportu SOC 2 Type II, listu pomostowego, pentestu (DRL32–DRL33) | T | otwarte |
| T21 | Przegląd kodu: historia commitów, autorzy, testy, SCA, sekrety, licencje, SAST (rozdz. Inżynieria) | T | otwarte |
| T22 | Przegląd architektury i chmury (rozdz. Architektura) | T | otwarte |
| T23 | Test ewaluacyjny CoTrace na 30–50 zamkniętych sprawach (rozdz. AI) | T | otwarte |
| T24 | Przegląd rozszerzenia Tracker: manifest, uprawnienia, przepływ danych | T | otwarte |
| T25 | Odbudowa modelu finansowego w arkuszu z kosztem jednostkowym sprawy i realną produktywnością (DRL06, DRL18, DRL30) | — | otwarte |
| T26 | Przychody miesięczne vs deck (X19) i stan gotówki (DRL03–DRL04) | S | otwarte |
| T27 | Rozmowa referencyjna: Cybera (zakres, strona umowy z Coinbase, SOW2, rola R. Biedy) | R | otwarte |
| T28 | Rozmowy referencyjne: EY Szwajcaria, Guardia di Finanza, Global Ledger, EMM Legal, 2 kancelarie | R | otwarte |
| T29 | Weryfikacja deklaracji „pierwszy na świecie program z Coinbase” (X12) — jeżeli możliwe, kontakt z Coinbase lub zeroShadow | R | otwarte |
| T36 | Potwierdzić u Sensiba LLP fakt wydania raportu SOC 2 Type 2 dla Recoveris AG i datę opinii (po zgodzie spółki, DRL52); kontakt przez dane z sensiba.com, nie z dokumentów spółki | T | otwarte |
| T37 | Ustalić z Aperture Capital zgodę na korzystanie z raportu TDD i rozmowę z autorem; zapytać, czy Aperture zainwestował i czy prowadził inne badania (DRL56) | R | otwarte |
| T38 | Przegląd Intake Agent: pola zapisywane przez model, zatwierdzanie, dziennik zmian; test wstrzyknięcia poleceń w zrzucie ekranu na środowisku testowym (DRL53) | T | otwarte |
| T39 | Zestawić diagram z 07.2026 ze stanem faktycznym: hosting, serwery GPU, węzły Hetzner, Wasabi, pojedyncze punkty awarii (X26, X27) | T | otwarte |
| T40 | Ocena prawna klienta Telegrama i „CDA Channel” (DRL55) | P | otwarte |
| T41 | Przegląd umów API: Merkle Science, Elliptic, Nominis, Arkham, Global Ledger (DRL57); w Trackerze: Chainalysis i TRM (T17) | P, T | otwarte |
| T42 | Odtworzyć wynik CoTrace z 07.2026 (98% BTC, 86% ETH) na zbiorze spółki i porównać z heurystyką bazową (DRL58, T23) | T | otwarte |
| T30 | Opinia prawna: art. 10 RODO, szwajcarska ustawa o ochronie danych, licencje dochodzeniowe (PL, CH, IT, ES, UK) | P | otwarte |
| T31 | Ocena AI Act dla CoTrace oferowanego organom ścigania (zał. III pkt 6) | P | otwarte |
| T32 | Badanie znaków towarowych: Recoveris, AURA, CoTrace, BIMS (EUIPO, Swissreg) | J | otwarte |
| T33 | Sprawdzić publikacje o Zondacrypto pod kątem roszczeń (DRL43) | P | otwarte |
| T34 | Porównanie CoTrace z TRM Co-Case Agent i agentami Chainalysis na tych samych sprawach (jeżeli spółka ma dostęp) | T | otwarte |
| T35 | Raport końcowy: oceny, CP, ZP, KPI drugiej transzy | — | otwarte |

## Decyzje do podjęcia przez Invento

| ID | Decyzja | Status |
|---|---|---|
| DEC01 | Czy CP1–CP9 wchodzą do umowy CLA jako warunki wypłaty | otwarte |
| DEC02 | KPI drugiej transzy: przyjąć wskaźniki automatyzacji zamiast „wprowadzenia na rynek” | otwarte |
| DEC03 | Prawo obserwatora lub miejsce w zarządzie przy jednoosobowym zarządzie spółki | otwarte |
| DEC04 | Czy wymóg CTO (ZP1) jest warunkiem drugiej transzy | otwarte |
| DEC05 | Czy uzgodnić z Aperture Capital, jako współinwestorem, wymianę wyników badań i wspólne warunki | otwarte |
