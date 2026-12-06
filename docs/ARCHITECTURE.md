# 仓库结构

```
electrodynamics-textbook/
├── README.md                 读者入口（数字以 build/report.json 为准）
├── AGENTS.md                 协作规则
├── CHANGELOG.md              版本记录（追加，不改旧条目）
├── STATUS.md                 当前状态与里程碑
├── LICENSE                   版权与派生说明
├── docs/
│   ├── DESIGN.md             重构设计（结构/页数/分章规格）
│   ├── STYLE.md              写作规范
│   ├── QA.md                 质量门禁
│   ├── ARCHITECTURE.md       本文件
│   ├── ERRATA.md             勘误台账（8 列）
│   └── reviews/              审计与评审记录
├── src/
│   ├── main.tex              唯一构建入口
│   ├── electrodynamics.sty   版式与语义盒（唯一版式源）
│   ├── frontmatter/          封面/书名页/版权页/前言/丛书地图/路线/符号/公式速查
│   ├── parts/                四编的编首页
│   ├── chapters/ch01–ch10.tex
│   ├── appendices/apA–apJ.tex
│   └── backmatter/           索引等
├── scripts/
│   ├── build.sh              编译 + 复制 + 统计
│   ├── stats.py              生成 build/report.json
│   ├── check.py              硬门禁
│   ├── pinyin_index.py       拼音排序键
│   ├── export_site.py、export_examples.py、package_site.py        从 PDF 书签 + 统计生成旧站点数据
│   ├── build_web.py          EPUB XHTML→独立网页版（web/）
│   └── epub/build.py         LaTeX→XHTML+MathML 流式 EPUB
│   └── check/                分项检查（可选）
├── pdf/                      当前发布 PDF（入库）
├── epub/                     当前发布 EPUB 与构建说明（入库）
├── build/                    中间统计（git 忽略）
├── archive/v2/               v2 基线（只读）
├── site/                     旧 PDF 阅读器配套站（数据脚本生成，保留）
└── web/                      网页版阅读站（build_web.py 生成，入库）
```

## 构建链

1. `latexmk -xelatex` 第一遍：生成 `.aux/.toc/.idx`。
2. `scripts/pinyin_index.py`：把 `main.idx` 的排序键改成拼音秩，输出 `main.pinyin.idx`；`makeindex -o main.ind main.pinyin.idx` 生成拼音序 `.ind`。
3. `latexmk -xelatex` 第二遍：目录、交叉引用、索引稳定。
4. 复制 `src/main.pdf` → `pdf/电动力学_v<version>.pdf`（版本号读自 `\bookversion`）。
5. `stats.py` 统计页数/字数/环境数/标签数 → `build/report.json`。
6. 需要 EPUB 时：`python3 scripts/epub/build.py`；先跑 `figatlas.py` 生成图集，再从 `src/` 转 XHTML+MathML。
7. 需要网页版时：`python3 scripts/build_web.py`；读取 EPUB 的 25 个 XHTML，生成 `web/`（MathML 原生、全书检索、主题/字号切换）。

## 单一事实源

- 版本号：`src/electrodynamics.sty` 的 `\bookversion`（3.6.4）。README、STATUS、封面、版权页只引用，不另写。
- 页数/例题数/索引数：`build/report.json`。README 的数字必须与它一致。
- 版式：`src/electrodynamics.sty`。章节文件不得私自定义字体/颜色/盒子。
- 章节编号：`src/main.tex` 的 `\input` 顺序。不要改文件名。
- 勘误：`docs/ERRATA.md`。CHANGELOG 只记版本级变更。

## 生成物 vs 手改

| 文件 | 方式 |
|---|---|
| `src/chapters/*.tex`、`src/appendices/*.tex`、`src/frontmatter/*.tex` | 手改 |
| `src/main.tex`、`src/electrodynamics.sty` | 手改（lead 审批） |
| `src/main.pdf` | 生成，不入库 |
| `pdf/*.pdf`、`epub/*.epub` | 生成，发布版本入库 |
| `build/report.json` | 生成，不入库 |
| `site/book-data.js` | 由 `scripts/export_site.py、export_examples.py、package_site.py` 生成，入库 |
| `epub/README.md` | 手维护 |
| `site/*.html`、`site/assets/*` | 手维护（旧 PDF 阅读器配套页），入库 |
| `web/*.html`、`web/assets/*`、`web/manifest.json` | 由 `scripts/build_web.py` 生成，入库 |
| `archive/v2/*` | 只读 |

## 站点

`web/` 是当前网页版阅读站：25 个 XHTML 正文页（MathML 原生）、封面、完整目录、例题索引、勘误台账；无 PDF iframe。由 `python3 scripts/build_web.py` 从 EPUB 的 XHTML 生成，页面壳、样式与交互在生成器内维护；部署到 Portal 时不加密。

`site/` 是旧 PDF 阅读器配套站，保留作历史入口；目录/页数/例题数由 `scripts/export_site.py、export_examples.py、package_site.py` 从 PDF 书签和 `build/report.json` 生成到 `site/book-data.js`，不要手改这个数据文件。

## EPUB

`epub/` 放流式 EPUB 3 与说明。`scripts/epub/figatlas.py` 把 47 幅 TikZ 图逐页编译成 PNG；`scripts/epub/build.py` 把 `src/` 的 LaTeX 转成 25 个 XHTML（MathML 公式、语义盒、图、表），再打包 EPUB 3（mimetype 首存、nav、page-list）。构建末尾自检 mimetype/manifest/spine/链接/图片；EPUBCheck 5.2.1 报 0 错误 0 警告。
