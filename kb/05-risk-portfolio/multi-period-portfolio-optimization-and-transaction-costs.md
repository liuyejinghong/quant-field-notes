---
id: risk-multi-period-portfolio-optimization-and-transaction-costs
title: "多期组合优化与交易成本：SPO / MPC、aim portfolio 与交易净额化"
domain: 05-risk-portfolio
subdomain: portfolio-construction
kind: concept
markets: [equities, futures, multi-asset]
tags: [multi-period-optimization, model-predictive-control, transaction-cost, aim-portfolio, trade-netting, turnover, cvxportfolio]
evidence: peer-reviewed
sources:
  - "Gârleanu, N. & Pedersen, L. H. (2013), Dynamic Trading with Predictable Returns and Transaction Costs, Journal of Finance 68(6), 2309–2340"
  - "Boyd, S., Busseti, E., Diamond, S., Kahn, R. N. et al. (2017), Multi-Period Trading via Convex Optimization, Foundations and Trends in Optimization"
  - "DeMiguel, V., Martín-Utrera, A., Nogales, F. J. & Uppal, R. (2020), A Transaction-Cost Perspective on the Multitude of Firm Characteristics, Review of Financial Studies 33(5), 2180–2222"
  - "cvxgrp/cvxportfolio (GPL-3.0)：LICENSE 审计（master 分支）"
  - "cvxgrp/cvxportfolio cvxportfolio/costs.py 源码审计（TransactionCost / StocksTransactionCost / StocksHoldingCost / HoldingCost）"
  - "cvxgrp/cvxportfolio cvxportfolio/policies.py 源码审计（MultiPeriodOptimization / SinglePeriodOptimization）"
  - "cvxgrp/cvxportfolio cvxportfolio/risks.py 与 cvxportfolio/constraints/constraints.py 源码审计（FactorModelCovariance / FactorNeutral / FixedFactorLoading / MarketNeutral / TurnoverLimit）"
  - "cvxgrp/cvxportfolio cvxportfolio/simulator.py 源码审计（MarketSimulator.optimize_hyperparameters / StockMarketSimulator）"
  - "Daniele Bianchi & Jiao (2026), Trading Costs and Machine-Learning Return Forecasts, SSRN 7617338（preprint；primary）"
updated: 2026-12-21
summary: "把 alpha、风险、交易成本与持有成本写进同一个凸目标，并用有限视野 MPC 只执行第一步，才能同时决定持有什么与换得多快；成本项让更多特征变得可用，而开源实现的默认成本参数系统性偏乐观。"
---

# 多期组合优化与交易成本：SPO / MPC、aim portfolio 与交易净额化

> **核心判断**：交易成本不是回测末尾的“扣分项”，而应是优化目标里的一个可微凸项。只有把 alpha、风险、交易成本与持有成本放进同一个凸问题，并用有限视野 MPC 只执行第一步，才能同时回答“该持有什么”和“该以多快速度换过去”——单期最优解在多期世界里最主要的错误不是选错标的，而是选错调仓速度。

---

## 1. 单期优化（SPO）：四项式与凸性条件

给定 alpha 预测 $\alpha$、风险矩阵 $\Sigma$、当前权重 $w^-$ 与约束集 $\mathcal{C}$，单期优化求解：

$$\max_{w}\ \alpha^{\top}w-\frac{\gamma}{2}\,w^{\top}\Sigma w-\operatorname{tc}\left(w-w^{-}\right)-\operatorname{hc}\left(w\right)\quad\text{s.t.}\ w\in\mathcal{C},\ \mathbf{1}^{\top}w=1$$

四项依次是**预期 alpha 收益**、**风险惩罚**（$\gamma$ 为风险厌恶系数，与 §2 一维推导口径一致）、**交易成本**与**持有成本**。持有成本最容易被漏掉：融券费按空头名义逐期计提，是空头仓位上的一项线性负收益，因此它既进成本，也构成做空容量的隐性上限。

交易成本写成美元交易额 $x$ 的函数，由三段组成：

$$\operatorname{tc}(x)=a\lvert x\rvert+\frac{b\,\sigma\,\lvert x\rvert^{3/2}}{\sqrt{V}}+c\,x$$

