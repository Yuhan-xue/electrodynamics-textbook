#!/usr/bin/env python3
"""从 src/chapters/chNN.tex 抽 100 道例题，生成 site/examples.html。"""
import re, html, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
AUX = (ROOT / "src" / "main.aux").read_text(encoding="utf-8")

LABELS = {}
for m in re.finditer(r"\\newlabel\{([^}]+)\}\{\{([^}]*)\}\{([^}]*)\}", AUX):
    LABELS[m.group(1)] = (m.group(2), m.group(3))

SYM = {
    r"\delta":"δ", r"\Delta":"Δ", r"\omega":"ω", r"\Omega":"Ω", r"\mu":"μ",
    r"\pi":"π", r"\theta":"θ", r"\phi":"φ", r"\varphi":"φ", r"\rho":"ρ",
    r"\sigma":"σ", r"\tau":"τ", r"\lambda":"λ", r"\infty":"∞", r"\times":"×",
    r"\cdot":"·", r"\pm":"±", r"\approx":"≈", r"\to":"→", r"\nabla":"∇",
    r"\partial":"∂", r"\int":"∫", r"\sum":"∑", r"\sqrt":"√", r"\epsilon":"ε",
    r"\varepsilon":"ε", r"\hbar":"ħ", r"\ell":"ℓ", r"\circ":"°", r"\%":"%",
    r"\le":"≤", r"\ge":"≥", r"\neq":"≠", r"\equiv":"≡", r"\gg":"≫", r"\ll":"≪",
}
def plain(s: str) -> str:
    s = s.replace("$", "")
    for k in sorted(SYM, key=len, reverse=True):
        s = s.replace(k, SYM[k])
    s = re.sub(r"\\vec([A-Za-z])", r"\1", s)
    s = re.sub(r"\\vect\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\unitvec\{([^}]*)\}", r"\1̂", s)
    s = re.sub(r"\\[a-zA-Z]+", "", s)
    s = s.replace("{", "").replace("}", "").replace("\\", "")
    s = re.sub(r"\s+", " ", s).strip()
    return html.escape(s)

def braced(s, i):
    while i < len(s) and s[i] in " \t\n":
        i += 1
    if i >= len(s) or s[i] != "{":
        return "", i
    depth = 0
    for j in range(i, len(s)):
        if s[j] == "{": depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return s[i+1:j], j+1
    return "", len(s)

chapters = []
sources = [("ch", n, ROOT / "src" / "chapters" / f"ch{n:02d}.tex") for n in range(1, 11)]
sources += [("ap", chr(ord("A") + i), ROOT / "src" / "appendices" / f"ap{chr(ord('A') + i)}.tex") for i in range(10)]
for kind, n, p in sources:
    s = p.read_text(encoding="utf-8")
    mt = re.search(r"\\chapter\{(.+?)\}\s*(?:\\label\{[^}]*\})?", s, re.S)
    default_title = f"第 {n} 章" if kind == "ch" else f"附录 {n}"
    ch_title = plain(mt.group(1)) if mt else default_title
    items = []
    pos = 0; seq = 0
    while True:
        k = s.find(r"\begin{example}", pos)
        if k < 0: break
        i = k + len(r"\begin{example}")
        title, i = braced(s, i)
        label, i = braced(s, i)
        end = s.find(r"\end{example}", i)
        body = s[i:end if end >= 0 else len(s)]
        m = re.search(r"\\diffTag\{([^}]*)\}", body)
        diff = plain(m.group(1)) if m else "基础"
        seq += 1
        num, page = LABELS.get(label) or LABELS.get("ex:" + label) or (f"{n}.{seq}", "")
        items.append({"num": num, "title": plain(title), "diff": diff, "page": page, "label": label})
        pos = end + len(r"\end{example}") if end >= 0 else len(s)
    chapters.append({"kind": kind, "n": n, "title": ch_title, "items": items})

total = sum(len(c["items"]) for c in chapters)
import re
_ver = re.search(r'"version":\s*"v([^"]+)"', (ROOT / "site/book-data.js").read_text(encoding="utf-8")).group(1)
pdf = f"files/electrodynamics_v{_ver}.pdf"
rows = []
for c in chapters:
    if not c["items"]:
        continue
    label = f'第 {c["n"]} 章' if c["kind"] == "ch" else f'附录 {c["n"]}'
    rows.append(f'<tr class="group" data-ch="{c["n"]}"><td colspan="4">{label} · {c["title"]}（{len(c["items"])} 道）</td></tr>')
    for it in c["items"]:
        page = it["page"]
        link = f'{pdf}#page={page}' if page else pdf
        dcls = {"基础": "basic", "提高": "mid", "挑战": "hard"}.get(it["diff"], "basic")
        rows.append(
            f'<tr class="ex-row" data-ch="{c["n"]}" data-diff="{it["diff"]}" data-title="{it["title"]}"><td class="num">{it["num"]}</td>'
            f'<td><a href="{link}" target="_blank" rel="noopener">{it["title"]}</a></td>'
            f'<td><span class="diff d-{dcls}">{it["diff"]}</span></td>'
            f'<td class="page"><a href="{link}" target="_blank" rel="noopener">{page}</a></td></tr>'
        )

