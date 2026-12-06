# -*- coding: utf-8 -*-
"""把 EPUB 的 XHTML 正文重排为独立网页版（无密码、可检索、可打印）。

生成物在 web/：封面、25 个正文页、目录、例题索引、勘误、搜索索引。
EPUB 的 XHTML 已是 3.6.4 的单一事实源；本脚本只做展示层转换，不改正文。
"""
from __future__ import annotations

import html
import json
import re
import shutil
from datetime import date
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
EP = ROOT / "epub" / ".work" / "out" / "OEBPS"
TEXT = EP / "text"
FIGS = EP / "figures"
SITE = ROOT / "site"
OUT = ROOT / "web"
ASSET_VER = "3.6.4-web2"
X = "http://www.w3.org/1999/xhtml"
NS = {"x": X}

ORDER = [
    ("preface", "front"),
    ("series-map", "front"),
    ("reading-routes", "front"),
    ("notation", "front"),
    ("formula-map", "front"),
    *[("ch%02d" % i, "chapter") for i in range(1, 11)],
    *[("ap%s" % c, "appendix") for c in "ABCDEFGHIJ"],
]
PARTS = [
    ("卷首", ["preface", "series-map", "reading-routes", "notation", "formula-map"]),
    ("正文", ["ch%02d" % i for i in range(1, 11)]),
    ("附录", ["ap%s" % c for c in "ABCDEFGHIJ"]),
]
FRONT_LEADS = {
    "preface": "为什么写这本书，以及怎样使用它。",
    "series-map": "这套教材在五本书中的位置与接口。",
    "reading-routes": "三条不同时间预算的阅读路径。",
    "notation": "全书符号、单位制与书写约定。",
    "formula-map": "按章汇总的高频公式与适用条件。",
}


def text_of(el) -> str:
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip()


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def read_facts() -> dict:
    s = (SITE / "book-data.js").read_text(encoding="utf-8")
    d = json.loads(s[s.index("{") : s.rindex("}") + 1])
    return d.get("facts", {})


def version() -> str:
    m = re.search(r"\\bookversion\}\{([^}]+)\}", (ROOT / "src" / "electrodynamics.sty").read_text(encoding="utf-8"))
    return m.group(1) if m else "3.6.4"


def doc_meta(doc_id: str) -> dict:
    tree = etree.parse(str(TEXT / (doc_id + ".xhtml")))
    body = tree.find(f"{{{X}}}body")
    h1 = body.find(f"{{{X}}}h1")
    secnum_el = h1.find(f"{{{X}}}span")
    secnum = text_of(secnum_el) if secnum_el is not None else ""
    title = text_of(h1)
    if secnum and title.startswith(secnum):
        title = title[len(secnum):].strip()
    sections = []
    for h2 in body.findall(f"{{{X}}}h2"):
        sid = h2.get("id", "")
        n_el = h2.find(f"{{{X}}}span")
        n = text_of(n_el) if n_el is not None else ""
        t = text_of(h2)
        if n and t.startswith(n):
            t = t[len(n):].strip()
        if sid:
            sections.append({"id": sid, "no": n, "title": t})
    lead_el = body.find(f".//{{{X}}}p[@class='chapterlead']")
    lead = text_of(lead_el) if lead_el is not None else ""
    if not lead:
        lead = FRONT_LEADS.get(doc_id, "")
    kind = dict(ORDER)[doc_id]
    return {"id": doc_id, "kind": kind, "secnum": secnum, "title": title,
            "sections": sections, "lead": lead, "body": body, "tree": tree}


def label_for(meta: dict) -> str:
    if meta["kind"] == "chapter":
        return meta["secnum"] or "正文"
    if meta["kind"] == "appendix":
        return meta["secnum"] or "附录"
    return "卷首"


def number_for(meta: dict) -> str:
    if meta["kind"] == "chapter":
        return meta["id"][2:]
    if meta["kind"] == "appendix":
        return meta["id"][2:]
    return "—"


SUBS = str.maketrans("0123456789ijklmn", "₀₁₂₃₄₅₆₇₈₉ᵢⱼₖₗₘₙ")


def pretty_title(s: str) -> str:
    if not s:
        return s
    s = re.sub(r"_\{([^{}]+)\}", lambda m: "".join(SUBS.get(c, c) for c in m.group(1)), s)
    s = re.sub(r"_([0-9A-Za-z])", lambda m: SUBS.get(m.group(1), m.group(1)), s)
    s = s.replace("^2", "²").replace("^3", "³")
    return s


