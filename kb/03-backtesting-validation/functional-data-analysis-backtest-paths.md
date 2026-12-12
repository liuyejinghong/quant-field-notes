---
id: bt-functional-data-analysis-backtest-paths
title: "回测路径的函数型数据分析：FoSR / Scalar-on-Function 回归、参考相对曲线与开源实现对照"
domain: 03-backtesting-validation
subdomain: metrics
kind: concept
markets: [equities, futures, crypto-perp, multi-asset]
tags: [functional-data-analysis, fosr, scalar-on-function-regression, backtest-path, penalized-spline, benchmark-relative, metrics]
evidence: empirical
sources:
  - "Ozimek, K. (2026), Performance as a Path: Function-on-Scalar and Scalar-on-Function Regression for Comparing Trading-Strategy Backtest Paths, arXiv:2612.13072 (preprint, 方法学演示)"
  - "Ramsay & Silverman (1997), Functional Data Analysis, Springer; Kokoszka & Reimherr (2017), Introduction to Functional Data Analysis, CRC Press; Crainiceanu, Goldsmith, Leroux & Cui (2024), Functional Data Analysis with R, CRC Press"
  - "Wood, S. N. (2011), Fast stable REML, JRSS-B 73(1); Wood, Pya & Safken (2016), JASA 111(516); Sun & Genton (2011), Functional boxplots, JCGS 20(2)"
  - "refunders/refund v0.1-40 (GPL >= 2, DESCRIPTION) 与 GAA-UAM/scikit-fda 0.10.2.dev0 (BSD 3-Clause) 源码审计"
updated: 2026-12-11
summary: "夏普 / CAGR / MaxDD 把整条回测压成一个数，丢掉优势何时出现、何时反转、如何随基准状态变化；对窗口化净值曲线做 FoSR / SoFR 函数回归可量化策略对参考路径的条件反应度——只是方法学演示，不是 alpha 证明。"
---

# 回测路径的函数型数据分析：FoSR / SoFR 回归、参考相对曲线与开源实现对照

> **核心判断**：Sharpe / CAGR / MaxDD 是把整条资金曲线先压成标量再比较，这一步丢掉的恰恰是“优势何时出现、何时反转、对基准状态多敏感”。把样本外净值切成非重叠窗口的参考相对曲线，用 **FoSR**（函数响应）与 **SoFR**（函数回归元）做带惩罚样条回归，可以把“策略对参考路径的条件反应度”估成系数曲线并直接相减；但现有唯一实证（Ozimek 2026，arXiv 预印本）只是 62 个窗口、单种子随机基线的方法学演示，**不是**可交易 alpha 的证据。

---

## 1. 为什么标量与概率型终点指标看不见路径共变

- 标量指标（Sharpe、累计收益、MaxDD）回答“赚了多少、效率如何、最深亏多少”，都不回答优势**在哪一段**出现、增强或反转，也不回答优势与参考市场自身状态（窗口内回撤深度、累计路径形状）的**条件关系**。
- 概率型改进（Sharpe 的渐近分布、Deflated Sharpe、Bartlett 型小样本修正）只是让“这个数的估计”更可信，被估对象仍是每个评估窗口算一次的单个数字。
- 最接近的既有做法各有缺口：事件研究按事件逐点平均基准相对累计收益；择时文献（Henriksson & Merton 1981）用上行 / 下行两个标量斜率；滚动夏普差是标量序列。FDA 把整条曲线当作观测与推断单位（Ramsay & Silverman 1997；Kokoszka & Reimherr 2017；Crainiceanu et al. 2024），对整条路径联合建模并给出系数曲线与置信带。
- 可视化对应物是函数箱线图（Sun & Genton 2011：band depth 中位曲线、50% 中央区域、形状 / 幅度离群曲线），先看曲线样本再回归。

---

## 2. 构造：参考相对表现路径

设窗口 $i$、窗口内日序 $s \in [0, S]$、主动策略 $X \in \{A, B\}$、参考 $C$（可投资、事先固定、不事后更换的买入持有基准）：

$$
W_i^X(s) = \ln\!\left( \frac{V_X(t_i + s) / V_X(t_i)}{V_C(t_i + s) / V_C(t_i)} \right), \qquad W_i^X(0) = 0
$$

