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
  - "Le Beau, C. — *The Chandelier Exit technique* (ATR trailing stop & profit-tightening bulletins)"
  - "Faith, C. (2007), Way of the Turtle — Exit dispersion & MAE/MFE trade-offs"
  - "Fonseca, X. (2026). *Point-in-Time Backtesting of Momentum-Trend Equity Strategies: A Formal Bias Taxonomy, ATR Trailing Stop Analysis, and Investor-Experience Metrics.* Mathematics 14(12):2182, DOI: 10.3390/math14122182 (2026-06-17)"
  - "Viaggi, S. (2026). *Volatility Scaled Trailing Stops: Evidence for a Structural Relationship Between Stop Distance and Market Noise.* SSRN 6432558 (2026-03-15, abstract-level verification)"
  - "Dolvin, S. D. & Foltice, B. (2023). *Exploring the Effectiveness of Trailing Stop-Loss Strategies for Individual Investors.* Journal of Beta Investment Strategies, DOI: 10.3905/jbis.2023.1.025 (2023-01-19, abstract-level verification)"
updated: 2026-12-25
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

## 4. 波动体制分桶锁利与大类资产追踪止损实证

面对趋势末端的 **ATR Expansion Giveback**（价格创新高但 ATR 飙升导致宽吊灯回吐巨额浮盈），文献与原典给出三条互补机制（而非一刀切放宽或收紧）：

1. **单向棘轮不变式（Ratcheting Lemma）**：Fonseca（2026, *Mathematics* 14(12):2182）形式化证明：只有显式施加单调递推 $S_t = \max(S_{t-1}, P_t - k\cdot\text{ATR}_t)$（多头），才能保证每笔交易最大亏损存在封闭上界 $P_{\text{entry}} - S_{\text{final}}$；**不加显式 `max` 棘轮锁的自适应波动率止损（基于时变条件方差估计）会在波动率突然扩张时反向放宽**，失去下行保护保证。
2. **随浮盈/体制分段收紧（Le Beau 原典）**：Le Beau 在原典《The Chandelier Exit technique》中明确建议**宽起手、分段收紧**——期货建仓初期给 `2.5–4 ATR` 呼吸空间；达到第一盈利目标后收紧至 `1.5 ATR`，第二目标后收紧至 `1.0 ATR`（极强盈利尾段甚至 `0.5 ATR`；注意下述噪声带约束常态追踪，不约束极端浮盈锁利尾段）。同时为防止短窗口 ATR 在短暂缩波期把止损拉得过近被误洗，可同时计算短/长双 ATR（如 `ATR(4)` 与 `ATR(20)`）并在常态建仓期取**较宽者**。
3. **跨越噪声地板的实证区间（跨资产证据）**：
   - **Viaggi（2026, SSRN 6432558，摘要级）**：在 **DAX、NASDAQ 与黄金（Gold）** 的日内与波段周期上采用**随机化入场**（初始对称 1:1 盈亏结构）以剥离入场质量、单独度量出场机制。合并回归估计有效市场噪声地板约为 **`0.38 ATR`**（95% bootstrap CI `[0.12, 0.53] ATR`）；追踪止损仅在距离跨过该噪声带后才稳定占优，**最强表现集中在 `0.8–1.0 ATR` 区间**。
   - **Dolvin & Foltice（2023, *JBIS*，摘要级）**：基于 2001–2021 年 4 只美国大盘 ETF 与 9 只行业 ETF，验证低/过窄止损阈值显著削弱超额收益；而 **`1.0–1.5` 倍历史波动率标准差** 的追踪止损阈值在扣除交易成本与系统风险后带来显著更高超额收益。

**机制综合（离散 2–3 档波动/浮盈分桶）**：常态趋势阶段应保持足够宽的呼吸空间（避开噪声带——点估计 `0.38 ATR`、CI 上沿 `0.53 ATR`——留出趋势展开容错），仅在**高浮盈累积或极端高波脉冲末端**切换到更紧的回撤锁利档位并配合单向棘轮锁，以牺牲小概率继续加速的右尾为代价换取避免大规模 ATR 扩张回吐。跨市场具体分桶阈值（如 2 档 vs 3 档）须针对各自标的噪声水平做样本外验证，严禁把常态档也无差别收紧。

| 出场架构 | 适用阶段 | 优势 | 主要死因 |
| :--- | :--- | :--- | :--- |
| **宽吊灯（`2.5–3.5 ATR` + 单向棘轮）** | 趋势中段 / 常态波动 | 抗插针洗出，完整吃下右尾 | 趋势末期爆发大阳线导致 ATR 扩张、大幅回吐 |
| **分段收紧锁利（`3 → 1.5 → 0.8–1.0 ATR`）** | 浮盈显著累积 / 极端高波脉冲末端 | 锁定脉冲末端利润，缩小左尾回吐 | 若过早切入紧档或误用于常态盘整，将截断主升浪并放大磨损 |
| **Parabolic SAR（加速因子递增）** | 爆发后快速反转的短中线行情 | 无需手动定档，随时间强制贴近 | 温和慢牛中时间衰减过早洗出 |

---

## 关联卡片

- [自适应保本、级联时间衰减出场与多模式单仓状态机协同](../05-risk-portfolio/adaptive-breakeven-time-decay-and-tagged-exits.md)

- [ATR 与五种 OHLC 波动率估计量](atr-and-volatility-estimators.md)
- [EMA/HMA/KAMA/VWMA/SuperTrend 等自适应均线](adaptive-moving-averages.md)
- [回测引擎拟真度陷阱](../03-backtesting-validation/backtest-engine-realism-pitfalls.md)
- [止损与仓位管理](../05-risk-portfolio/kelly-criterion.md)
