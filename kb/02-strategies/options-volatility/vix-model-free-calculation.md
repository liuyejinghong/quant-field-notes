---
id: strat-vix-model-free-calculation
title: "CBOE 无模型 VIX 指数计算与方差互换复制"
domain: 02-strategies
subdomain: options-volatility
kind: concept
markets: [options, equities]
tags: [vix, variance-swap, model-free, implied-volatility, replication]
evidence: peer-reviewed
sources:
  - "CBOE (2019). *The CBOE Volatility Index — VIX White Paper*."
  - "Demeterfi, K., Derman, E., Kamal, M., & Zou, J. (1999). More Than You Ever Wanted to Know About Volatility Swaps."
  - "Carr, P. & Madan, D. (1998). Towards a Theory of Volatility Trading."
updated: 2026-12-11
summary: "VIX 并非某一个平值期权的隐含波动率，而是利用全行权价虚值期权以 1/K^2 加权静态复制 30 天方差互换的无模型隐含方差平方根。"
---

# CBOE 无模型 VIX 指数计算与方差互换复制

> **核心判断**：CBOE VIX 指数完全脱离了 Black-Scholes 恒定波动率假设，通过将全市场虚值 Call 与虚值 Put 按 $1/K^2$ 权重加总，静态复制出一份 30 天期「对数收益方差互换」的公允报价。

## 核心公式与直觉

### 1. 静态复制方差的数学基础（Carr-Madan 定理）

任何二阶可微的到期收益函数 $f(S_T)$ 都可以用债券、期货及全行权价的虚值期权静态复制。对于方差互换所需的对数合约 $f(S_T) = \ln(S_T/F)$：

$$\frac{2}{T}\mathbb{E}^{\mathbb{Q}}\left[\ln\frac{F}{S_T}\right] = \frac{2 e^{rT}}{T}\left(\int_0^F \frac{P(K)}{K^2}\,\mathrm{d}K + \int_F^\infty \frac{C(K)}{K^2}\,\mathrm{d}K\right)$$

**为什么权重是 $1/K^2$？**
因为期权的 Dollar Gamma 为 $\frac{1}{2} \Gamma S^2$，在固定名义本金下要使组合在所有价格水平上的方差敞口保持恒定（即 $\Gamma(K) \cdot K^2 = \text{const}$），就必须按 $1/K^2$ 的比例配置不同行权价的期权。深度虚值 Put（$K$ 较小）因此获得比虚值 Call 更高的权重，使 VIX 天然对左尾暴跌极度敏感。

### 2. CBOE 离散化计算公式

对于近月（$T_1$）与次近月（$T_2$）两个到期日，分别计算无模型隐含方差 $\sigma_1^2$ 与 $\sigma_2^2$：

$$\sigma^2 = \frac{2}{T}\sum_i \frac{\Delta K_i}{K_i^2} e^{RT} Q(K_i) - \frac{1}{T}\left[\frac{F}{K_0} - 1\right]^2$$

其中：
- $F$ 为由平值附近 Call-Put 平价反推的远期指数水平；$K_0$ 为低于 $F$ 的最近行权价。
- $Q(K_i)$ 为对应行权价虚值期权（$K_i < K_0$ 取 Put，$K_i > K_0$ 取 Call，$K_i = K_0$ 取均值）的买卖中间价；遇到连续两个行权价买价为零时截断停止累加。
- 随后按时间权重线性插值到恒定 30 天窗口（$N_{30} = 43200$ 分钟，$N_{365} = 525600$ 分钟）：
  $$\text{VIX} = 100 \times \sqrt{\left\{T_1\sigma_1^2\left[\frac{N_{T_2} - N_{30}}{N_{T_2} - N_{T_1}}\right] + T_2\sigma_2^2\left[\frac{N_{30} - N_{T_1}}{N_{T_2} - N_{T_1}}\right]\right\} \times \frac{N_{365}}{N_{30}}}$$

## 实战应用

1. **理解 VIX 与 ATM IV 的差异**：
   - 当左尾偏度（Skew）急剧陡峭时，即便 ATM 期权隐含波动率变动不大，虚值 Put 涨价也会显著推高 VIX。
2. **VIX 期货基差与复制对冲**：
   - VIX 期货结算价格等于到期时点由 SPX 期权篮子算出的 VIX，但 **VIX 本身不可直接交易**，且 VIX 期货价格受预期方差与凸性调整（Convexity Adjustment）影响，通常呈现 Contango 结构（见 [VIX 期货基差](vix-futures-basis.md)）。
3. **离散度与方差溢价基准**：
   - 将 VIX 平方与 SPX 30 天实际已实现方差对比，即可精确度量市场隐含方差风险溢价（VRP = $\sigma_{\text{VIX}}^2 - \text{RV}^2$）。
4. **无模型算法实现要点（复现 CBOE 白皮书）**：
   - **利率 $R$ 选择**：分别对应近月与次近月到期日的美国国债零息收益率（CMT 曲线三次样条插值），不能直接用单一隔夜利率代替。
   - **远期价格 $F$ 确定**：寻找 Call 与 Put 中间价差值 $|C - P|$ 最小的行权价 $K^*$，计算 $F = K^* + e^{RT}(C(K^*) - P(K^*))$。
   - **虚值篮子截断**：从 $K_0$ 分别向低行权价（Put）和高行权价（Call）遍历，一旦遇到**连续两个行权价 Bid = 0** 立即停止，后续哪怕有报价也不再计入，避免深度虚值噪音污染。

## 失效方式与常见误区

- **把 VIX 当成可线性对冲的标的**：VIX 是平方根量纲（波动率），而期权篮子复制的是方差（$\sigma^2$）；用 VIX 期货直接对冲方差互换会引入 Jensen 不等式凸性偏差（$\mathbb{E}[\sqrt{\sigma^2}] < \sqrt{\mathbb{E}[\sigma^2]}$）。
- **低估极端行情下的截断误差与流动性失真**：当市场闪崩或行权价离散网格不够密时，虚值 Put 买价为零截断规则及买卖价差扩大可能导致指数瞬时跳变或被操纵。
- **忽略跳跃风险对静态复制的破坏**：Carr-Madan 方差复制在连续扩散假设下精确成立，但存在大幅价格跳跃时，复制组合与真实对数收益方差之间会出现三阶矩以上的高阶残差。
- **混淆 VIX 现货与 VIX 期货（UX1/UX2）**：现货 VIX 暴涨时，远月期货往往反应更温和；直接拿现货 VIX 历史均值回归规律去交易 VIX 期货或反向 ETF，会忽视展期损耗（Roll Yield）带来的巨大长期偏差。
- **忽略周末与节假日日历效应**：CBOE 公式按精确分钟数计算 $T$，而市场实际波动集中在交易时段，导致周五尾盘与周一早盘的 VIX 读数存在结构性日历偏移。

## 关联卡片

- [趋势跟踪的凸性引擎：裸跨式与方差差恒等式](../multi-asset/trend-following-convexity-variance-and-signal-saturation.md)
- [VIX 期货基差](vix-futures-basis.md)
- [波动率风险溢价](volatility-risk-premium.md)
- [波动率偏度与尾部保护](options-skew-and-tail-hedging.md)
- [随机微积分核心](../../01-foundations/stochastic-calculus-ito-gbm.md)
- [GARCH 与 HAR-RV](../../01-foundations/garch-and-har-rv-volatility.md)
