---
id: bt-automated-leakage-property-and-paper-live-testing
title: "量化代码自动化验证矩阵：前缀截断防前视单测、性质/差分测试与纸盘-实盘统计等价验收"
domain: 03-backtesting-validation
subdomain: validation
kind: checklist
markets: [equities, futures, crypto-perp, crypto-spot, multi-asset]
tags: [testing, lookahead-bias, prefix-invariance, property-based-testing, differential-testing, tost, equivalence-testing, stress-testing]
evidence: peer-reviewed
sources:
  - "Schuirmann (1987), A comparison of the two one-sided tests procedure and the power approach for assessing the equivalence of average bioavailability, Journal of Pharmacokinetics and Biopharmaceutics 15(6), 657-680"
  - "Lakens (2017), Equivalence tests: A practical primer for t tests, correlations, and meta-analyses, Social Psychological and Personality Science 8(4), 355-362"
  - "HypothesisWorks/hypothesis (MPL-2.0, Python Property-Based Testing)"
updated: 2026-12-14
summary: "构建量化系统后不能只靠“看几条回测曲线”验收：必须把前缀截断防前视单测、Hypothesis 性质与双实现差分测试、TOST 统计等价性检验（拒绝把 p>0.05 当无差异）及多策略危机组合压测固化进 CI 门禁。"
---

# 量化代码自动化验证矩阵：前缀截断防前视单测、性质/差分测试与纸盘-实盘统计等价验收

> **核心判断**：统计过拟合审计（DSR/PBO）只能检验“策略是不是撞大运”，却抓不住“代码写错了前视/边界/对齐”。把策略放上实盘前，必须建立四层自动化工程与统计测试矩阵：**前缀截断防前视单测 → 性质/差分测试 → 纸盘/小资金实盘 TOST 统计等价验收 → 多策略组合级压力测试**。

---

## 1. 未来函数自动化“测谎”单测（防代码级前视）

人眼审代码极易漏掉 `df.shift(-1)`、全局 `scaler.fit(X)`、`ffill` 跨越财报发布日或无意居中滚动窗。把以下四项写进 pytest 自动化门禁，可在每次提交代码时机械拦截前视泄露：

### 1.1 前缀截断不变性测试（Prefix-Invariance / Truncation Equivalence）

- **数学定义**：设策略/特征计算函数为 $f(\cdot)$，完整历史数据为 $X_{1:T}$。随机抽取若干测试时刻 $t \in [t_{\text{warmup}}, T-1]$，分别运行：
  1. 全量序列计算后取时刻 $t$ 输出：$y_t^{\text{full}} = [f(X_{1:T})]_t$；
  2. 仅喂入截断前缀 $X_{1:t}$ 计算的末尾输出：$y_t^{\text{prefix}} = [f(X_{1:t})]_t$。
- **硬断言**：
  $$|y_t^{\text{full}} - y_t^{\text{prefix}}| \le \epsilon_{\text{fp}} \quad (\text{精确离散信号要求 } y_t^{\text{full}} = y_t^{\text{prefix}})$$
- **杀伤力**：任何偷看未来 K 线、全局均值/方差标准化、居中滤波（如居中核回归、无延迟 ZigZag）、事后插值或未来事件标签，都会在前缀截断测试中**当场暴露**。

### 1.2 三项辅助语义测谎

| 测谎测试 | 构造方式 | 预期健康行为 | 警报含义 |
| :--- | :--- | :--- | :--- |
| **Shift-1 延迟消融** | 将信号强制延迟 1 根 K 线执行（$s_t \to s_{t-1}$） | 中低频策略夏普温和衰减；高频信号衰减符合衰减曲线 | 若延迟 1 bar 夏普从 `4.0` 断崖跌至 `0.0` 或负值，极大概率存在同 bar 收盘偷看或撮合价位幻觉 |
| **未来扰动不变性（Future Poisoning）** | 将 $t+1 \dots T$ 的价格与成交量全部替换为极值（如 `×1000` 或 `NaN`），重算 $f(X_{1:T})$ | 时刻 $1 \dots t$ 的所有特征、信号与仓位纹丝不动 | 若历史区间数值发生哪怕一位变化，存在绝对前视泄露 |
| **时间反转与随机标签** | 保持收益分布不变但随机打乱收益顺序或反转时间轴 | 方向性策略期望应回归零附近（扣除摩擦为负） | 若在纯噪声/随机标签上仍稳定录得显著正夏普，说明撮合引擎或会计口径存在系统性送钱 Bug |

