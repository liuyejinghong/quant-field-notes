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
  - "Uhlenbeck, G. E. & Ornstein, L. S. (1930). On the Theory of the Brownian Motion. Physical Review, 36(5), 823–841. DOI: 10.1103/PhysRev.36.823"
  - "Marriott, F. H. C. & Pope, J. A. (1954). Bias in the Estimation of Autocorrelations. Biometrika, 41(3/4), 390–402. DOI: 10.2307/2332719"
  - "Dickey, D. A. & Fuller, W. A. (1979). Distribution of the Estimators for Autoregressive Time Series with a Unit Root. JASA, 74(366), 427–431. DOI: 10.1080/01621459.1979.10482531"
  - "Elliott, R. J., Van Der Hoek, J. & Malcolm, W. P. (2005). Pairs trading. Quantitative Finance, 5(3), 271–276. DOI: 10.1080/14697680500149370"
  - "Chan, E. P. (2013). *Algorithmic Trading: Winning Strategies and Their Rationale*."
updated: 2026-12-21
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

其中 $\beta = e^{-\theta\Delta t} - 1 \approx -\theta\Delta t$（在 $\theta\Delta t$ 较小时）。更精确地，连续 OU 在步长 $\Delta$ 上的离散化是

$$X_{t+\Delta}=\mu(1-\phi)+\phi X_t+\eta_t,\qquad \phi=e^{-\theta\Delta},\qquad \mathrm{Var}(\eta_t)=\frac{\sigma^2(1-\phi^2)}{2\theta}.$$

这与回归 $\Delta X_t=\alpha+\beta X_{t-1}+\varepsilon_t$ 对照可得 $\beta=\phi-1$、$\alpha=\mu(1-\phi)$，因此均衡均值估计为 $\hat\mu=-\hat\alpha/\hat\beta$（要求 $\hat\beta<0$），创新方差与稳态方差满足 $\mathrm{Var}(\eta)=(1-\phi^2)\mathrm{Var}_\infty$、$\mathrm{Var}_\infty=\sigma^2/(2\theta)$。实证半衰期的精确与近似估计量为：

$$\hat{\theta} = -\frac{\ln(1 + \hat{\beta})}{\Delta} \approx -\frac{\hat{\beta}}{\Delta}, \qquad \hat{t}_{1/2} = \frac{-\Delta\ln 2}{\ln(1 + \hat{\beta})} \approx \frac{-\Delta\ln 2}{\hat{\beta}}.$$

对 $\hat\beta\in(-1,0)$，近似值总是高估半衰期（因为 $-\ln(1+\beta)>-\beta$），相对误差满足

$$0\le \frac{\hat t^{\text{approx}}_{1/2}-\hat t^{\text{exact}}_{1/2}}{\hat t^{\text{exact}}_{1/2}} \le \frac{|\hat\beta|}{1-|\hat\beta|},$$

一阶上约为 $|\beta|/2$，且随 $|\beta|$ 增大迅速变差。若回归得到的 $\hat{\beta} \ge 0$，说明序列发散或随机游走，不存在均值回归；若 $\hat\beta\le-1$，对应 $\phi\le0$，超出连续时间 OU 的 $\phi\in(0,1)$ 参数域，同样应判为无效估计。

## 实战应用

1. **筛选配对与设定参数窗口**：
   - 若估计出的半衰期只有几分钟但你在跑日线策略，信号会完全失效；若半衰期长达 180 天，资金周转率过低且基本面早已变化。
   - **经验法则**：滚动均值与滚动标准差（Z-Score）的回望窗口 $L$ 通常取 $1 \times t_{1/2}$ 到 $2 \times t_{1/2}$，最大时间止损可设为 $2\text{--}3 \times t_{1/2}$。
2. **交易成本可行性门槛**：
   - 单次往返回归的期望毛利润量级受限于稳态标准差 $\sigma_\infty = \sigma/\sqrt{2\theta}$；只有当入场阈值（如 $2\sigma_\infty$）显著覆盖双边手续费 + 滑点 + 冲击成本时，该 OU 价差才具备可交易性。
