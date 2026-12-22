---
id: risk-prime-brokerage-portfolio-margin-tims-span-rehypothecation-and-trs
title: "主经纪商（PB）融资与组合保证金架构：Reg T / OCC TIMS / CME SPAN 2、140% 再抵押红线与 Equity TRS"
domain: 05-risk-portfolio
subdomain: margin-financing
kind: architecture
markets: [equities, futures, options]
tags: [prime-brokerage, portfolio-margin, tims, span, rehypothecation, total-return-swap, regulation-t, margin-lockup]
evidence: practitioner
sources:
  - "FINRA Rule 4210 (incl. Portfolio Margin § 4210(g)) & OCC TIMS Methodology; Reg T (12 CFR 220)"
  - "CME Clearing SPAN / SPAN 2 (Historical VaR, Scenario & Volatility/Correlation Scaling)"
  - "SEC Rule 15c3-3 (17 CFR § 240.15c3-3, Customer Protection Rule)"
  - "SEC Release No. 33-11253 (2023-10-10, Schedule 13D/13G Modernization) & SEC 2025 Withdrawal of Proposed Rule 10B-1"
  - "lballabio/QuantLib (Modified BSD 3-Clause): ql/instruments/equitytotalreturnswap.hpp (L74–L161)"
updated: 2026-12-22
summary: "保证金不是单一百分比，而是「法定情景网格 + 券商自有加码 - 跨腿抵扣」的可调函数；再抵押上限 140% 只在在岸实体成立，且 TRS 会把监管杠杆与披露同时搬到表外。"
---

# 主经纪商（PB）融资与组合保证金架构：Reg T / OCC TIMS / CME SPAN 2、140% 再抵押红线与 Equity TRS

> **核心判断**：把 PB 保证金当成一个常数（例如“50% 初始、25% 维持”）是量化资金管理的经典事故源。真实的保证金是三个变量的函数：**法定情景网格**（Reg T 的静态比例 / OCC TIMS 的价格压力 / CME SPAN 2 的历史 VaR）、**券商自有加码**（集中度、流动性天数、Hard-to-Borrow）、以及**跨腿与跨账户抵扣权**（是同账户、同 PB，还是分散在三家 PB 的不同子账本里）。三者中变化最快、且在最坏时刻才会暴露的，是第三项：抵扣权可以在危机中被单方面收回，而 140% 再抵押保护也只覆盖在岸实体，不覆盖采用英国法所有权转让（Title Transfer）的离岸账户。

> **监管元信息**：适用辖区 `US (SEC / FINRA / OCC) + CME + 离岸英国法实体`｜关键口径 `Reg T 50% / 4210 25%·30% / TIMS ±15%·±10%·+6%·-8% / 15c3-3 140%`｜建议复核期限 `2027-11-01`。

---

## 1. 三层保证金体系：从静态百分比到多因子 HVaR

| 体系 | 计提方法 | 股票口径压力参数 | 抵扣能力 | 主要脆弱点 |
| :--- | :--- | :--- | :--- | :--- |
| **Reg T（12 CFR 220）+ FINRA 4210 维持** | 静态百分比，按头寸逐笔计提 | 初始 50%；维持多头 25%、空头 30% | 不同个股多空**不互抵** | 对中性组合极度不经济，逼出表外结构 |
| **组合保证金（FINRA 4210(g) / OCC TIMS）** | 在价格压力网格上重估最大理论亏损 | 个股与窄基 `±15%`；非高市值宽基 `±10%`；高市值宽基 `+6% / -8%` | 同标的与高相关腿可抵扣 | 情景网格是**离散**的，尾部相关性突变超网格 |
| **CME SPAN / SPAN 2** | 多因子历史风险价值（HVaR），多年历史窗口 + 波动率/相关性缩放 | 由历史分位与缩放因子内生决定 | 跨品种抵扣能力强 | 保证金**顺周期（Procyclicality）**：波动率抬升即自动追保 |

三个体系的成本差异可以用一个假设例子量出来：一笔 `$10M` 名义的单一股票多头，Reg T 初始保证金为 `$5M`（50%）；同一头寸在组合保证金下若仅适用个股 `±15%` 情景，则约 `$1.5M`。**同一张仓位、3.3 倍的购买力差**——这正是所有“结构化加杠杆”需求的来源，也是所有 PB 风险集中在 TRS 与期权外壳上的原因。