def clean_content(body) -> tuple[str, int]:
    raw = 0
    # images -> figure lightbox links
    for img in body.xpath(".//x:img", namespaces=NS):
        src = Path(img.get("src", "")).name
        img.set("src", "assets/figures/" + src)
        img.set("loading", "lazy")
        img.set("decoding", "async")
        fig = img.getparent()
        if fig is not None and fig.tag == f"{{{X}}}figure":
            a = etree.Element(f"{{{X}}}a")
            a.set("href", "assets/figures/" + src)
            a.set("data-lightbox", "")
            a.set("class", "fig-link")
            img.addprevious(a)
            a.append(img)
    # display equations
    for eq in body.xpath(".//x:div[@class='equation']", namespaces=NS):
        for m in eq.xpath("./x:math", namespaces=NS):
            m.set("display", "block")
    # anchors on section headings
    for h in body.xpath(".//x:h2[@id] | .//x:h3[@id]", namespaces=NS):
        a = etree.SubElement(h, f"{{{X}}}a")
        a.set("class", "anchor")
        a.set("href", "#" + h.get("id"))
        a.set("aria-label", "本节链接")
        a.text = "#"
    # raw underscores in semantic box titles -> subscripts
    for bt in body.xpath(".//x:p[@class='box-title']", namespaces=NS):
        if bt.text:
            bt.text = pretty_title(bt.text)
    # give the one unlabelled prerequisite box a heading
    for dl in body.xpath(".//x:dl[@class='desc']", namespaces=NS):
        par = dl.getparent()
        if par is not None and "box-plain" in par.get("class", "") and not par.xpath("./x:p[@class='box-title']", namespaces=NS):
            p = etree.Element(f"{{{X}}}p")
            p.set("class", "box-title")
            p.text = "前置知识"
            par.insert(0, p)
    # matrix fences: Chromium needs explicit stretchy fences + centred columns
    for tab in body.xpath(".//*[local-name()='mtable']"):
        tab.set("columnalign", "center")
        tab.set("rowspacing", "0.22em")
        rows = len(tab.xpath("./*[local-name()='mtr']"))
        scale = max(1.4, rows * 1.04)
        row = tab.getparent()
        if row is not None:
            kids = list(row)
            idx = kids.index(tab)
            for j in (idx - 1, idx + 1):
                if 0 <= j < len(kids) and kids[j].tag.endswith("mo") and (kids[j].text or "").strip() in ("(", ")", "[", "]", "{", "}", "|", "‖"):
                    kids[j].set("fence", "true")
                    kids[j].set("data-matrix-fence", "true")
                    kids[j].set("style", f"--fence-scale:{scale:.2f}")
    # empty description labels (converter discarded the optional labels)
    for dl in body.xpath(".//x:dl[@class='desc']", namespaces=NS):
        anc = dl.getparent()
        cls = ""
        while anc is not None:
            c = anc.get("class", "")
            if "box" in c:
                cls = c
                break
            anc = anc.getparent()
        labels = ["最短路径", "标准路径", "深入路径"] if "route" in cls else ["概念", "工具", "对照"]
        for i, dt in enumerate(dl.xpath("./x:dt", namespaces=NS)):
            if not text_of(dt) and i < len(labels):
                dt.text = labels[i]
    # strip epub namespaces / inline display attr later; serialize now
    chunks = []
    for child in body:
        s = etree.tostring(child, encoding="unicode", method="xml")
        chunks.append(s)
        raw += len(text_of(child))
    s = "".join(chunks)
    s = re.sub(r"\s+xmlns(?::[\w.-]+)?=\"[^\"]*\"", "", s)
    s = re.sub(r"\s+epub:[\w-]+=\"[^\"]*\"", "", s)
    s = s.replace(' display="inline"', "")
    return s, raw