3. **基于均值回归模型预测的配对交易**：
   - Elliott 等（2005）把价差建模为均值回归的高斯马尔可夫链，并假设价差只能带高斯观测噪声被观测到；他们用模型校准出的价差预测与后续观测的比较来构造配对交易决策。该文出版方摘要范围仅止于此，本卡不把它外推为含折现率与交易成本的最优停时阈值公式；实际落地时需先估计 $\theta$、$\sigma_\infty$ 与双边成本，再检验所选阈值下的净期望是否为正。
4. **半衰期估算参考代码（OLS 离散化）**：
   ```python
   import numpy as np
   rng = np.random.default_rng(0); spread = np.zeros(500)
   for t in range(1, 500):
       spread[t] = 0.95 * spread[t - 1] + rng.standard_normal()
   lag, delta = spread[:-1], np.diff(spread)
   beta = np.polyfit(lag, delta, 1)[0]
   half_life = -np.log(2) / np.log(1 + beta) if -1 < beta < 0 else np.inf
   ```
   若实测 `half_life` 小于 1 个交易周期或大于回测总长度的 $1/5$，通常应直接剔除该配对。

## 失效方式与常见误区

- **平稳 AR(1) 的有限样本负偏（Marriott–Pope 1954）**：即使真实价差是平稳 AR(1)，OLS 估计的自回归系数在有限样本中也会向负方向偏（比真实 $\phi$ 更小，即 $\hat\beta$ 更负），从而系统性低估半衰期；样本越短偏误越明显。这是平稳自回归估计的有限样本性质，不等同于非平稳伪回归问题。
- **非协整伪回归与单位根检验的非标准分布**：对任意两个非平稳价格做 OLS 残差再算半衰期，若二者并无协整关系，残差仍含单位根；此时 OLS 估计的 $\hat\beta$ 与 ADF 统计量都不服从常规分布，单位根原假设下 ADF 统计量服从 Dickey–Fuller 非标准分布（左尾向下偏，临界值比标准 $t$ 分布更负），误用标准临界值会过度拒绝单位根，把没有均值回归的价差误判为均值回归（半衰期更短）。必须先通过 [协整检验](cointegration-engle-granger-johansen.md) 或使用正确临界值的 ADF 检验。
- **近似半衰期在快回归下失真**：当 $|\hat\beta|$ 较大（高回归速率或采样步长相对半衰期过长）时，$-\ln2/\hat\beta$ 会显著高估真实半衰期；应使用精确式 $-\Delta\ln2/\ln(1+\hat\beta)$，并用 $\hat\beta\in(-1,0)$ 守卫拦截无效参数。
- **均衡均值 $\mu$ 发生结构性漂移**：当配对标的的基本面发生永久分化（如并购、退市、行业政策剧变）时，$\mu$ 已经改变，死守静态 OU 均值会导致逆势加仓爆仓。
- **忽略半衰期的估计方差**：$\hat{\beta}$ 在小样本下的标准误很大，若 $\hat{\beta} = -0.02 \pm 0.03$，算出的 $t_{1/2} \approx 34$ 天在统计上毫无意义；应通过 delta 方法、自助法或滚动窗口给出置信区间，并注意滚动估计只能使用当时可得的历史数据。
- **非同步成交、跳跃与时变波动**：两个标的交易时段不重合、价格跳跃或波动率突变都会污染 AR(1) 残差；高频配对需先对齐时间戳，跳跃频繁的价差应做稳健估计或加入事件过滤。

## Python 验算（纯 numpy）

