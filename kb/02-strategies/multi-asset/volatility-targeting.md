---
id: strat-volatility-targeting
title: "波动率管理组合"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset]
tags: [multi-asset, volatility, targeting]
evidence: peer-reviewed
sources:
  - "Moreira, A. & Muir, T. (2017). *Volatility-Managed Portfolios.* Journal of Finance, 72(4)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "市场疯狂时少冒险，平静时多冒险。"
---

# 波动率管理组合

> **市场疯狂时少冒险，平静时多冒险。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每日到每月 | 任意 |

## 核心机制

波动率会聚集：剧烈的日子后面跟着剧烈的日子。近期波动高时降低敞口、低时提高敞口，让风险大致保持恒定。历史上这提高了股票和因子组合的夏普比率。

## 经济逻辑

- 短期内波动率是可预测的；在紧张的市场中，预期收益的上升速度跟不上波动率。

## 精确规则

1. 估计近期波动率（例如 20 天 EWMA）。
2. 敞口 = 目标波动率 / 估计波动率，设上限（例如最多 1.5 倍）。
3. 每日或每月调仓；检查成本如何随调仓频率变化。

## 数据需求

- 日度价格

## 失效方式与反面证据

- 在平静市场（低波动、高敞口）中突然崩盘会很伤。
- 杠杆上限和成本会削弱实际效果。

## 原始研究与文献

Moreira, A. & Muir, T. (2017). *Volatility-Managed Portfolios.* Journal of Finance, 72(4).

## 关联卡片

[时间序列动量（趋势跟踪）](time-series-momentum.md) · [趋势过滤资产配置（10 个月均线）](trend-filter-asset-allocation.md) · [双动量](dual-momentum.md) · [价值 + 动量无处不在](value-and-momentum-everywhere.md) · [风险平价](risk-parity.md) · [万圣节效应（「五月卖出」）](halloween-sell-in-may.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
