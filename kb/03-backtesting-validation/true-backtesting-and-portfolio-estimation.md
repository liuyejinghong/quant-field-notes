---
id: bt-true-backtesting-and-portfolio-estimation
title: "True Backtesting 与组合估计：对称、只写、输入收缩、池化与成本"
domain: 03-backtesting-validation
subdomain: overfitting
kind: concept
markets: [futures, equities, multi-asset]
tags: [backtesting, overfitting, true-backtesting, shrinkage, pooling, structural-breaks, transaction-costs, portfolio-optimisation]
evidence: practitioner
sources:
  - "Carver, R. (2026-11), Introducing True Backtesting, qoppac, https://qoppac.blogspot.com/2026/11/introducing-true-backtesting.html"
  - "Carver, R. (2026-11), Optimisation with costs and summary, qoppac, https://qoppac.blogspot.com/2026/11/optimisation-with-costs-oh-please.html"
  - "Carver, R. (2026-11), Why optimising for the left tail of outcomes is like playing chess, qoppac, https://qoppac.blogspot.com/2026/11/why-optimising-for-left-tail-of.html"
  - "Carver, R. (2026-06), Honey I shrunk the weights (instead of the inputs!), qoppac, https://qoppac.blogspot.com/2026/06/honey-i-shrunk-weights-instead-of-inputs.html"
  - "Carver, R. (2026-06), Pooling rule p&l estimates across instruments, qoppac, https://qoppac.blogspot.com/2026/06/one-of-these-things-is-not-like-others.html"
  - "Carver, R. (2026-06), Breaking Badly: finding structural breaks in parameter estimates, qoppac, https://qoppac.blogspot.com/2026/06/breaking-badly-finding-structural.html"
  - "Carver, R. (2026-06), Rolling, rolling, rolling: updating statistical estimates, qoppac, https://qoppac.blogspot.com/2026/06/rolling-rolling-rolling-updating.html"
updated: "2026-12-19"
summary: "不靠单点调参硬拦过拟合：用对称+只写协议压低默会与隐性拟合，再把输入收缩、跨品种池化、断点检验与成本扣减写进组合估计流程。"
---

# True Backtesting 与组合估计：对称、只写、输入收缩、池化与成本

> **核心判断**：防过拟合不是单点调参，而是同时压低**显式拟合、隐性拟合与默会拟合**三层污染，并把输入不确定性、非平稳性、跨品种可比性和交易成本一起写进估计流程。否则即使做了滚动样本外验证，仍会在“选规则、杀规则、调元参数”处把未来信息偷带回回测。

## 1. 三类拟合与 True Backtesting 协议

| 拟合类型 | 定义 | 典型发生位置 | 最小治理动作 |
| :--- | :--- | :--- | :--- |
| 显式拟合（Explicit） | 用样本内数据优化参数 | 参数网格取最优、直接最大化样本内 SR | 滚动或扩展窗口、收缩、稳健估计 |
| 隐性拟合（Implicit） | 依据样本内结果做非正式决策 | 看到结果后杀掉亏损规则、挑最好的一个 | 只写不删（write-only） |
| 默会拟合（Tacit） | 只用“已知会有效”的想法或规则空间 | 规则宇宙、参数边界、X/Y 比例受既有知识左右 | 对称化（同时测试正反方向） |

Carver 提出的 **True Backtesting** 把三项动作叠在一起：对称回测 + 只写回测 + 稳健样本外拟合。

- **对称化**：每个滚动估计窗口内，若某规则变体扣成本前 P&L 为负，就翻转其预测符号，使扣成本前 P&L 转正；扣成本后再做非负权重 MVO，最后把被翻转规则的权重再乘回 $-1$。形式化地：
  $$s_i=\begin{cases}-1, & P_i^{\text{pre}}<0\\ +1, & P_i^{\text{pre}}\ge 0\end{cases},\qquad \tilde{P}_i^{\text{pre}}=s_i\,P_i^{\text{pre}},\qquad w_i^{\text{final}}=s_i\,w_i^{\text{MVO}}$$
  其中 $w_i^{\text{MVO}}\ge 0$ 来自对 $\tilde{P}_i^{\text{pre}}$ 扣成本后的优化。若某规则扣成本后为负，它仍可得到零权重；此时翻转后的权重仍是 0。权重绝对值加总不必为 1，因为杠杆可调。
