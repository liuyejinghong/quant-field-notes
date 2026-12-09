---
id: strat-value-and-momentum-everywhere
title: "价值 + 动量无处不在"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset]
tags: [multi-asset, value, and, momentum, everywhere]
evidence: peer-reviewed
sources:
  - "Asness, C. S., Moskowitz, T. J. & Pedersen, L. H. (2013). *Value and Momentum Everywhere.* Journal of Finance, 68(3)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "在每个资产类别中结合便宜和趋势；二者相互对冲。"
---

# 价值 + 动量无处不在

> **在每个资产类别中结合便宜和趋势；二者相互对冲。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 每月 | 股票、国家、债券、外汇、商品 | 让 Claude 来写 ↓ |

## 核心机制

价值和动量在许多资产类别中都有溢价，而且二者负相关：一个表现差的年份，另一个往往表现好。50/50 组合比任何单一策略都平稳得多。

## 经济逻辑

- 价值买下跌后便宜的东西；动量买正在上涨的东西。二者天然相反，因此能分散风险。

## 精确规则

1. 为每个资产类别定义价值（如股票的账面/价格、商品/外汇的 5 年反转、债券的实际收益率）和动量（12-1 收益）。
2. 分别构建多空组合，然后在资产类别内外按 50/50 组合，并调整到相等风险。

## 数据需求

- 每个资产类别的价格和价值指标

## 失效方式与反面证据

- 设计选择很多 → 隐藏的自由度很多；事先定好。

## 原始研究与文献

Asness, C. S., Moskowitz, T. J. & Pedersen, L. H. (2013). *Value and Momentum Everywhere.* Journal of Finance, 68(3).

## 关联卡片

[时间序列动量（趋势跟踪）](time-series-momentum.md) · [趋势过滤资产配置（10 个月均线）](trend-filter-asset-allocation.md) · [双动量](dual-momentum.md) · [风险平价](risk-parity.md) · [波动率管理组合](volatility-targeting.md) · [万圣节效应（「五月卖出」）](halloween-sell-in-may.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
