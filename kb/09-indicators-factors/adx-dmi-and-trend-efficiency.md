---
id: ind-adx-dmi-and-trend-efficiency
title: "ADX/DMI、考夫曼效率比 ER 与趋势强度度量"
domain: 09-indicators-factors
subdomain: trend
kind: indicator
markets: [equities, futures, crypto-perp, fx]
tags: [adx, dmi, efficiency-ratio, trend-strength, regime-filter, choppiness]
evidence: practitioner
sources:
  - "Wilder, J. W. (1978), New Concepts in Technical Trading Systems (DMI/ADX)"
  - "Kaufman, P. J. (1995), Smarter Trading (Efficiency Ratio)"
  - "wukan1986/ta_cn (MIT) — ADX/DMI 工程对齐实现"
updated: 2026-12-10
summary: "ADX 与效率比 ER 剥离方向本身、专门度量趋势“纯度”与信噪比；核心价值在于作为行情状态门控（Regime Filter）切换趋势与震荡子策略，而非直接开仓。"
---

# ADX/DMI、考夫曼效率比 ER 与趋势强度度量

> **核心判断**：ADX 不管价格涨还是跌，它只回答“现在是不是单边趋势”；把 ADX 当作方向信号会亏损，把它当作“趋势开关 / 震荡开关”才是正确打开方式。

---

## 1. 核心公式与物理含义

### A. Wilder DMI / ADX（标准 $n=14$）
1. 方向移动量：$+DM_t = \max(H_t - H_{t-1}, 0)$（仅当大于 $L_{t-1}-L_t$ 时保留，否则为 0）；$-DM_t$ 对称定义。
2. 方向指标：$+DI = 100 \times \frac{\text{RMA}(+DM, n)}{\text{RMA}(TR, n)}$，$-DI = 100 \times \frac{\text{RMA}(-DM, n)}{\text{RMA}(TR, n)}$。
3. 动向指数与平均动向指数：

$$\text{DX}_t = 100 \times \frac{|+DI_t - -DI_t|}{+DI_t + -DI_t}, \quad \text{ADX}_t = \text{RMA}(\text{DX}, n)$$

### B. 考夫曼效率比（Efficiency Ratio, ER）
衡量净位移与总路径长度的比值（即几何直线性 / 信噪比）：

$$\text{ER}_t(n) = \frac{|C_t - C_{t-n}|}{\sum_{i=t-n+1}^{t} |C_i - C_{i-1}|} \in [0, 1]$$

当价格直线单边运行时 $\text{ER} \to 1$；原地剧烈拉锯时 $\text{ER} \to 0$。

```python
# 考夫曼效率比 ER（无递归平滑包袱，适合快速状态切换）
net_change = (close - close.shift(n)).abs()
path_sum = close.diff().abs().rolling(n).sum()
er = net_change / (path_sum + 1e-12)
```

---

## 2. 实战用法与参数边界

- **策略状态路由（Regime Gating）**：
  - `ADX < 20`（或 `ER < 0.25`）：市场处于无趋势高噪声区间，禁用突破/均线跟踪模块，或切换至均值回归模块；
  - `ADX > 25` 且持续上升（`+DI > -DI` 为多头趋势，`-DI > +DI` 为空头趋势）：允许趋势跟踪加仓。
- **ER 对突发插针更稳健**：由于 `ADX` 经历两次 Wilder RMA 平滑，趋势启动往往滞后 5–10 根 K 线；`ER(10)` 无平滑记忆包袱，对突发趋势切换的反应更快。
- **动态窗口匹配**：在 1h 加密市场中，常用 `ADX(14)` 配合 `ER(10–20)`；若仅用 `ER` 做趋势强度排序（横截面选出趋势最“干净”的前 20% 标的），可有效避开宽幅锯齿震荡品种。

---

## 3. 失效方式与反面证据

- **ADX 滞后与高位反转陷阱**：当 `ADX` 飙升至 `50–60+` 后开始拐头向下，往往代表趋势已经走完大半、进入耗竭或宽幅震荡期；此时才看到“高 ADX”追进趋势策略，极易买在波段终点。
- **V 型反转假拐头**：在急涨后直接 V 型暴跌时，`+DI` 尚未完全回落而 `-DI` 迅速飙升，`DX` 会先跌后涨，导致 `ADX` 短暂下穿阈值发出“无趋势”误判。
- **不同库 ADX 初始化差异**：TA-Lib 的 `ADX` 需要 `2*n - 1` 根 K 线作为不稳定期（Unstable Period），前几十根样本若直接用于回测信号会与实盘在线流式计算不一致。

---

## 关联卡片

- [EMA/HMA/KAMA/VWMA/SuperTrend 等自适应均线](adaptive-moving-averages.md)
- [布林带带宽、肯特纳通道与波动率挤压 Squeeze](bollinger-and-keltner-squeeze.md)
- [指标计算的 6 大工程坑](technical-indicator-computation-pitfalls.md)
- [时间序列动量](../02-strategies/multi-asset/time-series-momentum.md)
