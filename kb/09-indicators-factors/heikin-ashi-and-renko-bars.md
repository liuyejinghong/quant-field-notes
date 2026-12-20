---
id: ind-heikin-ashi-and-renko-bars
title: "平均 K 线 Heikin-Ashi、砖形图 Renko 与回测成交价幻觉"
domain: 09-indicators-factors
subdomain: bars
kind: indicator
markets: [equities, futures, crypto-perp, fx]
tags: [heikin-ashi, renko, synthetic-bars, backtest-bias, execution-illusion]
evidence: empirical
sources:
  - "Valcu, D. (2004), Using Heikin-Ashi Technique, Technical Analysis of Stocks & Commodities"
  - "Nison, S. (1994), Beyond Candlesticks (Renko Charts)"
  - "López de Prado, M. (2018), Advances in Financial Machine Learning (Information-Driven Bars)"
updated: 2026-12-10
summary: "Heikin-Ashi 与 Renko 通过平滑或等幅离散重采样过滤噪声，但在合成 Bar 上直接按合成开盘/收盘价撮合回测会产生严重脱离真实盘口的虚假高夏普幻觉。"
---

# 平均 K 线 Heikin-Ashi、砖形图 Renko 与回测成交价幻觉

> **核心判断**：Heikin-Ashi 的开盘价和收盘价根本不是市场真实成交价；用合成 Bar 产生信号可以，但**回测撮合与实盘下单必须严格映射回原始真实 K 线或逐笔价格**，否则回测曲线全是幻觉。

---

## 1. 数学构造与信息重采样

### A. 平均 K 线（Heikin-Ashi, HA）
基于真实 OHLC 递归构造平滑蜡烛：

$$\text{HA\_Close}_t = \frac{O_t + H_t + L_t + C_t}{4}, \quad \text{HA\_Open}_t = \frac{\text{HA\_Open}_{t-1} + \text{HA\_Close}_{t-1}}{2}$$

$$\text{HA\_High}_t = \max(H_t, \text{HA\_Open}_t, \text{HA\_Close}_t), \quad \text{HA\_Low}_t = \min(L_t, \text{HA\_Open}_t, \text{HA\_Close}_t)$$

### B. 砖形图（Renko Bars）
剔除时间轴，仅当真实价格相对上一块砖的收盘价变动达到固定阈值 $\Delta B$（固定点数或 ATR 自适应砖高）时才生成新砖块；逆向反转通常需移动 $2\Delta B$ 才画出反向新砖。

```python
# 严禁按 HA_Open / HA_Close 撮合！正确回测信号与真实成交价分离写法：
ha_bull_flip = (ha_close > ha_open) & (ha_close.shift(1) <= ha_open.shift(1))
# 在下一根真实 K 线开盘价成交，而不是在 ha_open[t] 或 ha_close[t] 成交
fill_price = real_open.shift(-1)  # 仅在回测账本中对齐下一期真实开盘价
```

---

## 2. 实战用法与正确回测架构

- **信号与执行分离（Signal-Execution Separation）**：允许在 `HA_Close > HA_Open` 或 Renko 连续出阳砖时生成“看多信号状态”，但回测引擎**严禁**使用 `HA_Open` / `HA_Close` 或理论砖块边界价作为成交价；必须记录信号触发时刻对应的真实市场时间戳，在下一根真实 K 线的真实 `Open`（加滑点）或真实买一/卖一价成交。
- **信息驱动采样替代方案**：若目标是消除时间 K 线在低活跃期噪声过大的问题，更严谨的量化替代方案是成交量 Bar（Volume Bars）或美元成交额 Bar（Dollar Bars），因为它们的每根 K 线收盘价仍然是真实最后一笔成交价。
- **ATR 自适应砖高边界**：固定点数 Renko 在价格翻倍或腰斩后砖块频率剧变；若用 ATR 砖高，需在生成砖块前锁定该周期初始 ATR，避免滚动重算历史砖块。

---

## 3. 失效方式与反面证据（核心警告）

1. **Heikin-Ashi 成交价幻觉（Ghost Fill Bias）**：在下跌转上涨的反转第一根阳线，`HA_Open` 是前一根大阴线中点，往往**远低于真实市场的 `Open` 甚至 `Low`**。若回测按 `HA_Open` 或 `HA_Close` 撮合，相当于系统性“以不存在的折价买入、以不存在的溢价卖出”，在零边缘策略上也能跑出 3.0+ 的虚假夏普。
2. **Renko 基于收盘价 vs 高低价的隐藏前视**：
   - 若用日线/小时线真实 `Close` 构造 Renko，单根 K 线内剧烈先涨后跌的波动会被完全抹掉，回撤被严重低估；
   - 若用 `High/Low` 构造 Renko 且当根 K 线同时触发多块新砖，事后回测无法还原砖块生成顺序，极易引入盘中前视偏差。
3. **滞后掩盖真实风险**：HA 连续阳线期间，真实价格可能已经从高点回撤了 5%–8%，但因平均公式惯性，HA 蜡烛依然显示为实体饱满的绿色阳线，麻痹人工与程序止损。
4. **手续费与滑点低估**：Renko 抹去了砖内震荡的真实成交次数与时间跨度，若在其上叠加高频反转规则，实盘往往面临远高于砖块数量的滑点与资金费率磨损。

### 合成 Bar 审计底线
- 任何使用 HA/Renko 的策略必须跑一次“撮合价对比审计”：检查回测成交价是否严格落在对应真实 K 线的 `[real_low, real_high]` 区间内；
- 凡出现成交价低于真实 `Low` 或高于真实 `High` 的记录，立即判定为幻觉回测。
- P&F/Kagi/TLB/Range Bars/Equivolume 共享真实时间戳与真实成交回映射红线，算法见[非时间价格图表族：P&F、Kagi、三线反转、Range Bars 与 Equivolume](point-and-figure-kagi-tlb-and-range-bars.md)。

---

## 关联卡片

- [指标计算的 6 大工程坑](technical-indicator-computation-pitfalls.md)
- [回测引擎拟真度陷阱](../03-backtesting-validation/backtest-engine-realism-pitfalls.md)
- [回测十二大陷阱](../03-backtesting-validation/twelve-backtest-pitfalls.md)
- [EMA/HMA/KAMA/VWMA/SuperTrend 等自适应均线](adaptive-moving-averages.md)
- [日本蜡烛图形态：跨市场同行评审实证、TA-Lib 源码陷阱与连续 OHLC 重构](japanese-candlestick-patterns-empirical-and-engineering.md)
- [非时间价格图表族：P&F、Kagi、三线反转、Range Bars 与 Equivolume](point-and-figure-kagi-tlb-and-range-bars.md)