def nav_html(current: str, metas: dict) -> str:
    out = []
    for part, ids in PARTS:
        out.append(f'<div class="nav-part"><p class="nav-label">{part}</p><ul class="nav-list">')
        for did in ids:
            m = metas[did]
            cur = did == current
            aria = ' aria-current="page"' if cur else ""
            out.append(
                f'<li><a href="{did}.html"{aria}><span class="no">{number_for(m)}</span>'
                f'<span>{esc(m["title"])}</span></a>'
            )
            if cur and m["sections"]:
                out.append('<ul class="nav-sections">')
                for sec in m["sections"]:
                    out.append(f'<li><a href="#{esc(sec["id"])}" data-section-link>{esc(sec["no"] + " " + sec["title"])}</a></li>')
                out.append("</ul>")
            out.append("</li>")
        out.append("</ul></div>")
    return "".join(out)


def rail_html(m: dict) -> str:
    if not m["sections"]:
        return '<p class="rail-label">本页</p><p style="font-size:.72rem;color:var(--muted);line-height:1.8">单页内容，无需小节导航。</p>'
    items = "".join(
        f'<li><a href="#{esc(s["id"])}" data-section-link>{esc(s["no"] + " " + s["title"])}</a></li>'
        for s in m["sections"]
    )
    return f'<p class="rail-label">本页目录</p><ul class="rail-list">{items}</ul>'


def search_layer() -> str:
    return '''
<div class="search-layer" data-search-layer aria-hidden="true" role="dialog" aria-modal="true" aria-label="全书检索">
  <div class="search-panel">
    <div class="search-bar">
      <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>
      <input type="search" placeholder="检索章节、小节、概念…" autocomplete="off" spellcheck="false" aria-label="检索全书">
      <span class="esc">Esc</span>
    </div>
    <div class="search-results" data-search-results></div>
    <div class="search-foot"><span><kbd>↑</kbd> <kbd>↓</kbd> 选择</span><span><kbd>Enter</kbd> 打开</span><span><kbd>/</kbd> 随时检索</span></div>
  </div>
</div>'''


def topbar(context: str = "", landing: bool = False) -> str:
    nav = ''
    if landing:
        nav = ('<nav class="landing-nav" aria-label="站点导航">'
               '<a href="contents.html">目录</a><a href="examples.html">例题</a>'
               '<a href="errata.html">勘误</a><a href="preface.html">开始阅读</a></nav>')
    brand = ('<a class="brand" href="index.html"><span class="cn">电动力学</span>'
             '<span class="en">ELECTRODYNAMICS · 研读本</span></a>')
    return f'''
<header class="topbar">
  <button class="icon-btn menu-btn" type="button" data-menu-toggle aria-label="打开目录" aria-expanded="false" aria-controls="sidebar">
    <svg viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
  </button>
  {brand}
  <span class="topbar-spacer"></span>
  {nav}
  <span class="topbar-context">{context}</span>
  <button class="search-trigger" type="button" data-search-open aria-label="检索全书">
    <svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>
    <span>检索</span><kbd>/</kbd>
  </button>
  <button class="icon-btn" type="button" data-font-toggle aria-label="切换字号" title="字号">
    <span style="font-family:var(--serif);font-size:.9rem;letter-spacing:-.03em">Aa</span>
  </button>
  <button class="icon-btn" type="button" data-theme-toggle aria-label="切换深色模式" title="深色模式">
    <svg class="i-moon" viewBox="0 0 24 24"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4 7 7 0 1 0 20 14.5Z"/></svg>
    <svg class="i-sun" viewBox="0 0 24 24" style="display:none"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
  </button>
</header>'''


