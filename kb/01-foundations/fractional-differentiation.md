---
id: found-fractional-differentiation
title: "分数阶差分：在平稳性与历史记忆之间寻找平衡"
domain: 01-foundations
subdomain: afml
kind: concept
markets: [multi-asset]
tags: [afml, fractional-differentiation, stationarity, memory, feature-engineering]
evidence: peer-reviewed
sources:
  - "López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley (Ch. 5)."
  - "Hosking, J. R. M. (1981). Fractional differencing. Biometrika, 68(1), 165–176. DOI: 10.1093/biomet/68.1.165"
  - "Granger, C. W. J. & Joyeux, R. (1980). An Introduction to Long-Memory Time Series Models and Fractional Differencing. Journal of Time Series Analysis, 1(1), 15–29. DOI: 10.1111/j.1467-9892.1980.tb00297.x"
  - "Dickey, D. A. & Fuller, W. A. (1979). Distribution of the Estimators for Autoregressive Time Series with a Unit Root. JASA, 74(366), 427–431. DOI: 10.1080/01621459.1979.10482531"
  - "Said, S. E., & Dickey, D. A. (1984). Testing for unit roots in autoregressive-moving average models of unknown order. Biometrika, 71(3), 599–607. DOI: 10.1093/biomet/71.3.599"
  - "stefan-jansen/machine-learning-for-trading (MIT)"
updated: 2026-12-21
summary: "传统一阶整数差分虽能使价格序列平稳，却彻底抹去了长期支撑阻力与趋势记忆；固定窗口分数阶差分通过寻找最小平稳阶数 d*，同时保留最大历史记忆。"
---

# 分数阶差分：在平稳性与历史记忆之间寻找平衡

> **核心判断**：机器学习模型需要平稳特征（Stationarity）才能泛化，但传统一阶差分（收益率 $\Delta p_t$）是 0 记忆的；分数阶差分（FracDiff）在 $d \in (0, 1)$ 之间寻找刚好通过 ADF 平稳性检验的最小阶数 $d^*$，以最小的内存损失换取平稳性。

## 核心公式与直觉

### 1. 滞后算子展开与分数阶差分权重

定义滞后算子 $B$（$B^k X_t = X_{t-k}$）。对任意实数阶 $d \in [0, 1]$，利用广义二项式定理展开 $(1 - B)^d$：

$$(1 - B)^d = \sum_{k=0}^{\infty} \omega_k B^k, \qquad \omega_k = (-1)^k \binom{d}{k}$$

权重满足简洁的递推关系（$\omega_0 = 1$）与 Gamma 闭式：

$$\omega_k = -\omega_{k-1} \frac{d - k + 1}{k} = (-1)^k \binom{d}{k} = \frac{\Gamma(k-d)}{\Gamma(-d)\,\Gamma(k+1)} \quad (k\ge 1),$$

当 $k$ 较大时由 Stirling 近似得到渐近衰减

$$|\omega_k| \sim \frac{k^{-d-1}}{|\Gamma(-d)|},$$

即权重不是指数截断，而是按幂律缓慢衰减；$d\in(0,1)$ 时 $k\ge1$ 的权重全为负、$\omega_0=1$。Hosking（1981）与 Granger–Joyeux（1980）的分数差分/ARFIMA 文献给出了这一长期记忆参数化的理论基础。

- 当 $d = 0$：$\omega_0 = 1$，其余为 0，即原始非平稳价格序列（100% 记忆，0 平稳）；Gamma 闭式在 $d=0$ 出现极点，应直接用递推边界或恒等映射。
- 当 $d = 1$：$\omega_0 = 1, \omega_1 = -1$，其余为 0，即一阶差分/收益率（0 记忆，完全平稳）；Gamma 闭式同样在 $d=1$ 有极点。
- 当 $0 < d < 1$：$k\ge 1$ 的权重全为负、按幂律缓慢衰减（符号不交替；仅 $d>1$ 才出现正负号变化），既消除了单位根漂移，又保留了对历史价格水平的长记忆（例如 $d^* \approx 0.3\text{--}0.4$ 时，与原始价格的相关性仍可高达 0.90 以上）。

