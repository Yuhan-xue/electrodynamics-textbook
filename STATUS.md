# 状态

版本：3.3.0（第三版 · 人味改写）
分支：`v3-refactor`
基线：v2.16（`archive/v2/`，187 页）
最近构建：201 页，2,231,930 B，SHA-256 `ae0673e0…e7c7`

## 已完成

- [x] v2 基线归档；v3 分支与目录结构。
- [x] 3.3.0 已合并；配套站点 v3 数据与页面更新。
- [x] 单文件拆分为 10 章 + 10 个附录 + 前置文件。
- [x] 新 `electrodynamics.sty`：字体、色板、页眉、编首页、语义盒、单位宏、两栏索引。
- [x] 封面、书名页、版权页、丛书地图、三条阅读路线、符号表重做。
- [x] 四编结构接入；目录深度改为节级；书名页页码修复；标题 `\raggedright` 泄漏修复。
- [x] 10 章正文全部重写并通过结构检查（goal/route/summary/quiz/series 各章齐备）。
- [x] 附录 B 扩写为坐标变换手册；附录 F 改长表；附录 H 按新自测重写；附录 J 特殊函数 8 页。
- [x] 索引 501 条、`\cref` 737 处、编号公式与定理定义全接入。
- [x] `scripts/build.sh`、`scripts/stats.py`、`scripts/check.py`。
- [x] README、CHANGELOG、ERRATA、AGENTS、DESIGN/STYLE/QA/ARCHITECTURE 定稿。
- [x] 质量门禁全绿：0 错误、0 未定义引用、0 重复标签、0 缺字、0 Overfull。
- [x] 紧凑排版：10pt / 1.06 行距 / 1.65–1.95 cm 边距，275 → 197 → 202 → 201 页（人味改写增 5 页，速查表压缩减 1 页）；3.0 宽松版 PDF 保留。

## 进行中

- [x] 发布前视觉抽检（封面、编首页、章首页、索引、附录 B/F/J）。
- [x] 10 章人味改写、前言重写、`docs/VOICE.md` 与 `scripts/voice_check.py`。
- [x] 提交并推送 `v3-refactor`，更新 PR（3.3.0）。

## 待办

- [x] 公式速查表压缩到 2 页（`\small` + 4pt 列距）。
- [x] 索引改为拼音排序（glibc zh_CN 排序 + makeindex 排序键，`scripts/pinyin_index.py`）。
- [ ] 网站/在线阅读页（v2 的 `html/` 已存档，v3 暂不重建）。

## 风险

- 10pt / 1.06 行距偏紧，长时间纸面阅读可能疲劳；`pdf/electrodynamics_v3.0.0.pdf` 保留为宽松对照版。
- 索引已按拼音排序，靠 glibc `zh_CN` 排序与 makeindex 排序键实现；跨平台构建需保证该 locale 存在。
- 派生资料版权边界见 LICENSE；对外分发前需再次确认原书授权。
