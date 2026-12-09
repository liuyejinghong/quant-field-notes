---
id: strat-pca-statistical-arbitrage
title: "PCA 统计套利"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, pca, statistical, arbitrage]
evidence: peer-reviewed
sources:
  - "Avellaneda, M. & Lee, J.-H. (2010). *Statistical Arbitrage in the U.S. Equities Market.* Quantitative Finance, 10(7)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "对冲掉市场的隐藏因子，交易剩下的部分。"
---

# PCA 统计套利

> **对冲掉市场的隐藏因子，交易剩下的部分。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🔴 高级 | 几天 | 股票 | 让 Claude 来写 ↓ |

## 核心机制

一次对数百只股票做配对交易。用主成分分析（PCA）找出驱动市场大部分波动的少数隐藏因子。每只股票的收益减去其因子暴露就是残差。把每个残差建模为均值回归，在偏离时交易。

## 经济逻辑

- 与配对交易同样的提供流动性逻辑，但分散在许多赌注上。

## 精确规则

1. 在滚动 1 年的日收益相关矩阵上做 PCA；保留约 15 个因子。
2. 在约 60 天上把每只股票对因子回归，得到累计残差。
3. 对残差拟合 AR(1)/Ornstein–Uhlenbeck 模型，计算 s 分数。
4. s > 1.25 时做空残差，s < −1.25 时买入，接近 0 时平仓。

## 数据需求

- 几百只流动性好的股票的日收益

## 失效方式与反面证据

- 执行和成本决定一切；这是专业级策略。
- 危机中因子结构会变化（2007 年「量化地震」）。

## 原始研究与文献

Avellaneda, M. & Lee, J.-H. (2010). *Statistical Arbitrage in the U.S. Equities Market.* Quantitative Finance, 10(7).

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [短期反转](short-term-reversal.md) · [价值（账面市值比）](value-book-to-market.md) · [规模（小盘股溢价）](size-small-caps.md) · [低波动异象](low-volatility.md) · [押注低贝塔（BAB）](betting-against-beta.md) · [质量 / 毛利率](quality-profitability.md) · [Piotroski F 分数](piotroski-f-score.md) · [应计异象](accrual-anomaly.md) · [资产增长效应](asset-growth.md) · [52 周新高动量](52-week-high.md) · [财报公布后漂移（PEAD）](post-earnings-drift.md) · [财报公告溢价](earnings-announcement-premium.md) · [残差动量](residual-momentum.md) · [行业 / 板块动量](industry-momentum.md) · [月末效应](turn-of-the-month.md) · [隔夜收益与日内收益](overnight-vs-intraday.md) · [配对交易](pairs-trading.md) · [空头头寸信号](short-interest.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
