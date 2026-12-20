---
id: strat-volatility-risk-premium
title: "波动率风险溢价（卖出看跌期权 / VRP）"
domain: 02-strategies
subdomain: options-volatility
kind: strategy
markets: [options, equities]
tags: [options-volatility, volatility, risk, premium, vrp, variance-swap, short-put]
evidence: peer-reviewed
sources:
  - "Carr, P. & Wu, L. (2009). *Variance Risk Premiums.* Review of Financial Studies, 22(3), 1311-1341."
  - "Israelov, R. & Nielsen, L. N. (2015). *Still Not Cheap: Portfolio Protection in Calm Markets.* Journal of Portfolio Management, 41(4)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
  - "QuantConnect Research, Harvesting the Volatility Risk Premium with a Dual VIX Signal, https://www.quantconnect.com/research/21143/harvesting-the-volatility-risk-premium-with-a-dual-vix-signal/"
  - "Zarattini, C., Mele, A. & Aziz, A. (2025), The Volatility Edge: A Dual Approach for VIX ETNs Trading, https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5316487"
  - "QuantConnect Research, Reducing Option-Writing Risk with IV Rank and Strike Clusters, https://www.quantconnect.com/research/18766/reducing-option-writing-risk-with-iv-rank-and-strike-clusters/"
  - "RobotWealth, The Volatility Risk Premium in a tumultuous market, https://robotwealth.com/the-volatility-risk-premium-in-a-tumultuous-market/"
updated: 2026-12-20
summary: "利用期权隐含方差系统性高于随后已实现方差的结构性保险溢价，通过现金担保卖出指数看跌期权或 Delta 对冲跨式组合收割 VRP；核心生死线在于严控杠杆与防范崩盘左尾跳跃。"
---

# 波动率风险溢价（卖出看跌期权 / VRP）

> **核心判断**：波动率风险溢价（VRP）是跨资产市场中最持久、经济学解释最扎实的风险溢价之一，本质是充当金融市场的灾难保险承保人；但它具有极端负偏度与厚左尾，**无担保加杠杆裸卖期权在足够长时间跨度下破产概率趋近于 1**，机构落地必须以全额抵押或翼端封顶价差（Put Spread）限制尾部损失。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 每月展期（21–45 DTE，常见 30 天到期） | 宽基股指期权（SPX/SPY、SX5E、NKY）、BTC/ETH 期权 |

## 核心机制与经济逻辑

期权定价反映的是风险中性测度 $\mathbb{Q}$ 下的预期波动率（隐含波动率 IV），而非真实物理测度 $\mathbb{P}$ 下的预期波动率（已实现波动率 RV）。Carr & Wu (2009) 通过构建跨行权价的合成方差互换证明，美股指数期权的隐含方差在约 $80\%\text{–}85\%$ 的历史月份中高于随后的已实现方差。

- **结构性保险需求失衡**：养老金、保险与多头机构持有巨额股票多头，对下跌尾部保护（虚值看跌期权 OTM Put）存在刚性买盘需求，且愿意为此支付远超精算公平价值的“恐慌保费”。
- **杠杆效应与负相关性定价**：股市暴跌与波动率飙升高度负相关（$\rho(r, \Delta\sigma) \approx -0.7$），使做多波动率成为极佳的危机对冲工具；卖方承担“在所有资产同时暴跌、边际效用最高时刻赔钱”的系统性风险，因此获得正的长期风险补偿。
- **区分两类实现路径**：裸卖/现金担保卖 Put（如 CBOE PUT 指数）同时承担股票方向性 Beta（约 $0.5\text{–}0.6$）与纯 VRP；每日 Delta 对冲卖出跨式组合（Short Delta-Hedged Straddle）或卖出方差互换则剥离方向 Beta，纯净收割 $\text{IV}^2 - \text{RV}^2$。

## 精确信号公式与数学定义

1. **方差风险溢价（VRP）定义**（Carr & Wu, 2009）：在 $t$ 时刻至到期 $T$（通常 $\tau = 30/365$ 年），无模型隐含方差 $IV_{t,T}^2$（即 $\text{VIX}_t^2 / 100^2$）与随后区间已实现方差 $RV_{t,T}^2$ 之差为：

$$\text{VRP}_{t,T} = \mathbb{E}_t^{\mathbb{P}}\!\left[RV_{t,T}^2\right] - \mathbb{E}_t^{\mathbb{Q}}\!\left[RV_{t,T}^2\right] \approx RV_{t,T}^2 - IV_{t,T}^2 < 0$$

