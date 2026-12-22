---
id: exec-market-impact-kyle-amihud-sqrt
title: "市场冲击理论：Kyle's Lambda、Amihud 非流动性与平方根冲击定律"
domain: 04-execution-microstructure
subdomain: impact
kind: concept
markets: [equities, futures, crypto-perp, crypto-spot]
tags: [market-impact, kyle-lambda, amihud, square-root-law, capacity, liquidity]
evidence: peer-reviewed
sources:
  - "Albert S. Kyle (1985), Continuous Auctions and Insider Trading, Econometrica"
  - "Lawrence R. Glosten & Paul R. Milgrom (1985), Bid, Ask and Transaction Prices in a Specialist Market with Heterogeneously Informed Traders, Journal of Financial Economics, 14(1), 71–100"
  - "Yakov Amihud (2002), Illiquidity and Stock Returns, Journal of Financial Markets"
  - "Pástor, Ľ. & Stambaugh, R. F. (2003), Liquidity Risk and Expected Stock Returns, Journal of Political Economy, 111(3), 642–685"
  - "Jean-Philippe Bouchaud et al. (2018), Trades, Quotes and Prices"
  - "Andrea Frazzini, Ronen Israel & Tobias J. Moskowitz (2018), Trading Costs, AQR / SSRN 3229719; & (2012) Trading Costs of Asset Pricing Anomalies, SSRN 2294498"
  - "Boyd, S., Busseti, E., Diamond, S., Kahn, R. N. et al. (2017), Multi-Period Trading via Convex Optimization, Foundations and Trends in Optimization"
  - "cvxgrp/cvxportfolio (GPL-3.0) cvxportfolio/costs.py 源码审计（TransactionCost：a|x| + b*sigma*|x|^1.5/sqrt(V) + c*x，exponent 默认 1.5）"
  - "Davis, C., Kargar, M. & Li, J. (2026). *Proportional Portfolio Adjustment and the Price Impact of Flows.* Working Paper, SSRN 7721058 (ML-Quant 标注 Released 2026-11-18; 作者页摘要核验，全文 403 未打开)"
updated: 2026-12-22
summary: "市场冲击非线性增长且存在跨市场普适的平方根定律；利用 Kyle's Lambda、Amihud 非流动性比率与平方根冲击公式，可在上线前定量估算策略的真实资金容量天花板。"
---

# 市场冲击理论：Kyle's Lambda、Amihud 非流动性与平方根冲击定律

> **核心判断**：策略在 1 万美元实盘下夏普 3.0，放大到 100 万美元时可能变成负收益——原因不是策略失效，而是**冲击成本按订单占比的平方根（甚至线性）吞噬了每笔微薄的超额**。不测算市场冲击与容量上限的策略回测都是不完整的。

---

## 1. 三大经典市场冲击与非流动性度量

| 模型 / 指标 | 核心公式 | 物理含义 | 主要应用场景 |
| :--- | :--- | :--- | :--- |
| **Kyle's Lambda ($\lambda$)** | $\Delta P_t = \lambda \cdot \text{OFI}_t + \epsilon_t$ | 每单位净主动买/卖订单流（Order Flow Imbalance）引发的价格永久变动 | 微观流动性监控、高频冲击系数回归标定 |
| **Amihud Illiquidity** | $\text{ILLIQ}_i = \frac{1}{D}\sum_{d=1}^{D} \frac{\lvert r_{i,d} \rvert}{\text{DollarVol}_{i,d}}$ | 每单位成交金额引发的日收益率绝对波动幅度 | 仅凭日线 OHLCV 即可筛选全市场流动性最差的垃圾标的 |
| **Glosten-Milgrom 价差模型** | $A - B = \frac{4\pi p(1-p)(V_H - V_L)}{1 - \pi^2(2p-1)^2}$（对称先验 $p=\frac{1}{2}$ 时半价差 $= \pi\Delta$，其中 $\Delta = \frac{V_H - V_L}{2}$） | 做市商向所有交易者收取的逆向选择贝叶斯补偿 | 理解为何突发新闻前流动性撤离、价差瞬间拉宽 |

> **Glosten–Milgrom（1985，*JFE* 14(1), 71–100）序贯贝叶斯定价机制**：设资产真实价值 $V \in \{V_L, V_H\}$（半幅 $\Delta = \frac{V_H - V_L}{2}$）、先验概率 $P(V_H) = p$，市场中比例 $\pi$ 为知情交易者、$1-\pi$ 为等概率随机买卖（各占 $1/2$）的噪音交易者。竞争性零利润做市商必须按条件期望报价 $A = \mathbb{E}[V \mid \text{Buy}]$ 与 $B = \mathbb{E}[V \mid \text{Sell}]$，用噪音流赚到的价差恰好弥补被知情流打穿的逆向选择损失——一旦知情占比 $\pi$ 在财报/宏观公布前飙升或信息分歧 $\Delta$ 扩大，最优价差必然非线性拉宽甚至出现报价真空。