- **只写不删**：回测中只新增规则，不因表现差把规则永久删除；每条规则只通过权重表达好坏。这样“看到结果后杀掉某规则”的隐性拟合被消除。
- **结果解释边界**：换手率、收益偏度等行为特征需另跑一次“从起点固定最终权重”的样本内回测，但不得用该样本内回测评价业绩；**最优杠杆、可支付交易成本的 P&L 与预期回撤必须取自 True Backtest，绝不得取自样本内回测**。

SP500 期货 EWMAC 示例：速度集合取 $\{2,4,8,16,32,64,128,256\}$，约束 $Y>X$ 后共 $\binom{8}{2}=28$ 组；最终有 8 组权重为负（做均值回归）。加入 carry 后，carry 最终获得约 6% 权重（此前约 10%）；作者强调无论整体业绩是否改善，都不会把 carry 杀掉，而是在未来重新拟合时允许其权重自然变为零或转负。所有这些都是作者自述回测，文中没有给出该 SP500 示例的精确 SR/CAGR 数字。

## 2. 输入收缩 vs 权重收缩

- **输入收缩的默认值**：Carver 在多数组合优化中使用 SR 收缩 0.5、相关系数收缩 0.75；当样本不足 5 年时采用更保守的收缩。作者明确说这些不是普适常数，且收缩曲面往往很平、统计显著性弱。
- **权重平均的负结果**：把 3×3 收缩网格（SR 收缩与相关收缩各取 0、0.5、1）记作 A–J：

| 行（SR 收缩）/ 列（相关收缩） | 0 | 0.5 | 1 |
| :--- | :--- | :--- | :--- |
| 0 | A | B | C |
| 0.5 | D | E | F |
| 1 | G | H | J |

作者测试了 6 种等权组合（AJ、CG、AEJ、CEG、ACGJ、ACEGJ）与 9 种单独收缩，共 15 个候选，在**真实期货数据上的随机 9 规则组合** × 随机品种 × 不同 IS/OOS 长度上比较。结论是**平均权重组合未稳定击败最佳单一输入收缩**：5y/1y 时最优为顶行 B（0.057，D/E/F 为 0.048/0.049/0.043）；1y/5y 时最优为全收缩 J（0.193，对 E 的 0.156，p=0.0；平均权重组合约 0.170–0.179，更接近 J）；5y/5y 与 10y/5y 则中间行表现较好。作者总结为“平均权重不如直接收缩输入”的失败实验。

- **层次区分**：这里的输入收缩作用在**毛 SR 估计与相关矩阵估计**上；[Ledoit-Wolf 协方差收缩与 Black-Litterman](../05-risk-portfolio/mvo-shrinkage-and-black-litterman.md) 针对的是**协方差矩阵 $\Sigma$ 的噪声与病态**。两者都在给 MVO 降噪，但收缩对象、目标和实现层不同，不能互相替代。
- **先收缩、再减成本**：成本比收益更可预测。Carver 更偏好先收缩毛 SR 与相关，再从收缩后的 SR 中扣除各品种成本，而不是先算净收益再做平均；这样既保留成本确定性，又避免把成本与噪声混在一起收缩。

## 3. 跨品种池化、距离阈值与成本栈

### 3.1 跨品种 SR 离散度与 SR 向量距离

214 个品种的测试中，momentum16 的全历史 SR 范围从 $-1.85$ 到 $1.95$；momentum64 为 $-1.0$ 到 $+1.35$；carry10 为 $-0.86$ 到 $1.46$。另做 4 年随机子样本横截面：随机高斯基准下 SR 标准差约 0.50，而真实数据约 0.59（真实数据约多出两成离散度）；这说明品种间确有差异，但差异幅度并不支持把每个品种完全独立估计。

距离定义与随机基准校准的 95% 临界值：

$$d_{ij}=\sqrt{\frac{1}{K}\sum_{k=1}^{K}\left(\widehat{SR}_{i,k}-\widehat{SR}_{j,k}\right)^{2}}$$

| 历史长度 | 1 年 | 5 年 | 10 年 | 20 年 | 30 年 | 40 年 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 95% 临界值（$d$ 大于它才不池化） | 1.65 | 0.74 | 0.53 | 0.37 | 0.30 | 0.26 |

