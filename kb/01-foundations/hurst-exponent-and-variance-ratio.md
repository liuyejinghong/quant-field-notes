---
id: found-hurst-exponent-and-variance-ratio
title: "赫斯特指数、方差比检验与趋势/均值回归体制判别"
domain: 01-foundations
subdomain: time-series
kind: concept
markets: [multi-asset]
tags: [hurst-exponent, variance-ratio, regime-detection, mean-reversion, trend]
evidence: peer-reviewed
sources:
  - "SoYuCry/awesome-quant-interview (MIT)"
  - "Lo, A. W. & MacKinlay, A. C. (1988). Stock Market Prices Do Not Follow Random Walks. Review of Financial Studies."
  - "Chan, E. P. (2013). *Algorithmic Trading*."
updated: 2026-12-11
summary: "赫斯特指数 H 与 Lo-MacKinlay 方差比检验通过刻画多尺度方差随时间跨度的标度律，量化区分随机游走、持续性趋势与均值回归体制。"
---

# 赫斯特指数、方差比检验与趋势/均值回归体制判别

> **核心判断**：纯随机游走的方差随时间跨度 $\tau$ 线性增长（$\mathrm{Var}(\Delta_\tau X) \propto \tau^1$）；偏离这一标度律的程度由赫斯特指数 $H$ 与方差比 $VR(q)$ 度量，是从数据本身判别当前适合趋势跟踪还是均值回归的轻量级工具。

## 核心公式与直觉

### 1. 广义赫斯特指数（Generalized Hurst Exponent）

对于对数价格序列 $x_t = \ln S_t$，考察不同时间滞后 $\tau$ 下的二阶矩（或 $q$ 阶矩）标度关系：

$$\mathbb{E}\left[|x_{t+\tau} - x_t|^2\right] \propto \tau^{2H} \iff \mathrm{Var}(x_{t+\tau} - x_t) \propto \tau^{2H}$$

对 $\ln \mathrm{Var}(x_{t+\tau} - x_t)$ 与 $\ln \tau$ 做线性回归，斜率的一半即为 $\hat{H}$：

| $H$ 值区间 | 动力学特征 | 序列行为 | 适配策略方向 |
|---|---|---|---|
| **$H < 0.5$** | 反持续性（Anti-persistent） | 涨后倾向跌、方差增长慢于 $\tau$ | **均值回归 / 做市震荡** |
| **$H = 0.5$** | 几何布朗运动 / 随机游走 | 增量不相关，方差严格线性增长 | **无方向 Alpha（不可预测）** |
| **$H > 0.5$** | 持续性（Persistent） | 涨后倾向继续涨、方差加速扩散 | **趋势跟踪 / 动量突破** |

### 2. Lo-MacKinlay 方差比检验（Variance Ratio Test）

为了给出严谨的统计显著性检验（而非仅看点估计 $H$），定义 $q$ 期收益率与 1 期收益率的方差比：

$$\text{VR}(q) = \frac{\mathrm{Var}(x_t - x_{t-q})}{q \cdot \mathrm{Var}(x_t - x_{t-1})} = 1 + 2\sum_{k=1}^{q-1}\left(1 - \frac{k}{q}\right)\rho_k$$

其中 $\rho_k$ 为 $k$ 阶自相关系数：
- 随机游走原假设下 $\text{VR}(q) = 1$；
- $\text{VR}(q) < 1$ 表示存在负自相关（均值回归）；$\text{VR}(q) > 1$ 表示存在正自相关（趋势动量）。
- Lo & MacKinlay 推导了**异方差稳健（Heteroskedasticity-robust）** 统计量 $Z^*(q) \sim \mathcal{N}(0, 1)$，专门防止波动率聚集导致的伪显著。

## 实战应用

1. **策略体制过滤（Regime Filter）**：
   - 在趋势跟踪或网格/均值回归策略上线前，先对目标品种与周期计算滚动 $H$ 与 $Z^*(q)$，避免在 $H \approx 0.5$ 的纯噪音品种或明显处于 $H > 0.6$ 的单边趋势品种上硬跑均值回归。
2. **多时间尺度诊断**：
   - 同一资产在不同尺度 $\tau$ 上可能呈现截然不同的 $H$：例如 5 分钟尺度因买卖盘口反弹呈 $H < 0.5$，而日线/周线尺度因资金动量呈 $H > 0.5$。研究时应直接检查策略持仓周期附近的 $\tau$ 区间。
3. **优先使用方差比检验或 DFA**：
   - 传统的 R/S（重标度极差法）在金融短样本下存在严重向上偏差（容易把纯随机游走算成 $H \approx 0.55\text{--}0.60$）；实务中应优先用上述基于方差标度的方法或去趋势波动分析（DFA），并配合方差比 $Z^*(q)$ 判断显著性。
4. **广义赫斯特指数参考计算**：
   ```python
   import numpy as np
   lags = range(2, 20)
   tau = [np.sqrt(np.std(np.subtract(log_p[lag:], log_p[:-lag]))) for lag in lags]
   hurst = np.polyfit(np.log(lags), np.log(tau), 1)[0] * 2.0
   ```
   若 `hurst` 显著低于 $0.45$ 且 $Z^*(q) < -1.96$，均值回归特征具统计显著性；若显著高于 $0.55$ 且 $Z^*(q) > 1.96$，则适合动量跟踪。

## 失效方式与常见误区

- **经典 R/S 算法的小样本高估偏差**：在样本量 $N < 500$ 时，经典 R/S 估计的 $H$ 普遍偏高且方差极大，据此构建趋势开关极易产生大量假信号。
- **忽略异方差对方差比检验的干扰**：若使用同方差假设下的 $Z(q)$ 而不是异方差稳健的 $Z^*(q)$，GARCH 波动率聚集会伪造出 $\text{VR}(q) \ne 1$ 的假象。
- **把滚动 $H$ 当成实时高频预测器**：估计稳定 $H$ 需要较长的样本窗口（通常数百个样本点），导致体制切换时存在显著滞后；它更适合作为中低频体制过滤器或品种筛选器，而非精确择时信号。

## 关联卡片

- [趋势跟踪的凸性引擎：方差差恒等式与信号饱和](../02-strategies/multi-asset/trend-following-convexity-variance-and-signal-saturation.md) · [OU 均值回归与半衰期](ornstein-uhlenbeck-half-life.md) · [协整检验：Engle-Granger 与 Johansen](cointegration-engle-granger-johansen.md) · [时间序列基础](time-series.md)
