---
id: strat-post-earnings-drift
title: "财报公布后漂移（PEAD）"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, post, earnings, drift]
evidence: peer-reviewed
sources:
  - "Bernard, V. L. & Thomas, J. K. (1989). *Post-Earnings-Announcement Drift: Delayed Price Response or Risk Premium?* Journal of Accounting Research, 27."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "财报大幅超预期之后，价格会朝同一方向持续漂移数周。"
---

# 财报公布后漂移（PEAD）

> **财报大幅超预期之后，价格会朝同一方向持续漂移数周。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 几天到约 2 个月 | 股票 | 让 Claude 来写 ↓ |

## 核心机制

当公司业绩远超（或远低于）预期时，股价当天会跳动，但跳得不够。价格会在之后数周继续朝意外方向漂移。买入大幅正向意外，做空大幅负向意外。

## 经济逻辑

- 投资者对财报消息反应不足，尤其是关注度低的股票。
- 注意力有限：财报扎堆的日子里，每条消息得到的审视更少。

## 精确规则

1. 意外 =（实际 EPS − 预期 EPS）/ 价格，或公告日的超额收益。
2. 公告后一天入场；做多意外最大的十分位，做空最小的十分位。
3. 持有约 60 个交易日。

## 数据需求

- 财报日期和一致预期（或公告日收益）
- 日度价格

## 失效方式与反面证据

- 如今大盘股中的漂移远弱于 1980 年代的数据。
- 要确认公告时间（盘前还是盘后）。

## 原始研究与文献

Bernard, V. L. & Thomas, J. K. (1989). *Post-Earnings-Announcement Drift: Delayed Price Response or Risk Premium?* Journal of Accounting Research, 27.

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [短期反转](short-term-reversal.md) · [价值（账面市值比）](value-book-to-market.md) · [规模（小盘股溢价）](size-small-caps.md) · [低波动异象](low-volatility.md) · [押注低贝塔（BAB）](betting-against-beta.md) · [质量 / 毛利率](quality-profitability.md) · [Piotroski F 分数](piotroski-f-score.md) · [应计异象](accrual-anomaly.md) · [资产增长效应](asset-growth.md) · [52 周新高动量](52-week-high.md) · [财报公告溢价](earnings-announcement-premium.md) · [残差动量](residual-momentum.md) · [行业 / 板块动量](industry-momentum.md) · [月末效应](turn-of-the-month.md) · [隔夜收益与日内收益](overnight-vs-intraday.md) · [配对交易](pairs-trading.md) · [PCA 统计套利](pca-statistical-arbitrage.md) · [空头头寸信号](short-interest.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