### 2. 固定宽度窗口法（FFD: Fixed-Width Window FracDiff）

扩展窗口法会随时间 $t$ 增长导致起点权重漂移；López de Prado 在 *AFML* 中推荐 **FFD**：设定权重截断阈值 $\tau$（如 $10^{-5}$），只保留满足 $|\omega_k| \ge \tau$ 的前 $L$ 项并固定窗口长度：

$$\tilde{X}_t^{(d)} = \sum_{k=0}^{L-1} \omega_k X_{t-k}$$

这保证了所有样本点都在完全一致的滤波器下生成，避免引入时变漂移。展开窗口对每个 $t$ 使用全部历史 $k=0,\dots,t$，样本越靠后权重越多、有效滤波器随 $t$ 改变，早期样本与后期样本不可比；FFD 则用同一组 $L$ 个权重，并丢弃前 $L-1$ 个预热期样本。实现时有三个对齐细节：

1. **权重顺序**：`w[k]` 对应滞后 $k$，计算 $\tilde X_t$ 时应把 `w[::-1]` 与升序窗口 `X[t-L+1:t+1]` 做点积，等价于 $\sum_k w_k X_{t-k}$；顺序反了会得到错误相位。
2. **截断阈值 $\tau$**：只保留 $|w_k|\ge\tau$ 的项决定窗口长度 $L$。理论上 $(1-1)^d=0$，但有限截断后 $\sum_{k=0}^{L-1}w_k\ne0$（对 $d\in(0,1)$ 为正且随 $L$ 增大趋近于 0），因此常数价格水平 $c$ 会残留 $c\sum w_k$ 的泄漏；阈值越高（$\tau$ 越大，$L$ 越小、截断越激进）偏差越大。
3. **因果性与预热**：输出 $\tilde X_t$ 只依赖 $t$ 及之前的观测；前 $L-1$ 个样本没有完整窗口，必须设为缺失并在训练/测试中剔除，不能补零或回填。

## 实战应用

1. **只在训练集内寻找最小平稳阶数 $d^*$**：
   - 在训练集内从 $d = 0.05$ 到 $1.0$ 以步长 $0.05$ 扫描 FFD 序列，对每个 $d$ 运行 ADF 单位根检验（Dickey–Fuller 1979；含滞后增广项的 ADF 见 Said–Dickey 1984；滞后阶数按 AIC/BIC 或残差白噪选择，临界值查标准 ADF 表）。
   - 选取刚跨过显著性临界值的最小 $d^*$（典型金融对数价格序列 $\ln P_t$ 的 $d^* \in [0.25, 0.45]$）。扫描前还应检查各 $d$ 下的截断权重和 $\sum w_k$，避免把截断泄漏造成的假平稳误选为 $d^*$。不要选择恰好卡在边界上的点：应检查相邻 $d$ 的 ADF 统计量是否形成稳定平台，以及改变滞后阶数后 $d^*$ 是否大幅漂移；把选定 $d^*$ 固定应用到验证/测试期，避免用未来样本选择 $d^*$ 或用测试集反复扫描。
2. **多尺度特征输入**：
   - 不要用单一 $d^*$ 替换所有特征；可在同一套特征中同时保留一阶收益率（$d=1$，捕捉短期冲击）与最小平稳分数阶差分（$d=d^*$，捕捉价格所处的相对历史水位）。
3. **先取对数再做 FFD**：
   - 对价格序列应先取 $\ln P_t$ 再做分数阶差分，消除指数级名义价格膨胀导致的异方差影响。
