# -*- coding: utf-8 -*-
"""块级解析：TeX 文件 → 节点树 → XHTML 片段。"""
from __future__ import annotations

import io
import json
import re
from html import unescape as html_unescape
from pathlib import Path

from convert import (LABELS, OUT, ROOT, SRC, expand_math, html_escape, inline, mathml)

FIGDATA: dict = {}


def load_figs() -> dict:
    opt = OUT / "figures_opt.json"
    p = opt if opt.is_file() else OUT / "figures.json"
    if not p.is_file():
        return {}
    rows = json.loads(io.open(p, encoding="utf-8").read())
    for r in rows:
        if "file" in r:
            r["png"] = r["file"]
    FIGDATA.update({r["id"]: r for r in rows})
    FIGDATA["_order"] = rows
    return FIGDATA


# ------------------------------------------------------------------ 工具


def strip_comments(s: str) -> str:
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == "\\" and i + 1 < n:
            out.append(s[i:i + 2])
            i += 2
            continue
        if c == "%":
            j = s.find("\n", i)
            if j < 0:
                break
            i = j + 1
            continue
        out.append(c)
        i += 1
    return "".join(out)


def read_group(s: str, i: int) -> tuple[str, int]:
    """s[i] == '{'，返回 (内容, 结束后位置)。"""
    depth = 0
    j = i
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
        j += 1
    return s[i + 1:], len(s)


def read_opt(s: str, i: int) -> tuple[str, int]:
    if i < len(s) and s[i] == "[":
        depth = 0
        j = i
        while j < len(s):
            if s[j] == "[":
                depth += 1
            elif s[j] == "]":
                depth -= 1
                if depth == 0:
                    return s[i + 1:j], j + 1
            j += 1
    return "", i


def find_env(s: str, env: str, start: int) -> tuple[str, int]:
    """从 start 起找 \\end{env}，返回 (内容, 结束位置)。支持同名嵌套。"""
    depth = 1
    i = start
    pat = re.compile(r"\\(begin|end)\{" + re.escape(env) + r"\}")
    while True:
        m = pat.search(s, i)
        if not m:
            return s[start:], len(s)
        if m.group(1) == "begin":
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                return s[start:m.start()], m.end()
        i = m.end()


def find_env_pid(s: str, env: str, start: int) -> tuple[str, int, int]:
    body, end = find_env(s, env, start)
    return body, end, start


# ------------------------------------------------------------------ 解析


HEADINGS = {"chapter": "h1", "section": "h2", "subsection": "h3", "subsubsection": "h4"}

BOXES = {
    "theorem": ("定理", "thm"), "definition": ("定义", "def"),
    "corollary": ("推论", "cor"), "example": ("例题", "exa"),
    "insight": ("洞见", "insight"), "warning": ("易错点", "warn"),
    "history": ("史话", "history"), "review": ("要点", "review"),
    "tip": ("提示", "tip"), "goal": ("本章目标", "goal"),
    "route": ("阅读路线", "route"), "summary": ("本章小结", "summary"),
    "checkpoint": ("即时检验", "checkpoint"), "miniquiz": ("随堂自测", "quiz"),
    "chapterreview": ("本章回顾", "creview"), "impEqbox": ("重点公式", "formula"),
    "series": ("丛书接口", "series"), "proof": ("证明", "proof"),
}

MATH_ENVS = {"equation", "equation*", "align", "align*", "gather", "gather*",
             "multline", "multline*", "eqnarray", "eqnarray*", "displaymath"}


def expand_inputs(text: str, depth: int = 0) -> str:
    """把 \\input{path} 递归内联（路径相对 src/）。"""
    if depth > 4 or "\\input{" not in text:
        return text

    def rep(m: re.Match) -> str:
        sub = SRC / (m.group(1) + ".tex")
        if sub.is_file():
            return strip_comments(io.open(sub, encoding="utf-8").read())
        return ""

    return expand_inputs(re.sub(r"\\input\{([^}]*)\}", rep, text), depth + 1)


