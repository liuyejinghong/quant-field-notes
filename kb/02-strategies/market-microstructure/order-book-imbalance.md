---
id: strat-order-book-imbalance
title: "订单流 / 订单簿失衡"
domain: 02-strategies
subdomain: market-microstructure
kind: strategy
markets: [multi-asset, crypto-perp, equities]
tags: [market-microstructure, order, book, imbalance]
evidence: peer-reviewed
sources:
  - "Cont, R., Kukanov, A. & Stoikov, S. (2014). *The Price Impact of Order Book Events.* Journal of Financial Econometrics, 12(1)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "盘口买方压力更大，往往预示价格上涨。"
---

# 订单流 / 订单簿失衡

> **盘口买方压力更大，往往预示价格上涨。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🔴 高级 | 几秒 | 期货、股票、加密货币 | 让 Claude 来写 ↓ |

## 核心机制

比较最优买价和最优卖价上挂着多少量，以及它每时每刻的变化。短期价格变动与这种订单流失衡密切相关。它是许多高频和执行模型的核心输入。

## 经济逻辑

- 一侧的排队量被消耗，意味着该侧的价位即将被吃掉。

## 精确规则

1. 失衡 =（买量 − 卖量）/（买量 + 卖量），或由排队变化计算的订单流失衡。
2. 用它来调整报价、择时执行，或（在极低延迟下）主动吃单。

## 数据需求

- 逐笔订单簿数据（加密交易所通过 websocket 免费提供）

## 失效方式与反面证据

- 信号在毫秒内衰减；对大多数人来说，它是执行工具，而不是独立策略。

## 原始研究与文献

Cont, R., Kukanov, A. & Stoikov, S. (2014). *The Price Impact of Order Book Events.* Journal of Financial Econometrics, 12(1).

## 关联卡片

[做市（Avellaneda–Stoikov）](market-making.md) · [最优执行（VWAP / 执行落差）](optimal-execution.md) · [预测市场错误定价](prediction-market-mispricing.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