4. **FFD 权重计算参考实现（AFML 标准算法）**：
   ```python
   import numpy as np
   def get_weights_ffd(d: float, thres: float = 1e-5) -> np.ndarray:
       w = [1.0]
       k = 1
       while True:
           w_k = -w[-1] / k * (d - k + 1)
           if abs(w_k) < thres:
               break
           w.append(w_k)
           k += 1
       # 返回反转顺序：w[::-1] 与升序窗口 X[t-L+1:t+1] 直接点积
       return np.array(w[::-1]).reshape(-1, 1)
   ```
   将返回的权重向量（已反转为最新滞后 $k=0$ 在末尾，与升序窗口 `X[t-L+1:t+1]` 直接点积）与对数价格滑动窗口做点积，即可得到严格因果、无未来函数的 FFD 特征序列。注意两段代码的权重顺序约定不同：此处 `get_weights_ffd` 返回 `w[::-1]`，而下方验算区的 `ffd_weights` 返回原始顺序 `w[k]` 对应滞后 $k$，由 `ffd` 内部再取 `w[::-1]` 与升序窗口点积。

## 失效方式与常见误区

- **使用全样本或测试集来搜索最优 $d^*$**：如果在包含样本外数据的全序列上找 $d^*$ 会造成未来信息泄露；$d^*$ 必须在样本内（或训练集）确定并固定应用到样本外，且多次扫描 $d$ 网格本身也是多重检验，需要检查平台与样本外稳定性。
- **使用扩展窗口法（Expanding Window）导致早期样本失真**：序列开头有效记忆长度不足、滤波器随 $t$ 改变，统计分布与后期样本不可比；FFD 必须丢弃前 $L-1$ 个预热期（Burn-in）样本，不能把不完整窗口的结果混入训练。
- **忽略截断阈值 $\tau$ 与 $\sum w_k\ne0$ 的偏差**：阈值取得过大（$\tau$ 越大、$L$ 越小、截断越激进）虽然窗口短、计算快，但有限权重和的泄漏会把价格水平直接带入特征；**截断 FFD 残留大量水平成分时，标准 ADF 临界值会制造假平稳**。例如对纯随机游走在 $\tau=10^{-4}$ 下取 $d=0.05$，截断权重和仍约 $0.72$，ADF 会给出看似显著的负 $t$ 值，把 $d^*$ 误选到网格下界；应比较不同 $\tau$ 下权重和、窗口长度与下游模型稳定性，避免窗口长度随样本漂移。
- **把 $d$ 与 Hurst 或长期记忆参数混为一谈**：分数阶差分阶数 $d$ 控制 $(1-B)^d$ 滤波器，Hurst 指数 $H$ 刻画时间序列标度律，两者不是同一参数，也不能互相直接换算（常见关系式依赖具体分数高斯噪声设定，不能无条件套用）。
- **对已平稳收益率再做分数阶差分**：收益率（$d=1$）通常已平稳，再差分只会过度去除记忆并放大噪声；应先检验平稳性，且注意 $d$ 接近 0 时权重几乎不衰减，窗口过长易受数值截断与样本末端效应影响。
- **以为 FFD 能自动产生 Alpha**：分数阶差分只是「更保真的特征预处理」，它把价格水平信息合法地喂给树模型或线性模型，但若价格本身没有可预测结构，模型依然不会凭空盈利。

## Python 验算（纯 numpy/stdlib）

