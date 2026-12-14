#!/usr/bin/env bash
# 构建《电动力学》第三版：src/main.tex -> pdf/电动力学_v<version>.pdf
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

# --- 页数门（R4 收口窗口）：PLAN-R4 对电动力学的验收窗口 = 174–177 页（基线 175） ---
PAGE_MIN="${PAGE_MIN:-174}"
PAGE_MAX="${PAGE_MAX:-177}"
PAGES="$(pdfinfo main.pdf | awk '/^Pages:/{print $2}')"
if [[ "${PAGES:-0}" -lt "$PAGE_MIN" || "${PAGES:-0}" -gt "$PAGE_MAX" ]]; then
  echo "[build] page gate FAILED: ${PAGES} 页不在窗口 ${PAGE_MIN}–${PAGE_MAX} 页（PAGE_MIN/PAGE_MAX 可覆盖）" >&2
  exit 1
fi
echo "[build] page gate ok: ${PAGE_MIN} ≤ ${PAGES} 页 ≤ ${PAGE_MAX}"

if ! python3 "$ROOT/scripts/check.py"; then
  echo "[build] check.py FAILED — publish artifact not updated" >&2
  exit 1
fi

mkdir -p "$ROOT/pdf" "$ROOT/build"
VERSION="$(sed -n 's/^\\newcommand{\\bookversion}{\([^}]*\)}.*/\1/p' "$ROOT/src/electrodynamics.sty" | head -1)"
OUT="$ROOT/pdf/电动力学_v${VERSION}.pdf"
cp main.pdf "$OUT"
python3 "$ROOT/scripts/stats.py" "$ROOT/src/main.pdf" "$ROOT/build/report.json"
echo "[build] done: $OUT"
