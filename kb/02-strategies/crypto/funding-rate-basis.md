---
id: strat-funding-rate-basis
title: "资金费率套息 / 期现基差"
domain: 02-strategies
subdomain: crypto
kind: strategy
markets: [crypto-spot, crypto-perp]
tags: [crypto, funding, rate, basis]
evidence: peer-reviewed
sources:
  - "He, S., Manela, A., Ross, O. & von Wachter, V. (2022). *Fundamentals of Perpetual Futures.* Working paper (arXiv)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "持有现货，做空永续合约，赚取资金费率。"
---

# 资金费率套息 / 期现基差

> **持有现货，做空永续合约，赚取资金费率。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 几天到几个月 | BTC、ETH 永续与现货 | 让 Claude 来写 ↓ |

## 核心机制

永续合约每隔几小时在多空之间支付「资金费率」，让价格贴近现货。在牛市中，通常是多头付给空头。买入现货并做空等量永续，可以保持市场中性并赚取资金费率。

## 经济逻辑

- 投机者的杠杆多头需求超过空头供给；套利者因弥合这一缺口而获得报酬。

## 精确规则

1. 跟踪各交易所的年化资金费率。
2. 资金费率明显为正时：做多现货，做空等量永续。
3. 资金费率转负或基差收窄时退出；保留充足的保证金缓冲。

## 数据需求

- 资金费率历史以及现货/永续价格（交易所 API、CCXT）

## 失效方式与反面证据

- 交易所 / 对手方风险（2022 年 FTX）。
- 资金费率可能迅速转负。
- 保证金不足时，空头腿可能在逼空中被强平。

## 原始研究与文献

He, S., Manela, A., Ross, O. & von Wachter, V. (2022). *Fundamentals of Perpetual Futures.* Working paper (arXiv).

## 关联卡片

[加密货币趋势跟踪](crypto-trend-following.md) · [加密因子（规模、动量）](crypto-cross-sectional-factors.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
