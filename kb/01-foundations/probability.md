---
id: found-probability
title: "交易者的概率论"
domain: 01-foundations
subdomain: probability
kind: concept
markets: [multi-asset]
tags: [foundations, math, probability, bayesian-inference, fat-tails, expected-value, tail-dependence]
evidence: peer-reviewed
sources:
  - "Taleb, N. N. (2020). Statistical Consequences of Fat Tails. STEM Academic Press."
  - "Cont, R. (2001). Empirical properties of asset returns: stylized facts and statistical issues. Quantitative Finance."
  - "Harvey, C. R., & Liu, Y. (2015). Backtesting. Journal of Portfolio Management."
updated: 2026-12-10
summary: "交易是在厚尾、非遍历且相关系数随时坍缩的环境中反复下注；理解贝叶斯基准率、净期望值、幂律尾指数与危机尾部相关性，才能避免把假阳性当优势、把高斯分布当风控。"
---

# 交易者的概率论

> **核心判断**：金融市场既不服从正态分布，也不满足静态独立同分布；交易者真正需要的概率论不是课本里的抛硬币，而是**贝叶斯假阳性过滤、净期望与几何复利的区分、厚尾极值度量以及危机下的相关性突变**。

## 核心概率工具与量化公式

### 1. 贝叶斯定理与研究基准率（Base-Rate Fallacy）

$$P(H_1 \mid \text{Pass}) = \frac{P(\text{Pass} \mid H_1)\,P(H_1)}{P(\text{Pass} \mid H_1)\,P(H_1) + P(\text{Pass} \mid H_0)\,(1 - P(H_1))}$$

在量化研究中，绝大多数候选想法没有真实超额收益（先验基准率 $P(H_1)$ 常只有 $2\%\text{--}5\%$）。设检验功效 $P(\text{Pass} \mid H_1) = 0.80$、显著性水平 $\alpha = P(\text{Pass} \mid H_0) = 0.05$，当 $P(H_1) = 0.05$ 时：

$$P(H_1 \mid \text{Pass}) = \frac{0.80 \times 0.05}{0.80 \times 0.05 + 0.05 \times 0.95} = \frac{0.04}{0.0875} \approx 45.7\%$$

即便你的单次回测检验完全合规，**超过一半「通过检验」的策略依然是假阳性**；若基准率降至 $1\%$，后验真优势概率仅剩 $13.9\%$。这正是为什么强经济逻辑先验比暴力挖因子更有价值。

### 2. 期望值、盈亏比与非遍历性（算术均值 vs 几何增长）

单笔交易的净期望值为 $\mathbb{E}[\text{PnL}] = \sum_i p_i x_i - c$（$c$ 为手续费 + 滑点 + 资金费）。但复利账户遵循**乘法遍历性破缺**：单期算术期望为正并不保证长期几何财富增长。按泰勒展开，连续复利增长率近似为：

$$g \approx \mu - \frac{1}{2}\sigma^2$$

例如：某高波动赌注 50% 概率 $+50\%$、50% 概率 $-40\%$，算术期望 $\mu = +5\%$ 看似诱人，但几何增长率 $\sqrt{1.5 \times 0.6} - 1 = \sqrt{0.9} - 1 = -5.13\%$，长期重复必归零。**波动率拖累（Volatility Drag）是概率论给杠杆交易者的第一条铁律**。

### 3. 波动率时间缩放与厚尾幂律

在 i.i.d. 有限方差假设下，标准差按平方根律缩放：$\sigma_{\text{ann}} = \sigma_{\text{daily}}\sqrt{252}$（加密全天候市场为 $\sqrt{365}$）。但实证资产收益普遍具有**厚尾（Leptokurtic）与幂律尾部**：

$$P(|r| > x) \sim C \cdot x^{-\alpha}, \qquad \alpha \in [2.5, 4.0]$$