- $W_i^X(s)$ = 策略 $X$ 窗口内累计对数收益减去参考同期累计对数收益，每个窗口起点重置为零；$W_i^C(s) \equiv 0$，只有主动策略的路径是非退化的响应对象。
- 策略对策略的直接对比 $D_i^{AB}(s) = W_i^A(s) - W_i^B(s)$ 由两条路径导出，不单独构造；按 ISO 31000 的风险定义，$W_i^X$ 是对“明确目标 $V_C$”的偏离，不是策略自身收益的属性。
- 窗口必须**非重叠**，否则整条曲线之间会引入序列相关；窗口按日历顺序排列、不可交换，可共享市场状态。

---

## 3. 两个回归：FoSR 与 SoFR

**FoSR**（Function-on-Scalar Regression，函数响应 / 标量回归元）：整条窗口曲线对参考自身的窗口内最大回撤回归

$$
W_i^X(s) = \beta_0^X(s) + \beta_1^X(s)\, Z_i + \varepsilon_i^X(s), \qquad s \in [0, S],\ X \in \{A, B\}
$$

其中 $Z_i = \mathrm{MaxDD}\big(V_C(t_i : t_i + S)\big)$ 对两条拟合完全相同，刻画市场状态而非任一策略的交易决策；$\beta_1^X(s)$ 回答“在每个日序 $s$，一单位参考回撤把策略 $X$ 的相对表现移动多少”。

**SoFR**（Scalar-on-Function Regression，标量响应 / 函数回归元）：窗口终点标量对参考自身的窗口内累计路径回归

$$
Y_i^X = \alpha^X + \int_0^S X_i(u)\, \beta^X(u)\, \mathrm{d}u + \varepsilon_i^X, \qquad X \in \{A, B\}
$$

其中 $Y_i^X = W_i^X(S)$，$X_i(s) = \tilde W_i^C(s) = \ln\big(V_C(t_i + s) / V_C(t_i)\big)$。终点值被选中是因为它不需要内部切点，且是路径的**线性泛函**——这正是下面“免费相减”依赖的性质。

**免费的 A vs B 对比**：两个回归对 $A$、$B$ 使用完全相同的回归元，且固定基下的最小二乘对响应线性，所以配对差系数曲线可由直接相减得到：

$$
\hat\gamma_{\mathrm{FoSR}}(s) = \hat\beta_1^A(s) - \hat\beta_1^B(s), \qquad \hat\gamma_{\mathrm{SoFR}}(s) = \hat\beta^A(s) - \hat\beta^B(s)
$$

成立条件是两条拟合**共享同一固定样条基与同一平滑参数**（不能各自重选）：先各自 REML 拟合作诊断（Wood 2011），再以两个独立估计的逐元素几何均值作为共享平滑参数重拟合（Wood, Pya & Säfken 2016）。论文每个平滑项固定 $k' = 10$ 个 P 样条基函数。

**路径汇总标量**：对 $[0, S]$ 上任意拟合系数曲线 $f$：

$$
\bar f = \frac{1}{S} \int_0^S f(s)\, \mathrm{d}s, \qquad \mathrm{rms}(f) = \sqrt{\frac{1}{S} \int_0^S f(s)^2\, \mathrm{d}s}
$$

$\bar f$ 可跨 $A$、$B$ 与 $\gamma$ 直接比较，但对变号曲线会误导性地偏小；$\mathrm{rms}(f)$ 不会被正负抵消掩盖，回答的是“哪条曲线整体更活跃”而非“净方向”。两者均用梯形求积。

**FoFR**（Function-on-Function）是统一二者的形式推广 $W_i^X(s) = \beta_0^X(s) + \int_0^S X_i(u)\, \beta^X(u, s)\, \mathrm{d}u + \varepsilon_i^X(s)$：二维系数面 $\beta(u, s)$ 需要远多于 62 个窗口才能稳定估计，论文只提出、未拟合。

---

## 4. 实证演示审计（Ozimek 2026，arXiv:2612.13072，预印本）

**设置**（全部取自原文）：

