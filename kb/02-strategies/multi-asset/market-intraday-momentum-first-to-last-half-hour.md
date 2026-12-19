---
id: strat-market-intraday-momentum-first-to-last-half-hour
title: "市场日内动量：首尾半小时谱系、跨市场分化与纯 OHLCV 前推边界"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [equities, futures]
tags: [intraday-momentum, imom, market-timing, spy, ohlcv, out-of-sample, cross-market]
evidence: peer-reviewed
sources:
  - "Gao, L., Han, Y., Li, S. Z. & Zhou, G. (2018), Market intraday momentum, Journal of Financial Economics, 129(2), 394-414, https://www.semanticscholar.org/paper/Market-intraday-momentum-Gao-Han/eb5931b46eb39831d053babe7bfed0f4687f0cea"
  - "Baltussen, G., Da, Z., Lammers, S. & Martens, M. (2021), Hedging demand and market intraday momentum, Journal of Financial Economics, 142(1), 377-403"
  - "Limkriangkrai, M., Chai, D. & Zheng, X. (2023), Market intraday momentum: APAC evidence, Pacific-Basin Finance Journal, Vol. 80, 102086"
  - "Mesfin, M. (2026), Structural Limits of OHLCV-Based Intraday Momentum Signals in MNQ Futures: A Systematic Falsification Study, arXiv:2605.04004 (preprint, not peer reviewed), https://arxiv.org/abs/2605.04004"
updated: 2026-12-19
summary: "Gao et al. (2018) 首半小时收益正向预测尾盘半小时收益，高波、高量与衰退日更强；但该效应在亚太不普遍、亚太在 COVID 期间减弱（美国仍稳健），纯 OHLCV 规则在期货前推检验中多数未过摩擦与稳定性门槛，不可跨市场跨年照搬。"
---

# 市场日内动量：首尾半小时谱系、跨市场分化与纯 OHLCV 前推边界

> **核心判断**：学术意义上的市场日内动量（IMOM）不是任意分钟趋势追涨，而是**首半小时（含隔夜信息）→ 尾盘半小时**的特定跨时段可预测性；它依赖低频再平衡与迟到知情流的制度土壤，在亚太市场不普遍成立，且纯 OHLCV 规则在现代期货摩擦下被前推证伪。

## 1. 13 个半小时段与回归骨架

将美股常规交易日 09:30–16:00 ET（390 分钟）等分为 13 个半小时区间 $j \in \{1,\dots,13\}$，定义：

$$r_{1,t} = \frac{P_{10{:}00,t}}{P_{16{:}00,t-1}} - 1, \qquad r_{12,t} = \frac{P_{15{:}30,t}}{P_{15{:}00,t}} - 1, \qquad r_{13,t} = \frac{P_{16{:}00,t}}{P_{15{:}30,t}} - 1$$

其中 $r_{1,t}$ 覆盖前一日收盘到当日 10:00（包含隔夜跳空），$r_{12,t}$ 为倒数第二个半小时，$r_{13,t}$ 为尾盘目标半小时。标准预测回归为：

$$r_{13,t} = \alpha + \beta_1 r_{1,t} + \beta_{12} r_{12,t} + \varepsilon_t$$

核心检验是 $\beta_1 > 0$：首半小时收益正向预测尾盘半小时收益，且效应在高波动日、高成交量日与经济衰退日更强（Gao, Han, Li & Zhou, 2018，1993–2013 年 SPY 高频数据）。

三段互不重叠（其中 $r_{12}$ 与 $r_{13}$ 首尾相接）的数值核对：设 $P_{16{:}00,t-1} = 100$，$P_{10{:}00,t} = 101$，$P_{15{:}00,t} = 103$，$P_{15{:}30,t} = 103.3$，$P_{16{:}00,t} = 104$：

- $r_{1,t} = 101/100 - 1 = 1.0000\%$；
- $r_{12,t} = 103.3/103 - 1 = 0.2913\%$；
- $r_{13,t} = 104/103.3 - 1 = 0.6776\%$。

$r_1$ 覆盖 $(t-1\text{ 收盘}, 10{:}00]$，$r_{12}$ 覆盖 $(15{:}00, 15{:}30]$，$r_{13}$ 覆盖 $(15{:}30, 16{:}00]$；隔夜只在 $r_1$ 中出现一次，不会被重复计入。三者量纲均为无量纲收益率。

## 2. 机制链路：从隔夜信息到尾盘集中执行

因果时序不是“价格突破均线所以继续涨”，而是：

1. 隔夜新闻、财报与开盘集合竞价释放信息，形成 $r_{1,t}$；
2. 受低频调仓约束的机构无法在开盘瞬间完成全部调整，叠加迟到知情交易者分批消化信息（Gao et al. 2018 的隔夜信息/迟到知情流解释与后续执行压力机制一致）；
3. Baltussen, Da, Lammers & Martens (2021) 将杠杆 ETF 日终再平衡与期权做市商负 Gamma 对冲需求归因为尾盘集中执行压力的重要来源，累积单边库存缺口；
4. 尾盘 15:30–16:00 ET 集中执行，产生与早盘同向的 $r_{13,t}$。

