---
id: exec-mm-online-calibration-queue-value-and-internalization
title: "做市引擎在线校准、队列价值与内部化带：强度拟合、改单迟滞与跨所对冲"
domain: 04-execution-microstructure
subdomain: market-making
kind: concept
markets: [crypto-perp, crypto-spot, equities, futures]
tags: [market-making, online-calibration, queue-value, quote-hysteresis, internalization, adverse-selection, funding-carry]
evidence: peer-reviewed
sources:
  - "Guéant, O. (2017), Optimal market making, Applied Mathematical Finance, 24(2), 112-154, DOI 10.1080/1350486X.2017.1342552"
  - "Campi, L. & Zabaljauregui, D. (2020), Optimal market making under partial information with general intensities, Applied Mathematical Finance, 27(1-2), 1-45"
  - "Moallemi, C. C. & Yuan, K. (2017), A Model for Queue Position Valuation in a Limit Order Book, Columbia Business School / SSRN 2996221"
  - "Barzykin, A., Bergault, P. & Guéant, O. (2023), Algorithmic market making in dealer markets with hedging and market impact, Mathematical Finance, 33(1), 41-79, arXiv:2106.06974"
updated: 2026-12-19
summary: "做市引擎需在线校准成交强度、量化队列位置价值设改单迟滞带，并在纯内部化区间与外部对冲间切换；样本饥饿、自冲击与量纲混算会让阈值全部失真。"
---

# 做市引擎在线校准、队列价值与内部化带

> **核心判断**：教科书里的 A-S/GLFT 把成交强度参数与风险偏好当作已知常数；实盘引擎真正的生死在三个环节：**在线校准 $(A,k)$ 与公允价合成**、**按队列位置价值设置改单迟滞带**、以及**纯内部化与外部 Taker 对冲的边界**。任一环节失真，做市都会从赚价差退化为稳定的逆向选择输血。

## 1. 多源公允价与成交强度在线校准

复合公允价定义为
$$S_t^{\text{theo}}=\sum_{m=1}^{M} w_m \big(P^{\text{micro}}_{m,t}-\hat b_{m,t}\big)-\Delta_{\text{toxic},t}, \qquad \sum_m w_m=1,\ w_m\ge0$$
其中 $P^{\text{micro}}_{m,t}$ 为场所 $m$ 的微价格（或抗幌骗的存活时间加权微价格），$\hat b_{m,t}$ 为慢速滚动估出的场所基差（例如永续相对现货的资金费率隐含溢价），$w_m$ 按信息含量、深度与延迟归一化；$\Delta_{\text{toxic},t}$ 为毒流折价，当短期 Markout、订单流失衡或毒性指标突增时把理论价往不利方向挪，避免挂在被扫穿的一侧。

成交强度常用指数衰减特例 $\lambda(\delta)=A e^{-k\delta}$，其中 $\delta$ 为相对公允价的报价距离，$\lambda$ 为单位时间成交到达强度，$A>0$ 为基线到达率，$k>0$ 为价格敏感度。Guéant (2017) 把最优做市推广到一般单调递减的强度函数与显式库存约束，给出稳健报价框架；Campi & Zabaljauregui (2020) 处理强度不可直接观测、存在隐状态/体制切换时的部分信息随机滤波与最优控制。**本卡工程推论**：真实引擎必须区分**全市场主动单到达强度**与**自身位于队尾时的条件成交概率**（该区分为本卡工程推论，不归为上述两文原命题）。

数值校验（单调性）：取 $A=2$、$k=0.5$、$\delta=2$，得 $\lambda=2e^{-1}\approx0.7358$；把 $k$ 加倍到 $1.0$，得 $\lambda=2e^{-2}\approx0.2707$，价格敏感度越高，同一距离的成交强度越低。对离散观测窗口内的成交计数，点过程计数似然为
$$\mathcal{L}\propto\prod_j \lambda(\delta_j)\exp\!\left(-\int \lambda(\delta_t)\,\mathrm{d}t\right)$$
低计数下若直接用 $\ln\hat\lambda(d)\approx\ln A-kd$ 做 OLS，零计数与稀疏计数会通过 $\mathbb{E}[\ln\hat\lambda]<\ln\lambda$ 带来 Jensen 偏差（系统低估强度），应改用泊松/点过程极大似然或先验正则（贝叶斯收缩）。实盘若用全市场主动单穿透深度分布直接回归 $\ln\hat\lambda(d)\approx\ln A-kd$，还会混淆主动单到达与自身队列位置衰减；且当做市商因风控拉宽报价时自身成交样本归零，滚动最大似然会误判 $A\to0$ 或 $k\to\infty$，形成样本饥饿自锁。必须引入先验正则（贝叶斯收缩）与基于公开全市场成交穿透的代理校准底线。

