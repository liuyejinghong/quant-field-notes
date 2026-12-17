---
id: strat-futures-roll-and-continuous-contracts
title: "期货主力合约换月规则、复权方法与展期成本陷阱"
domain: 02-strategies
subdomain: commodities
kind: concept
markets: [commodities, multi-asset, futures]
tags: [futures, roll, back-adjustment, panama-method, roll-yield, data-pitfall]
evidence: practitioner
sources:
  - "Carver, R. (2015). *Systematic Trading.* Harriman House (Chapter 3 & Appendix on Futures Stitching)."
  - "QuantStart / Sierra Chart Documentation. *Continuous Futures Contracts & Back-Adjustment Methods.*"
  - "pst-group/pysystemtrade: sysobjects/adjusted_prices.py (GPL-3.0)"
updated: 2026-12-17
summary: "期货合约有到期日，拼接连续序列时必须区分配对换月规则与 Panama 价差复权/比例复权，否则会引入虚假跳空或负价格失真。"
---

# 期货主力合约换月规则、复权方法与展期成本陷阱

> **核心判断**：期货回测中 80% 的“神秘假信号”与“虚假高夏普”源于错误的连续合约拼接：用未复权价格算均线会制造虚假突破，用价格差法算百分比收益会在低价区制造负价格崩溃，用百分比复权算价差又会扭曲绝对点差。

| 适用对象 | 核心用途 | 影响范围 |
|---|---|---|
| 🟢 基础设施 | 回测数据清洗与实盘展期调度 | 商品、股指、国债、外汇期货全品种 |

## 核心机制与经济逻辑

单份期货合约生命周期有限（通常数月），研究长期趋势或资产配置必须将其拼接为连续序列。但新旧主力合约切换当日往往存在天然基差（升水 Contango 或贴水 Backwardation），直接拼接会产生与真实市场涨跌无关的“展期跳空”：

- **信号计算与净值归因的分离原则**：你在回测中赚取的是**持有真实合约期间的价格变动加上展期成本**，而不是跳空本身。若回测发动机直接把旧合约 $100$ 元跳到新合约 $105$ 元当成 $+5\%$ 收益，或触发海龟/均线突破信号，回测结果完全无效。

## 精确规则与数据需求

### 1. 主力合约换月规则（Roll Schedule）

- **日历固定法**：在到期日前 $N$ 个交易日（如前 5–10 日，或遵循主流机构指数如 GSCI 的展期窗口）机械切换，无未来函数、实盘确定性强。
- **成交量/持仓量切换法（OI/Volume Roll）**：当远月合约连续 $k$ 日（通常 $k=2$）成交量与持仓量均大于当前主力时切换，**必须设“只进不退”单向锁（Ratchet）**，防止主力在临界点反复横跳导致回测频繁虚耗换手。

### 2. 两大主流复权方法对比

设切换日旧合约收盘为 $P_{\text{old}}$，新合约收盘为 $P_{\text{new}}$，价差 $\Delta = P_{\text{new}} - P_{\text{old}}$，比例 $r = P_{\text{new}} / P_{\text{old}}$：

| 复权方法 | 历史价格调整公式 | 保留的数学性质 | 核心缺点与适用场景 |
|---|---|---|---|
| **价差后复权（Panama / Additive）** | $P^{\text{adj}}_t = P_t + \Delta$（向后对齐最新合约） | **精确保留每日绝对点差 $\Delta P_t$**；适合计算 ATR、海龟 $N$、EWMAC 绝对差值 | 长期高贴水商品（如天然气）向历史回溯时可能出现**零或负价格**，导致百分比收益率分母失效 |
| **比例后复权（Ratio / Multiplicative）** | $P^{\text{adj}}_t = P_t \times r$ | **精确保留每日百分比收益率**；永远不会出现负价格，适合横截面动量与波动率 % 计算 | 扭曲历史绝对价格水平与绝对 ATR 点数，不可直接用于固定点差止损或跨品种名义价差计算 |

> **最佳实践（Double-Series Pattern）**：同时维护一条 `Panama` 序列（用于计算绝对点差、ATR 与点值 PnL）和一条 `Ratio` 序列（用于计算百分比波动率与仓位缩放），二者在实盘中均以**当前真实持仓合约价格**下单。

### 3. 展期成本与收益分解

总持有期货的真实收益率由两部分组成，不能混淆：

$$R_{\text{total}} = R_{\text{spot\_change}} + R_{\text{roll\_yield}}$$

- **贴水（Backwardation，近高远低）**：每当换月卖出高价近月、买入低价远月，产生正展期收益（Positive Roll Yield），但复权价格会向上抬升或向下压低历史价格；
- **升水（Contango，近低远高）**：换月卖出低价近月、买入高价远月，持续产生负展期磨损（Negative Roll Yield），典型如 VIX 期货与天然气。

### 4. 数据需求

- 逐个独立交割月份合约的未复权历史 OHLCV 与持仓量（Open Interest）、精确的合约到期日与交易所交割日历。

## 失效方式与反面证据

- **直接拼接未复权序列（Unadjusted Stitching）**：在升水商品（如 VIX 期货、天然气、原油远期）上直接拼接近月价格，每月换月产生剧烈向上/向下虚假跳空，不仅制造大量假突破信号，还会彻底扭曲波动率估计。
- **使用前向复权（Forward Adjustment）引发未来函数**：若在回测起点向未来逐次调整价格，会导致回测期内任何时刻的价格序列都依赖未来的换月价差（且实盘最新价格不再等于真实盘口价），极其危险。
- **忽略展期滑点与贴水/升水摩擦**：部分回测只算了“价格复权收益”却忘了在换月当日扣除“平旧开新”的双边手续费与跨期买卖价差（Calendar Spread Bid-Ask）。

## 关联卡片

[中国商品期货专属微结构与交易制度](../../04-execution-microstructure/china-commodity-futures-microstructure-and-institutional-rules.md) · [硬商品物理季节性、Full Carry 跨期/蝶式价差与美股商品传导边界](commodity-seasonality-calendar-butterfly-and-equity-transmission.md) · [CTA 拥挤调仓足迹、换月冲击与执行跨度](../../04-execution-microstructure/cta-crowding-rebalancing-footprint-and-roll-congestion.md) · [海龟交易法则：唐奇安通道突破与 ATR 风险单位](../multi-asset/turtle-donchian-breakout.md) · [EWMAC 多速度均线差趋势预测](../multi-asset/ewmac-trend-forecast.md) · [商品期限结构套利](commodity-term-structure.md) · [商品基差动量](commodity-basis-momentum.md)

> [!CAUTION]
> 仅供学习与研究参考，不构成投资建议。任何期货策略上线前，必须确认信号序列与 PnL 归因均使用未受“虚拟跳空”污染的拼接规则。
