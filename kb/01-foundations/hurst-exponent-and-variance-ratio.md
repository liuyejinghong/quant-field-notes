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
  - "Lo, A. W. & MacKinlay, A. C. (1988). Stock Market Prices Do Not Follow Random Walks. Review of Financial Studies. DOI: 10.1093/rfs/1.1.41"
  - "Lo, A. W. (1991). Long-Term Memory in Stock Market Prices. Econometrica, 59(5), 1279–1313. DOI: 10.2307/2938368"
  - "Mandelbrot, B. B. & Wallis, J. R. (1969). Some long-run properties of geophysical records. Water Resources Research, 5(2), 321–340. DOI: 10.1029/WR005i002p00321"
  - "Peng, C.-K., Buldyrev, S. V., Havlin, S., Simons, M., Stanley, H. E. & Goldberger, A. L. (1994). Mosaic organization of DNA nucleotides. Physical Review E, 49(2), 1685–1689. DOI: 10.1103/PhysRevE.49.1685"
  - "Chan, E. P. (2013). *Algorithmic Trading*."
updated: 2026-12-21
summary: "赫斯特指数 H 与 Lo-MacKinlay 方差比检验通过刻画多尺度方差随时间跨度的标度律，量化区分随机游走、持续性趋势与均值回归体制。"
---

# 赫斯特指数、方差比检验与趋势/均值回归体制判别

> **核心判断**：纯随机游走的方差随时间跨度 $\tau$ 线性增长（$\mathrm{Var}(\Delta_\tau X) \propto \tau^1$）；偏离这一标度律的程度由赫斯特指数 $H$ 与方差比 $VR(q)$ 度量，是从数据本身判别当前适合趋势跟踪还是均值回归的轻量级工具。

## 核心公式与直觉

### 1. 广义赫斯特指数（Generalized Hurst Exponent）

对于对数价格序列 $x_t = \ln S_t$，考察不同时间滞后 $\tau$ 下的二阶矩（或 $q$ 阶矩）标度关系：

$$\mathbb{E}\left[|x_{t+\tau} - x_t|^2\right] \propto \tau^{2H} \iff \mathrm{Var}(x_{t+\tau} - x_t) \propto \tau^{2H}$$

对 $\ln \mathrm{Var}(x_{t+\tau} - x_t)$ 与 $\ln \tau$ 做线性回归，斜率的一半即为 $\hat{H}$。更一般地，对任意 $q>0$ 阶绝对矩有

$$\mathbb{E}\left[|x_{t+\tau}-x_t|^q\right]\propto\tau^{qH},$$

对 $\ln\mathbb{E}[|x_{t+\tau}-x_t|^q]$ 与 $\ln\tau$ 回归的斜率除以 $q$ 得到 $\hat H(q)$；$q=2$ 即上面的方差标度。不同 $q$ 的 $\hat H(q)$ 若不相等，说明标度受厚尾影响，不能只报告单一二阶 $H$。

**去趋势波动分析（DFA，Peng 等 1994）**：先对收益率增量 $r_t$ 去均值并累加 $y_t=\sum_{i\le t}(r_i-\bar r)$，按窗口长度 $n$ 无重叠分段并在每段拟合线性趋势，取去趋势残差的均方根 $F(n)$，由 $\ln F(n)$ 对 $\ln n$ 的斜率估计 $\alpha$。对收益率序列做 DFA 时 $\alpha$ 对应 $H$；若直接对价格水平做 DFA，斜率约为 $H+1$。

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

对 $T$ 个对数收益 $r_t=x_t-x_{t-1}$，重叠 $q$ 期增量的渐近无偏估计与统计量为

$$\hat\mu=\frac1T\sum_{t=1}^T r_t,\qquad \hat\sigma_a^2=\frac{1}{T-1}\sum_{t=1}^T(r_t-\hat\mu)^2,$$

$$\hat\sigma_c^2(q)=\frac{1}{q(T-q+1)}\sum_{t=q}^{T}(x_t-x_{t-q}-q\hat\mu)^2,\qquad VR(q)=\frac{\hat\sigma_c^2(q)}{\hat\sigma_a^2}.$$

分母 $q(T-q+1)$ 对应重叠样本数乘以 $q$，但 $\hat\mu$ 用全样本估计会带来有限样本偏误：随机游走 i.i.d. 收益下 $\mathbb{E}[\hat\sigma_c^2(q)]=\sigma^2(1-q/T)$，而 $\mathbb{E}[\hat\sigma_a^2]=\sigma^2$，即存在 $q/T$ 量级的向下偏误；只有 $T\to\infty$ 时才渐近无偏，因此 $\mathbb{E}[VR(q)]\approx1$ 应理解为渐近结论。同方差统计量与异方差稳健统计量分别为

