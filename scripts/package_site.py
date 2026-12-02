#!/usr/bin/env python3
"""把 site/ 打成可独立部署的 zip，输出到 dist/。"""
import zipfile, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
DIST = ROOT / "dist"
VER = json.loads((SITE / "book-data.js").read_text(encoding="utf-8").split("window.BOOK = ", 1)[1].rsplit(";", 1)[0])["facts"]["version"].lstrip("v")
TARGET = DIST / f"electrodynamics-site-v{VER}.zip"
SKIP = {".DS_Store"}

DIST.mkdir(exist_ok=True)
with zipfile.ZipFile(TARGET, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in sorted(SITE.rglob("*")):
        if p.is_file() and p.name not in SKIP:
            z.write(p, p.relative_to(SITE))
print(f"site zip: {TARGET} ({TARGET.stat().st_size} B, {len(zipfile.ZipFile(TARGET).namelist())} files)")
