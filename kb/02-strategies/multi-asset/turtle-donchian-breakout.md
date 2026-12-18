---
id: strat-turtle-donchian-breakout
title: "海龟交易法则：唐奇安通道突破与 ATR 风险单位"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset, futures]
tags: [trend-following, donchian, breakout, atr, cta, pyramiding]
evidence: practitioner
sources:
  - "Faith, C. (2007). *Way of the Turtle: The Secret Methods that Turned Ordinary People into Legendary Traders.* McGraw-Hill."
  - "Donchian, R. D. (1960). *High Finance in Copper.* Financial Analysts Journal."
  - "ringoshinnytech/tqsdk-strategies (GitHub open-source reference)"
updated: 2026-12-19
summary: "以 20/55 日唐奇安通道捕捉趋势突破，并用 ATR 标准化风险单位 N 统一跨品种仓位与金字塔加仓。"
---

# 海龟交易法则：唐奇安通道突破与 ATR 风险单位

> **核心判断**：海龟法则的真正护城河不是 20 日突破本身，而是用 ATR（$N$）把高波动商品与低波动债券拉到同一风险尺度下做分散化趋势跟踪与金字塔加仓。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 数周至数月 | 股指、国债、外汇、金属、能源、农产品期货 |

## 核心机制与经济逻辑

海龟系统由 Richard Dennis 与 William Eckhardt 于 1983 年设计，本质是跨品种多市场趋势跟踪系统（CTA）。当价格创出过去 $L$ 日新高或新低时，意味着供需失衡已突破原有均衡区间，顺势建仓并用波动率归一化头寸：

- **波动率平价前置**：用真实波幅均值 $N = \text{ATR}_{20}$ 度量单日美元波动，使每个市场每手合约对组合的初始风险贡献恒定（1% 净值对应 $2N$ 止损）。
- **行为金融驱动**：投资者在基本面缓慢变化时的锚定效应与反应不足，叠加止损盘与产业套保盘的被动追随，使极端突破后往往延续一段可观趋势。
- **不对称收益分布**：胜率通常仅 30%–40%，依靠“截断亏损（$2N$ 止损）、让利润奔跑（10/20 日反向通道离场）”获取正偏度尾部收益。

## 精确规则与数据需求

### 1. 波动率单位 $N$ 与仓位公式

$$TR_t = \max(H_t - L_t,\; |H_t - C_{t-1}|,\; |L_t - C_{t-1}|), \quad N_t = \frac{19 \cdot N_{t-1} + TR_t}{20}$$

每份风险单位（1 Unit）对应净值 $1\%$ 的风险预算：

$$\text{Unit} = \left\lfloor \frac{0.01 \times \text{Equity}}{N_t \times \text{DollarPerPoint}} \right\rfloor$$

### 2. 双系统入场与出场

| 规则模块 | System 1（短线） | System 2（长线） |
|---|---|---|
| 入场信号 | 突破 20 日高/低点 | 突破 55 日高/低点 |
| 过滤条件 | 若上一笔 S1 信号盈利则跳过本次突破 | 无过滤（强制捕获大趋势） |
| 止损规则 | 入场价 $\mp 2N$ | 入场价 $\mp 2N$ |
| 追踪离场 | 跌破 10 日低点 / 突破 10 日高点 | 跌破 20 日低点 / 突破 20 日高点 |

### 3. 金字塔加仓与相关性上限

- **加仓节奏**：价格顺向移动 $+0.5N$ 时加仓 1 Unit，单品种上限 4 Units；每次加仓后，所有持仓止损统一上移/下移至最新入场价 $\mp 2N$。
- **组合集中度约束**：单一市场 $\le 4$ Units，高度相关品种组 $\le 6$ Units，单向总头寸 $\le 12$ Units。

### 4. 数据需求

- 至少 20 个低相关性期货品种的复权连续日线 OHLC（需严格处理换月跳空，见 [期货换月与连续合约复权](../commodities/futures-roll-and-continuous-contracts.md)）及各合约乘数、最小变动价位。

## 失效方式与反面证据

- **假突破拥挤与均线化衰减**：自 1990 年代法则公开后，20 日整数周期突破处堆积了大量 CTA 与游资止损单，导致短周期突破滑点放大、假突破频率显著上升（System 1 单独运行在近 20 年夏普明显恶化）。
- **宽幅震荡市连续止损（Whipsaw）**：在宏观无主线的高波动震荡期（如 2015–2016 年部分大宗商品），频繁触发入场并被 $2N$ 止损，产生持续“锯齿型”回撤。
- **隔夜跳空穿价风险**：若品种遭遇涨跌停封板或重大突发新闻跳空，实际成交价可能远差于 $2N$ 止损线，单笔亏损远超预设的 $2\%$ 净值预算。
- **金字塔加仓的尾部反噬**：4 Units 满仓后若遭遇 V 型反转，即便止损随之上移，回吐利润与冲击成本仍十分剧烈。
- **加密永续合约迁移陷阱：资金费率逆风与滚动流动性截断**：把海龟突破照搬到加密永续时，单品种多头突破在牛市拥挤期往往持续支付正向资金费率（carry drag），拉长水下时间；机械扩展到全市场尾部小币种又会引入插针假突破与高度同涨同跌的相关性伪分散。在等权、等方差与平均两两相关性近似下，加密截面的有效独立下注宽度受公式 $\text{BR}_{\text{eff}} = N / (1 + (N - 1)\bar{\rho})$ 约束，因此应优先用按时点（PIT）滚动成交额排名截断流动性池（并将当时在池、后来退市的合约纳入历史池以防幸存者偏差），同时严格保留原版同方向相关性组不超过 6 Units 的上限。

## 关联卡片

[时间序列动量（趋势跟踪）](time-series-momentum.md) · [EWMAC 多速度均线差趋势预测](ewmac-trend-forecast.md) · [Dual Thrust 日内区间突破](dual-thrust.md) · [波动率管理组合](volatility-targeting.md) · [期货换月与连续合约复权](../commodities/futures-roll-and-continuous-contracts.md) · [主动管理基本定律与有效下注宽度](../../05-risk-portfolio/fundamental-law-of-active-management-and-breadth.md) · [资金费率套息 / 期现基差](../crypto/funding-rate-basis.md)

> [!CAUTION]
> 仅供学习与研究参考，不构成投资建议。历史回测不代表未来收益。