| 组成 | 函数形式 | 量纲检查 | 经济含义 |
| :--- | :--- | :--- | :--- |
| 比例摩擦 | $a\lvert x\rvert$ | $a$ 无量纲，乘美元仍是美元 | 半买卖价差与双边对称比例佣金/规费（买卖均扣费） |
| 市场冲击 | $b\sigma\lvert x\rvert^{3/2}/\sqrt{V}$ | $\lvert x\rvert^{3/2}$ 除以 $V^{1/2}$ 得美元 | [平方根冲击律](../04-execution-microstructure/market-impact-kyle-amihud-sqrt.md)的总成本形式 |
| 方向偏差 | $c\,x$ | $c$ 无量纲，带符号 | 执行期漂移（如 `-r_{open->close}`）或买卖不对称费率；若用于刻画不对称费率须满足 $a\ge\lvert c\rvert$ 以保证总成本非负 |

**凸性条件与不动区间**：$\lvert x\rvert^{p}$ 在 $x\neq 0$ 处的二阶导为 $p(p-1)\lvert x\rvert^{p-2}$，故凸性要求 $p\ge 1$；开源实现把这条写成硬校验，$p<1$ 直接报语法错误，而不是“给出一个更差的解”。三个边界必须分清：

- $p=1$（$a\lvert x\rvert$，$a>0$）仍是凸函数，但在原点不可微（次梯度区间为 $[-a,a]$），**会**内生地产生不动区间 $\lvert \alpha_i - \gamma(\Sigma w)_i\rvert \le a$；不过它缺乏严格曲率，若各期 alpha 与风险不变，优化器在“拆成多笔小单”与“一笔大单”之间成本相同；
- 纯 $p>1$（如 $a=0$ 且仅保留 $p=1.5$ 的冲击项）对 $x\neq 0$ 严格凸，但原点边际成本趋于零，模型**不会**内生产生不动区间（这也直接连到 §5 陷阱 1：默认 `a=0.` 会让不动区间整体消失）；
- 固定最低佣金、按笔收费与整手约束属于**非凸摩擦**（$p=0$ 示性函数或整数约束，不是 $p=1$），无法直接写进凸目标，这正是工程上仍需缓冲区或混合整数规划的原因。

优化变量其实是权重变动 $z$（占组合市值比例），实现内部换算成美元交易额 $x=z\cdot PV$ 计成本，再除以 $PV$ 回到收益口径；在 $c=0$（或各资产 $c$ 相同且满足自融资 $\sum_i z_i=0$ 使 $c\sum_i z_i=0$）时简化为：

$$\text{cost}_{\text{weight}}(z)=a\lvert z\rvert+b\,\sigma\left(\frac{PV}{\hat V}\right)^{1/2}\lvert z\rvert^{3/2}$$

同一个权重变动，规模越大成本越高，且按 $\sqrt{PV}$ 放大——这就是容量测算必须在优化器内部完成、而不能事后统一扣点的原因。

### 成本放置的上下游关系

Bianchi & Jiao (2026) 比较的是**训练期重加权**与**组合/交易规则层成本控制**：仅按流动性加权持仓将月成本从 219bp 降至 79bp（净 Sharpe $-0.38 \to -0.30$），在此基础上叠加交易阈值规则（只有预测超过半价差才调仓，**双规则并用**）将换手从 $49\%$ 降到 $20\%$、月成本从 79bp 降到 33bp、净 Sharpe 从 $-0.30$ 提到 $0.42$，而训练期向流动股重加权的增益不显著甚至为负。本卡的多期凸优化则处理第三层：在给定预测与成本函数后，把比例成本与冲击成本写进目标函数，求最优调仓速度。三者是上下游互补——训练期决定预测质量，交易规则层过滤不值得支付的微调，凸优化决定剩余调仓的路径与速度；阈值规则不能替代凸优化，凸优化也不能自动修复一个换手过高、预测噪声过大的信号。完整实验见 [ML 组合的交易成本放置](ml-portfolio-trading-cost-placement.md)。

## 2. Gârleanu–Pedersen：部分调仓与 aim portfolio

Gârleanu 与 Pedersen（2013，*Journal of Finance* 68(6), 2309–2340）在“预测子均值回归 + 二次交易成本（等价于线性冲击）”的设定下，给出了多期最优解的闭式结构。核心结论只有两条：

1. 最优策略不是每期跳到当期 Markowitz 最优，而是**向 aim portfolio 部分调仓**；
2. aim portfolio 是**当期 Markowitz 组合与未来各期期望 Markowitz 组合的加权平均**，且**衰减慢的 alpha 预测子权重更高、衰减快的更低**。

### 一维标量示意（本卡推导，非原文系数）

