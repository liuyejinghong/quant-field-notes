---
id: exec-rfq-dealer-pricing-engine-hit-ratio-and-winners-curse
title: "做市商侧 RFQ 定价引擎：五态删失 Hit-Ratio、赢家诅咒与聚合器晋升门控"
domain: 04-execution-microstructure
subdomain: rfq-dealer-pricing
kind: concept
markets: [crypto-options, crypto-perp, fixed-income, fx]
tags: [rfq, md2c, hit-ratio, censored-likelihood, winners-curse, promotion-gate, market-making]
evidence: peer-reviewed
sources:
  - "Fermanian, J.-D., Guéant, O. & Pu, J. (2017), The behavior of dealers and clients on the European corporate bond market: the case of Multi-Dealer-to-Client platforms, Market Microstructure and Liquidity, 2(3-4), 1750004, arXiv:1511.07773"
  - "Bergault, P. & Guéant, O. (2023/2024), Liquidity Dynamics in RFQ Markets and Impact on Pricing, arXiv:2309.04216"
  - "Barzykin, A. (2026), Win-score promotion gates in aggregator-routed RFQ markets: A two-tier stochastic control model, arXiv:2603.10569"
  - "Hendershott, T. & Madhavan, A. (2015), Click or Call? Auction versus Search in the Over-the-Counter Market, Journal of Finance, 70(1), 419-447"
updated: 2026-12-19
summary: "做市商 RFQ 定价须用含删失的五态似然估计胜率、按竞标家数与名义量叠加赢家诅咒折价，并警惕预印本模型下聚合器陡峭胜率门控诱发 Campaign/Harvest 双稳态与低分内卷。"
---

# 做市商侧 RFQ 定价引擎：五态删失 Hit-Ratio、赢家诅咒与聚合器晋升门控

> **核心判断**：存量暗池/RFQ 卡侧重场所机制与反钓鱼；从做市商定价引擎看，RFQ 的难点是**只知道成交与部分排名时的删失反馈**、**赢家诅咒下的逆向选择**，以及**按胜率评分分配流量的聚合器门控会把最优报价变成双稳态控制问题**。用成交样本直接回归 Hit-Ratio 或靠固定点差硬扛，会被删失偏差与门控迟滞吞掉。

## 1. RFQ 事件时序与五态删失反馈

多交易商对客户（MD2C）平台的典型事件顺序：
1. Indicative Stream：做市商流式发送非约束参考价，平台合成参考中价；
2. RFQ 广播：客户向 $N$ 家被选交易商发送精确名义量 $z$ 与方向，交易商知道客户身份与竞标家数 $N$；
3. 密封报价：交易商提交价格偏移 $\delta(z)$；
4. 结果反馈落到五态（Fermanian, Guéant & Pu 2017 基于 BNP Paribas 真实数据建立）：`Done`（成交并得知自身胜出价；若同场还有其他报价，可进一步观察到次优 `cover` 价）、`Tied Traded Away`（平价落选）、`Covered`（自己的报价是被更优报价覆盖的唯一次优，故可知自己是次优但未知最优价）、`Other Traded Away`（落选且对手报价价格被删失）、`Not Traded`（客户放弃交易，是完整可观测的结果而非价格删失）。

五态似然必须显式写出删失分支的概率质量。记五态条件概率为 $p_{\text{Done}}$、$p_{\text{Tied}}$、$p_{\text{Covered}}$、$p_{\text{Other}}$、$p_{\text{Not}}$（非负且和为 1），似然可写为
$$\mathcal L=\prod_{r}\Big[p_{\text{Done}}^{I_{\text{Done},r}}\,p_{\text{Tied}}^{I_{\text{Tied},r}}\,p_{\text{Covered}}^{I_{\text{Covered},r}}\,p_{\text{Other}}^{I_{\text{Other},r}}\,p_{\text{Not}}^{I_{\text{Not},r}}\Big]$$
每条 RFQ 恰对应一个取值为 0 或 1 的指示变量。必须区分可观测结果 `Not Traded` 与对手报价价格删失：前者是完整观测到的“客户不交易”结果，后者发生在 `Other Traded Away` 等分支（只知道有更优报价、不知道其具体价格）。若把 `Other Traded Away` 与 `Not Traded` 当成缺失值删掉、只对成交与亚军样本拟合，会系统性高估自身成交概率，并丢弃客户放弃交易与对手更优报价的概率质量。方向校验：把自身报价改差（点差加宽）时 $p_{\text{Done}}$ 单调下降，其余落选或未成交概率上升，但五项之和恒为 1；任何拟合结果出现负概率或和偏离 1 都是口径或约束写错。

## 2. Hit-Ratio 的分子分母口径

定义
$$H=\frac{\text{Done}}{\text{Received}}$$
其中 $\text{Received}$ 是有效收到的询价总数，包含 `Done`、各落选分支与 `Not Traded`；`Not Traded` 是有效收到并已报价后的合法结果，**必须留在分母**。分母应剔除的只是重复探测、未应答与未进入竞价的记录。算例：3 笔 `Done`、10 笔有效 `Received`（含 `Not Traded`）得 $H=0.30$；若错误地把 `Not Traded` 剔出分母，$H$ 会被高估（例如只剩 7 笔非 `Not Traded` 记录时 $H=3/7\approx0.43$），使定价引擎高估自身胜率并错误压价。若衡量客户实际成交条件下的胜率，必须显式写为条件胜率 $H_{\text{cond}}=\text{Done}/(\text{Received}-\text{Not Traded})$，并与无条件 $H$ 分开报告。Bergault & Guéant (2023/2024) 讨论非流动与单边 RFQ 市场在稀疏成交下的流动性动态与按市值定价，提示稀疏成交时单一成交率不足以定报价。加密机构 RFQ 平台真实平均 Hit-Ratio 与点差分布属商业机密，无公开经审计统一统计，不能把欧洲公司债的绝对点差水平外推到加密期权或永续。

