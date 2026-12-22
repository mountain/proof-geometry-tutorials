# 从卷二的数字回到证明

先选要核对的问题。所有命令都从教学仓库根目录运行。实验使用 Linux、Python 3.11 或更新版本的标准库，请保持断言开启。输出目录必须是新目录，以免覆盖先前结果。

## 先算一个例子

```bash
python3 -I checks/sylc.py
```

这一步只需 Python 3.10。随书的 [sylc.mm](../checks/slices/sylc.mm) 是固定原库前 1,271 行的逐字副本，保留贡献者和 CC0 声明，范围截止到 `sylc` 的作用域结束。程序另造一份只换证明正文的副本，调用 [独立核验器](../checks/vendor/mmverify.py) 核验两版，再分别计算高度和展开总量。两版各含 60 条逻辑定理。在三项输入高度均为零时，`sylc` 从 14 层变为 6 层，内部公理应用从 44 次变为 8 次。前缀无法计量后来的 `flt3`。

## 从已有记录生成教材表格

```bash
python3 -I replay/run.py --out lab
```

离线核对 [manifest.json](manifest.json) 中五个归档及 216 个成员的 SHA-256，逐包运行原有 `check.py`，再由 [tables.py](tables.py) 从受检记录生成 CSV。可加 `--note 12` 只查一包。不加 `--out` 时仍核对表格，临时文件随运行结束清理。成功提示为 `Record checks OK`，这一步复核了存档和部分有限计算，未运行全库证明核验。

| 卷二 | 在输出目录查哪张表 | 对照材料与读法 |
| --- | --- | --- |
| §4.4 | `9/4-local.csv` | `physical.json` 的局部改写与 `critical.json` 的末端改写分开。前者不降低根高度，后者再降 15 层。 |
| §5 | `10/5-branches.csv` | 以 09 成品起步。`stages.json`、`costs.json`、`extension.json` 分别给出分支高度、改动范围和扩展版开销。 |
| §6.5 | `11/6-declarations.csv` | 从 `family.json` 取 22 种元数的声明字节，比较 `g11n` 与 `g11g`。 |
| §7 | `12/7-callers.csv`、`7-cost.csv`、`7-coefficients.csv` | `counts.json` 中有 383 条旧证明、401 对调用者与引理、491 处调用。`charging.json` 给出四种范围和回本点。`bounds.json` 给出五个高度系数。 |
| §8.1 | `13/8-joint.csv` | `measure.json` 中的 `base,A,B,AB` 均从 11 成品出发。`X` 与 `I` 是分支高度。 |
| §8.3 | `13/8-stock.csv` | `stock,stockC` 比较同一原库改一行前后的高度、全文件字节及逻辑证明解码操作。 |
| §§8.4–8.5 | `13/8-threshold.csv`、`8-bounds.csv` | `critical.json` 按 48,621 个旧目标分类。逐行遍历 `diagram.json` 中的决策图，并比对 `bounds.json` 的上下界。 |

每张表所用的原始 JSON 位于该编号的 `results/`。`inputs/` 是依赖版本、上一步补丁和必要输入，`proofs/` 含新增的 Metamath 语句与补丁。完整补丁和增量补丁有不同起点，请按生成程序应用。归档只收复算脚本、输入、补丁、证明、结果与核验记录。原始研究稿和排版材料不在其中。

### 为什么表里只有九个名字，却要付十五份费用？

`7-callers.csv` 记录替换点。对第二列去重得到 9 条规则，其中 8 条覆盖 488 处，`g12t3` 覆盖 `constrelextdg2` 的三个分支。`7-cost.csv` 的 `needed` 列则列出这些改写实际用到的全部新增引理，包含证明前提和被调用的下层引理。

只看 `three_branches`。三次使用 `g12t3`，它的声明只付一次 533 字节。三个分支还共用 `g12g3` 给出的前提，另付 281 字节。`g12t3` 的证明调用 `g12m`，再付 275 字节。合计 1,089 字节。读者可以查 `proofs/GCP12-Shared-G.mm` 的三个声明，再按 `results/counts.json` 中 `cost.global.helper` 下的 `physical` 逐项相加。`all` 行则计入 15 条，共 4,118 字节。

## 从固定快照重放

```bash
python3 -I replay/run.py --full --out rebuilt
```

另需 Git、C 编译器 `cc`、可连接 GitHub 的网络和数 GB 的临时空间及内存。按 09 至 13 顺序逐包运行，避免同时启动多份全库任务。只重做协同、阈值和计量时可加 `--note 13`，该包自带前置补丁。程序在临时目录取回三个固定提交，应用并重建改写，核验正例和故意破坏的反例，重新计算各包指标，与记录比对。仅在全部所选检查成功后打印 `Full replay OK`。它不改现有工作树中的数据库。

