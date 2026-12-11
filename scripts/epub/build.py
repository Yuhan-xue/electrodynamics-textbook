# -*- coding: utf-8 -*-
"""生成《电动力学》EPUB3：reflowable XHTML + MathML。"""
from __future__ import annotations
import html, io, json, re, shutil, sys, uuid, zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from blocks import parse, render_nodes, strip_comments  # noqa: E402
from convert import LABELS, SRC, inline  # noqa: E402
import blocks as B  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "epub" / ".work"
DIST = OUT / "out"
BOOK = "electrodynamics-textbook"
TITLE = "电动力学：从矢量分析到相对论协变"
AUTHOR = "Han"
LANG = "zh-CN"


def _read_version() -> str:
    sty = ROOT / "src" / "electrodynamics.sty"
    m = re.search(r"\\bookversion\}\{([^}]+)\}", io.open(sty, encoding="utf-8").read())
    return m.group(1) if m else "3.4.0"


VERSION = _read_version()
EDITION_TAG = "r3"  # R3 设计轮（175 页）
VERSION_LABEL = "%s-%s" % (VERSION, EDITION_TAG)
DATE = "2026-12-11"

ORDER = [
    ("frontmatter/preface", "front", ""),
    ("frontmatter/series-map", "front", ""),
    ("frontmatter/reading-routes", "front", ""),
    ("frontmatter/notation", "front", ""),
    ("frontmatter/formula-map", "front", ""),
    *[("chapters/ch%02d" % i, "chapter", "") for i in range(1, 11)],
    *[("appendices/ap%s" % c, "appendix", c) for c in "ABCDEFGHIJ"],
]

AMP_RE = re.compile(r"&(?!(?:#\d+|#x[0-9A-Fa-f]+|[A-Za-z][A-Za-z0-9]*);)")


def fix_amp(s: str) -> str:
    return AMP_RE.sub("&amp;", s)


COVER_SVG = """<div class="cover">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 1700" width="100%%" height="100%%" preserveAspectRatio="xMidYMid slice" role="img" aria-label="《电动力学》封面">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0.2" y2="1">
      <stop offset="0" stop-color="#1c2430"/><stop offset="0.55" stop-color="#1f4e79"/><stop offset="1" stop-color="#0f293d"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#7fd1c8"/><stop offset="1" stop-color="#0f766e"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="1700" fill="url(#bg)"/>
  <rect x="110" y="110" width="980" height="1480" fill="none" stroke="#9fc3d9" stroke-width="2" opacity="0.55"/>
  <rect x="128" y="128" width="944" height="1444" fill="none" stroke="#9fc3d9" stroke-width="0.8" opacity="0.35"/>
  <g opacity="0.9">
    <path d="M600 760 C 760 760, 900 760, 1030 760" stroke="#9fc3d9" stroke-width="1" fill="none" opacity="0.5"/>
    <path d="M600 760 C 450 560, 250 560, 170 760" stroke="#9fc3d9" stroke-width="1" fill="none" opacity="0.5"/>
    <path d="M170 760 C 250 960, 450 960, 600 760" stroke="#9fc3d9" stroke-width="1" fill="none" opacity="0.5"/>
    <path d="M600 760 C 760 960, 950 960, 1030 760" stroke="#9fc3d9" stroke-width="1" fill="none" opacity="0.5"/>
    <path d="M155 760 C 380 640, 820 880, 1045 760" stroke="#e0a3a3" stroke-width="3" fill="none" opacity="0.9"/>
    <path d="M155 760 C 380 880, 820 640, 1045 760" stroke="#8fb8e0" stroke-width="3" fill="none" opacity="0.9"/>
    <line x1="540" y1="700" x2="660" y2="700" stroke="#e0a3a3" stroke-width="2" opacity="0.8"/>
    <line x1="540" y1="820" x2="660" y2="820" stroke="#8fb8e0" stroke-width="2" opacity="0.8"/>
    <text x="500" y="704" text-anchor="end" font-family="serif" font-size="34" fill="#e0a3a3">E</text>
    <text x="500" y="844" text-anchor="end" font-family="serif" font-size="34" fill="#8fb8e0">B</text>
  </g>
  <text x="600" y="330" text-anchor="middle" font-family="serif" font-size="30" letter-spacing="10" fill="#9fc3d9">物理自学丛书</text>
  <text x="600" y="470" text-anchor="middle" font-family="serif" font-size="46" letter-spacing="18" fill="#9fc3d9">E L E C T R O D Y N A M I C S</text>
  <text x="600" y="620" text-anchor="middle" font-family="Source Han Serif SC, Songti SC, serif" font-size="128" letter-spacing="12" fill="#f4efe2">电动力学</text>
  <text x="600" y="1040" text-anchor="middle" font-family="Source Han Serif SC, Songti SC, serif" font-size="48" letter-spacing="6" fill="#d6e4ef">从矢量分析到相对论协变</text>
  <line x1="470" y1="1100" x2="730" y2="1100" stroke="url(#accent)" stroke-width="2" opacity="0.9"/>
  <text x="600" y="1170" text-anchor="middle" font-family="serif" font-size="34" letter-spacing="8" fill="#7fd1c8">第三版</text>
  <text x="600" y="1460" text-anchor="middle" font-family="serif" font-size="30" letter-spacing="6" fill="#9fc3d9">%(ver)s</text>
</svg>
</div>"""

