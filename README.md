# 证明的几何：真假、路径与宽度

**The Geometry of Proof: Truth, Paths, and Width**

两个命题概率相同，能否从一个推出另一个？两份证明给出的公式有相同的真值表，核验器都会接受吗？两段历史允许相同的后续，机器就可以把它们合并吗？

**[三卷合订本 · 93 页](proof-geometry.pdf)** 从第 1 页的阅读路线出发。先试三个扉页问题，再点相应章节。合订本把跨卷跳转放在同一个文件内，阅读器不支持链接时，可直接输入路线页上括号里的页码。用书签“阅读路线”可以回到开头。

喜欢分卷读，可以单独下载下表中的 PDF。各卷末尾共 35 道自检题，题目与参考解答可以来回跳转。

| 教材 | 从这里开始 | 文件 |
| --- | --- | --- |
| 卷一《真假、路径与曲面》 | 在五个世界里找出 $P\to Q$ 的反例，再到两张格图里认出它 | [PDF · 38 页](finite-logic-to-aeg.pdf) · [LaTeX](finite-logic-to-aeg.tex) |
| 卷二《从证明路径到证明库》 | 给同一个目标两串指令，找出核验失败的那一步 | [PDF · 30 页](metamath-and-practice.pdf) · [LaTeX](metamath-and-practice.tex) |
| 卷三《证明宽度与等变记忆》 | 依次读 $x,y,x$，最后报告 $y$。重读 $x$ 前能否忘掉它？ | [PDF · 24 页](proof-width.pdf) · [LaTeX](proof-width.tex) |

分卷 PDF 保留各自的目录与页脚页码。把它们放在同一目录，支持本地文件链接的阅读器可以跨卷跳转。

## 第一次读

| 顺序 | 阅读 | 合订本起始页 | 合上讲义后试一试 |
| --- | --- | --- | --- |
| 1 | 卷一 §§1–4、§7 | 6、18 | 找出唯一反例，列出八个插值答案，说明为什么三条边围成的环能被第四个答案填满 |
| 2 | 卷二 §§2–3、§8.1 | 45、61 | 手算 [wnew 的五步栈](checks/cases/wnew.mm)，再解释两处改写为何单用都不降高度，合用却降了 10 层 |
| 3 | 卷一 §6.3 和卷三 §§1–5 | 16、73 | 在三个名字的例子中分别算出 10 和 11，指出哪两个最小值不能同时取得 |

学过集合、命题逻辑和初等概率就可以开始。卷一 §4.2 先比较同一个世界早添、晚添的贡献。若不熟悉二重积分，读完 §4.4 的小框，可以先去 §4.5 核对差额。第一次遇到群作用，可以先只允许恒等变换。

## 第二遍读

初读卷二 §8.1 时，只需把 `flt3` 当作终点名，算出 $\max(X,I)+9$。初读卷三可以在 §5 停下。想追问公式的来历，可从下面三张表接着读。

| 先查一页 | 分卷页码 | 合订本页码 | 带着问题回读 |
| --- | ---: | ---: | --- |
| 卷一 §§8–11 几何符号 | 19 | 20 | §8.3 两个点都读作 3，下一次读数怎样把它们分开？§9.3 两幅图都有 19 个成立格，哪幅图里的 $c$ 是反例？ |
| 卷二 §§4–8 引理标签与基线 | 11 | 50 | §8.3 和 §8.1 从同一高度起算吗？再读 §§8.4–8.5，把其余开关全关，看两处改写如何重现第一遍的四行表。 |
| 卷三 §§6–10 宽度符号 | 11 | 80 | §8.1 只给 $x$，哪些特征可以计算？§8.2 重做纸条题，区分选定策略的 $p$ 个状态和完整记录的 $p^2$ 种残差。 |

## 按问题选读

- **几何怎样保留推理的信息？** 卷一 §§5–7 讲输送、量词和共同观察。§§8–11 由上半平面和 $\Gamma_4$ 走向 Eisenstein 格、Goldberg 细分、方向覆盖和证明路径。§12 区分已证联系和开放问题。
- **缩短一份证明，能省下多少？** 卷二 §§4–8 依次讨论共享见证、临界路径、统一量词输送、383 条证明中的参数化引理和两处改写的协同。§9 说明怎样固定目标、编码、基线与计量范围。
- **最少要记多少状态？** 卷三 §§1–5 对比后缀识别、局部等变选择、重放任务及只执行一棵树。§§6–10 研究区间子群乘积、等变集合截面、正反向观察、不变补和形式分支。

## 在本地核验例题

使用 Python 3.10 或更新版本，在仓库根目录运行。核验过程不访问网络。

```bash
python3 -I checks/check.py
```

[复算说明](checks/README.md) 列出了有限枚举范围、Metamath 正反例与核验器版本。想先读一个完整的小数据库，可以从 [wnew](checks/cases/wnew.mm)、[mp](checks/cases/mp.mm) 和 [互异条件](checks/cases/dv.mm) 开始。

卷二的全库实验数字来自研究札记 09–13。脚本能重算印出的高度函数，未从完整 `set.mm` 重建历史改写和最优性证书。有限例题的通过范围也不涵盖一般定理的证明。

## 从源码编译

使用含 XeLaTeX、latexmk、ctexart、Fandol 中文字体、TikZ 和 tcolorbox 的 TeX Live。在仓库根目录执行以下命令，由 latexmk 重编至目录与交叉引用稳定。

```bash
for f in finite-logic-to-aeg metamath-and-practice proof-width; do
  latexmk -xelatex -interaction=nonstopmode -halt-on-error "$f.tex" || exit 1
done
```

如需生成合订本，在上述步骤完成后，用装有 `pypdf` 6.x 的 Python 环境执行下列命令（已用 6.21.4 测试）。分卷编译和例题复算均无需此依赖。

```bash
python3 -I tools/bind.py
```

[合订脚本](tools/bind.py) 从分卷读取章节位置，给[阅读路线](tools/reader.tex)填入合订页码，保留各卷书签，并将跨卷引用改为文档内跳转。外部文献仍指向原网址。

## 文献与版本

- [A Geometry of Finite Logic](https://hexagonmath.org/2612.01389v1) 是五世界、插值与周期格例子的主要依据。
- [Moving Observers in Finite Logic](https://hexagonmath.org/2612.04202v1) 和 [A Geometry of Proof](https://hexagonmath.org/2612.04209v1) 讨论观察与证明的几何。
- [Finite Witness Towers and Proof Width](https://hexagonmath.org/2612.04944v1)（R2，2026-12-20）是卷三的主要依据。
- [Metamath: A Computer Language for Mathematical Proofs](https://us.metamath.org/downloads/metamath.pdf) 是卷二核验规则的参考书。

苑明理已提交的论文以 [Hexagon 作者页](https://hexagonmath.org/users/user_99d01120-494c-448b-8759-e133a584b5cb) 所列题名、编号、版本和日期为准。各卷末尾列有其他依据。内部札记、讨论稿、教学整理稿和 Metamath 原书作为补充材料，均不列作 Hexagon 提交物。
