---
id: strat-piotroski-f-score
title: "Piotroski F 分数"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, piotroski, score]
evidence: peer-reviewed
sources:
  - "Piotroski, J. D. (2000). *Value Investing: The Use of Historical Financial Statement Information to Separate Winners from Losers.* Journal of Accounting Research, 38."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "用 9 分会计检查清单，把真正的便宜股和价值陷阱分开。"
---

# Piotroski F 分数

> **用 9 分会计检查清单，把真正的便宜股和价值陷阱分开。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每年 | 股票（价值股范围） | 让 Claude 来写 ↓ |

## 核心机制

取账面市值比最便宜的股票，再用简单的是/否会计测试给每只打 0 到 9 分：是否盈利、现金流是否为正、杠杆是否下降、利润率是否改善？买入高分股，回避（或做空）低分股。

## 经济逻辑

- 很多便宜股便宜是有原因的；简单的财务健康检查能剔除正在走下坡路的公司。
- 投资者很少关注小而便宜、不受欢迎的公司，信息被定价得很慢。

## 精确规则

1. 选股范围：账面市值比前 20%。
2. 每项得 1 分：ROA 为正、经营现金流为正、ROA 同比上升、现金流 > 净利润、杠杆下降、流动比率上升、没有增发、毛利率上升、资产周转率上升。
3. 做多 F 分数 8–9；做空（或回避）0–1。

## 数据需求

- 带申报日期的年度基本面数据

## 失效方式与反面证据

- 在成本最高的小盘、低流动性股票中效果最好。
- 任一时点得 8–9 分的股票很少，组合很集中。

## 原始研究与文献

Piotroski, J. D. (2000). *Value Investing: The Use of Historical Financial Statement Information to Separate Winners from Losers.* Journal of Accounting Research, 38.

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [短期反转](short-term-reversal.md) · [价值（账面市值比）](value-book-to-market.md) · [规模（小盘股溢价）](size-small-caps.md) · [低波动异象](low-volatility.md) · [押注低贝塔（BAB）](betting-against-beta.md) · [质量 / 毛利率](quality-profitability.md) · [应计异象](accrual-anomaly.md) · [资产增长效应](asset-growth.md) · [52 周新高动量](52-week-high.md) · [财报公布后漂移（PEAD）](post-earnings-drift.md) · [财报公告溢价](earnings-announcement-premium.md) · [残差动量](residual-momentum.md) · [行业 / 板块动量](industry-momentum.md) · [月末效应](turn-of-the-month.md) · [隔夜收益与日内收益](overnight-vs-intraday.md) · [配对交易](pairs-trading.md) · [PCA 统计套利](pca-statistical-arbitrage.md) · [空头头寸信号](short-interest.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
