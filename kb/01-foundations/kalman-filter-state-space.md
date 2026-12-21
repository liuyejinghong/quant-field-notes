---
id: found-kalman-filter-state-space
title: "卡尔曼滤波与状态空间模型在动态参数估计中的应用"
domain: 01-foundations
subdomain: filtering
kind: concept
markets: [multi-asset]
tags: [kalman-filter, state-space, dynamic-beta, pairs-trading, filtering]
evidence: peer-reviewed
sources:
  - "stefan-jansen/machine-learning-for-trading (MIT)"
  - "SoYuCry/awesome-quant-interview (MIT)"
  - "Chan, E. P. (2013). *Algorithmic Trading*."
  - "Kalman, R. E. (1960). A New Approach to Linear Filtering and Prediction Problems. Journal of Basic Engineering, 82(1), 35–45. DOI: 10.1115/1.3662552"
updated: 2026-12-21
summary: "卡尔曼滤波将时变对冲比率或潜变量建模为不可观测状态，通过预测—更新两步递推实现无回望窗口、无未来函数的在线最优线性估计。"
---

# 卡尔曼滤波与状态空间模型在动态参数估计中的应用

> **核心判断**：滚动窗口 OLS 存在「窗口长度两难」与旧样本断崖踢出（Ghost Effect）问题；卡尔曼滤波通过状态空间模型把参数 $\beta_t$ 视为连续演化的隐状态，以严格因果的在线递推自然适应市场结构缓变。

## 核心公式与直觉

### 1. 线性高斯状态空间模型（以动态对冲比率为例）

将配对交易的时变截距 $\alpha_t$ 与对冲比率 $\beta_t$ 记为隐状态向量 $\boldsymbol{\theta}_t = [\alpha_t, \beta_t]^\top$，观测值为 $y_t$，回归特征为 $\mathbf{x}_t = [1, x_t]^\top$：

- **状态转移方程（Transition Equation）**：参数随时间做随机游走演化
  $$\boldsymbol{\theta}_t = \boldsymbol{\theta}_{t-1} + \boldsymbol{\omega}_t, \qquad \boldsymbol{\omega}_t \sim \mathcal{N}(\mathbf{0}, \mathbf{Q})$$
- **观测方程（Observation Equation）**：当前价格的线性关系叠加观测噪音
  $$y_t = \mathbf{x}_t^\top \boldsymbol{\theta}_t + \varepsilon_t, \qquad \varepsilon_t \sim \mathcal{N}(0, R)$$

其中 $\mathbf{Q}$（过程噪音协方差）控制参数允许漂移的速度，$R$（观测噪音方差）控制对单步观测残差的容忍度。

### 2. 预测—更新两步递推（Predict & Update）

1. **先验预测（Predict）**：
   $$\hat{\boldsymbol{\theta}}_{t|t-1} = \hat{\boldsymbol{\theta}}_{t-1|t-1}, \qquad \mathbf{P}_{t|t-1} = \mathbf{P}_{t-1|t-1} + \mathbf{Q}$$
2. **新息与卡尔曼增益（Innovation & Kalman Gain）**：
   $$e_t = y_t - \mathbf{x}_t^\top \hat{\boldsymbol{\theta}}_{t|t-1}, \qquad S_t = \mathbf{x}_t^\top \mathbf{P}_{t|t-1}\mathbf{x}_t + R, \qquad \mathbf{K}_t = \frac{\mathbf{P}_{t|t-1}\mathbf{x}_t}{S_t}$$
3. **后验更新（Update）**：
   $$\hat{\boldsymbol{\theta}}_{t|t} = \hat{\boldsymbol{\theta}}_{t|t-1} + \mathbf{K}_t e_t, \qquad \mathbf{P}_{t|t} = (\mathbf{I} - \mathbf{K}_t\mathbf{x}_t^\top)\mathbf{P}_{t|t-1}$$

**直觉**：新息 $e_t$ 就是当前时刻的价差偏离，其预测方差 $S_t$ 天然提供了**标准化 Z-Score**（$z_t = e_t / \sqrt{S_t}$），无需再额外拍脑袋设一个滚动标准差窗口！

### 3. 一般 $F_t,H_t$、Joseph 更新与对数似然

一般线性高斯状态空间允许时变系统矩阵：

$$\boldsymbol{\theta}_t = \mathbf{F}_t\boldsymbol{\theta}_{t-1}+\boldsymbol{\omega}_t,\quad \boldsymbol{\omega}_t\sim\mathcal{N}(\mathbf{0},\mathbf{Q}_t);\qquad y_t=\mathbf{H}_t\boldsymbol{\theta}_t+\varepsilon_t,\quad \varepsilon_t\sim\mathcal{N}(0,R_t)$$

