#!/usr/bin/env python3
"""文风与结构不变量检查：改写前后章节结构必须一致，禁用脚手架句不得回潮。"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = json.loads((ROOT / "docs" / "voice-baseline.json").read_text(encoding="utf-8"))
BANNED = [
    "本章将", "本节将", "综上所述", "总而言之", "由此可见",
    "值得注意的是", "需要指出的是", "让我们", "我们可以看到",
    "众所周知", "显而易见", "事实上",
]

def count(pattern, text):
    return len(re.findall(pattern, text))

def main():
    fails, warns = [], []
    total_you = total_we = 0
    for name, base in BASE.items():
        p = ROOT / "src" / "chapters" / name
        s = p.read_text(encoding="utf-8")
        for key, pat in [
            ("labels", r"\\label\{"),
            ("crefs", r"\\cref\{|\\eqref\{"),
            ("equations", r"\\begin\{equation\}|\\begin\{align\}"),
            ("index", r"\\index\{"),
            ("tikz", r"\\begin\{tikzpicture\}"),
            ("examples", r"\\begin\{example\}"),
        ]:
            got = count(pat, s)
            if got != base[key]:
                (warns if key == "crefs" else fails).append(
                    f"{name}: {key} {base[key]} -> {got}")
        lead = re.search(r"\\chapterlead\{(.*?)\n\}", s, re.S)
        if lead:
            body = lead.group(1)
            if len(re.sub(r"\s", "", body)) < 90:
                warns.append(f"{name}: chapterlead 偏短（{len(body)} 字符）")
        for b in BANNED:
            n = s.count(b)
            if n:
                fails.append(f"{name}: 禁用句“{b}” x{n}")
        you, we = s.count("你"), s.count("我们")
        total_you += you; total_we += we
        if not (3 <= you <= 25):
            warns.append(f"{name}: “你”出现 {you} 次（建议 3–25）")
        if we > 25:
            warns.append(f"{name}: “我们”出现 {we} 次（建议 ≤25）")
    print(f"你={total_you} 我们={total_we}")
    for w in warns:
        print("WARN", w)
    for f in fails:
        print("FAIL", f)
    if fails:
        return 1
    print("PASS: 结构不变量与禁用句检查通过")
    return 0

if __name__ == "__main__":
    sys.exit(main())
