# recoveris — techniczne due diligence Recoveris AG

Repozytorium raportu TDD dla Invento F2 (pożyczka konwertowalna 600 tys. CHF w Recoveris AG, Zug)
wraz ze źródłami, przeliczeniami i listą zadań.

## Struktura

```
recoveris/
├── doc/                     ← PRODUKT: raport TDD w Quarto
│   ├── tdd/                 raport (index.qmd + chapters/*.qmd)
│   ├── pytania/             osobny DOCX z pytaniami na spotkanie (dołącza dodatek z raportu)
│   ├── assets/              references.bib, styl CSL
│   ├── scripts/             obróbka DOCX (z q3), szerokości kolumn tabel
│   ├── release/             zatwierdzone pliki DOCX do użycia
│   ├── _output/             wyniki budowania (poza gitem)
│   └── build.sh             budowanie
├── analysis/
│   ├── REJESTR_ZADAN.md     BIEŻĄCA lista zadań
│   ├── model_check.py       przeliczenie liczb z biznesplanu i decku
│   └── model_check_wynik.md wynik przeliczenia
├── sources/spolka/          oryginały materiałów spółki (nie edytować)
└── sources/dd_2026-07/      dokumenty z poprzedniej rundy, 07.2026 (nie edytować; raport Aperture poufny)
```

## Budowanie

```bash
cd doc/
./build.sh        # raport DOCX + HTML kontrolny + lista pytań DOCX, z kontrolą cytowań i pakietu DOCX
```

Wymagania: Quarto ≥ 1.6, Python 3 (biblioteka standardowa). Po zmianie tabel uruchomić
`python3 scripts/table_widths.py tdd/index.qmd tdd/chapters/*.qmd`, żeby przeliczyć szerokości kolumn.

## Zasady

- Twierdzenie spółki bez niezależnego źródła jest deklaracją (poziom D), nie faktem.
- Każde ustalenie z OSINT ma przypis do pozycji w `doc/assets/references.bib`.
- Oryginały w `sources/` są nienaruszalne.
- Etykiety przypisów muszą być unikalne w całej książce (DOCX łączy rozdziały w jeden plik).
