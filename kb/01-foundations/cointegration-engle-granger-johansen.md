---
id: found-cointegration-engle-granger-johansen
title: "协整检验：ADF、Engle-Granger 两步法与 Johansen 检验"
domain: 01-foundations
subdomain: time-series
kind: concept
markets: [multi-asset]
tags: [cointegration, adf, engle-granger, johansen, pairs-trading, stat-arb]
evidence: peer-reviewed
sources:
  - "stefan-jansen/machine-learning-for-trading (MIT)"
  - "SoYuCry/awesome-quant-interview (MIT)"
  - "Engle, R. F., & Granger, C. W. J. (1987). Co-Integration and Error Correction: Representation, Estimation, and Testing. Econometrica, 55(2), 251–276. DOI: 10.2307/1913236"
  - "Johansen, S. (1988). Statistical Analysis of Cointegration Vectors. Journal of Economic Dynamics and Control, 12(2–3), 231–254. DOI: 10.1016/0165-1889(88)90041-3"
  - "Johansen, S. (1991). Estimation and Hypothesis Testing of Cointegration Vectors in Gaussian Vector Autoregressive Models. Econometrica, 59(6), 1551–1580. DOI: 10.2307/2938278"
  - "Dickey, D. A., & Fuller, W. A. (1979). Distribution of the Estimators for Autoregressive Time Series with a Unit Root. JASA, 74(366), 427–431. DOI: 10.1080/01621459.1979.10482531"
  - "Said, S. E., & Dickey, D. A. (1984). Testing for unit roots in autoregressive-moving average models of unknown order. Biometrika, 71(3), 599–607. DOI: 10.1093/biomet/71.3.599"
  - "Phillips, P. C. B., & Hansen, B. E. (1990). Statistical Inference in Instrumental Variables Regression with I(1) Processes. Review of Economic Studies, 57(1), 99–125. DOI: 10.2307/2297545"
  - "Gregory, A. W., & Hansen, B. E. (1996). Residual-based tests for cointegration in models with regime shifts. Journal of Econometrics, 70(1), 99–126. DOI: 10.1016/0304-4076(69)41685-7"
updated: 2026-12-21
summary: "相关性只度量短期收益同步，而协整检验寻找非平稳价格序列的平稳线性组合；Engle-Granger 适用于双资产，Johansen 解决多资产协整秩与对称性问题。"
---

# 协整检验：ADF、Engle-Granger 两步法与 Johansen 检验

> **核心判断**：高相关性的两个资产可能长期背离（醉汉与狗的散步比喻）；统计套利的数学基础不是收益率相关性（Correlation），而是非平稳价格序列之间存在平稳线性组合的**协整（Cointegration）**。

## 核心公式与直觉

### 1. ADF 平稳性检验（Augmented Dickey-Fuller）

单整阶数 $I(1)$ 表示价格序列非平稳、一阶差分（收益率）平稳。对序列 $y_t$ 检验单位根原假设 $H_0: \gamma = 0$（非平稳）：

$$\Delta y_t = \alpha + \delta t + \gamma y_{t-1} + \sum_{i=1}^{p} \phi_i \Delta y_{t-i} + \varepsilon_t$$

由于在非平稳原假设下 $t$-统计量不服从标准 $t$ 分布，必须使用非对称的 Dickey-Fuller 临界值表。

**确定性项与滞后阶**：ADF 回归有无截距/趋势、仅截距、截距加趋势三种设定；误加趋势会损失功效，漏掉真实趋势会造成设定偏误。滞后阶 $p$ 决定增广项 $\Delta y_{t-i}$ 的数量，常用 AIC/BIC 或序贯 $t$ 检验并检查残差白噪；$p$ 太小会残留序列相关导致检验水平失真，太大则损失小样本功效。Said–Dickey（1984）讨论未知阶 ARMA 下的有限样本修正，Dickey–Fuller（1979）给出单位根分布基准；不要用普通 OLS 的 $t$ 临界值替代。

### 2. Engle-Granger（EG）两步法

适用于两只资产 $(Y_t, X_t)$ 均为 $I(1)$：
1. **协整回归**：用 OLS 估计长期均衡关系 $Y_t = \alpha + \beta X_t + u_t$，得到残差（价差）$\hat{u}_t = Y_t - \hat{\alpha} - \hat{\beta} X_t$。
2. **残差检验**：对 $\hat{u}_t$ 做无截距项的 ADF 检验（注意：**必须使用更严格的 Engle-Granger 临界值表**，因为 OLS 拟合残差天然使序列看起来更平稳）。若拒绝单位根假设，则两资产协整，$\beta$ 为对冲比率。

