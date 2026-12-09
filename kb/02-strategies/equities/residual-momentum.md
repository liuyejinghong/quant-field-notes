---
id: strat-residual-momentum
title: "残差动量"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, residual, momentum]
evidence: peer-reviewed
sources:
  - "Blitz, D., Huij, J. & Martens, M. (2011). *Residual Momentum.* Journal of Empirical Finance, 18(3)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "剔除市场和因子噪声后的动量，崩盘更少。"
---

# 残差动量

> **剔除市场和因子噪声后的动量，崩盘更少。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🔴 高级 | 每月 | 股票 | 让 Claude 来写 ↓ |

## 核心机制

经典动量有一部分是在押注恰好表现好的因子。残差动量先把每只股票的收益对共同因子（市场、规模、价值）做回归，再按剩下的个股特有部分排序。它保留了漂移，去掉了大部分崩盘风险。

## 经济逻辑

- 投资者反应不足的是个股特有消息；因子波动在这里大多是噪声。

## 精确规则

1. 对每只股票，用 36 个月收益对因子收益做回归。
2. 取最近 12 个月（跳过最近一个月）的残差，用残差之和除以其波动率。
3. 做多前十分位，做空后十分位，每月调仓。

## 数据需求

- 股票月度收益
- 因子收益（Ken French 数据库免费）

## 失效方式与反面证据

- 环节越多越容易过拟合；在测试前先固定参数。

## 原始研究与文献

Blitz, D., Huij, J. & Martens, M. (2011). *Residual Momentum.* Journal of Empirical Finance, 18(3).

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [短期反转](short-term-reversal.md) · [价值（账面市值比）](value-book-to-market.md) · [规模（小盘股溢价）](size-small-caps.md) · [低波动异象](low-volatility.md) · [押注低贝塔（BAB）](betting-against-beta.md) · [质量 / 毛利率](quality-profitability.md) · [Piotroski F 分数](piotroski-f-score.md) · [应计异象](accrual-anomaly.md) · [资产增长效应](asset-growth.md) · [52 周新高动量](52-week-high.md) · [财报公布后漂移（PEAD）](post-earnings-drift.md) · [财报公告溢价](earnings-announcement-premium.md) · [行业 / 板块动量](industry-momentum.md) · [月末效应](turn-of-the-month.md) · [隔夜收益与日内收益](overnight-vs-intraday.md) · [配对交易](pairs-trading.md) · [PCA 统计套利](pca-statistical-arbitrage.md) · [空头头寸信号](short-interest.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