---

## 2. 性质测试（Property-Based）与双实现差分测试

传统手工单元测试只测开发者“想得到的正常样本”，却测不到实盘里的零成交量、跳空 99%、拆股除权、负油价、乱序时间戳与浮点极值。

### 2.1 性质测试（Property-Based Testing）

借助 `Hypothesis`（`HypothesisWorks/hypothesis`，MPL-2.0，Python）或 Rust `proptest`，不手工枚举输入，而是声明**系统不变量**（Invariants）让框架自动搜索反例并最小化（Shrinking）：

- **资金与仓位守恒不变量**：任意随机订单/成交/撤单序列执行后（无外部出入金与分红时），对现金全额结算的现货/股票账户必须满足 $\text{Cash} + \sum q_i p_i = \text{InitialEquity} + \text{RealizedPnL}_{\text{gross}} + \text{UnrealizedPnL} - \text{Fees}$（注意此处须用扣费前毛已实现盈亏，若账本记净已实现盈亏则不得再重复减 $\text{Fees}$）；对保证金结算的期货/永续账户，权益恒等式为 $\text{Equity} = \text{WalletCash} + \text{UnrealizedPnL}$，其中 $\text{WalletCash} = \text{InitialEquity} + \text{RealizedPnL}_{\text{gross}} - \text{Fees} + \text{Funding}$，两者均须在定点精度内严格成立；
- **风控硬门禁不变量**：任意极端价格输入下，经风控网关放行后的目标名义杠杆永不超过上限，且 `reduce_only` 订单绝不增加净仓位绝对值；
- **状态机单调性不变量**：订单状态流转只能沿合法有向图推进，终态（`FILLED` / `CANCELED` / `REJECTED`）收到延迟乱序旧报文时必须幂等忽略；
- **数值鲁棒性不变量**：输入序列注入 `NaN`、零波动（常数价）、极端跳空时，核心函数不得静默产出 `NaN` 仓位绕过风控比较（如 `NaN > max_limit` 为 `False`）。

### 2.2 双实现差分测试（Differential Testing）

- **批处理 vs 流式一致性**：将离线批处理向量实现（如 Pandas/Polars 指标与信号计算）与在线逐 bar 增量状态机跑在同一段真实与合成序列上，逐 bar 断言两者输出在容差 $\epsilon$ 内完全一致；
- **双引擎对账**：快速向量回测器与事件驱动回测器在统一简化撮合设定下（如次根开盘价全额成交、固定费率）逐笔对比交易方向、成交量与净值曲线，先消灭代码实现分歧，再开启复杂撮合仿真。

---

## 3. 纸盘 / 影子盘到实盘的统计等价性验收（TOST）

实盘小资金（Canary）或影子盘跑了一段时间后，常见错误是用普通双样本 $t$ 检验比较“实盘滑点（或实盘收益）与回测假设”，看到 $p = 0.28 > 0.05$ 就宣布“实盘和回测没差异，可以加仓”。

### 3.1 为什么“$p > 0.05$”绝不等于“一致”？

传统零假设显著性检验（NHST）的原假设是 $H_0: \mu_{\text{live}} - \mu_{\text{bt}} = 0$。小资金孵化期样本量 $n$ 往往只有几十笔成交，检验功效（Power）极低——**未能拒绝“无差异”往往只是因为样本太少、噪声太大，而非两者真的等价**（Schuirmann, 1987; Lakens, 2017）。

### 3.2 双单侧等价检验（TOST：Two One-Sided Tests）

Schuirmann (1987) 提出、并由 Lakens (2017) 推广至实证方法学的 **TOST** 过程将举证责任反转：先事前设定**可容忍偏差边界** $[-\Delta_L, +\Delta_U]$（例如实盘平均实施缺口相对回测假设偏差不超过 $\pm 2\text{ bps}$），再同时检验两个单侧原假设：

$$H_{01}: \mu_{\text{diff}} \le -\Delta_L \quad \text{与} \quad H_{02}: \mu_{\text{diff}} \ge +\Delta_U$$

