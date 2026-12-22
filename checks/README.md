# 三卷例题复算

在仓库根目录使用 Python 3.10 或更新版本。只需标准库，核验过程不访问网络，也不需要安装 TeX。请保留断言，勿加 `-O`。

```bash
python3 -I checks/check.py
```

看到 `All example checks passed.` 表示以下有限例题通过。检查还会核对三卷 TeX 中选出的公式和教材里的证明指令，排版或记号有意变更时请同步检查相应片段。

## 卷一

- 遍历五世界上的 $32^3$ 组三元组，核对介于关系与有向误差。先消去一个积分变量，用 Simpson 求积复核三组质量的双曲面积。
- 用格基的伴随矩阵模行列式编码剩余类，在商图上广度优先搜索。对 $2\le n\le 8$、$1\le h,k<n$ 的 140 组参数逐格比较绕路量。另查旋转判据和等真值数时的最短返回。
- 对照 $P\to Q$ 与 $P\to P$ 的标记。枚举三角形顶点与定向上的置换，以及素数 5、7、11、13 上的射影变换、三点集轨道和稳定子。

## 卷二

可单独核验每个小型数据库。例如在仓库根目录执行

```bash
python3 -I checks/vendor/mmverify.py checks/cases/mp.mm -v 4
```

| 正例 | 在临时目录中生成的反例 | 应在哪一步被拒绝 |
| --- | --- | --- |
| [wnew.mm](cases/wnew.mm) | 把前三个标签换成 `wp wq wp` | 栈顶和目标逐符号比较 |
| [mp.mm](cases/mp.mm) | 交换给出替换的前两个类型标签 | 代入后的实质假设与栈项比较 |
| [dv.mm](cases/dv.mm) | 删去调用处的 `$d x y $.` | 现场须覆盖每一对跨集变量 |
| 同上 | 两边都代入 `x`，同时修订目标 | 两个变量集合须不交 |

脚本检查退出状态及失败原因。`dv.mm` 刻意给语法规则加上互异条件，用来隔离这个机制。`wnew.mm` 中的 `wff` 只断言良构。

另查共轭式、统一判据的单世界反例、式 (8.1) 的四种开关组合，以及 (7.6) 和 (8.5) 的 32 和 512 个输入。高度枚举以教材中的函数为前提，没有从原库重建 383 条改写、385 个开关的约简证书或各项字节计量。

## 卷三

- 在三名字例子中列出 24 个完整词，计算各层残差。枚举共同回答 $\star$ 后的颜色得到预算前沿。相同无序对的两端必须异色，而普通回答可沿用这两个颜色，故这一简化在本例中充分。
- 直接枚举 $S_3$ 四步乘积的成功词与九种策略，核对普通最优宽度和残差宽度。另查 $C_3$ 的两种回答菜单、五个首读数与三个次读数的 32 种报告策略，以及八世界上的不一致形式分支。

这些有限检查不能替代一般证明。

## 核验器与依据

- [mmverify.py 的固定提交](https://github.com/david-a-wheeler/mmverify.py/tree/63a2aa3815cd5bf67892dbfc7f2048cbb177524c) 中的 `mmverify.py` 和 [MIT 许可证](vendor/LICENSE) 原样保存在 `vendor/`。
- [Metamath 语言规范 §4.1.4](https://us.metamath.org/downloads/metamath.pdf#page=133)。
- [A Geometry of Finite Logic，第 4–10 页](https://hexagonmath.org/pdf/2612.01389v1#page=4)。
- [Finite Witness Towers and Proof Width，第 2–13 页](https://hexagonmath.org/pdf/2612.04944v1#page=2)。
