---
id: risk-volatility-drag-and-leverage-decay
title: "波动率拖累 Volatility Drag、杠杆 ETF 复利损耗与路径依赖数学"
domain: 05-risk-portfolio
subdomain: leverage
kind: concept
markets: [equities, crypto-perp, multi-asset]
tags: [volatility-drag, leverage-decay, compounding, kelly, path-dependence]
evidence: peer-reviewed
sources:
  - "Edward O. Thorp (2006), The Kelly Criterion in Blackjack, Sports Betting, and the Stock Market"
  - "Cheng & Madhavan (2009), The Dynamics of Leveraged and Inverse Exchange-Traded Funds"
  - "Robert Carver (2015), Systematic Trading"
updated: 2026-12-10
summary: "几何复利增长率等于算术收益减去一半方差（g ≈ μ - σ²/2）；加 L 倍杠杆会使方差放大 L² 倍，导致高波动震荡市下必然出现复利侵蚀。"
---

# 波动率拖累 Volatility Drag、杠杆 ETF 复利损耗与路径依赖数学

> **核心判断**：投资者的真实财富增长取决于**几何平均收益**而非算术平均收益；加 $L$ 倍杠杆只把期望收益放大 $L$ 倍，却把方差拖累放大 $L^2$ 倍——在震荡市中，即使标的最终回到原点，高倍杠杆组合也会因为**每日再平衡的复利损耗（Volatility Drag）** 而严重缩水。

---

## 1. 波动率拖累的连续时间数学

设资产价格服从几何布朗运动 $\frac{dS_t}{S_t} = \mu\, dt + \sigma\, dW_t$，由伊藤引理（Itô's Lemma）可得对数财富的期望增长率 $g$：

$$g = \mathbb{E}\left[\frac{1}{T}\ln\frac{S_T}{S_0}\right] = \mu - \frac{1}{2}\sigma^2$$

其中 $\frac{1}{2}\sigma^2$ 即为**波动率拖累（Variance Drain / Volatility Drag）**。

若对组合施加固定杠杆倍数 $L$（每日按净值再平衡维持 $L$ 倍名义敞口），则杠杆后的对数增长率为：

$$g(L) = L\mu - \frac{1}{2}L^2\sigma^2$$

- **最优增长杠杆（连续凯利解）**：对 $g(L)$ 求导并令其为 0，得 $L^* = \frac{\mu}{\sigma^2} = \frac{\text{Sharpe}}{\sigma}$。
- **破产与负复利边界**：当 $L > 2 L^* = \frac{2\mu}{\sigma^2}$ 时，$g(L) < 0$——即便策略拥有正的算术期望收益 $\mu > 0$，长期复利依然必然亏光。

---

## 2. 杠杆 ETF 与路径依赖损耗（Beta Slippage）

以 $L$ 倍日度再平衡杠杆 ETF（如 3x 纳指 ETF、2x 半导体 ETF）或固定杠杆永续合约定投为例：

- **离散两日震荡实例**：标的先涨 $+10\%$、次日跌 $-9.09\%$，标的净值回到 $1.10 \times 0.9091 = 1.000$（不亏不赚）。
- **3x 杠杆组合**：首日 $+30\%$（净值 $1.30$）、次日 $-27.27\%$（净值 $1.30 \times 0.7273 = 0.9455$），净亏损 **$-5.45\%$**！
- **多期精确公式**：
  $$\frac{E_T}{E_0} = \left(\frac{S_T}{S_0}\right)^L \cdot \exp\left( -\frac{1}{2} L(L-1)\sigma^2 T \right)$$
  可见当 $L > 1$（或反向杠杆 $L < 0$）时，只要市场存在波动 $\sigma^2 > 0$，相对基准 $L$ 次方的衰减项 $\exp(-\frac{1}{2}L(L-1)\sigma^2 T)$ 严格小于 1，且**持仓时间 $T$ 越长、波动率 $\sigma$ 越高，损耗呈指数级扩大**。

---

## 3. 工程取舍与适用场景

| 场景 | 正确做法 | 常见误区 |
| :--- | :--- | :--- |
| **策略仓位缩放** | 采用**半凯利（Half-Kelly，$0.5 L^*$）**或波动率目标（$\sigma_{\text{target}}$ 随 $\sigma_t$ 动态缩放） | 在高波动期维持固定高名义杠杆 $L$ |
| **单边低波趋势 vs 高波震荡** | 仅在趋势明朗且实现了**波动率控制**时短中期持有杠杆工具 | 长期死拿 3x 杠杆 ETF 或高倍定投“等解套” |
| **多策略杠杆叠加** | 用实盘净方差 $\sigma_p^2$（含策略间相关性）核对 $L\mu_p - \frac{1}{2}L^2\sigma_p^2$ | 按回测算术年化收益线性外推翻倍收益 |

---

## 4. 失效方式与局限边界

1. **厚尾与跳空修正**：$\mu - \frac{1}{2}\sigma^2$ 仅在连续扩散（高斯）假设下成立；真实市场存在负偏度（$S < 0$）与高峰度（$K > 3$）跳空，实际拖累远大于 $\frac{1}{2}L^2\sigma^2$，且单日跌幅超过 $1/L$ 时固定杠杆组合直接爆仓归零。
2. **融资成本与资金费率叠加**：公式中的 $\mu$ 必须扣除 $(L-1)r_{\text{borrow}}$（借贷利息或永续多头资金费率）；在高利率或高正资金费率环境下，即使标的横盘低波，杠杆持仓也会被融资成本持续放血。

---

## 关联卡片

- [凯利公式（以及为什么不该用全凯利）](kelly-criterion.md)
- [回撤与崩盘：回撤数学与恢复代价](drawdown-circuit-breakers-and-exit.md)
- [期货与永续合约保证金仓位计算：名义杠杆、维持保证金缓冲与跨币种联合保证金](futures-and-margin-sizing.md)
- [仓位管理](kelly-criterion.md)