注意 TIMS 的高市值宽基参数是 `+6% / -8%`：**左偏非对称**。对净多头指数型组合而言，这意味着下跌情景计提的保证金高于等幅上涨情景；当实际跌幅超过 8% 网格边界时，保证金不再按静态压力区间线性外推，而是叠加券商没有公开公式的 house add-on。

---

## 2. 广义保证金方程：网格、抵扣与加码

把上面三层的共同结构写成一个式子，可以看清每一个可以“被单方面改写”的项：

$$
M_{\text{total}} = \sum_{g} \max\!\Big(0,\; \max_{s \in \mathcal{S}_g}\big(-\Delta V_g(s)\big)\Big) - \text{CrossOffset}(\mathcal{G}) + M_{\text{house}}
$$

其中 $\mathcal{S}_g$ 是分组 $g$ 的情景集合（TIMS 的离散价格网格，或 SPAN 2 的 HVaR 情景族），单组计提以 0 为下界（锁定浮盈不产生负保证金），$\mathcal{G}$ 是可抵扣分组集合且满足 $0 \le \text{CrossOffset}(\mathcal{G}) \le \sum_g \max(0, \max_s(-\Delta V_g(s)))$，$M_{\text{house}} \ge 0$ 是券商自有的集中度 / 流动性 / HTB 加码。

三处工程含义：

1. **$\max$ 是分组内的，不是组合内的**。分组边界由 PB 定义（按标的、按行业、按相关性聚类），跨分组的净额不一定被承认。
2. **$\text{CrossOffset}$ 是权限，不是权利**。危机中 PB 可以提高相关系数假设或直接取消跨期/跨品种抵扣，效果等同于把该项置零。
3. **$M_{\text{house}}$ 无公开上界**。它是“最后一公里”的裁量权，也是 Margin Lock-up 条款里真正的执行工具。

**量纲自检**：三项均为货币单位，$\max$ 的符号取“最大潜在亏损”为正的保证金金额，与 Reg T 的百分比计提方向一致（亏损为正 → 保证金为正）。

**为什么 25% / 30% 的非对称值得单独一提**：对于 `$10M` 多头 + `$10M` 空头的配对组合（双边总名义 `$20M`），Reg T 初始保证金要求两侧分别满足 50%，合计需 `$10M`（占双边总名义 50%、总杠杆封顶 2 倍）；FINRA 4210 法定维持保证金要求多头 25%（`$2.5M`）+ 空头 30%（`$3.0M`）= `$5.5M`（占单边名义 55%、双边总名义 27.5%）。同样风险的对冲组合在 TIMS 网格下仅按净风险重估，资本占用大幅压缩。这正是配对 / 中性策略在 Reg T 小账户上难以规模化、而在 PB 结构内转向组合保证金或 TRS 外壳的直接经济原因。

---

## 3. 140% 再抵押红线与客户资产隔离

SEC Rule 15c3-3（Customer Protection Rule）的核心是一个**与借方余额挂钩的上限**，而不是“可以随便再抵押”：

$$
V_{\text{rehyp}} \le 1.40 \times D_{\text{net}}, \qquad V_{\text{seg}} \ge \max\!\big(0,\; V_{\text{coll}} - 1.40 \times D_{\text{net}}\big)
$$

其中 $D_{\text{net}}$ 为该保证金客户的净借方余额，$V_{\text{coll}}$ 为客户质押的抵押品价值，$V_{\text{rehyp}}$ 为券商可再抵押部分，$V_{\text{seg}}$ 为必须隔离（不得动用）的部分。

**数值核对（假设例）**：客户以 `$100M` 自有资金加 `$100M` 融资买入 `$200M` 股票（即 $V_{\text{coll}} = 200$、净借方余额 $D_{\text{net}} = 100$，2 倍名义杠杆）。按公式，券商再抵押上限为 `1.40 × 100 = $140M`（占抵押品 70%），剩余 `max(0, 200 - 140) = $60M`（占抵押品 30%）属于超额保证金证券，**必须强制隔离不得动用**。只有当客户杠杆进一步推高至净借方余额达到或超过抵押品价值的 $1 / 1.40 \approx 71.4\%$（即权益占比降至约 28.6% 及以下）时，隔离缓冲才归零、100% 抵押品进入可再抵押池。

