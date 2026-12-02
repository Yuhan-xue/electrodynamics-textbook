# EPUB 成品

`电动力学_v3.4.0.epub` 是 **固定版式（pre-paginated）EPUB 3**：每一页对应 PDF 的一页，数学、图、颜色、页码与纸书完全一致。适合平板、Apple Books、Thorium、Calibre；不适合需要重排字号或复制公式的场景——那类阅读请用 PDF 或后续的流式 EPUB。

## 构建

```bash
python3 scripts/build_epub.py \
  --pdf pdf/电动力学_v3.4.0.pdf \
  --out epub/电动力学_v3.4.0.epub
```

默认 150 dpi、JPEG 质量 88、单页上限 420 KB。201 页约 62 MiB。构建脚本只依赖 PyMuPDF，不调用 LaTeX；PDF 更新后重跑即可。

## 结构

- `mimetype` 为首个条目且不压缩；
- `META-INF/container.xml` 指向 `OEBPS/content.opf`；
- 每页一个 XHTML，`meta viewport` 固定画幅，图片 `object-fit: contain`；
- `nav.xhtml` 同时包含 PDF 书签生成的目录、页码列表和 landmarks；
- 封面独立为 `cover.xhtml` 与 `images/cover.jpg`；
- `content.opf` 声明 `rendition:layout=pre-paginated`。

## 自检

EPUBCheck 5.2.1 复核：`0 fatals / 0 errors / 0 warnings / 0 infos`（`java -jar .../epubcheck.jar epub/电动力学_v3.4.0.epub`）。构建末尾还会检查：`mimetype` 顺序与内容、全部 XHTML/OPF/XML 可解析、manifest 文件齐全、spine 引用有效、202 张页图与 202 个页面文件存在、目录链接全部有目标。输出 `412 entries`、`136` 条目录项。

## 已知限制

- 固定版式不能重排；小屏需要双指缩放。
- 公式是页面图像，不可选中或复制。
- Kindle 系对固定版式支持有限，建议用 Apple Books / Thorium / Calibre 阅读。
- 流式 MathML EPUB 尚未实现；若要做，需把 `src/` 的 LaTeX 转 XHTML + MathML，工作量远大于本管线，先以 PDF 为准。

## 版本

EPUB 与 PDF 同版本号；版本真源是 `src/electrodynamics.sty` 的 `\bookversion`。文件名带版本号是发布副本，重建覆盖同名文件。
