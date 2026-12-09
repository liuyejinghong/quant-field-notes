---
id: strat-dollar-carry
title: "美元套息"
domain: 02-strategies
subdomain: currencies
kind: strategy
markets: [fx]
tags: [currencies, dollar, carry]
evidence: peer-reviewed
sources:
  - "Lustig, H., Roussanov, N. & Verdelhan, A. (2014). *Countercyclical Currency Risk Premia.* Journal of Financial Economics, 111(3)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "根据美国利差决定做多还是做空美元。"
---

# 美元套息

> **根据美国利差决定做多还是做空美元。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 每月 | 美元对一篮子货币 | 让 Claude 来写 ↓ |

## 核心机制

不在货币之间相互排序，而是看外国平均利率与美国利率的差距。当外国利率平均更高时，做多一篮子货币、做空美元；当美国利率更高时，做多美元。

## 经济逻辑

- 投资者要求补偿，因为持有美元敞口在全球经济周期中有风险。

## 精确规则

1. 一篮子货币相对美元的平均远期贴水。
2. 为正 → 做多一篮子 / 做空美元；为负 → 做多美元。每月。

## 数据需求

- 一篮子货币的远期利率或利率

## 失效方式与反面证据

- 几十年里独立的切换次数很少，对统计结果要谨慎。

## 原始研究与文献

Lustig, H., Roussanov, N. & Verdelhan, A. (2014). *Countercyclical Currency Risk Premia.* Journal of Financial Economics, 111(3).

## 关联卡片

[外汇套息交易](fx-carry.md) · [货币动量](currency-momentum.md) · [货币价值（PPP）](currency-value.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
