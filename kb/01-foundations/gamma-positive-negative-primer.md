---
id: found-gamma-positive-negative-primer
title: "Gamma 入门：从期权希腊字母到做市商正负 Gamma 的三层语义"
domain: 01-foundations
subdomain: derivatives-pricing
kind: concept
markets: [options, equities, multi-asset]
tags: [gamma, delta, options-greeks, dealer-gamma, gamma-exposure, convexity, volatility]
evidence: practitioner
sources:
  - "Abdelmessih, K. (2022-04-27), Moontower on Gamma, https://moontower.ai/blog/moontower-on-gamma"
  - "Abdelmessih, K. (2025-07-16), Using elementary school geometry to explain gamma, https://moontower.substack.com/p/using-elementary-school-geometry"
  - "X posts @lifumq (2026-12-19, https://x.com/lifumq/status/2134102653450010759) and @JuanUS0914 (2026-12-18, https://x.com/JuanUS0914/status/2133923863083819381) — unverified social captures; conceptual illustrations only, specific figures and levels not verified and omitted."
  - "SpotGamma (2026-03-03, rev. 2026-12-01), Gamma Exposure (GEX), https://spotgamma.com/gamma-exposure-gex — methodology note: long calls and long puts are both positive gamma; call-positive/put-negative is an inventory convention."
updated: 2026-12-19
summary: "Gamma 是 Delta 对价格的导数；期权买方 Gamma 恒为正，正负 Gamma 描述头寸曲率或做市商净库存，只决定波动幅度与路径特征，不决定涨跌方向。"
---

# Gamma 入门：从期权希腊字母到做市商正负 Gamma 的三层语义

> **核心判断**：Gamma 不是看涨或看跌的信号，而是 **Delta 对价格的变化率**。必须先分清三层语义：① 单个期权买方的 Gamma 无论 Call 还是 Put 恒为正；② 头寸层面的多头/空头 Gamma 决定曲率盈亏与 Theta 租金；③ 做市商净正/负 Gamma 决定其 Delta 对冲是逆势还是顺势，从而压制或放大波动，但不决定方向。

## 1. 第一层：期权希腊字母 Gamma

### 1.1 定义与符号：Call 与 Put 买方 Gamma 恒为正

- 定义：$\Gamma = \partial \Delta / \partial S = \partial^2 V / \partial S^2$，即标的 $S$ 变动 1 单位时 Delta 的变化量，也是期权价格对 $S$ 的二阶导数（曲率）。
- 在无分红的标准 BSM 欧式框架下，同一 $S,K,T,\sigma$ 的 Call 与 Put 共享同一个 Gamma：
  $$\Gamma = \frac{\phi(d_1)}{S\sigma\sqrt{T}} > 0,\qquad \phi(d_1)=\frac{1}{\sqrt{2\pi}}e^{-d_1^2/2}$$
- 为什么两类期权都是正 Gamma：看涨期权 Delta 随 $S$ 从 0 升向 1，看跌期权 Delta 随 $S$ 从 $-1$ 升向 0，两者对 $S$ 都单调递增，故 $\partial\Delta/\partial S>0$。也可由无分红看涨—看跌平价 $C-P=S-Ke^{-rT}$ 对 $S$ 求二次导数直接得到 $\Gamma_C=\Gamma_P$。
- 结论：**买入 Call 与买入 Put 的 Gamma 都为正（做多 Gamma）；卖出 Call 与卖出 Put 都为负（做空 Gamma）**。Delta 的方向（Call 偏多、Put 偏空）与 Gamma 的符号是两个独立维度；Put 的 Delta 可以为负，但买方 Put 的 Gamma 依然为正。

### 1.2 形态与缩放：平值峰、随 $S/T/\sigma$ 变化

- 平值附近 $|d_1|$ 最小，$\phi(d_1)$ 最大，Gamma 在 ATM 达到峰值，向实值/虚值两翼衰减。
- 平值近似 $\Gamma_{\text{ATM}} \approx 1/(S\sigma\sqrt{2\pi T})$：随 $S$、$\sigma$、$\sqrt{T}$ 增大而下降；期限越短、波动率越低、标的价格越低，每股 Gamma 越大。
- 美元 Gamma：$\Gamma_{\text{USD},1\%}=\Gamma S^2/100$，表示标的变动 1% 时 Delta 名义敞口的变化额。由于 $\Gamma\propto 1/(S\sigma\sqrt{T})$，美元 Gamma $\propto S/(\sigma\sqrt{T})$：对现货 $S$ 线性，对波动率 $\sigma$ 反比，对期限 $T$ 呈平方根反比。
- Moontower（2022、2025）用“速度—加速度—距离”的初等几何解释这一二阶结构：Delta 是速度，Gamma 是加速度，标的变动 $\Delta S$ 类比为时间，期权盈亏类比为位移；位移对时间的二阶项正是 $\frac12\Gamma(\Delta S)^2$。

