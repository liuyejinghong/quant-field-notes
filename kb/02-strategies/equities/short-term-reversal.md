---
id: strat-short-term-reversal
title: "短期反转"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, short, term, reversal]
evidence: peer-reviewed
sources:
  - "Jegadeesh, N. (1990). *Evidence of Predictable Behavior of Security Returns.* Journal of Finance, 45(3). Also Lehmann, B. (1990), Quarterly Journal of Economics."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "上周的输家会反弹，上周的赢家会回吐。"
---

# 短期反转

> **上周的输家会反弹，上周的赢家会回吐。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 每周 | 大盘流动性好的股票 |

## 核心机制

在极短的周期（一周到一个月）里，效应会反过来：跌得最多的股票往往小幅回升，涨得最多的往往回落。策略买入输家、做空赢家，押注这种回弹。

## 经济逻辑

- 大幅波动的一部分只是大额买卖带来的临时价格压力，而不是新信息。
- 吸收这些订单流的做市商要求提供流动性的回报，这就是那份回报。

## 精确规则

1. 每周按过去 5 天收益率给股票排序。
2. 做多后 20%，做空前 20%，等权。
3. 持有一周；如果可以，剔除有财报或重大新闻的股票（新闻驱动的走势反转更少）。

## 数据需求

- 日度价格
- 最好有买卖价差数据，因为成本决定它能否赚钱

## 失效方式与反面证据

- 毛收益很小而换手巨大，现实成本下可能完全消失。脚本里可以对比 `--cost-bps 0` 和 `30`。
- 在高波动的下跌中，输家会继续下跌，策略会吃亏。

## 原始研究与文献

Jegadeesh, N. (1990). *Evidence of Predictable Behavior of Security Returns.* Journal of Finance, 45(3). Also Lehmann, B. (1990), Quarterly Journal of Economics.

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [价值（账面市值比）](value-book-to-market.md) · [规模（小盘股溢价）](size-small-caps.md) · [低波动异象](low-volatility.md) · [押注低贝塔（BAB）](betting-against-beta.md) · [质量 / 毛利率](quality-profitability.md) · [Piotroski F 分数](piotroski-f-score.md) · [应计异象](accrual-anomaly.md) · [资产增长效应](asset-growth.md) · [52 周新高动量](52-week-high.md) · [财报公布后漂移（PEAD）](post-earnings-drift.md) · [财报公告溢价](earnings-announcement-premium.md) · [残差动量](residual-momentum.md) · [行业 / 板块动量](industry-momentum.md) · [月末效应](turn-of-the-month.md) · [隔夜收益与日内收益](overnight-vs-intraday.md) · [配对交易](pairs-trading.md) · [PCA 统计套利](pca-statistical-arbitrage.md) · [空头头寸信号](short-interest.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