CSS = io.open(Path(__file__).with_name("style.css"), encoding="utf-8").read()

CONTAINER = """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>
"""

XHTML = """<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="{lang}" lang="{lang}">
<head><meta charset="utf-8"/><meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>{title}</title><link rel="stylesheet" type="text/css" href="{css}"/></head>
<body{bodyattr}>{body}</body></html>
"""


def slug(rel: str) -> str:
    return rel.split("/")[-1]


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def _assign_anchors(nodes: list[dict], slug: str) -> None:
    """给每个标题一个稳定 id：有 \\label 用标签（冒号换减号），否则 sec-N。
    导航/NCX 一律链接到锚点，避免同一文件出现多个不同 playOrder 的目标。"""
    used: set[str] = set()
    n = 0
    for nd in nodes:
        if nd["kind"] != "heading":
            continue
        n += 1
        base = (nd.get("label") or "").replace(":", "-") or ("%s-sec-%d" % (slug, n))
        anc, k = base, 2
        while anc in used:
            anc = "%s-%d" % (base, k); k += 1
        used.add(anc)
        nd["anchor"] = anc


def doc_title(nodes, ctx) -> str:
    for nd in nodes:
        if nd["kind"] == "heading" and nd["level"] == "h1":
            return B.plain_of(inline(nd["text"], ctx))
    return ""


def clean_preamble_lines(s: str) -> str:
    pat = re.compile(r"^\s*\\(?:crefname|Crefformat|crefformat|crefalias|crefmultiformat|crefrangeformat|labelcref|makeatletter|makeatother|renewcommand|setlength|newcommand|providecommand|DeclareMathOperator)\b.*$", re.M)
    return pat.sub("", s)


def load_fig_list() -> list[dict]:
    p = OUT / "figures_opt.json"
    if not p.is_file():
        p = OUT / "figures.json"
    rows = json.loads(io.open(p, encoding="utf-8").read())
    for r in rows:
        r.setdefault("file", r.get("png"))
        r.setdefault("mime", "image/png")
    return rows


def build() -> dict:
    B.load_figs()
    DIST.mkdir(parents=True, exist_ok=True)
    oebps = DIST / "OEBPS"
    if oebps.exists():
        shutil.rmtree(oebps)
    (oebps / "text").mkdir(parents=True)
    (oebps / "figures").mkdir(parents=True)

    ctx: dict = {"leftover": set()}
    docs: list[dict] = []
    for rel, kind, letter in ORDER:
        p = SRC / (rel + ".tex")
        if not p.is_file():
            print("!! 缺文件", rel); continue
        ctx["appendix_letter"] = letter
        raw = strip_comments(io.open(p, encoding="utf-8").read())
        raw = clean_preamble_lines(raw)
        nodes = parse(B.expand_inputs(raw))
        _assign_anchors(nodes, slug(rel))
        body = fix_amp(render_nodes(nodes, ctx))
        title = fix_amp(doc_title(nodes, ctx))
        name = slug(rel) + ".xhtml"
        xt = XHTML.format(lang=LANG, title=esc(title), bodyattr="", body=body, css="../style.css")
        io.open(oebps / "text" / name, "w", encoding="utf-8").write(xt)
        docs.append({"file": "text/" + name, "title": title, "src": rel,
                     "kind": kind, "letter": letter, "nodes": nodes,
                     "props": ' properties="mathml"' if "<math" in body else ""})

    figs = load_fig_list()
    for f in figs:
        src = OUT / "figures" / f["file"]
        if src.is_file():
            shutil.copy2(src, oebps / "figures" / f["file"])

    io.open(oebps / "style.css", "w", encoding="utf-8").write(CSS)
    cover = COVER_SVG % {"ver": VERSION_LABEL}
    io.open(oebps / "text" / "cover.xhtml", "w", encoding="utf-8").write(
        XHTML.format(lang=LANG, title="封面", bodyattr=' class="coverpage"', body=cover, css="../style.css"))

    write_nav(oebps, docs)
    write_ncx(oebps, docs)
    write_opf(oebps, docs)
    write_zip(oebps)
    return {"docs": len(docs), "figs": len(figs), "leftover": sorted(ctx.get("leftover", []))}


