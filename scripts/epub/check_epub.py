# -*- coding: utf-8 -*-
"""EPUB 结构自检：mimetype 首位、container、每个 XHTML 可解析、manifest 与文件一致。"""
import sys
from pathlib import Path
import zipfile
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

BOOK_ROOT = HERE.parents[1]  # electrodynamics-textbook/
EPUB = Path(sys.argv[1]) if len(sys.argv) > 1 else BOOK_ROOT / "epub" / ".work" / "out" / "electrodynamics-textbook.epub"

z = zipfile.ZipFile(EPUB)
names = z.namelist()
print("条目数", len(names))
print("首条", names[0], "compression", z.getinfo(names[0]).compress_type)
assert names[0] == "mimetype" and z.getinfo("mimetype").compress_type == 0
print("mimetype 内容", z.read("mimetype").decode())

bad = []
for nm in names:
    if not nm.endswith((".xhtml", ".opf", ".xml")):
        continue
    try:
        ET.fromstring(z.read(nm))
    except Exception as e:
        bad.append((nm, str(e)[:120]))
print("XML 解析失败", len(bad))
for nm, err in bad[:10]:
    print("  ", nm, err)

opf = ET.fromstring(z.read("OEBPS/content.opf"))
NS = {"o": "http://www.idpf.org/2007/opf"}
items = opf.findall(".//o:manifest/o:item", NS)
hrefs = {it.get("href") for it in items}
missing = [h for h in hrefs if "OEBPS/" + h not in names]
print("manifest 条目", len(items), "缺失", len(missing))
for m in missing[:10]:
    print("   缺", m)

spine = [ref.get("idref") for ref in opf.findall(".//o:spine/o:itemref", NS)]
ids = {it.get("id") for it in items}
print("spine", len(spine), "无对应 item", [s for s in spine if s not in ids])

# 反向：OEBPS 下未被 manifest 收录的文件
unlisted = []
for nm in names:
    if nm.startswith("OEBPS/") and not nm.startswith("OEBPS/figures/") and nm.endswith((".xhtml", ".css")):
        rel = nm[len("OEBPS/"):]
        if rel not in hrefs:
            unlisted.append(rel)
print("未收录文件", len(unlisted), unlisted[:5])

# MathML 统计
raw = sum(z.read(n).count(b'class="math-raw"') for n in names if n.endswith(".xhtml"))
math = sum(z.read(n).count(b"<math ") for n in names if n.endswith(".xhtml"))
print("MathML 表达式", math, "退化数学", raw)
