---
id: strat-dispersion-trading
title: "离散度交易"
domain: 02-strategies
subdomain: options-volatility
kind: strategy
markets: [options, equities]
tags: [options-volatility, dispersion, trading]
evidence: peer-reviewed
sources:
  - "Driessen, J., Maenhout, P. J. & Vilkov, G. (2009). *The Price of Correlation Risk: Evidence from Equity Options.* Journal of Finance, 64(3)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "卖出指数波动率，买入个股波动率：押注相关性。"
---

# 离散度交易

> **卖出指数波动率，买入个股波动率：押注相关性。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🔴 高级 | 每月 | 指数期权和个股期权 | 让 Claude 来写 ↓ |

## 核心机制

指数波动率取决于成分股有多波动以及它们之间的相关性。指数期权通常隐含了比后来实际更高的相关性。离散度交易者卖出指数期权、买入成分股期权，赚取「相关性风险溢价」。

## 经济逻辑

- 投资者愿意付溢价来对冲全市场崩盘，而崩盘时相关性会飙升。

## 精确规则

1. 卖出指数跨式组合；按指数权重买入最大成分股的跨式组合。
2. 每日 delta 对冲；持有到期或每月展期。

## 数据需求

- 指数及其成分股的隐含波动率

## 失效方式与反面证据

- 崩盘时相关性飙升会造成大额亏损。
- 腿多意味着交易成本高。这是专业交易台的策略。

## 原始研究与文献

Driessen, J., Maenhout, P. J. & Vilkov, G. (2009). *The Price of Correlation Risk: Evidence from Equity Options.* Journal of Finance, 64(3).

## 关联卡片

[波动率风险溢价（卖出看跌期权）](volatility-risk-premium.md) · [VIX 期货基差](vix-futures-basis.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
