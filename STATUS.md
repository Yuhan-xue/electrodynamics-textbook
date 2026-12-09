# 状态

版本：3.6.4（第三版 · 先修表 + 节要点 + 流式 MathML EPUB + 全章物理审校）
分支：`master`
基线：v2.16（`archive/v2/`，187 页）
最近构建（2026-12-09，R3 版式设计轮，r3f）：175 页，2,189,830 B，SHA-256 `9c560b51de8bb172b510012889e6cdb7c12500f77f83ef520c358dadd3ff64b5`；屏幕版 2,708,367 B（`2ff34bfb…`）、印刷版 2,692,062 B（`c3ef1cdb…`）见 `print/`，`pixel_parity` 175/175 页 PASS
发布件（2026-12-03，历史）：209 页，2,290,314 B，SHA-256 `dda135de1376047004ffe28775b2aff313d4707a53ab6ebfd64fc71a03e0a59d`
EPUB：2,222,735 B，SHA-256 `c4cad185545b0b3e8207741f128fa121a3faa161c7ae9ec7b3266c6861959611`

## 已完成

- [x] v2 基线归档；v3 目录结构与四编结构。
- [x] 3.0.0 重构：275 页、十章全重写、附录 A–J、501 条索引。
- [x] 3.1.0 紧凑排版：275 → 197 页（10pt / 1.06 行距）。
- [x] 3.2.0 人味改写：十章场景化开头、短段落、`docs/VOICE.md` 与 `voice_check.py`。
- [x] 3.3.0 公式速查表压到 2 页；索引改拼音序；配套站升级到 v3 数据。
- [x] 3.4.0 章节依赖表、流式 EPUB 3 + MathML、仓库地图、发布台账。
- [x] 3.5.0 十章“本章先修”盒（每章 3 条）与 68 个“本节要点”盒（每节 1 个）。
- [x] 3.5.0 新增 20 个关键数值/常量的复算门禁 `scripts/numerical_check.py`，并入 `check.py`。
- [x] 3.5.0 站点自包含：PDF/EPUB 下载文件放进 `site/files/`，脱离仓库根也能打开。
- [x] 3.6.0 附录 I 增加外部教材“同一知识点不同讲法”对照与读法建议。
- [x] 3.6.0 站点新增 100 道例题索引：按章/附录分组、难度标签、搜索与筛选。
- [x] 3.6.1 PDF 元数据补版本：Subject 含“第三版 3.6.1”；EPUB `dc:title` 含“（第三版 3.6.1）”。
- [x] 3.6.0 站点部署包 `dist/electrodynamics-site-v3.6.0.zip`（4.5 MB，14 个文件），已挂 Release。
- [x] 质量门禁全绿：0 错误、0 未定义引用、0 重复标签、0 缺字、0 Overfull；`voice_check.py` 0 failure。
- [x] 3.6.3 物理审校：第 8 章 15 项、第 9 章 9 项，全部修正并复核；勘误台账 E-016–E-023。
- [x] 3.6.4 全章物理审校：第 1–7、10 章共 33 项修正，勘误台账 E-024–E-029；第 8、9 章 24 项保留在 E-016–E-023。
- [x] PDF/EPUB 文件名、封面、书名页、版权页统一带 3.6.4。
- [x] R3 设计轮·版式：194 → 175 页（−19，−9.8%），9.5pt/11.5pt、边距 16/17/15/14mm、表 8.5pt、浮动 2pt；图线宽全局 0.8pt、箭头 Stealth、刻度朝内、去 top/right 框、图内字体随正文，46 幅图与 2 幅 pgfplots 只改全局样式不重画；结构计数不变（例题 100、定理 40、图 48、表 43、标签 686、交叉引用 797、索引 501）；两版门禁 10/10 与 7/7、像素 parity 175/175 PASS；正文文本层 276,105 字符两版一致、CJK 字符多重集 153,604 = 153,604。
- [x] 压缩阶段·版式压页：209 → 194 页（−15，−7.2%），10pt/1.06 与页边距冻结；结构计数不变（例题 100、定理 40、图 48、表 43、标签 686、交叉引用 797、索引 501）；改动=浮动/盒/公式间距收紧、46 幅 TikZ 图 0.9 缩放、删除 6 处无意义分页，未删任何正文/推导/例题。
- [x] 构建门禁接线：`scripts/build.sh` 在拷贝发布件前运行 `scripts/check.py`，失败即非零退出且不替换发布件；2026-12-08 构建 PASS 0 failure 0 warning（见 `build/report.json`）。
- [-] 站点资产**未同步**（lead 裁决：发布面不在本轮范围，`web/`、`site/`、`scripts/build_web.py` 已回滚到 HEAD）：`site/files/电动力学_v3.6.4.pdf` 仍是 2026-12-03 发布件（209 页，`dda135de…`），与 `pdf/` 下 194 页构建件不同步；EPUB 未重建（源文本零改动）。

## 待办

- [x] 3.6.4 站点例题页新增“随机抽一题”：按当前筛选随机高亮并跳转，适合自测。
- [x] 3.6.4 网页版已重写并部署到 Portal（无密码）：http://zsyq.hxlab.tech:7654/view/electrodynamics-v362 。正文为 MathML 原生 HTML，支持全书检索、深浅主题与字号切换；对外分发前需确认原书授权（见 LICENSE）。
- [x] 3.6.4 全章审校：第 1–7、10 章 33 项修正；勘误 E-024–E-029；PDF 209 页/EPUB 2.22 MB。
- [x] 3.6.4 Release 已发布：http://zsyq.hxlab.tech:3000/yuhanxue/electrodynamics-textbook/releases/tag/v3.6.4 （PDF/EPUB/站点包，SHA 已复核）。
- [-] 100 道例题全量答案 JSON：不纳入路线。多数是解析推导，强行 JSON 化会丢结构；20 个可复算结果已进门禁，答案以书内为准。
- [-] 旧版 Kindle 的 MathML 回退：无设备可测，不纳入本轮；EPUB 已在 Thorium/Calibre 验证。
- [-] 彩色阶段（t15）将再次重建 PDF：届时需再同步 `site/files`、站点计数与 `build/metrics.json`（本轮 metrics.json 由 `tools/print/pdf_metrics.py` 生成，尚无 OutputIntent/CMYK 印刷版）。

## 风险

- 9.5 pt / 11.5 pt 行距是本轮 P1 档（实测边距 14.1/14.3/16.3/14.9 mm）；`archive/pdf/电动力学_v3.0.0.pdf` 保留为 10 pt 宽松对照版。
- 流式 EPUB 的 MathML 在旧版 Kindle 上回退为纯文本；建议 Thorium / Calibre / Apple Books 阅读。
- 索引按 glibc `zh_CN` 排序；跨平台构建需保证该 locale 存在。
- 派生资料版权边界见 LICENSE；对外分发前需再次确认原书授权。
