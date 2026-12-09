# 质量门禁

## 1. 自动门禁

```bash
bash scripts/build.sh          # 编译 + 索引 + check.py 门禁（失败不产出发布件）+ 统计
python3 scripts/check.py       # 硬门禁，非 0 退出即失败（build.sh 已内含，可单独复跑）
python3 scripts/voice_check.py # 文风与结构不变量（禁用句、第二人称密度）
```

`scripts/check.py` 检查项：

| 项 | 阈值 |
|---|---|
| 编译 | rc=0，无 `!` 错误 |
| 未定义引用/重复标签 | 0 |
| 缺字（Missing character） | 0 |
| Overfull hbox | ≤5，且单条 ≤20pt |
| 页数 | 165–200（R3 口径：P1=175；R2 为 ≤196、历史门 180–220） |
| `\index` | ≥250 |
| `\label` | ≥250 |
| `\cref`/`\eqref` | ≥400 |
| `\hyperlink`/`\hypertarget` | 0（正文） |
| 占位符（TODO/TBD/待补/XXX） | 0 |
| 禁用句式 | 0 |
| PDF 元数据 | 标题/作者/语言齐全 |
| 书签 | 章、节两级 |
| 嵌入字体 | 全部嵌入 |

## 2. 视觉验收

固定抽页：封面、书名页、版权页、前言、丛书地图、符号表、公式速查表、目录首页/末页、每一编首页、每章首页、第 4/8/10 章各抽 2 页、附录 J、索引首页。

每页检查：

- 无文字溢出、无孤行、无半空页（章末/编末除外）。
- 页眉左右正确；plain 页页码居中；页码连续。
- 公式不超版心；长公式有断行；单位正体。
- 图不压文字、不超边界；图注四要素齐全。
- 表格列宽合理；长表跨页有表头。
- 盒子不跨页断裂（`breakable` 已开）；标题不孤悬。
- 交叉引用显示为“第 3 章”“式 (7.12)”，不是 `??`。
- 目录页码与正文一致；书签层级正确。

工具：

```bash
cd src
pdfinfo main.pdf
pdffonts main.pdf
pdftotext -layout main.pdf - | grep -n '??'
pdftoppm -f N -l N -r 110 -png main.pdf /tmp/page
```

## 3. 内容验收（逐章）

- 章首有 `goal` + `route`；章尾有 `summary`。
- 例题 ≥4（第 8 章 ≥6），每题可复算。
- `warning` ≥2、`history` ≥1、`insight` ≥1、`series` ≥1。
- 关键公式有编号与标签；正文引用用 `\cref`。
- 每节 ≥1 个索引条目；全章 ≥25。
- 习题 ≥8，分 [B]/[A]/[C]，有答案/提示。
- 物理约定一致：SI、`(+---)`、`e^{-i\omega t}`、推迟时符号。
- 无禁用句式、无“篇幅所限”式道歉、无过程说明。

## 4. 发布前

- `README.md` 的数字与 `build/report.json` 一致。
- `STATUS.md` 的阶段与真实状态一致。
- `CHANGELOG.md` 有 3.6.1 条目。
- `docs/ERRATA.md` 已登记本轮修正。
- `pdf/电动力学_v3.6.1.pdf` 的 SHA-256 写入 README；EPUB 的 SHA 写入 `docs/RELEASES.md`。
- `epub/电动力学_v3.6.1.epub` 通过 `scripts/epub/build.py` 的结构自检与 EPUBCheck 5.2.1（0 错误 0 警告）。
- `git status` 干净；分支 `master` 或功能分支；不 push master。
