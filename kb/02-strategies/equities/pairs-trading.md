---
id: strat-pairs-trading
title: "配对交易"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, pairs, trading]
evidence: peer-reviewed
sources:
  - "Gatev, E., Goetzmann, W. N. & Rouwenhorst, K. G. (2006). *Pairs Trading: Performance of a Relative-Value Arbitrage Rule.* Review of Financial Studies, 19(3)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "两兄弟走散时，押注它们会重新走到一起。"
---

# 配对交易

> **两兄弟走散时，押注它们会重新走到一起。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 几天到几周 | 股票、ETF、加密货币 |

## 核心机制

找到两个通常同涨同跌的资产（可口可乐和百事、两家金矿公司、同一公司的两类股份）。跟踪它们之间的价差。当价差异常大时，做空贵的、买入便宜的；价差恢复正常时平仓。

## 经济逻辑

- 临时资金流把其中一个推离公允价值；押注收敛的套利者因提供流动性而获得回报。

## 精确规则

1. 先按经济逻辑选对，其次才是统计。
2. 在滚动窗口上用 log(A) 对 log(B) 回归，估计对冲比率 β。
3. 价差 = log(A) − β·log(B)；计算其 z 分数。
4. |z| > 2 时入场，|z| < 0.5 时出场；如果关系破裂，加止损。

## 数据需求

- 两条腿的日度价格
- 空头一方的融券可得性

## 失效方式与反面证据

- 配对可能永久失效（并购、商业模式改变）。一定要设止损。
- 测试成千上万对然后只留下最好的，纯粹是数据挖掘。
- 自 1990 年代以来，原始优势已经缩小。

## 原始研究与文献

Gatev, E., Goetzmann, W. N. & Rouwenhorst, K. G. (2006). *Pairs Trading: Performance of a Relative-Value Arbitrage Rule.* Review of Financial Studies, 19(3).

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [短期反转](short-term-reversal.md) · [价值（账面市值比）](value-book-to-market.md) · [规模（小盘股溢价）](size-small-caps.md) · [低波动异象](low-volatility.md) · [押注低贝塔（BAB）](betting-against-beta.md) · [质量 / 毛利率](quality-profitability.md) · [Piotroski F 分数](piotroski-f-score.md) · [应计异象](accrual-anomaly.md) · [资产增长效应](asset-growth.md) · [52 周新高动量](52-week-high.md) · [财报公布后漂移（PEAD）](post-earnings-drift.md) · [财报公告溢价](earnings-announcement-premium.md) · [残差动量](residual-momentum.md) · [行业 / 板块动量](industry-momentum.md) · [月末效应](turn-of-the-month.md) · [隔夜收益与日内收益](overnight-vs-intraday.md) · [PCA 统计套利](pca-statistical-arbitrage.md) · [空头头寸信号](short-interest.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
