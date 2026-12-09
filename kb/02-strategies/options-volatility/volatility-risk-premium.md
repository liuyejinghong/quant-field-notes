---
id: strat-volatility-risk-premium
title: "波动率风险溢价（卖出看跌期权）"
domain: 02-strategies
subdomain: options-volatility
kind: strategy
markets: [options, equities]
tags: [options-volatility, volatility, risk, premium]
evidence: peer-reviewed
sources:
  - "Carr, P. & Wu, L. (2009). *Variance Risk Premiums.* Review of Financial Studies, 22(3)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "期权的定价通常预期了比实际更大的波动；卖方赚取差额。"
---

# 波动率风险溢价（卖出看跌期权）

> **期权的定价通常预期了比实际更大的波动；卖方赚取差额。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 每月 | 指数期权 | 让 Claude 来写 ↓ |

## 核心机制

隐含波动率（期权价格所预测的）通常高于随后实际发生的波动率。卖出期权，例如有现金担保的指数看跌期权，可以长期赚取这一差额。就像当一家保险公司。

## 经济逻辑

- 投资者愿意为崩盘保护多付钱，就像保险购买者一样。

## 精确规则

1. 每月卖出一个月期的平值（或略虚值）指数看跌期权。
2. 持有等于行权价的现金，使仓位完全有担保（没有隐藏杠杆）。
3. 让它到期或在到期前展期；仓位要小。

## 数据需求

- 期权价格和隐含波动率（CBOE 数据、券商 API）

## 失效方式与反面证据

- 小而稳定的收益，罕见的巨额亏损（2018 年 2 月、2020 年 3 月）。
- 用杠杆裸卖期权是爆仓的方式。先算破产风险。

## 原始研究与文献

Carr, P. & Wu, L. (2009). *Variance Risk Premiums.* Review of Financial Studies, 22(3).

## 关联卡片

[VIX 期货基差](vix-futures-basis.md) · [离散度交易](dispersion-trading.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