Engle–Granger（1987）把两步法与 Granger 表示定理连成一体：若 $\mathbf{y}_t$ 存在协整关系，则可写成向量误差修正模型（ECM）

$$\Delta \mathbf{y}_t=\alpha\beta^\top \mathbf{y}_{t-1}+\sum_{i=1}^{p-1}\mathbf{\Gamma}_i\Delta \mathbf{y}_{t-i}+\boldsymbol{\varepsilon}_t$$

其中 $\alpha$ 为各方程向长期均衡调整的速度（误差修正系数），$\beta$ 的列为长期均衡向量；双变量时等价于 $\Delta Y_t=\alpha_y(Y_{t-1}-\beta X_{t-1})+\text{滞后差分项}+\varepsilon_t$（另有 $X$ 的对称方程）。EG 两步法只用单方程，回归方向 $Y\sim X$ 与 $X\sim Y$ 给出的斜率与 $p$ 值可能不同，但检验统计量所用的 EG 临界值只取决于回归元个数与确定性项设定，不随回归方向改变；若调整速度在两边都显著或 $N>2$，应使用 ECM/Johansen 联合估计。

### 3. Johansen 检验（多资产与无方向偏差）

针对 $N$ 维向量自回归 $\text{VAR}(p)$ 构造向量误差修正模型（VECM）：

$$\Delta \mathbf{Y}_t = \mathbf{\Pi}\mathbf{Y}_{t-1} + \sum_{i=1}^{p-1}\mathbf{\Gamma}_i\Delta \mathbf{Y}_{t-i} + \boldsymbol{\varepsilon}_t, \qquad \mathbf{\Pi} = \boldsymbol{\alpha}\boldsymbol{\beta}^\top$$

其中矩阵 $\mathbf{\Pi}$ 的秩 $r = \text{rank}(\mathbf{\Pi})$ 即为独立协整关系的个数（$0 \le r < N$），$\boldsymbol{\beta}$ 的各列即为协整向量（多资产篮子对冲权重）。通过**迹统计量（Trace Test）** 与**最大特征值统计量（Max-Eigenvalue Test）** 逐级检验 $H_0: r \le r_0$。

**Johansen 特征值口径**：对 $\mathbf{\Delta Y}_t$ 与 $\mathbf{Y}_{t-1}$ 分别对确定性项与滞后差分做约化秩回归，得到残差矩阵 $\mathbf{R}_0,\mathbf{R}_1$，记 $\mathbf{S}_{00}=\mathbf{R}_0^\top\mathbf{R}_0$、$\mathbf{S}_{01}=\mathbf{R}_0^\top\mathbf{R}_1$、$\mathbf{S}_{11}=\mathbf{R}_1^\top\mathbf{R}_1$。$\lambda_1\ge\lambda_2\ge\cdots\ge\lambda_N$（取在 $[0,1)$ 内）是广义特征方程

$$\det(\lambda \mathbf{S}_{11}-\mathbf{S}_{10}\mathbf{S}_{00}^{-1}\mathbf{S}_{01})=0$$

的特征值（等价于 $\mathbf{R}_0$ 与 $\mathbf{R}_1$ 的典型相关平方，也等价于相似矩阵 $\mathbf{S}_{00}^{-1}\mathbf{S}_{01}\mathbf{S}_{11}^{-1}\mathbf{S}_{10}$ 的特征值），**不是** $\mathbf{\Pi}$ 本身的特征值。$\lambda_i$ 越大，第 $i$ 个协整方向越突出。令 $r_0=0,1,\dots,N-1$，迹统计量与最大特征值统计量分别为

$$\text{Trace}(r_0)=-T\sum_{i=r_0+1}^{N}\ln(1-\hat\lambda_i), \qquad \text{MaxEig}(r_0)=-T\ln(1-\hat\lambda_{r_0+1})$$

$T$ 为用于约化秩回归的有效样本数（非原始总行数）。迹检验逐级从 $r_0=0$ 开始，不能拒绝则停止；最大特征值检验 $H_0:r=r_0$ 对 $H_1:r=r_0+1$。$\boldsymbol{\beta}$ 只有子空间可识别，需固定归一化（如将 $\boldsymbol{\beta}$ 的前 $r\times r$ 块设为单位阵或按首元素归一），且协整向量需从广义特征问题的特征向量求得，不能把相似矩阵 $\mathbf{S}_{00}^{-1}\mathbf{S}_{01}\mathbf{S}_{11}^{-1}\mathbf{S}_{10}$ 的特征向量直接当作 $\boldsymbol{\beta}$；不能直接比较不同软件的原始特征向量数值；$\mathbf{\alpha}$ 给出每个协整方向进入各方程的调整速度，符号与大小决定哪条腿承担回归。