| 项目 | 原文设定 |
| :--- | :--- |
| 数据与切分 | EODHD 日线；`GSPC.INDX` 只用于构造信号回归元与前向目标，`SPY.US` 只用于成交与基准。训练 7,255 行（1993-02-01 至 2021-11-18，约 28.8 年）；样本外 1,254 行（2021-11-19 至 2026-11-18，约 5 年），FDA 阶段只用样本外 |
| 策略 A | 预训练 GAMLSS（JSU 族，$\mu \sim pb(\Delta_t)$、$\log\sigma \sim \Delta_t$）给出 5 日前向收益越过成本盈亏阈值的概率 $p_t$，超过训练集校准阈值 `P_THRESHOLD = 0.5686` 则做多；$\Delta_t$ 为 5 日与 20 日 trailing 均线收益差 |
| 策略 B | 无信息基线：机械与 A 完全相同，入场为独立 Bernoulli 抽样，比率 $\hat p = 970 / 7{,}250 = 0.1338$ 由 A 在**训练期**的交易强度校准；`seed = 42` 单次实现 |
| 策略 C | 买入持有 `SPY.US`，按 \$10,000 本金整股买入 $\lfloor 10{,}000 / P_0 \rfloor$ 股，持有期内不计卖出费用 |
| 共同约束 | \$10,000 起始、整股成交、同一时刻仅一仓、固定持有 $h = 5$ 个交易日、市价单；IBKR Fixed 佣金 $\min(\max(0.005q, 1.00), 0.01V)$ 加交易所费 |
| 窗口 | $W = 20$ 个交易日，$\lfloor 1254 / 20 \rfloor = 62$ 个完整非重叠窗口，末尾 14 日弃用；$S = 19$，20 个格点 |

**终点结果**（Table 4）：A 175 笔、终值 \$13,142.40；B 118 笔、终值 \$18,645.63；C 终值 \$16,415.29。单看终点，随机基线跑赢模型与基准——这个排名本身不是论文的发现，只是回归的原料。

**系数曲线**：

- FoSR：62 个窗口内参考 MaxDD 从 0.71% 到 13.04%（均值 3.60%，标准差 2.77%）。$\hat\beta_1^A(s)$ 从 0.019 缓升到 0.280；$\hat\beta_1^B(s)$ 从约 −0.034 升到 0.750。$\hat\gamma_{\mathrm{FoSR}}(s)$ 从 $s = 0$ 的 +0.053 单调降到 $s = 19$ 的 −0.469，20 个格点仅 2 个为正。
- SoFR：$\hat\alpha^A = -0.18\%$，$\hat\alpha^B = +0.62\%$；$\hat\beta^B(s)$ 在 −0.269 到 +0.049 间摆动，$\hat\beta^A(s)$ 仅 −0.103 到 +0.012。$\hat\gamma_{\mathrm{SoFR}}(s)$ 呈 U 形：两端为正（$s = 0$ 处 +0.098，$s = 19$ 处 +0.165），仅在 $s \approx 8$–11 轻微为负，20 个格点中 12 个为正。

**路径汇总统计**（Table 5 原值；“B/A 倍数”列为按原值计算的 $\lvert B \rvert / \lvert A \rvert$）：

| 量 | FoSR（$s$） | B/A 倍数 | SoFR（$s$） | B/A 倍数 |
| :--- | ---: | ---: | ---: | ---: |
| $\bar\beta^A$ | 0.14962 | — | −0.01464 | — |
| $\mathrm{rms}(\beta^A)$ | 0.16768 | — | 0.03125 | — |
| $\bar\beta^B$ | 0.35756 | 2.39 | −0.04424 | 3.02 |
| $\mathrm{rms}(\beta^B)$ | 0.42348 | 2.53 | 0.09262 | 2.96 |
| $\bar\gamma$ | −0.20794 | — | 0.02960 | — |
| $\mathrm{rms}(\gamma)$ | 0.25710 | — | 0.06234 | — |

只能按列向下读、不能跨列比：FoSR 与 SoFR 的系数曲线单位不同。四个独立比值（均值 / rms × FoSR / SoFR）全部落在 2.4–3.0×，即无信息随机基线对参考路径条件的反应度约为模型策略的 2.4–3.0 倍，终点指标对此完全不可见。FoSR 的 $\bar\gamma$ 与 $\mathrm{rms}(\gamma)$ 量级接近（比值约 1.24），曲线几乎单符号，$\bar\gamma = -0.208$ 本身就是公平摘要；SoFR 的 U 形曲线正负部分抵消，$\bar\gamma = +0.030$ 不足 $\mathrm{rms} = 0.062$ 的一半，此时应读 rms。

**诊断**：两处 FoSR 拟合各项目的有效自由度都远低于基维 $k'$；`mgcv::gam.check()` 的诊断图在 `refund::pffr()` 拟合上报错（包内残差 / 拟合方法与绘图代码不兼容），基充分性表由底层 `mgcv::k.check()` 恢复。SoFR 的 Shapiro-Wilk 对 A（$p = 0.124$）、B（$p = 0.322$）均通过；Cook 距离标记 A 的窗口 {7, 13, 25, 35, 55}、B 的 {6, 7, 43, 55}，与函数箱线图的形状离群窗口（$W^A$ 的 7、35；参考路径的 6、43）部分重合。

---

## 5. 开源实现对照（R `refund` 与 Python `scikit-fda`，源码实读）

