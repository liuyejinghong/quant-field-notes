---
id: strat-prediction-market-mispricing
title: "预测市场错误定价"
domain: 02-strategies
subdomain: market-microstructure
kind: strategy
markets: [multi-asset, crypto-perp, equities]
tags: [market-microstructure, prediction, market, mispricing]
evidence: peer-reviewed
sources:
  - "Wolfers, J. & Zitzewitz, E. (2004). *Prediction Markets.* Journal of Economic Perspectives, 18(2)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "价格就是概率：当你的概率更准时交易。"
---

# 预测市场错误定价

> **价格就是概率：当你的概率更准时交易。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 事件驱动 | Polymarket、Kalshi | 让 Claude 来写 ↓ |

## 核心机制

在预测市场中，一份「事件发生则支付 1 美元」的合约，价格就是群体隐含的概率。如果你经过校准的估计与之差距足以覆盖手续费和价差，就有正期望值。同一事件在不同平台的价差是另一种更纯粹的套利。

## 经济逻辑

- 有散户参与的市场存在偏差（热门–冷门偏差、对新数据更新缓慢）。

## 精确规则

1. 在看市场价格之前，先写下你的概率。
2. 优势 = 你的 p − 市场价格；只有当优势 > 手续费 + 价差 + 安全边际时才交易。
3. 用分数凯利确定仓位；跟踪你所有历史预测的校准度。

## 数据需求

- 通过官方 API 获取的市场价格
- 用于你自己估计的基准率、民调、模型

## 失效方式与反面证据

- 过度自信就是陷阱；诚实地衡量你的校准度。
- 各平台的结算和规则不同，务必阅读。

## 原始研究与文献

Wolfers, J. & Zitzewitz, E. (2004). *Prediction Markets.* Journal of Economic Perspectives, 18(2).

## 关联卡片

[做市（Avellaneda–Stoikov）](market-making.md) · [订单流 / 订单簿失衡](order-book-imbalance.md) · [最优执行（VWAP / 执行落差）](optimal-execution.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