def _nav_doc(d: dict) -> str:
    head = d["title"] or d["src"]
    if d["kind"] == "chapter":
        lab = next((nd.get("label") for nd in d["nodes"] if nd["kind"] == "heading" and nd["level"] == "h1"), "")
        num = LABELS.get(lab, "") if lab else ""
        if num: head = "第 %s 章 %s" % (num, head)
    elif d["kind"] == "appendix":
        head = "附录 %s %s" % (d["letter"], head)
    subs = []
    for nd in d["nodes"]:
        if nd["kind"] != "heading" or nd["level"] != "h2" or nd.get("starred"):
            continue
        lab = nd.get("label") or ""
        sid = (' id="%s"' % lab.replace(":", "-")) if lab else ""
        snum = LABELS.get(lab, "")
        stx = B.plain_of(inline(nd["text"], {}))
        subs.append((sid, ("%s %s" % (snum, stx)).strip()))
    h1 = next((nd.get("anchor") for nd in d["nodes"]
               if nd["kind"] == "heading" and nd["level"] == "h1"), "")
    doc_href = "%s#%s" % (d["file"], h1) if h1 else d["file"]
    if not subs:
        return '<li><a href="%s">%s</a></li>' % (doc_href, esc(head))
    inner = "".join(
        '<li><a href="%s#%s">%s</a></li>' % (d["file"], sid.split('"')[1], esc(tx))
        if sid else '<li><a href="%s">%s</a></li>' % (doc_href, esc(tx))
        for sid, tx in subs)
    return '<li><a href="%s">%s</a><ol>%s</ol></li>' % (d["file"], esc(head), inner)


# 编 → 章 → 节三级目录（与主书 parts/partN.tex 对应）
PARTS = [
    ("场的语言", ["ch01"]),
    ("静态场", ["ch02", "ch03", "ch04", "ch05", "ch06"]),
    ("时变场与波", ["ch07", "ch08"]),
    ("辐射与相对论", ["ch09", "ch10"]),
]


def write_nav(oebps: Path, docs: list[dict]) -> None:
    items = ['<li><a href="text/cover.xhtml">封面</a></li>']
    items += [_nav_doc(d) for d in docs if d["kind"] == "front"]
    for i, (ptitle, slugs) in enumerate(PARTS, 1):
        inner = "".join(_nav_doc(d) for d in docs
                        if d["kind"] == "chapter" and d["src"].split("/")[-1] in slugs)
        items.append('<li><span>第 %d 编 %s</span><ol>%s</ol></li>' % (i, esc(ptitle), inner))
    items += [_nav_doc(d) for d in docs if d["kind"] == "appendix"]
    nav = '<nav epub:type="toc" id="toc"><h1>目录</h1><ol>%s</ol></nav>' % "".join(items)
    io.open(oebps / "nav.xhtml", "w", encoding="utf-8").write(
        XHTML.format(lang=LANG, title="目录", bodyattr=' epub:type="frontmatter"', body=fix_amp(nav), css="style.css"))


def _ncx_title(d: dict) -> str:
    head = d["title"] or d["src"]
    if d["kind"] == "chapter":
        lab = next((nd.get("label") for nd in d["nodes"] if nd["kind"] == "heading" and nd["level"] == "h1"), "")
        num = LABELS.get(lab, "") if lab else ""
        if num: head = "第 %s 章 %s" % (num, head)
    elif d["kind"] == "appendix":
        head = "附录 %s %s" % (d["letter"], head)
    return head


class _Ncx:
    def __init__(self) -> None:
        self.n = 0

    def point(self, text: str, src: str, inner: str = "") -> str:
        self.n += 1
        return ('<navPoint id="np%d" playOrder="%d"><navLabel><text>%s</text></navLabel>'
                '<content src="%s"/>%s</navPoint>' % (self.n, self.n, esc(text), src, inner))

    def doc(self, d: dict) -> str:
        inner = ""
        for nd in d["nodes"]:
            if nd["kind"] != "heading" or nd["level"] != "h2" or nd.get("starred"):
                continue
            lab = (nd.get("label") or "").replace(":", "-")
            snum = LABELS.get(nd.get("label") or "", "")
            stx = B.plain_of(inline(nd["text"], {}))
            anchor = nd.get("anchor") or lab
            src = d["file"] + ("#" + anchor if anchor else "")
            inner += self.point(("%s %s" % (snum, stx)).strip(), src)
        h1 = next((nd.get("anchor") for nd in d["nodes"]
                   if nd["kind"] == "heading" and nd["level"] == "h1"), "")
        own = d["file"] + ("#" + h1 if h1 else "")
        return self.point(_ncx_title(d), own, inner)


