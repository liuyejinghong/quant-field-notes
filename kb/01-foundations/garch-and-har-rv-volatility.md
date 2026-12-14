---
id: found-garch-and-har-rv-volatility
title: "GARCH 族模型、EWMA 与 HAR-RV 已实现波动率预测"
domain: 01-foundations
subdomain: volatility
kind: concept
markets: [multi-asset]
tags: [garch, ewma, har-rv, realized-volatility, volatility-forecasting]
evidence: peer-reviewed
sources:
  - "stefan-jansen/machine-learning-for-trading (MIT)"
  - "Bollerslev, T. (1986). Generalized Autoregressive Conditional Heteroskedasticity."
  - "Corsi, F. (2009). A Simple Approximate Long-Memory Model of Realized Volatility. Journal of Financial Econometrics."
updated: 2026-12-10
summary: "低频收益率序列用 GARCH/EWMA 捕捉波动率聚集与杠杆效应，而拥有高频数据时 HAR-RV 通过日/周/月三尺度回归即可在样本外稳定击败复杂 GARCH。"
---

# GARCH 族模型、EWMA 与 HAR-RV 已实现波动率预测

> **核心判断**：金融收益率的二阶矩（波动率）比一阶矩（方向）具有高得多的可预测性；在只有日线数据时选 GARCH/GJR-GARCH，而在拥有日内高频数据时，结构极简的 HAR-RV 通常是样本外预测的强基准。

## 核心公式与直觉

### 1. EWMA（RiskMetrics）与 GARCH(1,1)

- **EWMA**：$\sigma_t^2 = \lambda \sigma_{t-1}^2 + (1-\lambda) r_{t-1}^2$（日线经典取 $\lambda = 0.94$）。结构最简但**没有均值回归项**，预测永远是一条水平线。
- **GARCH(1,1)**（Bollerslev, 1986）：
  $$\sigma_t^2 = \omega + \alpha\,\varepsilon_{t-1}^2 + \beta\,\sigma_{t-1}^2, \qquad \omega > 0,\;\alpha, \beta \ge 0,\;\alpha + \beta < 1$$
  其无条件长期方差为 $\bar{\sigma}^2 = \frac{\omega}{1 - \alpha - \beta}$，持续性由 $\alpha + \beta$ 度量（通常在 0.95–0.99 之间），使远期波动率预测向 $\bar{\sigma}^2$ 均值回归。
- **GJR-GARCH（非对称杠杆效应）**：针对股市「暴跌推升波动率远甚于暴涨」的特征，增加负收益指示项 $\mathbb{I}(\varepsilon_{t-1} < 0)$：
  $$\sigma_t^2 = \omega + \left(\alpha + \gamma\,\mathbb{I}(\varepsilon_{t-1} < 0)\right)\varepsilon_{t-1}^2 + \beta\,\sigma_{t-1}^2$$

### 2. HAR-RV（异质自回归已实现波动率，Corsi 2009）

当拥有高频（如 5 分钟）收益率时，先计算每日已实现波动率 $RV_t^{(d)} = \sqrt{\sum_j r_{t,j}^2}$，再构造日（1 日）、周（5 日均值）、月（22 日均值）三尺度特征做普通线性回归（通常取对数 $\ln RV$ 保证预测非负且接近正态）：

$$RV_{t+1}^{(d)} = c + \beta_d\,RV_t^{(d)} + \beta_w\,RV_t^{(w)} + \beta_m\,RV_t^{(m)} + \eta_{t+1}$$

**经济直觉**：市场由高频做市商（日度）、波段交易员（周度）与配置型机构（月度）三类异质参与者组成，三个时间尺度的叠加自然近似长记忆特征，且无需复杂非线性优化。

## 实战应用

1. **波动率目标仓位与动态止损**：
   - 使用 HAR-RV 或 GJR-GARCH 的一步前瞻预测 $\hat{\sigma}_{t+1}$ 替代简单等权滚动标准差（SMA Vol），在波动率脉冲爆发初期更快缩减杠杆，并在恐慌消退后平滑恢复。
2. **期权隐含波动率对比（VRP 筛选）**：
   - 用 HAR-RV 预测未来 5–22 天的已实现波动率 $\widehat{RV}_{t,t+h}$，与当前期权隐含波动率 $\text{IV}_t$ 比较，识别真正的波动率定价错配（见 [Gamma Scalping](../02-strategies/options-volatility/gamma-scalping.md)）。
3. **非对称分布残差**：
   - GARCH 参数拟合时建议使用 Student-t 分布或偏 t 分布（Skew-t）替代高斯似然函数，防止极端单日暴跌过度扭曲 $\alpha$ 参数。
4. **模型选型与数据需求速查**：

| 模型 | 所需数据频率 | 捕捉均值回归 | 捕捉非对称杠杆 | 样本外精度（日/周预测） |
|---|---|---|---|---|
| **EWMA** | 日线收益率 | 否 | 否 | 基准线（无参数拟合） |
| **GARCH(1,1)** | 日线收益率 | 是 | 否 | 优于 EWMA（长期预测收敛） |
| **GJR-GARCH / EGARCH** | 日线收益率 | 是 | 是 | 股指与风险资产显著更优 |
| **HAR-RV** | 日内高频（如 5m） | 是（隐式多尺度） | 可扩展负半方差项 | **通常显著击败所有日线 GARCH** |

在实盘中，还可在 HAR-RV 中加入负收益半方差（$RV_t^-$）与跳跃变差项（$J_t$），进一步分离连续扩散波动与突发跳空。

## 失效方式与常见误区

- **高估 GARCH 对突发外生冲击的预判力**：GARCH 本质是「事后响应式」模型——只有在昨天已经发生大跌之后，$\sigma_t^2$ 才会跳升，无法提前预知第一次黑天鹅。
- **加密资产直接使用 GJR-GARCH 负杠杆假设**：股票指数通常呈现显著的负收益推升波动率（$\gamma > 0$），但加密资产在牛市 FOMO 暴涨期同样伴随剧烈波动率扩张，需分别检验参数符号。
- **高频 RV 忽视微结构噪音**：用 1 秒或 Tick 级直接求和 $\sum r^2$ 会严重混入买卖价差弹跳（Bid-Ask Bounce）导致虚高，标准实务通常取 5 分钟采样或使用双幂变差（Bipower Variation）分离连续波动与跳跃。
- **全样本拟合 GARCH 参数造成前视偏差**：实盘中 $\omega, \alpha, \beta$ 必须在滚动或扩展训练窗口内拟合；用全历史估计出的 $\bar{\sigma}^2$ 做回测，等于提前偷看了未来几年的波动中枢。

## 关联卡片

- [Gamma Scalping](../02-strategies/options-volatility/gamma-scalping.md)
- [波动率风险溢价](../02-strategies/options-volatility/volatility-risk-premium.md)
- [极值理论与 Copula](extreme-value-theory-and-copulas.md)
- [时间序列基础](time-series.md)
- [CBOE 无模型 VIX 计算](../02-strategies/options-volatility/vix-model-free-calculation.md)
- [时间序列基础模型（TSFM）在量化中的实证边界：Chronos、TimesFM 源码机制与收益/波动率分化](../06-research-systems/time-series-foundation-models-chronos-timesfm-in-quant.md)
