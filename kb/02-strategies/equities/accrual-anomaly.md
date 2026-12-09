---
id: strat-accrual-anomaly
title: "应计异象"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, accrual, anomaly]
evidence: peer-reviewed
sources:
  - "Sloan, R. G. (1996). *Do Stock Prices Fully Reflect Information in Accruals and Cash Flows about Future Earnings?* The Accounting Review, 71(3)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "有现金支撑的利润，胜过由会计应计构成的利润。"
---

# 应计异象

> **有现金支撑的利润，胜过由会计应计构成的利润。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 每年 | 股票 | 让 Claude 来写 ↓ |

## 核心机制

利润由现金流加应计项目（非现金的会计调整）组成。利润高度依赖应计的公司，之后利润往往回落，股价跑输；利润有现金支撑的公司表现更好。

## 经济逻辑

- 投资者盯着标题利润数字，没有区分其中的现金部分和应计部分。

## 精确规则

1. 应计 ≈（净利润 − 经营现金流）/ 平均总资产。
2. 做多应计最低的 10–20%，做空最高的 10–20%，每年在财报发布后调仓。

## 数据需求

- 历史时点的利润表和现金流量表

## 失效方式与反面证据

- 这个效应公开之后已经减弱，且广为人知。
- 注意行业集中（成长型公司天然应计更高）。

## 原始研究与文献

Sloan, R. G. (1996). *Do Stock Prices Fully Reflect Information in Accruals and Cash Flows about Future Earnings?* The Accounting Review, 71(3).

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [短期反转](short-term-reversal.md) · [价值（账面市值比）](value-book-to-market.md) · [规模（小盘股溢价）](size-small-caps.md) · [低波动异象](low-volatility.md) · [押注低贝塔（BAB）](betting-against-beta.md) · [质量 / 毛利率](quality-profitability.md) · [Piotroski F 分数](piotroski-f-score.md) · [资产增长效应](asset-growth.md) · [52 周新高动量](52-week-high.md) · [财报公布后漂移（PEAD）](post-earnings-drift.md) · [财报公告溢价](earnings-announcement-premium.md) · [残差动量](residual-momentum.md) · [行业 / 板块动量](industry-momentum.md) · [月末效应](turn-of-the-month.md) · [隔夜收益与日内收益](overnight-vs-intraday.md) · [配对交易](pairs-trading.md) · [PCA 统计套利](pca-statistical-arbitrage.md) · [空头头寸信号](short-interest.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
