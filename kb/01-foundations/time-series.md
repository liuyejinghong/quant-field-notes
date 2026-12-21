---
id: found-time-series
title: "交易者的时间序列"
domain: 01-foundations
subdomain: time-series
kind: concept
markets: [multi-asset]
tags: [foundations, math, time-series, stationarity, autocorrelation, volatility-clustering]
evidence: peer-reviewed
sources:
  - "Tsay, R. S. (2010). Analysis of Financial Time Series (3rd ed.). Wiley."
  - "Cont, R. (2001). Empirical properties of asset returns: stylized facts and statistical issues. Quantitative Finance."
  - "López de Prado, M. (2018). Advances in Financial Machine Learning. Wiley."
updated: 2026-12-11
summary: "金融时间序列的核心事实是价格非平稳、一阶收益近随机游走而二阶波动高度聚集；建模必须在平稳性与记忆保留间权衡，并对自相关尺度、半衰期与体制漂移做显式检验。"
---

# 交易者的时间序列

> **核心判断**：金融价格本身高度非平稳，但暴力一阶差分会抹去全部长期均衡记忆；量化时间序列建模的本质，是在识别收益的微弱自相关结构、捕捉强聚集的波动率二阶矩以及防范结构性断点之间建立严谨边界。

## 核心数学定义与实证特征

### 1. 简单收益与对数收益的适用边界

设复权价格序列为 $P_t$，则简单收益率 $R_t$ 与对数收益率 $r_t$ 定义为：

$$R_t = \frac{P_t - P_{t-1}}{P_{t-1}}, \qquad r_t = \ln\!\left(\frac{P_t}{P_{t-1}}\right) = \ln(1 + R_t)$$

- **跨资产可加性用简单收益**：组合收益 $R_{p,t} = \sum_i w_{i,t-1} R_{i,t}$，对数收益不满足横向线性加权；
- **跨时间可加性用对数收益**：多期累计对数收益 $r_{t:t+h} = \sum_{j=1}^h r_{t+j}$，且连续时间随机微积分天然在对数空间展开；
- **误差界**：当 $|R_t| < 2\%$ 时 $|R_t - r_t| < 2\text{ bps}$；但在加密或小盘股单日 $\pm 30\%$ 波动下，$\ln(1.30)=26.2\%$ 与 $30\%$ 偏差高达 $380\text{ bps}$，绝不可混用。

### 2. 随机游走、自相关与方差比

若对数价格服从带漂移随机游走 $p_t = \mu + p_{t-1} + \varepsilon_t$，则各阶自相关 $\rho(k) = \text{Corr}(r_t, r_{t-k}) = 0$，且 $q$ 期收益方差严格等于单期方差的 $q$ 倍。定义 Lo–MacKinlay 方差比：

$$\text{VR}(q) = \frac{\text{Var}(r_t^{(q)})}{q\cdot \text{Var}(r_t)} = 1 + 2\sum_{k=1}^{q-1}\left(1 - \frac{k}{q}\right)\rho(k)$$

- $\text{VR}(q) > 1$（正自相关）：呈现**趋势延续/动量**特征（典型于 1–12 个月期货与加密主趋势）；
- $\text{VR}(q) < 1$（负自相关）：呈现**均值回归/反转**特征（典型于短周期超卖、微结构价差弹跳或协整配对）。

### 3. 均值回归半衰期与分数阶差分

对一阶自回归价差 $s_t - \mu = \phi(s_{t-1} - \mu) + \varepsilon_t$（$0 < \phi < 1$），偏离衰减一半所需**半衰期**为：

$$t_{1/2} = \frac{-\ln 2}{\ln \phi} \approx \frac{\ln 2}{1 - \phi}$$

实务经验：若 $t_{1/2} < 1$ 根 K 线，回归速度太快无法捕捉；若 $t_{1/2} > 60\text{--}90$ 交易日（或超过回测窗口 $1/5$），资金占用过久且基本面协整极易断裂。对价格序列若既想通过 ADF 平稳性检验又想保留趋势记忆，可采用最小阶数 $d^* \in (0, 1)$（常见 $d^* \in [0.3, 0.5]$）的**分数阶差分** $(1-B)^d P_t$。

### 4. 波动率聚集（二阶矩长记忆）