**关键边界——这个 140% 不随人走**：SEC Rule 15c3-3 与 SIPA 隔离框架仅适用于受美国在岸证券法管辖的合规账户（且跨国/非美居民账户及机构主经纪商安排的隔离边界须逐份核对签约法律实体与规则适用范围），绝不自动延伸至采用英国法**所有权转让**（Title Transfer）的离岸实体——在 Title Transfer 下抵押品所有权转移给券商，再抵押没有美国式 140% 法定上限。2008 年雷曼兄弟破产处置即凸显了这一辖区鸿沟：伦敦实体（LBIE）的再抵押客户资产被长期冻结在破产程序中，而在岸实体（LBI）的合规证券客户账户通过 SIPA 程序完成了整体平移。**同属一家投行集团下的不同法人实体与各自签署的主经纪商协议，决定了危机时抵押品的法律地位与回收路径完全不同。**

---

## 4. Margin Lock-up 终止触发器与多 PB 碎片化

### 4.1 Lock-up 是“平静期的期权”，不是承诺

典型 PB 融资协议给出一个有限期限的 Margin Lock-up（期限由双方约定）：期间 PB 不得单方面提高保证金比例或强制平仓。但该条款几乎总带有终止触发器，一旦触发即回落到 **On-Demand** 状态：

- **净值回撤触发器**：账户回撤超过协议约定的阈值；
- **集中度触发器**：单一标的或单一因子敞口超过协议约定的比例；
- **交叉违约（Cross-Default）**：在**任何其他 PB** 处发生违约或追保未满足，即可宣告本协议违约——这一条把多 PB 结构变成了风险传导网络。

**事件顺序非常重要**：危机中先发生的是某一家 PB 的追保 → 该追保未满足构成违约 → 其余 PB 依 Cross-Default 条款同时宣告违约并切换到 On-Demand → 全部头寸同时进入可强平状态。**Multi-PB 提供的分散效应在平静期是真实的，在危机中则可能同步失效。**

### 4.2 多 PB 碎片化与子账本因子自中和

设组合在两个 PB 上分别持有“多科技、空价值”的一条腿。合并看是中性因子敞口，但：

- PB-A 只看到多科技子账本 → 计提单边集中度加码；
- PB-B 只看到空价值子账本 → 计提单边集中度加码；
- 两边都看不到可以互相抵扣的另一半。

结果是把一个**自中和（self-neutralizing）的组合**拆成两个**各自看起来高度方向性**的账户，保证金总额高于合并口径，且任意一边的追保无法直接用另一边的浮盈瞬时抵充（浮盈跨机构调拨存在审批与结算时滞）。举例而言，即便多 PB 架构在扩张期显得宽裕，在收缩期也可能同时收到多家相互独立的追保通知，令总流动性需求显著高于合并净额口径。

---

## 5. Equity TRS：把杠杆与披露一起搬到表外

现金结算的场外股票总收益互换（Equity TRS）是这套架构里最关键的一块拼图：**它不受 Reg T 50% 初始保证金约束，也不进入 Form 13F 披露**。基金端现金流（Actual/360）为：

$$
\text{CF}_{t-1 \to t}^{\text{Fund}} = Q(S_t - S_{t-1}) + \psi_{\text{div}} Q D_t - N_{t-1}(\text{SOFR}_{t-1} + s_{\text{TRS}})\frac{\Delta t}{360}
$$

三项分别是：标的的价格损益（$Q$ 为名义股数）、股息补偿（$D_t$ 为该重置期内每股分红，$\psi_{\text{div}} \in (0, 1]$ 为税后股息透传比例）、以及融资成本（$N_{t-1} = Q S_{t-1}$ 为名义本金，$s_{\text{TRS}}$ 为互换利差）。**符号方向的自检**：当 $S_t = S_{t-1}$ 且无股息时，基金端净现金流为负（纯付融资成本），符合“付息换敞口”的经济直觉。

QuantLib 对该结构的实现可直接对照阅读（`lballabio/QuantLib`，Modified BSD 3-Clause）：`ql/instruments/equitytotalreturnswap.hpp`（L74–L161）定义 `EquityTotalReturnSwap` 类，暴露 `nominal()`、`margin()` 与标的 `EquityIndex` 的现金流腿接口。工程上的要点是：**名义本金 $N$ 与抵押品 $M$ 是两个独立输入**，TRS 的杠杆比例完全由 $N / M$ 决定，而 $M$ 又是按第 2 节的保证金方程在互换层面单独算出的——它不进入客户的 Reg T 账户，也不产生 13F 行。