卖方收割的正是正向的 $-\text{VRP}_{t,T} = IV_{t,T}^2 - RV_{t,T}^2$。事前择时或仓位过滤常采用**前瞻 VRP 代理指标**（当前隐含波动率减去 HAR-RV 或 21 日已实现波动率）：

$$\widehat{\text{VRP}}_t = \text{IV}_{t,30\text{d}} - \widehat{\text{RV}}_{t,21\text{d}}$$

2. **Delta 对冲短 Gamma 组合的瞬时 PnL 分解**（Black-Scholes-Merton 近似）：持有单位空头期权并连续 Delta 对冲，其在 $[t, t+\Delta t]$ 内的净损益由时间衰减（Theta）与实际跳跃（Gamma）博弈决定：

$$\Delta \Pi_t \approx \frac{1}{2} |\Gamma_t| S_t^2 \left(\sigma_{\text{imp}}^2 \Delta t - \left(\frac{\Delta S_t}{S_t}\right)^2\right) - |\mathcal{V}_t|\,\Delta\sigma_{\text{imp}}$$

只要标的日实际波动小于隐含波动率且隐含波动率未暴涨，空头稳定赚取 Theta；一旦出现大跳空或 IV 飙升，短 Gamma 与短 Vega 会引发非线性加速亏损。

## 组合构建、权重与执行规则

| 配置维度 | 稳健现金担保型（Cash-Secured Put） | 机构纯 VRP 型（Delta-Hedged Short Strangle / Put Spread） |
|---|---|---|
| 合约选择 | 每月卖出 $30\text{–}45\text{ DTE}$、$\Delta \approx -0.30$ 至 $-0.50$ SPX/SPY Put | 卖出 $30\text{ DTE}$ 25-Delta 宽跨式，并买入 5-Delta 深度虚值翼端封顶 |
| 担保与杠杆 | $100\%$ 短期美债（T-Bill）抵押，名义敞口 $\le 1.0\times$ 净值 | 按历史 5 倍标准差压力测试分配保证金，名义杠杆严控 $\le 1.5\times$ |
| 对冲与展期 | 无需日频对冲；在到期前 $7\text{–}10$ 天或盈利达 $50\%\text{–}70\%$ 时展期，避开最后一周高 Gamma 风险 | 当净 $\lvert\Delta\rvert > 0.10$ 或每日收盘前用股指期货对冲 Delta；按周错峰建仓（Tranching）平滑入场时点 |
| 过滤开关 | $\widehat{\text{VRP}}_t < 0$ 且 VIX 曲线深度倒挂时减半名义仓位 | 维持常驻小仓位或叠加趋势过滤，防止在危机初段高位割肉后踏空高 IV 修复期 |

```python
# 每月现金担保/翼端封顶 Put Spread 仓位与风险核算示例
def size_short_put_spread(nav, spot, k_short, k_long, credit, max_risk_pct=0.05):
    # 单张价差最大理论亏损（SPX 乘数 100）
    max_loss_per_contract = ((k_short - k_long) - credit) * 100.0
    # 严控极端跌穿保护腿时的最大账户回撤不超过 max_risk_pct
    contracts = int((nav * max_risk_pct) // max_loss_per_contract)
    notional_leverage = (contracts * k_short * 100.0) / nav
    return max(0, contracts), round(notional_leverage, 2)
```

### 双信号 VIX ETN 择时：eVRP + 期限结构 + VIX/100 动态仓位

