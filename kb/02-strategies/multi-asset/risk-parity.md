---
id: strat-risk-parity
title: "风险平价"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset]
tags: [multi-asset, risk, parity]
evidence: peer-reviewed
sources:
  - "Asness, C. S., Frazzini, A. & Pedersen, L. H. (2012). *Leverage Aversion and Risk Parity.* Financial Analysts Journal, 68(1)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "在资产类别之间平衡风险，而不是平衡金额。"
---

# 风险平价

> **在资产类别之间平衡风险，而不是平衡金额。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每月 | 股票、债券、黄金、商品 |

## 核心机制

60/40 组合约 90% 的风险来自股票。风险平价让每个资产贡献相同的风险：大量低波动的债券，较少的高波动股票。机构版本再把整个组合加杠杆到目标波动率。

## 经济逻辑

- 分散化是唯一的免费午餐；均匀分摊风险能更好地利用它。
- 厌恶杠杆的投资者为高风险资产付出过高价格，所以较安全的资产单位风险回报更高。

## 精确规则

1. 简单版本：权重 ∝ 1 / 波动率（6 个月窗口），每月调仓。
2. 完整版本：用协方差矩阵让每个资产对组合方差的贡献相等。
3. 可选：把整个组合调整到约 10% 波动率。

## 数据需求

- 资产类别 ETF 的日度价格

## 失效方式与反面证据

- 股债同跌时（2022 年），风险平价会受损。
- 杠杆带来融资成本和保证金风险。

## 原始研究与文献

Asness, C. S., Frazzini, A. & Pedersen, L. H. (2012). *Leverage Aversion and Risk Parity.* Financial Analysts Journal, 68(1).

## 关联卡片

[时间序列动量（趋势跟踪）](time-series-momentum.md) · [趋势过滤资产配置（10 个月均线）](trend-filter-asset-allocation.md) · [双动量](dual-momentum.md) · [价值 + 动量无处不在](value-and-momentum-everywhere.md) · [波动率管理组合](volatility-targeting.md) · [万圣节效应（「五月卖出」）](halloween-sell-in-may.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