## 2. 队列价值与改单迟滞带

Moallemi & Yuan (2017) 把价格-时间优先限价订单簿中队列位置 $q^Q$（与 §3 的库存 $q$ 区分）的挂单价值分解为静态项与动态项：
$$V(q^Q)=\underbrace{V_{\text{static}}(q^Q)}_{\text{价差捕获}-\text{当期逆向选择}}+\underbrace{V_{\text{dynamic}}(q^Q)}_{\text{前方撤单/成交带来前移的期权价值}}$$
越靠队列前方（$q^Q$ 越小），被动成交承担的逆向选择越轻、前移期权价值越高，因此 $V(q^Q)$ 随 $q^Q$ 递减：$q^Q=0$（队首）与 $q^Q=q^Q_{\text{tail}}$（队尾）满足 $V(0)>V(q^Q_{\text{tail}})>0$ 时，差值即为队首溢价；对大 tick 资产，队首价值可与整个买卖价差处于同一数量级。该模型假设风险中性且前方委托按比例均匀撤单，在极端集中撤墙或幌骗场景下会高估推进期权价值。

改单判据：当前挂单位于 $P_{\text{old}}$、队列位置 $q^Q$，新理论目标价为 $P_{\text{new}}$（通常落在新价位队尾 $q^Q_{\text{tail}}$）。仅当公允价偏移收益严格大于丢失的队列价值、改单限频配额机会成本与撤单在途风险之和时，才执行撤换：
$$\Delta\text{EV}_{\text{shift}}(P_{\text{old}}\to P_{\text{new}}) > \big(V(q^Q)-V(q^Q_{\text{tail}})\big)+c_{\text{quota}}+c_{\text{cancel\_risk}}$$
边界校验：当挂单位于队首 $q^Q=0$ 时，$V(0)-V(q^Q_{\text{tail}})>0$，替价门槛严格高于已在队尾（$q^Q=q^Q_{\text{tail}}$ 时差值退化为 $0$）的情形。因此在大 tick 品种上为微价格的细小抖动频繁改单，会把低逆向选择的队首红利换成队尾高频吃毒流与限频配额耗尽。

## 3. 纯内部化带、外部对冲与净 Carry

Barzykin, Bergault & Guéant (2023) 在交易商模型中严格导出内部化与外部对冲的最优切换：内部化用双边偏斜报价吸引反向客户流自然消化库存 $q$，成本低且无额外 Taker 费，但承担持有期方差；外部化在库存越过阈值后向外部深流动性市场发送 Taker 对冲单，立即释放风险但支付价差、手续费与市场冲击。核心结论是存在**纯内部化库存区间** $[-q_{\text{int}},+q_{\text{int}}]$，客户流基本盘越大，纯内部化区间越宽；其数值演示采用单资产 FX 的 USDCNH 参数，迁移到加密现永联合做市时须额外加入资金费率、借币利率与跨所保证金隔离。

把库存控制写成价值函数 $\theta(\mathbf q)$ 的一阶条件：若第 $i$ 个对冲通道的边际状态价值 $|\partial_q\theta(\mathbf q)|$ 不超过其边际比例执行成本 $c_{\text{prop},i}$，最优外部对冲速度 $v_i^*=0$，留在纯内部化带；越过阈值后 $v_i^*\cdot\mathrm{sign}(q_i)<0$ 表示减仓（多头库存 $q_i>0$ 时 $v_i^*<0$，空头库存 $q_i<0$ 时 $v_i^*>0$），其量级随凸执行/冲击成本系数 $\eta_i>0$ 递减。数值校验：取 $c_{\text{prop},i}=0.5$，当 $|\partial_q\theta|=0.3\le0.5$ 得 $v_i^*=0$；当 $|\partial_q\theta|=1.5>0.5$ 时，若库存为多头 $q_i>0$ 则 $v_i^*<0$（空头 $q_i<0$ 则 $v_i^*>0$），且 $\eta_i$ 加倍会令对冲速度量级减半。

