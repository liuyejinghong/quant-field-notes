---
id: strat-betting-against-beta
title: "押注低贝塔（BAB）"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, betting, against, beta]
evidence: peer-reviewed
sources:
  - "Frazzini, A. & Pedersen, L. H. (2014). *Betting Against Beta.* Journal of Financial Economics, 111(1)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "加杠杆做多低贝塔股票，做空高贝塔股票。"
---

# 押注低贝塔（BAB）

> **加杠杆做多低贝塔股票，做空高贝塔股票。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🔴 高级 | 每月 | 股票，也适用于债券和国家 |

## 核心机制

和低波动类似，但用贝塔（股票随大盘波动的程度）来衡量。低贝塔股票的收益高于 CAPM 预测，高贝塔股票则低于预测。策略做多低贝塔、做空高贝塔，并调整两边规模使组合市场贝塔为零。

## 经济逻辑

- 受杠杆约束的投资者为高贝塔资产付出过高价格，使风险–收益线变平。

## 精确规则

1. 用 1 年日度数据估计每只股票的贝塔（向 1 收缩以降低噪声）。
2. 做多贝塔最低的三分之一，做空最高的三分之一。
3. 放大多头、缩小空头，使两边的贝塔都为 1，净贝塔为 0。

## 数据需求

- 股票和市场指数的日度价格

## 失效方式与反面证据

- 多头需要杠杆、空头需要融券，带来借贷成本和追加保证金风险。
- 贝塔估计噪声大，结果对估计方法很敏感。

## 原始研究与文献

Frazzini, A. & Pedersen, L. H. (2014). *Betting Against Beta.* Journal of Financial Economics, 111(1).

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [短期反转](short-term-reversal.md) · [价值（账面市值比）](value-book-to-market.md) · [规模（小盘股溢价）](size-small-caps.md) · [低波动异象](low-volatility.md) · [质量 / 毛利率](quality-profitability.md) · [Piotroski F 分数](piotroski-f-score.md) · [应计异象](accrual-anomaly.md) · [资产增长效应](asset-growth.md) · [52 周新高动量](52-week-high.md) · [财报公布后漂移（PEAD）](post-earnings-drift.md) · [财报公告溢价](earnings-announcement-premium.md) · [残差动量](residual-momentum.md) · [行业 / 板块动量](industry-momentum.md) · [月末效应](turn-of-the-month.md) · [隔夜收益与日内收益](overnight-vs-intraday.md) · [配对交易](pairs-trading.md) · [PCA 统计套利](pca-statistical-arbitrage.md) · [空头头寸信号](short-interest.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
