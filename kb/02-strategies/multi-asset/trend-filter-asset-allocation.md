---
id: strat-trend-filter-asset-allocation
title: "趋势过滤资产配置（10 个月均线）"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset]
tags: [multi-asset, trend, filter, asset, allocation]
evidence: peer-reviewed
sources:
  - "Faber, M. T. (2007). *A Quantitative Approach to Tactical Asset Allocation.* Journal of Wealth Management, 9(4)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "只在资产价格高于 10 个月均线时持有它。"
---

# 趋势过滤资产配置（10 个月均线）

> **只在资产价格高于 10 个月均线时持有它。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每月 | 资产类别 ETF |

## 核心机制

把资金平均分配到股票、海外股票、债券、房地产和商品。每月检查一次：高于 10 个月均线就持有，低于就把这一份转为现金。这是最简单的规则之一，历史上把最严重的回撤大约砍掉一半。

## 经济逻辑

- 与趋势跟踪相同：大熊市通常持续数月，慢速过滤器可以及时避开。

## 精确规则

1. 资产：例如 SPY、EFA、IEF、VNQ、DBC，各 20%。
2. 月末：价格 > 10 个月简单均线则持有，否则持有现金。
3. 每月只检查一次，成本和来回打脸都较少。

## 数据需求

- ETF 月度或日度价格

## 失效方式与反面证据

- 横盘市场中会来回打脸；你有时会低卖高买。
- 它不是为了在原始收益上战胜买入持有，而是为了更平稳。

## 原始研究与文献

Faber, M. T. (2007). *A Quantitative Approach to Tactical Asset Allocation.* Journal of Wealth Management, 9(4).

## 关联卡片

[时间序列动量（趋势跟踪）](time-series-momentum.md) · [双动量](dual-momentum.md) · [价值 + 动量无处不在](value-and-momentum-everywhere.md) · [风险平价](risk-parity.md) · [波动率管理组合](volatility-targeting.md) · [万圣节效应（「五月卖出」）](halloween-sell-in-may.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
