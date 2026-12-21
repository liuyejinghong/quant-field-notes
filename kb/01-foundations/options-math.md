---
id: found-options-math
title: "交易者的期权数学"
domain: 01-foundations
subdomain: derivatives-pricing
kind: concept
markets: [multi-asset, options]
tags: [foundations, math, options-math, black-scholes, greeks, implied-volatility, gamma-theta]
evidence: peer-reviewed
sources:
  - "Hull, J. C. (2022). Options, Futures, and Other Derivatives (11th ed.). Pearson."
  - "Natenberg, S. (2014). Option Volatility and Pricing (2nd ed.). McGraw-Hill."
  - "Sinclair, E. (2020). Positional Option Trading. Wiley."
  - "Ofek, E., Richardson, M., & Whitelaw, R. F. (2004). Limited Arbitrage and Short Sales Restrictions: Evidence from the Options Markets. Journal of Financial Economics."
  - "Cremers, M., & Weinbaum, D. (2010). Deviations from Put-Call Parity and Stock Return Predictability. Journal of Financial and Quantitative Analysis."
  - "van Binsbergen, J. H., Diamond, W. F., & Grotteria, M. (2022). Risk-Free Interest Rates. Journal of Financial Economics."
updated: 2026-12-11
summary: "期权本质是对未来已实现波动率与分布偏度的定价合约；掌握看涨看跌平价、Black-Scholes 希腊字母及 Gamma-Theta 动态对冲盈亏方程，才能把波动率差价转化为稳定策略。"
---

# 交易者的期权数学

> **核心判断**：期权不是「带杠杆的方向赌具」，而是对**波动率（二阶矩）与尾部偏度（三四阶矩）** 进行显式定价的非线性合约；理解隐含波动率（IV）与已实现波动率（RV）的差价如何通过 Gamma–Theta 方程结算，是所有期权量化策略的数学根基。

## 核心定价与平价关系

### 1. 到期收益与无套利看涨–看跌平价

对行权价 $K$、剩余到期时间 $T$（年化）、无风险利率 $r$、连续分红率 $q$ 的欧式期权，到期收益为 $C_T = \max(S_T - K, 0)$ 与 $P_T = \max(K - S_T, 0)$。不依赖任何价格分布模型，仅靠无套利即可推出**看涨–看跌平价（Put-Call Parity）**：

$$C - P = S e^{-qT} - K e^{-rT}$$

任何偏离平价超过双边交易成本与融券/借贷利率的报价，都构成无风险盒式/转换套利（Conversion/Reversal）；同时它保证了同执行价、同到期日的欧式 Call 与 Put 必须共享相同的隐含波动率与 Gamma/Vega。

- **美式期权不等式与平价套利的真实摩擦墙**：对允许提前行权、含离散现金股息现值 $D$ 的美式股票期权，平价退化为区间边界 $S_0 - D - K \le C_{\text{Am}} - P_{\text{Am}} \le S_0 - K e^{-rT}$。实盘中绝大多数看似“打破看涨–看跌平价”的个股报价**并非免费捡钱**：Ofek, Richardson & Whitelaw（2004，*JFE*）证明平价偏离高度不对称，主要反映高难度融券标的高昂的借券费（Rebate Rate Spread）与提前行权风险；Cremers & Weinbaum（2010，*JFQA*）则发现控制融券限制后，同执行价 Call–Put 隐含波动率之差（IV Spread）仍显著预测未来个股收益（见 [期权到现货的信息扩散](../02-strategies/options-volatility/option-to-stock-information-diffusion.md)）。
- **箱式价差（Box Spread）与市场隐含无风险利率**：组合同到期日、两个执行价 $K_1 < K_2$ 的欧式合成多头与合成空头（$(C_{K_1}-P_{K_1})-(C_{K_2}-P_{K_2}) = (K_2 - K_1)e^{-rT}$）可剥离现货方向，直接锁定无便利收益（Convenience Yield）污染的市场隐含无风险利率（van Binsbergen, Diamond & Grotteria, 2022, *JFE*）；但美式期权严禁照搬该结构（存在提前指派断腿爆仓风险，见 [期权行权、指派与箱式融资边界](../04-execution-microstructure/options-exercise-assignment-pin-risk-and-settlement.md)）。

