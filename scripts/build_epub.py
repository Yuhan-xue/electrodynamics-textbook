#!/usr/bin/env python3
"""Build a fixed-layout EPUB 3 from the book PDF.

The PDF is the single source for pagination, math, figures and colour.
Each page becomes one pre-paginated XHTML document; the PDF outline
becomes the EPUB navigation document.  This keeps the print layout
exactly intact on tablets and in Thorium/Apple Books, at the cost of
reflow (the PDF remains the reflowable-text reference).

Usage:
    python3 scripts/build_epub.py \
        --pdf pdf/电动力学_v3.4.0.pdf \
        --out epub/电动力学_v3.4.0.epub
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import re
import tempfile
import uuid
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
XHTML_NS = "http://www.w3.org/1999/xhtml"
EPUB_NS = "http://www.idpf.org/2007/ops"
OPS_NS = "http://www.idpf.org/2007/ops"


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def clean_title(text: str) -> str:
    text = re.sub(r"\s+", " ", text or "").strip()
    return text or "未命名"


def page_doc(num: int, width: int, height: int, label: str) -> str:
    return f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="{XHTML_NS}" xmlns:epub="{EPUB_NS}" lang="zh-CN" xml:lang="zh-CN">
<head>
  <meta charset="utf-8"/>
  <title>{esc(label)}</title>
  <meta name="viewport" content="width={width}, height={height}"/>
  <link rel="stylesheet" type="text/css" href="../style.css"/>
</head>
<body class="page">
  <img src="../images/p{num:03d}.jpg" alt="{esc(label)}"/>
</body>
</html>
"""


def cover_doc(width: int, height: int, title: str) -> str:
    return f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="{XHTML_NS}" xmlns:epub="{EPUB_NS}" lang="zh-CN" xml:lang="zh-CN">
<head>
  <meta charset="utf-8"/>
  <title>{esc(title)}</title>
  <meta name="viewport" content="width={width}, height={height}"/>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body class="cover">
  <img src="images/cover.jpg" alt="{esc(title)}"/>
</body>
</html>
"""


def build_nav(toc: list[tuple[int, str, int]], page_titles: dict[int, str], page_count: int, width: int, height: int) -> str:
    """Nested <ol> from PDF outline, plus a page-list."""

    def entry(level: int, title: str, page: int) -> str:
        return (
            f'<li><a href="pages/p{page:03d}.xhtml">{esc(clean_title(title))}</a>'
        )

    # Build a tree from (level, title, page).  PDF outlines normally start at 1.
    items: list[dict] = []
    stack: list[dict] = []
    for level, title, page in toc:
        if page < 1 or page > page_count:
            continue
        node = {"level": level, "title": clean_title(title), "page": page, "children": []}
        while stack and stack[-1]["level"] >= level:
            stack.pop()
        if stack:
            stack[-1]["children"].append(node)
        else:
            items.append(node)
        stack.append(node)

    def render(nodes: list[dict]) -> str:
        out = ["<ol>"]
        for node in nodes:
            out.append(entry(node["level"], node["title"], node["page"]))
            if node["children"]:
                out.append(render(node["children"]))
            out.append("</li>")
        out.append("</ol>")
        return "".join(out)

    body = render(items) if items else (
        "<ol>" + "".join(
            f'<li><a href="pages/p{i:03d}.xhtml">{esc(page_titles.get(i, f"第 {i} 页"))}</a></li>'
            for i in range(1, page_count + 1)
        ) + "</ol>"
    )

    page_list = "".join(
        f'<li><a href="pages/p{i:03d}.xhtml">{i}</a></li>'
        for i in range(1, page_count + 1)
    )

    return f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="{XHTML_NS}" xmlns:epub="{EPUB_NS}" lang="zh-CN" xml:lang="zh-CN">
<head>
  <meta charset="utf-8"/>
  <title>目录</title>
  <meta name="viewport" content="width={width}, height={height}"/>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body class="nav">
  <nav epub:type="toc" id="toc">
    <h1>目录</h1>
    {body}
  </nav>
  <nav epub:type="page-list" id="page-list" hidden="hidden">
    <ol>{page_list}</ol>
  </nav>
  <nav epub:type="landmarks" id="landmarks" hidden="hidden">
    <ol>
      <li><a epub:type="cover" href="cover.xhtml">封面</a></li>
      <li><a epub:type="toc" href="nav.xhtml">目录</a></li>
      <li><a epub:type="bodymatter" href="pages/p001.xhtml">正文</a></li>
    </ol>
  </nav>
</body>
</html>
"""


