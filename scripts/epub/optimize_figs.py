# -*- coding: utf-8 -*-
"""压缩图集：限宽 1400，线条图用 PNG-8，照片用 JPEG，取更小者。"""
import io
import json
from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "epub" / ".work"
SRC = OUT / "figures"
DST = OUT / "figures_opt"
MAXW = 1600

DST.mkdir(exist_ok=True)
for old in DST.iterdir():
    old.unlink()

rows = json.loads(io.open(OUT / "figures.json", encoding="utf-8").read())
total_in = total_out = 0
meta = []
for r in rows:
    p = SRC / r["png"]
    im = Image.open(p).convert("RGB")
    w, h = im.size
    if w > MAXW:
        nh = round(h * MAXW / w)
        im = im.resize((MAXW, nh), Image.LANCZOS)
        w, h = MAXW, nh

    q = im.quantize(colors=128, method=Image.MEDIANCUT, dither=Image.NONE)
    tmp_png = DST / (r["png"])
    q.save(tmp_png, optimize=True)
    tmp_jpg = DST / (Path(r["png"]).stem + ".jpg")
    im.save(tmp_jpg, "JPEG", quality=82, optimize=True, progressive=True)
    if tmp_jpg.stat().st_size < tmp_png.stat().st_size:
        tmp_png.unlink()
        name = tmp_jpg.name
    else:
        tmp_jpg.unlink()
        name = tmp_png.name
    total_in += p.stat().st_size
    total_out += (DST / name).stat().st_size
    meta.append({"id": r["id"], "file": name, "w": w, "h": h,
                 "mime": "image/jpeg" if name.endswith(".jpg") else "image/png",
                 "caption": r.get("caption", ""), "label": r.get("label", "")})

io.open(OUT / "figures_opt.json", "w", encoding="utf-8").write(
    json.dumps(meta, ensure_ascii=False, indent=1))
print("in  %.1f MB" % (total_in / 1e6))
print("out %.1f MB" % (total_out / 1e6))
print("jpg", sum(1 for m in meta if m["mime"] == "image/jpeg"), "/ png",
      sum(1 for m in meta if m["mime"] == "image/png"))
