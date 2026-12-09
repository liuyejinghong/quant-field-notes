---
id: risk-drawdowns-and-crashes
title: "回撤与崩盘"
domain: 05-risk-portfolio
kind: concept
markets: [multi-asset]
tags: [risk, position-sizing, drawdowns-and-crashes]
evidence: practitioner
sources:
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "所需涨幅 = 1 / (1 − 亏损) − 1。📘 [亏损回本（3D）](https://hft.md/formulas/mental-math/loss-recovery/)"
---

# 回撤与崩盘

## 亏损的不对称性

| 亏损 | 回本所需涨幅 |
|---|---|
| −10% | +11% |
| −20% | +25% |
| −30% | +43% |
| −50% | +100% |
| −75% | +300% |
| −90% | +900% |

> 所需涨幅 = 1 / (1 − 亏损) − 1。

这就是为什么避免大亏比抓住大涨更重要。

## 每个系统化交易者都应该了解的崩盘

| 年份 | 事件 | 教训 |
|---|---|---|
| 1987 | 黑色星期一，标普单日 −20% | 厚尾是真实的；「投资组合保险」放大了抛售 |
| 1998 | LTCM 崩溃 | 杠杆 + 拥挤的收敛交易 + 相关性飙升 |
| 2007 | 量化地震（8 月） | 拥挤的统计套利组合同时去杠杆 |
| 2008 | 全球金融危机 | 套息交易和卖波动率爆仓；相关性 → 1 |
| 2009 | 动量崩盘 | 超跌股暴力反弹，重创空头一侧 |
| 2010 | 闪电崩盘 | 流动性可能在几分钟内消失 |
| 2018 | 波动率末日（2 月） | 做空 VIX 的产品一天内损失大部分价值 |
| 2020 | 新冠崩盘 | 史上最快的熊市；连债券都出现流动性紧张 |
| 2022 | 股债双杀；加密崩盘（Terra、FTX） | 60/40 和风险平价受损；加密中的对手方风险 |

## 专业人士如何保护自己

hft.md 的指南 **[顶级基金如何熬过崩盘](https://hft.md/crash/)** 把它分为五个层次：生存仓位、风险均衡的组合、趋势跟踪与波动率目标、用期权做尾部对冲，以及把它们全部结合起来，配有实时模型和 1987 年以来的每一次崩盘。

在本仓库中：
- **平衡：**[风险平价](../02-strategies/multi-asset/risk-parity.md)
- **适应：**[时间序列动量](../02-strategies/multi-asset/time-series-momentum.md)、[趋势过滤](../02-strategies/multi-asset/trend-filter-asset-allocation.md)、[波动率目标](../02-strategies/multi-asset/volatility-targeting.md)
- **仓位：**[仓位管理](position-sizing.md)、[凯利](kelly-criterion.md)

## 你的崩盘演习