只有当两个单侧检验在显著性水平 $\alpha$（如 $\alpha = 0.05$）下**同时被拒绝**（即 $p_1 < \alpha$ 且 $p_2 < \alpha$），才能统计意义上宣称实盘与回测在边界内等价。数学上，该判据严格等价于差值均值 $\hat{\mu}_{\text{diff}}$ 的 $100(1 - 2\alpha)\%$ 置信区间（如 $\alpha = 0.05$ 时为 90% CI）完全落入容忍带内部：

$$\text{CI}_{1 - 2\alpha}\!\left(\hat{\mu}_{\text{diff}}\right) \subset [-\Delta_L, \, +\Delta_U]$$

- **工程配合**：由于连续成交滑点与收益存在序列自相关，计算置信区间标准误时应采用 Newey–West HAC 或块自助法（Block Bootstrap），而非朴素 IID 标准误；若样本太少导致 90% CI 宽于 $[-\Delta_L, +\Delta_U]$，TOST 会如实给出“**证据不足**（Inconclusive）”而非误判通过，逼迫系统继续积累有效成交。
- **分布形态补充检查**：均值等价不代表尾部一致；应同步对比实盘与回测滑点分布的高分位（P90 / P99）与单边分布偏移（如双样本 KS 检验或 Wasserstein 距离），防范“平时滑点正常、急行军时 P99 滑点爆表”。

---

## 4. 多策略组合级交互与危机情景压测

单策略全部通过前 3 层测试，合并进同一账户后仍可能发生结构性事故：

1. **共享保证金与净额化冲突压测**：同时运行多条方向性/套利策略，在 Mock 环境中注入历史极值行情切片（如 2020-03 流动性枯竭、2024-08 日元踩踏、高波动插针），检查多策略并发调仓时是否触发保证金瞬时击穿、自成交（STP）死循环或 API 限频挤兑；
2. **相关性极端扰动（Stressed Correlation）**：将策略间历史收益相关性矩阵向危机态收缩（如人为把跨策略非对角相关系数向 $+0.7 \sim +0.9$ 推近），重算组合最大回撤与保证金缓冲，验证极端相关性趋 1 场景下是否触及强平红线。

---

## 5. 失效方式与反面证据

1. **等价边界 $\Delta$ 设得过宽导致假通过**：如果把滑点容忍带 $[-\Delta, +\Delta]$ 设得比策略单笔毛期望还宽，TOST 就算通过也没有经济意义；$\Delta$ 必须直接锚定策略的**盈亏平衡摩擦预算**（例如不超过策略单笔毛边际的 20%–30%）。
2. **前缀截断测试无法捕获数据层前视**：若底层 CSV/数据库里的历史财务报表或指数成分表本身就已被事后覆盖（非 PIT），则 $X_{1:t}$ 内部已经藏了未来信息，前缀截断测试会“一致地错”；必须与数据层 PIT 审计及双时态 Feature Store 配合使用。
3. **性质测试生成分布过于理想**：如果给 Hypothesis 只喂正态随机游走，永远测不出真实交易所的零量停牌、拆股系数跳变与极端小数精度；生成器必须显式混入历史极端微观边界样本。

---

## 关联卡片

- [6 层反过拟合与跨标的零重调审计框架](overfitting-six-layer-audit.md)
- [改策略前的交易亏损病因体检框架（Trade Autopsy）](trade-loss-forensics.md)
- [向量化回测 vs 事件驱动回测与双引擎对账](event-driven-vs-vectorized.md)
- [实盘与回测偏差的系统排查手册](live-backtest-discrepancy-debugging.md)
- [Mock 交易所混沌测试与不变量断言：十二类故障注入矩阵、DST 架构与安全/活性对偶](../06-research-systems/mock-venue-chaos-testing-and-invariant-assertions.md)
- [确定性事件回放与影子镜像：五类非确定性根因、四支柱状态机与意图差分](../06-research-systems/deterministic-event-replay-and-shadow-mirroring.md)
- [策略四阶段孵化、序贯衰减检验（SPRT/CUSUM）与人工干预双账本](../06-research-systems/strategy-incubation-sequential-decay-and-override-accounting.md)
