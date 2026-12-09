---
id: found-time-series
title: "交易者的时间序列"
domain: 01-foundations
kind: concept
markets: [multi-asset]
tags: [foundations, math, time-series]
evidence: peer-reviewed
sources:
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "价格是时间上的序列，几乎每个量化概念都在讨论今天与昨天的关系。"
---

# 交易者的时间序列

价格是时间上的序列，几乎每个量化概念都在讨论今天与昨天的关系。

---

## 收益率：简单收益与对数收益

- 简单收益：rₜ = Pₜ / Pₜ₋₁ − 1（在组合中可跨**资产**相加）
- 对数收益：ln(Pₜ / Pₜ₋₁)（可跨**时间**相加）

组合计算用简单收益，复利/统计用对数收益。永远使用**复权**价格（拆股、分红）。

## 随机游走

如果价格是纯随机游走，过去的走势对未来毫无信息，大多数交易规则都只是噪声。每个策略都在声称价格在某个特定方面**不是**完美的随机游走。

## 自相关：动量与均值回归

自相关 = 一个序列与自身过去值的相关性。

- 某个周期上**正**自相关 → 趋势延续 → [动量](../02-strategies/multi-asset/time-series-momentum.md)
- **负**自相关 → 走势反转 → [反转](../02-strategies/equities/short-term-reversal.md)、[配对交易](../02-strategies/equities/pairs-trading.md)

## 均值回归与半衰期

对于服从 sₜ = φ·sₜ₋₁ + ε 的价差，**半衰期**（差距收敛一半所需时间）为 ln(0.5) / ln(φ)。它告诉你一笔配对交易大概要多久；如果半衰期比你能持有的时间还长，就别交易它。

## 波动率聚集

平静之后是平静，剧烈之后是剧烈。这就是为什么近期波动率能预测近期未来的波动率，也是[波动率目标](../02-strategies/multi-asset/volatility-targeting.md)和大多数仓位管理方法的基础。

- **EWMA 波动率：**σ²ₜ = λ·σ²ₜ₋₁ + (1 − λ)·r²ₜ₋₁（RiskMetrics 使用 λ = 0.94）
- **GARCH(1,1)：**增加了一个长期平均波动率，估计值会向它回归

## 平稳性

大多数统计方法假设过程不随时间变化。价格不平稳；收益大致平稳；价差可能平稳也可能不平稳。市场还会切换**体制**（低利率时代与高利率时代、十进制报价前后）。一个体制下的结果可能无法延续到另一个体制。

---

**下一页：**[🤖 机器学习 →](machine-learning.md)
