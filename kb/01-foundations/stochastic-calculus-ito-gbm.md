---
id: found-stochastic-calculus-ito-gbm
title: "随机微积分核心：布朗运动、伊藤引理与几何布朗运动 GBM"
domain: 01-foundations
subdomain: stochastic
kind: concept
markets: [multi-asset]
tags: [stochastic-calculus, brownian-motion, ito-lemma, gbm, volatility-drag]
evidence: peer-reviewed
sources:
  - "SoYuCry/awesome-quant-interview (MIT)"
  - "Shreve, S. E. (2004). *Stochastic Calculus for Finance II: Continuous-Time Models*."
updated: 2026-12-10
summary: "伊藤引理因布朗运动的非零二次变差产生额外的二阶凸性项，这既是几何布朗运动对数收益产生波动率拖拽的根源，也是期权 Gamma 定价的数学基石。"
---

# 随机微积分核心：布朗运动、伊藤引理与几何布朗运动 GBM

> **核心判断**：普通微积分的链式法则会丢掉随机过程的二阶项；由于标准布朗运动 $W_t$ 的二次变差满足 $(\mathrm{d}W_t)^2 = \mathrm{d}t$，伊藤引理多出的 $\frac{1}{2}\sigma^2 S^2 f_{SS}\,\mathrm{d}t$ 项直接决定了复利几何增长率与期权 Gamma-Theta 权衡。

## 核心公式与直觉

### 1. 标准布朗运动与二次变差（Quadratic Variation）

标准布朗运动 $W_t$ 满足：$W_0 = 0$、独立增量、$W_t - W_s \sim \mathcal{N}(0, t-s)$ 且路径几乎处处连续但处处不可微。其核心乘法规则为：

$$(\mathrm{d}W_t)^2 = \mathrm{d}t, \qquad \mathrm{d}W_t \cdot \mathrm{d}t = 0, \qquad (\mathrm{d}t)^2 = 0$$

直觉：布朗运动在 $\Delta t$ 内的振幅量级是 $\sqrt{\Delta t}$，因此它的平方恰好与时间步长 $\Delta t$ 同阶，不能像光滑函数那样在泰勒展开中被忽略。

### 2. 伊藤引理（Itô's Lemma）

设资产价格 $S_t$ 服从伊藤过程 $\mathrm{d}S_t = \mu(S_t, t)\,\mathrm{d}t + \sigma(S_t, t)\,\mathrm{d}W_t$，则任意二阶连续可微函数 $f(S_t, t)$ 的微分为：

$$\mathrm{d}f(S_t, t) = \left(\frac{\partial f}{\partial t} + \mu\frac{\partial f}{\partial S} + \frac{1}{2}\sigma^2\frac{\partial^2 f}{\partial S^2}\right)\mathrm{d}t + \sigma\frac{\partial f}{\partial S}\,\mathrm{d}W_t$$

### 3. 几何布朗运动（GBM）与波动率拖拽（Volatility Drag）

在资产定价中最常用的 GBM 模型 $\mathrm{d}S_t = \mu S_t\,\mathrm{d}t + \sigma S_t\,\mathrm{d}W_t$ 中，令 $f(S_t) = \ln S_t$，由 $\frac{\partial f}{\partial S} = \frac{1}{S}$、$\frac{\partial^2 f}{\partial S^2} = -\frac{1}{S^2}$ 代入伊藤引理得：

$$\mathrm{d}(\ln S_t) = \left(\mu - \frac{1}{2}\sigma^2\right)\mathrm{d}t + \sigma\,\mathrm{d}W_t \implies S_T = S_0 \exp\left[\left(\mu - \frac{1}{2}\sigma^2\right)T + \sigma W_T\right]$$

这里 $-\frac{1}{2}\sigma^2$ 就是著名的**波动率拖拽（方差税）**：算术期望收益率为 $\mu$，但长期复利对数增长率只有 $\mu - \frac{1}{2}\sigma^2$。

