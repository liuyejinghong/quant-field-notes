---
id: strat-time-series-momentum
title: "时间序列动量（趋势跟踪）"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset]
tags: [multi-asset, time, series, momentum]
evidence: peer-reviewed
sources:
  - "Moskowitz, T. J., Ooi, Y. H. & Pedersen, L. H. (2012). *Time Series Momentum.* Journal of Financial Economics, 104(2)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "每个市场单独看：一直在涨就做多，一直在跌就做空。"
---

# 时间序列动量（趋势跟踪）

> **每个市场单独看：一直在涨就做多，一直在跌就做空。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每月 | 股票、债券、外汇、商品的期货/ETF |

## 核心机制

单独看每个资产。如果过去一年收益为正，就做多；为负就做空。调整每个仓位，使其贡献相近的风险。这是管理期货（CTA）基金的核心做法，历史上在漫长熊市中表现良好。

## 经济逻辑

- 先反应不足、再反应过度，形成趋势。
- 央行和套保者行动缓慢，留下持续的走势。

## 精确规则

1. 信号：12 个月收益的符号（或 1、3、12 个月的组合）。
2. 仓位：用近期波动率（EWMA）让每个资产目标约 10% 年化波动。
3. 在 10 个以上分散的资产上取平均，每月（或每周）调仓。

## 数据需求

- 期货或流动性好的 ETF 的日度价格

## 失效方式与反面证据

- 震荡无趋势的年份很痛苦；趋势跟踪可能连续数年跑输。
- 期货需要正确的展期调整数据。

## 原始研究与文献

Moskowitz, T. J., Ooi, Y. H. & Pedersen, L. H. (2012). *Time Series Momentum.* Journal of Financial Economics, 104(2).

## 关联卡片

[趋势过滤资产配置（10 个月均线）](trend-filter-asset-allocation.md) · [双动量](dual-momentum.md) · [价值 + 动量无处不在](value-and-momentum-everywhere.md) · [风险平价](risk-parity.md) · [波动率管理组合](volatility-targeting.md) · [万圣节效应（「五月卖出」）](halloween-sell-in-may.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
