---
id: sys-crypto-factor-layer
title: "面向 CEX 中低频研究的加密因子层设计"
domain: 06-research-systems
subdomain: factors
kind: architecture
markets: [crypto-spot, crypto-perp]
tags: [crypto, factor, funding, open-interest, liquidity, cross-sectional, data-requirements]
evidence: practitioner
sources:
  - "Practitioner data-contract specification for CEX crypto-native factor families"
  - "Cross-referenced with kb/04-execution-microstructure/perp-funding-mark-algorithm-design-and-adl.md (variable funding cadence)"
updated: 2026-12-12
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

## 2. 因子研究的数据契约最低要求

- **OHLCV + 成交额 + 成交笔数**：统一 UTC 时间戳、明确 `bar_open`/`bar_close` 约定、字段单位统一（标价币 vs 计价币 USDT）、标注上市/下架时间与历史交易对更名（防幸存者偏差）；
- **永续合约历史资金费率与标记/指数价格**：**严禁写死 8h 固定结算周期**——交易所可在高波动期将结算频率动态切为 `4h / 2h / 1h`（见 [永续资金费算法与 ADL 引擎](../04-execution-microstructure/perp-funding-mark-algorithm-design-and-adl.md)），须记录每条费率对应的真实结算时间戳与 `funding_interval_hours`，绝不用常数替代历史真实资金费；
- **持仓量（OI）与截面冻结时间戳**：明确 OI 是按币本位张数还是美元名义额计量，并在同一 UTC 截面冻结后再做横截面 rank / z-score，防止不同步币种混入未来信息。

---

## 3. CTA 时间序列 vs 横截面多空与失效边界

- **时间序列（TSMOM / 单币趋势）**：赚单边大趋势与波动扩张的钱，对 BTC/ETH 主流币容量大；
- **横截面（CS 排序多空）**：做多强币、做空弱币以对冲大盘 Beta，但对山寨币借币/资金费、换手摩擦与极端逼空尾部风险极度敏感。两者应分层评估，不可混用同一套止损逻辑。
- **典型失效边界**：(1) **低流动性尾部幻觉**——剔除日均成交额排名靠后的尾部山寨币或施加真实冲击后，大量纸面高 IC 因子归零；(2) **资金费反杀**——横截面空头腿在极端行情下承担负资金费率或被动态缩周期收割，毛收益为正但扣费后净亏；(3) **无成本证伪**——仅列特征名录不做净成本与换手衰减验真，无法证明因子存在可交易 Alpha。

---

## 关联卡片

- [加密货币横截面因子](../02-strategies/crypto/crypto-cross-sectional-factors.md)
- [资金费率套息 / 期现基差](../02-strategies/crypto/funding-rate-basis.md)
- [Qlib 方法论深度评析与加密市场迁移](qlib-methodology-and-crypto-migration.md)
- [零到一交易系统装配蓝图：Reuse / Buy / Own 三分红线、四赛道最小栈与渐进交付门禁](zero-to-one-trading-system-blueprint.md)
- [永续合约引擎设计：钳位资金费算法、标记价中位数、保险基金与 ADL](../04-execution-microstructure/perp-funding-mark-algorithm-design-and-adl.md)
- [加密永续 Stat Arb 特征、IC 衰减与合成](../02-strategies/crypto/crypto-stat-arb-features-ic-decay-and-combination.md)
