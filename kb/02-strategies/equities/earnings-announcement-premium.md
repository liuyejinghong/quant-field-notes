---
id: strat-earnings-announcement-premium
title: "财报公告溢价"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, earnings, announcement, premium]
evidence: peer-reviewed
sources:
  - "Barber, B. M., De George, E. T., Lehavy, R. & Trueman, B. (2013). *The Earnings Announcement Premium Around the Globe.* Journal of Financial Economics, 108(1)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "股票在公布财报的那几周里，收益异常地高。"
---

# 财报公告溢价

> **股票在公布财报的那几周里，收益异常地高。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 事件驱动，约 1 周 | 股票 | 让 Claude 来写 ↓ |

## 核心机制

无论消息好坏，股票在预定财报公告前后的窗口里平均收益更高。你可以只在公告日附近持有股票来收割这一溢价。

## 经济逻辑

- 公告集中了无法分散的风险，投资者要求持有期间获得溢价。
- 公告前注意力激增，吸引了买家。

## 精确规则

1. 使用预期公告日期日历。
2. 在预期日期前几天买入，之后几天卖出。
3. 把资金分配给所有正处于窗口期的股票。

## 数据需求

- 预期（而非实际）的财报日期
- 日度价格

## 失效方式与反面证据

- 使用事先无法知道的实际公告日期，就是未来函数。
- 每年交易很多次，成本会累积。

## 原始研究与文献

Barber, B. M., De George, E. T., Lehavy, R. & Trueman, B. (2013). *The Earnings Announcement Premium Around the Globe.* Journal of Financial Economics, 108(1).

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [短期反转](short-term-reversal.md) · [价值（账面市值比）](value-book-to-market.md) · [规模（小盘股溢价）](size-small-caps.md) · [低波动异象](low-volatility.md) · [押注低贝塔（BAB）](betting-against-beta.md) · [质量 / 毛利率](quality-profitability.md) · [Piotroski F 分数](piotroski-f-score.md) · [应计异象](accrual-anomaly.md) · [资产增长效应](asset-growth.md) · [52 周新高动量](52-week-high.md) · [财报公布后漂移（PEAD）](post-earnings-drift.md) · [残差动量](residual-momentum.md) · [行业 / 板块动量](industry-momentum.md) · [月末效应](turn-of-the-month.md) · [隔夜收益与日内收益](overnight-vs-intraday.md) · [配对交易](pairs-trading.md) · [PCA 统计套利](pca-statistical-arbitrage.md) · [空头头寸信号](short-interest.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
