# -*- coding: utf-8 -*-
"""图集生成器：把全书每个 figure 环境单独排一页，裁成 PNG。"""
from __future__ import annotations
import io, json, re, subprocess, sys, os
from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
OUT = ROOT / "epub" / ".work"
FIGS = OUT / "figures"
ATLAS_DIR = OUT / "atlas"

ORDER = """chapters/ch01 chapters/ch02 chapters/ch03 chapters/ch04 chapters/ch05
chapters/ch06 chapters/ch07 chapters/ch08 chapters/ch09 chapters/ch10
appendices/apA appendices/apB appendices/apC appendices/apD appendices/apE
appendices/apF appendices/apG appendices/apH appendices/apI appendices/apJ""".split()

FIG_RE = re.compile(r"\\begin\{figure\*?\}(\[[^\]]*\])?(.*?)\\end\{figure\*?\}", re.S)

def balanced(text: str, start: int) -> str:
    depth = 0; i = start
    while i < len(text):
        c = text[i]
        if c == "\\": i += 2; continue
        if c == "{": depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0: return text[start + 1:i]
        i += 1
    raise ValueError("unbalanced braces")

def find_cmd(text: str, cmd: str):
    m = re.search(r"\\" + cmd + r"\s*\{", text)
    return balanced(text, m.end() - 1) if m else None

def _read_group(s, i):
    depth = 0; j = i
    while j < len(s):
        if s[j] == "\\": j += 2; continue
        if s[j] == "{": depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0: return s[i+1:j], j+1
        j += 1
    return s[i+1:], len(s)

def strip_caption_label(body: str):
    cap = None; lab = None; rest = body
    while True:
        m = re.search(r"\\caption\*?\s*\{", rest)
        if not m: break
        inner, pos = _read_group(rest, m.end() - 1)
        if not m.group(0).startswith("\\caption*"): cap = inner
        rest = rest[:m.start()] + rest[pos:]
    m = re.search(r"\\label\s*\{", rest)
    if m:
        inner, pos = _read_group(rest, m.end() - 1)
        rest = rest[:m.start()] + rest[pos:]
        lab = inner
    return rest, cap, lab

def collect() -> list[dict]:
    items = []
    for rel in ORDER:
        p = SRC / (rel + ".tex")
        if not p.is_file(): continue
        s = io.open(p, encoding="utf-8").read()
        for m in FIG_RE.finditer(s):
            body, cap, lab = strip_caption_label(m.group(2))
            idx = len(items) + 1
            items.append({"id": f"fig-{idx:03d}", "src": rel, "body": body.strip(),
                          "caption": (cap or "").strip(), "label": (lab or "").strip()})
    return items

def write_atlas(items: list[dict]) -> Path:
    parts = [r"\documentclass[10pt,a4paper,openany,oneside]{book}",
             r"\usepackage[UTF8,fontset=none]{ctex}",
             r"\usepackage{electrodynamics}",
             r"\pagestyle{empty}", r"\begin{document}"]
    for it in items:
        parts += [r"\noindent\textcolor{white}{\tiny ATLASSTART:%s}\par" % it["id"],
                  r"\begin{center}", it["body"], r"\end{center}", r"\clearpage"]
    parts.append(r"\end{document}")
    ATLAS_DIR.mkdir(parents=True, exist_ok=True)
    p = ATLAS_DIR / "_atlas.tex"  # 不落 src/（书稿目录只读）
    io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(parts) + "\n")
    return p

def compile_atlas() -> Path:
    ATLAS_DIR.mkdir(parents=True, exist_ok=True)
    pdf = ATLAS_DIR / "_atlas.pdf"
    for stale in ("_atlas.pdf", "_atlas.xdv", "_atlas.fdb_latexmk", "_atlas.fls", "_atlas.aux"):
        q = ATLAS_DIR / stale
        if q.is_file():
            q.unlink()
    env = os.environ.copy()
    env["TEXINPUTS"] = str(SRC) + ":" + env.get("TEXINPUTS", "")
    cmd = ["latexmk", "-xelatex", "-interaction=nonstopmode", "-halt-on-error",
           "-output-directory=" + str(ATLAS_DIR), "_atlas.tex"]
    r = subprocess.run(cmd, cwd=str(ATLAS_DIR), capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=2400, env=env)
    if not pdf.is_file():
        print(r.stdout[-4000:]); print(r.stderr[-2000:]); raise SystemExit("图集编译失败 rc=%s" % r.returncode)
    return pdf

def render(pdf: Path, items: list[dict]) -> list[dict]:
    FIGS.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(pdf)
    order = []
    for page in doc:
        for w in page.get_text("words"):
            if w[4].startswith("ATLASSTART:"):
                order.append((page.number, w[4].split(":", 1)[1]))
    print(f"页数 {doc.page_count} / 标记 {len(order)} / 图 {len(items)}")
    if not order and len(items) <= doc.page_count:
        order = [(i, items[i]["id"]) for i in range(len(items))]
        print(f"  [回退] 按页序对齐 {len(order)} 张")
    by_id = {it["id"]: it for it in items}
    out = []
    for n, (pno, figid) in enumerate(order):
        page = doc[pno]
        end = order[n + 1][0] if n + 1 < len(order) else doc.page_count
        rects = []
        for k in range(pno, end):
            pg = doc[k]
            for d in pg.get_drawings(): rects.append(d["rect"])
            for im in pg.get_images(full=True):
                for r in pg.get_image_rects(im[0]): rects.append(r)
            for b in pg.get_text("dict")["blocks"]:
                if b.get("type") != 0: continue
                for line in b["lines"]:
                    for span in line["spans"]:
                        if span["color"] == 0xFFFFFF or "ATLASSTART" in span["text"]: continue
                        rects.append(pymupdf.Rect(span["bbox"]))
        if not rects:
            print("  [跳过] 空图", figid); continue
        clip = pymupdf.Rect(rects[0])
        for r in rects[1:]: clip |= r
        clip = pymupdf.Rect(clip.x0 - 10, clip.y0 - 10, clip.x1 + 10, clip.y1 + 10)
        pix = page.get_pixmap(clip=clip, dpi=300, alpha=False)
        fname = f"{figid}.png"; pix.save(str(FIGS / fname))
        it = dict(by_id[figid]); it.update({"png": fname, "w": pix.width, "h": pix.height})
        out.append(it)
    doc.close(); return out

def main() -> int:
    items = collect(); print("figure 环境", len(items))
    write_atlas(items); pdf = compile_atlas(); figs = render(pdf, items)
    io.open(OUT / "figures.json", "w", encoding="utf-8", newline="\n").write(
        json.dumps(figs, ensure_ascii=False, indent=1))
    print("渲染完成", len(figs), "张 →", FIGS)
    return 0

if __name__ == "__main__":
    sys.exit(main())
