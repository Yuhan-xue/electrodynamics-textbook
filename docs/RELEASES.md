# 发布台账

版本真源：`src/electrodynamics.sty` 的 `\bookversion`。每次发布同时更新本页、`CHANGELOG.md`、`README.md` 的成品表与 SHA。PDF 是排版真源；EPUB 由 `scripts/epub/build.py` 从 `src/` 的 LaTeX 转 XHTML+MathML，图由图集单独生成。

| 版本 | 日期 | 形态 | 页数 | 体积 | SHA-256（前 16 位） | 一句话 |
|---|---|---|---:|---:|---|---|
| 3.0.0 | 2026-12 | PDF | 275 | 2,246,558 B | `cee03b6503f93b54` | 第三版重构完成：四编、十章全重写、附录 A–J、501 条索引 |
| 3.1.0 | 2026-12 | PDF | 197 | 2,176,522 B | `9dfbab37734f50d6` | 紧凑排版：10pt / 1.06 行距，275 → 197 页；3.0 宽松版保留 |
| 3.2.0 | 2026-12 | PDF | 202 | — | `bcc9dcf…` | 人味改写：十章换场景化开头与短段落，新增 `docs/VOICE.md` |
| 3.3.0 | 2026-12 | PDF | 201 | 2,231,930 B | `ae0673e07435f883` | 公式速查表压到 2 页；索引改拼音序；配套站升级 |
| 3.6.4 | 2026-12 | PDF + EPUB | 209 | PDF 2,290,314 B；EPUB 2,222,735 B | PDF `dda135de13760470`；EPUB `c4cad185545b0b3e` | 全章物理审校：33 项修正；勘误 E-024–E-029 |
| 3.4.0 | 2026-12 | PDF + EPUB | 202 | PDF 2,235,178 B；EPUB 2,210,815 B | PDF `dc6d3db1f9e7a28c`；EPUB `effe3d222290f8f4` | 章前依赖表；流式 MathML EPUB；仓库地图与发布台账 |

## 3.4.0 交付清单

- PDF：`pdf/电动力学_v3.4.0.pdf`，202 页，2,235,178 B。
- 发布页：http://zsyq.hxlab.tech:3000/yuhanxue/electrodynamics-textbook/releases/tag/v3.4.0
- EPUB：`epub/电动力学_v3.4.0.epub`，流式 EPUB 3 + MathML，25 个 XHTML、47 幅图、2,210,815 B，SHA-256 `effe3d222290f8f4…`。
- 历史 PDF：`archive/pdf/电动力学_v3.0.0.pdf`（275 页宽松版）、`archive/pdf/电动力学_v3.3.0.pdf`（上一版）。
- 站点：`site/` 数据由 3.4.0 PDF 书签重新生成；版本号与 PDF 链接同步。
- 构建：`bash scripts/build.sh`；`python3 scripts/epub/build.py`。
- 门禁：`python3 scripts/check.py` 0 failure；`voice_check.py` 0 failure；PDF 0 Overfull / 0 未定义引用 / 0 缺字；EPUB 结构自检通过，EPUBCheck 5.2.1 报 0 errors / 0 warnings。

## 版本命名规则

- PDF：`pdf/电动力学_v<版本>.pdf`。
- EPUB：`epub/电动力学_v<版本>.epub`。
- 历史版本进 `archive/pdf/`，不覆盖；当前版本留在 `pdf/`。
- 封面、书名页、版权页都带同一版本号。

## 3.5.0（2026-12）

- PDF：`pdf/电动力学_v3.5.0.pdf`，209 页，2,285,359 B，SHA-256 `e5c07ecdc202d030fd9cd1e5806dcd52c99031339315ffa9718b4af03d62d544`。
- EPUB：`epub/电动力学_v3.5.0.epub`，流式 EPUB 3 + MathML，25 个 XHTML、47 幅图、2,220,331 B，SHA-256 `ba7957684380c9a9d4009b8b9b1b1611fbb650bbbe7cb649020fe046cc8ed0c7`。
- 变更：十章“本章先修”盒；68 个“本节要点”盒；20 个关键数值复算并入门禁；站点自包含下载。

