---
id: risk-kelly-criterion
title: "凯利公式"
domain: 05-risk-portfolio
kind: concept
markets: [multi-asset]
tags: [risk, position-sizing, kelly-criterion]
evidence: peer-reviewed
sources:
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "f\\* = p − q / b"
---

# 凯利公式

当你有优势时，应该拿多少本金去下注？太少增长慢，太多即使有优势也会破产。凯利就是让长期增长最大化的那个规模。

## 公式

对于一个以概率 p 赢得 b 倍本金、以概率 q = 1 − p 输掉本金的赌注：

> **f\* = p − q / b**

对于平均超额收益为 μ、波动率为 σ 的连续收益：

> **f\* ≈ μ / σ²**（基于夏普的增长最优组合版本：杠杆 ≈ 夏普 / σ）

## 例子

胜率 55%，赔率 1:1（b = 1）→ f\* = 0.55 − 0.45 / 1 = **每次下注本金的 10%**。

超额收益 8%、波动率 16% 的策略 → f\* ≈ 0.08 / 0.16² = **3.1 倍杠杆**。这个数字正好说明了为什么全凯利很危险。

## 为什么实践者用半凯利（或更少）

- **你对优势的估计是错的。**高估优势会让凯利过度下注，后果可能是灾难性的。下注不足只损失一点增长。
- **回撤巨大。**在全凯利下，你的本金某个时候被腰斩的概率大约是 50%。
- **半凯利**保留了约 75% 的增长率，回撤却小得多。

| 凯利比例 | 增长率（相对全凯利） | 波动率（相对全凯利） |
|---|---|---|
| 0.25 | 约 44% | 25% |
| 0.5 | 约 75% | 50% |
| 1.0 | 100% | 100% |
| 2.0 | **0%**（增长消失） | 200% |

下注**两倍**凯利，长期增长为零；超过这个比例，即使有正优势也必然破产。

## 它出现在哪里

- [预测市场](../04-execution-microstructure/prediction-markets.md)中的仓位（根据你的概率优势使用分数凯利）
- [风险平价](../02-strategies/multi-asset/risk-parity.md)中的杠杆决策
- 面试经典题：见 [hft.md 题库](https://hft.md/questions/)
