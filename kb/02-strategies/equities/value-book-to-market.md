---
id: strat-value-book-to-market
title: "价值（账面市值比）"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, value, book, to, market]
evidence: peer-reviewed
sources:
  - "Fama, E. F. & French, K. R. (1992). *The Cross-Section of Expected Stock Returns.* Journal of Finance, 47(2)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "长期来看，便宜的股票历史上跑赢昂贵的股票。"
---

# 价值（账面市值比）

> **长期来看，便宜的股票历史上跑赢昂贵的股票。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每月到每年 | 股票 | 让 Claude 来写 ↓ |

## 核心机制

比较每家公司的会计净资产（账面价值）和市场价格。相对账面价值便宜的是「价值股」，昂贵的是「成长股」。价值投资持有便宜的一端，多空版本还会做空昂贵的一端。

## 经济逻辑

- 风险解释：便宜的公司往往陷入困境、风险更高，投资者要求更高回报。
- 行为解释：投资者把便宜公司的坏消息和热门公司的好消息过度外推。

## 精确规则

1. 计算账面市值比 = 账面权益 / 市值，只用当时可得的数据（会计数据滞后约 6 个月）。
2. 每年（或每月）排序，做多前 30%，做空后 30%。
3. 现代版本会组合多个比率：市盈率倒数、现金流/价格、销售额/价格。

## 数据需求

- 带发布日期的基本面数据（历史时点）
- 价格和流通股数

## 失效方式与反面证据

- 价值可能跑输长达十年（大约 2007–2020 年就很艰难）。
- 使用重述过的或尚未公布的会计数据会造成未来函数。
- 账面价值忽略了软件、品牌等无形资产，因此有人认为这个信号已经变弱。

## 原始研究与文献

Fama, E. F. & French, K. R. (1992). *The Cross-Section of Expected Stock Returns.* Journal of Finance, 47(2).

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [短期反转](short-term-reversal.md) · [规模（小盘股溢价）](size-small-caps.md) · [低波动异象](low-volatility.md) · [押注低贝塔（BAB）](betting-against-beta.md) · [质量 / 毛利率](quality-profitability.md) · [Piotroski F 分数](piotroski-f-score.md) · [应计异象](accrual-anomaly.md) · [资产增长效应](asset-growth.md) · [52 周新高动量](52-week-high.md) · [财报公布后漂移（PEAD）](post-earnings-drift.md) · [财报公告溢价](earnings-announcement-premium.md) · [残差动量](residual-momentum.md) · [行业 / 板块动量](industry-momentum.md) · [月末效应](turn-of-the-month.md) · [隔夜收益与日内收益](overnight-vs-intraday.md) · [配对交易](pairs-trading.md) · [PCA 统计套利](pca-statistical-arbitrage.md) · [空头头寸信号](short-interest.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