### 2. Black–Scholes–Merton（BSM）定价框架

假设标的服从几何布朗运动 $\mathrm{d}S_t = (r-q)S_t\,\mathrm{d}t + \sigma S_t\,\mathrm{d}W_t$ 且可无摩擦连续 Delta 对冲，欧式看涨期权理论价格为：

$$C = S e^{-qT}\Phi(d_1) - K e^{-rT}\Phi(d_2), \qquad d_1 = \frac{\ln(S/K) + (r - q + \frac{1}{2}\sigma^2)T}{\sigma\sqrt{T}}, \quad d_2 = d_1 - \sigma\sqrt{T}$$

关键洞察：标的期望收益率 $\mu$ **完全不出现在定价公式中**（风险中性定价）；公式中唯一不可直接观测的参数是波动率 $\sigma$。由市场报价反解出的 $\sigma_{\text{IV}}$ 即**隐含波动率**，它不仅是市场对未来 RV 的预期，更叠加了供需失衡与尾部恐慌溢价。

### 3. 希腊字母与 Gamma–Theta 动态盈亏方程

| 希腊字母 | 数学定义 | 平值（ATM）近似量级 | 核心交易含义与风险边界 |
|---|---|---|---|
| **Delta ($\Delta$)** | $\partial V / \partial S$ | Call $\approx +0.5$，Put $\approx -0.5$ | 一阶方向敞口与等效标的股数；也是近似到期实值概率 |
| **Gamma ($\Gamma$)** | $\partial^2 V / \partial S^2$ | $\approx \frac{1}{S\sigma\sqrt{2\pi T}}$（临近到期趋无穷） | Delta 随标的变动的曲率；多头 Gamma 受益于大波动 |
| **Vega ($\mathcal{V}$)** | $\partial V / \partial \sigma$ | $\approx 0.4\,S\sqrt{T}$（按 1% IV 计乘 $0.01$） | 隐含波动率上升 1% 的盈亏；期限越长 Vega 越大 |
| **Theta ($\Theta$)** | $\partial V / \partial t$ | $\approx -\frac{1}{2}\Gamma S^2 \sigma_{\text{IV}}^2$ | 时间流逝成本；ATM 期权临近到期衰减呈 $1/\sqrt{T}$ 加速 |
| **Vanna / Volga** | $\frac{\partial \Delta}{\partial \sigma}$ / $\frac{\partial \mathcal{V}}{\partial \sigma}$ | 虚值翼部显著放大 | 标的价格与 IV 联动及波动率凸性（Vol-of-Vol）风险；精确闭式与符号陷阱见 [动态对冲的影子希腊字母](../02-strategies/options-volatility/dynamic-hedging-shadow-greeks-and-rv-estimators.md) |

对一个完成 Delta 中性对冲的期权头寸，按泰勒展开并在小步长 $\Delta t$ 内忽略利率项，其瞬时盈亏满足期权交易最核心的 **Gamma–Theta 盈亏方程**：

$$\Delta \text{PnL}_{\text{hedged}} \approx \frac{1}{2}\Gamma S^2 \left[\left(\frac{\Delta S}{S}\right)^2 - \sigma_{\text{IV}}^2 \Delta t\right] + \mathcal{V}\,\Delta \sigma_{\text{IV}}$$

- **做多波动率（Long Gamma）**：只有当标的实际日内方差 $(\Delta S/S)^2$ 持续高于隐含方差 $\sigma_{\text{IV}}^2\Delta t$ 时，高频 Delta 再平衡的「低买高卖」才能赚回每日支付的 Theta 租金；
- **做空波动率（Short Gamma / VRP）**：赚取 $\sigma_{\text{IV}}^2 - \sigma_{\text{RV}}^2$ 的长期结构性正溢价，但暴露于极端跳空与隐含波动率飙升的双重负凸性打击。

