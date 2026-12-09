---
id: risk-position-sizing
title: "仓位管理"
domain: 05-risk-portfolio
kind: concept
markets: [multi-asset]
tags: [risk, position-sizing]
evidence: practitioner
sources:
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "仓位 =（权益 × 风险 %）/（入场价 − 止损价）"
---

# 仓位管理

两个使用相同信号的交易者，仅仅因为仓位不同，结果就可能完全不同。

## 1. 固定比例（每笔风险）

每笔交易拿权益的固定百分比去冒险，以止损被触发时的亏损来衡量。

> **仓位 =（权益 × 风险 %）/（入场价 − 止损价）**

例子：20,000 美元账户，1% 风险 = 200 美元。50 美元买入，止损 46 美元 → 每股风险 4 美元 → **50 股**。

系统化策略常见的风险比例：每笔 0.25–1%。

## 2. 波动率仓位（单个仓位的风险平价）

让每个仓位的预期波动率相同，而不是金额相同。

> **权重 = 目标波动率 / 资产波动率**

例子：每个仓位目标年化 10% 波动率。债券波动 6% → 权重 1.67（需要杠杆）或上限设为 1；比特币波动 60% → 权重 0.17。[时间序列动量](../02-strategies/multi-asset/time-series-momentum.md)和[风险平价](../02-strategies/multi-asset/risk-parity.md)就是这样确定仓位的。

## 3. 基于 ATR 的止损与仓位

平均真实波幅（ATR）衡量包括跳空在内的典型日内波动。把止损设在 k × ATR（例如 2 ATR），再用固定比例公式计算仓位，在波动大的市场中会自动缩小仓位。

## 4. 对整个组合做波动率目标

调整整个组合，使其估计波动率保持在目标附近（例如 10–15%）。见[波动率管理组合](../02-strategies/multi-asset/volatility-targeting.md)，并运行 `python code/strategies/volatility_targeting.py`。

## 5. 凯利（以及为什么不该用全凯利）

数学上增长最优的仓位，但对回撤极其残酷，并且对优势估计的误差非常敏感。阅读[凯利页面](kelly-criterion.md)。

## 组合层面的限制

| 限制 | 合理的起点 |
|---|---|
| 每笔最大风险 | 权益的 0.5–1% |
| 每日最大亏损 | 2–3% → 当天停止交易 |
| 单一仓位上限 | 权益的 10–20%（不加杠杆） |
| 总杠杆上限 | 实盘满一年之前 1–2 倍 |
| 触发复盘的最大回撤 | 15–20% → 停下、复盘、调整仓位 |
