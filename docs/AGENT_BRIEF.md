# 章节作者简报（并行重写）

你负责一章的正文重写。目标是把它写成“可自学、可复算、可检索”的第三版章节，而不是给 v2 打补丁。

## 工作区（必须隔离）

不要在共享仓库里直接编译。先复制一份：

```bash
rm -rf /tmp/edyn-wNN
cp -a /home/yuhanxue/GitBook/electrodynamics-textbook /tmp/edyn-wNN
cd /tmp/edyn-wNN
```

之后只改 `/tmp/edyn-wNN/src/chapters/chNN.tex`。不要改其他章、`main.tex`、`electrodynamics.sty`、`scripts/`、`docs/`。

编译（复制品在 /tmp，不能用 build.sh 的相对路径）：

```bash
export PATH=/home/yuhanxue/GitBook/.tools/texlive/2026/bin/x86_64-linux:$PATH
export FONTCONFIG_FILE=/home/yuhanxue/GitBook/.tools/fontconfig/fonts.conf
cd /tmp/edyn-wNN/src
latexmk -xelatex -interaction=nonstopmode -halt-on-error -file-line-error main.tex
pdfinfo main.pdf | grep Pages
```

只改一章时，整书仍会编译（其他章是 v2 内容），这是正常的。你的验收只看：0 错误、无 `??`、你的章节能独立读懂。

## 先读

1. `docs/DESIGN.md` 的分章规格与页数预算。
2. `docs/STYLE.md` 的叙事、记号、图、盒、习题规范。
3. `docs/QA.md` 的内容验收清单。
4. 现有的 `src/chapters/chNN.tex`（v2 内容，作为素材，不是模板）。
5. `src/electrodynamics.sty` 里可用的环境与宏。

## 结构

章首固定：

```tex
\chapter{标题}\label{ch:xxx}
\epigraph{一句引文}{出处}
\chapterlead{一段导语：问题—工具—路线—结果，不要写“本章将”。}
\begin{goal}
  3–4 条可检验目标。
\end{goal}
\begin{route}
  2–3 条阅读路线（最短路径/标准路径/深入路径）。
\end{route}
```

章尾固定：

```tex
\begin{summary}
  3–5 条 takeaway。
\end{summary}
\begin{chapterreview}
  ...
\end{chapterreview}
% 综合练习题 + 解答
```

## 硬要求

- 目标页数见任务；允许 ±2 页。页数不够就加推导、例子、图、讨论；超了先压重复叙述，不砍核心物理。
- ≥4 道 `example`（第 8 章 ≥6）；每题有“解”和“讨论”。
- ≥2 个 `warning`、≥1 个 `history`、≥1 个 `insight`、≥1 个 `series`。
- 每节 ≥1 个 `\index{...}`；全章 ≥25 条。
- 关键公式必须编号并 `\label{eq:...}`；交叉引用用 `\cref`/`\eqref`，禁止 `\hyperlink`/`\hypertarget`。
- 图只用 TikZ；图注写清“画什么/坐标与单位/参数/结论”。
- 习题 ≥8 题，分 `[B]`/`[A]`/`[C]`，附答案或提示。
- 不写“由于篇幅所限/众所周知/综上所述/值得注意的是/让我们/我们可以看到/本章将/水平有限”。
- 不引入新宏包；不改章号；不改既有标签含义。

## 跨章引用

只使用以下稳定章标签（已写入各章第一行）：

`ch:math`、`ch:electrostatics`、`ch:dielectrics`、`ch:boundary`、`ch:magnetostatics`、`ch:magnetic-media`、`ch:maxwell`、`ch:waves`、`ch:radiation`、`ch:relativity`。

引用具体节/公式时，只引用你自己章内的标签，或 v2 中已经存在且你确认不会改的标签；不确定就用“第 N 章”文字（但优先 `\cref{ch:...}`）。

## 物理约定

SI；度规 `(+---)`；傅里叶 `e^{-i\omega t}`；推迟时 `t_r=t-|\vecr-\vecr'|/c`；矢量粗体；单位正体。

## 汇报

完成后只汇报，不要合并、不要 git 操作：

```
章节：chNN
文件：/tmp/edyn-wNN/src/chapters/chNN.tex
页数：xx（目标 xx）
新增/重写节：...
例题：n；图：n；索引：n；标签：n
编译：rc=0；undefined refs=n；overfull=n；missing chars=n
物理修正/存疑：...
未解决：...
```
