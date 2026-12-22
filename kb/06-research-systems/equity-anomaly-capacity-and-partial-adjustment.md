---
id: sys-equity-anomaly-capacity-and-partial-adjustment
title: "美股异象容量基准与部分调仓：35 个异象的中位容量 1.53B 美元与 13×–107× 扩容"
domain: 06-research-systems
subdomain: capacity
kind: concept
markets: [equities]
tags: [capacity, anomalies, transaction-cost, price-impact, partial-adjustment, turnover, liquidity, portfolio-construction]
evidence: empirical
sources:
  - "Avramov, D., Bongaerts, D., Crego, J. & Kvaerner, J. (2026). *The Capacity of Equity Anomalies.* Working Paper, SSRN 7524338, https://ssrn.com/abstract=7524338（SSRN 全文未读，2026-12-22 读 Quantpedia 2026-11-12 摘要与引文核验）"
  - "Quantpedia (2026-11-12). *The Capacity of Equity Anomalies.* https://quantpedia.com/the-capacity-of-equity-anomalies/（2026-12-22 读全文核验）"
updated: 2026-12-22
summary: "用 NYSE TAQ 2010–2023 估算 35 个美股异象的可移植 Alpha 容量：正容量因子中位 1.53B 美元，高 alpha 长腿各不足 2B，低 alpha 盈利策略支持 20–33B；部分调仓 τ<1 使中位容量升 13×，VW ML 组合 177M→19B 美元。"
---

# 美股异象容量基准与部分调仓：35 个异象的中位容量 \$1.53B 与 13×–107× 扩容

> **核心判断**：alpha（每美元收益）不等于容量（能部署多少美元）。用 NYSE TAQ 2010–2023 的价差、价格冲击与流动性补充数据估算 35 个美股异象后，**可移植 Alpha 容量**的排序与 alpha 排序大相径庭：最高 alpha 的两条多头腿各支撑不到 \$20 亿，而 alpha 低得多的盈利/现金流策略支撑 \$200–330 亿；放慢调仓（部分调仓 $\tau<1$）能让中位容量提升 13 倍、VW 机器学习组合从 \$1.77 亿扩到 \$190 亿。

## 1. 定义与数据

- **可移植 Alpha 容量（portable-alpha capacity）**：在扣除交易成本并做市场对冲后，策略复利仍不低于现金的最大初始资金规模。
- **数据**：NYSE TAQ 的股票-日价差、价格冲击与流动性补充估计，样本 2010–2023。
- **对象**：35 个基于特征的美股异象多空组合与多空因子。

## 2. 核心发现

| 发现 | 数字 |
| :--- | :--- |
| 最高 alpha 的两条多头腿容量 | 各 < \$2B |
| 低 alpha 的盈利/现金流策略容量 | \$20–33B |
| 利润率异象 vs 最高 5 日收益策略 | alpha 约为后者 2/5，容量为后者 97 倍 |
| 正容量因子中位容量 | \$1.53B（中位多头腿 \$1.32B） |
| 中位对冲基金净资产参照 | \$1.1B |
| 短期反转 | 月换手 1.8 次，\$10B 规模下月冲击成本 1.6% |
| Amihud 策略 | 月换手仅 0.12 次，但 \$10B 下月冲击成本 1.2%（持有不流动股票） |
| 部分调仓 $\tau<1$ | 正容量因子中位 \$1.5B → \$21B（中位提升 13×） |
| VW 机器学习复合 | \$177M → \$19B（约 107×） |
| EW 机器学习复合 | \$13M → \$1.3B（约 100×） |

**为什么差异来自价格冲击**：在 \$10B 规模下，最可扩展策略的月度冲击成本只有零点几个百分点或更低，最不可扩展的超过 1.5%；比例成本与方差拖累对多数异象小得多。换手与底层股票流动性是两个决定因素。

**部分调仓（partial adjustment）**：当 $\tau<1$ 时，离开目标五分位的股票在未来几个月逐步减仓而非立即清仓。容量排名大体保留（秩相关 0.93），但特质波动率与短期反转上升，应计与投资因子下降；盈利与质量因子仍居前。

## 3. 数值自检（Check 0）

```python
print(round(19_000 / 177, 1))        # 107.3 倍（VW ML 组合）
print(round(1300 / 13, 1))           # 100.0 倍（EW ML 组合）
print(round(21 / 1.5, 1))            # 14.0 是两个中位数之比；论文 13× 是逐策略增幅的中位数，二者本就不必相等
print(round(1.53 / 1.1, 2))          # 中位因子容量约为中位对冲基金净资产的 1.39 倍
```

## 4. 失效边界与风险

1. **工作论文，非同行评审**：SSRN 7524338；本卡未读 SSRN 全文，数字来自 Quantpedia 摘要与引文，精确冲击函数闭式、最优 $\tau$ 网格与 35 个异象分项表未核对。
2. **样本范围**：2010–2023 美股 NYSE TAQ；来源未声明市值覆盖范围，小盘外推需自验；非美市场与不同冲击 regime 未覆盖。
3. **容量估计依赖冲击模型**：价差、冲击与流动性补充的估计误差会直接传导到容量数字；不同冲击函数设定会改变绝对量级。
4. **部分调仓的代价**：$\tau<1$ 以更慢的信号衰减/更高的跟踪误差换取容量；容量提升不等于净 alpha 提升，需联合优化。
5. **未覆盖借券费、做空限制与拥挤**：容量模型主要计交易成本；借券费、召回风险与多空拥挤（见 [异象拥挤与市场质量侵蚀](../04-execution-microstructure/anomaly-crowding-and-market-quality-erosion.md)）会进一步压低净容量。
6. **不是业绩证明**：容量是「能装多少钱」的度量，不提供扣除所有摩擦后的可实现收益。

## 关联卡片

- [中低频策略容量上限估算：平方根冲击律、净夏普衰减曲线与最薄腿瓶颈](strategy-capacity-ceiling-and-sqrt-impact-decay.md)
- [缓冲与换手速度限制](../05-risk-portfolio/buffering-and-turnover-speed-limit.md)
- [异象拥挤与市场质量侵蚀：153 个异象暴露每 +1 SD 价差走阔 13%–14%、逆向选择 +13%](../04-execution-microstructure/anomaly-crowding-and-market-quality-erosion.md)
- [市场冲击理论：Kyle's Lambda、Amihud 非流动性与平方根冲击定律](../04-execution-microstructure/market-impact-kyle-amihud-sqrt.md)
- [按持仓百分比调仓的价格冲击：为什么大小盘的价格乘数相近](../04-execution-microstructure/proportional-portfolio-adjustment-and-flow-price-impact.md)
- [因子生命周期与动态权重治理](alpha-factory-factor-lifecycle-and-dynamic-weighting.md)
