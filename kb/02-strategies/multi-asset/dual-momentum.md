---
id: strat-dual-momentum
title: "双动量"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset]
tags: [multi-asset, dual, momentum]
evidence: peer-reviewed
sources:
  - "Antonacci, G. (2014). *Dual Momentum Investing: An Innovative Strategy for Higher Returns with Lower Risk.* McGraw-Hill."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "在美股和全球股票中选更强的，而且它必须跑赢现金。"
---

# 双动量

> **在美股和全球股票中选更强的，而且它必须跑赢现金。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每月 | ETF |

## 核心机制

相对动量在两个股票市场中选更好的那个。绝对动量再问：这个赢家是否跑赢短期国债？如果没有，就持有债券。每月一个决定，三种可能的持仓。

## 经济逻辑

- 结合了横截面动量和时间序列动量：跟随领先者，同时避开漫长熊市。

## 精确规则

1. 比较美股（SPY）和海外股票（EFA）的 12 个月收益。
2. 如果赢家的 12 个月收益 > 短期国债收益 → 持有赢家；否则持有综合债券。
3. 每月调仓。

## 数据需求

- SPY、EFA、AGG、BIL 的 ETF 价格

## 失效方式与反面证据

- 只有三个资产，结果高度依赖少数几次切换。对任何回测都要保持谦逊。

## 原始研究与文献

Antonacci, G. (2014). *Dual Momentum Investing: An Innovative Strategy for Higher Returns with Lower Risk.* McGraw-Hill.

## 关联卡片

[时间序列动量（趋势跟踪）](time-series-momentum.md) · [趋势过滤资产配置（10 个月均线）](trend-filter-asset-allocation.md) · [价值 + 动量无处不在](value-and-momentum-everywhere.md) · [风险平价](risk-parity.md) · [波动率管理组合](volatility-targeting.md) · [万圣节效应（「五月卖出」）](halloween-sell-in-may.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