## 3.6.0（2026-12）

- PDF：`pdf/电动力学_v3.6.0.pdf`，209 页，2,288,709 B，SHA-256 `0c81bd5b4db4406ebaf362c7e7ed9b9f1e234fb95f58351a31b632ef3a22c1e9`。
- EPUB：`epub/电动力学_v3.6.0.epub`，2,221,637 B，SHA-256 `9e2da586cc3f29a78050f335f22d7d3fbca253d5b6b504a759337a9df95e0959`。
- 变更：附录 I 增加外部教材“同一知识点不同讲法”对照与读法建议。
- 站点包：`dist/electrodynamics-site-v3.6.0.zip`，4,535,287 B，SHA-256 `7a71091d9e03078ffd842b08606627b9363d6611cad7527a50ac6829e97fb20f`，已上传 Release v3.6.0。

## 3.6.1（2026-12）

- PDF：`pdf/电动力学_v3.6.1.pdf`，209 页，2,288,723 B，SHA-256 `0d4dc71572396b60ffd26f18d5da58a19944ab3d7caec26045767345853f7e49`。
- EPUB：`epub/电动力学_v3.6.1.epub`，2,221,657 B，SHA-256 `cd258e48743937cf71def5fde7c13ea1715bfdcd37d40636172a7c205b166d99`；`dc:title` 含“（第三版 3.6.1）”。
- 站点包：`dist/electrodynamics-site-v3.6.1.zip`，4,536,421 B，SHA-256 `ff9aa03984bcfef6ac77ac6d320aed0d05b7225258468b2ca24356c56ec200de`。
- 变更：PDF Subject 与 EPUB title 补版本号；内容与 3.6.0 相同。

## 3.6.2（2026-12）
- PDF：`pdf/电动力学_v3.6.2.pdf`，209 页，2,288,733 B，SHA-256 `08c902be142f4ea861e7d4107e52950e5da420a836b7a353a79a4a7dd7273dba`。
- EPUB：`epub/电动力学_v3.6.2.epub`，2,221,787 B，SHA-256 `16e224c0a7ee6bc4e6c685262b3e3fdbb8cf74e174ee369e6d022c080c5239ad`；含无障碍元数据。
- 变更：PDF 四编书签补全；EPUB 无障碍元数据。
- 站点包：`dist/electrodynamics-site-v3.6.2.zip`，4,537,221 B，SHA-256 `0a8d7e51e1bd2ec529bf62b683f3c0b44e61eaf04e331902a7d27458ed12914b`。

## 3.6.4（2026-12）