def doc_page(m: dict, metas: dict, prev_m, next_m, facts: dict) -> str:
    content, words = clean_content(m["body"])
    minutes = max(4, round(words / 420))
    meta_line = (f'<p class="chapter-meta"><span>约 {words:,} 字</span><span>建议 {minutes} 分钟</span>'
                 f'<span>v{facts.get("version", version()).lstrip("v")}</span></p>')
    # chapter-meta goes immediately after h1 (before epigraph/lead)
    idx = content.find("</h1>")
    if idx >= 0:
        content = content[: idx + 5] + meta_line + content[idx + 5 :]
    ctx = f'<b>{esc(label_for(m))}</b> · {esc(m["title"])}'
    pager = []
    if prev_m:
        pager.append(f'<a rel="prev" href="{prev_m["id"]}.html"><span class="dir">上一篇</span><span class="t">{esc(prev_m["title"])}</span></a>')
    else:
        pager.append('<span></span>')
    if next_m:
        pager.append(f'<a rel="next" class="next" href="{next_m["id"]}.html"><span class="dir">下一篇</span><span class="t">{esc(next_m["title"])}</span></a>')
    else:
        pager.append('<span></span>')
    return f'''<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(m["title"])} — 电动力学 · 研读本</title>
<meta name="description" content="{esc(m["title"])}：{esc(m["lead"][:120])}">
<link rel="stylesheet" href="assets/web.css?v={ASSET_VER}">
<script>try{{var t=localStorage.getItem('edyn-web-v1:theme');if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
</head>
<body class="doc-page" data-doc="{m["id"]}">
<a class="skip-link" href="#main">跳到正文</a>
<div class="progress-track" aria-hidden="true"><i></i></div>
{topbar(ctx)}
<div class="scrim"></div>
<div class="shell">
  <aside class="sidebar" id="sidebar" aria-label="全书目录">
    <div class="sidebar-head">
      <p class="eyebrow">研读本 · {esc(facts.get("version", "v" + version()))}</p>
      <div class="title">电动力学</div>
      <div class="sub">从矢量分析到相对论协变</div>
    </div>
    {nav_html(m["id"], metas)}
    <div class="sidebar-foot">
      <p><a href="contents.html">完整目录</a> · <a href="examples.html">例题索引</a></p>
      <p><a href="errata.html">勘误台账</a> · <a href="index.html">返回封面</a></p>
      <p style="margin-top:.8rem">方向键 ← → 翻篇</p>
    </div>
  </aside>
  <main class="main" id="main">
    <article class="prose" id="article">
{content}
    </article>
    <nav class="pager" aria-label="翻篇">
      {''.join(pager)}
    </nav>
    <footer class="page-footer">
      <span>《电动力学》研读本 · {esc(facts.get("version", "v" + version()))}</span>
      <span class="spacer"></span>
      <a href="contents.html">目录</a><a href="examples.html">例题</a><a href="errata.html">勘误</a><a href="index.html">封面</a>
    </footer>
  </main>
  <aside class="rail" aria-label="本页目录">
    {rail_html(m)}
    <a class="rail-top" href="#main"><svg viewBox="0 0 24 24"><path d="M12 19V5M6 11l6-6 6 6"/></svg>回到顶部</a>
  </aside>
</div>
{search_layer()}
<script src="assets/web.js?v={ASSET_VER}" defer></script>
</body>
</html>
'''


HERO_SVG = '''
<svg viewBox="0 0 560 660" role="img" aria-label="电偶极子场线示意图">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="var(--accent)"/>
    </marker>
    <marker id="arrowN" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="var(--navy)"/>
    </marker>
  </defs>
  <g fill="none" stroke="var(--line)" stroke-width="1">
    <rect x="28" y="24" width="504" height="612"/>
    <path d="M28 520H532M84 24V636M476 24V636" stroke="var(--line-strong)" stroke-dasharray="1 6" opacity=".7"/>
  </g>
  <g fill="none" stroke="var(--navy)" stroke-width="1.15" opacity=".7">
    <circle cx="280" cy="320" r="176"/>
    <circle cx="280" cy="320" r="112" opacity=".65"/>
    <circle cx="280" cy="320" r="52" opacity=".45"/>
    <path d="M104 320C104 253 183 200 280 200s176 53 176 120"/>
    <path d="M104 320c0 67 79 120 176 120s176-53 176-120"/>
  </g>
  <g stroke="var(--accent)" stroke-width="1.8" fill="none" marker-end="url(#arrow)">
    <path d="M116 320C154 226 226 176 320 176"/>
    <path d="M116 320c0 94 74 168 168 168"/>
    <path d="M444 320c-38 94-110 144-204 144"/>
  </g>
  <g stroke="var(--navy)" stroke-width="1.5" fill="none" marker-end="url(#arrowN)">
    <line x1="280" y1="320" x2="280" y2="188"/>
    <line x1="280" y1="320" x2="412" y2="320"/>
    <line x1="280" y1="320" x2="148" y2="452"/>
  </g>
  <g fill="var(--accent)">
    <circle cx="280" cy="320" r="7"/>
  </g>
  <g font-family="var(--mono)" font-size="11" fill="var(--muted)" letter-spacing="1">
    <text x="300" y="312">q</text>
    <text x="294" y="180" fill="var(--navy)">E</text>
    <text x="424" y="312" fill="var(--navy)">B</text>
    <text x="60" y="60">FIELD / MATTER</text>
    <text x="60" y="616">FIG. 0 — DIPOLE</text>
  </g>
  <g stroke="var(--accent)" stroke-width="1" opacity=".8">
    <line x1="28" y1="566" x2="84" y2="566"/><line x1="28" y1="560" x2="28" y2="572"/>
    <line x1="84" y1="560" x2="84" y2="572"/>
  </g>
  <text x="94" y="570" font-family="var(--mono)" font-size="9" fill="var(--muted)">λ</text>
</svg>'''


