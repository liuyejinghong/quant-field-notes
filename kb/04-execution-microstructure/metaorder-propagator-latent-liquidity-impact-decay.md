---
id: exec-metaorder-propagator-latent-liquidity-impact-decay
title: "母单冲击动力学：传播子模型、潜在订单簿（LLOB）与大样本慢衰减实证"
domain: 04-execution-microstructure
subdomain: impact-dynamics
kind: concept
markets: [equities, futures, options, crypto-perp]
tags: [metaorder, propagator-model, latent-liquidity, impact-decay, square-root-law, cfm, ancerno]
evidence: peer-reviewed
sources:
  - "Jean-Philippe Bouchaud, J. Doyne Farmer & Fabrizio Lillo (2009), How Markets Slowly Digest Changes in Supply and Demand, Handbook of Financial Markets, pp. 57-160 (DOI:10.1016/b978-012374258-2.50006-3)"
  - "Iacopo Mastromatteo, Bence Tóth & Jean-Philippe Bouchaud (2014), Agent-based models for latent liquidity and concave price impact, Physical Review E, 89, 042805 (arXiv:1311.6262)"
  - "Jonathan Donier, Julius Bonart, Iacopo Mastromatteo & Jean-Philippe Bouchaud (2014), A fully consistent, minimal model for non-linear market impact, Quantitative Finance (arXiv:1412.0141)"
  - "Michael Benzaquen & Jean-Philippe Bouchaud (2018), Market impact with multi-timescale liquidity, Quantitative Finance (arXiv:1710.03734)"
  - "Bence Tóth, Zoltán Eisler & Jean-Philippe Bouchaud (2016), The square-root impact law also holds for option markets, Wilmott 85, 70-73 (arXiv:1602.03043); & (2017), The short-term price impact of trades is universal (arXiv:1702.08029)"
  - "Frédéric Bucci, Michael Benzaquen, Fabrizio Lillo & Jean-Philippe Bouchaud (2019), Slow decay of impact in equity markets: insights from the ANcerno database, Market Microstructure and Liquidity (arXiv:1901.05332)"
updated: 2026-12-17
summary: "大额机构母单拆分产生的长记忆订单流与价格近似鞅性质之间存在尖锐矛盾；CFM 传播子模型与线性潜在订单簿（LLOB）证明平方根冲击是微结构自然涌现，永久冲击与成交量线性且速率无关，而 ANcerno 超过 800 万笔机构母单揭示冲击呈极慢幂律衰减，约 50 天才收敛至首日冲击的一半。"
---

# 母单冲击动力学：传播子模型、潜在订单簿（LLOB）与大样本慢衰减实证

> **核心判断**：静态平方根公式只告诉你“下单结束那一刻价格被推了多远”，却没有回答三个决定多日调仓生死的问题——**为什么一定是平方根？拆慢一点能省下永久冲击吗？下完单后价格会回弹多少、多久？** CFM（Bouchaud 等）横跨十五年的理论与 ANcerno 超过 800 万笔美股机构母单实证给出了一套完整动力学答案。

---

## 1. 微结构核心悖论与传播子模型（Propagator Model）

现代电子市场存在两个同时成立的强实证事实：

1. **订单流符号长记忆（Long-Memory Order Flow）**：由于机构把大额母单（Metaorder）拆成成百上千笔同向子单，主动成交方向 $\varepsilon_t \in \{+1, -1\}$ 的自相关按幂律极慢衰减：$C(\tau) = \mathbb{E}[\varepsilon_t \varepsilon_{t+\tau}] \sim \tau^{-\gamma}$（典型 $\gamma \approx 0.5$）。
2. **价格近似无自相关（弱式有效 / 鞅性质）**：如果每笔成交都产生恒定的永久冲击，长记忆同向订单流必然导致价格剧烈趋势自相关、出现无风险动量套利。

**传播子模型**（Bouchaud, Farmer & Lillo, 2009）解开了这一矛盾：单笔成交的冲击并不是瞬时永久的，而是随时间衰减的核函数 $G(\tau)$：

$$p_t = p_0 + \sum_{t' < t} G(t - t') \, \varepsilon_{t'} \, f(v_{t'}) + \sum_{t' < t} \eta_{t'}$$

为使价格保持扩散（不出现超扩散趋势套利），冲击核必须按精确匹配的幂律衰减：$G(\tau) \sim \tau^{-\beta}$，且满足临界平衡条件 $\beta = (1 - \gamma)/2$。当流动性提供者根据历史订单流动态调整报价时，未预期到的订单流惊喜才贡献永久价格变动，而被预期到的拆单流只产生会回吐的临时偏移。

---

## 2. 为什么平方根定律跨资产普适：潜在订单簿（LLOB）机制

交易所盘口（Visible LOB）上挂着的深度通常不到日成交量的 $0.1\%$，根本解释不了高达日成交量 $5\%$ 的母单为何呈现精确的凹函数冲击。

Mastromatteo, Tóth & Bouchaud (2014) 与 Donier et al. (2014) 提出**线性潜在订单簿（Latent Limit Order Book, LLOB）** 解释：

- 大量真实买卖意愿藏在交易员大脑或算法中，并未提前明牌挂单；在现价 $p_t$ 附近，潜在流动性密度 $\mathcal{L}(p)$ 近似随价差距离**线性增长**：$\mathcal{L}(p) \approx \mathcal{L}' \cdot |p - p_t|$（越远离现价，愿意接盘/止盈的潜在对手盘越厚）。
- 当一个母单连续扫掉总量为 $Q$ 的筹码，价格从 $p_0$ 推到 $p_0 + \Delta p$ 时，所消耗的潜在流动性积分满足：

