---
id: strat-crypto-trend-following
title: "加密货币趋势跟踪"
domain: 02-strategies
subdomain: crypto
kind: strategy
markets: [crypto-spot, crypto-perp]
tags: [crypto, trend, following]
evidence: peer-reviewed
sources:
  - "Liu, Y. & Tsyvinski, A. (2021). *Risks and Returns of Cryptocurrency.* Review of Financial Studies, 34(6)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "比特币和以太坊有趋势时跟上，没有时离场。"
---

# 加密货币趋势跟踪

> **比特币和以太坊有趋势时跟上，没有时离场。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每日到每周 | BTC、ETH、主流币 |

## 核心机制

加密货币表现出强烈的时间序列动量：过去的收益能预测近期的收益。一个简单的均线过滤器，按波动率调整仓位，可以抓住大部分上涨，同时避开部分残酷的回撤。

## 经济逻辑

- 加密市场中注意力和资金流效应很强；消息在社交媒体上一波一波地传播。

## 精确规则

1. 只在价格高于 50 日均线时持有该资产。
2. 每个仓位目标约 40% 年化波动（加密波动是股票的 3–4 倍）。
3. 加密货币全年 365 天交易，年化用 365 而不是 252。

## 数据需求

- 加密货币日度价格（Yahoo、通过 CCXT 的交易所 API）

## 失效方式与反面证据

- 历史短、市场环境变化大；样本外结果差异很大。
- 交易所风险：只在你信任的平台上持仓。

## 原始研究与文献

Liu, Y. & Tsyvinski, A. (2021). *Risks and Returns of Cryptocurrency.* Review of Financial Studies, 34(6).

## 关联卡片

[加密因子（规模、动量）](crypto-cross-sectional-factors.md) · [资金费率套息 / 期现基差](funding-rate-basis.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