def parse(src: str) -> list[dict]:
    nodes: list[dict] = []
    buf: list[str] = []
    i = 0
    n = len(src)

    def flush() -> None:
        text = "".join(buf).strip()
        buf.clear()
        if text:
            nodes.append({"kind": "para", "text": text})

    while i < n:
        if src[i] == "$" and src.startswith("$$", i):
            j = src.find("$$", i + 2)
            if j < 0:
                buf.append(src[i:])
                break
            flush()
            nodes.append({"kind": "math", "text": src[i + 2:j], "label": None})
            i = j + 2
            continue
        if src.startswith("\\[", i):
            j = src.find("\\]", i + 2)
            if j < 0:
                buf.append(src[i:])
                break
            flush()
            nodes.append({"kind": "math", "text": src[i + 2:j], "label": None})
            i = j + 2
            continue
        if src[i] == "\\":
            m = re.match(r"\\(chapter|section|subsection|subsubsection)(?![A-Za-z])(\*?)", src[i:])
            if m:
                name = m.group(1); starred = bool(m.group(2))
                i += len(m.group(0))
                _, i = read_opt(src, i)
                title, i = read_group(src, i) if i < n and src[i] == "{" else ("", i)
                label = ""
                mm = re.match(r"\s*\\label\{([^}]*)\}", src[i:])
                if mm:
                    label = mm.group(1)
                    i += mm.end()
                flush()
                nodes.append({"kind": "heading", "level": HEADINGS[name],
                              "text": title, "label": label, "name": name,
                              "starred": starred})
                continue
            m = re.match(r"\\input\{([^}]*)\}", src[i:])
            if m:
                sub = SRC / (m.group(1) + ".tex")
                if sub.is_file():
                    buf.append(strip_comments(io.open(sub, encoding="utf-8").read()))
                i += m.end()
                continue
            m = re.match(r"\\begin\{([^}]*)\}", src[i:])
            if m:
                env = m.group(1)
                i += m.end()
                opt, i = read_opt(src, i)
                args = []
                while i < n and src[i] == "{":
                    a, i = read_group(src, i)
                    args.append(a)
                body, i, pid = find_env_pid(src, env, i)
                flush()
                nodes.extend(env_node(env, opt, args, body, pid))
                continue
            buf.append(src[i])
            i += 1
            continue
        buf.append(src[i])
        i += 1
    flush()
    return nodes


def env_node(env: str, opt: str, args: list[str], body: str, pid: int | None = None) -> list[dict]:
    if env in MATH_ENVS:
        return [{"kind": "math", "text": body, "label": find_label(body), "env": env,
                 "pid": pid}]
    if env in ("itemize", "enumerate"):
        return [{"kind": "list", "ordered": env == "enumerate", "items": split_items(body),
                 "opt": opt, "env": env}]
    if env in ("figure", "figure*"):
        return [{"kind": "figure", "body": body, "pid": pid}]
    if env in ("table", "table*"):
        return [{"kind": "table", "body": body, "pid": pid}]
    if env in ("longtable", "tabular", "tabularx", "tabu"):
        return [{"kind": "tabular", "body": body, "env": env, "caption": "",
                 "label": find_label(body), "pid": pid}]
    if env == "description":
        return [{"kind": "desc", "items": split_items(body)}]
    if env in ("foldable", "ocg"):
        return [{"kind": "details", "title": "显示答案", "body": body}]
    if env in BOXES:
        fixed = {"goal": "本章目标", "route": "阅读路线", "summary": "本章小结",
                 "checkpoint": "即时检验", "miniquiz": "随堂自测",
                 "chapterreview": "本章回顾", "proof": "证明"}
        if env == "series":
            title = "丛书接口 · " + strip_tex(args[0]) if args else "丛书接口"
        elif env in fixed:
            title = fixed[env]
        else:
            title = strip_tex(args[0]) if args else ""
        return [{"kind": "box", "env": env, "title": title, "args": args,
                 "body": body, "pid": pid}]
    if env in ("center", "flushleft", "flushright", "small", "footnotesize",
               "quotation", "quote", "multicols", "multicols*"):
        return parse(body)
    return [{"kind": "box", "env": "plain", "title": "", "args": args, "body": body,
             "pid": pid}]