预测与更新分别为 $\hat{\boldsymbol{\theta}}_{t|t-1}=\mathbf{F}_t\hat{\boldsymbol{\theta}}_{t-1|t-1}$、$\mathbf{P}_{t|t-1}=\mathbf{F}_t\mathbf{P}_{t-1|t-1}\mathbf{F}_t^\top+\mathbf{Q}_t$；新息 $v_t=y_t-\mathbf{H}_t\hat{\boldsymbol{\theta}}_{t|t-1}$，新息方差 $S_t=\mathbf{H}_t\mathbf{P}_{t|t-1}\mathbf{H}_t^\top+R_t$，增益 $\mathbf{K}_t=\mathbf{P}_{t|t-1}\mathbf{H}_t^\top S_t^{-1}$，后验 $\hat{\boldsymbol{\theta}}_{t|t}=\hat{\boldsymbol{\theta}}_{t|t-1}+\mathbf{K}_t v_t$。协方差更新优先采用 **Joseph 形式**

$$\mathbf{P}_{t|t}=(\mathbf{I}-\mathbf{K}_t\mathbf{H}_t)\mathbf{P}_{t|t-1}(\mathbf{I}-\mathbf{K}_t\mathbf{H}_t)^\top+\mathbf{K}_t R_t\mathbf{K}_t^\top$$

它在有限精度下保持对称与半正定，优于直接计算 $(\mathbf{I}-\mathbf{K}_t\mathbf{H}_t)\mathbf{P}_{t|t-1}$；标量观测时 $R_t$ 为方差，向量观测则用 $\mathbf{R}_t$。对数似然（向量观测维数 $d_y$）为

$$\ell=-\frac12\sum_t\left[\ln|S_t|+v_t^\top S_t^{-1}v_t+d_y\ln(2\pi)\right]$$

**共同缩放、$R=1$ 归一化与尺度可识别性**：若同时把 $(\mathbf{P}_0,\mathbf{Q}_t,R_t)$ 乘以 $c>0$，则增益 $\mathbf{K}_t$、状态估计 $\hat{\boldsymbol{\theta}}_{t|t}$ 与新息 $v_t$ 均不变，$\mathbf{P}_{t|t-1}$ 与 $S_t$ 同比例乘 $c$；但**对数似然随 $c$ 变化**（$\ln|S_t|$ 平移 $\ln c$，二次项 $v_t^\top S_t^{-1}v_t$ 缩放 $c^{-1}$），不能把不同 $c$ 下的原始对数似然直接比较。未归一化 $v_t/\sqrt{S_t}$ 会乘 $c^{-1/2}$；组合 $v_t/\sqrt{S_t/R_t}$ 在共同缩放下数值不变，但其量纲仍为 $y$、方差为 $R_t$，**不是无量纲量**（仅在 $R=1$ 归一化时数值上等于无量纲的 $v_t/\sqrt{S_t}$）。真正无量纲、方差为 1 的标准化新息是 $z_t=v_t/\sqrt{S_t}$。模型可识别的只是 $\delta=\mathbf{Q}/R$ 等比值，所以比较不同数据尺度或资产时必须注明 $R=1$ 归一化口径，不能把不同 $R$ 下的原始 $z_t$/NIS 直接混比。对固定比值 $\delta$ 的标量观测模型，关于整体尺度 $c$ 最大化似然得 $\hat c=\frac{1}{T}\sum_t \text{NIS}_t^{(0)}$，即**尺度 MLE 使样本平均 $\overline{\text{NIS}}=1$**。

**NIS 白噪诊断**：定义归一化新息平方 $\text{NIS}_t=v_t^\top S_t^{-1}v_t$（标量观测为 $v_t^2/S_t$）。模型设定正确**且 $R_t$ 为真实观测噪音方差**时 $E[\text{NIS}_t]=d_y$（标量 $d_y=1$）且应近似白噪；若 $R_t$ 被错误缩放，NIS 均值会随缩放偏离 1，只有尺度 MLE 会把样本平均 NIS 对齐到 1。应检查均值、自相关、QQ 图与离群尖峰。均值长期偏离 1（标量）或成簇尖峰提示增益/噪音方差失配或遗漏结构；不要把 NIS 当信号直接交易。