| 分布模型 | 典型尾部特征 | $5\sigma$ 单日事件频率 | 对交易风控的直接含义 |
|---|---|---|---|
| **高斯正态分布** | 峰度 $= 3$，指数级衰减 | 约每 $13{,}900$ 年一次 | 严重低估崩盘（1987 年标普 $-20\%$ 为 $>20\sigma$） |
| **Student-t ($\nu = 3\text{--}5$)** | 幂律厚尾，峰度极大或无穷 | 约每 $1\text{--}5$ 年一次 | 更贴近股指、商品与加密资产实证分布 |
| **混合跳跃分布（Jump-Diffusion）** | 常规小波动 + 突发跳空 | 由跳跃强度 $\lambda$ 主导 | 适合期权定价、隔夜风险与强平连锁建模 |

### 4. 线性相关性与尾部相依（Tail Dependence）

皮尔逊相关系数 $\rho = \text{Cov}(X, Y)/(\sigma_X \sigma_Y)$ 只刻画均值附近的线性关系。在流动性危机中，原本 $\rho \approx 0.2$ 的不同资产会因共同去杠杆（Margin Call）在左下尾瞬间跳向 $\rho \to 0.8\text{--}0.95$。衡量极端共振必须使用**下尾相依系数**：

$$\lambda_L = \lim_{u \to 0^+} P\!\left(F_Y(Y) \le u \;\middle|\; F_X(X) \le u\right)$$

高斯 Copula 的 $\lambda_L \equiv 0$（假设极端崩盘彼此独立），这是 2008 年次贷危机与多次量化多因子踩踏中风控集体失灵的数学根源；实务应采用 Student-t Copula 或历史压力期条件相关矩阵。

## 贝叶斯假发现率快速测算

```python
def posterior_true_edge(prior_true, power=0.80, alpha=0.05, n_trials=1):
    """估算在尝试 n_trials 个变体后，通过显著性门槛的策略确实有优势的后验概率。"""
    effective_alpha = 1.0 - (1.0 - alpha) ** n_trials
    num = prior_true * power
    den = num + (1.0 - prior_true) * effective_alpha
    return num / den
```

## 失效方式与反面证据

1. **用高胜率掩盖负偏度尾部破产**：胜率 $92\%$、每次赚 $1\%$、但 $8\%$ 概率亏 $20\%$ 的策略，期望值为 $0.92 - 1.60 = -0.68\%$；在 30 笔样本内极可能「连续赚钱」，使交易者误判真实分布并持续加杠杆，直到一次尾部事件清零。
2. **用高斯 VaR 做杠杆上限**：在 $\alpha \approx 3$ 的厚尾市场（尤其是加密山寨币与商品期货）用正态 99% VaR 分配保证金，一次 $8\sigma$ 闪崩即可击穿 5 倍于 VaR 的缓冲垫，引发连环强平。
3. **误把样本内条件概率当成无条件稳态概率**：在牛市样本中统计「回撤 $5\%$ 后反弹概率 $75\%$」，实际暗含了「处于流动性宽松牛市」的条件；一旦宏观体制切换，条件概率坍缩至 $<35\%$。
4. **忽略样本相关性滥用 $\sqrt{T}$ 缩放**：对具有强正自相关（趋势）或强负自相关（反转）的策略，简单把日夏普乘以 $\sqrt{252}$ 会系统性高估或低估年化波动与年化夏普达 $20\%\text{--}50\%$。

## 关联卡片

- [交易者的统计学](statistics.md)
- [极值理论与 Copula](extreme-value-theory-and-copulas.md)
- [波动率拖累与杠杆衰减](../05-risk-portfolio/volatility-drag-and-leverage-decay.md)
- [相关性崩溃与分散化失效](../05-risk-portfolio/correlation-breakdown-and-diversification.md)
- [VaR、CVaR 与压力测试](../05-risk-portfolio/var-cvar-and-stress-testing.md)
- [凯利公式与仓位管理](../05-risk-portfolio/kelly-criterion.md)
