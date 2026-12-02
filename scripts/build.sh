#!/usr/bin/env bash
# 构建《电动力学》第三版：src/main.tex -> pdf/electrodynamics_v<version>.pdf
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PATH="$ROOT/../.tools/texlive/2026/bin/x86_64-linux:$PATH"
export FONTCONFIG_FILE="$ROOT/../.tools/fontconfig/fonts.conf"
cd "$ROOT/src"

echo "[build] pass 1"
latexmk -xelatex -interaction=nonstopmode -halt-on-error -file-line-error main.tex
if [[ -f main.idx ]]; then
  echo "[build] pinyin index"
  python3 "$ROOT/scripts/pinyin_index.py"
  makeindex -q -o main.ind main.pinyin.idx || true
fi
echo "[build] pass 2"
latexmk -xelatex -interaction=nonstopmode -halt-on-error -file-line-error main.tex

mkdir -p "$ROOT/pdf" "$ROOT/build"
VERSION="$(sed -n 's/^\\newcommand{\\bookversion}{\([^}]*\)}.*/\1/p' "$ROOT/src/electrodynamics.sty" | head -1)"
OUT="$ROOT/pdf/electrodynamics_v${VERSION}.pdf"
cp main.pdf "$OUT"
python3 "$ROOT/scripts/stats.py" "$ROOT/src/main.pdf" "$ROOT/build/report.json"
echo "[build] done: $OUT"
