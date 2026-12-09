---
id: strat-fx-carry
title: "外汇套息交易"
domain: 02-strategies
subdomain: currencies
kind: strategy
markets: [fx]
tags: [currencies, fx, carry]
evidence: peer-reviewed
sources:
  - "Lustig, H., Roussanov, N. & Verdelhan, A. (2011). *Common Risk Factors in Currency Markets.* Review of Financial Studies, 24(11)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "借入低利率货币，投资高利率货币。"
---

# 外汇套息交易

> **借入低利率货币，投资高利率货币。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每月 | 货币远期 | 让 Claude 来写 ↓ |

## 核心机制

理论上，高利率货币应该贬值到恰好抵消其利差。但平均来看，实际上并没有。套息交易借入日元或瑞郎，投资于高收益货币，赚取利差。

## 经济逻辑

- 对崩盘风险的补偿：当市场恐慌、资金涌回「避险」货币时，套息交易会一次性大亏。

## 精确规则

1. 按利率（或远期贴水）给货币排序。
2. 做多前 3 名，做空后 3 名，每月调仓。

## 数据需求

- G10 货币的利率或远期点
- 即期汇率

## 失效方式与反面证据

- 「在压路机前捡硬币」：2008 年抹掉了多年的套息收益。
- 配合趋势或波动率过滤器来降低崩盘暴露。

## 原始研究与文献

Lustig, H., Roussanov, N. & Verdelhan, A. (2011). *Common Risk Factors in Currency Markets.* Review of Financial Studies, 24(11).

## 关联卡片

[美元套息](dollar-carry.md) · [货币动量](currency-momentum.md) · [货币价值（PPP）](currency-value.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