因此该效应本质上是**执行约束与再平衡流的可预测性**，而不是普适的动量定律；一旦市场制度、ETF 结构或交易时段不同，传导链就会断开。

## 3. 跨市场分化：亚太不普遍成立

Limkriangkrai, Chai & Zheng (2023) 复现美国与五大亚太市场 ETF（中国、香港、日本、新加坡、韩国）发现：

- 美国 IMOM 在 COVID-19 期间仍然稳健；
- 亚太市场**并不普遍存在** IMOM，仅在主要中国与日本市场观测到，韩国仅见弱证据（weak evidence）；
- 在 COVID-19 危机期间，亚太 IMOM 反而减弱。

原因是各法域的交易制度差异直接改变机制成立条件：午间休市、T+1 交割/卖出限制、收盘集合竞价与涨跌停制度都会改变“早盘信息→尾盘执行”的滞后结构，故不可把 1993–2013 美股 SPY 参数机械搬到其他市场。

## 4. 纯 OHLCV 前推检验与摩擦门槛

Mesfin (2026，未经同行评审的预印本，arXiv:2605.04004) 在微型 E-mini 纳斯达克 100 期货（MNQ）上以 2021-12 至 2025-08 扩展窗口前推、样本外 2023–2025 检验 **14 个 OHLCV 信号族**，并以 `2.0 pts` 固定名义摩擦门槛验收：

- 其中 **11 组**毛收益低于 `2.0 pts` 固定名义摩擦门槛；
- 其余 **3 组**虽过摩擦门，但未通过 $T$ 值与跨年稳定性验收：最接近的 gap continuation short 的 $T=1.46$ 仅 35 笔样本外交易；ORB 做多持有 15 根 5 分钟 bar 的 $T=0.88$、447 笔样本外交易；
- 文中同时报告 2 个通过全部门槛的正对照（$T=3.11$ 与 $4.30$），说明检验框架本身非必然失败；对 MGC 仅做了一个 OU 均值回归交叉检验而非动量检验，且该文测试的是零售 OHLCV 形态而非 Gao et al. (2018) 的首尾半小时设定。

该证据仅针对零售 OHLCV 形态，未验证 L2/L3 订单流或跨市场库存信号；但它足以说明：**在现代期货真实摩擦下，仅凭 K 线派生的日内动量方向信号难以稳定覆盖成本**。回测代码还须强制在 $t$ 时刻只使用 $t$ 之前的信息，严禁用当日未来收盘价定义盘中信号或事后重画区间。

## 5. 失效方式与反面证据

1. **把 1993–2013 美股参数外推到其他市场/资产**：亚太仅中国与日本观测到效应、韩国仅弱证据，且危机期减弱；加密 7×24 无统一开收盘，更不可直接照搬。
2. **纯 OHLCV 规则跨年失效**：MNQ 前推样本外 14 个信号族中 11 组未过 2.0 pts 摩擦门、3 组未过 T/跨年稳定性，2024 年体制切换即击穿样本内参数；MGC 仅做 OU 均值回归交叉检验，不能据此概括为所有日内动量都被证伪。
3. **忽略真实摩擦**：MNQ `2.0 pts` 固定名义摩擦门槛（MGC `0.50 pts` 仅用于 OU 均值回归交叉检验）会把边际小于成本的信号直接变为负期望；不扣费的日内动量回测不具备验收意义。
4. **前视泄露**：用当日最终收盘或事后确定的区间高低点回填盘中信号，会制造虚假高胜率。
5. **把 IMOM 当成全天候追涨杀跌**：该效应只在特定时段（首半小时→尾盘半小时）与高波/高量/衰退日增强，全天候高频追单只会放大换手与滑点。

## 关联卡片

- [Concretum Noise Area 与指数日内动量（IMOM）](../equities/concretum-noise-area-intraday-momentum.md)
- [开盘区间突破（ORB）：经典 Crabel 形态与美股个股 RVOL 筛选](../equities/opening-range-breakout.md)
- [隔夜收益、隔夜漂移消失实证与日内突破时段互补](../equities/overnight-vs-intraday.md)
- [中金所股指期货（IH/IF/IC/IM）贴水结构：分红回落剥离、对冲压力与滚贴水指增核算](cffex-index-futures-discount-dividend-and-roll-enhancement.md)
- [做市引擎在线校准、队列价值与内部化带](../../04-execution-microstructure/mm-online-calibration-queue-value-and-internalization.md)
- [成交量分布 Volume Profile（POC/VA）与 Footprint 足迹图微结构](../../09-indicators-factors/volume-profile-and-footprint-microstructure.md)
