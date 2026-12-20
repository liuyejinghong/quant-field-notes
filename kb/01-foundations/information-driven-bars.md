---
id: found-information-driven-bars
title: "信息驱动 K 线：成交量柱、成交额柱、Tick 不平衡柱 TIB 对比时间柱"
domain: 01-foundations
subdomain: afml
kind: concept
markets: [multi-asset]
tags: [afml, dollar-bars, volume-bars, tick-imbalance-bars, microstructure, sampling]
evidence: peer-reviewed
sources:
  - "López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley (Ch. 2)."
  - "Easley, D., López de Prado, M., & O'Hara, M. (2012). Flow Toxicity and Liquidity in a High-Frequency World."
updated: 2026-12-10
summary: "时间柱按物理时钟等距采样，导致冷清时段过采样而剧烈行情欠采样；成交额柱与信息不平衡柱按市场信息流速率采样，能显著恢复收益正态性与同方差性。"
---

# 信息驱动 K 线：成交量柱、成交额柱、Tick 不平衡柱 TIB 对比时间柱

> **核心判断**：市场不是按墙上的时钟均匀运转的——开盘/收盘/重大新闻 1 分钟内的信息量可能超过午盘冷清 2 小时。改用成交额柱（Dollar Bars）或信息不平衡柱（TIB/VIB）采样，是消除金融时间序列厚尾与序列相关的底层数据工程。

## 核心公式与直觉

### 1. 为什么时间柱（Time Bars）在统计上是劣质的

传统 1 分钟或 1 小时 K 线按固定物理时间切片，导致：
- **低活跃期过采样**：大量重复无信息噪音，拉低信噪比。
- **高活跃期欠采样**：剧烈行情下多空激烈博弈的微观结构全被压缩进一根 K 线。
- **严重偏离 IID 假设**：时间柱收益率呈现极强的肥尾、偏度与波动率聚集（GARCH 效应）。

Equivolume 以盒宽表示成交量是前身，现代信息驱动 Bars 则按成交量/成交额/不平衡阈值切柱；P&F/Kagi/TLB/Range Bars 等非时间图表见[非时间价格图表族：P&F、Kagi、三线反转、Range Bars 与 Equivolume](../09-indicators-factors/point-and-figure-kagi-tlb-and-range-bars.md)。

### 2. 三类主流替代采样柱

1. **成交量柱（Volume Bars）**：每累计成交 $V^*$ 股/张合约生成一根 K 线。消除部分时间不均匀性，但在标的股价翻倍或腰斩后，同样成交股数对应的名义资金量不再可比。
2. **成交额柱（Dollar Bars）**：每累计成交名义金额 $\sum_i P_i V_i \ge D^*$ 生成一根 K 线。
   - **核心优势**：对价格大幅涨跌与拆股天然稳健；每日生成的 K 线数量随市场总资金活跃度动态缩放，统计分布最接近正态分布且方差更平稳。
3. **Tick 不平衡柱（TIB: Tick Imbalance Bars）**：当带符号的成交方向（Tick Rule：$b_t \in \{-1, +1\}$）累积不平衡量突破预期阈值时立刻切柱：
   $$\theta_T = \sum_{t=1}^{T} b_t, \qquad |\theta_T| \ge \mathbb{E}_0[T] \cdot \left|2\mathbb{P}(b_t = 1) - 1\right|$$
   其中 $\mathbb{E}_0[T]$ 与 $\mathbb{P}(b_t = 1)$ 通过历史柱长与买方比例的 EWMA 动态估计。当知情交易者（Informed Traders）单边扫盘导致订单流严重失衡时，TIB 会高频加速生成，提前捕捉流动性枯竭与趋势启动。

## 实战应用

1. **首选 Dollar Bars 作为中低频与 ML 特征底座**：
   - 阈值 $D^*$ 通常设为样本期日均成交额的 $1/20$ 到 $1/50$（如希望平均每天生成约 20–50 根柱子），或按月度/季度滚动日均成交额动态调整阈值，防止跨年流动性增长 10 倍后单日柱数爆炸。
2. **在微观结构与订单流策略中引入 TIB / VIB**：
   - 将 TIB 与 [三栏位标签](triple-barrier-and-meta-labeling.md) 结合：由于柱子本身已按信息速率生成，垂直栏位（如固定 10 根 TIB）会自动在活跃期缩短持仓物理时间、在冷清期延长等待时间。
3. **验证改善效果的统计指标**：
   - 对比 Time Bars 与 Dollar Bars 的 Jarque-Bera 正态性统计量、一阶自相关及 ARCH 异方差检验，通常 Dollar Bars 的超额峰度会有显著下降。
4. **四类 K 线采样机制速查对比**：

| 采样类型 | 触发条件 | 抗价格量级变化 | 捕捉订单流毒性 | 适用场景 |
|---|---|---|---|---|
| **Time Bars** | 固定物理时间 $\Delta t$ | 差（冷清期过采样） | 无 | 传统指标对照、日历对齐 |
| **Volume Bars** | 累计成交量 $V^*$ | 差（受股价拆股影响） | 弱 | 股数/张数恒定的短期品种 |
| **Dollar Bars** | 累计成交额 $D^*$ | **强** | 中 | **中低频量化与 ML 通用底座** |
| **Tick Imbalance (TIB)** | 带符号 Tick 不平衡超阈值 | **强** | **极强** | 高频微观结构、知情交易流追踪 |

## 失效方式与常见误区

- **跨多年回测使用静态固定 Dollar 阈值**：例如 2017 年 BTC 日均成交额与 2024 年相差数十倍，固定阈值会导致早期一周只有 1 根柱、后期一天几百根柱；阈值必须使用因果滚动窗口（如过去 30 日日均成交额的固定比例）动态更新。
- **TIB 参数震荡与无限长柱/零长柱退化**：若 $\left|2\mathbb{P}(b_t=1)-1\right|$ 接近 0，阈值会缩到极小导致毫秒级碎柱；若遇极窄盘口平衡期，阈值可能长期不触发。实务必须设置 `min_bar_len` 与 `max_bar_len`（或 `max_time_duration`）上下限保护。
- **缺失逐笔成交数据却用 1m K 线伪造 Dollar Bars**：用分钟 OHLCV 近似切分无法准确还原单笔跨越阈值的精准切点，只能做粗略近似。
- **跨品种组合直接混用未对齐的信息柱**：若多资产配对或截面因子模型需要同步时间截面，各自独立切分的 Dollar Bars 时间戳无法对齐，此时仍需在信息柱提取特征后按统一时钟采样或事件驱动对齐。
- **忽略开盘集合竞价的单笔巨额成交**：股票开盘/收盘集合竞价的单一巨量 Tick 可能一次性跨越数倍 $D^*$ 阈值，切柱逻辑需决定是单笔成柱还是拆分为多根等额虚拟柱。

## 关联卡片

- [三栏位标签与元标签](triple-barrier-and-meta-labeling.md)
- [分数阶差分](fractional-differentiation.md)
- [样本唯一性与序列自助抽样](sample-weights-and-uniqueness.md)
- [时间序列基础](time-series.md)
- [机器学习基础](machine-learning.md)
- [非时间价格图表族：P&F、Kagi、三线反转、Range Bars 与 Equivolume](../09-indicators-factors/point-and-figure-kagi-tlb-and-range-bars.md)

> [!NOTE]
> 在加密货币与高频期货研究中，Dollar Bars 往往是最具性价比的第一步升级：几乎零额外调参成本，就能显著改善技术指标与树模型特征的跨期平稳性。
