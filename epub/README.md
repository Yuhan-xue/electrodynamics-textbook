# EPUB 成品

`电动力学_v3.4.0.epub` 是**流式（reflowable）EPUB 3 + MathML**：正文可重排、可检索，公式是可复制的 MathML，47 幅 TikZ 图按图注独立成图。它在 `src/` 的 LaTeX 上重建，不是 PDF 的截图版。

## 构建

```bash
export PATH=/home/yuhanxue/GitBook/.tools/texlive/2026/bin/x86_64-linux:$PATH
export FONTCONFIG_FILE=/home/yuhanxue/GitBook/.tools/fontconfig/fonts.conf
PYTHONPATH=/home/yuhanxue/GitBook/.tools/pylibs python3 scripts/epub/figatlas.py
PYTHONPATH=/home/yuhanxue/GitBook/.tools/pylibs python3 scripts/epub/build.py
cp epub/.work/out/electrodynamics-textbook.epub epub/电动力学_v3.4.0.epub
```

图集把每幅 TikZ 图单独编译、按内容裁切为 300 dpi PNG；正文转换读取 `src/main.aux` 的标签号，把 `\cref`/`\eqref` 解析成中文编号。`epub/.work/` 是中间产物，不入库。

## 结构

- 25 个 XHTML：封面、前言、丛书地图、阅读路线、符号说明、公式速查、10 章、10 个附录。
- 47 幅图：`figures.json` 记录源文件、图注、标签与像素尺寸。
- MathML：`latex2mathml` 转换，无法转换的表达式降级为可读文本（当前 0 处残留命令）。
- 导航：章/节目录、封面、正文、附录；OPF 声明 `mathml` 与 `svg` 属性。

## 验收

- `java -jar .../epubcheck.jar epub/电动力学_v3.4.0.epub`：0 fatals / 0 errors / 0 warnings。
- 结构自检：mimetype 首存、manifest/spine 完整、内部链接与图片全部存在。
- 文本检查：0 个 `??`、0 个未解析 `\命令`、0 个空标题。

## 已知边界

- 旧版 Kindle 不渲染 MathML，公式会退化为文本；建议 Thorium、Calibre、Apple Books。
- 图是位图（TikZ 渲染），不能随字号缩放；这是 TikZ 图形的固有代价。
- EPUB 与 PDF 同版本号；版本真源是 `src/electrodynamics.sty` 的 `\bookversion`。
