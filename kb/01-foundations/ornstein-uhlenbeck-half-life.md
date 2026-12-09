---
id: found-ornstein-uhlenbeck-half-life
title: "OU 均值回归过程与半衰期 Half-Life 估计"
domain: 01-foundations
subdomain: time-series
kind: concept
markets: [multi-asset]
tags: [ornstein-uhlenbeck, mean-reversion, half-life, stat-arb, time-series]
evidence: peer-reviewed
sources:
  - "SoYuCry/awesome-quant-interview (MIT)"
  - "stefan-jansen/machine-learning-for-trading (MIT)"
  - "Chan, E. P. (2013). *Algorithmic Trading: Winning Strategies and Their Rationale*."
updated: 2026-12-10
summary: "Ornstein-Uhlenbeck 过程是连续时间均值回归的标准模型，其离散化对应 AR(1)，半衰期直接决定了配对交易的持仓周期与止损时间窗口。"
---

# OU 均值回归过程与半衰期 Half-Life 估计

> **核心判断**：均值回归策略不能只靠「价差看起来会回来」的直觉；Ornstein-Uhlenbeck（OU）过程给出的回归速率 $\theta$ 与半衰期 $t_{1/2} = \ln 2 / \theta$ 提供了可量化的持有期、回望窗口与策略可行性门槛。

## 核心公式与直觉

### 1. 连续时间 OU 过程与稳态分布

设价差或对数价差序列 $X_t$ 服从 OU 随机微分方程：

$$\mathrm{d}X_t = \theta(\mu - X_t)\,\mathrm{d}t + \sigma\,\mathrm{d}W_t, \qquad \theta > 0$$

其中 $\mu$ 为长期均衡均值，$\theta$ 为回归速率（Mean-Reversion Speed），$\sigma$ 为瞬时扩散波动率。在任意时刻 $t$，其条件期望与稳态方差为：

$$\mathbb{E}[X_t \mid X_0] = \mu + (X_0 - \mu)e^{-\theta t}, \qquad \mathrm{Var}_{\infty}(X_t) = \frac{\sigma^2}{2\theta}$$

### 2. 半衰期（Half-Life）与 AR(1) 离散回归估计

将条件期望偏离 $(\mathbb{E}[X_t] - \mu)$ 衰减至初始偏离一半所需的时间定义为**半衰期**：

$$e^{-\theta\,t_{1/2}} = \frac{1}{2} \implies t_{1/2} = \frac{\ln 2}{\theta}$$

在离散时间步长 $\Delta t = 1$ 的实盘数据上，OU 过程精确等价于一阶自回归 AR(1)：

$$X_t - X_{t-1} = \alpha + \beta\,X_{t-1} + \varepsilon_t$$

其中 $\beta = e^{-\theta\Delta t} - 1 \approx -\theta\Delta t$（在 $\theta\Delta t$ 较小时）。因此实证半衰期的标准估计量为：

$$\hat{\theta} = -\ln(1 + \hat{\beta}) \approx -\hat{\beta}, \qquad \hat{t}_{1/2} = \frac{-\ln 2}{\ln(1 + \hat{\beta})} \approx \frac{-\ln 2}{\hat{\beta}}$$

若回归得到的 $\hat{\beta} \ge 0$，说明序列发散或随机游走，不存在均值回归。

## 实战应用

1. **筛选配对与设定参数窗口**：
   - 若估计出的半衰期只有几分钟但你在跑日线策略，信号会完全失效；若半衰期长达 180 天，资金周转率过低且基本面早已变化。
   - **经验法则**：滚动均值与滚动标准差（Z-Score）的回望窗口 $L$ 通常取 $1 \times t_{1/2}$ 到 $2 \times t_{1/2}$，最大时间止损可设为 $2\text{--}3 \times t_{1/2}$。
2. **交易成本可行性门槛**：
   - 单次往返回归的期望毛利润量级受限于稳态标准差 $\sigma_\infty = \sigma/\sqrt{2\theta}$；只有当入场阈值（如 $2\sigma_\infty$）显著覆盖双边手续费 + 滑点 + 冲击成本时，该 OU 价差才具备可交易性。
3. **最优入场/出场阈值（Optimal Stopping）**：
   - 在给定交易成本 $c$ 与折现率下，可通过求解 OU 过程的最优停时问题确定最大化期望单位时间收益的开平仓边界，而非机械使用 $\pm 2.0$ Z-Score。
4. **半衰期估算参考代码（OLS 离散化）**：
   ```python
   import numpy as np
   # spread: 1D numpy array of cointegrated spread
   lag = spread[:-1]
   delta = np.diff(spread)
   beta = np.polyfit(lag, delta, 1)[0]
   half_life = -np.log(2) / np.log(1 + beta) if -1 < beta < 0 else np.inf
   ```
   若实测 `half_life` 小于 1 个交易周期或大于回测总长度的 $1/5$，通常应直接剔除该配对。

## 失效方式与常见误区

- **样本内过拟合伪回归**：对任意两个非平稳价格做 OLS 残差再算半衰期，即使没有协整关系，有限样本偏差（Hurwicz / Kendall 偏差）也会让 $\hat{\beta}$ 看起来略小于 0，算出看似诱人的「40 天半衰期」。必须先通过 [协整检验](cointegration-engle-granger-johansen.md) 或 ADF 检验。
- **均衡均值 $\mu$ 发生结构性漂移**：当配对标的的基本面发生永久分化（如并购、退市、行业政策剧变）时，$\mu$ 已经改变，死守静态 OU 均值会导致逆势加仓爆仓。
- **忽略半衰期的估计方差**：$\hat{\beta}$ 在小样本下的标准误很大，若 $\hat{\beta} = -0.02 \pm 0.03$，算出的 $t_{1/2} \approx 34$ 天在统计上毫无意义。

## 关联卡片

- [协整检验：Engle-Granger 与 Johansen](cointegration-engle-granger-johansen.md) · [赫斯特指数与方差比检验](hurst-exponent-and-variance-ratio.md) · [随机微积分核心](stochastic-calculus-ito-gbm.md) · [时间序列基础](time-series.md)
