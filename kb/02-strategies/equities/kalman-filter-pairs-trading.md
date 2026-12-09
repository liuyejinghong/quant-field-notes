---
id: strat-kalman-filter-pairs-trading
title: "卡尔曼滤波动态对冲比率配对交易 vs 静态 OLS 协整"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities, multi-asset]
tags: [pairs-trading, kalman-filter, cointegration, stat-arb, dynamic-hedge]
evidence: peer-reviewed
sources:
  - "Pole, A. (2007). *Statistical Arbitrage: Algorithmic Trading Insights and Techniques.* Wiley."
  - "Chan, E. P. (2013). *Algorithmic Trading: Winning Strategies and Their Rationale.* Wiley."
  - "rolling-panda-san/notebooks (MIT License GitHub open-source reference)"
updated: 2026-12-10
summary: "将对冲比率 β_t 视为随时间随机游走的隐藏状态，通过卡尔曼滤波在线递推估计价差均值与方差，克服静态 OLS 协整漂移。"
---

# 卡尔曼滤波动态对冲比率配对交易 vs 静态 OLS 协整

> **核心判断**：静态 OLS 协整在样本外极易因基本面缓变而失效；卡尔曼滤波把对冲比率 $\beta_t$ 变成实时自适应的隐藏状态，不仅动态追踪结构漂移，还能直接输出价差的一步预测方差用于开平仓。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🔴 进阶 | 数日至数周 | 同行业美股/A股配对、双上市股份、商品跨品种、ETF 配对 |

## 核心机制与经济逻辑

经典 [配对交易](pairs-trading.md) 依赖滚动窗口内的静态普通最小二乘法（OLS）回归 $y_t = \alpha + \beta x_t + \epsilon_t$ 来锁定对冲比率 $\beta$。但在真实市场中，两家公司的相对杠杆、产品结构与市场份额持续缓变，静态 OLS 面临三大痛点：滚动窗口长度难定、历史异常值“退出窗口”引发 $\beta$ 阶跃跳变、以及协整关系缓慢漂移导致的持续浮亏。

卡尔曼滤波（Kalman Filter）将线性关系建立为状态空间模型（State-Space Model）：

- **状态转移方程（Hidden State）**：假设截距与对冲比率 $\theta_t = [\alpha_t, \beta_t]^T$ 服从随机游走：
  $$\theta_t = \theta_{t-1} + \omega_t, \quad \omega_t \sim \mathcal{N}(0, Q)$$
- **观测方程（Observation）**：每日资产价格 $y_t$ 由当期状态与观测噪声决定：
  $$y_t = F_t \theta_t + \nu_t = [1, x_t] \begin{bmatrix} \alpha_t \\ \beta_t \end{bmatrix} + \nu_t, \quad \nu_t \sim \mathcal{N}(0, R)$$

其中过程噪声协方差 $Q$ 控制对冲比率跟踪新变化的速度（$Q$ 越大，自适应越快），观测噪声方差 $R$ 度量价差本身的短期偏离波动。

## 精确规则与数据需求

### 1. 在线递推更新步骤

1. **先验预测**：$\hat{\theta}_{t|t-1} = \hat{\theta}_{t-1|t-1}$，先验协方差 $P_{t|t-1} = P_{t-1|t-1} + Q$。
2. **预测残差（即交易价差 Spread）与预测方差**：
   $$e_t = y_t - F_t \hat{\theta}_{t|t-1}, \quad S_t = F_t P_{t|t-1} F_t^T + R$$
3. **卡尔曼增益与后验更新**：
   $$K_t = P_{t|t-1} F_t^T S_t^{-1}, \quad \hat{\theta}_{t|t} = \hat{\theta}_{t|t-1} + K_t e_t, \quad P_{t|t} = (I - K_t F_t) P_{t|t-1}$$

### 2. 无量纲交易信号与动态调仓

直接利用卡尔曼滤波原生输出的一步预测误差 $e_t$ 与标准差 $\sqrt{S_t}$ 构造动态 z-score（无需额外计算固定窗口均值方差）：

$$z_t = \frac{e_t}{\sqrt{S_t}}$$

- **开仓**：$z_t > +z_{\text{entry}}$（如 $2.0$）时做空 $1$ 单位 $y$、做多 $\hat{\beta}_{t|t}$ 单位 $x$；$z_t < -z_{\text{entry}}$ 时反向开仓。
- **平仓**：$|z_t| < z_{\text{exit}}$（如 $0.5$ 或 $0$）时平仓；动态更新期间需按 $\hat{\beta}_{t|t}$ 变化阈值（加设缓冲带）微调对冲腿仓位。

### 3. 数据需求

- 经复权对齐的日线（或小时级）双腿收盘价；初期需预留预热期（Burn-in）或用 MLE/EM 算法在训练集估计超参数 $Q$ 与 $R$。

## 失效方式与反面证据

- **过度自适应（$Q$ 过大）吞噬价差利润**：若过程噪声 $Q$ 设置过大，卡尔曼滤波会将原本应回归的短期套利偏离（$e_t$）直接“吸收”进 $\beta_t$ 的漂移中，导致 $e_t$ 迅速归零——模型看似拟合完美，实则根本无法触发开仓，或刚开仓就因 $\beta_t$ 追随价格调整而认亏调仓。
- **协整彻底断裂时的慢刀割肉**：当配对标的遭遇并购重组、退市风险或行业永久性分化时，动态 $\beta_t$ 会不断适应新的发散价格，掩盖了“结构已永久破坏”的事实，若无最大偏离止损或半衰期检验（ADF/Hurst），仍会持续亏损。
- **频繁调整对冲比例的换手成本**：$\beta_t$ 每日微调会引入额外双边交易成本，尤其在融券费率高昂的做空腿上，高频再平衡极易侵蚀净收益。

## 关联卡片

[配对交易](pairs-trading.md) · [Copula 非线性统计套利](copula-pairs-trading.md) · [PCA 统计套利](pca-statistical-arbitrage.md) · [期现资金费率基差套利](../crypto/funding-rate-basis.md)

> [!CAUTION]
> 仅供学习与研究参考，不构成投资建议。超参数 $Q/R$ 必须严格在样本外滚动测试，严禁在全样本上用 MLE 拟合后回测。
