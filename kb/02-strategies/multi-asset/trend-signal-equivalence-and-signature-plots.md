---
id: strat-trend-signal-equivalence-and-signature-plots
title: "趋势信号等价性与 Trend Signature Plot：线性滤波的同一张脸"
domain: 02-strategies
subdomain: multi-asset
kind: concept
markets: [multi-asset, futures]
tags: [trend-following, signal-equivalence, trend-signature-plot, moving-average-crossover, tsmom, linear-filter, cta, diversification]
evidence: peer-reviewed
sources:
  - "Levine, A. & Pedersen, L. H. (2016). Which Trend Is Your Friend? Financial Analysts Journal, 72(3), 51-66. DOI: 10.2469/faj.v72.n3.3"
updated: 2026-12-21
summary: "TSMOM、MACROSS、HP/Kalman/OLS 等线性趋势滤波可精确换算为同一组滞后收益权重，实证交叉回归 R² 81%–86%；把不同写法当独立分散来源会重复计风险预算。"
---

# 趋势信号等价性与 Trend Signature Plot：线性滤波的同一张脸

> **核心判断**：多数经典趋势指标不是彼此独立的新信号，而是同一类线性滤波的不同写法。任意线性趋势信号都能写成过去价格差（收益空间）的加权和；TSMOM 与 MACROSS 等存在精确的一一映射，实证交叉回归 $R^2$ 高达 81%–86%。判断两个趋势模型是否真的分散，先画它们的滞后权重曲线（trend signature plot），而不是数策略名字。

## 1. 一般线性滤波的精确等价性

### 1.1 收益空间与价格空间

把任意线性趋势信号写成过去价格差（即收益空间）的加权和：

$$\text{TSMOM}_t = \sum_{s\ge 1} c_s \left(P_{t-s}-P_{t-s-1}\right)$$

把双均线交叉写成价格空间的滞后权重：

$$\text{MACROSS}_t = \sum_{j\ge 1} \left(w_j^{\text{fast}}-w_j^{\text{slow}}\right) P_{t-j}$$

其中快慢两组权重各自和为 1。两式逐项对比（令 $P_{t-j}$ 的系数相等、$c_0=0$）得到精确映射：

$$w_j^{\text{fast}}-w_j^{\text{slow}} = c_j - c_{j-1} \quad\Longleftrightarrow\quad c_s = \sum_{j=1}^{s}\left(w_j^{\text{fast}}-w_j^{\text{slow}}\right)$$

推导是 telescoping 求和：$\sum_s c_s(P_{t-s}-P_{t-s-1}) = \sum_j (c_j-c_{j-1})P_{t-j}$（边界 $c_0=0$）。因此只要给出快慢均线权重，就能唯一算出等价的收益空间 $c_s$；反过来，任意 $c_s$ 序列也能还原出价格空间权重 $w_j^{\text{fast}}-w_j^{\text{slow}}$。标量缩放不影响信号方向，只改变仓位尺度。

### 1.2 算例：MACROSS(20,260) 换算成收益空间权重

取等权快线 20 日、慢线 260 日：$w_j^{\text{fast}}=1/20$（$j\le 20$），$w_j^{\text{slow}}=1/260$（$j\le 260$）。代入映射得

$$c_s=\begin{cases}\dfrac{3s}{65}, & 1\le s\le 20\\[4pt] 1-\dfrac{s}{260}, & 20<s\le 260\\[4pt] 0, & s>260\end{cases}$$

核对边界：$s=20$ 时 $c_{20}=60/65=12/13$，与 $1-20/260=12/13$ 接上；$s=260$ 时 $c_{260}=0$。换算后的加权平均滞后约 93.3 日，而 TSMOM(260)（$c_s=1/260$，$s\le260$）的加权平均滞后约 130.5 日——二者属于同一线性滤波族，但速度不同，不是完全相同的信号。注意 $c_s$ 的总和取决于尺度归一化：TSMOM(260) 的 $\sum_s c_s=1$；MACROSS(20,260) 的 $\sum_s c_s=120$，而一阶差分 $\sum_j(w_j^{\text{fast}}-w_j^{\text{slow}})=0$，因为它是两条单位权重均线之差、对价格水平没有净暴露。

### 1.3 覆盖哪些经典趋势滤波器

只要信号对历史价格是线性的，就落在上述框架内：HP 滤波（Hodrick–Prescott）、Kalman 滤波（局部线性趋势等价于过去收益的 EWMA 加权）、OLS 趋势回归，以及 TSMOM 与 MACROSS。它们的差别只在 $c_s$ 曲线的形状（快慢、峰值位置、长尾）。

**明确不涵盖非线性效应**：唐奇安/海龟通道突破的阈值判断、信号饱和/截断（如 forecast clip、$\tanh$）、以及任何依赖价格路径或状态的开关，都不能用这组线性权重精确表示。它们可能额外引入非线性凸性或状态切换，但需要单独检验，不能因为“都是趋势”就当作独立收益源。参见 [海龟交易法则](turtle-donchian-breakout.md) 与 [趋势跟踪的凸性引擎](trend-following-convexity-variance-and-signal-saturation.md)。

## 2. Trend Signature Plot：滞后权重曲线

**定义**：把策略信号在各滞后 $s$ 上的权重（收益空间的 $c_s$，或价格空间的 $w_j^{\text{fast}}-w_j^{\text{slow}}$）对滞后阶数作图，得到的曲线就是 trend signature plot。它刻画的是**策略滤波器的形状**：权重集中在短端还是长端、峰值在哪、尾部衰减多快、是否存在反向权重。

**用法**：