## 3. 赢家诅咒与规模/多腿加价

在 $N$ 家密封竞标且各家对公允价估值带噪时，中标（报出最低卖价或最高买价）条件化意味着自身估值最激进。做市商必须在公允价上叠加随竞标家数 $N$ 与名义量 $z$ 递增的赢家诅咒折价 $\Delta_{\text{WC}}(N,z)$：竞标家数越多，赢者条件化偏差越强；单笔名义量越大，赢到整笔后的库存与信息劣势越重。因此大单必须走规模阶梯差异化报价，而不是把零股点差线性放大。Hendershott & Madhavan (2015) 基于 2010-01 至 2011-04 的 MarketAxess RFQ 样本与 TRACE 语音询价对照发现，美国投资级公司债零股（零股口径 `$100K–$1M`）电子多边 RFQ 平均交易成本 **13.8 bps**，显著低于语音询价的 **46.7 bps**；但大额订单因信息泄露与搜索成本往往回归双边谈判。该样本存在电子/语音自选择内生性，块交易精确盈亏平衡规模未核实。

## 4. 聚合器晋升门控与 Campaign/Harvest 双稳态

聚合器常用长期胜率评分 $R$ 的门控来分配邀请流量，Logistic 形式为
$$G(R)=G_{\min}+\frac{\Delta G}{1+e^{-\beta(R-R_0)}}, \qquad \beta>0$$
边界与单调性：$R=R_0$ 时 $G(R_0)=G_{\min}+\Delta G/2$；$R\to+\infty$ 趋于 $G_{\min}+\Delta G$；$R\to-\infty$ 趋于 $G_{\min}$；对 $R$ 的导数 $\beta\Delta G\,e^{-\beta(R-R_0)}/(1+e^{-\beta(R-R_0)})^2>0$ 恒正。数值示例取 $G_{\min}=0.1$、$\Delta G=0.8$、$R_0=0.5$：中点流量 $G(0.5)=0.5$，上下平台分别为 $0.9$ 与 $0.1$；在 $R_0$ 处斜率为 $\beta\Delta G/4$，$\beta=2$ 时斜率 $0.4$，$\beta=4$ 时增至 $0.8$。

晋升门控双稳态结论出自未经同行评审的预印本 Barzykin (2026)：其在绝热近似下显示、并由数值实验确认，门控变陡（$\beta$ 增大）时，最优动态报价会出现折叠分岔（fold bifurcation）、双稳态与迟滞，内生形成两阶段循环：**Campaign** 阶段贴近阈值 $R\approx R_0$ 压价抢胜率以晋升白名单；**Harvest** 阶段在头部高分拉宽价差收割流量，直到分数滑落再进入 Campaign。背景流（tier B）在低晋升阶段具有稳定作用；若把 Campaign 误当长期可持续利润，以低于真实逆向选择成本的价格刷分，资金耗尽或对手反超后可能永久落入低分死区（此永久低分死区为本卡推论），前期补贴无法收回。

## 5. 失效边界与陷阱

- **只用成交样本拟合 Hit-Ratio**：`Other Traded Away` 是对手报价价格删失、`Not Traded` 是客户不交易的合法观测结果，两者都不能从无条件分母中删去；只用成交样本拟合会高估胜率，似然必须包含全部五态概率质量。
- **无履约罚则的纯探测流**：`Not Traded` 若未与正常客户流分离，用来偏斜库存会被诱导建错仓；平台反钓鱼规则与 client tiering 口径须单独列示。
- **把欧洲公司债 RFQ 点差绝对值外推到加密期权/永续**：欧洲公司债 MD2C 平台（如 Bloomberg FIT，平台上限最多 6 家交易商）市场结构与保证金制度同加密衍生品完全不同。
- **误以为任何 $N$ 下加赢家诅咒价都可保本**：忽略门控临界点与竞争迁移时，过度加价会把胜率压到门槛下并失去流量；过度压价则陷入负利润内卷。
- **把预印本模型当实盘参数**：聚合器门控参数 $(\beta,R_0)$ 随平台规则高度异构，Barzykin (2026) 为未经同行评审的预印本，不得写死具体平台数值；Bergault & Guéant 预印本亦不含各加密平台实测参数。

## 关联卡片

- [暗池（ATS）与加密 Block RFQ 微结构：中点撮合、Ping 探测防御与逆向选择博弈](dark-pools-ats-pinging-and-crypto-rfq-adverse-selection.md)
- [OTC 外汇微结构：Last Look 期权、聚合器泄漏与做市商内部化](otc-fx-microstructure-last-look-and-internalization.md)
- [Markout 曲线与逆向选择实证审计](markout-and-adverse-selection-audit.md)
- [多腿非原子套利断腿风险、三角闭环与 CFMM 凸优化路由](multi-leg-legging-risk-triangular-and-cfmm-routing-arbitrage.md)
