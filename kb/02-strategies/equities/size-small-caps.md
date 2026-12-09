---
id: strat-size-small-caps
title: "规模（小盘股溢价）"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, size, small, caps]
evidence: peer-reviewed
sources:
  - "Banz, R. W. (1981). *The Relationship Between Return and Market Value of Common Stocks.* Journal of Financial Economics, 9(1)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "小公司历史上赚得更多，但有前提条件。"
---

# 规模（小盘股溢价）

> **小公司历史上赚得更多，但有前提条件。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每年 | 股票 | 让 Claude 来写 ↓ |

## 核心机制

按市值给股票排序。历史上最小的公司平均回报高于最大的公司。这个溢价在早期数据中真实存在，但近几十年变弱且不稳定，是研究效应如何衰退的绝佳案例。

## 经济逻辑

- 小公司风险更高、流动性更差，投资者要求补偿。
- 关注它们的分析师更少，错误定价可能持续更久。

## 精确规则

1. 每年按市值排序一次。
2. 持有最小的 20–30%（排除根本无法交易的微盘股）。
3. 结合质量筛选：「又小又差」的股票里，溢价基本不存在。

## 数据需求

- 历史市值
- 流动性 / 成交量数据

## 失效方式与反面证据

- 历史溢价大部分集中在极小、流动性差的股票和一月份。
- 没有质量筛选，你会买进大量不赚钱的公司。

## 原始研究与文献

Banz, R. W. (1981). *The Relationship Between Return and Market Value of Common Stocks.* Journal of Financial Economics, 9(1).

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [短期反转](short-term-reversal.md) · [价值（账面市值比）](value-book-to-market.md) · [低波动异象](low-volatility.md) · [押注低贝塔（BAB）](betting-against-beta.md) · [质量 / 毛利率](quality-profitability.md) · [Piotroski F 分数](piotroski-f-score.md) · [应计异象](accrual-anomaly.md) · [资产增长效应](asset-growth.md) · [52 周新高动量](52-week-high.md) · [财报公布后漂移（PEAD）](post-earnings-drift.md) · [财报公告溢价](earnings-announcement-premium.md) · [残差动量](residual-momentum.md) · [行业 / 板块动量](industry-momentum.md) · [月末效应](turn-of-the-month.md) · [隔夜收益与日内收益](overnight-vs-intraday.md) · [配对交易](pairs-trading.md) · [PCA 统计套利](pca-statistical-arbitrage.md) · [空头头寸信号](short-interest.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
