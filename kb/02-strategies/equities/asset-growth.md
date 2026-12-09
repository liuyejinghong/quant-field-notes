---
id: strat-asset-growth
title: "资产增长效应"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, asset, growth]
evidence: peer-reviewed
sources:
  - "Cooper, M. J., Gulen, H. & Schill, M. J. (2008). *Asset Growth and the Cross-Section of Stock Returns.* Journal of Finance, 63(4)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "资产负债表扩张过快的公司，后来往往令人失望。"
---

# 资产增长效应

> **资产负债表扩张过快的公司，后来往往令人失望。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 每年 | 股票 | 让 Claude 来写 ↓ |

## 核心机制

激进扩张总资产的公司（大规模并购、大量资本开支或增发新股），历史上的未来回报低于增长缓慢或收缩的公司。

## 经济逻辑

- 热衷建帝国的管理层过度投资；投资者过度外推过去的增长。
- 基于投资的资产定价：公司在资本成本（即预期回报）低时投资更多。

## 精确规则

1. 资产增长 = 今年总资产 / 去年 − 1。
2. 做多增长最低的十分位，做空最高的十分位，每年调仓。

## 数据需求

- 历史时点的年度资产负债表

## 失效方式与反面证据

- 与 Fama–French 五因子模型中的「投资」因子高度重叠，要确认它不只是那个因子。

## 原始研究与文献

Cooper, M. J., Gulen, H. & Schill, M. J. (2008). *Asset Growth and the Cross-Section of Stock Returns.* Journal of Finance, 63(4).

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [短期反转](short-term-reversal.md) · [价值（账面市值比）](value-book-to-market.md) · [规模（小盘股溢价）](size-small-caps.md) · [低波动异象](low-volatility.md) · [押注低贝塔（BAB）](betting-against-beta.md) · [质量 / 毛利率](quality-profitability.md) · [Piotroski F 分数](piotroski-f-score.md) · [应计异象](accrual-anomaly.md) · [52 周新高动量](52-week-high.md) · [财报公布后漂移（PEAD）](post-earnings-drift.md) · [财报公告溢价](earnings-announcement-premium.md) · [残差动量](residual-momentum.md) · [行业 / 板块动量](industry-momentum.md) · [月末效应](turn-of-the-month.md) · [隔夜收益与日内收益](overnight-vs-intraday.md) · [配对交易](pairs-trading.md) · [PCA 统计套利](pca-statistical-arbitrage.md) · [空头头寸信号](short-interest.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
