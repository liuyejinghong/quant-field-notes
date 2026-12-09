---
id: ind-parabolic-sar-and-chandelier-exit
title: "抛物线转向 SAR、吊灯止损与动态追踪出场"
domain: 09-indicators-factors
subdomain: exits
kind: indicator
markets: [equities, futures, crypto-perp, fx]
tags: [parabolic-sar, chandelier-exit, trailing-stop, exit-indicator, atr, ratcheting]
evidence: practitioner
sources:
  - "Wilder, J. W. (1978), New Concepts in Technical Trading Systems (Parabolic SAR)"
  - "Le Beau, C. — Chandelier Exit ATR trailing stop methodology"
  - "Faith, C. (2007), Way of the Turtle — Exit dispersion & MAE/MFE trade-offs"
updated: 2026-12-10
summary: "对比加速抛物线追踪止损（Parabolic SAR）与基于最高/最低价锚定的吊灯止损（Chandelier Exit）；两者均用于趋势持仓的动态离场，但 SAR 的时间加速因子在慢牛中易过早洗出。"
---

# 抛物线转向 SAR、吊灯止损与动态追踪出场

> **核心判断**：入场决定不了长期盈利，出场才决定截断亏损与让利润奔跑的边界；**Chandelier Exit** 用波动率锚定给予趋势合理呼吸空间，而 **Parabolic SAR** 随时间强制收紧，更适合爆发后急停的短中线行情。

---

## 1. 数学定义与追踪机制

### A. 抛物线转向（Parabolic SAR）
多头持仓时，追踪止损位每根 K 线向价格方向加速逼近：

$$\text{SAR}_{t+1} = \text{SAR}_t + \text{AF}_t \cdot (\text{EP}_t - \text{SAR}_t)$$

- $\text{EP}_t$（Extreme Point）：本轮多头持仓以来的最高价（空头为最低价）；
- $\text{AF}_t$（Acceleration Factor）：初始值 `0.02`，每当 $\text{EP}_t$ 刷新一次递增 `0.02`，上限锁定在 `0.20`；
- 防穿刺约束：多头 $\text{SAR}_{t+1}$ 不得高于前两根 K 线的最低价 $\min(L_t, L_{t-1})$。

### B. 吊灯止损（Chandelier Exit）
由 Chuck Le Beau 提出，从过去 $n$ 根 K 线的极值向下/向上挂出固定倍数 ATR：

$$\text{Exit}_{\text{long}, t} = \max_{i \in [t-n+1, t]} H_i - k \cdot \text{ATR}_t(n), \quad \text{Exit}_{\text{short}, t} = \min_{i \in [t-n+1, t]} L_i + k \cdot \text{ATR}_t(n)$$

通常配合单向棘轮（多头止损位只升不降），经典参数 $n=22, k=3.0$。

```python
# Chandelier Exit 多头单向棘轮（防止 ATR 突然放大导致止损线下移）
raw_exit = high.rolling(22).max() - 3.0 * atr_22
chandelier_long[i] = max(chandelier_long[i - 1], raw_exit[i]) if in_long else raw_exit[i]
```

---

## 2. 实战用法与参数边界

- **入场与出场解耦**：不要因为 Parabolic SAR 翻空就机械反手做空；把 SAR 或 Chandelier Exit 仅作为**持仓保护性追踪出场模块**，入场仍由独立的趋势或突破信号控制，可大幅降低震荡期的双边损耗。
- **Chandelier Exit 的参数弹性**：`k = 3.0 × ATR(22)` 适合捕获数周级别的中长线趋势；若用于日内 1h 波动较大的加密品种，常调至 `k = 2.5–3.5`，避免单根插针触发不必要的全平。
- **分段追踪组合**：实盘中常采用“初始硬止损（`2.0 × ATR`）+ 浮盈超过 `1.5 × ATR` 后激活 Chandelier Exit”的两段式出场，既防止入场初期被噪声洗出，又能在趋势展开后锁住利润。

---

## 3. 失效方式与反面证据

- **Parabolic SAR 慢牛早退（Time Decay Trap）**：由于 $\text{AF}$ 每次创新高都会永久阶梯式增大至 `0.20`，在长期温和慢涨行情中，SAR 会加速贴近价格，只需一次完全正常的 `1%–2%` 小幅横盘或回调即被强制平仓。
- **Chandelier Exit 的波动率扩张回撤（ATR Expansion Giveback）**：当趋势末端突然爆发巨幅暴涨 K 线时，虽然 $\max H$ 创新高，但 $\text{ATR}$ 同步暴涨，导致 $k \cdot \text{ATR}$ 变大，止损线反而停止上移甚至短暂下移（若未加棘轮锁），回吐大量浮盈。
- **跳空穿价（Gap-Through）**：在股票隔夜财报或周末 CME 期货跳空时，开盘价直接越过盘中预设的 SAR/Chandelier 止损线，实际成交价远劣于指标理论触发价。

---

## 关联卡片

- [ATR 与五种 OHLC 波动率估计量](atr-and-volatility-estimators.md)
- [EMA/HMA/KAMA/VWMA/SuperTrend 等自适应均线](adaptive-moving-averages.md)
- [回测引擎拟真度陷阱](../03-backtesting-validation/backtest-engine-realism-pitfalls.md)
- [止损与仓位管理](../05-risk-portfolio/position-sizing.md)
