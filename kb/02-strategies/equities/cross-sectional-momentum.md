---
id: strat-cross-sectional-momentum
title: "横截面动量"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, cross, sectional, momentum]
evidence: peer-reviewed
sources:
  - "Jegadeesh, N. & Titman, S. (1993). *Returns to Buying Winners and Selling Losers: Implications for Stock Market Efficiency.* Journal of Finance, 48(1)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "买入近期赢家，卖出近期输家。"
---

# 横截面动量

> **买入近期赢家，卖出近期输家。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每月调仓 | 股票、行业、国家 |

## 核心机制

把一组股票按过去一年的涨幅排序，但忽略最近一个月。持有排名靠前的一组，做空排名靠后的一组，每月重复。历史上，赢家往往会在接下来几个月继续赢。

## 经济逻辑

- 投资者对缓慢释放的好消息或坏消息反应不足，所以价格是慢慢漂移而不是一步到位。
- 羊群效应和追涨会在反转之前把漂移推得更远。
- 跳过最近一个月，是因为极短期的走势往往会反转（见短期反转）。

## 精确规则

1. 选股范围：流动性好的股票（或行业/国家 ETF）。
2. 信号：从 12 个月前到 1 个月前的收益率（经典的「12-1」）。
3. 做多前 20%，做空后 20%，等权，每月调仓。
4. 纯多头版本：只持有前 20%。

## 数据需求

- 日度或月度复权价格
- 历史时点的指数成分股名单（避免幸存者偏差）

## 失效方式与反面证据

- **动量崩盘**：市场剧烈反弹之后（2009 年是著名案例），被做空的超跌股可能暴涨。
- 换手率高，交易成本会吃掉很大一部分毛收益。
- 小盘、流动性差的股票在纸面上很好看，实际很难交易。

## 原始研究与文献

Jegadeesh, N. & Titman, S. (1993). *Returns to Buying Winners and Selling Losers: Implications for Stock Market Efficiency.* Journal of Finance, 48(1).

## 关联卡片

[短期反转](short-term-reversal.md) · [价值（账面市值比）](value-book-to-market.md) · [规模（小盘股溢价）](size-small-caps.md) · [低波动异象](low-volatility.md) · [押注低贝塔（BAB）](betting-against-beta.md) · [质量 / 毛利率](quality-profitability.md) · [Piotroski F 分数](piotroski-f-score.md) · [应计异象](accrual-anomaly.md) · [资产增长效应](asset-growth.md) · [52 周新高动量](52-week-high.md) · [财报公布后漂移（PEAD）](post-earnings-drift.md) · [财报公告溢价](earnings-announcement-premium.md) · [残差动量](residual-momentum.md) · [行业 / 板块动量](industry-momentum.md) · [月末效应](turn-of-the-month.md) · [隔夜收益与日内收益](overnight-vs-intraday.md) · [配对交易](pairs-trading.md) · [PCA 统计套利](pca-statistical-arbitrage.md) · [空头头寸信号](short-interest.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