```python
import numpy as np

def estimate_ou(x, dt=1.0):
    x = np.asarray(x, float)
    lag, dx = x[:-1], np.diff(x)
    alpha, beta = np.linalg.lstsq(np.column_stack([np.ones_like(lag), lag]), dx, rcond=None)[0]
    if not np.isfinite(beta) or not (-1.0 < beta < 0.0):
        return dict(alpha=alpha, beta=beta, phi=1 + beta, mu=np.nan, half_life=np.inf, approx=np.inf)
    phi = 1.0 + beta
    return dict(alpha=alpha, beta=beta, phi=phi, mu=-alpha / beta,
                half_life=-dt * np.log(2) / np.log(phi), approx=-dt * np.log(2) / beta)

def simulate_ou(theta, mu, sigma, n, dt=1.0, rng=None):
    if theta <= 0:
        raise ValueError("theta must be > 0")
    phi = np.exp(-theta * dt)
    eta_sd = sigma * np.sqrt((1 - phi ** 2) / (2 * theta))
    x = np.empty(n); x[0] = mu; eps = rng.standard_normal(n)
    for t in range(1, n):
        x[t] = mu * (1 - phi) + phi * x[t - 1] + eta_sd * eps[t]
    return x

rng = np.random.default_rng(42)
theta, mu, sigma, dt = 0.1, 5.0, 0.4, 1.0
phi = np.exp(-theta * dt)
eta_sd = sigma * np.sqrt((1 - phi ** 2) / (2 * theta))
try:
    simulate_ou(0.0, mu, sigma, 10, dt, rng)
    raise AssertionError("theta <= 0 应被守卫拒绝")
except ValueError:
    pass
x = simulate_ou(theta, mu, sigma, 50000, dt, rng)
var_theory = sigma ** 2 / (2 * theta)
# 容差放宽到 10%，留足有限样本 MC 抽样波动
assert abs(np.var(x) - var_theory) / var_theory < 0.10
# 用真实模拟残差检验创新方差 Var(eta)=sigma^2(1-phi^2)/(2*theta)
resid = x[1:] - mu * (1 - phi) - phi * x[:-1]
assert abs(np.var(resid) - eta_sd ** 2) / eta_sd ** 2 < 0.10
# Marriott-Pope 有限样本负偏：T=200 时估计 beta 均值应比真实 phi-1 更负
betas = [estimate_ou(simulate_ou(theta, mu, sigma, 200, dt, rng), dt)["beta"] for _ in range(400)]
assert np.mean(betas) < phi - 1
# 精确 vs 近似半衰期及误差界，随 |beta| 增大而变差
rels = []
for beta in (-0.05, -0.2, -0.5, -0.8):
    exact = -dt * np.log(2) / np.log(1 + beta); approx = -dt * np.log(2) / beta
    rel = (approx - exact) / exact
    assert 0 <= rel <= abs(beta) / (1 - abs(beta))
    rels.append(rel)
assert all(rels[i] < rels[i + 1] for i in range(len(rels) - 1))
# beta >= 0 与 beta <= -1 无效守卫；滚动窗口无前视
assert np.isinf(estimate_ou(np.exp(np.linspace(0, 3, 100)))["half_life"])
assert np.isinf(estimate_ou(np.array([1., -1., 1., -1., 1., -1.]) * np.arange(1, 7))["half_life"])
series = simulate_ou(theta, mu, sigma, 400, dt, rng)
t, w = 300, 80
perturbed = series.copy(); perturbed[t + 1:] += 100.0
assert estimate_ou(series[t - w + 1:t + 1])["beta"] == estimate_ou(perturbed[t - w + 1:t + 1])["beta"]
fit = estimate_ou(series)
print("beta=", round(fit["beta"], 4), "mu=", round(fit["mu"], 3), "half_life=", round(fit["half_life"], 2),
      "mean_beta_T200=", round(float(np.mean(betas)), 4), "true_beta=", round(phi - 1, 4))
```

## 关联卡片

- [协整检验：Engle-Granger 与 Johansen](cointegration-engle-granger-johansen.md) · [赫斯特指数与方差比检验](hurst-exponent-and-variance-ratio.md) · [随机微积分核心](stochastic-calculus-ito-gbm.md) · [时间序列基础](time-series.md)