$$Z(q)=\frac{VR(q)-1}{\sqrt{\phi(q)}},\qquad \phi(q)=\frac{2(2q-1)(q-1)}{3qT},$$

$$Z^*(q)=\frac{VR(q)-1}{\sqrt{\theta(q)}},\qquad \theta(q)=\sum_{j=1}^{q-1}\left[\frac{2(q-j)}{q}\right]^2\delta_j,$$

$$\delta_j=\frac{\sum_{t=j+1}^{T}(r_t-\hat\mu)^2(r_{t-j}-\hat\mu)^2}{\left[\sum_{t=1}^{T}(r_t-\hat\mu)^2\right]^2}.$$

总体或渐近意义下 $VR(q)=1+2\sum_{k=1}^{q-1}(1-k/q)\rho_k$，故 $q=2$ 时 $VR(2)=1+\rho_1$：正一阶自相关抬升方差比，负一阶自相关压低方差比。有限样本中重叠方差比与样本 $\hat\rho_1$ 的代入式相差端点与均值估计造成的 $O(1/T)$ 项；下方代码用固定种子对 $T\in\{500,2000,8000\}$ 多种本长度取重复模拟均值，核验该差异随 $T$ 增大而收缩。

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
   rng = np.random.default_rng(0); log_p = np.concatenate([[0.0], np.cumsum(rng.standard_normal(2000))])
   lags = np.arange(2, 20)
   tau = np.array([np.std(log_p[lag:] - log_p[:-lag]) for lag in lags])
   hurst = np.polyfit(np.log(lags), np.log(tau), 1)[0]
   ```
   若 `hurst` 显著低于 $0.45$ 且 $Z^*(q) < -1.96$，均值回归特征具统计显著性；若显著高于 $0.55$ 且 $Z^*(q) > 1.96$，则适合动量跟踪。

## 失效方式与常见误区

- **经典 R/S 算法的小样本高估偏差**：Mandelbrot–Wallis（1969）的经典 $R/S$ 在短样本下对纯随机游走也产生向上偏差，样本量 $N<500$ 时 $H$ 估计偏高且方差极大，据此构建趋势开关极易产生大量假信号。Lo（1991）用加权自协方差修正分母：定义 $\hat\gamma_j=\frac1n\sum_{t=j+1}^n (X_t-\bar X_n)(X_{t-j}-\bar X_n)$，则 $S_n^2(q)=S_n^2+2\sum_{j=1}^q w_j(q)\hat\gamma_j$（$w_j(q)=1-\frac{j}{q+1}$；等价地，若直接使用未归一化乘积和 $\sum_{t=j+1}^n (X_t-\bar X_n)(X_{t-j}-\bar X_n)$，则系数为 $2/n$）构造修正 $R/S$，吸收短期自相关并降低有限样本偏误；修正 $R/S$ 的显著性仍需查专用分布或重抽样，不能沿用经典 R/S 的直观标度。
- **忽略异方差对方差比检验的干扰**：若使用同方差假设下的 $Z(q)$ 而不是异方差稳健的 $Z^*(q)$，GARCH 波动率聚集下总体零假设仍是 $\text{VR}(q)=1$，但 $Z(q)$ 对零假设方差的估计偏低，导致拒绝率明显高于名义水平（过度拒绝），看起来像伪造出 $\text{VR}(q) \ne 1$；但 $Z^*$ 只修正二阶矩的异方差权重，不自动修复跳跃、断点或厚尾造成的误拒。
- **结构断点与短窗口混淆**：体制切换、波动率断点或单次跳跃会把不同区制的标度混进同一个 $H$；滚动窗口越短估计方差越大，应同时报告窗口长度、子样本稳定性和自助置信区间，避免把滚动估计的跳变误读成真实体制切换。
- **多尺度与多 $q$ 多重检验**：同时扫描多个 $\tau$、多个 $q$ 和多个资产会放大假阳性；应预先固定检验尺度或做多重检验校正，并在独立留出期验证，不能把 $\hat H$ 或 $Z^*$ 直接当作收益预测信号。
- **把滚动 $H$ 当成实时高频预测器**：估计稳定 $H$ 需要较长的样本窗口（通常数百个样本点），导致体制切换时存在显著滞后；它更适合作为中低频体制过滤器或品种筛选器，而非精确择时信号。

## Python 验算（纯 numpy）

```python
import numpy as np
def ghe(x, qs=(1, 2, 3), lags=None):
    x = np.asarray(x, float)
    if lags is None:
        lags = np.unique(np.round(np.geomspace(4, len(x) // 4, 10)).astype(int))
    out = {}
    for q in qs:
        m = [np.mean(np.abs(x[l:] - x[:-l]) ** q) for l in lags]
        out[q] = np.polyfit(np.log(lags), np.log(m), 1)[0] / q
    return out
def dfa(r, scales):
    y = np.cumsum(np.asarray(r, float) - np.mean(r))
    F = []
    for n in scales:
        t = np.arange(n)
        seg = y[: (len(y) // n) * n].reshape(-1, n)
        F.append(np.sqrt(np.mean([(s - np.polyval(np.polyfit(t, s, 1), t)) ** 2 for s in seg])))
    return np.polyfit(np.log(scales), np.log(F), 1)[0]
def variance_ratio(r, q):
    r = np.asarray(r, float)
    T = len(r); mu = r.mean(); e = r - mu
    var_a = np.sum(e ** 2) / (T - 1)
    X = np.concatenate([[0.0], np.cumsum(r)])
    var_c = np.sum((X[q:] - X[:-q] - q * mu) ** 2) / (q * (T - q + 1))
    vr = var_c / var_a
    phi = 2.0 * (2 * q - 1) * (q - 1) / (3.0 * q * T)
    theta = sum((2.0 * (q - j) / q) ** 2 * np.sum(e[j:] ** 2 * e[:-j] ** 2) / np.sum(e ** 2) ** 2
                for j in range(1, q))
    return vr, (vr - 1) / np.sqrt(phi), (vr - 1) / np.sqrt(theta), np.sum(e[1:] * e[:-1]) / np.sum(e ** 2)
rng = np.random.default_rng(7)
r = rng.standard_normal(4000)
hs = ghe(np.concatenate([[0.0], np.cumsum(r)]))
assert all(0.40 < v < 0.60 for v in hs.values()), hs
alpha = dfa(r, np.unique(np.round(np.geomspace(10, 500, 10)).astype(int)))
assert 0.40 < alpha < 0.55, alpha
vr, z, zs, rho1 = variance_ratio(r, 2)
assert abs(vr - (1 + rho1)) < 0.01 and abs(vr - 1) < 0.05
# 多种本长度核验 |VR(2)-(1+rho1)| 随 T 收缩（重复模拟均值压低 MC 噪声）
rng_shrink = np.random.default_rng(2024)
shrink = {}
for T_len in (500, 2000, 8000):
    diffs = []
    for _ in range(300):
        rr = rng_shrink.standard_normal(T_len)
        vr_t, _, _, rho_t = variance_ratio(rr, 2)
        diffs.append(abs(vr_t - (1 + rho_t)))
    shrink[T_len] = float(np.mean(diffs))
assert shrink[500] > shrink[2000] > shrink[8000] > 0, shrink
# GARCH 波动聚集下总体零假设仍为 VR(q)=1，但同方差 Z 方差低估过拒，异方差稳健 Z* 拒绝率更低
rej_z = rej_zs = 0
for _ in range(120):
    e = np.zeros(1500); h = np.ones(1500)
    for t in range(1, 1500):
        h[t] = 0.1 + 0.15 * e[t - 1] ** 2 + 0.8 * h[t - 1]
        e[t] = np.sqrt(h[t]) * rng.standard_normal()
    _, zq, zsq, _ = variance_ratio(e, 5)
    rej_z += abs(zq) > 1.96; rej_zs += abs(zsq) > 1.96
assert rej_zs < rej_z, (rej_z, rej_zs)
print("GHE", {k: round(v, 3) for k, v in hs.items()}, "DFA", round(alpha, 3))
print("VR(2)-(1+rho1) mean abs by T:", {k: round(v, 6) for k, v in shrink.items()})
print(f"VR(2)={vr:.4f} 1+rho1={1+rho1:.4f} Z={z:.2f} Z*={zs:.2f}; GARCH rej_Z={rej_z} rej_Z*={rej_zs}")
```

## 关联卡片

- [趋势跟踪的凸性引擎：方差差恒等式与信号饱和](../02-strategies/multi-asset/trend-following-convexity-variance-and-signal-saturation.md) · [OU 均值回归与半衰期](ornstein-uhlenbeck-half-life.md) · [协整检验：Engle-Granger 与 Johansen](cointegration-engle-granger-johansen.md) · [时间序列基础](time-series.md)