- **信号 1（eVRP）**：用过去 10 个 SPY 日收益（`ddof=1` 样本标准差；下标 30 对标 30 天 VIX，实际使用 10 日窗口）年化 $\text{eRV}_{30}=\sigma_{10}\sqrt{252}\times100$；$\text{eVRP}_t=\text{VIX}_t-\text{eRV}_{30,t}$。
- **信号 2（期限结构）**：VIX 与 VIX3M：VIX<VIX3M 为向上倾斜（短期较平静），VIX>VIX3M 为倒挂（压力/利于长波）。
- **四状态（正文口径）**：两者均看空波动（eVRP>0 且 VIX<VIX3M）→ 满额做空 VIXY，目标权重 $-\text{VIX}/100$；曲线仍上倾但 eVRP 转负 → 该空头减半；eVRP<0 且曲线倒挂 → 同规模做多波动（$+\text{VIX}/100$）；其他（尤其 eVRP>0 但曲线倒挂或 eVRP=0）→ 空仓波动。做空波动时未用资金放在 SPY 而非现金，以维持 100% 总敞口。
- **执行与结果**：每日收盘前 16 分钟（约 15:44 ET）计算并用收盘前市价单交易；仅当目标权重改变持仓符号或变动超过 2% 才调整；2016-01 至 2026-07 Sharpe **0.729** vs SPY **0.582**；参数池（10 日窗口 6–14 天步长 2 × 再平衡阈值 1–5% 步长 1）=25 组全部胜基准，Sharpe 范围 **0.713–0.773**、均值 **0.746**；最大 **0.773** 在 14 日/3%，默认 10 日/2% 是论文取值而非网格最大；阈值几乎惰性，窗口影响略大且非单调。
- **边界（含来自评论区、未独立核验的复现者质疑）**：① SPY overlay 并非论文/作者参考 notebook 的做法，作者现金不计息；复现者称开启 overlay 后约 76–80% 账面在约 90% 日期是长 SPY，部分收益是权益 beta；② 论文用每日重置的 -1x 反向指数（VIXSHORT，扣 80bp），静态做空 VIXY（+1x ETN）会随获利降低敞口，复现者实现波动率 12% vs 论文 16.4%，SVIX（2022-03 起）或 VIX 期货更接近；③ VIXY 2011-01-04 才上市，回测早于 2011 会无波动交易且若开 SPY overlay 会变成裸多股票。以上均标为“复现评论/未核验”，不得写成已证实论文结论。

### IV Rank × Strike Availability K-means 门控（SPX 卖方风控）

- **IV Rank 定义**：取 30–90 DTE 中最接近到期的 ATM 合约（实现筛选 `include_weeklys().expiration(30, 90).strikes(-1, 1)`）的 **IV 中位数**作为 SPX 当前 IV，再对历史窗口算 0–1 分位（`IVRank` 自定义指标；LEAN 用 Black-Scholes 与 Option pricing reality model 计算 IV）。
- **Strike Availability**：期权链中的行权价数量除以标的指数价格以消除价格水平影响，再取该比值的变化率；作者称链上行权价数量常在回调前增加，作为先行指标。
- **门控**：对当前 IV Rank 与 Strike Availability 的变化/取值分别做 K-means 聚类，打标签低/中/高（0/1/2）；若两者均为高（2）则视为未来下行波动高，不卖 Put/已有合约平仓；否则卖出 Put；当合约距到期 ≤1 周或不再 OTM 时也平仓；每日开盘后 1 分钟更新，预热 365 天。
- **行权价选择与结果**：入场卖出标的价下方 1–3 倍 22 日标准差的 OTM Put，合约来自 `expiration(30, 90)` 筛选（剩余期限 >30 天）；持仓在距到期 ≤1–3 周时平仓（HPO 扫描的是平仓提前期：离到期 1–3 周步长 0.5 × 行权价 1–3 SD 步长 0.5 =25 组，25/25 均盈利；越 OTM 胜率越高；正文未给出默认档位的精确数字）；策略高胜率、累计收益有限；作者将其描述为保险提供者收益曲线（长期稳定权利金、偶发大亏）；不要写成高 Sharpe 或风险调整超额。

## 市场摩擦与数据需求

- **买卖价差与翼端对冲损耗**：宽基指数期权平值点差通常为 $0.5\%\text{–}1.5\%$ 期权费，但深度虚值保护腿（5-Delta Put）相对点差常达 $10\%\text{–}30\%$，长期买翼端保护会吞噬约 $25\%\text{–}40\%$ 的毛 VRP 收益。
- **保证金突变（SPAN / TIMS Margin Shock）**：危机爆发时券商不仅按市值扣减浮亏，还会同时将期权维持保证金要求上调 $2\times\text{–}3\times$；账面尚未击穿破产线却因保证金不足在绝对底部被券商强平，是实盘最常见的死法。
- **数据需求**：完整历史期权链日度/日内快照（Bid/Ask、隐含波动率曲面、精确 Greeks、未平仓量）、日内高频标的收益（用于无偏估计已实现方差）以及无风险利率与股息率曲线。

## 时变 VRP：高 VIX ≠ 高 VRP（practitioner 观察，2025-03-14）

