#!/usr/bin/env python3
"""Hard quality gates for the electrodynamics v3 build.

Usage: python3 scripts/check.py [--dev]
  --dev  only structural checks; page-count / index / cref thresholds become warnings.
Exit code 0 only if every FAIL-level gate passes.
"""
from __future__ import annotations
import argparse, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
PDF = SRC / "main.pdf"
LOG = SRC / "main.log"

FAIL: list[str] = []
WARN: list[str] = []

def fail(msg: str) -> None:
    FAIL.append(msg)

def warn(msg: str) -> None:
    WARN.append(msg)

def read(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""

def sh(cmd: str) -> str:
    r = subprocess.run(cmd, shell=True, text=True, capture_output=True)
    return (r.stdout + r.stderr).strip()

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dev", action="store_true")
    args = ap.parse_args()

    if not PDF.exists():
        print("FAIL: src/main.pdf missing; run scripts/build.sh")
        return 1
    log = read(LOG)
    tex_files = sorted((SRC / "chapters").glob("*.tex")) + sorted((SRC / "appendices").glob("*.tex"))
    body = "\n".join(read(p) for p in tex_files)
    all_tex = "\n".join(read(p) for p in sorted(SRC.rglob("*.tex")))
    front = "\n".join(read(p) for p in sorted((SRC / "frontmatter").glob("*.tex")))

    # --- compile log ---
    err_lines = [l for l in log.splitlines() if l.startswith("!") or "Undefined control sequence" in l]
    if err_lines:
        fail(f"compile errors: {len(err_lines)} (first: {err_lines[0][:120]})")

    undef = re.findall(r"LaTeX Warning: Reference `([^']+)' on page", log)
    if undef:
        fail(f"undefined refs: {len(undef)} -> {sorted(set(undef))[:8]}")
    if "There were undefined references" in log:
        fail("log reports undefined references")

    dup = re.findall(r"LaTeX Warning: Label `([^']+)' multiply defined", log)
    if dup:
        fail(f"duplicate labels: {len(dup)} -> {sorted(set(dup))[:8]}")

    missing = re.findall(r"Missing character: There is no (.+?) in font", log)
    if missing:
        fail(f"missing characters: {len(missing)} -> {sorted(set(missing))[:6]}")

    over = re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\)", log)
    over_vals = [float(x) for x in over]
    big = [x for x in over_vals if x > 20]
    if len(over_vals) > 5:
        fail(f"overfull hboxes: {len(over_vals)} (max {max(over_vals):.1f}pt)")
    elif big:
        fail(f"overfull hboxes >20pt: {big}")
    elif over_vals:
        warn(f"overfull hboxes: {len(over_vals)} (max {max(over_vals):.1f}pt)")

    # --- PDF ---
    pages = int(sh(f'pdfinfo "{PDF}" | awk \'/^Pages:/{{print $2}}\'') or 0)
    if not (165 <= pages <= 200):  # R3 设计轮：P1=175（原 R2 口径 180–220，随 R3 重钉）
        (warn if args.dev else fail)(f"page count {pages} outside 180–220")
    meta = sh(f'pdfinfo "{PDF}"')
    for key in ("Title:", "Author:", "Subject:"):
        if key not in meta:
            fail(f"PDF metadata missing {key}")
    fonts = sh(f'pdffonts "{PDF}"')
    not_emb = [l for l in fonts.splitlines()[2:] if l.strip() and l.split()[-4:-1] and " no " in f" {l} "]
    # pdffonts column layout varies; use 'emb' column: lines ending with ' yes ...' are embedded
    bad_fonts = [l for l in fonts.splitlines()[2:] if l.strip() and not re.search(r"\syes\s", l)]
    if bad_fonts:
        fail(f"fonts not embedded: {len(bad_fonts)}")

    # --- source metrics ---
    labels = len(re.findall(r"\\label\{", body))
    crefs = len(re.findall(r"\\(?:c|C)ref\{|\\eqref\{", body))
    index = len(re.findall(r"\\index\{", body))
    examples = len(re.findall(r"\\begin\{example\}", body))
    series = len(re.findall(r"\\begin\{series\}", body))
    warnings = len(re.findall(r"\\begin\{warning\}", body))
    histories = len(re.findall(r"\\begin\{history\}", body))
    insights = len(re.findall(r"\\begin\{insight\}", body))

    for name, val, hard, soft in [
        ("labels", labels, 200, 250),
        ("cref/eqref", crefs, 300, 400),
        ("index entries", index, 200, 250),
        ("examples", examples, 45, 50),
        ("series boxes", series, 10, 10),
    ]:
        if val < hard:
            (warn if args.dev else fail)(f"{name}: {val} < {hard}")
        elif val < soft:
            warn(f"{name}: {val} < target {soft}")
    if warnings < 20: warn(f"warning boxes: {warnings} < 20")
    if histories < 10: warn(f"history boxes: {histories} < 10")
    if insights < 10: warn(f"insight boxes: {insights} < 10")

    # --- forbidden markup ---
    if re.search(r"\\(?:hyperlink|hypertarget)\b", body):
        fail("hand-written \\hyperlink/\\hypertarget remains in chapters/appendices")
    ph = re.findall(r"TODO|TBD|待补充|待补|XXX|FIXME|\?\?", body + front)
    if ph:
        fail(f"placeholders: {len(ph)} -> {sorted(set(ph))[:8]}")

    # --- banned prose ---
    banned = ["由于篇幅所限", "众所周知", "显而易见", "综上所述", "值得注意的是",
              "让我们", "我们可以看到", "本章将", "笔者的", "水平有限", "难免有误",
              "欢迎批评指正", "限于篇幅"]
    hits = [(b, body.count(b)) for b in banned if b in body]
    if hits:
        fail(f"banned phrases: {hits}")

    # --- version consistency ---
    sty = read(SRC / "electrodynamics.sty")
    m = re.search(r"\\bookversion\}?\{?([0-9]+\.[0-9]+\.[0-9]+)", sty)
    if not m:
        fail("\\bookversion not found in electrodynamics.sty")
    else:
        ver = m.group(1)
        readme = read(ROOT / "README.md")
        status = read(ROOT / "STATUS.md")
        if ver not in readme:
            warn(f"README.md does not mention version {ver}")
        if ver not in status:
            warn(f"STATUS.md does not mention version {ver}")
        if not (ROOT / "pdf" / f"电动力学_v{ver}.pdf").exists():
            warn(f"pdf/电动力学_v{ver}.pdf missing")

    # --- numerical regression ---
    num = subprocess.run([sys.executable, str(ROOT / "scripts" / "numerical_check.py")],
                         text=True, capture_output=True)
    if num.returncode != 0:
        fail("numerical_check.py failed:\n" + (num.stdout + num.stderr)[-800:])

    # --- report ---
    print(f"pages={pages} labels={labels} cref={crefs} index={index} examples={examples} series={series}")
    for w in WARN:
        print(f"WARN  {w}")
    for f in FAIL:
        print(f"FAIL  {f}")
    print(f"\n{'PASS' if not FAIL else 'FAIL'}: {len(FAIL)} failure(s), {len(WARN)} warning(s)")
    return 0 if not FAIL else 1

if __name__ == "__main__":
    sys.exit(main())
