---
id: strat-market-making
title: "做市（Avellaneda–Stoikov）"
domain: 02-strategies
subdomain: market-microstructure
kind: strategy
markets: [multi-asset, crypto-perp, equities]
tags: [market-microstructure, market, making]
evidence: peer-reviewed
sources:
  - "Avellaneda, M. & Stoikov, S. (2008). *High-Frequency Trading in a Limit Order Book.* Quantitative Finance, 8(3)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "双边报价，赚取价差，管理库存。"
---

# 做市（Avellaneda–Stoikov）

> **双边报价，赚取价差，管理库存。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🔴 高级 | 几秒到几分钟 | 任何有订单簿的市场 | 让 Claude 来写 ↓ |

## 核心机制

做市商持续挂出买价和卖价，双边成交时赚取价差。危险在于价格变动前手里积压了大量库存。Avellaneda–Stoikov 模型会让报价远离你库存过多的一侧，并在波动上升时拉宽价差。

## 经济逻辑

- 做市商因向急于成交的交易者提供即时性而获得报酬。

## 精确规则

1. 保留价格 = 中间价 − q·γ·σ²·(T−t)，其中 q = 库存，γ = 风险厌恶。
2. 最优总价差 = γσ²(T−t) + (2/γ)·ln(1 + γ/k)，k 描述订单到达强度。
3. 围绕保留价格报价；限制库存；在快速行情中撤单。

## 数据需求

- Level-2 订单簿和成交数据
- 实盘需要低延迟连接

## 失效方式与反面证据

- 逆向选择：知情交易者会吃掉你的报价。
- 实践中延迟和手续费决定一切。

## 原始研究与文献

Avellaneda, M. & Stoikov, S. (2008). *High-Frequency Trading in a Limit Order Book.* Quantitative Finance, 8(3).

## 关联卡片

[订单流 / 订单簿失衡](order-book-imbalance.md) · [最优执行（VWAP / 执行落差）](optimal-execution.md) · [预测市场错误定价](prediction-market-mispricing.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