**与 Pástor–Stambaugh 流动性风险的区分**：上表的 Amihud 指标度量的是**个股非流动性水平与价格冲击**；Pástor 与 Stambaugh（2003）度量的是个股对**市场聚合流动性创新**的系统性暴露（风险 beta），两者不是同一个量。高 Amihud 的难交易小盘股未必有高流动性 beta，反之亦然；详见 [流动性风险定价](../02-strategies/equities/liquidity-risk-pastor-stambaugh.md)。

---

## 2. 跨市场普适的平方根冲击定律（Square-Root Law）

在股票、期货、外汇与加密货币等几乎所有电子订单簿市场中，一个母单（Meta-Order）总成交额为 $Q$、日均成交额为 $V$（与 $Q$ 同口径，或同为股数/手数）、日波动率为 $\sigma$ 时，其平均价格冲击 $\Delta P / P$ 惊人地遵循凹函数平方根律：

$$\text{Impact}(Q) = Y \cdot \sigma \cdot \sqrt{\frac{Q}{V}}$$

- **无量纲常数 $Y$**：跨市场实证通常稳定在 $Y \in [0.5, 1.0]$ 量级（具体依资产与执行紧迫度标定）。
- **核心推论**：
  1. 冲击对单量呈凹函数（$\sqrt{Q/V}$），意味着把 10% ADV 的单子再放大 4 倍到 40% ADV，单笔相对冲击只翻 2 倍，但总金额损失翻 8 倍；
  2. 在相同换手率下，当资产波动率 $\sigma$ 翻倍或成交量 $V$ 腰斩时，冲击成本会同步暴涨，直接挤压高换手策略的容量极限。

### 机构实盘大样本实证：为什么学术估算常比一线机构高出一个数量级

Frazzini, Israel & Moskowitz (2018, AQR, *Trading Costs*) 基于横跨 19 年、21 个发达股票市场、约 10,000 只股票、总成交额高达 **\$1.7 万亿美元** 的机构真实成交账本，得出三项修正传统认知的实证结论：
1. **实盘成本远低于传统学术模型估算**：通过耐心拆单、避免追价并主动做流动性提供者（被动挂单而非扫单），顶级机构真实实现的市场冲击往往不到早期学术文献（如基于日内价差与全额吃单假设）估算值的 **十分之一**。
2. **执行方式决定因子容量天花板**：像规模、价值、动量等经典异象（见其 2012 前作）的真实容量不是静态常数，而是**信号半衰期 × 执行耐心**的函数——信号衰减慢的策略可以花数日被动吸收对手盘，容量较激进 Taker 执行高出数倍。
3. **动态衰减与母单动力学**：平方根公式只刻画执行结束瞬间的峰值冲击；关于潜在订单簿（LLOB）推导、永久信息冲击与瞬态机械冲击的分离，以及 ANcerno 超过 800 万笔机构母单跨日慢衰减实证，详见 [母单冲击动力学](metaorder-propagator-latent-liquidity-impact-decay.md)。

---

## 3. 从参与率冲击到优化器里的 3/2 次幂成本

执行侧惯用参与率口径：母单美元金额为 $x$、区间市场成交额为 $V$，则

$$\frac{\Delta P}{P}\approx Y\,\sigma\sqrt{\frac{\lvert x\rvert}{V}}$$

把相对冲击乘回交易金额，得到**总成本**的美元形式（也就是冲击让你多付的真金白银）：

$$\text{Cost}_{\text{impact}}(x)=\lvert x\rvert\cdot\frac{\Delta P}{P}=Y\,\sigma\,\frac{\lvert x\rvert^{3/2}}{\sqrt{V}}$$

一次乘法就把“价格冲击（凹，$\sqrt{\cdot}$）”变成“成本（凸，$3/2$ 次幂）”——这正是它能直接进凸优化目标的原因：$\lvert x\rvert^{3/2}$ 是凸函数，而 $\sqrt{\lvert x\rvert}$ 是凹函数，把凹函数放进最小化目标会直接破坏凸性。

- **量纲自检**：$\lvert x\rvert^{3/2}$ 除以 $V^{1/2}$ 的单位是 $\text{美元}^{3/2}/\text{美元}^{1/2}=\text{美元}$，乘无量纲的 $Y\sigma$ 仍是美元。
- **数值自检**（取 $Y=1$、$\sigma=2\%$）：$x/V=1\%$ 时 $\Delta P/P=0.02\times 0.1=20$ bp；把 $x/V$ 放大 4 倍到 $4\%$，冲击只翻倍到 40 bp，但总成本变成 8 倍——这就是“冲击凹、成本凸”的同一句话。

