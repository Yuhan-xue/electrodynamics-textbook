# -*- coding: utf-8 -*-
"""EPUB 内容自检：图是否落盘、题注是否成对、id 是否重复、空段落与残留命令。"""
import io
import re
import sys
from pathlib import Path

from lxml import etree

HERE = Path(__file__).resolve().parent
BOOK_ROOT = HERE.parents[1]  # electrodynamics-textbook/
ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else BOOK_ROOT / "epub" / ".work" / "out" / "OEBPS"
NS = {"x": "http://www.w3.org/1999/xhtml"}
TEXT = ROOT / "text"

problems = []
seen_ids = {}
links = []
figs = 0
imgs = 0
for p in sorted(TEXT.glob("*.xhtml")):
    tree = etree.parse(str(p))
    root = tree.getroot()
    for el in root.iter():
        if not isinstance(el.tag, str):
            continue
        eid = el.get("id")
        if eid:
            if eid in seen_ids:
                problems.append(f"{p.name}: id 重复 {eid}（另见 {seen_ids[eid]}）")
            seen_ids[eid] = p.name
        tag = etree.QName(el).localname
        if tag == "img":
            imgs += 1
            src = el.get("src")
            f = (p.parent / src).resolve() if src else None
            if not f or not f.is_file():
                problems.append(f"{p.name}: 图缺失 {src}")
                continue
            if f.stat().st_size < 2000:
                problems.append(f"{p.name}: 图过小 {src} {f.stat().st_size}B")
        if tag == "figure":
            figs += 1
            has_cap = el.find(".//x:figcaption", NS) is not None
            has_img = el.find(".//x:img", NS) is not None
            if not has_img:
                problems.append(f"{p.name}: figure 内没有 img")
            if not has_cap:
                problems.append(f"{p.name}: figure 缺题注")
            cap = el.find(".//x:figcaption", NS)
            if cap is not None and not "".join(cap.itertext()).strip():
                problems.append(f"{p.name}: 题注为空")
        if tag == "figcaption":
            t = "".join(cap.itertext()) if (cap := el) is not None else ""
            if not re.match(r"\s*图\s*[\dA-Z]", t):
                problems.append(f"{p.name}: 题注不以「图 N」开头：{t[:30]}")
        if tag == "p" and not (el.text or "").strip() and len(el) == 0:
            problems.append(f"{p.name}: 空段落")
    for el in root.iter():
        if isinstance(el.tag, str) and etree.QName(el).localname == "a":
            href = el.get("href") or ""
            if href and not re.match(r"[a-z]+:", href):
                links.append((p.name, href))
    drops = [el for el in root.iter()
             if isinstance(el.tag, str) and etree.QName(el).localname == "code"]
    for el in drops:
        par = el.getparent()
        if par is not None:
            par.remove(el)
    text = "".join(root.itertext())
    for m in re.finditer(r"\\([A-Za-z]{2,})", text):
        problems.append(f"{p.name}: 残留命令 \\{m.group(1)}")

# 链接校验
ids_by_file = {}
for p in sorted(TEXT.glob("*.xhtml")):
    root = etree.parse(str(p)).getroot()
    ids_by_file[p.name] = {el.get("id") for el in root.iter()
                           if isinstance(el.tag, str) and el.get("id")}
for src, href in links:
    path, _, frag = href.partition("#")
    tgt = path or src
    if "/" in tgt:
        tgt_name = tgt.split("/")[-1]
    else:
        tgt_name = tgt
    if tgt_name not in ids_by_file:
        problems.append(f"{src}: 链接目标文件不存在 {href}")
        continue
    if frag and frag not in ids_by_file[tgt_name]:
        problems.append(f"{src}: 锚点不存在 {href}")

print(f"内部链接 {len(links)}")
print(f"文档 {len(list(TEXT.glob('*.xhtml')))} / 图 {figs} / img {imgs}")
print(f"问题 {len(problems)}")
for x in problems[:40]:
    print("  ", x)