算法：反复找距离最小且低于临界值的品种对，合并成伪品种并重算 SR 向量，直到没有可合并对；214 个品种最终合并为 54 组，其中包含一个 **103 品种巨组**和 **46 个单品种组**。分组结果缺乏资产类别逻辑（如 PLAT 与 REDWHEAT 被合并），且 214 个品种有约 2.3 万对比较，多重比较风险高。

在加入“正反规则都可选”这一更诚实的口径后，池化结果不一致：

| IS/OOS | 最优方法（含反向规则口径） |
| :--- | :--- |
| 5y / 1y | 全部池化 |
| 5y / 5y | 算法池化 |
| 10y / 1y | 不池化 |
| 10y / 5y | 不池化 |

该对比的边界：随机抽取 50 个品种、等权、税前口径。作者因此放弃 SR 向量池化；他仍倾向保留“全池化”作为稳健默认，同时仅把更简单的启发式作为备选：历史不足 5 年用池化估计，超过 25 年用自身估计，5–25 年之间做线性混合。

### 3.2 含成本的优化栈

- **成本上限与剔除阈值**：优化中使用的 SR 成本上限设为 0.01；年 SR 成本超过 0.13 的规则直接剔除（作为速度/成本护栏）；当前 SR 成本超过 0.01 的品种从动态优化中排除。
- **池化毛收益、扣本品种成本**：跨品种池化时先合并毛收益（全品种池化、资产类别池化、品种自身三层各做一次优化），再用**该品种自己的成本**计算净收益并取三层权重的平均。公式可写作：
  $$SR_{i}^{\text{net}}=\operatorname{shrink}\!\left(SR_{i}^{\text{gross}}\right)-c_i,\qquad c_i\le 0.01$$
- **其他结构件**：聚类目标组规模 6；反向权重包装器置于聚类外层；外层滚动窗口用 30 年扩展/滚动（作者另推荐 40 年 EMA，其等价约 28 年 SMA）；最终在收缩后的净 SR 与收缩相关矩阵上做优化。
- 这些阈值（0.01、0.13、6、30/40 年）都是作者的工程默认值，不是从数据中证明的普适常数。

## 4. 结构断点检验与滚动估计

### 4.1 递归双侧 t 检验

- 方法：对某品种/规则配对，前侧子样本从第 1 年起逐步加长（第 1 年对第 2–50 年起步，再比较第 1–2 年与第 3–50 年，依次推进），断点后保留用于估计的数据不少于 5 年。若发现显著断点，则丢弃断点前数据，从断点后重新开始同样的递归扫描。作者把所有 P&L 流按等波动调整，因此比较子样本均值等价于比较 SR：
  $$t=\frac{\bar{r}_A-\bar{r}_B}{\sqrt{s_A^2/n_A+s_B^2/n_B}}$$
- 命中率：1% 临界值下约 13% 的品种/规则配对至少有一个断点；1.8% 有两个、0.4% 有三个、10 个有四个、2 个有五个。放宽到 10% 临界值时，刚过半的配对至少有一个断点。
- 样本外价值：在 8 种 IS/OOS 设定中，**7 种**的最优或与最优无显著差异的是“不采用断点”；只有 1 种断点方案更差。10% 临界值在 4 种设定中最优；多数设定下差异很小。此外，该递归算法无法识别 A-B-A 型反转（会保留最后一段或全部数据）。
- 典型示例：CORN 的 momentum4 断点被算法定在 1982-08-26，而非人眼更偏好的 1989 年之后；这说明自动规则会受“寻找第一个超过阈值断点”的影响。

### 4.2 滚动/指数衰减估计

- 滚动 SR 估计同样没有带来系统性 OOS 增益：30y/1y、30y/5y、40y/1y、40y/5y 等多数设定下，使用全部历史或更长窗口更好；但 40 年设定中 30 年 span 最优，40y/5y 一表中全历史显著更差。10y 样本内时最优窗口约 10–20 年，但差异多数不显著。
- EWM 时间常数换算：pandas 风格 `ewm(span=N)` 的权重衰减为 $\alpha=2/(N+1)$，其精确半衰期为
  $$t_{1/2}=\frac{\ln(1/2)}{\ln\bigl(1-2/(N+1)\bigr)}\approx 0.3466N$$
  等价 SMA 长度约为 $2t_{1/2}\approx N\ln 2$（这里的 EWM/SMA 等价仅指半衰期相同）。因此 30 年 span 的半衰期约 10.39 年（文中记约 10.3 年），约等价 20.8 年 SMA（文中约 20 年）；40 年 span 半衰期约 13.86 年，约等价 27.7 年 SMA（文中约 28 年）。注意不要把 $30\ln 2\approx 20.8$ 误当成 EWM 半衰期——它是等价 SMA 长度。

