#!/usr/bin/env python3
"""Generate a pinyin-sorted .idx for makeindex.

makeindex sorts by byte order, which puts Chinese entries in Unicode order.
We prepend a zero-padded rank (from glibc's zh_CN pinyin collation) to every
top-level term and subterm:  T0001@term!S0002@sub.  makeindex then emits the
actual text after '@' in pinyin order, while keeping its usual grouping,
subitem and page-range handling.
"""
from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IDX = ROOT / "src" / "main.idx"
OUT = ROOT / "src" / "main.pinyin.idx"
ENTRY = re.compile(r"\\indexentry\{(.*?)\}\{([^{}]*)\}")


def pinyin_order(items: list[str]) -> list[str]:
    """Sort unique strings with the system's zh_CN pinyin collation."""
    unique = list(dict.fromkeys(items))
    if not unique:
        return []
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as fh:
        fh.write("\n".join(unique) + "\n")
        path = fh.name
    try:
        out = subprocess.run(
            ["sort"], input=Path(path).read_text(encoding="utf-8"),
            text=True, capture_output=True, check=True,
            env={"LC_ALL": "zh_CN.UTF-8", "PATH": "/usr/bin:/bin"},
        ).stdout
    finally:
        Path(path).unlink(missing_ok=True)
    ordered = [line for line in out.splitlines() if line]
    if len(ordered) != len(unique):
        raise RuntimeError(f"sort lost lines: {len(unique)} -> {len(ordered)}")
    return ordered


def main() -> None:
    text = IDX.read_text(encoding="utf-8")
    records = [(m.group(1), m.group(2)) for m in ENTRY.finditer(text)]
    keys = [k.split("|", 1)[0] for k, _ in records]

    tops = [k.split("!", 1)[0] for k in keys]
    subs = [k.split("!", 1)[1] for k in keys if "!" in k]
    top_rank = {t: i + 1 for i, t in enumerate(pinyin_order(tops))}
    sub_rank = {s: i + 1 for i, s in enumerate(pinyin_order(subs))}

    lines = []
    for key, page in records:
        actual, sep, enc = key.partition("|")
        parts = actual.split("!")
        top = parts[0]
        out = f"T{top_rank[top]:04d}@{top}"
        if len(parts) == 2:
            sub = parts[1]
            out += f"!S{sub_rank[sub]:04d}@{sub}"
        elif len(parts) > 2:
            raise ValueError(f"nested index entry not supported: {key}")
        if sep:
            out += "|" + enc
        lines.append(f"\\indexentry{{{out}}}{{{page}}}")

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"pinyin idx: {len(lines)} entries, {len(top_rank)} top terms, "
          f"{len(sub_rank)} subterms -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