def build_opf(
    title: str,
    author: str,
    language: str,
    identifier: str,
    modified: str,
    page_count: int,
    width: int,
    height: int,
    cover_bytes: int,
) -> str:
    manifest = [
        '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
        '<item id="cover" href="cover.xhtml" media-type="application/xhtml+xml"/>',
        '<item id="css" href="style.css" media-type="text/css"/>',
        '<item id="cover-image" href="images/cover.jpg" media-type="image/jpeg" properties="cover-image"/>',
    ]
    manifest.extend(
        f'<item id="p{i:03d}" href="pages/p{i:03d}.xhtml" media-type="application/xhtml+xml"/>'
        for i in range(1, page_count + 1)
    )
    manifest.extend(
        f'<item id="img{i:03d}" href="images/p{i:03d}.jpg" media-type="image/jpeg"/>'
        for i in range(1, page_count + 1)
    )
    spine = ['<itemref idref="cover" linear="yes"/>', '<itemref idref="nav" linear="no"/>']
    spine.extend(f'<itemref idref="p{i:03d}" linear="yes"/>' for i in range(1, page_count + 1))

    return f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="zh-CN">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="bookid">{esc(identifier)}</dc:identifier>
    <dc:title>{esc(title)}</dc:title>
    <dc:creator>{esc(author)}</dc:creator>
    <dc:language>{esc(language)}</dc:language>
    <dc:date>{esc(modified[:10])}</dc:date>
    <dc:publisher>自学丛书</dc:publisher>
    <dc:description>《电动力学》第三版固定版式 EPUB：数学、图表与页码与 PDF 完全一致。</dc:description>
    <meta property="dcterms:modified">{esc(modified)}</meta>
    <meta property="rendition:layout">pre-paginated</meta>
    <meta property="rendition:orientation">auto</meta>
    <meta property="rendition:spread">auto</meta>
    <meta name="cover" content="cover-image"/>
  </metadata>
  <manifest>
    {''.join(manifest)}
  </manifest>
  <spine>
    {''.join(spine)}
  </spine>
</package>
"""


def build_container() -> str:
    return f"""<?xml version="1.0" encoding="utf-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
"""


def build_ibooks() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
<display_options>
  <platform name="*">
    <option name="fixed-layout">true</option>
    <option name="open-to-spread">false</option>
    <option name="orientation-lock">none</option>
  </platform>
</display_options>
"""


def render_page(doc: pymupdf.Document, num: int, dpi: int, quality: int, max_bytes: int) -> tuple[bytes, int, int]:
    page = doc[num - 1]
    zoom = dpi / 72.0
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), colorspace=pymupdf.csRGB, alpha=False)
    data = pix.tobytes("jpeg", jpg_quality=quality)
    q = quality
    while len(data) > max_bytes and q > 55:
        q -= 5
        data = pix.tobytes("jpeg", jpg_quality=q)
    return data, pix.width, pix.height