虽然收益率本身近乎白噪声（$|\rho_1(r)| < 0.05$），但绝对收益 $|r_t|$ 与平方收益 $r_t^2$ 在数十个滞后期仍保持显著正自相关：

$$\text{EWMA:}\quad \sigma_t^2 = \lambda \sigma_{t-1}^2 + (1 - \lambda) r_{t-1}^2 \quad(\text{日线经典 }\lambda = 0.94)$$

$$\text{GARCH(1,1):}\quad \sigma_t^2 = \omega + \alpha r_{t-1}^2 + \beta \sigma_{t-1}^2, \qquad \alpha + \beta \in [0.92, 0.99]$$

这是波动率目标仓位、动态止损与期权波动率交易比方向预测稳健得多的根本原因。

## 时间序列核心检验工具速查

| 检验/方法 | 原假设 $H_0$ | 核心用途与判定阈值 | 常见误用 |
|---|---|---|---|
| **ADF 检验** | 存在单位根（非平稳） | $p < 0.05$ 拒绝非平稳；检验价差均值回归 | 把低检验功效当成「确认平稳」 |
| **KPSS 检验** | 序列平稳 | 与 ADF 联合交叉验证，防止单检验误判 | 忽略滞后阶数对检验结果的敏感性 |
| **Ljung-Box $Q(m)$** | 前 $m$ 阶自相关全为 0 | 检验残差白噪声或 ARCH 效应（作用于 $r_t^2$） | 在厚尾序列上直接套用高斯渐近临界值 |
| **方差比 / Hurst $H$** | 纯随机游走 ($H=0.5$) | 区分趋势 ($H>0.55$) 与回归 ($H<0.45$) | 在短窗口 ($n<200$) 估计 $H$ 误差极大 |
| **Engle-Granger / Johansen** | 无协整关系 | 构造多资产平稳价差用于统计套利 | 全样本估 $\beta$ 引入前视偏差 |
| **VAR / Granger / Toda–Yamamoto** | 滞后交叉系数全为 0 | 检验多变量预测先后、脉冲响应与跨所价格发现 | $k^2 p$ 维数爆炸不加 BVAR 收缩；把预测先后当结构因果 |

## 失效方式与反面证据

1. **伪回归（Spurious Regression）**：两个完全独立的随机游走序列直接做 OLS 回归，在 $n=500$ 时仍可能给出 $R^2 > 0.7$、$|t| > 10$ 的假显著结果（Granger–Newbold 现象），必须在差分或确认协整后再建模。
2. **微结构噪声制造虚假负自相关**：高频或低流动性标的的收盘价在买一/卖一之间跳动（Bid-Ask Bounce），会产生人为的 $\rho_1 \approx -0.15\text{--}-0.30$ 负自相关；回测中按收盘价成交看似「超高夏普反转」，实盘连买卖价差都覆盖不了。
3. **非平稳体制切换（Regime Shift）**：波动率中枢、利率水平、涨跌停制度或交易手续费调整会直接破坏平稳性假设；在单一低波体制下拟合的 AR/GARCH 参数，在结构断点（如 2020-03 或 2022-05 加密连环清算）后会系统性低估风险。
4. **未复权价格与合约换月跳空**：股票除权除息缺口或期货主力合约直接拼接产生的价格断层，会被自相关、均值回归与波动率模型误判为真实暴跌或趋势反转。

## 关联卡片

- [OU 均值回归过程与半衰期估计](ornstein-uhlenbeck-half-life.md)
- [GARCH 族模型、EWMA 与 HAR-RV 波动率预测](garch-and-har-rv-volatility.md)
- [分数阶差分](fractional-differentiation.md)
- [协整检验：Engle-Granger 与 Johansen](cointegration-engle-granger-johansen.md)
- [赫斯特指数与方差比检验](hurst-exponent-and-variance-ratio.md)
- [VAR / BVAR 与 Granger 因果：伴随矩阵、Minnesota 先验与价格发现](vector-autoregression-granger-and-bvar.md)
- [分位数回归与 CAViaR：Pinball 损失、动态 VaR 与 (VaR, ES) 联合评分](quantile-regression-caviar-and-tail-modeling.md)
- [体制识别与结构性断点](../03-backtesting-validation/regime-detection-and-structural-breaks.md)
