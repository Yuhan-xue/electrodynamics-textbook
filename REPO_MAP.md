# 仓库地图

一页看清“什么该改、什么是产物、真值在哪”。细节见 `docs/ARCHITECTURE.md`。

## 根目录

| 路径 | 职责 | 能不能手改 |
|---|---|---|
| `src/` | 唯一正文与版式源；`main.tex` 是唯一入口 | 能；按 `AGENTS.md` 分工 |
| `src/electrodynamics.sty` | 版式、语义盒、矢量宏、版本真源 `\bookversion` | 能；改版式前先读 `docs/DESIGN.md` |
| `src/frontmatter/` | 封面、书名页、版权页、前言、丛书地图、路线、符号、公式速查 | 能；版本号只引用 `\bookversion` |
| `src/parts/` | 四编编首页 | 能 |
| `src/chapters/` | 第 1–10 章 | 能；一章一个文件 |
| `src/appendices/` | 附录 A–J | 能；一附录一个文件 |
| `scripts/build.sh` | PDF 构建：latexmk → 拼音索引 → 统计 → 复制成品 | 能；改流程要同步 `docs/ARCHITECTURE.md` |
| `scripts/epub/build.py` | 从 `src/` 生成流式 EPUB 3 + MathML | 能；需 `latex2mathml` 与图集 |
| `scripts/check.py` | 硬门禁：页数、引用、标签、缺字、Overfull、版本一致性 | 能；不要把门禁改松来“通过” |
| `scripts/voice_check.py` | 文风门禁：结构计数、禁用词、人称密度 | 能；基线在 `docs/voice-baseline.json` |
| `scripts/export_site.py` | 从 PDF 书签与 `build/report.json` 生成 `site/book-data.js` | 能 |
| `scripts/pinyin_index.py` | 把 `main.idx` 转拼音序，供 makeindex | 能 |
| `docs/` | DESIGN、STYLE、VOICE、QA、ARCHITECTURE、FEATURES、ERRATA、RELEASES | 能；规范类改动需同步 README/AGENTS |
| `pdf/` | 当前发布 PDF | 只放成品，手改无效 |
| `epub/` | 当前流式 EPUB 与 `README.md` | 只放成品，手改无效 |
| `site/` | 配套站；`book-data.js` 自动生成 | 页面能改；数据不手改 |
| `archive/v2/` | v2.16 源、PDF、站点，只读对照 | 不改 |
| `archive/pdf/` | 3.0.0 / 3.3.0 历史 PDF | 不改 |
| `build/` | `report.json` 等构建中间物，git 忽略 | 不手改 |

## 真值源

| 事实 | 唯一来源 |
|---|---|
| 版本号 | `src/electrodynamics.sty` 的 `\bookversion` |
| 页数、字节、SHA、例题/图/索引计数 | `build/report.json`（`scripts/stats.py` 生成） |
| 目录、页码、章节结构 | PDF 书签（`scripts/export_site.py` 读取） |
| 站点事实 | `site/book-data.js`（自动生成，不手改） |
| 勘误 | `docs/ERRATA.md` |
| 发布历史 | `docs/RELEASES.md` |
| 当前阶段 | `STATUS.md` |

## 常见动作

```bash
bash scripts/build.sh                 # PDF + 统计
python3 scripts/check.py              # 硬门禁
python3 scripts/voice_check.py        # 文风门禁
python3 scripts/export_site.py        # 站点数据
python3 scripts/epub/figatlas.py       # 47 幅图 → PNG
PYTHONPATH=/home/yuhanxue/GitBook/.tools/pylibs python3 scripts/epub/build.py
```

## 不要做

- 不在根目录新建第二份正文或第二份 `.tex` 主文件。
- 不手改 `site/book-data.js`、`build/report.json`、`src/main.aux`。
- 不把历史 PDF 覆盖掉；旧版进 `archive/pdf/`。
- 不同时维护 PDF 与 EPUB 两套正文；EPUB 从 `src/` 的 LaTeX 重建。
