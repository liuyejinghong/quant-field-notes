---
id: strat-crypto-cross-sectional-factors
title: "加密因子（规模、动量）"
domain: 02-strategies
subdomain: crypto
kind: strategy
markets: [crypto-spot, crypto-perp]
tags: [crypto, cross, sectional, factors]
evidence: peer-reviewed
sources:
  - "Liu, Y., Tsyvinski, A. & Wu, X. (2022). *Common Risk Factors in Cryptocurrency.* Journal of Finance, 77(2)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "在加密货币的横截面中，小币和近期赢家获得了溢价。"
---

# 加密因子（规模、动量）

> **在加密货币的横截面中，小币和近期赢家获得了溢价。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 每周 | 前约 100 个币种 | 让 Claude 来写 ↓ |

## 核心机制

和股票一样，一组币种可以被分成不同组合。研究发现三个因子（市场、规模和动量）解释了币种收益差异的大部分。

## 经济逻辑

- 流动性和注意力效应；小币风险更高、更难套利。

## 精确规则

1. 每周：按市值（规模）和过去 1–4 周收益（动量）给币种排序。
2. 做多小币/赢家，做空大币/输家（可通过永续合约做空的情况下）。

## 数据需求

- 日度价格和市值（CoinGecko 免费且无需密钥）

## 失效方式与反面证据

- 幸存者偏差极其严重：成千上万的死币从今天的列表中消失了。
- 尾部流动性极差；小币无法以回测价格成交。

## 原始研究与文献

Liu, Y., Tsyvinski, A. & Wu, X. (2022). *Common Risk Factors in Cryptocurrency.* Journal of Finance, 77(2).

## 关联卡片

[加密货币趋势跟踪](crypto-trend-following.md) · [资金费率套息 / 期现基差](funding-rate-basis.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