| 依赖 | 固定版本 | 用途 |
| --- | --- | --- |
| [set.mm](https://github.com/metamath/set.mm/tree/4117c0ced28d4395f52d6f28021dbd4e7ee37e20) | `4117c0ced28d` | 全部五包的原库，52,306,702 字节，48,618 条 `$p` 中 48,614 条为逻辑定理 |
| [metamath-exe](https://github.com/metamath/metamath-exe/tree/580b4bd5ae6f2a0d746398b0033cddccba1b418b) | `580b4bd5ae6f` | 从 C 源码编译原生核验器 |
| [ProofScaffold](https://github.com/epistemic-frontier/proof-scaffold/tree/3a3f6ea3140a18e843bebc8a07a226de4e70fa49) | `3a3f6ea3140a` | 使用该版 `src/skfd/verifier/mmverify.py` 独立重放指定数据库并计量 |

完整提交号见每包的 `inputs/pins.json`。原库文件 SHA-256 为 `32a75a33dc781e89c03878a0965294b71a408a632d3dfc958e435f27deaa1767`。若已备好这三份源码，可把三个目录放在同一父目录 `deps/` 下，再执行

```bash
python3 -I replay/run.py --full --sources deps --out local-run
```

本地文件模式不连接网络。它只复制 `set.mm/set.mm`、`proof-scaffold/src/skfd/verifier/mmverify.py` 及 [native-hashes.json](native-hashes.json) 列出的 `metamath-exe/src/` 下 31 个文件。对每个文件验证 SHA-256，并在临时驱动副本中以这一步替代 Git 提交号和工作树检查。其余生成、核验和结果断言不变。此模式只证明实际用到的依赖文件与所列字节相同。

### 哪些版本运行了哪种核验

| 札记 | 原生通过 / 预期拒绝 | 独立核验器实际读取的版本 |
| --- | ---: | --- |
| 09 | 4 / 2 | `before, final, after` |
| 10 | 8 / 3 | `extended, before, after, late` |
| 11 | 4 / 2 | `sweep, base` |
| 12 | 9 / 2 | `original, global` |
| 13 | 22 / 2 | `stock, stockC, base, AB, globalC, two, extra` |

这是运行次数，包含共用基线和专用测试库。以各包 `results/audit.json` 为准，其中 `native` 列出原生核验版本和反例应报的错误，`mmverify` 或 `second` 列出独立核验版本。`run-*.log` 是本次原生日志，`run-audit.json` 是可与存档比对的新结果。原生日志中的读取成功只表示读入文件，还应查找 `All proofs in the database were verified` 或指定的拒绝原因。存档中单独的附加试验日志不自动计入上表。

### 本次重放留下了什么

[本次核验记录](verification.tar.xz) 的 SHA-256 为 `e8f2556f5f684d5bdab66c01c42783ccb2bf4481b003f6daeb9683382e223762`。内有 58 份原生日志和五份本次生成的 `audit.json`。离线命令会核对每条日志中的证明通过信息、定理数或预期错误，并与各包原始审计结果按 JSON 对象比较。五包共 47 次通过、11 次如期拒绝。独立核验器另跑 18 次。两组都含重复基线。

本次环境为 Linux、Python 3.12.16、Git 2.56.1、GCC 14.2.0 和 Metamath 0.200.pre。实际按上述 33 个文件的散列核对依赖。多包并发时内存不足，札记 13 已完成的原生日志和首份独立记录保留，其余六版独立核验及六项计量分批重跑。最后用原脚本的 `audits` 合并比对。五包记录全部相符，札记 12 的 JSON 键顺序有别。仅查看这些记录无法替代自行重跑。

### 三个容易混淆的比较

- 札记 09 的 `flt3lemD` 局部文件区域从 4,818 字节降到 3,752。若只重编码旧证，基线已是 4,803。把末端两处也纳入范围时，原文件减少 1,211 字节。
- 札记 12 的 `original` 保留原排版，`base` 保留推导但统一编码，`global` 再换 383 条证明并计入 15 条引理。只在后两者间相减得到 6,074 字节。
- 札记 13 的 `stockC` 从原库单改 `sylc`，得到 43,200 层。`globalC` 从 12 成品改同一行，得到 41,806 层。385 个开关的最小值仅针对给定候选族和 `flt3` 高度。决策图和上下界程序计算整个族，原生核验器只逐份核验所列版本。

### 另外核对 1,282 条的来历

完整运行第 13 包时会在 `13/8-census.csv` 中逐条列出原库逻辑定理的前后高度和展开总量是否减少。也可以单独下载[固定数据库](https://raw.githubusercontent.com/metamath/set.mm/4117c0ced28d4395f52d6f28021dbd4e7ee37e20/set.mm)并运行

```bash
python3 -I checks/sylc.py set.mm --csv rows.csv
```

[分析脚本](../checks/sylc.py) 独立解析这个固定文件，逐条比较高度并检查展开公理应用数之差为 `36 N(T)`，其中 `N(T)` 计展开后的 `sylc` 次数。输入前缀会交给独立核验器。全库的互异条件和证明合法性由上述完整重放检查。

| 高度 | 展开量下降 | 展开量不变 | 合计 |
| --- | ---: | ---: | ---: |
| 下降 | 42,557 | 0 | 42,557 |
| 不变 | 1,282 | 4,775 | 6,057 |
| 合计 | 43,839 | 4,775 | 48,614 |

筛选 `H_before == H_after` 且 `W_decreased == True`，第一条是 `2falsed`，前后均为 94。