def landing(metas: dict, facts: dict) -> str:
    chapters = []
    for part, ids in PARTS:
        items = []
        for did in ids:
            m = metas[did]
            items.append(f'''<li class="toc-item">
  <a class="toc-link" href="{did}.html">
    <span class="num">{number_for(m)}</span>
    <span class="name">{esc(m["title"])}</span>
    <span class="pages">{esc(label_for(m))}</span>
    <span class="lead">{esc(m["lead"][:100])}</span>
  </a>
</li>''')
        chapters.append(f'<div class="toc-part"><h3>{part}</h3><ul class="toc-list">{"".join(items)}</ul></div>')
    return f'''<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>电动力学 · 研读本 — 从矢量分析到相对论协变</title>
<meta name="description" content="《电动力学》网页版：10 章正文、10 个附录、209 页、100 道分层例题。可检索、可重排、可在手机阅读。">
<link rel="stylesheet" href="assets/web.css?v={ASSET_VER}">
<script>try{{var t=localStorage.getItem('edyn-web-v1:theme');if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
</head>
<body class="landing">
<a class="skip-link" href="#main">跳到正文</a>
{topbar("", landing=True)}
<main id="main">
  <section class="hero">
    <div class="hero-copy">
      <p class="kicker">研读本 · 第四版 · {esc(facts.get("version", "v" + version()))}</p>
      <h1>电动力学</h1>
      <p class="en">From vector analysis to relativistic covariance</p>
      <p class="lede">从一支箭头在桌面上的旋转开始，到麦克斯韦方程的四维写法结束。十个章节，一条从矢量分析、静场、介质、电磁波到相对论的主线；每个近似都写明条件，每个结论都能回到式子。</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="preface.html">开始阅读 <span aria-hidden="true">→</span></a>
        <a class="btn btn-ghost" href="contents.html">查看完整目录</a>
      </div>
      <p class="hero-meta">{facts.get("chapters", 10)} 章 · {facts.get("appendices", 10)} 个附录 · {facts.get("pages", 209)} 页 · {facts.get("examples", 100)} 道例题</p>
    </div>
    <div class="hero-art">
      {HERO_SVG}
      <span class="fig-label">DRAWN IN TIKZ / REDRAWN FOR THE WEB</span>
    </div>
  </section>

  <section class="specs" aria-label="全书规格">
    <div class="spec"><span class="n">{facts.get("pages", 209)}<small>页</small></span><span class="l">A4 排版实测</span></div>
    <div class="spec"><span class="n">{facts.get("examples", 100)}<small>道</small></span><span class="l">分层例题</span></div>
    <div class="spec"><span class="n">{facts.get("figures", 47) if facts.get("figures") else 47}<small>幅</small></span><span class="l">TikZ 矢量图</span></div>
    <div class="spec"><span class="n">{facts.get("warnings", 34)}<small>条</small></span><span class="l">常见误区</span></div>
  </section>

  <section class="landing-section" id="toc">
    <div class="section-head"><span class="no">01</span><h2>全书目录</h2><span class="note">点击章节直接进入网页版</span></div>
    <div class="toc-parts">{"".join(chapters)}</div>
  </section>

  <section class="quote-band">
    <blockquote>“一尺之棰，日取其半，万世不竭。”<cite>——《庄子·天下》 · 第 1 章题引</cite></blockquote>
    <div class="side">
      <p>网页版不是 PDF 的外框。正文按章节重排为 HTML，公式用 MathML 原生渲染，图可放大，检索覆盖全书小节。</p>
      <p><a href="examples.html">按难度浏览 100 道例题</a><br><a href="errata.html">查看 29 条勘误记录</a></p>
    </div>
  </section>
</main>
<footer class="landing-footer">
  <span>《电动力学》研读本 · {esc(facts.get("version", "v" + version()))} · {date.today().isoformat()}</span>
  <span class="spacer"></span>
  <a href="contents.html">目录</a><a href="examples.html">例题</a><a href="errata.html">勘误</a><a href="preface.html">开始阅读</a>
</footer>
{search_layer()}
<script src="assets/web.js?v={ASSET_VER}" defer></script>
</body>
</html>
'''