def strip_tex(s: str) -> str:
    """题名里的行内命令压成纯文本（标题不需要富文本）。"""
    s = re.sub(r"\\textbf\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\(emph|textit)\{([^{}]*)\}", r"\2", s)
    s = s.replace("$", "").replace("\\,", " ")
    return s.strip()


def find_label(body: str) -> str | None:
    m = re.search(r"\\label\{([^}]*)\}", body)
    return m.group(1) if m else None


def split_items(body: str) -> list[tuple[str, str]]:
    """把 \\item 序列切成 [(label, 内容)]。"""
    items: list[tuple[str, str]] = []
    cur: list[str] = []
    cur_label = ""
    i = 0
    while i < len(body):
        m = re.match(r"\\item\b", body[i:])
        if m:
            if cur:
                items.append((cur_label, "".join(cur).strip()))
            cur = []
            cur_label = ""
            i += m.end()
            _, i = read_opt(body, i)
            mm = re.match(r"\s*\\label\{([^}]*)\}", body[i:])
            if mm:
                cur_label = mm.group(1)
                i += mm.end()
            continue
        if body.startswith("\\begin{", i):
            mm = re.match(r"\\begin\{([^}]*)\}", body[i:])
            env = mm.group(1)
            _, end = find_env(body, env, i + mm.end())
            cur.append(body[i:end])
            i = end
            continue
        cur.append(body[i])
        i += 1
    if cur:
        items.append((cur_label, "".join(cur).strip()))
    return [(lab, txt) for lab, txt in items if txt]


# ------------------------------------------------------------------ 渲染

FIG_SEQ = {"n": 0}