把组合压缩成单一仓位 $w_t$，alpha 服从 $\alpha_{t+1}=\rho\alpha_t$，风险为 $\frac{\gamma}{2}w_t^2$，交易成本为 $\frac{\kappa}{2}(w_t-w_{t-1})^2$，两期问题为：

$$\max_{w_1,w_2}\ \alpha_1w_1+\beta\alpha_2w_2-\frac{\gamma}{2}\left(w_1^2+\beta w_2^2\right)-\frac{\kappa}{2}\left(w_1-w_0\right)^2-\frac{\beta\kappa}{2}\left(w_2-w_1\right)^2$$

两期一阶条件联立，得到“部分调整”形式的解：

$$w_1=\phi\,w_0+(1-\phi)\,w^{\text{aim}},\qquad \phi=\frac{\kappa}{\gamma+\kappa+\beta\kappa\gamma/(\gamma+\kappa)}\in(0,1)$$

$$w^{\text{aim}}=\frac{1}{\gamma}\left[\frac{\gamma+\kappa}{\gamma+\kappa+\beta\kappa}\,\alpha_1+\frac{\beta\kappa}{\gamma+\kappa+\beta\kappa}\,\alpha_2\right]=\frac{\alpha_1}{\gamma}\cdot\frac{\gamma+\kappa+\beta\kappa\rho}{\gamma+\kappa+\beta\kappa}$$

- 方括号内两个权重之和恒为 1，所以 aim **就是**当期与下期 Markowitz 组合 $\alpha_1/\gamma$、$\alpha_2/\gamma$ 的凸组合；
- $\phi$ **与 $\rho$ 无关**（每期补缺比例 $1-\phi$ 由 $\gamma,\kappa,\beta$ 决定），$\rho$ 改变的是 aim 的目标尺度：$\rho\to 1$（alpha 持久）时 $w^{\text{aim}}\to\alpha_1/\gamma$，目标规模不缩水；$\rho=0$（alpha 一期即消失）时因下期需付双边平仓成本，aim 被压缩到静态最优的 $\frac{\gamma+\kappa}{\gamma+\kappa+\beta\kappa}$ 倍；
- $\kappa\to 0$ 时 $\phi\to 0$，退化为每期直接跳到 Markowitz 最优；$\kappa\to\infty$ 时 $\phi\to 1$，完全不交易。

数值自检（取 $\gamma=\kappa=\beta=1$、$\rho=0.9$）：$w^{\text{aim}}=0.967\,\alpha_1$（静态最优为 $\alpha_1$），$\phi=0.4$，每期补 60% 的缺口，从空仓 $w_0=0$ 出发的第一步为 $w_1=0.58\,\alpha_1$；把 $\rho$ 换成 0，$\phi$ 仍是 $0.4$，aim 掉到 $0.667\,\alpha_1$，第一步降至 $w_1=0.40\,\alpha_1$。方向与“慢衰减 alpha 权重更高”一致。

多资产版本把 $1/\gamma$ 换成 $\gamma^{-1}\Sigma^{-1}$、把 $\alpha_t$ 换成按衰减加权的 alpha 向量，其调仓速度矩阵须解矩阵 Riccati 方程，工程落地中通常直接改用下节的数值凸规划 MPC。

## 3. Boyd et al.：凸 MPC 的多期优化

Boyd、Busseti、Diamond、Kahn 等（2017，*Foundations and Trends in Optimization*）把 SPO 扩展为有限视野的最优控制问题：决策变量是每一步的交易 $z_1,\dots,z_H$，状态按 $w_t^+=w_{t-1}^++z_t$ 演化，每一步强制 $\sum_i z_{t,i}=0$（不改变净敞口与杠杆），四项式沿视野累加，最后**只执行第一步** $z_1$，下一期用新信息重解。

三个工程要点：

1. **视野 $H$ 与终结约束**：`terminal_constraint` 施加在最后一步的持仓后权重上，用来替代“视野之外”的世界。它既是防止末端行为失控的补丁，也是失真源——越靠近末端，规划越像被强制平仓或强制回基准。
2. **只执行第一步**：MPC 的价值来自“我知道明天还会交易，所以今天不会把单打满”。若把整条规划轨迹当开环调度执行，就丢掉了每期重解带来的信息更新，退化成一次性大额计划。
3. **凸性在编译期校验**：实现对每一步逐项检查 `is_dcp()` 与 `is_concave()`，不满足直接抛 `ConvexSpecificationError` / `ConvexityError`；`SinglePeriodOptimization` 只是视野为 1 的特例。这意味着任何非凸成分（固定费、最低佣金、整手）都无法直接塞进目标，只能近似或外置。