- 两个趋势模型若权重曲线几乎重合，它们的信号高度共线，组合在一起不会带来真正的分散化，只会在风险预算里重复计入同一笔趋势暴露。
- 若两条曲线形状不同（例如快规则对慢规则、带负尾部的滤波对单调衰减滤波），才可能提供不同时间尺度上的收益；仍需检验实际相关性。
- 实战上，在把 EWMAC、TSMOM、双均线、HP/Kalman 等加入多策略组合前，先画权重曲线并比较；不要按策略名称或“用了不同指标”来分配风险预算。

**与方差比 signature plot 的区别**：本卡讨论的 trend signature plot 是**策略滞后权重曲线**；[趋势跟踪的凸性引擎](trend-following-convexity-variance-and-signal-saturation.md) §2 中的 signature plot 是资产收益的**多尺度方差** $\sigma^2(\tau)$（等价于方差比 $VR(q)=\sigma^2(q)/\sigma^2(1)$），度量的是价格过程自身的趋势/均值回归持续性。两者一个画“策略怎么加权历史价格”，一个画“资产方差随期限如何变化”，名称相似但对象完全不同，不能混用。

## 3. 实证：1985–2015 年 58 个全球期货与货币远期的交叉回归

Levine & Pedersen (2016, *Financial Analysts Journal* 72(3):51–66, DOI 10.2469/faj.v72.n3.3) 的实证口径：**1985-01 至 2015-04，58 个全球期货与货币远期**（24 个商品、13 个发达市场国债、12 个货币对（远期）、9 个发达市场股指），日频调仓，以超额现金收益计，**无交易成本**，使用符号信号。

**表 1 口径**：MACROSS(3,12)/(8,32)/(32,128) 使用的是**指数加权均线**（EWMA），括号内参数是快慢均线的**质心 COM（天）**，不是简单移动平均的天数，区别于 §1.2 的等权 20/260 教学算例。

| 策略 | 参数 | 夏普比率（费前） |
|---|---|---|
| MACROSS | (3, 12) | 1.01 |
| MACROSS | (8, 32) | 1.06 |
| MACROSS | (32, 128) | 1.33 |
| TSMOM | (22) | 0.97 |
| TSMOM | (66) | 1.20 |
| TSMOM | (260) | 1.45 |

表中六个策略年化收益区间 9.8%–14.2%、年化波动区间 9.7%–10.3%。族内随回看期拉长单调递增，整体各期限表现相近（原文 `performed similarly for all horizons`）；关键是这些策略之间的**交叉回归**：用一个趋势信号解释另一个，$R^2$ 达 **81%–86%**。原文 Table 2 Panel A 显示，在控制 TSMOM 后，MACROSS 对 TSMOM 没有显著的正 alpha；例如 MA(8,32) 的年化 alpha 为 **-1.78%**（$t=-2.41$），即不仅没有增量，还略为负。Panel B 的反方向回归中，TSMOM(66) 与 TSMOM(260) 对 MACROSS 有显著正 alpha（**2.06%**，$t=2.54$；**1.84%**，$t=2.35$）；原文将此解释为两种滤波形状拟合难易的差异，而非策略优劣。

## 4. 实战意义与失效边界

**核心用途**：不要把同一类线性滤波的不同写法误当作独立分散来源。TSMOM、MACROSS、EWMAC、HP/Kalman/OLS 趋势回归在数学上同属线性滞后权重族；实证中 $R^2=81\%\text{–}86\%$ 说明它们的收益高度重叠。组合层应按“速度/滞后权重形状”而不是“指标名字”分配风险预算，并用 [趋势凸性卡](trend-following-convexity-variance-and-signal-saturation.md) 的方差差恒等式理解它们共同的凸性来源。

**失效与边界**：

1. **不涵盖非线性效应**：唐奇安/海龟突破阈值、信号饱和截断、状态切换与路径依赖规则不在线性等价定理内；它们可能提供不同的收益结构，但需要单独验证，不能由本卡推导。
2. **等价不等于完全相同的仓位**：同一滤波族内不同参数的速度与换手不同（如 20/260 加权平均滞后 93.3 日对 TSMOM(260) 的 130.5 日），成本敏感度与容量也不同；不能因为信号高度相关就随意替换。
3. **实证口径限制**：Table 1 的夏普为 1985-01 至 2015-04、58 个全球期货与货币远期、日频调仓、超额现金、**无交易成本**的费前结果，不能当作费后或当前实盘收益；成本会按换手差异重新排序快慢规则。
4. **不要把 trend signature plot 与方差比 signature plot 混同**：前者是策略滞后权重曲线，后者是资产多尺度方差 $\sigma^2(\tau)$；两者回答不同问题。
5. **线性滤波类的等价性不消除趋势策略本身的失效风险**：震荡期按短期方差付费、单日跳空盲区、多年横盘等风险仍然存在，见 [趋势凸性卡](trend-following-convexity-variance-and-signal-saturation.md) 与 [时间序列动量](time-series-momentum.md) 的失效清单。

## 关联卡片

- [时间序列动量（TSMOM / 跨资产趋势跟踪）](time-series-momentum.md)
- [EWMAC 多速度均线差趋势预测](ewmac-trend-forecast.md)
- [海龟交易法则：唐奇安通道突破与 ATR 风险单位](turtle-donchian-breakout.md)
- [趋势跟踪的凸性引擎：方差差恒等式、单日跳空盲区与信号饱和](trend-following-convexity-variance-and-signal-saturation.md)
- [国内商品期货趋势跟踪实证：复权与活跃近月、截面因子与微增择时边界](china-commodity-futures-trend-empirical.md)

> [!CAUTION]
> 仅供学习与研究参考，不构成投资建议。历史样本与费前夏普不代表未来收益。
