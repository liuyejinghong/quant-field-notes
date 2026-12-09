---
id: strat-turn-of-the-month
title: "月末效应"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, turn, of, the, month]
evidence: peer-reviewed
sources:
  - "Ariel, R. A. (1987). *A Monthly Effect in Stock Returns.* Journal of Financial Economics, 18(1). Also Lakonishok & Smidt (1988), Review of Financial Studies."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "股市的大部分收益集中在月末前后。"
---

# 月末效应

> **股市的大部分收益集中在月末前后。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每月约 5 天 | 股票指数 |

## 核心机制

只在每月最后一个交易日到下月前几个交易日持有指数，其余时间持有现金。历史上，总收益中惊人的一部分出现在这个短窗口里。

## 经济逻辑

- 工资和养老金资金在月末流入，基金经理在报告前做账面美化。

## 精确规则

1. 在月末前两天收盘买入（以拿到最后一天的收益）。
2. 在新月份第 3 个交易日收盘卖出。
3. 其余时间持有现金或短期国债。

## 数据需求

- 日度指数价格

## 失效方式与反面证据

- 日历效应很容易被数据挖掘出来。先问为什么，再相信它。
- 只有约 25% 的时间在场，即使每个持仓日收益更好，总收益仍可能落后于买入持有。

## 原始研究与文献

Ariel, R. A. (1987). *A Monthly Effect in Stock Returns.* Journal of Financial Economics, 18(1). Also Lakonishok & Smidt (1988), Review of Financial Studies.

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [短期反转](short-term-reversal.md) · [价值（账面市值比）](value-book-to-market.md) · [规模（小盘股溢价）](size-small-caps.md) · [低波动异象](low-volatility.md) · [押注低贝塔（BAB）](betting-against-beta.md) · [质量 / 毛利率](quality-profitability.md) · [Piotroski F 分数](piotroski-f-score.md) · [应计异象](accrual-anomaly.md) · [资产增长效应](asset-growth.md) · [52 周新高动量](52-week-high.md) · [财报公布后漂移（PEAD）](post-earnings-drift.md) · [财报公告溢价](earnings-announcement-premium.md) · [残差动量](residual-momentum.md) · [行业 / 板块动量](industry-momentum.md) · [隔夜收益与日内收益](overnight-vs-intraday.md) · [配对交易](pairs-trading.md) · [PCA 统计套利](pca-statistical-arbitrage.md) · [空头头寸信号](short-interest.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