| 维度 | R `refunders/refund` v0.1-40 | Python `GAA-UAM/scikit-fda` 0.10.2.dev0 |
| :--- | :--- | :--- |
| 许可证 | 仓库根目录无 LICENSE 文件、GitHub API 识别为空，仅在 `DESCRIPTION` 声明 `GPL (>= 2)` | `LICENSE.txt` 为 BSD 3-Clause（版权方 UAM）；`requires-python >= 3.11` |
| FoSR | `pffr(formula, yind, data, method = "REML", bs.yindex = list(bs = "ps", k = 5, m = c(2, 1)), bs.int = list(bs = "ps", k = 20, m = c(2, 1)), sandwich = "cluster")`：`mgcv::gam` 包装，响应按长格式堆叠（行数 = 窗口数 × 格点数），`ydata` 支持稀疏 / 不规则响应 | `skfda.ml.regression.LinearRegression(coef_basis=None, fit_intercept=True, regularization=None)`：响应为函数时仅支持多元与并发回归元，函数响应下截距须显式给 `coef_basis`；自述仍为实验性 API |
| SoFR | `pfr(formula, fitter, method = "REML")` 配 `lf(X, integration = "simpson", presmooth = NULL)`；另有 `fosr(method = "OLS" / "GLS" / "mix", nbasis = 15, norder = 4, pen.order = 2)` 用 B 样条 + 二阶导惩罚 | 同一 `LinearRegression`，标量响应支持 $\int w(t) x(t)\,\mathrm{d}t$ 项，混合标量 / 函数回归元用 `pandas.DataFrame` |
| 数据结构 | 响应为 $n \times$ 格点数矩阵，或 `fda` 包 `fd` 对象 | `FDataGrid(data_matrix, grid_points, domain_range, extrapolation=None)`，`to_basis(BSplineBasis(n_basis, order=4, knots))` 转基 |
| 平滑参数 | REML / fREML 自动选（`method`），`pffr()` 默认 `sandwich = "cluster"` 按曲线聚类稳健协方差 | `fit()` 内 `compute_penalty_matrix(..., regularization_parameter = 1, ...)` 把 $\lambda$ 硬编码为 1，且默认 `regularization = None` 即**无惩罚**；需自传 `L2Regularization(LinearDifferentialOperator(2), regularization_parameter = λ)` 并自行外层交叉验证选 λ（如 sklearn `GridSearchCV`） |
| FoFR | `ff(X, integration = "simpson", splinepars = list(bs = "ps", k = c(5, 5)), check.ident = TRUE)` 张量积 P 样条 | 未实现（函数响应 + 非并发函数回归元不支持） |

实践陷阱（均来自源码或原文）：

- **基选择**：`pffr()` 对响应索引默认 5 个三次 P 样条 + 一阶差分惩罚（`k = 5`），截距 20 个；`fosr()` 则是 15 个四阶 B 样条 + 二阶导惩罚；论文用 $k' = 10$。基维过低会抹平危机拐点，过高则靠惩罚硬撑——`ff()` 在协方差有效秩（99.5% 方差）低于基维时警告“仅靠惩罚可识别”，低于 4 时建议改用 `ffpc()`。
- **平滑参数与相减条件**：A、B 必须共享基与平滑参数，$\hat\gamma$ 才严格等于配对差；共享几何均值会让噪声更大的一方更平滑、另一方更不平滑，比较的不是两个无约束拟合。skfda 的 $\lambda$ 不自动估计，且 `L2Regularization` 文档称默认惩罚二阶导，代码在 `linear_operator = None` 时实际取 `Identity()`（向零收缩）。
- **积分与网格**：`refund` 默认 Simpson 权重，检测到非等距网格自动改梯形（仅打印 message）；skfda 用 `nquad_vec` 数值积分。回测窗口若含停牌 / 缺失日，先对齐到等距交易日格点。
- **窗口切法**：固定日历窗口保持每条路径的估计期相同，但不反映策略自身的再优化节奏；替代方案是 walk-forward 的样本外持有窗口（Cajas 2025，§15.1）。非重叠是硬约束，重叠窗口会让整条曲线之间序列相关。
- **版本漂移**：`refund` 0.1-40 起 `pffr()` 默认 `sandwich = "cluster"`、`pffrGLS()` 直接报错（其 GLS 协方差校正被判定校准不良）、`pffrSim()` / `coefboot.pffr()` / `qq.pffr()` / `pffr.check()` 改名；`pffr()` 的约束是每个 $t$ 上 $\sum_i \hat f = 0$ 而非 `mgcv` 默认，建议回归元中心化以便截距可解释。

