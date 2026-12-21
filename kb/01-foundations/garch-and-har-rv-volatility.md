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
  - "Bollerslev, T. (1986). Generalized Autoregressive Conditional Heteroskedasticity. Journal of Econometrics, 31(3), 307–327. DOI: 10.1016/0304-4076(86)90063-1"
  - "Corsi, F. (2009). A Simple Approximate Long-Memory Model of Realized Volatility. Journal of Financial Econometrics, 7(2), 174–196. DOI: 10.1093/jjfinec/nbp001"
  - "Engle, R. F. (1982). Autoregressive Conditional Heteroscedasticity with Estimates of the Variance of United Kingdom Inflation. Econometrica 50(4), 987–1007. DOI: 10.2307/1912773"
  - "Glosten, L. R., Jagannathan, R., & Runkle, D. E. (1993). On the Relation between the Expected Value and the Volatility of the Nominal Excess Return on Stocks. Journal of Finance 48(5), 1779–1801. DOI: 10.1111/j.1540-6261.1993.tb05128.x"
  - "Nelson, D. B. (1991). Conditional Heteroskedasticity in Asset Returns: A New Approach. Econometrica 59(2), 347–370. DOI: 10.2307/2938260"
  - "Hansen, P. R., & Lunde, A. (2005). A forecast comparison of volatility models: does anything beat a GARCH(1,1)? Journal of Applied Econometrics 20(7), 873–889. DOI: 10.1002/jae.800"
  - "Barndorff-Nielsen, O. E., & Shephard, N. (2004). Power and Bipower Variation with Stochastic Volatility and Jumps. Journal of Financial Econometrics 2(1), 1–37. DOI: 10.1093/jjfinec/nbh001"
  - "Patton, A. J. (2011). Volatility forecast comparison using imperfect volatility proxies. Journal of Econometrics 160(1), 246–256. DOI: 10.1016/j.jeconom.2010.03.034"
updated: 2026-12-21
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
- **多步预测与严格平稳边界**：设 $\varepsilon_t=\sigma_t z_t$ 且 $E[z_t^2]=1$，对任意步长 $h\ge1$ 有
  $$E_t[\sigma_{t+h}^2]=\bar{\sigma}^2+(\alpha+\beta)^{h-1}\left(\sigma_{t+1}^2-\bar{\sigma}^2\right),\qquad \sigma_{t+1}^2=\omega+\alpha\varepsilon_t^2+\beta\sigma_t^2$$
  $\alpha+\beta<1$ 足以保证严格平稳与有限无条件方差，此时预测随 $h$ 指数收敛到 $\bar{\sigma}^2$；$\alpha+\beta=1$ 为 IGARCH 边界，无条件方差不存在（$\omega=0$ 时退化为 EWMA 水平线，$\omega>0$ 时预测随步长线性抬升）。
- **方差目标化**：估计时可用样本方差目标 $v$ 施加约束 $\omega=v(1-\alpha-\beta)$，使无条件方差直接等于 $v$；仍须保持 $\omega>0$、$\alpha,\beta\ge0$ 与 $\alpha+\beta<1$。
- **GJR-GARCH（非对称杠杆效应）**：针对股市「暴跌推升波动率远甚于暴涨」的特征，增加负收益指示项 $\mathbb{I}(\varepsilon_{t-1} < 0)$：
  $$\sigma_t^2 = \omega + \left(\alpha + \gamma\,\mathbb{I}(\varepsilon_{t-1} < 0)\right)\varepsilon_{t-1}^2 + \beta\,\sigma_{t-1}^2$$
  在对称零均值创新下 $P(\varepsilon_t<0)=1/2$，故长期方差为 $\bar{\sigma}^2=\omega/(1-\alpha-\beta-\gamma/2)$，平稳条件为 $\alpha+\beta+\gamma/2<1$；$\gamma>0$ 表示负向冲击放大下一期方差。
- **EGARCH（指数形式，Nelson 1991）**：令 $z_t=\varepsilon_t/\sigma_t$，
  $$\ln\sigma_t^2=\omega+\beta\ln\sigma_{t-1}^2+\alpha\left(|z_{t-1}|-E|z_{t-1}|\right)+\delta z_{t-1}$$
  杠杆效应对应 $\delta<0$：负冲击 $z_{t-1}<0$ 使 $\delta z_{t-1}>0$ 推高对数方差，而 GJR 用 $\gamma>0$ 放大负冲击方差，二者符号约定相反、不可混用。指数设定天然保证 $\sigma_t^2>0$，平稳性看 $|\beta|<1$，$\alpha$ 项按 $E|z|$ 中心化。

### 2. HAR-RV（异质自回归已实现波动率，Corsi 2009）

