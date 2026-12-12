---
id: ind-rsi-connors-and-ibs
title: "经典 RSI、2 周期 Connors RSI 与日内位置指标 IBS"
domain: 09-indicators-factors
subdomain: oscillators
kind: indicator
markets: [equities, futures, crypto-perp, fx]
tags: [rsi, connors-rsi, ibs, mean-reversion, oscillator, overbought-oversold]
evidence: empirical
sources:
  - "Wilder, J. W. (1978), New Concepts in Technical Trading Systems (RSI)"
  - "Connors, L. & Alvarez, C. (2012), Short Term Trading Strategies That Work (RSI-2 & CRSI)"
  - "Pagonidis, A. / QuantifiedStrategies — Internal Bar Strength (IBS) empirical studies"
updated: 2026-12-10
summary: "对比 14 周期经典 RSI、超短周期 RSI(2)/Connors RSI 与无参数 IBS；短周期震荡指标在均值回归中显著优于长周期 RSI(14)，但必须配合大趋势过滤以防接飞刀。"
---

# 经典 RSI、2 周期 Connors RSI 与日内位置指标 IBS

> **核心判断**：14 周期 RSI 在现代市场直接做超买超卖反转几乎没有统计优势；真正经过大量实证检验的短线均值回归原语是 **RSI(2)**、**Connors RSI** 与零参数 **IBS（Internal Bar Strength）**，但前提是仅在上升趋势或大盘过滤内使用。

---

## 1. 公式体系对比

| 指标 | 核心公式 | 周期/参数 | 核心刻画对象 |
|---|---|---|---|
| **经典 RSI(14)** | $100 - \frac{100}{1 + \text{RMA}(U, 14)/\text{RMA}(D, 14)}$ | $n=14$（Wilder 平滑） | 中短期涨跌动能比，常用于背离与 `>50` 趋势状态划分 |
| **RSI(2)** | 同上，$n=2$ | $n=2$（极端灵敏） | 连续 2–3 日急跌后的超短线恐慌宣泄 |
| **Connors RSI (CRSI)** | $\frac{\text{RSI}(C, 3) + \text{RSI}(\text{Streak}, 2) + \text{PercentRank}(\text{ROC}_1, 100)}{3}$ | `(3, 2, 100)` | 融合幅度、连涨/连跌天数与百年分位 |
| **IBS** | $\text{IBS}_t = \frac{C_t - L_t}{H_t - L_t} \in [0, 1]$ | **无参数** | 当根 K 线收盘在日内振幅中的相对位置 |

```python
# Connors RSI-2 经典顺大势逆小势模板（美股指数/高流动性大盘股）
long_entry = (close > sma(close, 200)) & (rsi(close, 2) < 10)
long_exit  = (close > sma(close, 5)) | (rsi(close, 2) > 70)

# 零参数 IBS 计算（注意处理一字板 H == L 除零保护）
ibs = np.where(high > low, (close - low) / (high - low), 0.5)
```

---

## 2. 实战用法与参数边界

- **顺大势逆小势（Trend-Filtered Mean Reversion）**：Connors 经典实证规则要求仅当 `Close > SMA(200)` 时，在 `RSI(2) < 10`（或 `< 5`）买入，并在价格反弹至 `Close > SMA(5)` 或 `RSI(2) > 70` 时立即平仓。无 `SMA(200)` 过滤在熊市直接抄底会遭遇灾难性连续亏损。
- **IBS 隔夜/次日回归**：在标普 500 ETF（SPY）及多数指数期货日线上，当 `IBS < 0.2`（收盘贴近当日最低点）时收盘买入、次日收盘（或 `IBS > 0.8`）卖出，历史上呈现显著正期望，本质捕捉了日内尾盘抛压后的隔夜流动性溢价。
- **分批加仓控制与时间止损**：短线均值回归平均持仓仅 2–5 个交易日；若入场后超过 5–7 天仍未回到 `SMA(5)` 上方，往往意味着趋势已转空，需触发时间止损离场。

---

## 3. 失效方式与反面证据

- **熊市钝化与连续接飞刀**：在单边崩盘或项目暴雷行情中，`RSI(2)` 可连续多日维持在 `1.0` 以下，若不设硬止损或大趋势门控，逆势加仓策略会在一次危机中回吐数年利润。
- **加密货币 24/7 连续市中的 IBS 衰减**：IBS 依赖日内资金流在收盘前的拥挤甩卖与次日重新定价；在 24 小时连续交易的加密永续合约上，UTC 00:00 人为切分使 IBS 均值回归效应大幅弱于美股与股指期货。
- **RSI(14) 30/70 教条失效**：在强趋势中，RSI(14) 可长期停留于 70 以上（牛市钝化）或 30 以下（熊市钝化），机械在 70 做空胜率远低于随机。
- **单日插针扭曲分母**：当市场出现极端闪崩长下影线时，IBS 分母 $H_t - L_t$ 突然放大数倍，使得正常收盘位置看起来极高或极低，导致误触发反转信号。
- **交易成本侵蚀**：RSI(2) 与 IBS 属于高频短线轮动（持仓 1–3 天），在手续费高于 `5–10 bps` 或滑点较大的小盘股上，实盘净收益会大幅缩水。

### 参数选型速查
- **美股指数/ETF 短线回归**：`RSI(2) < 10`（或 `IBS < 0.2`）叠加 `Close > SMA(200)` 过滤；
- **CRSI 标准配置**：`RSI(3)` + `RSI(Streak, 2)` + `PercentRank(100)`，极值阈值 `< 15` / `> 85`。
- **出场纪律**：价格收复 `SMA(5)` 或持仓满 5–7 个交易日时间止损，绝不恋战。

---

## 关联卡片

- [MACD、PPO 与动量震荡指标 Awesome Oscillator](macd-and-awesome-oscillator.md)
- [短期反转](../02-strategies/equities/short-term-reversal.md)
- [隔夜效应与日内收益分解](../02-strategies/equities/overnight-vs-intraday.md)
- [指标计算的 6 大工程坑](technical-indicator-computation-pitfalls.md)
- [日本蜡烛图形态：跨市场同行评审实证、TA-Lib 源码陷阱与连续 OHLC 重构](japanese-candlestick-patterns-empirical-and-engineering.md)