```python
import numpy as np
from math import gamma
def ffd_weights(d, thres=1e-5):
    w, k = [1.0], 1
    while True:
        wk = -w[-1] * (d - k + 1) / k
        if abs(wk) < thres:
            break
        w.append(wk); k += 1
    return np.array(w)  # 原始顺序：w[k] 对应 X_{t-k}（与上文 get_weights_ffd 的 w[::-1] 约定相反）
def ffd(x, d, thres=1e-5):
    x = np.asarray(x, float); w = ffd_weights(d, thres); L = len(w)
    if len(x) < L:
        raise ValueError(f"len(x)={len(x)} < L={L}")
    out = np.full(len(x), np.nan)
    for t in range(L - 1, len(x)):
        out[t] = np.dot(w[::-1], x[t - L + 1:t + 1])
    return out, w
def adf_tstat(x, lags=1):
    x = np.asarray(x, float); rows, y = [], []
    for t in range(lags + 1, len(x)):
        rows.append([1.0, x[t - 1]] + [x[t - i] - x[t - i - 1] for i in range(1, lags + 1)])
        y.append(x[t] - x[t - 1])
    X, y = np.array(rows), np.array(y)
    coef = np.linalg.lstsq(X, y, rcond=None)[0]
    res = y - X @ coef; s2 = res @ res / (len(y) - X.shape[1])
    cov = s2 * np.linalg.inv(X.T @ X)
    return coef[1] / np.sqrt(cov[1, 1])
def select_d(train, grid, t_crit):
    stats = []
    for d in grid:
        f, _ = ffd(train, d, 1e-4); v = np.isfinite(f)
        stats.append(adf_tstat(f[v]) if v.sum() > 50 else np.nan)
    hit = [d for d, s in zip(grid, stats) if s < t_crit]
    return (hit[0] if hit else np.nan), stats
# 权重闭式、渐近衰减与 d=0/1 边界
for d in (0.1, 0.4, 0.5):
    w = ffd_weights(d, 1e-8)
    for k in (1, 2, 5):
        assert abs(w[k] - gamma(k - d) / (gamma(-d) * gamma(k + 1))) < 1e-12
    k = 100
    assert abs(abs(w[k]) * abs(gamma(-d)) * k ** (d + 1) - 1) < 0.02
x = np.arange(10, dtype=float) ** 2; f0, w0 = ffd(x, 0.0); f1, w1 = ffd(x, 1.0)
assert np.allclose(f0, x) and np.allclose(f1[1:], np.diff(x)) and len(w0) == 1 and len(w1) == 2
try:
    ffd(np.zeros(5), 0.5, 1e-5)
    raise AssertionError("len(x) < L 应被拒绝")
except ValueError:
    pass
# 截断窗口的权重和不为 0，且随阈值收紧而减小；预热期是 NaN
sums = [ffd_weights(0.3, th).sum() for th in (1e-2, 1e-4, 1e-6)]
assert all(s > 0 for s in sums) and sums[0] > sums[1] > sums[2]
x_const = np.arange(1000, dtype=float)
y, w = ffd(x_const, 0.3, 1e-4)
L = len(w)
assert L < len(x_const)
assert np.isnan(y[:L - 1]).all()
assert len(y[L - 1:]) > 0 and np.isfinite(y[L - 1:]).all()
# 训练集 ADF 网格：演示截断泄漏陷阱（t_crit 为演示门限，实际应查标准 ADF 临界值）
rng = np.random.default_rng(11); train = np.cumsum(rng.standard_normal(1500))  # 纯随机游走对数价格
grid = np.round(np.arange(0.05, 1.01, 0.05), 2)
d_star, stats = select_d(train, grid, t_crit=-2.9)
w_leak = ffd_weights(0.05, 1e-4)
# 陷阱警示：截断 FFD 残留大量水平成分时，标准 ADF 临界值会制造假平稳
assert d_star == 0.05 and w_leak.sum() > 0.7 and stats[0] < -2.9 and len(w_leak) < len(train)
assert stats[-1] < -10
# 无前视：修改 t 之后的数据不改变 t 及之前的 FFD 输出；显式保证比较区间非空且有限
x = rng.standard_normal(400); x2 = x.copy(); x2[250:] += 10.0
fx, fx2 = ffd(x, 0.4, 1e-3)[0], ffd(x2, 0.4, 1e-3)[0]
L_la = len(ffd_weights(0.4, 1e-3))
seg_a, seg_b = fx[100:250], fx2[100:250]
assert L_la < 100 and len(seg_a) > 0
assert np.isfinite(seg_a).all() and np.isfinite(seg_b).all()
assert np.allclose(seg_a, seg_b)
print("d*=", d_star, "leak_sum=", round(float(w_leak.sum()), 3),
      "weight_sums=", [round(float(s), 4) for s in sums], "ADF(d=1)=", round(float(stats[-1]), 2))
```

## 关联卡片

- [协整检验：Engle-Granger 与 Johansen](cointegration-engle-granger-johansen.md) · [三栏位标签与元标签](triple-barrier-and-meta-labeling.md) · [特征重要性 MDI/MDA/SFI](feature-importance-mdi-mda-sfi.md) · [机器学习基础](machine-learning.md)
