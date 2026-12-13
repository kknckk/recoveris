#!/usr/bin/env bash
# Budowanie raportu TDD Recoveris i osobnej listy pytań.
#   ./build.sh          — raport (DOCX + HTML kontrolny) i lista pytań (DOCX)
#   ./build.sh docx     — tylko DOCX
# Wynik: doc/_output/tdd/Recoveris_TDD.docx, doc/_output/pytania/Recoveris_pytania_2026-12-15.docx
set -euo pipefail
DOC_DIR="$(cd "$(dirname "$0")" && pwd)"
FMT="${1:-all}"
command -v quarto >/dev/null || { echo "Brak Quarto"; exit 1; }

cd "$DOC_DIR/tdd"
quarto render --to docx
if [ "$FMT" = "all" ]; then
  quarto render --to html
  # Kontrola: cytowania bez pozycji w bibliografii dają w HTML „?@”.
  if grep -rl '?@' "$DOC_DIR/_output/tdd" --include=*.html >/dev/null 2>&1; then
    echo "BŁĄD: nierozwiązane cytowania (?@) w HTML:"; grep -rho '?@[A-Za-z0-9_:-]*' "$DOC_DIR/_output/tdd" --include=*.html | sort -u; exit 1
  fi
fi
python3 "$DOC_DIR/scripts/postprocess_docx.py" "$DOC_DIR/_output/tdd/Recoveris_TDD.docx" --no-header

mkdir -p "$DOC_DIR/_output/pytania"
cd "$DOC_DIR/pytania"
quarto render Recoveris_pytania_2026-12-15.qmd --to docx --output-dir "$DOC_DIR/_output/pytania"
python3 "$DOC_DIR/scripts/postprocess_docx.py" "$DOC_DIR/_output/pytania/Recoveris_pytania_2026-12-15.docx" --no-header

python3 "$DOC_DIR/scripts/validate_docx.py" "$DOC_DIR/_output/tdd/Recoveris_TDD.docx"
python3 "$DOC_DIR/scripts/validate_docx.py" "$DOC_DIR/_output/pytania/Recoveris_pytania_2026-12-15.docx"
mkdir -p "$DOC_DIR/release"
cp "$DOC_DIR/_output/tdd/Recoveris_TDD.docx" "$DOC_DIR/_output/pytania/Recoveris_pytania_2026-12-15.docx" "$DOC_DIR/release/"
echo "Gotowe: $DOC_DIR/_output/ (kopie w $DOC_DIR/release/)"