$$Q \approx \int_{0}^{\Delta p} \mathcal{L}' \, x \, dx = \frac{1}{2} \mathcal{L}' (\Delta p)^2 \quad \Longrightarrow \quad \Delta p \propto \sqrt{Q}$$

**关键理论推论（Donier et al., 2014；Benzaquen & Bouchaud, 2018）**：
1. **双分量分解**：总冲击可严格拆分为**瞬态“机械”冲击**（由潜在流动性消耗产生，呈平方根且终将衰减）与**永久“信息”冲击**（由母单包含的真实私有信息决定）。
2. **无套利约束下的永久冲击**：为避免“先慢买再快卖”的价格操纵套利，纯永久冲击必须与总成交量 $Q$ **线性相关**且**与执行速率无关**——拆慢只能压低临时/机械冲击，无法消灭永久信息冲击。
3. **跨资产与跨主体普适性**：Tóth, Eisler & Bouchaud (2016, 2017) 证实平方根律同样在**期权专有数据**成立；且在短期线性传播子下，单一大型资管的专有成交冲击与市场其余参与者的匿名成交无显著差异，跟风盘会先放大短期冲击再引发部分反转。

---

## 3. ANcerno >800 万笔机构母单：冲击慢衰减实证

Bucci, Benzaquen, Lillo & Bouchaud (2019) 对 **ANcerno 数据库超过 800 万笔美股机构母单** 进行长周期追踪，修正了传统教科书“收盘后瞬时回弹到位”的错误直觉：

| 观测时点 | 剩余价格冲击（相对母单结束峰值） | 对多日调仓与回测的实操含义 |
| :--- | :--- | :--- |
| **母单执行结束瞬间** | $100\%$（峰值） | 含全部机械瞬态冲击 + 永久信息冲击 |
| **当日收盘时** | 约 $2/3$（回吐约 $1/3$） | 日内短时呈幂律衰减，当日收盘远未回弹完毕 |
| **执行后约 50 个交易日** | 收敛至首日收盘冲击的约 $1/2$ | 冲击衰减极慢（跨月尺度），而非几分钟内消失 |
| **跨日同向母单干扰** | 观测曲线被后续同向母单显著抬高 | 机构常连续多日拆单，测真实单笔衰减**必须对母单符号的多日自相关做反卷积（Deconvolution）** |

---

## 4. 对执行算法与回测建模的 4 条落地准则

1. **多日调仓不能按“每天独立清空冲击”建模**：若组合需要连续 3–5 天调整同一标的，昨天的未衰减冲击会叠加在今天的入场成本上，必须将冲击衰减核纳入多期最优执行（Multi-Period Optimal Execution）或调仓缓冲权重中。
2. **中等参与率才是平方根区间**：Benzaquen & Bouchaud (2018) 指出，计入有限记忆流动性补给后，平方根律严格成立在**中等参与率**区间；极小单接近线性（受点差与盘口首档深度主导），极高参与率（如 $> 15\%\text{–}20\%$ ADV）会击穿潜在流动性补给速度，冲击陡峭化超线性飙升。
3. **区分“自身冲击”与“市场跟风”**：回测使用日线收盘价评估大单策略时，母单当日收盘残留约 $2/3$ 的峰值冲击，会人为虚增当日账面净值（Mark-to-Market 幻觉），随后几周冲击回吐又表现为虚假的“信号失效回撤”。
4. **先测反卷积后的衰减，再定再平衡频率**：高频/中频组合如果持有期短于自身冲击的半衰期，策略实质上是在为自己的机械冲击买单。

---

## 失效方式与反面证据

- **极低流动性小盘股与加密山寨币**：在潜在订单簿极度稀疏、做市商随时撤单的市场中，单笔大单直接引发流动性真空与止损连锁，价格位移远高于平方根预测。
- **把信息冲击当成可回弹的临时冲击**：若你的母单是因为追逐公开新闻/财报惊喜而发出的同质化拥挤交易，后续市场继续朝同方向运动，冲击不仅不会回吐到 $1/2$，反而会演变为永久滑点。
- **忽略多日符号自相关直接做事件平均**：直接把所有母单结束后的价格轨迹求平均，会把“同一基金第二天继续买”的后续推力误当成永久冲击，严重高估自身信息含量。
- **跨交易所碎片化市场**：加密市场流动性分散在多家 CEX/DEX 及永续合约上，只用单所成交量 $V$ 估算 $Q/V$ 会严重扭曲真实参与率与冲击衰减速度。

---

## 关联卡片

- [市场冲击理论：Kyle's Lambda、Amihud 非流动性与平方根冲击定律](market-impact-kyle-amihud-sqrt.md)
- [机构拆单算法：TWAP、VWAP、POV 与 Almgren-Chriss 最优执行](algorithms-twap-vwap-almgren-chriss.md)
- [交易成本分析 TCA 四项拆解](slippage-decomposition-tca.md)
- [Markout 分析与逆向选择审计](markout-and-adverse-selection-audit.md)
- [调仓缓冲区 No-Trade Band 与交易成本限速规则](../05-risk-portfolio/buffering-and-turnover-speed-limit.md)
- [瞬态冲击与无动态套利：Obizhaeva-Wang 韧性执行、Gatheral NDA 与一般订单簿形状](transient-impact-obizhaeva-wang-and-no-dynamic-arbitrage.md)
