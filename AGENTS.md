# 协作规则

## 读什么

按顺序读：

1. `STATUS.md` — 当前阶段与未完成项。
2. `AGENTS.md` — 本文件。
3. `docs/ARCHITECTURE.md` — 目录、构建链、单一事实源。
4. `docs/DESIGN.md` — 结构、页数预算、分章规格。
5. `docs/STYLE.md` — 叙事、记号、图、盒、习题规范。
6. `docs/VOICE.md` — 文风规则：先场景后定义、禁用脚手架句、人称密度。
7. `docs/QA.md` — 门禁与验收。

## 硬约束

- 只改分配给你的文件：一章一个 `src/chapters/chNN.tex`，或指定的附录/前置文件。
- 不改 `src/main.tex`、`src/electrodynamics.sty`、其他章、`archive/v2/`。
- 不改章号、附录字母、既有标签 `ch:*`/`sec:*`/`eq:*`/`fig:*` 的含义；新增标签用 `领域:语义`。
- 不新增宏包；不引入外部图片；所有图用 TikZ。
- 不用 `\hyperlink`/`\hypertarget`；交叉引用一律 `\cref`/`\eqref`。
- 不写“由于篇幅所限/众所周知/综上所述/值得注意的是/让我们/本章将”等句式。
- 不删物理内容来压页数；页数靠写法与版式。
- 不 git commit、不 push、不切分支。

## 工作流

1. 读目标章的现有 v3 内容（`src/chapters/`），列出：现有节、例题、图、缺口。
2. 对照 `docs/DESIGN.md` 的分章规格，写“保留/改写/新增/删除”清单。
3. 在分配文件内重写；保留可复用的公式、图、例题，但按新结构重排。
4. 章首：`\chapter` → `\epigraph` → `\chapterlead` → `goal` → `route`。章尾：`summary` → `chapterreview` → 习题 → 解答。
5. 每节至少 1 个 `\index`；关键公式 `\label`；例题/定理用语义盒。
6. 编译：`bash scripts/build.sh`（或 `cd src && latexmk ...`）。必须 0 错误。
7. 自查：页数、例题数、`\cref` 是否有 `??`、Overfull、缺字。
8. 汇报。

## 汇报格式

```
章节：chNN
目标页数：xx；实际：yy
新增/重写节：...
新增例题：n（编号）
新增图：n
新增标签：...
修复的物理/排版问题：...
编译：rc=0；undefined refs=n；overfull=n；missing chars=n
未解决：...
```

## 版式接口

- 定理类：`\begin{theorem}{标题}{thm:key}`；definition/corollary/example/insight/warning/history/review/tip 同。
- 无标题盒：`\begin{goal}`、`\begin{route}`、`\begin{summary}`、`\begin{checkpoint}`；可带 `[选项]`。
- 丛书接口：`\begin{series}{等离子体物理}`。
- 重点公式：`\begin{impEqbox}{麦克斯韦方程组}`。
- 章首导语：`\chapterlead{...}`。
- 矢量宏：`\vecE \vecB \vecD \vecH \vecJ \vecA \vecr \veck \vecp \vecm \vecn \vecv \vecF`；通用 `\vect{}`。
- 单位：`\SI{3.0}{GHz}`、`\si{V/m}`；不要用 siunitx 的其他命令。
- 难度：`\diffTag{基础}` / `\diffTag{提高}` / `\diffTag{挑战}`。

## 物理约定

- SI 单位；度规 `(+---)`；傅里叶 `e^{-i\omega t}`；推迟时 `t_r=t-|\vecr-\vecr'|/c`。
- 电场/磁场方向、边界法向、面电流方向必须在图中标清。
- 近似必须写条件（近轴/远场/良导体/低频）。
- 数值结果给单位、有效数字、量级；极限检查（$c\to\infty$、$\omega\to0$、$r\to\infty$）。
