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
│   └── check/                分项检查（可选）
├── pdf/                      构建产物（git 忽略，发布时附件）
├── build/                    中间统计（git 忽略）
├── archive/v2/               v2 基线（只读）
└── site/                     静态阅读站（由脚本生成）
```

## 构建链

1. `latexmk -xelatex` 第一遍：生成 `.aux/.toc/.idx`。
2. `scripts/pinyin_index.py`：把 `main.idx` 的排序键改成拼音秩，输出 `main.pinyin.idx`；`makeindex -o main.ind main.pinyin.idx` 生成拼音序 `.ind`。
3. `latexmk -xelatex` 第二遍：目录、交叉引用、索引稳定。
4. 复制 `src/main.pdf` → `pdf/electrodynamics_v<version>.pdf`（版本号读自 `\bookversion`）。
5. `stats.py` 统计页数/字数/环境数/标签数 → `build/report.json`。

## 单一事实源

- 版本号：`src/electrodynamics.sty` 的 `\bookversion`（3.1.0）。README、STATUS、封面、版权页只引用，不另写。
- 页数/例题数/索引数：`build/report.json`。README 的数字必须与它一致。
- 版式：`src/electrodynamics.sty`。章节文件不得私自定义字体/颜色/盒子。
- 章节编号：`src/main.tex` 的 `\input` 顺序。不要改文件名。
- 勘误：`docs/ERRATA.md`。CHANGELOG 只记版本级变更。

## 生成物 vs 手改

| 文件 | 方式 |
|---|---|
| `src/chapters/*.tex`、`src/appendices/*.tex`、`src/frontmatter/*.tex` | 手改 |
| `src/main.tex`、`src/electrodynamics.sty` | 手改（lead 审批） |
| `src/main.pdf`、`pdf/*.pdf` | 生成，不入库 |
| `build/report.json` | 生成，不入库 |
| `site/*` | 由脚本生成，入库 |
| `archive/v2/*` | 只读 |

## 站点

`site/` 由 `scripts/gen_site.py` 从 PDF/JSON 生成：首页、目录、公式速查、勘误、阅读路线。不得手改生成页；样式在 `site/assets/`。