**缺失观测**：若 $y_t$ 缺失，只做状态预测（$\hat{\boldsymbol{\theta}}_{t|t}=\hat{\boldsymbol{\theta}}_{t|t-1}$、$\mathbf{P}_{t|t}=\mathbf{P}_{t|t-1}$），跳过更新和该期似然项；下次观测到来时用更大的 $S_t$ 吸收信息。缺失期不能把旧价格当零新息持续更新，否则会人为收缩方差。

## 实战应用

1. **动态对冲比率与价差交易**：
   - 利用 $z_t = e_t / \sqrt{S_t}$ 作为入场信号（如 $|z_t| > 2$ 开仓，回归 0 附近平仓），同时 $\hat{\beta}_{t|t}$ 实时给出下一期对冲手数。
2. **时变因子 Beta 与风格暴露估计**：
   - 在多因子风控或中性化中，用卡尔曼滤波在线跟踪个股对市场或风格因子的动态 Beta，比固定 252 日滚动回归更快捕捉风格切换。
3. **过程/观测噪音比 $\delta$ 校准**：
   - 先固定 $\delta$ 的定义：若取信噪比 $\delta = \mathbf{Q}/R$，在 $R=1$ 归一化下应参数化 $\mathbf{Q}=\delta\mathbf{I}$；若取方差份额 $\delta = \mathbf{Q}/(\mathbf{Q}+R)$（$R=1$ 时即 $\mathbf{Q}/(\mathbf{Q}+1)$），则 $\mathbf{Q}=\frac{\delta}{1-\delta}\mathbf{I}$。实务中在 $[10^{-5}, 10^{-2}]$ 等小值范围用样本内极大似然估计（MLE）或滚动交叉验证确定 $\delta$；$\delta$ 越大，$\beta_t$ 跟随越紧、新息 $e_t$ 越小；$\delta$ 越小，越接近静态全样本回归。两种定义不可混用。
4. **与滚动 OLS 的实战对比**：

| 维度 | 滚动窗口 OLS（如 60 日） | 卡尔曼滤波（Forward Filter） |
|---|---|---|
| **样本权重** | 窗口内等权，第 61 天断崖丢弃 | 指数平滑遗忘，无 Ghost Effect |
| **信号标准化** | 需额外设滚动标准差窗口 | 直接输出预测新息方差 $S_t$ 与 $z_t$ |
| **超参数** | 窗口长度 $W$ | 过程/观测噪音比 $\delta$（需注明 $Q/R$ 或 $Q/(Q+R)$ 口径） |
| **计算复杂度** | 每步矩阵求逆 $O(W)$ | 仅递推更新 $O(d^2)$，极适合在线流式计算 |

## 失效方式与常见误区

- **使用 Kalman Smoother 导致严重未来函数**：`KalmanSmoother` 会利用全样本事后信息 $y_{1:T}$ 反向平滑历史状态；实盘回测**必须只用前向 `KalmanFilter`**（仅依赖 $y_{1:t}$）。
- **超参数 $\mathbf{Q}$ 过大导致「把 Alpha 吸收进状态」**：若把 $\delta$ 调得过大，模型会把原本应该交易的价差偏离 $e_t$ 全部解释成 $\beta_t$ 的瞬间漂移，导致残差 $e_t$ 永远贴近 0、失去盈利空间，本质上退化成追涨杀跌。
- **对异常值（Outlier）敏感**：标准卡尔曼滤波假设观测误差为高斯分布；若某根 K 线出现数据毛刺或闪崩插针，单次巨大新息 $e_t$ 会严重扭曲 $\hat{\beta}_t$，必要时需引入 Huber 鲁棒化或异常值截断门控。
- **可观测回归元带测量误差**：若把带噪声的 $x_t$ 直接当作无误差设计矩阵，会引来变量误差衰减偏误（斜率向 0 偏），状态空间也无法自动修正；应使用工具变量、误差方差建模或联合估计潜在因子与测量方程。
- **非线性与非高斯扩展未检验收敛**：EKF 仅做一阶线性化、UKF 依赖 sigma 点传播，强非线性或厚尾观测下可能发散；需检查 Joseph 协方差正定、NIS 白噪与多初值收敛，必要时回到滤波重采样或直接极大似然。
- **缺失期把旧值当观测**：缺失观测应只预测不更新；用前值填充会制造伪零新息并低估不确定性，使后续仓位与风控过于自信。

## Python 验算（纯 numpy）