当拥有高频（如 5 分钟）收益率时，可计算每日已实现方差 $V_t^{(d)} = \sum_j r_{t,j}^2$（方差单位）。**Corsi（2009）原文采用开方形式** $RV_t^{(d)}=\sqrt{\sum_j r_{t,j}^2}$（波动率单位）构造日（1 日）、周（5 日均值）、月（22 日均值）三尺度特征并做普通线性回归；方差、开方、对数三种口径均合法，唯一硬约束是因变量、回归元与损失函数必须同口径（QLIKE 需要方差单位，开方/对数预测须先换回方差或用对应口径的损失函数）。本卡为与 QLIKE 对齐，下文公式与代码统一采用方差口径 $RV_t^{(d)}=\sum_j r_{t,j}^2$（与 Corsi 原文开方口径只差单调变换，但回归系数不可跨口径直接比较），周/月均值仍为 $RV_t^{(w)}=\frac{1}{5}\sum_{k=0}^{4}RV_{t-k}^{(d)}$ 与 $RV_t^{(m)}=\frac{1}{22}\sum_{k=0}^{21}RV_{t-k}^{(d)}$：

$$RV_{t+1}^{(d)} = c + \beta_d\,RV_t^{(d)} + \beta_w\,RV_t^{(w)} + \beta_m\,RV_t^{(m)} + \eta_{t+1}$$

**对数设定与回变换**：也可对 $y_{t+1}=\ln RV_{t+1}^{(d)}$ 关于 $\ln RV_t^{(d)},\ln RV_t^{(w)},\ln RV_t^{(m)}$ 回归，预测天然为正且更接近正态；若 $\ln RV\sim\mathcal{N}(\mu,\sigma^2)$，回变换的条件均值是 $E[RV]=e^{\mu+\sigma^2/2}$，直接取 $e^{\hat\mu}$ 会系统低估，需用训练残差方差 $\hat\sigma^2$ 做 Jensen 修正 $e^{\hat\mu+\hat\sigma^2/2}$（或用残差指数均值做 smearing 校正）。**水平设定** 的 OLS 预测可能为负，必须做非负截断 $\max(\hat{RV},0)$（或设正下限），代价是低波动期预测出现偏置。

**双幂变差与跳跃项**：标准双幂变差为 $BV_t=\frac{\pi}{2}\sum_{j=2}^{M}|r_{t,j}||r_{t,j-1}|$（相邻高频收益率绝对值乘积乘以 $\frac{\pi}{2}$，与 $RV$ 同为方差单位），对跳跃稳健，可估计连续扩散方差；把 $J_t=\max(RV_t-BV_t,0)$ 作为跳跃变差加入 HAR-RV 可分离连续与跳跃成分（存在微观结构噪声或采样频率改变时，标准常数与修正口径需相应检验，不应把某套经验修正硬编码为普适常数）。

**QLIKE 与基准比较**：样本外评价常用方差口径 QLIKE 损失 $L(\hat h_t,h_t)=\frac{h_t}{\hat h_t}-\ln\frac{h_t}{\hat h_t}-1$（$h_t$ 为代理方差，$\hat h_t$ 为预测方差；与 $\ln\hat h_t+h_t/\hat h_t$ 仅差与预测无关的项），在 $\hat h_t=h_t$ 时取唯一最小值 0 且对代理噪声稳健。Hansen 与 Lunde（2005）以 GARCH(1,1) 为统一基准检验复杂波动模型能否在样本外稳定击败它；Patton（2011）指出真实波动率不可观测，代理误差会扭曲预测排序，应使用对不完美代理稳健的损失函数。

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

## Python 验算（纯 numpy）

下面脚本仅依赖 `numpy`，固定随机种子，依次核验 GARCH 递归/方差目标化/多步收敛、GJR 平稳边界、EGARCH 杠杆符号、HAR-RV 方差单位与对数/水平回归及 Jensen 修正，以及 QLIKE 的最小性与缩放不变性。

