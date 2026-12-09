---
id: strat-commodity-term-structure
title: "商品套息（期限结构）"
domain: 02-strategies
subdomain: commodities
kind: strategy
markets: [commodities, futures]
tags: [commodities, commodity, term, structure]
evidence: peer-reviewed
sources:
  - "Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. & Vrugt, E. B. (2018). *Carry.* Journal of Financial Economics, 127(2). See also Erb & Harvey (2006), Financial Analysts Journal."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "买入现货升水（backwardation）的商品，做空期货升水（contango）的商品。"
---

# 商品套息（期限结构）

> **买入现货升水（backwardation）的商品，做空期货升水（contango）的商品。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 每月 | 商品期货 | 让 Claude 来写 ↓ |

## 核心机制

不同交割月份的期货价格构成一条曲线。如果远月更便宜（现货升水），多头在展期时沿曲线上移，赚取「展期收益」；如果远月更贵（期货升水），多头会亏。按曲线斜率排序：做多升水最深的，做空贴水最深的。

## 经济逻辑

- 现货升水意味着库存紧张；生产商愿意付溢价套保，承接另一方的投机者获得报酬。

## 精确规则

1. 套息 ≈（近月价格 − 次月价格）/ 次月价格，年化。
2. 做多前三分之一，做空后三分之一，每月调仓。

## 数据需求

- 每种商品前两个合约的价格

## 失效方式与反面证据

- 季节性商品（天然气、谷物）的曲线形状可预测。要同类比较。
- 回测中必须正确处理合约展期。

## 原始研究与文献

Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. & Vrugt, E. B. (2018). *Carry.* Journal of Financial Economics, 127(2). See also Erb & Harvey (2006), Financial Analysts Journal.

## 关联卡片

[商品动量](commodity-momentum.md) · [商品偏度](commodity-skewness.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