## 有限样本、断点与多重检验边界

- **近单位根与低功效**：当真实自回归系数接近 1 但尚未达到 1 时，ADF 与 EG 残差 ADF 的小样本功效很低；不能因“未拒绝单位根”就断言存在单位根，也不能因一次显著就断言稳定协整。应报告滚动窗口、样本外残差与参数稳定性。
- **结构断点**：Gregory–Hansen（1996）用允许水平移位/趋势断点/ regime shift 的残差协整检验处理断点；断点可把单位根检验推向不拒绝（假非平稳），也可让独立随机游走在断点两侧看起来像协整（假协整）。实盘需先复权、拼接连续合约，并对残差方差与均值做断点监控。
- **单方程修正**：Phillips–Hansen（1990）在 $I(1)$ 回归中提供完全修正工具变量思路，用于处理解释变量内生性与残差序列相关；这不是把 OLS 残差直接套 ADF 的替代品，且仍需选择核与截断滞后等调参。
- **多重检验**：全市场两两 EG 扫描会产生大量假阳性（见下文失效节的空间规模例子）；需经济同源性预筛、FDR/Bonferroni 等多重校正、样本外前推和滚动检验，不能只凭全样本 $p$ 值。
- **数据与执行边界**：非同步交易、涨跌停、停牌、报价断续与买卖价差弹跳会制造伪协整；协整参数估计用全样本会产生前视，交易信号必须只用截至 $t$ 的滚动/扩展窗口，并计入换手、冲击成本与融券约束。

## 实战应用

1. **为什么 Johansen 优于 Engle-Granger**：
   - EG 两步法**不对称**：把 $Y$ 对 $X$ 回归与把 $X$ 对 $Y$ 回归得到的对冲比率和 $p$-value 可能不同，甚至出现一个方向显著而另一个方向不显著的矛盾。
   - Johansen 将所有变量平等对待，支持 $N \ge 3$ 的多资产统计套利组合（如跨品种裂解价差、同行业 ETF 篮子），且能直接输出最平稳的组合权重（对应最大特征值的特征向量）。
2. **协整后联动半衰期与动态权重**：
   - 通过协整筛选出合格配对后，用 [OU 半衰期](ornstein-uhlenbeck-half-life.md) 评估回归速度，并在样本外结合 [卡尔曼滤波](kalman-filter-state-space.md) 动态跟踪时变对冲比率 $\beta_t$。
3. **两类协整检验选型对照**：

| 检验方法 | 适用资产数量 | 对称性 | 对冲比率输出 | 常见陷阱 |
|---|---|---|---|---|
| **Engle-Granger** | 2 个资产 | 不对称（依赖回归方向） | OLS 斜率 $\hat{\beta}$ | 误用标准 ADF 临界值 |
| **Johansen (Trace / Max-Eig)** | $2 \sim N$ 个资产 | 完全对称 | $\mathbf{\Pi} = \boldsymbol{\alpha}\boldsymbol{\beta}^\top$ 特征向量 | 滞后阶数 $p$ 选择敏感 |

4. **实盘配对筛选漏斗**：先做基本面/行业同源预筛（将候选对从 $N^2$ 降至同板块内）→ 滚动样本内 Johansen 检验（$p < 0.01$）→ 样本外前推检验（Out-of-Sample）半衰期与交易成本覆盖率。

## Python 验算（纯 numpy）

以下固定种子脚本不依赖外部临界值表，演示 ADF 确定性项/滞后、EG 两步法与 Johansen 特征值/迹/最大特征值统计量的计算链路与方向不对称。

