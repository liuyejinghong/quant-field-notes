---
id: strat-vol-term-structure-events-shadow-theta-and-futures-gamma
title: "波动率期限结构：事件方差清洗、Shadow Theta 与期货期权 h²"
domain: 02-strategies
subdomain: options-volatility
kind: concept
markets: [options, equities, futures]
tags: [options-volatility, term-structure, event-variance, earnings, shadow-theta, calendar-spread, futures-options, gamma, variance-time]
evidence: practitioner
sources:
  - "Abdelmessih, K. (2025-02-06), How an option trader extracts earnings from a vol term structure, Moontower Meta, https://moontowermeta.com/how-an-option-trader-extracts-earnings-from-a-vol-term-structure/"
  - "Abdelmessih, K. (2025-04-13), The inverted term structure trap, Moontower Meta, https://moontowermeta.com/the-inverted-term-structure-trap/"
  - "Abdelmessih, K. (2025-09-11), Shadow theta, Moontower Meta, https://moontowermeta.com/shadow-theta/"
  - "Abdelmessih, K. (2026-03-14), Oil options and the raw gamma paradox, Moontower Meta, https://moontowermeta.com/oil-options-and-the-raw-gamma-paradox/"
  - "Abdelmessih, K. (2026-11-29), Vol affects the strike, not the payoff, Moontower Meta, https://moontowermeta.com/vol-affects-the-strike-not-the-payoff/"
updated: "2026-12-19"
summary: "期限结构的扭曲常是事件方差、方差时间口径与跨期对冲比率的投影：先剥离事件并统一波动率口径，再把远月 Gamma 按 h² 缩放到近月空间。"
---

# 波动率期限结构：事件方差清洗、Shadow Theta 与期货期权 h²

> **核心判断**：期限结构上的“扭曲”多数是**事件方差、方差时间口径与跨合约对冲比率**的投影，而不是独立可交易的形状信号。先清洗事件、统一波动率口径，再谈相对价值；商品期货期权的每个到期对应不同远期标的，跨期 Gamma 必须按 $h^2$ 缩放到近月价格变动空间。以下数值来自作者单一快照、风格化模拟或短样本股票/商品数据，均属从业者口径（`practitioner`），非同行评审实证。

## 1. 事件方差清洗与曲面体检

方差在时间上可加、波动率不可加（基础远期方差公式见 [波动率曲面、远期方差与做市商 Gamma 流向](vol-surface-rv-forward-vol-vvix-and-dealer-flows.md)，此处不重复推导）。应用时先把事件日从“常规日”中分离。

### 1.1 40 个交易日的事件方差算例

设某标的常规日波动 1.5%、到期前 40 个交易日、期权 IV 为 36%、财报落在第 35 个交易日（即 39 个常规日 + 1 个事件日）。先用交易员近似把日波动折年化：

$$1.5\%\times 16\approx 24\%$$

这里的 **16 是 $\sqrt{251}$ 的交易员近似**（$\sqrt{251}\approx 15.843$，若按 $\sqrt{256}=16$ 则工作日口径不同），不是精确恒等式；它只用于快速量级估算。令事件日年化波动率为 $X$：

$$0.36^2\times 40 = 0.24^2\times 39 + X^2\times 1$$

$$X^2=5.184-2.2464=2.9376\implies X=\sqrt{2.9376}=1.7139\approx 171\%$$

把年化事件波动率换回单日波动率：

$$171\%/16\approx 10.7\%,\qquad 0.8\times 10.7\%\approx 8.6\%$$

其中乘 0.8 是把日标准差换成 straddle 的均值绝对偏差近似。事件仅占 1/40 天的权重，却贡献

$$\frac{2.9376}{0.36^2\times 40}=\frac{2.9376}{5.184}\approx 56.7\%\approx 57\%$$

的总方差。这解释了两个反直觉现象：财报前的 Theta 比线性模型更低，IV 会随事件临近逐日爬升；而很远之后的财报因被大量常规日稀释，在长期限期权中几乎看不见。多个已知事件（FOMC、CPI、非农、财报）同时存在时可按方差叠加；若财报日在到期日之后，它会被**下一到期**捕获，不应塞进当前到期。

### 1.2 NVDA 单一快照：用人工事件赔付熨平曲线

2025-01-17 收盘的 NVDA 0.50 Delta IV 期限结构呈现明显尖峰：2025-02-28 到期相对前一周 IV 跳升约 10 个 vol 点，对应约 80% 的 1 周远期波动率。已知财报日为 2025-02-26，因此 2/28 到期集中承载了财报事件方差。作者用试算事件 straddle 的方式观察曲线：

