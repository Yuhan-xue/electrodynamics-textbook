# 状态

版本：3.4.0（第三版 · 人味改写 + 流式 MathML EPUB）
分支：`master`（已合并 PR #1、#2）
基线：v2.16（`archive/v2/`，187 页）
最近构建：202 页，2,235,178 B，SHA-256 `dc6d3db1…d53c9f`

## 已完成

- [x] v2 基线归档；v3 目录结构与四编结构。
- [x] 3.0.0 重构：275 页、十章全重写、附录 A–J、501 条索引。
- [x] 3.1.0 紧凑排版：275 → 197 页（10pt / 1.06 行距）。
- [x] 3.2.0 人味改写：十章场景化开头、短段落、`docs/VOICE.md` 与 `voice_check.py`。
- [x] 3.3.0 公式速查表压到 2 页；索引改拼音序；配套站升级到 v3 数据。
- [x] 3.4.0 新增“章节依赖”表（202 页）；流式 EPUB 3 + MathML；仓库地图、发布台账、同系列特色审计。
- [x] 质量门禁全绿：0 错误、0 未定义引用、0 重复标签、0 缺字、0 Overfull；`voice_check.py` 0 failure。
- [x] PDF 与 EPUB 文件名、封面、书名页、版权页统一带 3.4.0。

## 进行中

- [x] 3.4.0 已合并到 master（PR #3）；Forgejo Release v3.4.0 已发布 PDF/EPUB。

## 待办

- [ ] 章前“前置知识表”逐章化（本轮只做了阅读路线页的十行总表）。
- [ ] 节末“本节要点”盒：先在第 7–9 章试点。
- [x] 流式 MathML EPUB：47 幅图、25 个 XHTML、2.2 MB，EPUBCheck 0 错误。
- [ ] 例题数值回归：把 100 道例题答案抽成 JSON，纳入 `check.py`。
- [ ] 站点公网部署（Portal 或 Forgejo Pages 二选一）。

## 风险

- 10pt / 1.06 行距偏紧，长时间纸面阅读可能疲劳；`archive/pdf/电动力学_v3.0.0.pdf` 保留为宽松对照版。
- 流式 EPUB 的 MathML 在旧版 Kindle 上回退为纯文本；建议 Thorium / Calibre / Apple Books 阅读。
- 索引按 glibc `zh_CN` 排序；跨平台构建需保证该 locale 存在。
- 派生资料版权边界见 LICENSE；对外分发前需再次确认原书授权。