nav = f'''<header class="site-header">
  <div class="wrap inner">
    <a class="brand" href="index.html"><span class="mark">电动力学</span><span class="sub">自学教材 · v{_ver}</span></a>
    <nav class="site-nav" aria-label="站点导航"><ul>
      <li><a href="index.html">首页</a></li><li><a href="reader.html">阅读</a></li>
      <li><a href="examples.html" aria-current="page">例题</a></li>
      <li><a href="roadmap.html">学习路线</a></li><li><a href="formulas.html">公式速查</a></li>
      <li><a href="tools.html">计算工具</a></li><li><a href="errata.html">勘误</a></li>
    </ul></nav>
  </div>
</header>'''

chapter_options = ''.join(
    (f'<option value="{c["n"]}">第 {c["n"]} 章 · {c["title"]}</option>' if c["kind"] == "ch"
     else f'<option value="{c["n"]}">附录 {c["n"]} · {c["title"]}</option>')
    for c in chapters if c["items"]
)
script = '''<script src="assets/site.js"></script>
<script>
(function(){
  var q=document.getElementById('exSearch'), ch=document.getElementById('exChapter'),
      chips=[].slice.call(document.querySelectorAll('.chip')),
      rows=[].slice.call(document.querySelectorAll('.ex-row')),
      groups=[].slice.call(document.querySelectorAll('.examples-table tr.group')),
      diff='all';
  function apply(){
    var needle=(q.value||'').trim().toLowerCase();
    rows.forEach(function(r){
      var ok=(diff==='all'||r.dataset.diff===diff) &&
             (ch.value==='all'||r.dataset.ch===ch.value) &&
             (!needle||r.dataset.title.toLowerCase().indexOf(needle)>=0);
      r.hidden=!ok;
    });
    groups.forEach(function(g){
      var n=g.nextElementSibling, any=false;
      while(n && !n.classList.contains('group')){ if(!n.hidden) any=true; n=n.nextElementSibling; }
      g.hidden=!any;
    });
  }
  q.addEventListener('input',apply); ch.addEventListener('change',apply);
  chips.forEach(function(b){b.addEventListener('click',function(){
    chips.forEach(function(x){x.classList.remove('is-on');}); b.classList.add('is-on');
    diff=b.dataset.diff; apply();
  });});
  var rnd=document.getElementById('exRandom'), hint=document.getElementById('exHint');
  rnd.addEventListener('click',function(){
    var vis=rows.filter(function(r){return !r.hidden;});
    if(!vis.length){hint.textContent='当前筛选下没有题目';return;}
    rows.forEach(function(x){x.classList.remove('is-picked');});
    var r=vis[Math.floor(Math.random()*vis.length)];
    r.classList.add('is-picked'); r.scrollIntoView({block:'center',behavior:'smooth'});
    var num=r.querySelector('td.num').textContent.trim();
    hint.textContent='抽到例题 '+num+'：点击题目打开 PDF 对应页。';
  });
})();
</script>
'''
page = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>例题索引 · 电动力学</title>
<meta name="description" content="《电动力学》100 道例题索引：按章列出编号、题目、难度与 PDF 页码。">
<link rel="stylesheet" href="assets/site.css"></head><body>
<a class="skip-link" href="#main">跳转到主内容</a>
{nav}
<main id="main"><div class="wrap">
<div class="page-head"><p class="eyebrow">100 道 · 基础 / 提高 / 挑战</p><h1>例题索引</h1>
<p class="lede">按章列出全书例题。点题目或页码直接打开 PDF 对应页；难度标签与正文一致。</p>
<div class="filters">
  <input id="exSearch" type="search" placeholder="搜索题目，例如“偶极”“波导”“电容”" aria-label="搜索例题">
  <select id="exChapter" aria-label="按章筛选"><option value="all">全部章节</option>{chapter_options}</select>
  <div class="chips" role="group" aria-label="按难度筛选">
    <button class="chip is-on" data-diff="all">全部</button>
    <button class="chip" data-diff="基础">基础</button>
    <button class="chip" data-diff="提高">提高</button>
    <button class="chip" data-diff="挑战">挑战</button>
  </div>
  <div class="ex-random-row"><button id="exRandom" class="btn-random" type="button">随机抽一题</button><span id="exHint" class="ex-hint" aria-live="polite"></span></div>
</div></div>
<div class="card table-scroll"><table class="examples-table"><thead><tr><th>编号</th><th>题目</th><th>难度</th><th>页</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<p class="note">共 {total} 道例题。页码为 PDF 物理页，与阅读器页码一致。</p>
</div></main>
<footer class="site-footer"><div class="wrap">电动力学 · 第三版 {_ver} · 例题索引由 <code>scripts/export_examples.py</code> 生成</div></footer>
{script}</body></html>'''
(SITE / "examples.html").write_text(page, encoding="utf-8")
(SITE / "examples.html").write_text(page, encoding="utf-8")
(SITE / "examples.json").write_text(json.dumps({"total": total, "chapters": chapters}, ensure_ascii=False, indent=1), encoding="utf-8")
print("examples", total, "-> site/examples.html")