## 5. 含成本与左尾的鲁棒流程

1. **先定清理规则**：成本 SR 上限 0.01；年 SR 成本超过 0.13 的规则剔除；当前成本超过 0.01 的品种不进动态优化。
2. **再做跨品种层**：池化毛收益并分别按全池化、资产类别、单品种三层估计，最后用本品种成本扣减并取平均。
3. **收缩输入**：先对毛 SR 与相关矩阵收缩，再扣成本；优先中等收缩（如 0.5/0.75），数据不足 5 年时更保守。
4. **稳健优化器**：聚类目标 6 组、反向权重包装、30 年扩展/滚动窗口（或作者另荐的 40 年 EMA）；不依赖单次 IS 最优点。
5. **目标函数看左尾（编者衔接 N4 的综合步骤）**：Carver 在 [概率凯利与分位点优化](../05-risk-portfolio/probabilistic-kelly-withdrawals-and-skew-pricing.md) 中主张最大化指定分位点终值，实务取 10%–25% 左尾分位，而非只看中位数（Kelly）或不可靠的 1% 极左尾；这一目标与组合优化中的收缩/池化互补，而不是替代。
6. **成本账单独核对**：把成本视为比毛收益更确定的一层；优化里“权重好看”不等于扣掉真实换手与滑点后仍为正。

## 失效边界与常见误用

- **证据等级为 practitioner**：以上全部数字来自 Carver 的作者自述回测、真实期货数据上的随机规则组合或蒙特卡洛实验，**不是同行评审论文，也没有实盘审计**；不能把 0.5/0.75、0.01、0.13、6、13%、稳定性阈值当作通用参数或外推为其他频率/市场的保证。
- **默会拟合只能缓解、不能根除**：True Backtesting 仍受规则宇宙、参数边界与起点可想象集的影响；对称化会引入大量亏损变体、拖长学习期。
- **只写协议不等于无偏**：若后来加入的新规则在回测起点不可想象，仍属默会拟合；只写回测给的是过去真实业绩，最优杠杆、可支付交易成本的 P&L 与预期回撤须取自 True Backtest，不得取自样本内固定权重回测。
- **池化与断点检验的统计局限**：SR 向量池化没有资产类别逻辑、存在约 2.3 万对比较的多重检验；启发式的 5/25 年分段只是作者偏好。递归 t 检验功效低、只能找第一个断点、无法识别 A-B-A，且阈值选择本身也是元参数。
- **输入收缩不是协方差收缩**：不要把 Carver 的毛 SR/相关收缩与 Ledoit-Wolf 协方差收缩混为一谈，也不要用权重平均的偶然成功反推“收缩永远无效”。
- **极端分位样本噪声大**：10%/25% 分位比中位数保守，但 1% 分位估计在 bootstrap 下已超出可靠范围；参数估计误差会同时放大杠杆与提款错误。

## 关联卡片

- [滚动前推 WFO 与组合清除交叉验证 CPCV](walk-forward-and-cpcv.md)
- [市场体制识别与结构断点检验](regime-detection-and-structural-breaks.md)
- [过拟合六层审计](overfitting-six-layer-audit.md)
- [均值方差优化脆弱性、Ledoit-Wolf 协方差收缩与 Black-Litterman](../05-risk-portfolio/mvo-shrinkage-and-black-litterman.md)
- [缓冲、换手速度上限与成本感知优化](../05-risk-portfolio/buffering-and-turnover-speed-limit.md)
- [概率凯利、定期提款与偏度定价](../05-risk-portfolio/probabilistic-kelly-withdrawals-and-skew-pricing.md)
- [波动率目标策略](../02-strategies/multi-asset/volatility-targeting.md)
- [Carver 预测缩放与 IDM](../05-risk-portfolio/carver-forecast-scaling-and-idm.md)
- [pysystemtrade 架构](../06-research-systems/pysystemtrade-architecture.md)
