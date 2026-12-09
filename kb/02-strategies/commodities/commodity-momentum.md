---
id: strat-commodity-momentum
title: "商品动量"
domain: 02-strategies
subdomain: commodities
kind: strategy
markets: [commodities, futures]
tags: [commodities, commodity, momentum]
evidence: peer-reviewed
sources:
  - "Erb, C. B. & Harvey, C. R. (2006). *The Strategic and Tactical Value of Commodity Futures.* Financial Analysts Journal, 62(2)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "一直在涨的商品往往还会再涨一段时间。"
---

# 商品动量

> **一直在涨的商品往往还会再涨一段时间。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每月 | 商品期货 / ETF | 让 Claude 来写 ↓ |

## 核心机制

按过去 12 个月收益给商品排序。做多最强的，做空最弱的。与期限结构（套息）结合，就是经典的双信号商品组合。

## 经济逻辑

- 供需冲击（干旱、OPEC 决定）需要数月才能在实物市场中消化。

## 精确规则

1. 信号：展期调整后期货序列的 12 个月收益。
2. 做多前三分之一，做空后三分之一，等风险权重，每月调仓。

## 数据需求

- 展期调整后的期货价格（或用广泛的商品 ETF 作为简化版本）

## 失效方式与反面证据

- 范围小（约 25 种流动性好的商品）→ 结果噪声大。
- 商品 ETF 有隐藏的展期成本。

## 原始研究与文献

Erb, C. B. & Harvey, C. R. (2006). *The Strategic and Tactical Value of Commodity Futures.* Financial Analysts Journal, 62(2).

## 关联卡片

[商品套息（期限结构）](commodity-term-structure.md) · [商品偏度](commodity-skewness.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