def plain_of(html: str) -> str:
    """把行内 HTML 压成纯文本，用于 img alt。"""
    s = re.sub(r"<[^>]+>", "", html)
    s = html_unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def render_nodes(nodes: list[dict], ctx: dict) -> str:
    out = []
    for nd in nodes:
        k = nd["kind"]
        if k == "heading":
            lvl = nd["level"]
            label = nd.get("label") or ""
            anchor = nd.get("anchor") or (label.replace(":", "-") if label else "")
            hid = (' id="%s"' % anchor) if anchor else ""
            num = LABELS.get(label, "") if label else ""
            if num and label.startswith("ch:"):
                num = "第 %s 章" % num
            elif num and (label.startswith("ap:") or label.startswith("app:")):
                num = "附录 %s" % num
            elif not num and lvl == "h1" and ctx.get("appendix_letter"):
                num = "附录 %s" % ctx["appendix_letter"]
            number = ('<span class="secnum">%s</span>' % html_escape(num)) if num else ""
            cls = "chapter" if lvl == "h1" else "section"
            raw = inline(nd["text"], ctx)
            out.append(f'<{lvl}{hid} class="{cls}">{number}{raw}</{lvl}>')
        elif k == "para":
            html = inline(nd["text"], ctx).strip()
            if not html:
                pass
            elif html.startswith(("<blockquote", "<p class=\"chapterlead\"", "<div", "<figure", "<table", "<details")):
                out.append(html)
            else:
                out.append(f"<p>{html}</p>")
        elif k == "math":
            label = nd.get("label")
            num = LABELS.get(label, "") if label else ""
            body = mathml(nd["text"])
            eqtxt = ('<span class="eqno">（%s）</span>' % html_escape(num)) if num else ""
            anchor = (' id="%s"' % label.replace(":", "-")) if label else ""
            out.append(f'<div class="equation"{anchor}>{body}{eqtxt}</div>')
        elif k == "list":
            tag = "ol" if nd["ordered"] else "ul"
            opt = nd.get("opt", "")
            start = 1
            m = re.search(r"start\s*=\s*(\d+)", opt)
            if m: start = int(m.group(1))
            cls = ""
            m = re.search(r"label\s*=\s*\\textbf\{([A-Za-z]+)\\arabic\*\}", opt)
            if m:
                cls = "ex-" + m.group(1).lower()
            attr = f' class="{cls}"' if cls else ""
            sat = f' start="{start}"' if start != 1 else ""
            items = []
            for lab, it in nd["items"]:
                sub = render_nodes(parse(it), ctx)
                aid = (' id="%s"' % lab.replace(":", "-")) if lab else ""
                items.append(f"<li{aid}>{sub}</li>")
            out.append(f"<{tag}{attr}{sat}>{''.join(items)}</{tag}>")
        elif k == "desc":
            parts = []
            for lab, it in nd["items"]:
                parts.append("<dt>%s</dt><dd>%s</dd>" % (inline(lab, ctx), render_nodes(parse(it), ctx)))
            out.append("<dl class=\"desc\">%s</dl>" % "".join(parts))
        elif k == "details":
            out.append('<details class="answers"><summary>%s</summary>%s</details>'
                       % (inline(nd.get("title", "显示答案"), ctx),
                          render_nodes(parse(nd["body"]), ctx)))
        elif k == "box":
            head, cls = BOXES.get(nd["env"], (nd["env"], "plain"))
            title = nd["title"]
            head_html = (f'<p class="box-title">{inline(title, ctx)}</p>' if title else "")
            inner = render_nodes(parse(nd["body"]), ctx) if nd.get("body") else ""
            out.append(f'<div class="box box-{cls}">{head_html}{inner}</div>')
        elif k == "figure":
            out.append(render_figure(nd["body"], ctx))
        elif k == "table":
            out.append(render_table(nd["body"], ctx))
        elif k == "tabular":
            out.append(render_tabular(nd["body"], ctx, caption=nd.get("caption", ""),
                                      label=nd.get("label")))
    return "\n".join(out)

def render_figure(body: str, ctx: dict) -> str:
    FIG_SEQ["n"] += 1
    idx = FIG_SEQ["n"]
    fig = FIGDATA.get(f"fig-{idx:03d}")
    cap = ""
    m = re.search(r"\\caption\s*\{", body)
    if m:
        cap, _ = read_group(body, m.end() - 1)
    label = find_label(body)
    num = LABELS.get(label, "") if label else ""
    caphtml = inline(cap, ctx)
    if fig is None:
        return f'<div class="figure missing">（图 {idx} 未渲染）<p>{caphtml}</p></div>'
    capt = (f'<figcaption><span class="fignum">图 {html_escape(num)}</span> {caphtml}</figcaption>'
            if num else f"<figcaption>{caphtml}</figcaption>")
    alt = html_escape(plain_of(caphtml)).replace('"', "&quot;")
    fid = label.replace(":", "-") if label else "fig-%03d" % idx
    return (f'<figure id="{fid}"><img src="../figures/{fig["png"]}" alt="{alt}"'
            f' width="{fig["w"]}" height="{fig["h"]}"/>{capt}</figure>')


def render_table(body: str, ctx: dict) -> str:
    cap = ""
    m = re.search(r"\\caption\s*\{", body)
    if m:
        cap, _ = read_group(body, m.end() - 1)
    label = find_label(body)
    mm = re.search(r"\\begin\{(longtable|tabular|tabularx|tabu)\}", body)
    if mm:
        env = mm.group(1)
        start = mm.end()
        _, start2 = read_opt(body, start)
        rest = body[start2:]
        if env != "longtable":
            # tabular 的列格式参数 {..}
            rest = rest.lstrip()
            if rest.startswith("{"):
                _, start2 = read_group(body, start2)
                rest = body[start2:]
        inner, _ = find_env(rest, env, 0)
        return render_tabular(inner, ctx, caption=cap, label=label, env=env)
    return f'<div class="table missing">{inline(cap, ctx)}</div>'