## 实战应用

1. **杠杆 ETF 与仓位上限直觉**：
   - 若将杠杆放大 $L$ 倍，收益率为 $L\mu$ 而波动率变为 $L\sigma$，长期几何增长率为 $L\mu - \frac{1}{2}L^2\sigma^2$。对其求导可得连续时间下的最优杠杆（凯利公式）：$L^* = \mu/\sigma^2$。
2. **衍生品定价与 Delta-Gamma 对冲**：
   - 把期权价格 $V(S,t)$ 代入伊藤引理即得 Black-Scholes PDE 的 $\frac{1}{2}\sigma^2 S^2 \Gamma$ 项，解释了为什么多头 Gamma 必须支付 Theta（见 [Gamma Scalping](../02-strategies/options-volatility/gamma-scalping.md)）。
3. **蒙特卡洛路径模拟**：
   - 离散化模拟价格时应直接模拟对数价格 $\ln S_{t+\Delta t} = \ln S_t + (\mu - \frac{1}{2}\sigma^2)\Delta t + \sigma\sqrt{\Delta t} Z$（精确解），而非简单的 Euler 离散 $S_{t+\Delta t} = S_t(1 + \mu\Delta t + \sigma\sqrt{\Delta t} Z)$，后者在较大步长下会产生正偏或负值风险。
4. **数值示例：波动率拖拽如何吃掉高波动资产收益**：
   - 设某高波动标的在两年内交替出现 $+50\%$ 和 $-50\%$ 收益：算术平均收益率为 $\frac{+50\% - 50\%}{2} = 0\%$，但实际复利净值为 $1 \times 1.5 \times 0.5 = 0.75$（累计亏损 $25\%$）。
   - 用公式验证：离散标准差 $\sigma \approx 0.50$，年化波动率拖拽 $\frac{1}{2}\sigma^2 \approx 12.5\%$，两年累计复合拖累约 $25\%$。这解释了为什么控制回撤与降低组合方差本身就是复利 Alpha。

## 失效方式与常见误区

- **把真实市场当成 GBM（恒定波动率 + 无跳跃）**：真实金融序列具有波动率聚集、肥尾与跳跃，GBM 严重低估极端回撤和深度虚值期权价格。
- **混淆算术平均收益与几何复利收益**：回测中只看日均算术收益 $\mu$ 而不扣除 $\frac{1}{2}\sigma^2$，在高波动策略（尤其是加杠杆后）会严重高估长期复利净值。
- **忘记伊藤等距与鞅性质适用条件**：无风险中性测度 $\mathbb{Q}$ 下的漂移率是 $r$ 而非真实物理测度 $\mathbb{P}$ 下的 $\mu$；不能直接用历史平均收益 $\mu$ 去给期权定价。
- **离散化步长过大引发的模拟偏差**：在路径依赖衍生品（如障碍期权）蒙特卡洛定价中，若时间步长 $\Delta t$ 过粗，离散路径可能跨过障碍位而未被记录，造成系统性高估或低估（需做 Brownian Bridge 连续监测修正）。
- **忽视相关布朗运动矩阵的正定性**：多资产模拟中若手写协方差矩阵未做 Cholesky 分解检查，数值误差可能导致非正定报错。

## 关联卡片

- [OU 均值回归与半衰期](ornstein-uhlenbeck-half-life.md)
- [Gamma Scalping](../02-strategies/options-volatility/gamma-scalping.md)
- [交易者的期权数学](options-math.md)
- [极值理论与 Copula](extreme-value-theory-and-copulas.md)
- [CBOE 无模型 VIX 计算](../02-strategies/options-volatility/vix-model-free-calculation.md)

> [!TIP]
> 在连续时间金融推导中，只要看到非线性收益函数 $f(S_t)$（如期权、杠杆 ETF 或 AMM LP 头寸），第一反应就是展开二阶泰勒项并保留 $(\mathrm{d}W_t)^2 = \mathrm{d}t$。