def contents_page(metas: dict, facts: dict) -> str:
    blocks = []
    for part, ids in PARTS:
        inner = []
        for did in ids:
            m = metas[did]
            secs = "".join(f'<li><a href="{did}.html#{esc(s["id"])}">{esc(s["no"] + " " + s["title"])}</a></li>' for s in m["sections"])
            inner.append(f'''<li><div class="doc"><span class="no">{number_for(m)}</span><a href="{did}.html">{esc(m["title"])}</a></div>{'<ul class="secs">'+secs+'</ul>' if secs else ''}</li>''')
        blocks.append(f'<div class="contents-part"><h2>{part}</h2><ul class="contents-list">{"".join(inner)}</ul></div>')
    return simple_page("完整目录", "全书章节与小节索引。", f'''
<div class="index-head"><p class="kicker">Contents</p><h1>完整目录</h1><p>按卷首、正文、附录排列；每个小节都可直接定位。阅读时左侧目录会跟随当前章节展开。</p></div>
<div class="contents-grid">{"".join(blocks)}</div>''', facts)


def examples_page(facts: dict) -> str:
    data = json.loads((SITE / "examples.json").read_text(encoding="utf-8"))
    groups = []
    colors = {"基础": "basic", "提高": "adv", "挑战": "chal"}
    for ch in data["chapters"]:
        rows = []
        if ch.get("kind") == "ap":
            link = "ap%s.html" % ch.get("n")
        else:
            link = "ch%02d.html" % int(ch.get("n", 1))
        for it in ch["items"]:
            diff = it.get("diff", "")
            rows.append(f'''<li class="exam-row" data-exam-diff="{esc(diff)}">
  <span class="n">{esc(it.get("num", ""))}</span>
  <span class="t"><a href="{link}">{esc(pretty_title(it.get("title", "")))}</a></span>
  <span class="d">{esc(diff)}</span>
</li>''')
        groups.append(f'<section class="exam-group" data-exam-group><h2>{esc(ch.get("title", ""))}</h2><ul class="exam-list">{"".join(rows)}</ul></section>')
    return simple_page("例题索引", "100 道分层例题，按章与难度浏览。", f'''
<div class="index-head"><p class="kicker">Worked examples</p><h1>例题索引</h1><p>共 {data.get("total", 100)} 道，按章列出，标注基础／提高／挑战。点击标题进入所在章节；网页版中的例题保留完整解答与讨论。</p></div>
<div class="filter-bar" data-filter><button class="filter-btn active" type="button" data-diff="all">全部</button><button class="filter-btn" type="button" data-diff="基础">基础</button><button class="filter-btn" type="button" data-diff="提高">提高</button><button class="filter-btn" type="button" data-diff="挑战">挑战</button></div>
{''.join(groups)}''', facts)


def md_inline(s: str) -> str:
    s = esc(s)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", s)


def errata_page(facts: dict) -> str:
    md = (ROOT / "docs" / "ERRATA.md").read_text(encoding="utf-8")
    rows = []
    for line in md.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 8 or cells[0] in ("编号", "---") or set(cells[0]) <= set("-: "):
            continue
        rows.append(cells)
    rows.sort(key=lambda r: int(re.sub(r"\D", "", r[0]) or 0), reverse=True)
    body = "".join(
        f'<tr><td><code>{esc(r[0])}</code></td><td>{md_inline(r[1])}</td>'
        f'<td>{md_inline(r[3])}</td><td>{md_inline(r[4])}</td><td>{md_inline(r[6])}</td></tr>'
        for r in rows
    )
    first = rows[-1][0] if rows else "E-001"
    last = rows[0][0] if rows else "E-001"
    return simple_page("勘误台账", "全书已修复的物理、数值与排版问题。", f'''
<div class="index-head"><p class="kicker">Errata</p><h1>勘误台账</h1><p>只记录已经修复并复核的条目；状态、证据与发现者保留在仓库的 <code>docs/ERRATA.md</code> 中。当前共 {len(rows)} 条。</p></div>
<p class="errata-count">按编号倒序：{last} — {first}</p>
<div style="overflow-x:auto"><table class="errata-table">
<colgroup><col style="width:8%"><col style="width:15%"><col style="width:27%"><col style="width:42%"><col style="width:8%"></colgroup>
<thead><tr><th>编号</th><th>位置</th><th>问题</th><th>修正</th><th>状态</th></tr></thead><tbody>{body}</tbody></table></div>''', facts)