经济上最容易被误解的一点是**多期第一步与单期解的大小关系取决于 alpha 衰减速度**，并非总是更小。对照 §2 两期标量（空仓 $w_0=0$、$\gamma=\kappa=\beta=1$）：单期解只看一期收益，给出 $w_1^{\text{SPO}}=\frac{\alpha_1}{\gamma+\kappa}=0.50\,\alpha_1$；而多期第一步与单期解之差在空仓出发时与 $(\gamma+\kappa)\rho-\gamma$ 同号——当 $\rho>\frac{\gamma}{\gamma+\kappa}$ 时（如 $\rho=0.9$，$w_1^{\text{MPO}}=0.58\,\alpha_1>0.50\,\alpha_1$），多期第一步**反而更大**，因为持久 alpha 能在未来多期继续赚取收益、值得今天多迈一步（但仍小于无成本静态最优 $\alpha_1$）；只有当 alpha 快速衰减（$\rho<\frac{\gamma}{\gamma+\kappa}$，如 $\rho=0$ 时 $w_1^{\text{MPO}}=0.40\,\alpha_1<0.50\,\alpha_1$），明天就得付反向平仓成本，多期第一步才比单期更保守。MPC 能在同一个凸框架下自动区分这两种情形，SPO 不能。

## 4. 交易净额化：成本让更多特征变得可用

DeMiguel、Martín-Utrera、Nogales 与 Uppal（2020，*Review of Financial Studies* 33(5), 2180–2222）的结论很反直觉：不计交易成本时，最优组合中约 **6** 个公司特征联合显著；纳入现实交易成本后，这个数字升到 **15**。

机制不是“成本让弱信号变强”，而是**净额化**：每个特征给出各自的合意调仓，多个特征叠加后，同一只股票上的买卖方向经常互相抵消，个股层面的净交易额远小于各信号目标交易额之和。成本作用在净交易额上，于是新增一个特征的边际成本取决于“它的目标交易与既有交易的抵消程度”，而不是它自己的换手。推论有三条：

1. 评估新因子必须看**组合层净交易**，用单因子换手去估成本会系统性高估；
2. 只要新增信号的合意交易与既有组合存在净额抵消，其边际交易成本就低于独立换手口径（在 DeMiguel et al. 2020 的美股特征样本中表现为可承载的显著特征数上升）；
3. 这与跨账户、跨机构的内部撮合是两件事：这里的抵消发生在**同一个组合、同一批股票**的净额上，不需要任何外部对手方。

## 5. 开源实现审计：`cvxgrp/cvxportfolio`（GPL-3.0）

该库是 Boyd et al. (2017) 凸优化 SPO/MPO 框架最完整的开源实现（GPL-3.0 copyleft，本卡只转述签名与机制、零摘抄；注意源码实现的是数值凸规划，不含 Gârleanu–Pedersen 解析 aim portfolio）。`MultiPeriodOptimization(objective, constraints=(), include_cash_return=True, planning_horizon=None, terminal_constraint=None, fallback_solver='SCS', benchmark=AllCash)` 负责多期，`SinglePeriodOptimization` 继承它并把视野压到 1；成本在 `costs.py`，风险与约束在 `risks.py` 与 `constraints/`，模拟与超参搜索在 `simulator.py`。

四个真实陷阱，按“最容易被静默忽略”排序：

1. **默认半价差为零，且默认数据层没有报价**。`TransactionCost(a=0., b=None, ..., exponent=1.5, c=None)` 与 `StocksTransactionCost(a=0., pershare_cost=0.005, b=1.0)` 的默认 `a=0.` 让半价差项整体消失；而自带数据接口只提供 OHLCV、不含买卖价差，想填也无从填起。对大盘高流动性股票，半价差往往就是成本主项，漏掉它会让回测系统性偏乐观。
2. **默认融券费 5% 是偏乐观的粗估**。`StocksHoldingCost` 默认 `short_fees=5`（年化 5%），源码注释自陈对流动美股只是粗糙且偏乐观的近似；真实券源里 special 券的费率可以差出数量级，而借不到的券不是“贵一点”，是根本建不了仓。
3. **`FactorNeutral` 约束的是总权重，不是主动权重**。它写的是 $F^{\top}w^{+}=0$（源码中 $F$ 为资产因子载荷矩阵），把持仓后的绝对因子暴露压到零；若目标只是“相对基准中性”，必须改用 `FixedFactorLoading` 并把目标设成基准暴露。两者混用会悄悄改变风险预算与跟踪误差，而回测曲线未必立刻报警。
4. **`MarketSimulator.optimize_hyperparameters(..., objective='sharpe_ratio')` 是样本内最大化**。它最多迭代 100 轮，直接在回测目标上搜超参；不切样本外、不做多重检验校正，得到的“最优成本参数/风险厌恶”只是对历史路径的拟合，还会把成本模型与策略参数一起过拟合。

