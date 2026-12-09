#!/usr/bin/env python3
"""Collect build statistics into build/report.json (single source for README/STATUS)."""
import json, re, subprocess, sys, hashlib, pathlib

def sh(cmd):
    return subprocess.run(cmd, shell=True, text=True, capture_output=True).stdout.strip()

pdf = pathlib.Path(sys.argv[1]).resolve()
out = pathlib.Path(sys.argv[2])
root = pathlib.Path(__file__).resolve().parent.parent
src = root / "src"

text = "\n".join(p.read_text(encoding="utf-8") for p in sorted((src/"chapters").glob("*.tex")))
app = "\n".join(p.read_text(encoding="utf-8") for p in sorted((src/"appendices").glob("*.tex")))
alltex = text + "\n" + app

def count(pat, s=alltex):
    return len(re.findall(pat, s))

pages = int(sh(f'pdfinfo "{pdf}" | awk \'/^Pages:/{{print $2}}\''))
size = pdf.stat().st_size
sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
index_entries = count(r"\\index\{")
labels = count(r"\\label\{")
refs = count(r"\\(?:c|C)ref\{|\\eqref\{|\\pageref\{|\\nameref\{")
examples = count(r"\\begin\{example\}")
theorems = count(r"\\begin\{theorem\}")
definitions = count(r"\\begin\{definition\}")
insights = count(r"\\begin\{insight\}")
warnings = count(r"\\begin\{warning\}")
histories = count(r"\\begin\{history\}")
series = count(r"\\begin\{series\}")
figures = count(r"\\begin\{tikzpicture\}")
tables = count(r"\\begin\{tabular\}|\\begin\{longtable\}")
exercises = count(r"\\item\\s*\\textbf\{\[\d+\]\}|\\begin\{enumerate\}\[label=\{\[\d+\]\}")
chapters = len(re.findall(r"^\\chapter\{", text, re.MULTILINE))
appendices = len(re.findall(r"^\\chapter\{", app, re.MULTILINE))

report = {
    "pdf": (str(pdf.relative_to(root)) if str(pdf).startswith(str(root) + "/") else str(pdf)),
    "pages": pages,
    "bytes": size,
    "sha256": sha,
    "chapters": chapters,
    "appendices": appendices,
    "examples": examples,
    "theorems": theorems,
    "definitions": definitions,
    "insights": insights,
    "warnings": warnings,
    "histories": histories,
    "seriesInterfaces": series,
    "tikzFigures": figures,
    "tables": tables,
    "labels": labels,
    "crossRefs": refs,
    "indexEntries": index_entries,
}
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(report, ensure_ascii=False, indent=2))