def split_top(s: str, sep: str) -> list[str]:
    r"""按顶层分隔符切分：忽略花括号、$...$、\begin...\end 内部。"""
    out = []; cur = []; depth = 0; env = 0; math = False; i = 0
    while i < len(s):
        if sep == s[i] and depth == 0 and env == 0 and not math:
            out.append("".join(cur)); cur = []; i += len(sep); continue
        if s[i] == "\\" and i + 1 < len(s):
            two = s[i:i + 2]
            if two == sep and depth == 0 and env == 0 and not math:
                out.append("".join(cur)); cur = []; i += 2; continue
            cur.append(two); i += 2; continue
        if s[i] == "$":
            math = not math; cur.append("$"); i += 1; continue
        m = re.match(r"\\(begin|end)\{([^}]*)\}", s[i:])
        if m:
            env += 1 if m.group(1) == "begin" else -1
            cur.append(m.group(0)); i += m.end(); continue
        if not math:
            if s[i] == "{": depth += 1
            elif s[i] == "}": depth = max(0, depth - 1)
        cur.append(s[i]); i += 1
    out.append("".join(cur))
    return out


def _rows_of(src: str, ctx: dict) -> list[str]:
    """把一段 tabular 主体切成 <tr>。"""
    keep = []
    for ln in src.split("\n"):
        t = ln.strip()
        if not t:
            continue
        if re.match(r"\\(toprule|midrule|bottomrule|hline|cmidrule|addlinespace|endhead|"
                    r"endfirsthead|endfoot|endlastfoot|caption|label)", t):
            continue
        keep.append(t)
    joined = "\n".join(keep)
    rows = []
    for r in split_top(joined, "\\\\"):
        r = r.strip()
        if not r:
            continue
        r = re.sub(r"\\(midrule|toprule|bottomrule|hline|addlinespace)(\([^)]*\))?(\{[^}]*\})?",
                   "", r)
        cells = [c.strip() for c in split_top(r, "&")]
        if not any(cells):
            continue
        tag = "th" if all(("textbf" in c or not c) for c in cells) else "td"
        tds = "".join(f"<{tag}>{inline(c, ctx)}</{tag}>" for c in cells)
        rows.append(f"<tr>{tds}</tr>")
    return rows


def render_tabular(body: str, ctx: dict, caption: str = "", label: str | None = None,
                   env: str = "tabular") -> str:
    has_long = "\\endhead" in body
    if has_long:
        head_src = body.split("\\endfirsthead")[0] if "\\endfirsthead" in body else ""
        data_src = body.split("\\endhead", 1)[1]
        if "\\endlastfoot" in data_src:
            pass
        elif "\\endfoot" in data_src:
            data_src = data_src.split("\\endfoot", 1)[1]
    else:
        head_src = ""
        data_src = body

    head_rows = _rows_of(head_src, ctx) if has_long else []
    data_rows = _rows_of(data_src, ctx)
    if not data_rows and not head_rows:
        return ""
    if not head_rows and data_rows:
        if "<th>" in data_rows[0]:
            head_rows, data_rows = [data_rows[0]], data_rows[1:]
    num = LABELS.get(label, "") if label else ""
    capt = ""
    if caption:
        caphtml = inline(caption, ctx)
        capt = (f'<caption><span class="tabnum">表 {html_escape(num)}</span> {caphtml}</caption>'
                if num else f"<caption>{caphtml}</caption>")
    lid = (' id="%s"' % label.replace(":", "-")) if label else ""
    thead = f"<thead>{''.join(head_rows)}</thead>" if head_rows else ""
    return f'<table class="tbl"{lid}>{capt}{thead}<tbody>{"".join(data_rows)}</tbody></table>'