- PDF：`pdf/电动力学_v3.6.4.pdf`，209 页，2,290,314 B，SHA-256 `dda135de1376047004ffe28775b2aff313d4707a53ab6ebfd64fc71a03e0a59d`。
- EPUB：`epub/电动力学_v3.6.4.epub`，2,222,735 B，SHA-256 `c4cad185545b0b3e8207741f128fa121a3faa161c7ae9ec7b3266c6861959611`；EPUBCheck 5.2.1 0/0/0/0。
- 内容：第 1–7、10 章全章物理审校，33 项修正；第 8、9 章此前 24 项修正保留。勘误台账累计 29 条。
- 站点包：`dist/electrodynamics-site-v3.6.4.zip`，4,543,067 B，SHA-256 `9a69f90fa4ac399093376c3896b123b0754d51b1c7d5f2871bb1ce434d36169c`；14 个文件。
- 站点：`site/files/electrodynamics_v3.6.4.pdf|.epub`，例题索引 100 条同步指向 3.6.4，勘误页 29 条。
- 门禁：`python3 scripts/check.py` PASS 0 failure；0 undefined / 0 Overfull / 0 缺字 / 0 `??`。
- R3 设计轮重建（未替换发布件，r3f 定稿）：175 页，2,189,830 B，SHA-256 `9c560b51de8bb172b510012889e6cdb7c12500f77f83ef520c358dadd3ff64b5`；正文 9.5 pt / 行距 11.5 pt（1.21）/ 版心 16-17-15-14 mm / 表 8.5 pt / 浮动 2 pt，页面 194 → 175（−19，−9.8%）；图形统一为全局样式（轴线 0.8 pt、曲线 1.0 pt、箭头 Stealth、刻度朝内、pgfplots 去 top/right 框、图内字体随正文），46 幅 TikZ 与 2 幅 pgfplots 不重画；ch06 两处非色板原色 `blue!60!black`/`red!65!black` 换为 primary/crimson，04-color 24 色板与 ΔE 基线不动；版心字号变化使书名页「版本/日期」两行由 9 pt 降为 8.5 pt（移出正文判据窗口）、`\difficulty` 页边徽标改行内右对齐（原实现越出页面右缘）；`scripts/check.py` 页数门随 R3 重钉为 165–200（仅此一行）。门禁：`check.py` PASS 0 failure 1 warning、印刷版 10/10、屏幕版 7/7、`pixel_parity` 175/175 PASS（150 dpi）、正文/图注/脚注墨色零豁免全黑（印刷 `0 0 0 1 k`）、印刷版 `rg/RG=0`；文本层 276,105 字符两版一致，body 区 CJK 字符多重集 153,604 = 153,604、书签 136 = 136（`reports/compression-color/electro/08-design.md`）。未发布、站点未同步。
- R2 重建（未替换发布件，进行中）：版式压页 + 彩色矫正 + r3b 修正后 194 页，2,236,163 B，SHA-256 `bdbd1e7fa54ec17b5a126be887f4131176447dc1d0e82f7804db919c6dabf9db`；屏幕版 `print/电动力学_v3.6.4_screen.pdf`（2,770,194 B，sRGB OI）、印刷版 `print/电动力学_v3.6.4_print.pdf`（2,737,635 B，CMYK OI）；r3c 用 t47 修好的印刷链重出，屏幕源↔印刷版 `pixel_parity` 逐页 **194/194 PASS**（150 dpi，ΔE 均值最大 4.10/p95 15.72），两版门禁 9/9 与 6/6、守恒 100% 不变。r3b 追加修正：两处 TikZ `pattern=north east lines` 改为裁剪+手动斜线，印刷版 `DeviceRGB` 对象清零（含 Pattern 基色空间），豁免台账按行重分类（页脚 26、标题 557 归位，`未分类` 仍 0）；图版色偏重测（3 图最近色对 ΔE 12.0/17.5/22.0，均 >10）。正文墨色 K-only、两版门禁与对比度全绿（`reports/compression-color/electro/04-color.md`）；10pt/1.06 与页边距冻结，例题/图/表/标签计数不变。`build.sh` 已接线 `check.py`，PASS 0 failure 0 warning。发布面（`web/`、`site/`、`scripts/build_web.py`）按 lead 裁决回滚到 HEAD，本轮不发布、不同步站点。

## 3.6.3（2026-12）
- PDF：`pdf/电动力学_v3.6.3.pdf`，209 页，2,289,462 B，SHA-256 `3ba93bb863a521d8b4795fdb9f0a2796454ee216496bc73fc9acf6f50fd5868d`。
- EPUB：`epub/电动力学_v3.6.3.epub`，2,222,349 B，SHA-256 `ff3bd066ce3f0b7803a9de7b001781946221fb05283b3285f6268aa0d64a6387`。
- 站点包：`dist/electrodynamics-site-v3.6.3.zip`，4,540,296 B，SHA-256 `4faef585119adb80381f351edc51373e8b370cd225c9ddff9752b7145fa73815`。
- 变更：第 8、9 章物理审校修正 24 项（E-016–E-023）；勘误页增至 23 条。
