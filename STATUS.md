# 状态

版本：3.2.0（第三版 · 人味改写）
分支：`v3-refactor`
基线：v2.16（`archive/v2/`，187 页）
最近构建：202 页，2,246,558 B，SHA-256 `bcc9dcf4…7e96`

## 已完成

- [x] v2 基线归档；v3 分支与目录结构。
- [x] 单文件拆分为 10 章 + 10 个附录 + 前置文件。
- [x] 新 `electrodynamics.sty`：字体、色板、页眉、编首页、语义盒、单位宏、两栏索引。
- [x] 封面、书名页、版权页、丛书地图、三条阅读路线、符号表重做。
- [x] 四编结构接入；目录深度改为节级；书名页页码修复；标题 `\raggedright` 泄漏修复。
- [x] 10 章正文全部重写并通过结构检查（goal/route/summary/quiz/series 各章齐备）。
- [x] 附录 B 扩写为坐标变换手册；附录 F 改长表；附录 H 按新自测重写；附录 J 特殊函数 8 页。
- [x] 索引 501 条、`\cref` 738 处、编号公式与定理定义全接入。
- [x] `scripts/build.sh`、`scripts/stats.py`、`scripts/check.py`。
- [x] README、CHANGELOG、ERRATA、AGENTS、DESIGN/STYLE/QA/ARCHITECTURE 定稿。
- [x] 质量门禁全绿：0 错误、0 未定义引用、0 重复标签、0 缺字、0 Overfull。
- [x] 紧凑排版：10pt / 1.06 行距 / 1.65–1.95 cm 边距，275 → 197 → 202 页（人味改写增 5 页）；3.0 宽松版 PDF 保留。

## 进行中

- [x] 发布前视觉抽检（封面、编首页、章首页、索引、附录 B/F/J）。
- [x] 10 章人味改写、前言重写、`docs/VOICE.md` 与 `scripts/voice_check.py`。
- [ ] 提交并推送 `v3-refactor`，更新 PR。

## 待办

- [ ] 公式速查表进一步压缩（当前 4 页，部分页半空）。
- [ ] 索引排序改为拼音（当前按 Unicode 码位，查阅顺序不直观）。
- [ ] 网站/在线阅读页（v2 的 `html/` 已存档，v3 暂不重建）。

## 风险

- 10pt / 1.06 行距偏紧，长时间纸面阅读可能疲劳；`pdf/electrodynamics_v3.0.0.pdf` 保留为宽松对照版。
- 索引按码位排序，若读者反馈查找困难，下一版换 xindy 拼音方案。
- 派生资料版权边界见 LICENSE；对外分发前需再次确认原书授权。