---

## 6. 工程决策规则

1. **先问要提取什么信息**再选回归元 / 响应对：FoSR 的标量回归元可换成状态标签、事前 trailing 收益、VIX 水平；SoFR 的函数回归元可换成参考波动率路径、VIX 路径、参考运行回撤曲线；响应可换成最差点、最低点时刻、短缺面积、均值水平（原文 Table 3）。只有线性泛函响应才保留免费相减。
2. **最小可行流程**：样本外净值 → 等距非重叠窗口 → 参考相对对数路径 $W_i^X(s)$ → 函数箱线图查离群 → FoSR + SoFR 各拟合一次（A、B 共享基与 $\lambda$）→ 报告 $\bar\gamma$ 与 $\mathrm{rms}(\gamma)$ 两个数 → 与终点表并排。
3. **读数规则**：问“净方向”读 $\bar\gamma$（曲线单符号时），问“谁更活跃”读 $\mathrm{rms}$；反应度高不等于风险调整后更差，也可能只是该策略总体方差更大。
4. **不要用它替代**：多重检验校正、DSR、交易成本压力测试、蒙特卡洛 / 置换包络——它回答的是“相对参考的条件结构”，不是“是否有统计显著的 alpha”。

---

## 失效方式与反面证据

1. **只是方法学演示，不是可交易边际的证明**：Ozimek (2026) 为 arXiv 预印本、独立作者单一样本，原文明确声明不主张任一主动策略具备已验证的交易技能，未给出蒙特卡洛覆盖检验、前向检验或 ex-ante 风控层；FDA / FoSR / SoFR 理论本身是同行评审经典，但“回测路径比较”这一应用尚无独立复现。
2. **执行摩擦只建了佣金**：论文用 IBKR Fixed 佣金与交易所费（式 5），但全部市价单成交，**无买卖价差、无滑点、无市场冲击、无借券 / 资金费**，买入持有在样本外不计卖出费用；换成加密永续或期货时，资金费率与冲击会直接改变 $W_i^X(s)$ 的形状。
3. **单种子随机基线**：策略 B 只是 `seed = 42` 的一次 Bernoulli 实现，原文承认换种子可能得到实质不同的结局；2.4–3.0× 的“反应度”可能只反映 B 的总体方差更大（窗口终点值域 −6.81% 到 +8.76%，对 A 的 −6.03% 到 +4.26%），而非参考特定的脆弱性。下结论前应跑多种子蒙特卡洛与置换包络，见 [蒙特卡洛路径重排、块自助法与 White 现实检验](monte-carlo-and-permutation-tests.md)。
4. **窗口切分与边界的任意性**：$N = 62$ 个非重叠窗口对每条 10 维 P 样条系数曲线是偏小样本，置信带在多处包含零；窗口不可交换、存在跨窗口残余自相关与状态持续，日历对齐（起点落在哪一天）会改变 $\hat\beta(s)$ 的形状；14 个尾部交易日被弃用。
5. **平滑与基过拟合**：$\lambda$ 过大抹平危机拐点、过小则拟合噪声；共享平滑参数不是中性的；`mgcv::gam.check()` 的诊断图在 `pffr()` 上报错，意味着常规基充分性诊断要绕道 `k.check()`；skfda 默认无惩罚，直接用高维基会得到剧烈震荡的 $\hat\beta(s)$。
6. **不该用 FDA 的场景**：窗口数 $N < 30$（置信带无信息）；事件驱动、持仓期不规则的策略未经时间规整 / 对齐（曲线长度不等，`ff()` 不允许缺失值）；样本外只有一段持续单边行情（论文中 A 的落后几乎全部集中在 2025–2026 的持续上涨，反转规则结构性空仓）；以及任何把 $\mathrm{rms}(\gamma)$ 当作“风险调整收益”排序的用法。

---

## 关联卡片

- [回测核心评估指标体系与解读陷阱](backtest-metrics.md)
- [超越夏普：Sortino、Calmar、Omega、Ulcer Index 与盈亏期望拆解](risk-adjusted-metrics-deep-dive.md)
- [蒙特卡洛路径重排、块自助法与 White 现实检验](monte-carlo-and-permutation-tests.md)
- [事件研究方法论与统计防坑：CAR/BHAR、日历时间组合与聚簇检验](event-study-methodology-and-pitfalls.md)
- [滚动前推 WFO 与组合清除交叉验证 CPCV](walk-forward-and-cpcv.md)
- [6 层反过拟合与跨标的零重调审计框架](overfitting-six-layer-audit.md)