- 假设财报日波动 **6.5%**：2/28 的尖峰被基本熨平，期限曲线回到较平滑的上升形态；
- 假设 **5%**：2/28 相对显得偏贵（事件方差被高估）；
- 假设 **8%**：2/28 显得偏便宜（事件方差被低估）。

同快照中还有次要扭曲：1/31 到期本身是繁忙宏观周（通胀数据、失业金申请与 FOMC），剥离事件后同样会影响相邻到期；6 月与 9 月到期各有较小凸起，因为 5 月与 8 月的财报落在到期日之后，被下一到期捕获。2/21 与 3/21 之间在调整财报后对应约 51.5% 的净远期波动率，但大部分“价值”来自 2/21 的便宜而非 3/21 的贵。

**边界**：6.5% 是作者用曲线平滑度人工试出的近似，不是市场共识或可观测真值；5%/8% 的相反结论正是敏感性证明。快照还受盘口 lean/宽度、期权供应商曲面拟合误差以及事件盘前/盘后归属影响。

### 1.3 方差时间与倒挂陷阱

使用 365 日模型的快照会在周五/周一出现“锯齿”：周五看起来低、周一看起来高，这是把周末按日历时间均摊而非按方差时间处理的伪影。比较两条期限时，比的是总方差 $\sigma^2 T$ 与事件计数，而不是日历天数；在清理事件与统一方差时间后，原本看似下降的期限结构可能变成上升，反之亦然。

