---
id: sys-crypto-factor-layer
title: "面向 CEX 中低频研究的加密因子层设计"
domain: 06-research-systems
subdomain: factors
kind: architecture
markets: [crypto-spot, crypto-perp]
tags: [crypto, factors, funding, open-interest, liquidity, cross-sectional, data-requirements]
evidence: practitioner
sources:
  - "Practitioner research on CEX crypto-native factor families & data requirements"
updated: 2026-12-10
summary: "加密量化不应机械照搬股票因子库，而应以动量、波动、流动性为主干，叠加 funding、basis、open interest 等加密原生状态变量，并严格区分方向性 Alpha 与拥挤度风控叠层。"
---

# 面向 CEX 中低频研究的加密因子层设计

> **核心判断**：对 CEX 中低频加密研究，真正的问题不是“怎么把股票几百个因子照搬过来”，而是**哪些加密原生状态变量能在扣除真实费率与流动性约束后，稳定解释时间序列或横截面收益**。

---

## 1. 五大核心因子家族

1. **收益 / 动量 / 趋势（最稳健的跨市场迁移主干）**：
   - 多周期收益、均线差、突破距离、趋势持续性、残差动量（剥离 BTC 大盘 Beta 后的相对强弱）。
2. **波动率 / 路径特征（更适合做仓位缩放与体制过滤）**：
   - 已实现波动率、ATR%、上下行波动不对称、波动率的波动率（vol-of-vol）、趋势效率比。这类特征多数时候不适合单独做方向信号，但非常适合作为**波动率目标杠杆**和**风险体制开关**。
3. **流动性 / 可交易性（既是过滤器也是风控输入）**：
   - 成交额（quote/dollar volume）、成交笔数、换手持续性、成交量冲击。很多纸面高夏普山寨币因子一旦剔除低流动性尾部币种会瞬间消失。
4. **Funding / Basis / Open Interest（最加密原生的变量）**：
   - 资金费率水平/变化/z-score、永续相对指数/标记价基差、持仓量（OI）水平与价量/价仓背离。
   - **关键区分**：这类指标既是潜在 Alpha，但更常扮演**拥挤度（crowding）与清算崩盘风险预警**角色。
5. **横截面变换原语（多币种选币必需）**：
   - 按同一时间戳做截面百分位排名（percentile rank）、截面对齐 z-score、剥离大盘后的残差排序、市场广度（breadth）与离散度（dispersion）。

---

## 2. 因子研究的数据最低要求

- **OHLCV + 成交额 + 成交笔数**：统一 UTC 时间戳、无缺失跳洞、明确标注标的上市/下架时间（防幸存者偏差）；
- **永续合约历史资金费率（8h/周期）与标记/指数价格**：绝不能用常数假设替代历史真实资金费；
- **持仓量（OI）与盘口快照（可选）**：用于拥挤度与容量评估。

---

## 3. CTA 时间序列 vs 横截面多空的关系

- **时间序列（TSMOM / 单币趋势）**：赚单边大趋势与波动扩张的钱，对 BTC/ETH 主流币容量大；
- **横截面（CS 排序多空）**：做多强币、做空弱币以对冲大盘 Beta，但对山寨币借币/资金费、换手摩擦与极端逼空尾部风险极度敏感。两者应分层评估，不可混用同一套止损逻辑。

---

## 关联卡片

- [加密货币横截面因子](../02-strategies/crypto/crypto-cross-sectional-factors.md)
- [资金费率套息 / 期现基差](../02-strategies/crypto/funding-rate-basis.md)
- [Qlib 方法论深度评析与加密市场迁移](qlib-methodology-and-crypto-migration.md)
- [程序化交易栈 vs 真正的量化研究栈](quant-research-stack-overview.md)