## 快速 BSM 与希腊字母计算片段

```python
import math
from scipy.stats import norm

def bsm_call_greeks(S, K, T, r, sigma):
    """计算无分红欧式 Call 价格及核心希腊字母（Theta 为每日衰减，Vega 为每 1% IV）。"""
    sqrt_t = math.sqrt(T)
    d1 = (math.log(S / K) + (r + 0.5 * sigma * sigma) * T) / (sigma * sqrt_t)
    d2 = d1 - sigma * sqrt_t
    pdf_d1 = norm.pdf(d1)
    price = S * norm.cdf(d1) - K * math.exp(-r * T) * norm.cdf(d2)
    delta = norm.cdf(d1)
    gamma = pdf_d1 / (S * sigma * sqrt_t)
    vega = S * pdf_d1 * sqrt_t * 0.01
    theta_daily = (-(S * pdf_d1 * sigma) / (2 * sqrt_t) - r * K * math.exp(-r * T) * norm.cdf(d2)) / 365.0
    return {"price": price, "delta": delta, "gamma": gamma, "vega": vega, "theta_1d": theta_daily}
```

## 失效方式与反面证据

1. **把 BSM 恒定波动率与正态分布当真**：真实市场存在显著的**波动率微笑与偏斜（Volatility Skew）**（股指虚值 Put 的 IV 常比 ATM 高出 $5\text{--}15$ 个波动率点），且存在隔夜跳空与厚尾；按单一常数 $\sigma$ 评估卖方尾部风险会低估破产概率数个数量级。
2. **忽略对冲频率与交易成本摩擦**：连续 Delta 对冲在现实中不存在。若对冲太频繁，标的滑点与手续费会吃光全部 Gamma 利润；若对冲太稀疏，单次大幅跳空会造成无法挽回的**路径依赖离散对冲误差**（尤其在到期前 7 天内的 Pin Risk 区域）。
3. **误判加密币本位反向期权（Inverse Options）的非线性凸性**：在 Deribit 等平台，BTC/ETH 期权以币本位保证金计价与结算，币价暴跌时保证金美元价值同步缩水，导致实际 Delta 与强平风险远高于线性 U 本位 BSM 模型的直觉估算。
4. **忽略高阶希腊字母（Vanna / Charm）的隐蔽爆仓**：看似 Delta=0、Vega 适中的宽跨式或日历价差组合，在现货暴跌伴随 IV 飙升时，Vanna 效应会使原本中性的 Delta 瞬间偏向负值，叠加到期前 Charm 衰减引发保证金追缴与被动斩仓。

## 关联卡片

- [随机微积分核心：伊藤引理与 GBM](stochastic-calculus-ito-gbm.md)
- [随机波动率模型（Heston / SABR）数值陷阱与 QuantLib 核心定价架构](stochastic-volatility-heston-sabr-and-quantlib.md)
- [波动率风险溢价（VRP）](../02-strategies/options-volatility/volatility-risk-premium.md)
- [Gamma Scalping 动态对冲](../02-strategies/options-volatility/gamma-scalping.md)
- [期权偏度与尾部对冲](../02-strategies/options-volatility/options-skew-and-tail-hedging.md)
- [加密币本位反向期权](../02-strategies/options-volatility/crypto-inverse-options.md)
- [期权到现货的信息扩散](../02-strategies/options-volatility/option-to-stock-information-diffusion.md)
- [期权行权、指派、Pin Risk 与箱式融资边界](../04-execution-microstructure/options-exercise-assignment-pin-risk-and-settlement.md)
- [CBOE 无模型 VIX 计算](../02-strategies/options-volatility/vix-model-free-calculation.md)
- [动态对冲的影子希腊字母与 RV 估计器](../02-strategies/options-volatility/dynamic-hedging-shadow-greeks-and-rv-estimators.md)
- [可转债套利与慢速资本](../02-strategies/multi-asset/convertible-bond-arbitrage-and-slow-moving-capital.md)
