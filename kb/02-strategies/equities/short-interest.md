---
id: strat-short-interest
title: "空头头寸信号"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, short, interest]
evidence: peer-reviewed
sources:
  - "Boehmer, E., Huszár, Z. R. & Jordan, B. D. (2010). *The Good News in Short Interest.* Journal of Financial Economics, 96(1)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "被大量做空的股票往往跑输；很少被做空的表现不错。"
---

# 空头头寸信号

> **被大量做空的股票往往跑输；很少被做空的表现不错。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 每两周到每月 | 股票 | 让 Claude 来写 ↓ |

## 核心机制

卖空者往往是信息灵通的专业人士。空头头寸很高（相对股本或成交量）的股票历史上往往跑输，几乎没人做空的股票往往略好。

## 经济逻辑

- 做空成本高、风险大，人们只在有强烈信心或信息时才做空。

## 精确规则

1. 空头比率 = 卖空股数 / 流通股数（或回补天数）。
2. 做多最低十分位，做空最高十分位，在新数据公布时调仓。

## 数据需求

- 空头头寸报告（有延迟发布：要用发布日期！）

## 失效方式与反面证据

- 做空被做空最多的股票会招来逼空（2021 年的迷因股）。
- 拥挤空头的融券费用可能极高。

## 原始研究与文献

Boehmer, E., Huszár, Z. R. & Jordan, B. D. (2010). *The Good News in Short Interest.* Journal of Financial Economics, 96(1).

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [短期反转](short-term-reversal.md) · [价值（账面市值比）](value-book-to-market.md) · [规模（小盘股溢价）](size-small-caps.md) · [低波动异象](low-volatility.md) · [押注低贝塔（BAB）](betting-against-beta.md) · [质量 / 毛利率](quality-profitability.md) · [Piotroski F 分数](piotroski-f-score.md) · [应计异象](accrual-anomaly.md) · [资产增长效应](asset-growth.md) · [52 周新高动量](52-week-high.md) · [财报公布后漂移（PEAD）](post-earnings-drift.md) · [财报公告溢价](earnings-announcement-premium.md) · [残差动量](residual-momentum.md) · [行业 / 板块动量](industry-momentum.md) · [月末效应](turn-of-the-month.md) · [隔夜收益与日内收益](overnight-vs-intraday.md) · [配对交易](pairs-trading.md) · [PCA 统计套利](pca-statistical-arbitrage.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
