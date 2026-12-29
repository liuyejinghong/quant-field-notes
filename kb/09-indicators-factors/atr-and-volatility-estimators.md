---
id: ind-atr-and-volatility-estimators
title: "ATR 与五种 OHLC 波动率估计量"
domain: 09-indicators-factors
subdomain: volatility
kind: indicator
markets: [equities, futures, crypto-perp, fx]
tags: [atr, volatility, parkinson, garman-klass, rogers-satchell, yang-zhang]
evidence: peer-reviewed
sources:
  - "Wilder, J. W. (1978), New Concepts in Technical Trading Systems (ATR)"
  - "Yang, D. & Zhang, Q. (2000), Drift-Independent Volatility Estimation Based on High, Low, Open, and Close Prices, Journal of Business"
  - "Garman, M. B. & Klass, M. J. (1980), On the Estimation of Security Price Volatilities from Historical Data"
updated: 2026-12-10
summary: "对比 Wilder ATR 与五种 OHLC 波动率估计量的统计效率、跳空敏感度及漂移无偏性，指导仓位波动率目标、止损距离与期权定价中的波动率度量选型。"
---

# ATR 与五种 OHLC 波动率估计量

> **核心判断**：仅用收盘价算波动率会丢掉全部盘中振幅信息；在存在隔夜跳空与趋势漂移的市场（如股票、商品期货），**Yang-Zhang 估计量**是无偏且方差最小的最优选择，而 **ATR** 更适合直接映射到价格空间的止损与通道宽度。

---

## 1. Wilder ATR 与五种 OHLC 波动率估计量对比

真实波幅（True Range, TR）通过纳入前收盘价 $C_{t-1}$ 捕捉跳空缺口：

$$\text{TR}_t = \max\left(H_t - L_t,\ |H_t - C_{t-1}|,\ |L_t - C_{t-1}|\right), \quad \text{ATR}_t = \text{RMA}(\text{TR}, n)$$

其中 Wilder 平滑（RMA）等价于 $\alpha = 1/n$ 的 EMA（比标准 $\alpha = 2/(n+1)$ 更慢）。而在统计波动率 $\hat{\sigma}$ 估计中，设 $o_t = \ln(O_t/C_{t-1})$、$u_t = \ln(H_t/O_t)$、$d_t = \ln(L_t/O_t)$、$c_t = \ln(C_t/O_t)$：

| 估计量 | 相对效率（vs C2C） | 处理隔夜跳空 | 漂移无偏（有趋势） | 核心适用场景 |
|---|---|---|---|---|
| **Close-to-Close (C2C)** | 1.0x（基准） | 是 | 否（受均值影响） | 极简对齐、日频收益标准差 |
| **Parkinson (1980)** | ~5.2x | 否 | 否 | 24/7 连续无跳空盘中振幅粗估 |
| **Garman-Klass (1980)** | ~7.4x | 否 | 否 | 24/7 加密永续合约高频/日内区间估计 |
| **Rogers-Satchell (1991)** | ~6.0x | 否 | **是** | 单边趋势强、带明显漂移的连续资产 |
| **Yang-Zhang (2000)** | ~8.0x–14x | **是** | **是** | **股票、股指期货、有休市跳空的日线** |

Yang-Zhang 公式将隔夜跳空方差 $\sigma_o^2$、开盘到收盘方差 $\sigma_c^2$ 与 Rogers-Satchell 盘中方差 $\sigma_{RS}^2$ 线性组合：

$$\hat{\sigma}_{YZ}^2 = \sigma_o^2 + k\sigma_c^2 + (1-k)\sigma_{RS}^2, \quad k = \frac{0.34}{1.34 + \frac{n+1}{n-1}}$$

```python
# Garman-Klass 与 Rogers-Satchell 单期方差核心项（年化需乘以交易周期数）
u = np.log(high / open_px)
d = np.log(low / open_px)
c = np.log(close / open_px)
gk_var = 0.5 * (u - d) ** 2 - (2 * np.log(2) - 1) * (c ** 2)
rs_var = u * (u - c) + d * (d - c)
```

---

## 2. 实战用法与参数边界

- **ATR 止损与仓位缩放**：ATR 输出为**价格绝对点位**，跨资产比较或跨时间跨度归一化时必须使用 `NATR = ATR / Close`（百分比化）；单次止损通常设在 `1.5–3.0 × ATR(14)`，低于 `1.0 × ATR` 极易被正常日内噪声扫出。
- **高频采样与 24/7 加密市场**：加密永续无真实闭市跳空（$O_t \approx C_{t-1}$），Garman-Klass 与 Rogers-Satchell 即可达到极高效率；但若流动性差导致插针（Wick），`H - L` 会被单笔异常成交拉爆，建议用对数收益 Winsorize 或降频采样验证。
- **波动率目标权重平滑**：用 OHLC 估计量替代 Close-to-Close 计算已实现波动率（RV），可在相同 20 日窗口下显著降低仓位目标权重的日间换手抖动。

---

## 3. 失效方式与反面证据

- **低流动性/离散 Tick 下偏估计**：Parkinson 与 Garman-Klass 假设价格连续布朗运动，但在交易清淡或最小变动价位（Tick Size）占比较大时，观测到的 $[L_t, H_t]$ 窄于理论连续极值，导致系统性**低估**真实波动率。
- **TA-Lib ATR 预热期陷阱**：ATR 采用递归 Wilder 平滑，前 `n` 根初始化方法不同（简单均值 vs 首日 TR）会导致前 `3n–5n` 根 K 线数值有明显差异。
- **波动率聚类下的滞后**：急跌启动初期，14 期或 20 期等权/RMA 波动率反应偏慢，直接用其放大杠杆会在危机爆发第 1–2 天承担超额尾部风险。

---

## 关联卡片

- [布林带带宽、肯特纳通道与波动率挤压 Squeeze](bollinger-and-keltner-squeeze.md)
- [抛物线转向 SAR、吊灯止损与动态追踪出场](parabolic-sar-and-chandelier-exit.md)
- [指标计算的 6 大工程坑](technical-indicator-computation-pitfalls.md)
- [波动率目标仓位管理](../02-strategies/multi-asset/volatility-targeting.md)
- [动态对冲的影子希腊字母与 RV 估计器](../02-strategies/options-volatility/dynamic-hedging-shadow-greeks-and-rv-estimators.md)
- [加密反向杠杆正反实证、Carver 混合波动率口径与 Kase DevStop](crypto-inverse-leverage-mixed-vol-and-kase-devstop.md)