另外两条值得记住的机制：`FactorModelCovariance` 的风险项作用在**主动权重** $(w^{+}-w_{\text{bm}})$ 上（与第 3 条的 `FactorNeutral` 口径不同，两者本来就是不同类，不能互相替代）；持有成本在模拟中按真实期间长度折算，周末与假日的每期费率并不相同。

## 6. 失效方式与反面证据

1. **视野截断（horizon truncation）**。$H$ 太短，MPO 退化成 SPO，无法计入多期收益摊薄与往返平仓成本；$H$ 太长，远端 alpha 的预测误差被放大，末端约束一收紧就出现“为满足终点而做的假交易”。判断标准不是 $H$ 多大，而是“$H$ 之外还有多少 alpha 与多少成本被忽略”。
2. **成本参数标定误差**。$b$ 与 $a$ 由历史成交回归得到，本身有时变性与状态依赖；用平静期的冲击系数跑危机期回测，会把最该保守的地方算成最便宜。按本卡模型标度，二次成本下最优换手与 $\kappa^{-1}$ 成正比（参数错 2 倍，换手错 2 倍），$3/2$ 次幂冲击下与 $b^{-2}$ 成正比（参数错 2 倍，换手错 4 倍）。
3. **成本参数与策略超参联合过拟合**。把风险厌恶、成本乘子放进回测净夏普里一并搜索（§5 陷阱 4 即为一例），会让成本模型向历史噪声让步；正确做法是成本参数只由独立成交账本标定，策略超参在样本外冻结评估。
4. **非凸费用破坏整套推导**。固定最低佣金、按笔收费、整手约束、阶梯返佣都不是凸的，$p<1$ 的实现甚至直接拒收；此时不存在可解的凸全局最优，只能退回缓冲区/限速这类启发式，或解混合整数规划。
5. **无比例项时的原点零边际成本**。当 $a=0$ 且仅保留 $p>1$ 的冲击项时，原点边际成本为零；若撮合层同时忽略最小变动价位、固定费与价差，优化器会把调仓切得无限细碎，在回测里虚增收益。
6. **忽略横截面冲击（cross-impact）**。成本模型只看自身交易占成交量的比例，不看同行业、同因子上的同业同时调仓；拥挤交易下的真实冲击远高于单账户模型，这部分风险不在目标函数里。

## 关联卡片

- [市场冲击理论：Kyle's Lambda、Amihud 非流动性与平方根冲击定律](../04-execution-microstructure/market-impact-kyle-amihud-sqrt.md)
- [调仓缓冲区 No-Trade Band 与交易成本“限速规则”](buffering-and-turnover-speed-limit.md)
- [ML 组合的交易成本放置：训练期重加权 vs 交易阈值规则](ml-portfolio-trading-cost-placement.md)
- [连续权重到可成交离散组合：整手、最小名义额、最低佣金与保证金联合取整](discrete-portfolio-rounding-and-lot-constraints.md)
- [均值方差优化脆弱性、Ledoit-Wolf 收缩与 Black-Litterman](mvo-shrinkage-and-black-litterman.md)
- [EMN 因子中性化与特质波动率定仓](../02-strategies/equities/market-neutral-factor-neutralization-and-idiosyncratic-sizing.md)
- [交易成本分析 TCA 四项拆解](../04-execution-microstructure/slippage-decomposition-tca.md)
- [主动管理基本定律与有效下注宽度](fundamental-law-of-active-management-and-breadth.md)
- [GitHub 量化交易高含金量开源生态全景与选型指南](../06-research-systems/open-source-quant-projects-landscape.md)
- [PMS 组合再平衡引擎：凸求解器契约、四级确定性降级阶梯与篮子原子预锁流水线](../06-research-systems/pms-portfolio-rebalance-engine-and-solver-fallback.md)