## 2. 第二层：头寸/策略的多头 Gamma 与空头 Gamma

### 2.1 曲率盈亏与 Theta 租金

对小幅价格变动，把期权价值按 $S$ 做二阶泰勒展开（固定 IV 与时间）：

$$\Delta V \approx \Delta\,\Delta S + \frac12\Gamma(\Delta S)^2$$

Delta 中性头寸 $\Delta=0$ 时，局部盈亏只剩曲率项 $\frac12\Gamma(\Delta S)^2$：无论 $\Delta S>0$ 还是 $\Delta S<0$，多头 Gamma 都赚钱，且盈亏与位移平方成正比；空头 Gamma 则方向相反。几何上，这相当于初速度为零的匀加速运动位移，抛物线三角形面积就是 $\frac12\Gamma(\Delta S)^2$。

代价是 Theta 租金：多头期权每天支付时间价值衰减，局部关系近似为 $\Theta\approx -\frac12\Gamma S^2\sigma_{\text{IV}}^2$（略去无风险利率项）。因此多头 Gamma 不是无成本彩票：只有路径实现方差超过隐含方差、曲率收益覆盖 Theta 租金时才净赚；空头 Gamma 收取 Theta，但承担波动放大与跳空风险。推导与策略细节见 [交易者的期权数学](options-math.md) 与 [Delta 中性 Gamma Scalping](../02-strategies/options-volatility/gamma-scalping.md)。

### 2.2 Moontower BP 算例：20 手 Call

设 20 张 Call，每张乘数 100，单张 Delta 0.50、Gamma 0.12（每股口径）：

- 头寸 Delta：$20\times0.50\times100=1{,}000$ 股；
- 头寸 Gamma：$20\times0.12\times100=240$ 股/美元；
- 标的上涨 \$1：Delta 从 1,000 升到 $1{,}000+240=1{,}240$；
- Delta 中性下的二阶盈亏约 $\frac12\times240\times1^2=120$ 美元；
- 若标的价约 \$28.35，美元 Gamma 约 $240\times28.35^2/100\approx 1{,}929$ 美元（这是每 1% 波动对应的 Delta 名义变化，不是直接盈亏）。

3.5% 上涨时，$\Delta S=0.035\times28.35\approx0.992$，二阶盈亏 $\frac12\times240\times0.992^2\approx 118$ 美元，与 \$120 同量级；真实盈亏还要叠加 Delta 项、Theta 与 Vega 变化。

### 2.3 跨式几何算例：0.20 Gamma、+\$3、\$10 Theta

设 1 张平值跨式（乘数 100），组合 Gamma 0.20（每股口径，按该文示例可视作每腿 0.10 相加），Theta 0.10（原文记作 `0.10 or $10`，每股口径）：

- 头寸 Gamma $=0.20\times100=20$ 股/美元；
- 标的上移 \$3：曲率盈亏 $\frac12\times20\times3^2=90$ 美元；
- Theta 成本 $=0.10\times100=10$ 美元；
- 净盈亏约 \$90-\$10=\$80。

若标的下跌 \$3，曲率项同样为 +\$90，再减 \$10 Theta；方向不影响多头跨式二阶项的符号。但若行情横盘不动，Gamma 项趋近于 0，仍要支付 \$10 Theta 成本。

### 2.4 Gamma/Theta 不是常数：路径依赖与 Vega 残差

上述二阶展开只在微小 $\Delta S$、固定 IV 下成立。真实持仓的 $\Gamma(S,t)$ 随标的移动与时间流逝而变化，$\Theta$ 也随剩余期限与波动率变化；两次再平衡之间价格走了多远、多久触发一次对冲，决定实际累计曲率收益，这就是路径依赖。若隐含波动率同时变化，组合还会产生 Vega 盈亏 $\mathcal{V}\Delta\sigma$，多头 Gamma 即使在 RV 跑赢 IV 时也可能因 IV Crush 亏损；跳空则让离散对冲无法吃满连续路径的 $\frac12\Gamma(\Delta S)^2$。因此多头 Gamma 不是恒定收益机器，必须与对冲频率、交易成本、Theta 和 Vega 一起核算。

## 3. 第三层：做市商净 Gamma（Positive / Long Gamma vs Negative / Short Gamma）

### 3.1 从期权库存到对冲流

做市商逐一承接客户订单后形成带符号净库存 $N_k$（净多/净空张数），组合净 Gamma 为 $\Gamma_{\text{net}}=\sum_k N_k M_k\Gamma_k$。维持 Delta 中性时，价格变动 $\Delta S$ 后需交易约 $-\Gamma_{\text{net}}\Delta S$ 股标的（忽略 Vanna、Charm 与高阶项）。

这里的正负是**做市商净库存的 Gamma 符号**，不是单个期权买方 Gamma 的符号：客户净买期权时，做市商净空 Gamma；客户净卖期权时，做市商净多 Gamma。

### 3.2 四格对冲方向表

