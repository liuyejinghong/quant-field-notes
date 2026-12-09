---
id: strat-vix-futures-basis
title: "VIX 期货基差"
domain: 02-strategies
subdomain: options-volatility
kind: strategy
markets: [options, equities]
tags: [options-volatility, vix, futures, basis]
evidence: peer-reviewed
sources:
  - "Simon, D. P. & Campasano, J. (2014). *The VIX Futures Basis: Evidence and Trading Strategies.* Journal of Derivatives, 21(3)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "交易 VIX 期货与现货 VIX 之间的差距。"
---

# VIX 期货基差

> **交易 VIX 期货与现货 VIX 之间的差距。**

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🔴 高级 | 几天到几周 | VIX 期货 | 让 Claude 来写 ↓ |

## 核心机制

VIX 期货通常高于现货 VIX（期货升水），并在到期时向现货漂移。当溢价很大时，做空期货（对冲股市波动）历史上能赚钱；当期货低于现货（现货升水）时则相反。

## 经济逻辑

- 与波动率风险溢价相同的保险逻辑，只是通过期货曲线来表达。

## 精确规则

1. 每日展期收益 =（近月期货 − 现货 VIX）/ 距结算天数。
2. 展期 > +0.10/天时做空，< −0.10 时做多；用指数期货对冲股票贝塔。

## 数据需求

- VIX 期货结算价、现货 VIX、指数期货

## 失效方式与反面证据

- 波动率可能一天之内翻几倍。仓位要极小，并预设止损。
- 2018 年 2 月有几只做空波动率的产品崩溃。

## 原始研究与文献

Simon, D. P. & Campasano, J. (2014). *The VIX Futures Basis: Evidence and Trading Strategies.* Journal of Derivatives, 21(3).

## 关联卡片

[波动率风险溢价（卖出看跌期权）](volatility-risk-premium.md) · [离散度交易](dispersion-trading.md)

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。
