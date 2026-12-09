---
id: strat-dual-thrust
title: "Dual Thrust 日内区间突破策略"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset, futures]
tags: [intraday, breakout, range, futures, momentum]
evidence: practitioner
sources:
  - "Chalik, M. (1990s). *Dual Thrust Trading System.* Futures Truth Magazine Top 10 Systems."
  - "je-suis-tm/quant-trading: Dual Thrust backtest.py (Apache-2.0)"
  - "ringoshinnytech/tqsdk-strategies (GitHub open-source reference)"
updated: 2026-12-10
summary: "基于前 N 日振幅与开盘价构建上下动态突破阈值，允许不对称系数 $K_1, K_2$ 适配多空结构差异。"
---

# Dual Thrust 日内区间突破策略

> **核心判断**：Dual Thrust 用前 $N$ 日高低点与收盘价的四重极差定义“昨日有效波动区间”，在日内开盘价上下划定不对称突破轨道，兼具趋势跟随与反手反转能力。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 日内（或隔夜持有至反向信号） | 股指期货、商品期货、流动性较好的加密永续合约 |

## 核心机制与经济逻辑

Dual Thrust 由 Michael Chalek 于 1990 年代提出，曾长期位列 Futures Truth 排行榜前十。相比传统固定百分比或单一前日高低点突破，Dual Thrust 的核心在于：

- **抗单日异常噪声的区间度量**：同时计算“最高价与最低收盘价之差”及“最高收盘价与最低价之差”，取较大者作为基础振幅 `Range`。即使某日出现短暂插针，收盘价锚定机制也能过滤部分虚高波动，避免次日轨道过宽导致信号钝化。
- **不对称动能阈值**：通过分离多头系数 $K_1$ 与空头系数 $K_2$，适应不同资产的多空微结构差异（如股指期货通常跌速快于涨速，可设置 $K_1 \neq K_2$）。
- **日内动量延续效应**：开盘后价格突破均衡区间，往往意味着隔夜新信息或日内主力资金完成方向性定价，日内趋势具有一定延续性。

## 精确规则与数据需求

### 1. 基础区间 `Range` 计算

取过去 $N$ 个交易日（不含当日）的日线数据：

$$HH = \max_{i=1..N}(High_{t-i}), \quad LL = \min_{i=1..N}(Low_{t-i})$$
$$HC = \max_{i=1..N}(Close_{t-i}), \quad LC = \min_{i=1..N}(Close_{t-i})$$
$$Range = \max(HH - LC,\; HC - LL)$$

### 2. 上下突破轨道

基于当日开盘价 $Open_t$ 计算上下轨：

$$BuyLine = Open_t + K_1 \times Range$$
$$SellLine = Open_t - K_2 \times Range$$

常见默认参数：$N \in [2, 5]$，$K_1, K_2 \in [0.4, 0.7]$（对称基准常取 $K_1 = K_2 = 0.5$）。

### 3. 交易与平仓逻辑

- **多头入场 / 反手**：盘中价格上穿 $BuyLine$ 时，若空仓则做多，若持有空单则先平空再反手做多。
- **空头入场 / 反手**：盘中价格下破 $SellLine$ 时，若空仓则做空，若持有多单则先平多再反手做空。
- **日内尾盘清仓（可选变体）**：经典日内版在收盘前 $5$ 分钟强制平仓以规避隔夜跳空风险；若做跨日版则保留仓位直至反向突破。

### 4. 数据需求

- 日线 OHLC（计算前 $N$ 日 `Range`）与日内分钟级 K 线（如 1m / 5m 触发突破及精确评估盘中滑点）。

## 失效方式与反面证据

- **窄幅震荡日双向扫损**：当行情处于区间震荡且振幅收窄时，价格先上穿 $BuyLine$ 后回落跌破 $SellLine$，单日内连续触发两次反向止损与手续费损耗。
- **开盘大幅跳空吞噬空间**：若 $Open_t$ 本身相对昨日收盘大幅高开/低开，开盘瞬间市场已消化大部分单日波动空间，此时仍按对称 $Open_t \pm K \cdot Range$ 追高/追空，极易买在日内高点。
- **参数过拟合敏感性**：$N$、$K_1$、$K_2$ 仅三个参数却在分钟级回测中极易通过网格搜索“凑出”虚假高夏普，尤其在忽略开盘集合竞价滑点和跌停板成交失败时。
- **夜盘与连续交易时段定义失真**：在商品期货夜盘或 24/7 加密市场中，“当日开盘价 $Open_t$” 的切割点具有人为性，不同 UTC/北京时间切分会导致绩效大幅漂移。

## 关联卡片

[R-Breaker 日内突破反转](r-breaker.md) · [海龟交易法则：唐奇安通道突破与 ATR 风险单位](turtle-donchian-breakout.md) · [开盘区间突破 ORB](../equities/opening-range-breakout.md) · [伦敦开盘区间突破](../currencies/london-session-breakout.md)

> [!CAUTION]
> 仅供学习与研究参考，不构成投资建议。日内策略对交易手续费与盘口滑点高度敏感。