def validate(out: Path, page_count: int) -> dict:
    with zipfile.ZipFile(out) as z:
        names = z.namelist()
        assert names[0] == "mimetype", "mimetype must be the first entry"
        info = z.getinfo("mimetype")
        assert info.compress_type == zipfile.ZIP_STORED, "mimetype must be stored"
        assert z.read("mimetype") == b"application/epub+zip", "bad mimetype"
        for name in names:
            if name.endswith((".xhtml", ".opf", ".xml")):
                ET.fromstring(z.read(name))
        opf = ET.fromstring(z.read("OEBPS/content.opf"))
        ns = {"opf": "http://www.idpf.org/2007/opf"}
        manifest = {item.get("id"): item for item in opf.findall(".//opf:manifest/opf:item", ns)}
        spine = [ref.get("idref") for ref in opf.findall(".//opf:spine/opf:itemref", ns)]
        for ref in spine:
            assert ref in manifest, f"spine references missing item: {ref}"
            assert f"OEBPS/{manifest[ref].get('href')}" in names, f"missing spine file: {ref}"
        for item in manifest.values():
            href = item.get("href")
            assert f"OEBPS/{href}" in names, f"missing manifest file: {href}"
        for i in range(1, page_count + 1):
            assert f"OEBPS/images/p{i:03d}.jpg" in names, f"missing image {i}"
            assert f"OEBPS/pages/p{i:03d}.xhtml" in names, f"missing page {i}"
        nav = ET.fromstring(z.read("OEBPS/nav.xhtml"))
        links = [a.get("href") for a in nav.findall(".//{http://www.w3.org/1999/xhtml}a") if a.get("href")]
        for href in links:
            assert f"OEBPS/{href}" in names, f"nav link missing: {href}"
        return {"entries": len(names), "size": out.stat().st_size, "links": len(links)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dpi", type=int, default=150)
    ap.add_argument("--quality", type=int, default=88)
    ap.add_argument("--max-bytes", type=int, default=420_000)
    ap.add_argument("--title", default="电动力学 · 从矢量分析到相对论协变")
    ap.add_argument("--author", default="Han")
    ap.add_argument("--language", default="zh-CN")
    args = ap.parse_args()

    pdf = Path(args.pdf)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    doc = pymupdf.open(pdf)
    page_count = doc.page_count
    toc = [(lvl, title, page) for lvl, title, page in doc.get_toc(simple=True)]
    page_titles: dict[int, str] = {}
    for lvl, title, page in toc:
        page_titles.setdefault(int(page), clean_title(title))

    pdf_sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
    mod = dt.datetime.fromtimestamp(pdf.stat().st_mtime, dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    identifier = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, f"electrodynamics-v3:{pdf_sha}"))

    pages: dict[int, bytes] = {}
    widths: dict[int, int] = {}
    heights: dict[int, int] = {}
    for i in range(1, page_count + 1):
        data, w, h = render_page(doc, i, args.dpi, args.quality, args.max_bytes)
        pages[i] = data
        widths[i] = w
        heights[i] = h
        if i % 20 == 0 or i == page_count:
            print(f"[epub] rendered {i}/{page_count}", flush=True)

    width, height = widths[1], heights[1]
    cover_pix = doc[0].get_pixmap(
        matrix=pymupdf.Matrix(args.dpi / 72.0, args.dpi / 72.0),
        colorspace=pymupdf.csRGB,
        alpha=False,
    )
    cover = cover_pix.tobytes("jpeg", jpg_quality=92)

    with tempfile.TemporaryDirectory(prefix="edyn-epub-") as tmp:
        root = Path(tmp) / "epub"
        oebps = root / "OEBPS"
        (oebps / "pages").mkdir(parents=True)
        (oebps / "images").mkdir(parents=True)
        (root / "META-INF").mkdir()
        (root / "META-INF" / "container.xml").write_text(build_container(), encoding="utf-8")
        (root / "META-INF" / "com.apple.ibooks.display-options.xml").write_text(build_ibooks(), encoding="utf-8")
        (oebps / "content.opf").write_text(
            build_opf(args.title, args.author, args.language, identifier, mod, page_count, width, height, len(cover)),
            encoding="utf-8",
        )
        (oebps / "nav.xhtml").write_text(build_nav(toc, page_titles, page_count, width, height), encoding="utf-8")
        (oebps / "cover.xhtml").write_text(cover_doc(width, height, args.title), encoding="utf-8")
        (oebps / "style.css").write_text(
            """html,body{margin:0;padding:0;height:100%;background:#000;}
body.page,body.cover{overflow:hidden;}
body.page img,body.cover img{display:block;width:100%;height:100%;object-fit:contain;}
body.cover{background:#FBFAF6;}
body.nav{background:#FBFAF6;color:#1C2430;font-family:"Noto Serif CJK SC",serif;padding:1.5em;}
body.nav h1{font-size:1.6em;color:#1F4E79;margin:0 0 .8em;}
body.nav ol{list-style:none;padding-left:1.1em;line-height:1.9;}
body.nav > nav > ol{padding-left:0;}
body.nav a{color:#1C2430;text-decoration:none;}
""",
            encoding="utf-8",
        )
        (oebps / "images" / "cover.jpg").write_bytes(cover)
        for i, data in pages.items():
            (oebps / "images" / f"p{i:03d}.jpg").write_bytes(data)
            (oebps / "pages" / f"p{i:03d}.xhtml").write_text(
                page_doc(i, widths[i], heights[i], page_titles.get(i, f"第 {i} 页")),
                encoding="utf-8",
            )

        with zipfile.ZipFile(out, "w") as z:
            z.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
            z.write(root / "META-INF" / "container.xml", "META-INF/container.xml")
            z.write(root / "META-INF" / "com.apple.ibooks.display-options.xml", "META-INF/com.apple.ibooks.display-options.xml")
            for path in sorted(oebps.rglob("*")):
                if path.is_file():
                    z.write(path, str(path.relative_to(root)))

    doc.close()
    report = validate(out, page_count)
    print(f"[epub] wrote {out} ({report['size']/1024/1024:.1f} MiB, {page_count} pages, {report['entries']} entries)")
    print(f"[epub] cover {width}x{height}px, toc {len(toc)} entries")


if __name__ == "__main__":
    main()