加密现永联合做市还要把方向性 Delta 与基差/资金费 Carry 拆开，并统一折算到美元计价后加总（沿用交易所与[多资产跨场所做市卡](multi-asset-market-making-cross-skew-and-hedging.md)的标准符号口径）：
$$\text{Carry}_{\text{net}}=-q_{\text{perp}}\,F_{\text{fund}}(t)-q_{\text{short}}\,r_{\text{borrow}}(t)-\Delta K_{\text{margin}}\,r_{\text{usd}}(t)$$
其中 $F_{\text{fund}}>0$ 表示多头向空头付费的资金费率；$q_{\text{perp}}$ 为永续净持仓名义（多头为正、空头为负），因此多头 $q_{\text{perp}}>0$ 在正费率下产生负 Carry、空头 $q_{\text{perp}}<0$ 收取正资金费；$q_{\text{short}}>0$ 为现货空头名义，$r_{\text{borrow}}$ 为借币年化成本，$\Delta K_{\text{margin}}$ 为占用保证金/资金的美元名义，$r_{\text{usd}}$ 为美元融资成本（现货空头卖出所得美元现金利息另计，不并入本式）。示例：做空永续 $q_{\text{perp}}=-10{,}000$、$F_{\text{fund}}=10\%$，$q_{\text{short}}=4{,}000$、$r_{\text{borrow}}=5\%$，$\Delta K_{\text{margin}}r_{\text{usd}}=100$，则 $\text{Carry}_{\text{net}}=-(-10{,}000)(10\%)-4{,}000(5\%)-100=1{,}000-200-100=700$（美元/年）；若改为做多永续 $q_{\text{perp}}=+10{,}000$，则为 $-1{,}000-200-100=-1{,}300$（美元/年），正资金费下持有多头为负 Carry。

## 4. 失效方式与常见陷阱

- **样本饥饿自锁**：风控拉宽报价后自身成交样本骤减，滚动 MLE 的 $(A,k)$ 发散，报价进一步失真；须以先验收缩与全市场代理强度兜底。
- **大 tick 品种无视队首价值**：只看微价格偏移就撤单，忽略 $V(q)-V(q_{\text{tail}})$，把做市做成高频无效排队。
- **外部对冲左手打右手**：在 A 场所发 Taker 对冲单推动公允价，瞬间把 B 场所自有挂单变成错价廉价单，被更快第三方套利；对冲腿发出前必须预检并撤销或同步自有跨场所挂单。
- **三项 Carry 异币量纲混算**：币本位资金费、借券费率与美元保证金成本不能直接相加，必须统一计价币并核对正负号方向。
- **模型边界**：Guéant (2017) 与 Campi & Zabaljauregui (2020) 依赖给定模型族、滤波与降维假设；Barzykin et al. (2023) 的纯内部化带依赖客户流统计特性，客户流毒化或外部冲击反馈会使区间失效；Moallemi & Yuan (2017) 不含 Hawkes 自激到达与极端撤墙。

## 关联卡片

- [做市核心模型：Avellaneda-Stoikov 与 GLFT 库存偏斜报价](avellaneda-stoikov-and-glft-mm.md)
- [多资产跨场所做市：交叉偏斜、协方差与对冲矩阵](multi-asset-market-making-cross-skew-and-hedging.md)
- [限价订单簿 LOB 机制、队列优先规则与微价格 Microprice](lob-queue-priority-and-microprice.md)
- [高频回测中的概率队列位置与双边延迟建模](queue-position-and-latency-modeling.md)
- [Markout 曲线与逆向选择实证审计](markout-and-adverse-selection-audit.md)
- [OTC 外汇微结构：Last Look 期权、聚合器泄漏与做市商内部化](otc-fx-microstructure-last-look-and-internalization.md)