开源实现 `cvxgrp/cvxportfolio` 的 `TransactionCost` 用的就是这一项（默认 `exponent=1.5`，$b$ 对应上式里的 $Y$），并按 $b\sigma\left(PV/\hat V\right)^{1/2}\lvert z\rvert^{3/2}$ 换算到权重空间。放进目标函数后，冲击成本与 alpha 就在同一个问题里权衡，见[多期组合优化与交易成本](../05-risk-portfolio/multi-period-portfolio-optimization-and-transaction-costs.md)。

---

## 4. 策略资金容量（Capacity）测算落地法

1. **回测引擎注入冲击函数**：对每笔交易按 $\text{Cost}_{\text{impact}} = \eta \cdot \sigma_{\text{daily}} \cdot \sqrt{\frac{Q_{\text{trade}}}{\text{ADV}}}$ 扣减收益（或叠加盘口深度吃单模拟）。
2. **绘制 AUM–Sharpe 衰减曲线**：将起始资金从 $1\times \to 5\times \to 20\times \to 100\times$ 阶梯放大重跑回测，找到税费+冲击后夏普跌破及格线（如 `SR < 1.0`）的临界 AUM，**取其 30%–50% 作为实盘安全部署上限**。
3. **流动性准入硬过滤**：在横截面选股/选币中，直接用滚动 Amihud 指标或最小日成交额（如要求单笔下单 $< 0.5\% \times \text{ADV}$）剔除尾部非流动性标的。
4. **区分临时冲击与永久冲击**：短期套利或高换手做市更受临时冲击（瞬时点差与盘口深度回弹）制约；低频大规模调仓则必须评估价格被永久推高后的长期成本。

---

## 失效方式与常见陷阱

- **用线性滑点（如固定 2 bps）代替冲击随资金量缩放**：固定滑点会让人误以为“只要策略 1 万美元能赚，1,000 万美元也能按同比例赚钱”，掩盖容量天花板。
- **忽略多日连续同向调仓的永久冲击残留**：平方根公式衡量的是单日母单冲击；若策略连续多天在同一方向建仓或清仓，冲击会跨日累积并显著放大。
- **只看全天平均成交量 ADV，忽略时段流动性分布**：美股午盘或加密周末的实时流动性往往只有日均峰值的 20%，按全天 ADV 估算会在冷清时段严重超估容量。
- **把高刷量（Wash Trading）山寨币的虚高成交量当真实深度**：部分小所成交量存在大量对倒刷单，直接套用平方根公式会严重低估真实冲击成本。

---

## 关联卡片

- [多期组合优化与交易成本：SPO / MPC、aim portfolio 与交易净额化](../05-risk-portfolio/multi-period-portfolio-optimization-and-transaction-costs.md)
- [母单冲击动力学：传播子模型、潜在订单簿（LLOB）与大样本慢衰减实证](metaorder-propagator-latent-liquidity-impact-decay.md)
- [回测引擎真实度 6 大失真陷阱与修复准则](../03-backtesting-validation/backtest-engine-realism-pitfalls.md)
- [机构拆单算法：TWAP、VWAP、POV 与 Almgren-Chriss 最优执行](algorithms-twap-vwap-almgren-chriss.md)
- [交易成本分析 TCA 四项拆解](slippage-decomposition-tca.md)
- [做市核心模型：Avellaneda-Stoikov 与 GLFT 库存偏斜](avellaneda-stoikov-and-glft-mm.md)
- [ETF 一二级市场套利与授权参与人（AP）申赎机制](../02-strategies/market-microstructure/etf-arbitrage-ap-creation-redemption.md)
- [瞬态冲击与无动态套利：Obizhaeva-Wang 韧性执行、Gatheral NDA 与一般订单簿形状](transient-impact-obizhaeva-wang-and-no-dynamic-arbitrage.md)
- [中低频策略容量上限估算：平方根冲击律、净夏普衰减曲线与最薄腿瓶颈](../06-research-systems/strategy-capacity-ceiling-and-sqrt-impact-decay.md)
- [流动性风险定价（Pástor–Stambaugh）：聚合流动性创新与系统性流动性 beta](../02-strategies/equities/liquidity-risk-pastor-stambaugh.md)
- [按持仓百分比调仓的价格冲击：为什么大小盘的价格乘数相近](proportional-portfolio-adjustment-and-flow-price-impact.md)
