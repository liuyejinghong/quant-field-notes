---
id: strat-currency-value
title: "货币价值（PPP）"
domain: 02-strategies
subdomain: currencies
kind: strategy
markets: [fx]
tags: [currencies, currency, value]
evidence: peer-reviewed
sources:
  - "Menkhoff, L., Sarno, L., Schmeling, M. & Schrimpf, A. (2017). *Currency Value.* Review of Financial Studies, 30(2)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "买入相对公允价值便宜的货币，卖出昂贵的货币。"
---

# 货币价值（PPP）

> **买入相对公允价值便宜的货币，卖出昂贵的货币。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 每季度 | 货币 | 让 Claude 来写 ↓ |

## 核心机制

购买力平价认为，同一篮子商品长期在各地价格应该相同。远低于 PPP 价值的货币往往在数年内缓慢回升。多空组合买入低估的、卖出高估的。

## 经济逻辑

- 贸易流动和套利会把实际汇率拉回公允价值，但速度很慢。

## 精确规则

1. 价值 = 实际汇率相对其长期（例如 5 年）均值或 PPP 的偏离。
2. 做多最便宜的三分之一，做空最贵的三分之一，每季度调仓。

## 数据需求

- 即期汇率和通胀（CPI）序列

## 失效方式与反面证据

- 收敛需要数年；你可能是对的，却在很长时间里亏钱。

## 原始研究与文献

Menkhoff, L., Sarno, L., Schmeling, M. & Schrimpf, A. (2017). *Currency Value.* Review of Financial Studies, 30(2).

## 关联卡片

[外汇套息交易](fx-carry.md) · [美元套息](dollar-carry.md) · [货币动量](currency-momentum.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