**这里就是杠杆与披露同时消失的位置**：达到法定门槛（如管理规模 `$100M` 以上触发 13F、持股 5% 以上触发 13D/G）的现货经济敞口，走保证金账户会进入公开申报，走现金结算 TRS 则只出现在互换对手方的风险系统里——而每个 PB 只看到自己那一份。

---

## 6. 披露边界的收紧与回退：13F、13D 与 Rule 10B-1

SEC Release No. 33-11253（2023-10-10）现代化修订了 Schedule 13D/13G 的报告时限；虽然 SEC 最终未采纳原拟议自动认定条款（Rule 13d-3(e)），但发布了正式**反规避穿透指引**，明确若现金结算衍生品被用于规避报告义务或附带投票 / 处分控制权安排，仍可依现有 Rule 13d-3 穿透认定受益所有权。同时，SEC 曾提议的大额基于证券的互换（Security-Based Swap）披露规则 **Rule 10B-1 已于 2025-06-12 正式撤回**。

对量化资金架构的直接含义：

- **不要把 TRS 不披露当作长期不变假设**。披露口径在 2023 年后处于“指引收紧、成文规则回退”的拉锯状态，策略的合规设计必须能在两种世界下运行。
- **对手方风险与披露风险不同步**。撤回 10B-1 降低了成文披露负担，但并未改变“单笔 TRS 在每个 PB 处都是隐形”的**信息结构**——而这正是危机传导的物理载体。

---

## 失效边界与量化风控启示

1. **保证金公式的可调项必须建模为状态，而不是参数**：$M_{\text{house}}$、$\text{CrossOffset}$ 与 Lock-up 状态都可在危机中单向恶化。回测/压力测试应至少跑一遍“抵扣归零 + house add-on 翻倍 + Lock-up 失效”的三重叠加情景，而不是只看基线保证金。
2. **140% 只在在岸实体成立**：任何跨越 US/UK/离岸的资金结构，都必须按实体逐个核对其抵押品法律属性（Security Interest vs Title Transfer），并假设离岸部分在危机中不可回收。
3. **Multi-PB 不提供危机分散**：Cross-Default 条款使违约在同一时点跨机构传播；多 PB 的真实价值是扩张期的购买力与信息优势，代价是收缩期的同步追保与因子自中和惩罚。
4. **TRS 的杠杆必须与自营账户合并计量**：按 $N / M$ 计算真实杠杆并纳入全口径集中度，否则会在“每个 PB 都合规”的假象下积累一个无人可见的总敞口。
5. **本卡参数只覆盖美股/CME 制度口径**：TIMS 的 `±15% / ±10% / +6% / -8%` 与 15c3-3 的 `140%` 是法定底线，实际 PB 会在其上叠加可调整加码；其他辖区（EU/UK/亚洲）的客户资产隔离制度差异极大，必须以当地现行规则与协议文本为准。

---

## 关联卡片

- [美股账户、结算、保证金与熔断制度实务：Reg T、组合保证金与 LULD](../04-execution-microstructure/us-equities-account-margin-settlement-and-luld-rules.md)
- [美股融券做空微结构：Reg SHO、Short Rebate 与强制买回](../04-execution-microstructure/us-stock-loan-reg-sho-rebate-and-buy-in-mechanics.md)
- [案例尸检：Archegos 2021（TRS 隐匿杠杆与多 PB 火售）](../07-postmortems-cases/case-archegos-2021-trs-hidden-leverage-and-pb-fire-sale.md)
- [案例尸检：LTCM 1998（高杠杆收敛套利与流动性枯竭）](../07-postmortems-cases/case-ltcm-1998.md)
- [案例尸检：2014 一篮子期权杠杆与税务监管红线](../07-postmortems-cases/case-basket-options-tax-leverage-2014.md)
- [期货与保证金仓位管理](futures-and-margin-sizing.md)
- [OCC STANS 折现曲线修正：SPX 盒式利率、深度实值期权定价与清算保证金](occ-stans-discount-curve-and-option-margin.md)
- [VaR、CVaR 与压力测试](var-cvar-and-stress-testing.md)
- [可转债套利与慢速资本](../02-strategies/multi-asset/convertible-bond-arbitrage-and-slow-moving-capital.md)