固定种子脚本在 2 维状态上验证 Joseph 半正定、$Q=0$ 大扩散先验退化为 OLS、前向无前视、NIS、缺失跳过与 $(P_0,Q,R)$ 共同缩放下的增益/状态估计不变、对数似然随 $c$ 变化与尺度 MLE 使平均 NIS 归一。

```python
import numpy as np
def kf(y, x, F, Q, R, P0, skip=None):
    T, n = len(y), P0.shape[0]
    H = np.column_stack([np.ones(T), x])[:, None, :]
    theta = np.zeros(n); P = P0.copy(); I = np.eye(n)
    th, Ps, Ks, zs, zstds, nis = [], [], [], [], [], []
    ll = 0.0
    for t in range(T):
        theta = F @ theta; P = F @ P @ F.T + Q
        if skip is not None and skip[t]:
            th.append(theta.copy()); Ps.append(P.copy()); continue
        Ht = H[t]; S = (Ht @ P @ Ht.T + R).item(); v = y[t] - (Ht @ theta).item()
        K = P @ Ht.T / S; theta = theta + K[:, 0] * v
        P = (I - K @ Ht) @ P @ (I - K @ Ht).T + (K @ K.T) * R
        th.append(theta.copy()); Ps.append(P.copy()); Ks.append(K.ravel())
        zs.append(v / np.sqrt(S / R))   # 共同缩放不变；量纲为 y、方差为 R（非无量纲）
        zstds.append(v / np.sqrt(S))    # 无量纲标准化新息；尺度 c 下乘 c^{-1/2}
        nis.append(v * v / S)
        ll += -0.5 * (np.log(S) + v * v / S + np.log(2 * np.pi))
    return dict(theta=theta, th=np.array(th), Ps=np.array(Ps), K=np.array(Ks),
                z=np.array(zs), z_std=np.array(zstds), nis=np.array(nis), ll=ll)
rng = np.random.default_rng(123); T = 200; x = rng.normal(size=T)
y = 1.0 + 2.0 * x + rng.normal(size=T); F = np.eye(2)
ols = np.linalg.lstsq(np.column_stack([np.ones(T), x]), y, rcond=None)[0]
r0 = kf(y, x, F, np.zeros((2, 2)), 1.0, 1e8 * np.eye(2))
assert np.allclose(r0['theta'], ols, atol=1e-5)
assert all(np.linalg.eigvalsh(P).min() > -1e-10 for P in r0['Ps'])
assert np.allclose(r0['Ps'], np.transpose(r0['Ps'], (0, 2, 1)), atol=1e-10)
assert 0.6 < r0['nis'].mean() < 1.4
Qd = 0.01 * np.eye(2); r = kf(y, x, F, Qd, 1.0, np.eye(2))
rp = kf(y[:80], x[:80], F, Qd, 1.0, np.eye(2))
assert np.allclose(rp['theta'], r['th'][79]) and np.allclose(rp['Ps'][-1], r['Ps'][79])
c = 4.0; rc = kf(y, x, F, c * Qd, c, c * np.eye(2))
assert np.allclose(r['K'], rc['K']) and np.allclose(r['th'], rc['th'])
assert np.allclose(r['z'], rc['z'])  # v/sqrt(S/R) 不变，但量纲为 y、方差为 R
assert np.allclose(rc['z_std'], r['z_std'] / np.sqrt(c))  # 真正无量纲的 v/sqrt(S)
assert not np.isclose(r['ll'], rc['ll'])
assert np.isclose(rc['ll'], r['ll'] - 0.5 * T * np.log(c)
                  - 0.5 * (1.0 / c - 1.0) * r['nis'].sum())
c_hat = float(r['nis'].mean())
rmle = kf(y, x, F, c_hat * Qd, c_hat, c_hat * np.eye(2))
assert np.isclose(rmle['nis'].mean(), 1.0)
assert rmle['ll'] >= r['ll'] - 1e-9
skip = np.zeros(T, dtype=bool); skip[5] = True
rm = kf(y, x, F, Qd, 1.0, np.eye(2), skip)
assert np.allclose(rm['th'][5], r['th'][4]) and np.isfinite(rm['ll']) and np.isfinite(r['ll'])
print("kalman checks passed")
```

## 关联卡片

- [协整检验：Engle-Granger 与 Johansen](cointegration-engle-granger-johansen.md) · [OU 均值回归与半衰期](ornstein-uhlenbeck-half-life.md) · [时间序列基础](time-series.md) · [在线学习、概念漂移检测与专家聚合：遗忘因子 RLS、FTRL、Hedge 与金融假阳性](online-learning-concept-drift-and-expert-aggregation.md)
