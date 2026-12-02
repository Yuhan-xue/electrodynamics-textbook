# -*- coding: utf-8 -*-
"""《电动力学》LaTeX → EPUB3：行内命令、数学宏、aux 编号。"""
from __future__ import annotations
import io, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
OUT = ROOT / "epub" / ".work"

ORDER = """frontmatter/preface frontmatter/series-map frontmatter/reading-routes
frontmatter/notation frontmatter/formula-map
chapters/ch01 chapters/ch02 chapters/ch03 chapters/ch04 chapters/ch05
chapters/ch06 chapters/ch07 chapters/ch08 chapters/ch09 chapters/ch10
appendices/apA appendices/apB appendices/apC appendices/apD appendices/apE
appendices/apF appendices/apG appendices/apH appendices/apI appendices/apJ""".split()

PREFIX = {"ch": "第 {} 章", "sec": "§{}", "subsec": "§{}", "fig": "图 {}", "tab": "表 {}",
          "eq": "式 ({})", "thm": "定理 {}", "def": "定义 {}", "cor": "推论 {}",
          "ex": "例题 {}", "ins": "洞见 {}", "warn": "误区 {}", "hist": "史话 {}",
          "rev": "要点 {}", "tip": "提示 {}", "ap": "附录 {}"}


def load_labels() -> dict[str, str]:
    p = ROOT / "src" / "main.aux"
    lab: dict[str, str] = {}
    if not p.is_file():
        return lab
    text = io.open(p, encoding="utf-8", errors="replace").read()
    for m in re.finditer(r"\\newlabel\{([^}]*)\}\{\{([^}]*)\}", text):
        name, num = m.group(1), m.group(2)
        if name.endswith("@cref") or "\\" in num:
            continue
        lab[name] = num.strip()
    return lab


LABELS = load_labels()


def ref_text(names: str) -> str:
    parts = []
    for raw in names.split(","):
        name = raw.strip()
        if not name:
            continue
        num = LABELS.get(name)
        kind = name.split(":", 1)[0] if ":" in name else ""
        if num is None:
            parts.append("（未编号）")
            continue
        parts.append(PREFIX.get(kind, "{}").format(num))
    return "、".join(parts)


