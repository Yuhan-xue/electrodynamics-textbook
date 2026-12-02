# 发布台账

版本真源：`src/electrodynamics.sty` 的 `\bookversion`。每次发布同时更新本页、`CHANGELOG.md`、`README.md` 的成品表与 SHA。PDF 是排版真源；EPUB 从 PDF 生成，不维护第二份正文。

| 版本 | 日期 | 形态 | 页数 | 体积 | SHA-256（前 16 位） | 一句话 |
|---|---|---|---:|---:|---|---|
| 3.0.0 | 2026-12 | PDF | 275 | 2,246,558 B | `cee03b6503f93b54` | 第三版重构完成：四编、十章全重写、附录 A–J、501 条索引 |
| 3.1.0 | 2026-12 | PDF | 197 | 2,176,522 B | `9dfbab37734f50d6` | 紧凑排版：10pt / 1.06 行距，275 → 197 页；3.0 宽松版保留 |
| 3.2.0 | 2026-12 | PDF | 202 | — | `bcc9dcf…` | 人味改写：十章换场景化开头与短段落，新增 `docs/VOICE.md` |
| 3.3.0 | 2026-12 | PDF | 201 | 2,231,930 B | `ae0673e07435f883` | 公式速查表压到 2 页；索引改拼音序；配套站升级 |
| 3.4.0 | 2026-12 | PDF + EPUB | 202 | PDF 2,235,178 B；EPUB 约 62 MiB | PDF `dc6d3db1f9e7a28c`；EPUB `5785692a1d5b9792` | 章前依赖表；固定版式 EPUB；仓库地图与发布台账 |

## 3.4.0 交付清单

- PDF：`pdf/电动力学_v3.4.0.pdf`，202 页，2,235,178 B。
- 发布页：http://zsyq.hxlab.tech:3000/yuhanxue/electrodynamics-textbook/releases/tag/v3.4.0
- EPUB：`epub/电动力学_v3.4.0.epub`，固定版式 EPUB 3，202 页，202 张页图 + 封面，62.2 MiB，SHA-256 `5785692a1d5b9792…`。
- 历史 PDF：`archive/pdf/电动力学_v3.0.0.pdf`（275 页宽松版）、`archive/pdf/电动力学_v3.3.0.pdf`（上一版）。
- 站点：`site/` 数据由 3.4.0 PDF 书签重新生成；版本号与 PDF 链接同步。
- 构建：`bash scripts/build.sh`；`python3 scripts/build_epub.py --pdf pdf/电动力学_v3.4.0.pdf --out epub/电动力学_v3.4.0.epub`。
- 门禁：`python3 scripts/check.py` 0 failure；`voice_check.py` 0 failure；PDF 0 Overfull / 0 未定义引用 / 0 缺字；EPUB 结构自检通过，EPUBCheck 5.2.1 报 0 errors / 0 warnings。

## 版本命名规则

- PDF：`pdf/电动力学_v<版本>.pdf`。
- EPUB：`epub/电动力学_v<版本>.epub`。
- 历史版本进 `archive/pdf/`，不覆盖；当前版本留在 `pdf/`。
- 封面、书名页、版权页、PDF 元数据、EPUB `dc:identifier`/`dc:title` 都带同一版本号。
