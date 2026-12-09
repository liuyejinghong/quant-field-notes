---
id: strat-currency-momentum
title: "货币动量"
domain: 02-strategies
subdomain: currencies
kind: strategy
markets: [fx]
tags: [currencies, currency, momentum]
evidence: peer-reviewed
sources:
  - "Menkhoff, L., Sarno, L., Schmeling, M. & Schrimpf, A. (2012). *Currency Momentum Strategies.* Journal of Financial Economics, 106(3)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "一直在升值的货币往往会继续升值。"
---

# 货币动量

> **一直在升值的货币往往会继续升值。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每月 | 货币 | 让 Claude 来写 ↓ |

## 核心机制

按近期超额收益（即期变动加利息套息）给货币排序，买入最强的、卖出最弱的。可单独使用，也可与套息一起使用。

## 经济逻辑

- 对宏观消息反应缓慢；央行政策逐步调整。

## 精确规则

1. 信号：过去 1–12 个月的超额收益。
2. 做多前三分之一，做空后三分之一，每月。

## 数据需求

- 即期汇率和利率

## 失效方式与反面证据

- 历史利润大部分来自流动性较差、成本高的新兴市场货币。

## 原始研究与文献

Menkhoff, L., Sarno, L., Schmeling, M. & Schrimpf, A. (2012). *Currency Momentum Strategies.* Journal of Financial Economics, 106(3).

## 关联卡片

[外汇套息交易](fx-carry.md) · [美元套息](dollar-carry.md) · [货币价值（PPP）](currency-value.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