```python
import numpy as np

def adf(y, lags=1, const=True, trend=False):
    y = np.asarray(y, float); dy = np.diff(y); n = len(dy); dep = dy[lags:]
    cols = [y[lags:n]] + [dy[lags-i:n-i] for i in range(1, lags+1)]
    if const: cols.append(np.ones(n - lags))
    if trend: cols.append(np.arange(lags + 1, n + 1, dtype=float))
    X = np.column_stack(cols); b = np.linalg.lstsq(X, dep, rcond=None)[0]
    r = dep - X @ b; s2 = r @ r / (len(dep) - X.shape[1])
    se = np.sqrt((s2 * np.linalg.inv(X.T @ X))[0, 0])
    return b[0], b[0] / se
def eg_test(y, x, lags=1, reverse=False):
    if reverse: y, x = x, y
    X = np.column_stack([np.ones(len(x)), x])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    g, t = adf(y - X @ b, lags=lags, const=False, trend=False)
    return b[1], g, t
def johansen(Y, lags=1, det=True):
    Y = np.asarray(Y, float); T, N = Y.shape; dY = np.diff(Y, axis=0)
    nobs = T - 1 - lags; dep = dY[lags:]; lvl = Y[lags:lags + nobs]
    cols = ([np.ones(nobs)] if det else []) + [dY[lags-i:lags-i+nobs] for i in range(1, lags+1)]
    if cols:  # 守卫：det=False 且 lags=0 时无可约化项
        Z = np.column_stack(cols)
        R0 = dep - Z @ np.linalg.lstsq(Z, dep, rcond=None)[0]
        R1 = lvl - Z @ np.linalg.lstsq(Z, lvl, rcond=None)[0]
    else:
        R0, R1 = dep, lvl
    S00, S11, S01 = R0.T @ R0, R1.T @ R1, R0.T @ R1
    # M = S00^{-1} S01 S11^{-1} S10 与广义特征问题同谱，仅用于求特征值；
    # M 的特征向量不是协整向量 beta（beta 在 Y_{t-1} 空间，需由广义特征问题特征向量归一化得到）
    M = np.linalg.solve(S00, S01) @ np.linalg.solve(S11, S01.T)
    eig = np.clip(np.sort(np.linalg.eigvals(M).real)[::-1], 0, 1 - 1e-12)
    trace = np.array([-nobs * np.sum(np.log(1 - eig[r:])) for r in range(N)])
    maxeig = np.array([-nobs * np.log(1 - eig[r]) for r in range(N)])
    return eig, trace, maxeig
rng = np.random.default_rng(39); T = 100
x = np.zeros(T); y = np.zeros(T)
for t in range(1, T):
    e = y[t - 1] - 2.0 * x[t - 1]
    x[t] = x[t - 1] + rng.normal(scale=1.0)
    y[t] = y[t - 1] - 0.3 * e + rng.normal(scale=0.5)
b, g, t_fwd = eg_test(y, x); b2, g2, t_rev = eg_test(y, x, reverse=True)
assert g < 0 and t_fwd < -4.0 and abs(t_fwd - t_rev) > 0.5; assert abs(b - 1.0 / b2) > 0.05
assert all(np.isfinite(adf(y, lags=p)[1]) for p in (0, 1, 2))
assert np.isfinite(adf(y, lags=1, trend=True)[1])
rw = np.cumsum(np.random.default_rng(42).normal(size=500)); t_rw = adf(rw, lags=1)[1]; t_diff = adf(np.diff(rw), lags=1)[1]
assert t_rw > t_fwd + 1.0 and t_rw > t_diff + 8.0  # 演示性相对检查，正式临界值须查表/模拟
# DGP 的 VECM 无滞后差分项（真实滞后阶 0）
eig, trace, maxeig = johansen(np.column_stack([y, x]), lags=0); nobs = T - 1
assert len(eig) == 2 and np.all((eig >= 0) & (eig < 1))
assert np.all(np.diff(trace) < 0) and trace[0] > 10.0 * trace[1]
assert np.isclose(trace[1], -nobs * np.log(1 - eig[1]))
assert np.isclose(maxeig[0], -nobs * np.log(1 - eig[0]))
# det=False, lags=0 守卫：无确定性项与滞后差分时仍可计算且结果有限
eig0, trace0, maxeig0 = johansen(np.column_stack([y, x]), lags=0, det=False)
assert len(eig0) == 2 and np.all((eig0 >= 0) & (eig0 < 1))
assert all(np.isfinite(trace0)) and all(np.isfinite(maxeig0))
print("cointegration checks passed")
```

## 失效方式与常见误区

- **全市场暴力两两扫描的多重检验假阳性**：在 500 只股票的 $C_{500}^2 = 124,750$ 对组合中按 $p < 0.05$ 筛选，即使全都是独立随机游走，也会产生超过 6,000 个「伪协整配对」。必须做样本外前推验证、基本面同源性约束（如同行业/同链上生态）及多重检验校正。
- **直接用标准 ADF 临界值检验 OLS 残差**：会导致第一类错误（把非协整当成协整）概率大幅上升。
- **忽视结构断点（Structural Break）**：并购、分红除权未复权、主连合约换月跳空或基本面 regime shift 都会瞬间破坏历史协整关系；协整必须在**复权且连续**的序列上检验，并持续监控样本外残差方差是否发散。

## 关联卡片

- [OU 均值回归与半衰期](ornstein-uhlenbeck-half-life.md) · [卡尔曼滤波与状态空间](kalman-filter-state-space.md) · [赫斯特指数与方差比检验](hurst-exponent-and-variance-ratio.md) · [时间序列基础](time-series.md) · [VAR / BVAR 与 Granger 因果](vector-autoregression-granger-and-bvar.md)
