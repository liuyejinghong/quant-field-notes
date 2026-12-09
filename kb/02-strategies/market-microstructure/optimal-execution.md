---
id: strat-optimal-execution
title: "最优执行（VWAP / 执行落差）"
domain: 02-strategies
subdomain: market-microstructure
kind: strategy
markets: [multi-asset, crypto-perp, equities]
tags: [market-microstructure, optimal, execution]
evidence: peer-reviewed
sources:
  - "Almgren, R. & Chriss, N. (2001). *Optimal Execution of Portfolio Transactions.* Journal of Risk, 3(2)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "如何买入大额仓位而不把价格推向对自己不利的方向。"
---

# 最优执行（VWAP / 执行落差）

> **如何买入大额仓位而不把价格推向对自己不利的方向。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 几分钟到几天 | 任意 | 让 Claude 来写 ↓ |

## 核心机制

每个策略最终都要交易。把大单拆分到一段时间内可以降低市场冲击，但会暴露在价格漂移中。执行算法在二者之间平衡，例如按成交量节奏交易（VWAP），或最小化决策价格与成交价格之间的差距（执行落差）。

## 经济逻辑

- 冲击大致随交易量相对日成交量的平方根增长，所以在一定程度内耐心是有回报的。

## 精确规则

1. 用平方根法则估计冲击：成本 ≈ σ·√(Q/V)。
2. VWAP：按典型日内成交量曲线的比例拆单。
3. 用到达价格衡量每笔成交，并记录日志。

## 数据需求

- 日内成交量分布、你自己的成交记录

## 失效方式与反面证据

- 假设以收盘价、零冲击成交的大资金回测是幻想。

## 原始研究与文献

Almgren, R. & Chriss, N. (2001). *Optimal Execution of Portfolio Transactions.* Journal of Risk, 3(2).

## 关联卡片

[做市（Avellaneda–Stoikov）](market-making.md) · [订单流 / 订单簿失衡](order-book-imbalance.md) · [预测市场错误定价](prediction-market-mispricing.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