def write_ncx(oebps: Path, docs: list[dict]) -> None:
    ncx = _Ncx()
    pts = [ncx.point("封面", "text/cover.xhtml")]
    pts += [ncx.doc(d) for d in docs if d["kind"] == "front"]
    for i, (ptitle, slugs) in enumerate(PARTS, 1):
        inner = "".join(ncx.doc(d) for d in docs
                        if d["kind"] == "chapter" and d["src"].split("/")[-1] in slugs)
        part_src = "text/%s.xhtml" % slugs[0]
        pts.append(ncx.point("第 %d 编 %s" % (i, ptitle), part_src, inner))
    pts += [ncx.doc(d) for d in docs if d["kind"] == "appendix"]
    xml = """<?xml version="1.0" encoding="utf-8"?>
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1" xml:lang="{lang}">
<head><meta name="dtb:uid" content="urn:uuid:{uid}"/><meta name="dtb:depth" content="3"/></head>
<docTitle><text>{title}（第三版 {ver}）</text></docTitle>
<navMap>{pts}</navMap></ncx>
""".format(lang=LANG, uid=uuid.uuid5(uuid.NAMESPACE_URL, "electrodynamics-%s" % VERSION_LABEL),
           title=esc(TITLE), ver=VERSION_LABEL, pts="".join(pts))
    io.open(oebps / "toc.ncx", "w", encoding="utf-8").write(xml)


def write_opf(oebps: Path, docs: list[dict]) -> None:
    bid = "urn:uuid:%s" % uuid.uuid5(uuid.NAMESPACE_URL, "electrodynamics-%s" % VERSION_LABEL)
    man = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
           '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>',
           '<item id="css" href="style.css" media-type="text/css"/>',
           '<item id="cover" href="text/cover.xhtml" media-type="application/xhtml+xml" properties="svg"/>']
    spine = ['<itemref idref="cover"/>']
    for i, d in enumerate(docs, 1):
        iid = "doc%02d" % i
        man.append('<item id="%s" href="%s" media-type="application/xhtml+xml"%s/>' % (iid, d["file"], d.get("props", "")))
        spine.append('<itemref idref="%s"/>' % iid)
    figs = load_fig_list()
    for j, f in enumerate(figs, 1):
        man.append('<item id="fig%03d" href="figures/%s" media-type="%s"/>' % (j, f["file"], f["mime"]))
    opf = """<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="{lang}">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">{bid}</dc:identifier>
<dc:title>{title}（第三版 {version}）</dc:title><dc:creator>{author}</dc:creator>
<dc:language>{lang}</dc:language><dc:date>{date}</dc:date>
<dc:publisher>物理自学丛书</dc:publisher>
<dc:description>电动力学教材，四编十章，含 MathML 公式与可重排图文。R3 设计轮：正文 9.5 pt、版心 16-17-15-14 mm、175 页；47 幅图与 686 个标签对应 R3 主书。</dc:description>
<meta property="dcterms:modified">{mod}</meta><meta name="cover" content="cover"/>
<meta property="schema:accessMode">textual</meta><meta property="schema:accessMode">visual</meta>
<meta property="schema:accessibilityFeature">MathML</meta><meta property="schema:accessibilityFeature">structuralNavigation</meta>
<meta property="schema:accessibilityHazard">none</meta>
<meta property="schema:accessibilitySummary">可重排文本、MathML 公式与 47 幅带替代文本的图。</meta>
</metadata><manifest>
{man}
</manifest><spine toc="ncx">
{spine}
</spine></package>
""".format(lang=LANG, bid=bid, title=esc(TITLE), author=esc(AUTHOR), date=DATE, version=VERSION_LABEL,
           mod="2026-12-11T00:00:00Z", man="\n".join(man), spine="\n".join(spine))
    io.open(oebps / "content.opf", "w", encoding="utf-8").write(opf)


def write_zip(oebps: Path) -> Path:
    target = DIST / ("%s.epub" % BOOK)
    if target.exists(): target.unlink()
    with zipfile.ZipFile(target, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", CONTAINER, compress_type=zipfile.ZIP_DEFLATED)
        for p in sorted(oebps.rglob("*")):
            if p.is_file():
                z.write(p, "OEBPS/" + p.relative_to(oebps).as_posix(), compress_type=zipfile.ZIP_DEFLATED)
    return target


if __name__ == "__main__":
    info = build()
    print(json.dumps({"docs": info["docs"], "figs": info["figs"], "leftover": len(info["leftover"])}, ensure_ascii=False))
    io.open(OUT / "leftover.json", "w", encoding="utf-8").write(json.dumps(info["leftover"], ensure_ascii=False, indent=1))
