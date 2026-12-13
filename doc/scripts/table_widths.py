#!/usr/bin/env python3
"""Ustawia szerokości kolumn tabel potokowych w plikach .qmd.

Pandoc liczy względne szerokości kolumn z liczby myślników w wierszu
separatora, gdy wiersz tabeli jest dłuższy niż 72 znaki. Równe separatory
dają równe kolumny i ściśnięte komórki z długim tekstem. Skrypt nadaje
każdej kolumnie liczbę myślników proporcjonalną do długości treści
(75. percentyl, w granicach 8–45; kolumny krótkie dostają zapas). Użycie: python3 table_widths.py plik.qmd [...]
"""
import re
import sys

SEP = re.compile(r"^\|(\s*:?-{3,}:?\s*\|)+\s*$")


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def plen(c):
    c = re.sub(r"\[\^[^\]]+\]", "", c)       # przypisy
    c = re.sub(r"\[@[^\]]+\]", "x" * 12, c)  # cytowania
    return len(c)


def fix(text):
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        if SEP.match(lines[i]) and i > 0 and lines[i - 1].lstrip().startswith("|"):
            start = i - 1
            end = i + 1
            while end < len(lines) and lines[end].lstrip().startswith("|"):
                end += 1
            rows = [cells(lines[start])] + [cells(l) for l in lines[i + 1:end]]
            n = len(rows[0])
            widths = []
            for k in range(n):
                lens = sorted(plen(r[k]) if k < len(r) else 0 for r in rows)
                q = lens[int(0.75 * (len(lens) - 1))]
                head_word = max((len(w) for w in rows[0][k].split()), default=0) if k < len(rows[0]) else 0
                body_max = max(lens) if lens else 0
                long_word = max((len(w) for r in rows[1:] if k < len(r) for w in r[k].split()), default=0)
                if body_max <= 10:  # kolumny krótkie: identyfikatory, oceny, priorytety
                    w = max(12, body_max + 8, head_word + 4)
                else:
                    w = max(12, head_word + 4, min(45, q))
                widths.append(max(w, min(20, long_word + 3)))
            lines[i] = "|" + "|".join("-" * w for w in widths) + "|"
            i = end
        else:
            i += 1
    return "\n".join(lines)


for path in sys.argv[1:]:
    with open(path, encoding="utf-8") as f:
        t = f.read()
    nt = fix(t)
    if nt != t:
        with open(path, "w", encoding="utf-8") as f:
            f.write(nt)
        print("szerokości:", path)
