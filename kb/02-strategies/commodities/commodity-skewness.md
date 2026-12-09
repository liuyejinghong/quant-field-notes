---
id: strat-commodity-skewness
title: "商品偏度"
domain: 02-strategies
subdomain: commodities
kind: strategy
markets: [commodities, futures]
tags: [commodities, commodity, skewness]
evidence: peer-reviewed
sources:
  - "Fernandez-Perez, A., Frijns, B., Fuertes, A.-M. & Miffre, J. (2018). *The Skewness of Commodity Futures Returns.* Journal of Banking & Finance, 86."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "做空像彩票一样的商品，买入负偏度的商品。"
---

# 商品偏度

> **做空像彩票一样的商品，买入负偏度的商品。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🔴 高级 | 每月 | 商品期货 | 让 Claude 来写 ↓ |

## 核心机制

有些商品近期出现很多向上的尖峰（正偏度）。投资者喜欢这种彩票式特征并为之多付钱。做空高偏度商品、买入低偏度商品，历史上获得了溢价。

## 经济逻辑

- 对正偏度的偏好（彩票需求）使这些资产变贵。

## 精确规则

1. 计算过去 12 个月日收益的偏度。
2. 做多偏度最负的，做空偏度最正的，每月调仓。

## 数据需求

- 展期调整后的日度期货价格

## 失效方式与反面证据

- 偏度估计噪声非常大；一次尖峰就会改变排名。

## 原始研究与文献

Fernandez-Perez, A., Frijns, B., Fuertes, A.-M. & Miffre, J. (2018). *The Skewness of Commodity Futures Returns.* Journal of Banking & Finance, 86.

## 关联卡片

[商品套息（期限结构）](commodity-term-structure.md) · [商品动量](commodity-momentum.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
