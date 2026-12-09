---
id: strat-overnight-vs-intraday
title: "隔夜收益与日内收益"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, overnight, vs, intraday]
evidence: peer-reviewed
sources:
  - "Lou, D., Polk, C. & Skouras, S. (2019). *A Tug of War: Overnight Versus Intraday Expected Returns.* Journal of Financial Economics, 134(1)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "股票收益到底来自一天中的哪个时段？"
---

# 隔夜收益与日内收益

> **股票收益到底来自一天中的哪个时段？**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 每日 | 指数、股票 |

## 核心机制

把每天的收益拆成隔夜部分（收盘 → 次日开盘）和交易时段部分（开盘 → 收盘）。在很多市场中，隔夜部分贡献了长期收益的大部分。这更像是一个研究视角，而不是现成的策略。

## 经济逻辑

- 不同类型的投资者主导不同时段（例如机构在收盘附近交易、散户在开盘附近），形成「拔河」。
- 在无法交易的夜间持有风险，可能需要溢价。

## 精确规则

1. 计算隔夜 = 今日开盘 / 昨日收盘 − 1，日内 = 今日收盘 / 今日开盘 − 1。
2. 比较两部分的累计收益、夏普和回撤。
3. 如果要交易，计入每天两次价差，并用你实际会用的品种测试。

## 数据需求

- 日度开盘价和收盘价

## 失效方式与反面证据

- 成本：每天交易两次会摧毁大多数散户的实现。
- 免费数据源的复权价格可能在分红前后扭曲开盘价。

## 原始研究与文献

Lou, D., Polk, C. & Skouras, S. (2019). *A Tug of War: Overnight Versus Intraday Expected Returns.* Journal of Financial Economics, 134(1).

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [短期反转](short-term-reversal.md) · [价值（账面市值比）](value-book-to-market.md) · [规模（小盘股溢价）](size-small-caps.md) · [低波动异象](low-volatility.md) · [押注低贝塔（BAB）](betting-against-beta.md) · [质量 / 毛利率](quality-profitability.md) · [Piotroski F 分数](piotroski-f-score.md) · [应计异象](accrual-anomaly.md) · [资产增长效应](asset-growth.md) · [52 周新高动量](52-week-high.md) · [财报公布后漂移（PEAD）](post-earnings-drift.md) · [财报公告溢价](earnings-announcement-premium.md) · [残差动量](residual-momentum.md) · [行业 / 板块动量](industry-momentum.md) · [月末效应](turn-of-the-month.md) · [配对交易](pairs-trading.md) · [PCA 统计套利](pca-statistical-arbitrage.md) · [空头头寸信号](short-interest.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