- **表面高波动不等于高溢价**：2024 年中以来 VIX 多次回到 20 上方，而 2024 年上半年大部分时间在 teens 区间；但 VIX 抬升同时伴随着已实现波动率抬升。按卖方口径 `VIX（月初）− 当月已实现波动（SPY 对数收益年化标准差）`，自 1990 年以来月度 VRP 均值为正，但 12 个月滚动平均 VRP 可以转负（近年曾出现）；该口径与本卡 Carr–Wu 口径符号相反（本卡 VRP = RV² − IV² < 0）。高 VIX 本身不代表卖波划算。
- **做空波动率载体的复合爆炸风险**：VIXY（ProShares VIX Short-Term Futures ETF）持有短端 VIX 期货。原文展示两张口径不同的图，不能混读：① 从成立起做空 \$1,000 并将每日盈亏复利再投入（compounded by daily reinvestment），多数时间小幅赚钱，但波动率飙升时亏损呈灾难性放大；② 将敞口每日再平衡回固定 \$1,000 名义（rebalanced to constant \$1,000），单日盈亏不滚入次日仓位。
- **风险应对**：作者（2025-03-14）自述当前波动率仓位小于平常、更有选择性地卖波，例如用 vol-of-vol 作为过滤条件，并查看相对不拥挤的期限结构区域。
- **信息边界**：原文仅给图与定性描述，未给出具体 VRP 数值或回测统计，不外推为可实现收益保证。

## 学术与实证表现边界

Carr & Wu (2009) 在 1996–2003 年美股数据中测得标普 500 月度方差风险溢价均值极为显著（年化隐含波动率长期高出已实现波动率约 $3\text{–}5$ 个百分点）。CBOE 标普 500 现金担保卖权指数（PUT Index，1986–2024 年）长期录得接近标普 500 的年化回报（约 $9\%\text{–}10\%$），但年化波动率仅为标普 500 的约 $65\%\text{–}70\%$，夏普比率高出约 $0.15\text{–}0.25$；然而其收益分布呈现显著负偏度（月度偏度 $<-1.5$）与高峰度，在剧烈崩盘中下跌速度与股票几乎同步。

## 失效方式与反面证据

1. **左尾崩盘瞬间抹平数年收益（2020 年 3 月、2008 年 10 月）**：2020 年 2–3 月标普 500 在 23 个交易日内暴跌 $34\%$、VIX 从 $14$ 飙升至 $82.7$；卖权策略在单月即回吐过去 3–5 年累积的稳定保费，若未保留全额抵押或采用多倍保证金裸卖则直接爆仓。
2. **2018 年 2 月波动率末日（Volmageddon）流动性踩踏**：在极低波动环境（VIX 长期处于 $9\text{–}12$）中，卖方被迫不断加大名义杠杆以维持目标收益；2018 年 2 月 5 日单日波动率翻倍导致众多杠杆卖波产品触发强制平仓线永久清盘。
3. **尾部拥挤与保费压缩**：随着 0DTE 期权与机构系统化卖波 ETF（如 JEPI、PUTW）规模膨胀，在长期低波牛市中隐含波动率溢价被压薄，卖方承担同等尾部风险却只收到微薄权利金，赔率急剧恶化。

## 原始研究与文献

- Carr, P. & Wu, L. (2009). *Variance Risk Premiums.* Review of Financial Studies, 22(3), 1311-1341.
- Bollerslev, T., Tauchen, G. & Zhou, H. (2009). *Expected Stock Returns and Variance Risk Premia.* Review of Financial Studies, 22(11), 4463-4492.
- Israelov, R. & Nielsen, L. N. (2015). *Still Not Cheap: Portfolio Protection in Calm Markets.* Journal of Portfolio Management, 41(4), 108-120.

## 关联卡片

[VIX 期货基差](vix-futures-basis.md) · [离散度交易](dispersion-trading.md) · [期权偏度与尾部对冲](options-skew-and-tail-hedging.md) · [动态对冲的影子希腊字母与 RV 估计器](dynamic-hedging-shadow-greeks-and-rv-estimators.md) · [波动率曲面、远期方差与做市商 Gamma 流向](vol-surface-rv-forward-vol-vvix-and-dealer-flows.md) · [期权相对价值交易台闭环](relative-value-vol-trading-desk-workflow-and-sizing.md) · [SPX 0DTE 微结构与做市商对冲流](spx-0dte-microstructure-and-dealer-hedging-flows.md) · [0DTE 卖波策略与交易摩擦](0dte-short-vol-strategies-frictions-and-tail-risks.md) · [2018 波动率末日（XIV）复盘](../../07-postmortems-cases/case-volmageddon-xiv-2018.md) · [跨标的与横截面期权波动率溢价：行业/油金 VRP 与个股期权因子](cross-underlying-option-vol-premia-and-equity-option-factors.md)
