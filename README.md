# 证明的几何：真假、路径与宽度

**The Geometry of Proof: Truth, Paths, and Width**

本仓库包含三卷配套 LaTeX 教学文档及其编译产物（XeLaTeX，ctexart，Fandol 中文字体）：

1. 卷一《真假、路径与曲面》；
2. 卷二《从证明路径到证明库：Metamath 导引与算术表达式几何的五个务实案例》；
3. 卷三《证明宽度与等变记忆：有限见证塔》。

**文献依据。** 苑明理已提交的论文，以 [Hexagon 作者页](https://hexagonmath.org/users/user_99d01120-494c-448b-8759-e133a584b5cb) 所列题名、Hexagon 编号、版本和日期为准。内部研究札记、讨论稿、教学整理稿与 Metamath 原书只作补充；不作为 Hexagon 提交物。

## 卷一：《真假、路径与曲面》

- `finite-logic-to-aeg.tex` — 源文件
- `finite-logic-to-aeg.pdf` — 36 页（第二版视角修订）

内容：加权真值世界的距离 → 蕴含的度量介于解释 → 由距离恢复连接词 → 插值区间与双曲面积 → 连接词作为输送算子 → 柱集、伴随与见证的等变选择 → 决策树与可观察复形 → Cayley 模型与 Γ₄ → Eisenstein 整数、L 形最短距离图与 Goldberg 细分 → 三方向、三重覆盖和证明输送 → Γ₄ 与 Eisenstein 乘法在有限域边界上的会合 → 融合图景与开放问题。

第二版修订将“路径轴”和“宽度轴”并列：§6 增加等变记忆的前瞻，§7 提升为通向 proof width 的主线，§10.4 明确 \(T,X,K\)、栈峰 \(X\)、逻辑高度 \(H\) 与 proof width 的区别，§12 加入通向卷三的宽度连接与两条并行轴的补记。

## 卷二：《从证明路径到证明库》

- `metamath-and-practice.tex` — 源文件
- `metamath-and-practice.pdf` — 27 页

内容：Metamath 的最小学法（关键字、frame、`$d`、RPN 栈、统一、压缩证明）→ 证明高度与六种读数 → 札记 09–13 的五个务实案例：轨道与共享见证、顺序与临界路径、统一量词输送、参数化引理在 383 条证明中的复用、两处改写“单用无效、合用生效”的严格协同 → 可重复的核验工作流、成本与边界。

观点修订：开篇增加“本卷没有测量 proof width”的范围框；第 4 章补入稳定子宽度；第 7 章补入“三组最优 profile 也不能常数因子控制单棵证明成本”的警示；第 9 章工作流与“七个容易造假的比较”增补状态宽度与多指标不可加性的条目。

## 卷三：《证明宽度与等变记忆：有限见证塔》

- `proof-width.tex` — 源文件
- `proof-width.pdf` — 21 页

内容：split/choice 策略与 witness tower；后缀残差 \(R_k\) 与最小语言商；局部等变选择 \(B_k\) 与稳定子必须保留；重放策略的冲突图 \(U_k\)；单棵证明 \(E_k,C_\Gamma\) 及逐切最小与全局最小的无界差距；区间子群乘积的精确宽度；群作用的集合截面；有限 Abelian 世界中的正向观察、反向字符检验与仿射证明；\(p^{r_k}=p^{d_k}p^{r_k-d_k}\)；不变补与三个宽度同时可达；形式分支的存在性；有限检查与边界。

主要依据：Mingli Yuan, *Finite Witness Towers and Proof Width: equivariant memory for continuations and strategies*, Hexagon 2612.04944v1 (R2, 2026-12-20)，以及其前作 *A Geometry of Proof* (2612.04209v1)、*Moving Observers in Finite Logic* (2612.04202v1)。

## 核验例题

用 Python 3.10 或更新版本在仓库根目录执行 `python3 -I checks/check.py`。程序不访问网络。覆盖范围和验证器版本见[复算说明](checks/README.md)。卷二的全库计量引自研究札记，程序只检查所列小型数据库和印出的高度函数。

## 编译

```bash
cd proof-geometry-tutorials
for f in finite-logic-to-aeg metamath-and-practice proof-width; do
  latexmk -xelatex -interaction=nonstopmode -halt-on-error "$f.tex"
done
```

三卷互相链接；卷一是路径与曲面，卷二是 Metamath 账本，卷三是 proof width 与等变记忆。三卷均以教学性整理为主，不是原文的替代品；证明细节、数值与验证范围以原文为准。