| 标的变动 | 做市商净正 Gamma（Long Gamma） | 做市商净负 Gamma（Short Gamma） |
| :--- | :--- | :--- |
| 上涨 $\Delta S>0$ | 净 Delta 变长，需卖出对冲，逆势压涨 | 净 Delta 变短，需买入对冲，顺势追涨 |
| 下跌 $\Delta S<0$ | 净 Delta 变短，需买入对冲，逆势托底 | 净 Delta 变长，需卖出对冲，顺势杀跌 |
| 波动特征 | 高卖低买，压制波动、均值回归与钉扎 | 追涨杀跌，放大波动、强化趋势 |

**关键限定**：Gamma 只决定波动幅度与路径特征（震荡/钉扎 vs 趋势/加速），**不决定涨跌方向**。正 Gamma 做市商在下跌时买入，只是缓冲跌幅，不等于看涨；负 Gamma 做市商在上涨时追买，也会放大上涨，不等于看跌。

### 3.3 三个常见误区

1. **符号混淆**：把“买 Put”等同于“负 Gamma”。买入 Put 的 Delta 为负，但 Gamma 为正（与同条件 Call 相同）；卖出 Put 才是负 Gamma。把看空方向的 Delta 误当成负 Gamma 是最常见的符号错误。
2. **方向混淆**：把“负 Gamma”等同于“看跌”。做市商净负 Gamma 时，价格上涨触发追买、下跌触发追卖，放大的是双向波动，不预测方向；真正偏空的是负的 Delta 敞口，而不是 Gamma 的符号。
3. **口径混淆**：把“Call 正 GEX、Put 负 GEX”当成期权数学。公开 OI 口径里的正负号只是“客户卖 Call、买 Put”的库存符号假设；从期权本身看，做多 Call 与做多 Put 的 Gamma 都为正，做空两者都为负（SpotGamma 方法论也明确区分这一点）。

### 3.4 社媒示例与来源边界

2026-12 的 X 帖（`@lifumq`、`@JuanUS0914`）用“涨买跌卖/压波动 vs 放大波动/Gamma 不定方向”解释做市商正负 Gamma 对冲。本卡只采用这些概念性表达，并注明其属于未核验社媒内容；社媒中出现的具体机构点位、名义规模、结算占比等数字均未经一手核验，本卡一律省略，不将其当作事实或实证依据。

## 4. 误区与失效边界

1. **把 Gamma 当方向信号**：Gamma 的正负只描述曲率与对冲反馈方向，不包含上涨或下跌预测；用 Gamma 符号直接做多空择时，等于把波动率状态误读为方向信号。
2. **忽略库存符号假设**：公开 OI 无法区分做市商净多空，用朴素 Call 正/ Put 负推算的 Gamma 墙或翻转点，在散户追涨买 Call、0DTE 双向流或客户结构变化时可能整体反号；真实库存需带方向 Open-Close 或专有模型，详见 [期权做市商持仓识别](../04-execution-microstructure/dealer-inventory-identification-gex-vanna-charm.md)。
3. **把局部二阶公式外推到跳空**：跳空、IV Crush、美式提前行权等都会让实际对冲与盈亏偏离；1:1 跨式也未必严格 Delta 中性（偏斜、利率与股息都会留下残差）。
4. **忽视对冲带宽与跨期净额**：真实交易台不会每跳必对冲，可能在容忍带内延迟或择时；跨到期、跨产品与其他期权对冲也会抵消单一合约的 Gamma 流。钉扎与压波动是概率倾向，不是必然结果。
5. **把算例当成普适常数**：Moontower 的 BP 与跨式算例只针对特定合约和标的，不能外推到其他行权价、期限或波动率环境；Gamma/Theta 随 $S,T,\sigma$ 持续变化。
6. **用未核验社媒数字做交易依据**：社媒点位与机构持仓传闻无法复现，只能作为概念说明，不能替代带方向库存数据与独立验证。

## 关联卡片

- [交易者的期权数学](options-math.md)
- [Delta 中性 Gamma Scalping：已实现波动率 vs 隐含波动率套利](../02-strategies/options-volatility/gamma-scalping.md)
- [期权做市商持仓识别：Total OI 启发式、Signed Open-Close 与 GEX / Vanna / Charm 实证边界](../04-execution-microstructure/dealer-inventory-identification-gex-vanna-charm.md)
- [宏观日历与期权结构事件：Pre-FOMC 漂移衰减、CPI/NFP 波动率塌缩与 OpEx 钉扎](../02-strategies/multi-asset/macro-calendar-fomc-cpi-opex.md)
- [趋势跟踪 vs 期权 Gamma 凸性：Delta 复制、理论基石与测量周期](../02-strategies/options-volatility/trend-following-vs-options-gamma-convexity.md)
- [中国期权 Gamma Scalping 与做市商对冲：兴证短样本、50ETF 证据与商品期权缺口](../02-strategies/options-volatility/china-options-gamma-scalping-and-dealer-hedging.md)