def html_escape(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _read_braces(s: str, i: int) -> tuple[str, int]:
    depth = 0; j = i
    while j < len(s):
        c = s[j]
        if c == "\\": j += 2; continue
        if c == "{": depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0: return s[i + 1:j], j + 1
        j += 1
    return s[i + 1:], len(s)


def _read_opt(s: str, i: int) -> tuple[str, int]:
    if i < len(s) and s[i] == "[":
        depth = 0; j = i
        while j < len(s):
            if s[j] == "[": depth += 1
            elif s[j] == "]":
                depth -= 1
                if depth == 0: return s[i + 1:j], j + 1
            j += 1
    return "", i


def _read_opt2(s: str, i: int) -> tuple[str, int]:
    return _read_opt(s, i)


def _strip_textcolor(s: str) -> str:
    # \textcolor{name}{content}，content 可能含嵌套花括号
    out = []; i = 0
    while i < len(s):
        m = re.match(r"\\textcolor\{[^{}]*\}\{", s[i:])
        if m:
            start = i + m.end() - 1
            inner, pos = _read_braces(s, start)
            out.append(inner); i = pos
            continue
        out.append(s[i]); i += 1
    return "".join(out)


MATH_MACROS = {
    "diff": (0, r"\mathrm{d}"), "dd": (0, r"\mathrm{d}"),
    "ii": (0, r"\mathrm{i}"), "ee": (0, r"\mathrm{e}"),
    "eps": (0, r"\varepsilon"), "vac": (0, r"\varepsilon_0"), "muz": (0, r"\mu_0"),
    "grad": (0, r"\nabla"), "curl": (0, r"\nabla\times"),
    "divg": (0, r"\nabla\cdot"), "lap": (0, r"\nabla^2"),
    "vect": (1, r"\mathbf{#1}"), "unitvec": (1, r"\hat{\mathbf{#1}}"),
    "cm": (0, r"\mathrm{cm}"), "mm": (0, r"\mathrm{mm}"), "nm": (0, r"\mathrm{nm}"),
    "m": (0, r"\mathrm{m}"), "km": (0, r"\mathrm{km}"), "GHz": (0, r"\mathrm{GHz}"),
    "MHz": (0, r"\mathrm{MHz}"), "kHz": (0, r"\mathrm{kHz}"), "eV": (0, r"\mathrm{eV}"),
    "keV": (0, r"\mathrm{keV}"), "MeV": (0, r"\mathrm{MeV}"), "TeV": (0, r"\mathrm{TeV}"),
    "vecE": (0, r"\mathbf{E}"), "vecB": (0, r"\mathbf{B}"), "vecD": (0, r"\mathbf{D}"),
    "vecH": (0, r"\mathbf{H}"), "vecM": (0, r"\mathbf{M}"), "vecP": (0, r"\mathbf{P}"),
    "vecS": (0, r"\mathbf{S}"), "vecJ": (0, r"\mathbf{j}"), "vecK": (0, r"\mathbf{k}"),
    "vecA": (0, r"\mathbf{A}"), "vecr": (0, r"\mathbf{r}"), "veck": (0, r"\mathbf{k}"),
    "vecp": (0, r"\mathbf{p}"), "vecm": (0, r"\mathbf{m}"), "vecn": (0, r"\mathbf{n}"),
    "vecv": (0, r"\mathbf{v}"), "vecF": (0, r"\mathbf{F}"),
}


def _expand_macros(s: str) -> str:
    for _ in range(8):
        out = []; i = 0; changed = False
        while i < len(s):
            m = re.match(r"\\([A-Za-z]+)", s[i:])
            if not m or m.group(1) not in MATH_MACROS:
                out.append(s[i]); i += 1; continue
            name = m.group(1); nargs, tmpl = MATH_MACROS[name]
            j = i + len(m.group(0)); args = []
            for _k in range(nargs):
                while j < len(s) and s[j] == " ": j += 1
                if j < len(s) and s[j] == "{":
                    a, j = _read_braces(s, j); args.append(a)
                else:
                    args.append("")
            body = tmpl
            for k, a in enumerate(args, 1):
                body = body.replace("#%d" % k, a)
            out.append(body); i = j; changed = True
        s = "".join(out)
        if not changed: break
    return s


def expand_math(s: str) -> str:
    s = _strip_textcolor(s)
    s = s.replace(r'\ensuremath{', '{')
    s = s.replace(r'\char"3A9', r'\Omega')
    s = s.replace(r'\qedhere', '')
    s = re.sub(r"\\rm\b", r"\\mathrm", s)
    s = _expand_macros(s)
    s = re.sub(r"\\label\{[^}]*\}", "", s)
    s = re.sub(r"\\(?:nonumber|notag|displaystyle|textstyle|scriptstyle|limits|nolimits)\b", "", s)
    s = re.sub(r"\\(?:left|right|bigl|bigr|Bigl|Bigr|biggl|biggr|Biggl|Biggr)\b", "", s)
    # SI / si
    NB = r"((?:[^{}]|\{[^{}]*\})*)"
    s = re.sub(r"\\SI\s*\{" + NB + r"\}\s*\{" + NB + r"\}",
               lambda m: r"{%s}\,\mathrm{%s}" % (m.group(1), m.group(2)), s)
    s = re.sub(r"\\si\s*\{" + NB + r"\}", lambda m: r"\mathrm{%s}" % m.group(1), s)
    # 常用文本命令在数学里保留
    s = s.replace("\\text{", "\\text{")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def plain_math(tex: str) -> str:
    s = expand_math(tex)
    for _ in range(3):
        s = re.sub(r"\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"(\1)/(\2)", s)
    s = re.sub(r"\\sqrt\s*\{([^{}]*)\}", r"√(\1)", s)
    for a, b in [(r"\\times", "×"), (r"\\cdot", "·"), (r"\\pm", "±"), (r"\\approx", "≈"),
                 (r"\\neq", "≠"), (r"\\leq?", "≤"), (r"\\geq?", "≥"), (r"\\to\b", "→"),
                 (r"\\infty", "∞"), (r"\\partial", "∂"), (r"\\nabla", "∇")]:
        s = re.sub(a, b, s)
    s = re.sub(r"\\mathrm\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\mathbf\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\text\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\[a-zA-Z]+\s*", "", s)
    s = s.replace("{", "").replace("}", "")
    return html_escape(re.sub(r"\s+", " ", s).strip())


def mathml(tex: str) -> str:
    from latex2mathml import converter as conv
    body = expand_math(tex)
    flat = re.sub(r"\\text\{([^{}]*)\}", r"\1", body).replace("$", "").replace("\\$", "")
    attempts = [body, flat]
    if "&" in body and "\\begin{aligned}" not in body and "\\begin{align" not in body:
        attempts += ["\\begin{aligned}" + x + "\\end{aligned}" for x in (body, flat)]
    m = re.match(r"\\begin\{align\*?\}(.*?)\\end\{align\*?\}$", body, re.S)
    if m:
        attempts.append("\\begin{aligned}" + m.group(1) + "\\end{aligned}")
    for attempt in attempts:
        try:
            out = conv.convert(attempt, display="inline")
            if "<math" in out and not re.search(r"\\[a-zA-Z]", out):
                return out
        except Exception:
            pass
    return '<span class="math-raw">%s</span>' % plain_math(tex)


def inline(text: str, ctx: dict) -> str:
    out = []; i = 0; n = len(text)
    while i < n:
        c = text[i]
        if c == "$":
            j = i + 1; depth = 0
            while j < n:
                if text[j] == "\\": j += 2; continue
                if text[j] == "{": depth += 1
                elif text[j] == "}": depth -= 1
                elif text[j] == "$" and depth <= 0: break
                j += 1
            out.append('<span class="math">%s</span>' % mathml(text[i + 1:j]))
            i = j + 1; continue
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+)\*?", text[i:])
            if not m:
                ch = text[i + 1:i + 2]
                if ch in "{}%&_#$": out.append(ch if ch != "{" else "")
                elif ch == "\\": out.append("<br/>")
                elif ch in ",;: ": out.append(" ")
                i += 2; continue
            name = m.group(1); i += len(m.group(0))
            if name == "verb":
                if i < n:
                    delim = text[i]; j = text.find(delim, i + 1)
                    if j < 0: j = n
                    out.append('<code class="verb">%s</code>' % html_escape(text[i + 1:j]))
                    i = j + 1
                continue
            # optional arg
            while i < n and text[i] == "[":
                _, i = _read_opt(text, i)
            args = []
            while i < n and text[i] == "{":
                a, i = _read_braces(text, i); args.append(a)
            out.append(CMD_HANDLERS.get(name, cmd_default)(name, args, ctx))
            continue
        if c in "{}": i += 1; continue
        if c == "~": out.append("\u00a0"); i += 1; continue
        if text.startswith("---", i): out.append("—"); i += 3; continue
        if text.startswith("--", i): out.append("–"); i += 2; continue
        out.append(html_escape(c)); i += 1
    return "".join(out)


def cmd_default(name: str, args: list[str], ctx: dict) -> str:
    ctx.setdefault("leftover", set()).add(name)
    if args:
        return "".join(inline(a, ctx) for a in args)
    return ""


def _fmt(name, args, ctx, tag):
    inner = "".join(inline(a, ctx) for a in args)
    return f"<{tag}>{inner}</{tag}>"


def _math_macro(tex):
    return '<span class="math">%s</span>' % mathml(tex)


CMD_HANDLERS = {
    "textbf": lambda n, a, c: _fmt(n, a, c, "strong"),
    "emph": lambda n, a, c: _fmt(n, a, c, "em"),
    "textit": lambda n, a, c: _fmt(n, a, c, "em"),
    "textsl": lambda n, a, c: _fmt(n, a, c, "em"),
    "texttt": lambda n, a, c: _fmt(n, a, c, "code"),
    "textsc": lambda n, a, c: _fmt(n, a, c, "span"),
    "underline": lambda n, a, c: _fmt(n, a, c, "u"),
    "mbox": lambda n, a, c: _fmt(n, a, c, "span"),
    "text": lambda n, a, c: _fmt(n, a, c, "span"),
    "textrm": lambda n, a, c: _fmt(n, a, c, "span"),
    "textsf": lambda n, a, c: _fmt(n, a, c, "span"),
    "textsuperscript": lambda n, a, c: "<sup>" + inline(a[0], c) + "</sup>" if a else "",
    "textsubscript": lambda n, a, c: "<sub>" + inline(a[0], c) + "</sub>" if a else "",
    "cref": lambda n, a, c: ref_text(a[0]) if a else "",
    "Cref": lambda n, a, c: ref_text(a[0]) if a else "",
    "ref": lambda n, a, c: LABELS.get(a[0].strip(), "?") if a else "",
    "eqref": lambda n, a, c: "（%s）" % LABELS.get(a[0].strip(), "?") if a else "",
    "pageref": lambda n, a, c: "",
    "label": lambda n, a, c: "",
    "index": lambda n, a, c: "",
    "footnote": lambda n, a, c: ('<span class="fn">〔注：%s〕</span>' % inline(a[0], c)) if a else "",
    "url": lambda n, a, c: '<span class="url">%s</span>' % html_escape(a[0]) if a else "",
    "href": lambda n, a, c: '<a href="%s">%s</a>' % (html_escape(a[0]), inline(a[1], c) if len(a) > 1 else a[0]) if a else "",
    "SI": lambda n, a, c: _math_macro("\\SI{%s}{%s}" % (a[0], a[1])) if len(a) > 1 else "",
    "si": lambda n, a, c: _math_macro("\\si{%s}" % a[0]) if a else "",
    "diffTag": lambda n, a, c: '<span class="tag tag-%s">%s</span>' % (
        {"基础": "basic", "提高": "adv", "挑战": "chal"}.get(a[0].strip() if a else "", "basic"),
        inline(a[0], c) if a else ""),
    "difficulty": lambda n, a, c: "",
    "chapterlead": lambda n, a, c: '<p class="chapterlead">%s</p>' % inline(a[0], c) if a else "",
    "epigraph": lambda n, a, c: ('<blockquote class="epigraph"><p>%s</p><cite>%s</cite></blockquote>'
                                  % (inline(a[0], c), inline(a[1], c) if len(a) > 1 else "")) if a else "",
    "toggleButton": lambda n, a, c: "",
    "vecE": lambda n, a, c: _math_macro("\\vecE"), "vecB": lambda n, a, c: _math_macro("\\vecB"),
    "vecD": lambda n, a, c: _math_macro("\\vecD"), "vecH": lambda n, a, c: _math_macro("\\vecH"),
    "vecM": lambda n, a, c: _math_macro("\\vecM"), "vecP": lambda n, a, c: _math_macro("\\vecP"),
    "vecS": lambda n, a, c: _math_macro("\\vecS"), "vecJ": lambda n, a, c: _math_macro("\\vecJ"),
    "vecK": lambda n, a, c: _math_macro("\\vecK"), "vecA": lambda n, a, c: _math_macro("\\vecA"),
    "vecr": lambda n, a, c: _math_macro("\\vecr"), "veck": lambda n, a, c: _math_macro("\\veck"),
    "vecp": lambda n, a, c: _math_macro("\\vecp"), "vecm": lambda n, a, c: _math_macro("\\vecm"),
    "vecn": lambda n, a, c: _math_macro("\\vecn"), "vecv": lambda n, a, c: _math_macro("\\vecv"),
    "vecF": lambda n, a, c: _math_macro("\\vecF"),
    "vect": lambda n, a, c: _math_macro("\\vect{%s}" % a[0]) if a else "",
    "unitvec": lambda n, a, c: _math_macro("\\unitvec{%s}" % a[0]) if a else "",
    "grad": lambda n, a, c: _math_macro("\\grad"), "curl": lambda n, a, c: _math_macro("\\curl"),
    "divg": lambda n, a, c: _math_macro("\\divg"), "lap": lambda n, a, c: _math_macro("\\lap"),
    "diff": lambda n, a, c: _math_macro("\\diff"), "dd": lambda n, a, c: _math_macro("\\dd"),
    "ii": lambda n, a, c: _math_macro("\\ii"), "ee": lambda n, a, c: _math_macro("\\ee"),
    "eps": lambda n, a, c: _math_macro("\\eps"), "vac": lambda n, a, c: _math_macro("\\vac"),
    "muz": lambda n, a, c: _math_macro("\\muz"),
    "LaTeX": lambda n, a, c: "LaTeX", "TeX": lambda n, a, c: "TeX",
    "ldots": lambda n, a, c: "…", "dots": lambda n, a, c: "…",
    "textbackslash": lambda n, a, c: "\\", "SS": lambda n, a, c: "§",
    "percent": lambda n, a, c: "%", "copyright": lambda n, a, c: "©",
    "Omega": lambda n, a, c: "Ω", "ohm": lambda n, a, c: "Ω",
    "mathrm": lambda n, a, c: inline(a[0], c) if a else "",
    "mathbf": lambda n, a, c: inline(a[0], c) if a else "",
    "mathit": lambda n, a, c: inline(a[0], c) if a else "",
    "frac": lambda n, a, c: _math_macro("\\frac{%s}{%s}" % (a[0], a[1])) if len(a) > 1 else "",
    "ensuremath": lambda n, a, c: _math_macro(a[0]) if a else "",
    "multicolumn": lambda n, a, c: inline(a[2], c) if len(a) > 2 else "",
    "multirow": lambda n, a, c: inline(a[2], c) if len(a) > 2 else "",
    "rule": lambda n, a, c: "", "setlength": lambda n, a, c: "",
    "renewcommand": lambda n, a, c: "", "hypertarget": lambda n, a, c: "",
    "checkmark": lambda n, a, c: "✓", "textwidth": lambda n, a, c: "",
    "tcblower": lambda n, a, c: "", "neq": lambda n, a, c: "≠",
    "partial": lambda n, a, c: "∂", "rho": lambda n, a, c: "ρ",
    "pi": lambda n, a, c: "π", "delta": lambda n, a, c: "δ",
    "cdot": lambda n, a, c: "·", "to": lambda n, a, c: "→",
    "leftskip": lambda n, a, c: "", "rightskip": lambda n, a, c: "",
    "parfillskip": lambda n, a, c: "", "baselineskip": lambda n, a, c: "",
    "arraystretch": lambda n, a, c: "", "tabcolsep": lambda n, a, c: "",
    "footnotesize": lambda n, a, c: "", "smallskip": lambda n, a, c: "",
    "sloppy": lambda n, a, c: "", "relax": lambda n, a, c: "",
    "end": lambda n, a, c: "", "begingroup": lambda n, a, c: "",
    "endgroup": lambda n, a, c: "", "enlargethispage": lambda n, a, c: "",
    "ignorespaces": lambda n, a, c: "", "qedsymbol": lambda n, a, c: "",
    "Crefformat": lambda n, a, c: "", "crefformat": lambda n, a, c: "",
    "crefname": lambda n, a, c: "", "crefalias": lambda n, a, c: "",
    "crefmultiformat": lambda n, a, c: "", "crefrangeformat": lambda n, a, c: "",
    "labelcref": lambda n, a, c: "",
    "paragraph": lambda n, a, c: "<strong>%s</strong>" % inline(a[0], c) if a else "",
    "par": lambda n, a, c: "", "noindent": lambda n, a, c: "",
    "qedhere": lambda n, a, c: "", "S": lambda n, a, c: "§",
    "texorpdfstring": lambda n, a, c: inline(a[1], c) if len(a) > 1 else "",
    "centering": lambda n, a, c: "", "newline": lambda n, a, c: "<br/>",
    "quad": lambda n, a, c: " ", "qquad": lambda n, a, c: " ",
    "enspace": lambda n, a, c: " ", "hspace": lambda n, a, c: "",
    "vspace": lambda n, a, c: "", "medskip": lambda n, a, c: "",
    "allowbreak": lambda n, a, c: "", "itshape": lambda n, a, c: "",
    "songti": lambda n, a, c: "", "small": lambda n, a, c: "",
    "z": lambda n, a, c: _math_macro("\\zeta"),
    "abs": lambda n, a, c: _math_macro("\\left|%s\\right|" % a[0]) if a else "",
    "textcolor": lambda n, a, c: inline(a[1], c) if len(a) > 1 else "",
    "color": lambda n, a, c: "",
    "clearpage": lambda n, a, c: "", "newpage": lambda n, a, c: "",
    "phantomsection": lambda n, a, c: "", "addcontentsline": lambda n, a, c: "",
    "markboth": lambda n, a, c: "", "frontmatter": lambda n, a, c: "",
    "mainmatter": lambda n, a, c: "", "backmatter": lambda n, a, c: "",
    "pagenumbering": lambda n, a, c: "", "setcounter": lambda n, a, c: "",
    "vfill": lambda n, a, c: "", "hfill": lambda n, a, c: "",
    "tableofcontents": lambda n, a, c: "", "printindex": lambda n, a, c: "",
}