def simple_page(title: str, desc: str, content: str, facts: dict) -> str:
    return f'''<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} — 电动力学 · 研读本</title>
<meta name="description" content="{esc(desc)}">
<link rel="stylesheet" href="assets/web.css?v={ASSET_VER}">
<script>try{{var t=localStorage.getItem('edyn-web-v1:theme');if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
</head>
<body class="index-page" data-doc="index">
<a class="skip-link" href="#main">跳到正文</a>
{topbar(f"<b>{esc(title)}</b>")}
<div class="shell"><main class="main" id="main"><div class="index-wrap">
{content}
</div></main></div>
{search_layer()}
<script src="assets/web.js?v={ASSET_VER}" defer></script>
</body>
</html>
'''


def build_search(metas: dict) -> list:
    out = []
    for i, (did, _) in enumerate(ORDER):
        m = metas[did]
        secs = []
        if m["sections"]:
            for h2 in m["body"].findall(f"{{{X}}}h2"):
                sid = h2.get("id", "")
                n_el = h2.find(f"{{{X}}}span")
                n = text_of(n_el) if n_el is not None else ""
                title = text_of(h2)
                if n and title.startswith(n):
                    title = title[len(n):].strip()
                title = re.sub(r"#\s*$", "", title).strip()
                texts = []
                node = h2.getnext()
                while node is not None and node.tag != f"{{{X}}}h2":
                    if node.tag in (f"{{{X}}}p", f"{{{X}}}div", f"{{{X}}}figure", f"{{{X}}}table"):
                        t = text_of(node)
                        if t:
                            texts.append(t)
                    node = node.getnext()
                body = re.sub(r"\s+", " ", " ".join(texts))[:520]
                if sid:
                    secs.append({"id": sid, "title": (n + " " if n else "") + title,
                                 "text": body, "url": f"{did}.html#{sid}"})
        if not secs:
            secs.append({"id": did, "title": m["title"], "text": m["lead"] or m["title"], "url": f"{did}.html"})
        out.append({"order": i, "id": did, "label": label_for(m), "title": m["title"],
                    "url": f"{did}.html", "sections": secs})
    return out


def main() -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / "assets" / "figures").mkdir(parents=True, exist_ok=True)
    facts = read_facts()
    metas = {did: doc_meta(did) for did, _ in ORDER}
    # copy figures
    for p in sorted(FIGS.glob("*.png")):
        shutil.copy2(p, OUT / "assets" / "figures" / p.name)
    # pages
    for i, (did, _) in enumerate(ORDER):
        prev_m = metas[ORDER[i - 1][0]] if i > 0 else None
        next_m = metas[ORDER[i + 1][0]] if i + 1 < len(ORDER) else None
        (OUT / (did + ".html")).write_text(doc_page(metas[did], metas, prev_m, next_m, facts), encoding="utf-8")
    (OUT / "index.html").write_text(landing(metas, facts), encoding="utf-8")
    (OUT / "contents.html").write_text(contents_page(metas, facts), encoding="utf-8")
    (OUT / "examples.html").write_text(examples_page(facts), encoding="utf-8")
    (OUT / "errata.html").write_text(errata_page(facts), encoding="utf-8")
    (OUT / "assets" / "search.json").write_text(
        json.dumps(build_search(metas), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # small manifest for verification
    manifest = {}
    for p in sorted(OUT.rglob("*")):
        if p.is_file():
            manifest[str(p.relative_to(OUT))] = p.stat().st_size
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    total = sum(manifest.values())
    print(f"web: {len(manifest)} files, {total/1024/1024:.2f} MiB")
    for k in sorted(manifest)[:8]:
        print(f"  {k}: {manifest[k]}")


if __name__ == "__main__":
    main()
