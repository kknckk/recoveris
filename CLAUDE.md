# Nota dla agentów pracujących w tym repozytorium

Raport TDD Recoveris AG dla Invento F2. Struktura: `README.md`. Zadania: `analysis/REJESTR_ZADAN.md`
— jedyne wiarygodne miejsce stanu zadań. Język pracy i dokumentów: polski. Commity po polsku
w trybie `typ(zakres): opis`.

## Rozstrzygnięcia redakcyjne

- Styl: zdania suche, krótkie, bez retoryki i dramatyzowania. Bez numeracji nagłówków
  (`number-sections: false`), bez ramek typu callout.
- Rejestr biznesowo-logiczny: nagłówki nazywają przedmiot.
- Poziomy dowodu: P (potwierdzone niezależnie), D (deklaracja spółki), S (sprzeczne), N (niezweryfikowane).
  Komórka „Poziom” zawiera tylko literę; komentarz idzie do kolumny „Ustalenie”.
- O osobach piszemy neutralnie: „nie znaleziono potwierdzenia”, „rozbieżność”. Zbieżność nazw
  (np. Arbitrade) nie jest zarzutem.
- Ustalenia prawne są identyfikacją ryzyka technicznego; wymagają oceny prawnika.
- Zero śladów procesu w treści raportu (bez notatek „do uzupełnienia”). Otwarte kwestie trafiają
  do pytań, listy dokumentów albo rejestru zadań.

## Pułapki narzędziowe

- Etykiety przypisów (`[^x1]`) muszą być unikalne w całej książce — DOCX łączy rozdziały.
  Pandoc ostrzega „Duplicate note reference”.
- Szerokości kolumn tabel liczy `doc/scripts/table_widths.py` z liczby myślników w separatorze.
  Uruchomić po każdej zmianie tabel.
- `doc/scripts/postprocess_docx.py` pochodzi z repo q3 (spis treści bez pól Worda, pl-PL,
  justowanie); tu dodano wyrównanie do lewej dla komórek tabel, przypisów i bibliografii.
- Kontrola przed oddaniem: `./build.sh` kończy się bez ostrzeżeń, bez `?@` w HTML,
  `validate_docx.py` zwraca OK dla obu plików.
