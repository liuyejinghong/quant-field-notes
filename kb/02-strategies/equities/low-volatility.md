---
id: strat-low-volatility
title: "低波动异象"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, low, volatility]
evidence: peer-reviewed
sources:
  - "Ang, A., Hodrick, R., Xing, Y. & Zhang, X. (2006). *The Cross-Section of Volatility and Expected Returns.* Journal of Finance, 61(1). See also Baker, Bradley & Wurgler (2011), Financial Analysts Journal."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "平淡安静的股票，收益和疯狂的股票差不多，风险却更低。"
---

# 低波动异象

> **平淡安静的股票，收益和疯狂的股票差不多，风险却更低。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每月 | 股票 |

## 核心机制

教科书说风险越高回报越高。但实际上，最平稳的股票赚得和最波动的股票差不多甚至更多，所以单位风险的回报要高得多。

## 经济逻辑

- 很多投资者不能加杠杆，只好买高波动股票来追求上涨空间，把它们的价格推高。
- 以指数为基准的基金经理偏爱刺激的股票。
- 人们喜欢彩票式的收益。

## 精确规则

1. 每月计算每只股票过去一年的波动率。
2. 持有波动最低的 30%，等权（或按波动率倒数加权）。
3. 比较夏普比率和回撤，而不只是原始收益。

## 数据需求

- 大范围股票的日度价格

## 失效方式与反面证据

- 组合会集中到少数行业（公用事业、必需消费），变成隐藏的利率押注。
- 在由高弹性股票领涨的急速牛市中会明显落后。

## 原始研究与文献

Ang, A., Hodrick, R., Xing, Y. & Zhang, X. (2006). *The Cross-Section of Volatility and Expected Returns.* Journal of Finance, 61(1). See also Baker, Bradley & Wurgler (2011), Financial Analysts Journal.

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [短期反转](short-term-reversal.md) · [价值（账面市值比）](value-book-to-market.md) · [规模（小盘股溢价）](size-small-caps.md) · [押注低贝塔（BAB）](betting-against-beta.md) · [质量 / 毛利率](quality-profitability.md) · [Piotroski F 分数](piotroski-f-score.md) · [应计异象](accrual-anomaly.md) · [资产增长效应](asset-growth.md) · [52 周新高动量](52-week-high.md) · [财报公布后漂移（PEAD）](post-earnings-drift.md) · [财报公告溢价](earnings-announcement-premium.md) · [残差动量](residual-momentum.md) · [行业 / 板块动量](industry-momentum.md) · [月末效应](turn-of-the-month.md) · [隔夜收益与日内收益](overnight-vs-intraday.md) · [配对交易](pairs-trading.md) · [PCA 统计套利](pca-statistical-arbitrage.md) · [空头头寸信号](short-interest.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
