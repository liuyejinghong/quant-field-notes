---
id: strat-52-week-high
title: "52 周新高动量"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, 52, week, high]
evidence: peer-reviewed
sources:
  - "George, T. J. & Hwang, C.-Y. (2004). *The 52-Week High and Momentum Investing.* Journal of Finance, 59(5)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "接近 52 周高点的股票会继续向上漂移。"
---

# 52 周新高动量

> **接近 52 周高点的股票会继续向上漂移。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每月 | 股票 | 让 Claude 来写 ↓ |

## 核心机制

衡量每只股票离过去一年最高价有多近。接近高点的股票往往继续上涨，远低于高点的股票往往继续落后。这个动量变体解释了经典效应的很大一部分。

## 经济逻辑

- 锚定效应：交易者把 52 周高点当作天花板，不敢在其上方买入，所以好消息被缓慢吸收。

## 精确规则

1. 得分 = 今日价格 / 过去 252 天最高价。
2. 做多前 30%，做空后 30%，每月调仓。

## 数据需求

- 日度价格

## 失效方式与反面证据

- 同样有动量崩盘风险。
- 要用复权价格（否则拆股会让 52 周高点失去意义）。

## 原始研究与文献

George, T. J. & Hwang, C.-Y. (2004). *The 52-Week High and Momentum Investing.* Journal of Finance, 59(5).

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [短期反转](short-term-reversal.md) · [价值（账面市值比）](value-book-to-market.md) · [规模（小盘股溢价）](size-small-caps.md) · [低波动异象](low-volatility.md) · [押注低贝塔（BAB）](betting-against-beta.md) · [质量 / 毛利率](quality-profitability.md) · [Piotroski F 分数](piotroski-f-score.md) · [应计异象](accrual-anomaly.md) · [资产增长效应](asset-growth.md) · [财报公布后漂移（PEAD）](post-earnings-drift.md) · [财报公告溢价](earnings-announcement-premium.md) · [残差动量](residual-momentum.md) · [行业 / 板块动量](industry-momentum.md) · [月末效应](turn-of-the-month.md) · [隔夜收益与日内收益](overnight-vs-intraday.md) · [配对交易](pairs-trading.md) · [PCA 统计套利](pca-statistical-arbitrage.md) · [空头头寸信号](short-interest.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
