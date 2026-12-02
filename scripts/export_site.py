#!/usr/bin/env python3
"""Export site/book-data.js from the built PDF outline + build stats.

Titles/pages come from the PDF outline (the same navigation readers see),
so the site cannot drift from the product. Example counts come from the
chapter sources; all other facts come from build/report.json.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
STY = ROOT / "src" / "electrodynamics.sty"
VERSION = re.search(r"\\newcommand\{\\bookversion\}\{([^}]+)\}", STY.read_text(encoding="utf-8")).group(1)
PDF = ROOT / "pdf" / f"电动力学_v{VERSION}.pdf"
OUT = ROOT / "site" / "book-data.js"
REPORT = ROOT / "build" / "report.json"

FRONT = {"前言", "丛书地图", "三条阅读路线", "符号说明", "全书高频公式速查表"}
PART = re.compile(r"^第[一二三四五六七八九十]+编\s")
CHAPTER = re.compile(r"^(\d+|[A-J])\s+(.+)$")
SECTION = re.compile(r"^(\d+\.\d+|[A-J]\.\d+)\s+(.+)$")


def example_count(rel: str) -> int:
    text = (ROOT / rel).read_text(encoding="utf-8")
    return len(re.findall(r"\\begin\{example\}", text))


def tip_count() -> int:
    return sum(len(re.findall(r"\\begin\{tip\}", p.read_text(encoding="utf-8")))
               for p in (ROOT / "src" / "chapters").glob("ch*.tex"))


def main() -> None:
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    doc = pymupdf.open(PDF)
    chapters: list[dict] = []
    current: dict | None = None

    for level, title, page in doc.get_toc():
        title = title.strip()
        if PART.match(title):
            current = None
            continue
        if title in FRONT:
            current = {"title": title, "page": page, "sections": [],
                       "kind": "front", "examples": [], "counts": {}}
            chapters.append(current)
            continue
        m = CHAPTER.match(title)
        if m and (level <= 2):
            num, name = m.groups()
            is_app = num.isalpha()
            current = {
                "title": name, "page": page, "sections": [],
                "kind": "appendix" if is_app else "chapter",
                "examples": [], "counts": {},
            }
            if is_app:
                current["letter"] = num
            else:
                current["number"] = int(num)
            chapters.append(current)
            continue
        m = SECTION.match(title)
        if m and current is not None:
            current["sections"].append({"title": title, "page": page})

    for c in chapters:
        if c["kind"] == "chapter":
            c["examples"] = [{}] * example_count(f"src/chapters/ch{c['number']:02d}.tex")
        elif c["kind"] == "appendix":
            c["examples"] = [{}] * example_count(f"src/appendices/ap{c['letter']}.tex")

    facts = {
        "pages": report["pages"],
        "chapters": report["chapters"],
        "appendices": report["appendices"],
        "examples": report["examples"],
        "theorems": report["theorems"],
        "definitions": report["definitions"],
        "insights": report["insights"],
        "warnings": report["warnings"],
        "tips": tip_count(),
        "version": f"v{VERSION}",
    }
    payload = {"facts": facts, "chapters": chapters}
    OUT.write_text(
        "/* 自动生成 —— 请勿手改。\n"
        f"   数据源：pdf/电动力学_v{VERSION}.pdf 书签 + build/report.json。\n"
        "   重新生成：python3 scripts/export_site.py */\n"
        "window.BOOK = " + json.dumps(payload, ensure_ascii=False, indent=1) + ";\n",
        encoding="utf-8",
    )
    print(f"site data: {len(chapters)} parts, {sum(len(c['sections']) for c in chapters)} sections, "
          f"{facts['examples']} examples -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