```python
import numpy as np
def garch_sim(z, om, a, b, s0):
    s = np.empty(len(z) + 1); s[0] = s0; e2 = np.empty(len(z))
    for t, x in enumerate(z): e2[t] = s[t] * x * x; s[t + 1] = om + a * e2[t] + b * s[t]
    return s, e2
v, a, b = 1.0, 0.08, 0.90; om = v * (1 - a - b)
s, e2 = garch_sim(np.random.default_rng(42).normal(size=3000), om, a, b, v)
assert np.all(s > 0) and np.isclose(om / (1 - a - b), v)
h = np.arange(1, 501); fc = v + (a + b)**(h - 1) * (s[-1] - v)
assert np.isclose(fc[0], s[-1]) and abs(fc[-1] - v) < 1e-3
ag, bg, gg = 0.08, 0.86, 0.10; rho = ag + bg + gg / 2; omg = 1 - rho
assert 0 < rho < 1 and np.isclose(omg / (1 - rho), 1.0) and (ag + gg) > ag
assert 1 - (0.08 + 0.90 + 0.10 / 2) <= 0  # 越界：无有限长期方差
p = 2.0
for _ in range(1200): p = omg + rho * p
assert abs(p - 1.0) < 1e-5
def egarch_lv(zs, al, de, be=0.9):
    lv = 0.0
    for x in zs: lv = be * lv + al * (abs(x) - np.sqrt(2 / np.pi)) + de * x
    return lv
neg = egarch_lv([-1.0], 0.15, -0.10); pos = egarch_lv([1.0], 0.15, -0.10)
assert neg > pos and np.isclose(neg - pos, 0.20)  # delta<0：负冲击抬升对数方差
rng = np.random.default_rng(7)
r = rng.normal(0, 0.01, size=(400, 12)); rv = (r**2).sum(axis=1)
# 本卡统一用方差口径 RV=sum(r^2) 对齐 QLIKE；Corsi (2009) 原文用开方口径 sqrt(sum r^2)，均合法但不可混口径
assert np.allclose(((2 * r)**2).sum(axis=1), 4 * rv)  # 方差单位随 scale^2 变化
idx = np.arange(21, len(rv) - 1); D = rv[idx]
W = np.array([rv[t-4:t+1].mean() for t in idx]); M = np.array([rv[t-21:t+1].mean() for t in idx])
y = rv[idx + 1]; X = np.column_stack([np.ones(len(idx)), np.log(D), np.log(W), np.log(M)])
coef = np.linalg.lstsq(X, np.log(y), rcond=None)[0]; resid = np.log(y) - X @ coef
naive = np.exp(X @ coef); jensen = np.exp(X @ coef + resid.var(ddof=4) / 2)
assert np.all(jensen > naive)
Xl = np.column_stack([np.ones(len(idx)), D, W, M])
pred_l = Xl @ np.linalg.lstsq(Xl, y, rcond=None)[0]
assert np.all(np.maximum(pred_l, 0.0) >= 0)
u = rng.normal(1.0, 0.5, size=200000)
assert abs(np.mean(np.exp(u)) - np.exp(1.125)) < 0.02 and np.exp(u.mean()) < np.mean(np.exp(u))
def qlike(h, p):
    r = h / p
    return r - np.log(r) - 1.0
assert np.allclose(qlike(y, y), 0.0)
grid = np.linspace(0.1, 3.0, 3000)
for hi in (0.5, 1.0, 2.0):
    vq = qlike(hi, grid)
    assert vq.min() >= -1e-12 and abs(grid[vq.argmin()] - hi) < 1e-3
assert np.allclose(qlike(y, 1.1 * y), qlike(2 * y, 2 * 1.1 * y))
print("all checks passed")
```

## 失效方式与常见误区

- **高估 GARCH 对突发外生冲击的预判力**：GARCH 本质是「事后响应式」模型——只有在昨天已经发生大跌之后，$\sigma_t^2$ 才会跳升，无法提前预知第一次黑天鹅。
- **加密资产直接使用 GJR-GARCH 负杠杆假设**：股票指数通常呈现显著的负收益推升波动率（$\gamma > 0$），但加密资产在牛市 FOMO 暴涨期同样伴随剧烈波动率扩张，需分别检验参数符号。
- **高频 RV 忽视微结构噪音**：用 1 秒或 Tick 级直接求和 $\sum r^2$ 会严重混入买卖价差弹跳（Bid-Ask Bounce）导致虚高，标准实务通常取 5 分钟采样或使用双幂变差（Bipower Variation）分离连续波动与跳跃。
- **全样本拟合 GARCH 参数造成前视偏差**：实盘中 $\omega, \alpha, \beta$ 必须在滚动或扩展训练窗口内拟合；用全历史估计出的 $\bar{\sigma}^2$ 做回测，等于提前偷看了未来几年的波动中枢。
- **用不完美代理评价预测导致排序错误**：真实条件方差不可观测，用单日 $r_t^2$、含噪声的 5 分钟 $RV_t$ 或含跳跃的代理评价模型会引入测量误差，可能让劣质模型看似更优；应使用 QLIKE 等对代理误差稳健的损失，并保持方差口径与波动率口径一致。
- **近 IGARCH 与结构漂移下的过度自信**：当 $\hat\alpha+\hat\beta$ 接近 1 时，$\bar{\sigma}^2$ 对分母 $1-\hat\alpha-\hat\beta$ 极度敏感，小样本偏差或波动中枢漂移会显著改变长期预测；应做滚动/扩展窗口与参数不确定性检查。

## 关联卡片

- [Gamma Scalping](../02-strategies/options-volatility/gamma-scalping.md)
- [波动率风险溢价](../02-strategies/options-volatility/volatility-risk-premium.md)
- [极值理论与 Copula](extreme-value-theory-and-copulas.md)
- [时间序列基础](time-series.md)
- [CBOE 无模型 VIX 计算](../02-strategies/options-volatility/vix-model-free-calculation.md)
- [时间序列基础模型（TSFM）在量化中的实证边界：Chronos、TimesFM 源码机制与收益/波动率分化](../06-research-systems/time-series-foundation-models-chronos-timesfm-in-quant.md)