曲线形状本身不是独立信号（[倒挂期限结构陷阱](https://moontowermeta.com/the-inverted-term-structure-trap/) 的作者观点）：先问“这个价格里已经包含了什么、是否被非经济流压出来”。在连续交易与无摩擦假设下，持续的纯形状错价会被套利抹平；剩下的 edge 是短暂的，最佳过反应交易来自被迫的非经济流。

## 2. Shadow Theta 与日历价差

### 2.1 定义与符号

除 Black-Scholes 的日历 Theta 外，当远月 IV 向近月 IV 滚动（roll down）或反向滚动（roll up）时，持有 Vega 会产生路径损益。把这块损益记作 **shadow theta**：

$$\Theta_{\text{eff}}^{\text{P\&L}}=\Theta_{\text{BS}}+\Theta_{\text{shadow}},\qquad \Theta_{\text{shadow}}=\mathcal{V}\,\frac{\mathrm{d}\sigma_{\text{imp}}}{\mathrm{d}t}$$

约定：$\Theta_{\text{BS}}$ 为按日计的 P&L 时间衰减（多头期权为负），$\mathcal{V}$ 为 Vega（多头为正），$\mathrm{d}\sigma/\mathrm{d}t$ 为预期 IV 日变化率。若文章用“正衰减”口径，则有效衰减 $=|\Theta_{\text{BS}}|+|\mathcal{V}\,\mathrm{d}\sigma/\mathrm{d}t|$；两种符号只差整体正负号，判断时看**方向**：多头远月 Vega 遇到线性 rolldown（$\mathrm{d}\sigma/\mathrm{d}t<0$），shadow P&L 为负，会加重持有远月的有效成本；空头近月+做多远月的日历在近月 Theta 加速前可能先承受远月 Vega 的 rolling 损失。若远月反而是折价（roll up），符号反过来。

### 2.2 每日重置现货的风格化模拟

参数：M1 卖 20 DTE ATM call、M2 买 40 DTE ATM call；现货与行权价 \$100，零利率；已实现波动率 0.16（约每日 1%）；每日用标的做 Delta 对冲，然后把现货**重置回 \$100** 以隔离路径依赖；每日按剩余天数线性滚动 IV；5000 次模拟；忽略交易成本。

- M1 的 VRP 溢价 15%：$\text{IV}_1=0.16\times 1.15=18.4\%$。
- 若 M2 期限陡峭度 +10%：$\text{IV}_2=18.4\%\times 1.10=20.24\%\approx 20.2\%$，并在 20 个交易日内线性回落到 18.4%。

| 情形 | 均值 P&L | 标准差 | Sharpe | 胜率 | 形态 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| M2 相对 M1 高 10%（IV2 20.2% → 18.4%） | −0.09 | 0.35 | −0.26 | 44% | 左偏，支付 M2 的 rolldown 成本压过 VRP |
| 平坦期限（IV2 = IV1 = 18.4%） | 未报告 | 未报告 | 0.66 | 约 75% | 左尾延伸，但右尾质量更大 |

表中 Sharpe 为 5,000 次模拟 P&L 的均值/标准差，不是年化 Sharpe；注意 $\text{SR}=-0.09/0.35\approx -0.26$。基本机制：远月 BS Theta 小于近月，但远月额外承担 Vega 的 rolldown 损失（shadow theta）；支付 2 个 vol 点的期限溢价可能把正 VRP 翻转成负期望。临近到期时，美元 Gamma 极高，最后 1–3 个交易日可主导整月 P&L（作者另一条 20 日试验中，全期实现 17.94% vol 的路径仍可因末段行情赚到 2.3 个 vol 点）；忽略成本只会让所有情形更差。

## 3. 期货期权的跨期 Gamma 与 h²

### 3.1 每个到期是独立标的

股票期权直觉不能直接搬到商品期货期权：3 个月期权与 1 个月期权在股票上共享同一标的，但在原油上结算到不同远期合约。不同远期价格可以显著不同，因此“同一行权价、同样 IV 的 3 个月 call 是否必须高于 1 个月 call”没有股票式日历下界；甚至可能出现这样的报价结构：若按股票式远期方差解读，会等价于负远期波动。比较不同到期前，需要先把 Dollar Delta/Gamma 映射到同一价格变动空间。

### 3.2 h 与 h² 的定义

设 $h$ 为**美元对冲比率**：$h=\beta\cdot(F_{12}/F_1)$（M1 变动 \$1 时 M12 变动 \$h；其中 $\beta=\rho\cdot(\sigma_{12}/\sigma_1)$，作者附录按 20 日滚动 $\beta$ 与远/近价格比换算）。于是 1 张 M12 期权的 Delta 折合 $\Delta_{12}\cdot h$ 份 M1、Gamma 折合 $\Gamma_{12}\cdot h^2$；Gamma 的缩放不是 $h$ 而是 $h^2$：

$$\Gamma_{M12}^{\text{M1-eq}}=\Gamma_{M12}\times h^2$$

- **Delta 缩放用 $h$**，**Gamma 缩放用 $h^2$**；本例中由 $h^2=0.0215$ 反推 $h\approx\sqrt{0.0215}\approx0.147$。
- **原文三处冲突**：(1) 正文把 **0.0215 误标为 $h$**（实际是 $h^2$）；(2) tip box 用 $1/0.0215\approx50$ 作 Delta 中性张数（应为 $1/h\approx6.8$）；(3) 附录把 $1/(\beta\cdot P_{12}/P_1)$ 标成 $h$，实为 $1/h$。按定义与本例算式 $0.0315\times0.0215$，**0.0215 是 $h^2$ 数值，不是 $h$**；若真把 0.0215 当 $h$，则 $h^2=0.000462$，会混淆 Delta 与 Gamma 缩放。

### 3.3 WTI M1/M12 样本与“原始 Gamma 悖论”

数据：WTI M1 与 M12 合成连续合约，2025-03-28 至 2026-03-09（237 个交易日），20 日滚动已实现波动率**代替**隐含波动率；Black-Scholes ATM call，$T=30/365$ 与 $1$ 年，$r=0$。ATM Gamma 近似：

$$\Gamma_{\text{ATM}}\approx \frac{0.4}{S\sigma\sqrt{T}}$$

| 指标 | M1 30 天 | M12 1 年 |
| :--- | :--- | :--- |
| 原始 ATM Gamma | 0.0241 | 0.0315 |
| 价格 | \$85 | \$67 |
| 用于定价的 20 日 RV | 66.9% | 18.7% |

M12 单张原始 Gamma 竟是 M1 的 $0.0315/0.0241\approx 1.31$ 倍：更低的价格与显著更低的波动率压过了更长的到期时间。但 $h^2$ 当前仅 **2.15%**（0.0215），1 年样本均值 38.6%。

- Delta 中性：对冲 1 张 M1 需要 $1/h\approx6.8$ 张 M12（同 Delta 近似）。
- M1 等效的 M12 Gamma：$0.0315\times 0.0215=0.00067725$。
- 以 1 张 M1（0.0241）为基准的 Gamma 中性合约数：
  $$N=\frac{0.0241}{0.00067725}\approx 35.6\ \text{张 M12 / 1 张 M1}$$
- 原文写“需要约 46 倍 M12 合约”，其算式是 $0.0315/0.00067725\approx 46.5$，即 $1/h^2$（原始 M12 Gamma 相对其自身 M1 等效值的倍数），**不是**用 M1 原始 Gamma 0.0241 校准的 35.6 倍；两者只差在分子用 0.0315 还是 0.0241。无论哪个口径都说明：为 Gamma 中性必须持有极大量远月合约。
- **Vega 爆炸**：在相同标的价格假设下，12 个月 ATM Vega 约为 1 个月的 $\sqrt{12}\approx 3.5$ 倍（本样本 $S=67$ 对 $85$ 时 Vega 比约 $2.7\times$）；Gamma 中性所需的大量 M12 合约会带来巨额多头 Vega，使“日历价差”变成事实上两个不同资产的价差；当 $h^2$ 只有 2.15%，这两条腿的风险几乎不相干。机械模型可能显示多头日历是 Long Gamma，但油价上行时 M1 Delta 跑得比 M12 快，组合变成空 M1/多 M12，即商品交易员所说的 **Short Spread Gamma**。
- 行业实现：ICE Option Analytics（原 Whentech）允许在期货配置里输入期限对冲乘子，Delta 按 $h$ 调整、Gamma 按 $h^2$ 调整；季节性商品的 $h$ 还依赖当前月份，不是仅随 DTE 平滑变化。

## 4. 波动率决定行权价，不决定 1SD 的赔付

无偏度（正态）假设下，30 天 1 个标准差的移动幅度约为 $\sigma\sqrt{30/365}$：17% vol 时约 4.87%（文中约 4.8%），86% vol 时约 24.66%（文中约 25%）。高波动只是把 1SD 行权价推得更远，并没有改变越界概率与赔付：

$$p_{1SD}=\Phi(-1)=0.158655,\qquad \frac{1-p}{p}=\frac{0.841345}{0.158655}\approx 5.303:1$$

所以无偏度时 1SD 垂直价差在任何波动率下都是约 **15.9% 的尾部概率、5.3:1 的赔付**；实际赔率偏离 5.3 只来自 skew。作者转述的 Options Almanac 数据与偏度交易细节见 [期权偏度与尾部对冲](options-skew-and-tail-hedging.md)。

## 失效边界与常见误用

- **事件快照与人工猜参**：NVDA 6.5% 是人工曲线平滑，不是市场真值；5% 与 8% 的相反结论说明结论依赖假设。事件日期、盘前/盘后归属、供应商 IV 拟合、盘口 lean 都会制造假尖峰。
- **事件方差方程欠定**：40 日算例假设常规日波动已知为 24%；若同时未知多个事件，仅靠两条到期无法唯一反解，可能得负方差（应报不可识别而非截断为零）。
- **Shadow Theta 模拟高度风格化**：每日把现货重置回 \$100、IV 线性滚动、零成本、零利率、固定 16% 已实现波动率；它隔离了 Gamma-Theta 与 rolldown，但抹掉了真实路径依赖、跳空与事件。−0.26 与 0.66 的 SR **不是**实盘日历策略业绩，不能当作统计证据。
- **末端 Gamma 垄断 P&L**：最后 1–3 天美元 Gamma 极高，单日路径可主导整月结果；5000 次模拟也不消除模型风险，交易成本只会让结果更差。
- **期货期权样本局限**：WTI M1/M12 只有 237 天、使用 20 日 RV 当作 IV、合成连续合约；2.15% 的 $h^2$ 是该样本极端低点，不是结构常数；不能外推到其他商品、季节或正常波动状态。原文 0.0215 的 $h$/$h^2$ 标注冲突已说明，46 倍与 35.6 倍不可混用。
- **不要把 $h^2$ 低值当套利**：低 $h^2$ 意味着跨期风险几乎断裂，强行 Gamma 中性会导致 Vega 暴露爆炸；不同商品季节性会改变 $h$，且短样本中的“原始 Gamma 悖论”不是稳定收益机会。
- **1SD 赔付口径**：正态无偏度只是基准；实际曲面有 skew、峰度与事件，15.9% 与 5.3:1 不是对所有行权价/所有市场的预测；Options Almanac 是二手转述。

## 关联卡片

- [波动率曲面、远期方差与做市商 Gamma 流向](vol-surface-rv-forward-vol-vvix-and-dealer-flows.md)
- [期权偏度与尾部对冲](options-skew-and-tail-hedging.md)
- [Delta 中性 Gamma Scalping](gamma-scalping.md)
- [动态对冲的影子希腊字母与 RV 估计器](dynamic-hedging-shadow-greeks-and-rv-estimators.md)
- [铁鹰价差与日历价差](options-iron-condor-and-calendar.md)
- [期权定仓、尾部对冲与保险成本包络](option-sizing-tail-hedge-and-hedging-cost.md)
- [期权相对价值交易台闭环](relative-value-vol-trading-desk-workflow-and-sizing.md)
- [跨式与宽跨式交易](options-straddle-and-strangle.md)
- [波动率风险溢价](volatility-risk-premium.md)
- [宏观日历：FOMC、CPI 与 OPEX](../multi-asset/macro-calendar-fomc-cpi-opex.md)
- [交易者的期权数学](../../01-foundations/options-math.md)
