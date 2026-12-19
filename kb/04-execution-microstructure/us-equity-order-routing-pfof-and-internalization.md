---
id: exec-us-equity-order-routing-pfof-and-internalization
title: "美股订单路由、Wholesaler 内部化与 PFOF：价格改善、Make-Take 利益冲突与 Rule 605 审计"
domain: 04-execution-microstructure
subdomain: order-routing
kind: concept
markets: [equities]
tags: [order-routing, pfof, wholesaler, internalization, make-take, rule-605, rule-606, effective-spread, price-improvement, sub-penny, bjzz]
evidence: peer-reviewed
updated: 2026-12-17
summary: "零佣金不等于零成本：零售单被批发商以次美分内部化通常可获 NBBO 内侧价格改善（E/Q < 1），但跨券商来回执行损耗仍相差近 6.5 倍，叠加 Make-Take 返佣路由冲突与 BJZZ 方向误判，必须用 Rule 605/606 实测审计。"
sources:
  - "Schwarz, C., Barber, B. M., Huang, X., Jorion, P., & Odean, T. (2025). The 'Actual Retail Price' of Equity Trades. Journal of Finance, 80(5)."
  - "Battalio, R., Corwin, S. A., & Jennings, R. (2016). Can Brokers Have It All? On the Relation between Make-Take Fees and Limit Order Execution Quality. Journal of Finance, 71(5), 2193-2238."
  - "Dyhrberg, A. H., Shkilko, A., & Werner, I. M. (2025). The Retail Execution Quality Landscape. Journal of Financial Economics, 168, 104051."
  - "Boehmer, E., Jones, C. M., Zhang, X., & Zhang, X. (2021). Tracking Retail Investor Activity. Journal of Finance, 76(5), 2249-2305."
  - "Barber, B. M., Huang, X., Jorion, P., Odean, T., & Schwarz, C. (2024). A (Sub)penny for Your Thoughts: Tracking Retail Investor Activity in TAQ. Journal of Finance."
  - "SEC Rule 605 (2024 Amendments, Regulation NMS) & SEC Rule 606 / Rule 612 (Sub-Penny Rule)"
  - "SEC Order Approving the IEX D-Limit Order Type (2020) & Citadel Securities LLC v. SEC, U.S. Court of Appeals for the D.C. Circuit (July 2022)"
  - "SEC Release Nos. 34-101070 (2024-09-18) & 34-105656 (2026-06-11, Rule 610(c)/612 compliance extended to Nov 2027); Cboe Global Markets, Inc. v. SEC, No. 24-1350 (D.C. Cir. 2025-10-14)"
---

# 美股订单路由、Wholesaler 内部化与 PFOF：价格改善、Make-Take 利益冲突与 Rule 605 审计

> **核心判断**：**零佣金 ≠ 零成本**。美股执行质量的核心决定因素是订单流毒性分割、批发商梯队报价、Make-Take 返佣路由冲突与 Rule 605/606 实测审计，而非单一的“有无 PFOF”标签。85,000 笔零佣金同步实盘实验显示，不同券商的平均来回执行成本跨度接近 6.5 倍，差异来源是批发商给各券商的价格改善档位，而不是“是否收 PFOF”。

---

## 1. 美股双轨结构：Lit Exchange 与 Wholesaler 内部化（Reg NMS Rule 612）

美股零售订单有两条互斥的撮合轨道：**公开交易所（Lit Exchange）** 必须公开报价并受 NBBO 的 Order Protection 约束；**场外批发商（Wholesaler / Internalizer）** 不公开报价，以自有账户作为对手方接下券商路由过来的零售单，成交经 TRF（Trade Reporting Facility）报送。两条轨道被 **Rule 612（Sub-Penny Rule）** 的不对称约束分开：该规则约束的是“报价”而非“成交”，因此股价 $\ge 1$ 美元时交易所不得以次美分报价（最小报价增量 `$0.01`），批发商却可以在 NBBO 内侧以次美分（如 `$0.001`）成交，向散户让渡 **价格改善（Price Improvement）**。

| 维度 | 公开交易所（Lit Exchange） | 场外批发商（Wholesaler / Internalization） |
| :--- | :--- | :--- |
| 报价义务 | 公开报价，受 Rule 612 最小增量 `$0.01` 约束 | 不公开报价，以自有账户为对手方 |
| 成交价位 | 美分网格上的 NBBO 或更优 | NBBO 内侧任意次美分价位（价格改善） |
| 成交回报 | 交易所逐笔成交 | 经 TRF 报送，TAQ 中记为场外成交 |
| 收费结构 | Maker-Taker / Taker-Maker 接入费与返佣 | 以 PFOF 向券商付费购买订单流，或与券商约定其他结算安排 |
| NBBO 保护 | Rule 611 禁止以劣于 NBBO 的价格自动成交 | 同样不得劣于 NBBO，但可在价差内部自由定价 |

对主动买单，记 NBBO 卖价为 $A_t$、中间价为 $M_t$，批发商以 $P_{\text{fill}} \le A_t$ 成交，则价格改善与有符号有效价差严格满足：

$$
\text{PI}_t = A_t - P_{\text{fill}} \ge 0, \qquad \text{ES}_t = 2(P_{\text{fill}} - M_t) = \text{QS}_t - 2\,\text{PI}_t
$$

当价格改善超过半个报价价差（$\text{PI}_t > \tfrac{1}{2}\text{QS}_t$）时有效价差才会转为负值；对绝大多数市价单而言，价格改善仍在半价差以内（$0 < \text{E/Q} < 1$），只是缩小了净点差成本而非免费倒贴。

---

## 2. 低毒性分割与 PFOF 经济学（双向实证平衡）

PFOF（Payment for Order Flow，订单流付费）能持续存在的前提，是批发商从零售流赚到的毛价差大于其承担的逆向选择与流量成本。沿用 §1 符号，零利润近似下主动买单的单边金额分解为：

$$
\underbrace{\tfrac{1}{2}\text{QS}_t - \text{PI}_t}_{\text{批发商相对中价捕获的毛价差}} = \underbrace{(M_{t+\Delta} - M_t)}_{\text{Price Impact（逆向选择）}} + \underbrace{\text{PFOF}_t + \text{Cost}_t + \text{Profit}_t}_{\text{付给券商与自留}}
$$

零售流的 **价格冲击（Price Impact）** 项越小，右边留给 PFOF 与价格改善的空间就越大——这是低毒性分割的经济基础，但让渡多少取决于竞争与合同，而非必然。

- **正面机理与竞争约束**：Dyhrberg, Shkilko & Werner (2025, *JFE* 168, 104051) 指出零售流知情含量低，其价格冲击显著低于发往公开交易所的流；在券商“批发商轮盘（Wholesaler Wheels）”的监控竞争下，批发商确实把部分低毒性红利以次美分价格改善让渡给散户。Ernst、Spatt & Sun 对“强制逐笔拍卖”提案的理论分析同时警示：粗暴拆散批发商的捆绑定价，可能削弱对小盘低流动性股票的交叉补贴。
- **隐藏成本鸿沟（零佣金实盘实验）**：Schwarz, Barber, Huang, Jorion & Odean (2025, *JF* 80(5)) 在 5 家券商的 6 个账户提交 **85,000 笔**同步实盘市价单，全部零佣金，不同券商的平均来回执行收益却落在 `-7 bps` 至 `-46 bps`（即单次来回净执行损耗 `7 bps` 至 `46 bps`，相差近 6.5 倍）。关键发现：差异主要来自**批发商对不同券商系统性给出不同档位的价格改善**，而非单纯是否收取 PFOF。
- **毒性分割的推论**：低毒性零售流被批发商截走后，留在公开交易所的残余流价格冲击更高——在同一标的的公开盘口做被动提供方（做市、Maker-First）面对的是被逆向选择加权过的流，不能用“零售单很干净”的直觉为交易所挂单辩护。

---

## 3. 限价单的隐性杀手：Make-Take 返佣路由冲突

市价单的执行质量由批发商定价决定，非即时成交限价单（Non-Marketable Limit Order）则取决于券商把它挂到哪个场所。美股主流交易所采用 **Maker-Taker 模式**（向吃单方收高费、向挂单方返佣），券商作为挂单方收到返佣。Battalio, Corwin & Jennings (2016, *JF* 71(5)) 的 *Can Brokers Have It All?* 揭示的利益冲突链如下：

| 路由环节 | 高返佣 Maker-Taker 交易所 | 低费率 / 倒挂费率（Inverted / Taker-Maker）场所 |
| :--- | :--- | :--- |
| 吃单方费率 | 最贵：主动流被费率驱离到别处 | 低费或吃单返佣：主动流被吸引而来 |
| 券商激励 | 挂单返佣最大化，成为默认路由首选 | 无返佣甚至倒贴，券商缺乏路由动机 |
| 非即时成交限价单 | **最后才被扫到**：成交率显著下降 | 同等限价单成交更快 |
| 执行质量 | 已实现价差（Realized Spread）系统性恶化 | 同等限价单质量更好 |

- **冲突本质**：券商对客户的 Best Execution 义务（FINRA Rule 5310）与返佣最大化在路由决策上直接对立；成交率下降是客户承担的不可见机会成本，返佣让利无法弥补。
- **可审计信号**：把自有非即时成交限价单按场所分桶，比较成交率、成交等待时间与已实现价差；若高返佣场所成交率显著偏低而券商返佣收入为正，即命中该冲突。
- **工程对策**：把非即时成交限价单的默认路由与返佣解耦——按各场所历史成交率与已实现价差而非返佣排序，并对每个场所的成交率设下限告警；返佣收入单独入账，不得抵减滑点预算。

---

## 4. 场外次美分 TRF 数据的衍生因子与致命误判（BJZZ vs 报价中价修正）

- **BJZZ 算法（Boehmer, Jones, Zhang & Zhang 2021, *JF* 76(5)）**：利用场外 TRF 次美分成交识别散户主动买卖流（下称 BJZZ 算法），其样本内基于散户失衡的多空组合在未来一周存在约 `10 bps` 的跨截面预测收益。
- **识别逻辑**：场外次美分价格主要来自 §1 的批发商内部化价格改善，因此在 TAQ 中构成散户主动流的指纹；指纹成立的前提是 Rule 612 的报价/成交不对称，换市场即失效。
- **重磅纠偏（Barber, Huang, Jorion, Odean & Schwarz 2024, *JF*）**：用 2021-12 至 2022-06 的 **85,000 笔**真实零售成交实测原始 BJZZ 算法，暴露三大失真：

| 检验维度 | 原始 BJZZ 次美分算法 | NBBO 报价中价法（Quoted Midpoint Method） |
| :--- | :--- | :--- |
| 真实零售成交识别率 | 仅 `35%` | 约 `35%`（覆盖率不变） |
| 已识别成交的买卖方向误判率 | `28%` | `5%` |
| 失衡无信息量的股票占比 | `30%` | `0`（全部股票恢复有效信息量） |

- **结论**：方向判定必须以 NBBO 报价中价为锚，而不是原始次美分规则；即便修正后识别覆盖率仍只有约 `35%`，因子度量的只是零售流的一个子集，不能当作全量散户失衡。

---

## 5. 实盘券商选择与 Rule 605 / Rule 606 审计清单

| 路由策略 | 适用订单类型 | 显性成本 | 隐性成本与风险 |
| :--- | :--- | :--- | :--- |
| **默认零佣金批发商路由** | 小额零售市价单、可立即成交限价单（Marketable Limit） | 零佣金 | 质量取决于券商与批发商的合同档位：跨券商来回净执行损耗 `7` 至 `46 bps`（来回收益 `-7` 至 `-46 bps`）；非即时成交限价单通常被转送公开市场，不享受价格改善 |
| **公开高返佣 Maker-Taker 交易所** | 非即时成交限价单（如目标价止盈） | 低或负 Maker 费 | 返佣驱动的路由使挂单最后才被扫到，成交率与已实现价差双降（Battalio et al. 2016） |
| **倒挂费率场所 / IEX Speed-Bump** | 非即时成交限价单、被动做市报价 | 吃单返佣或低费 | 主动流被低费率吸引、成交更快；固定入单延迟削弱延迟套利，但成交仍取决于该场所的流量份额 |
| **Midpoint Peg 暗池挂单** | 大额、不急、可在 NBBO 中价成交的限价单 | 低费、通常无返佣 | 零报价价差、无显性冲击，但没有价格改善且成交率不确定，订单信息暴露给暗池运营方 |

- **Rule 606（券商季度公开报告）**：重点核查 Rule 606(a) 季报中各执行场所的订单路由占比、按订单类型分列的 **每百股净付款（Net Payment per 100 Shares）**（正值表示券商从场所收款，市价单与限价单必须分开读），以及“与场所重大付费关系”的文字披露。
- **Rule 605（场所月度报告，2024 修订）**：按订单类型与规模分桶披露有效价差、报价价差、价格改善与成交速度；修订后新增 `50ms / 1s / 15s / 1m / 5m` 五窗口 **Realized Spread** 与标准化 **E/Q 比率**（定义与判读见 [TCA 卡](slippage-decomposition-tca.md)）。
- [ ] **自有成交复算**：以成交瞬间 NBBO 中价为锚计算有符号有效价差，与场所 Rule 605 披露逐月对照；若系统性偏离，先追查路由去向再质疑场所统计。
- [ ] **零售流因子前置检验**：以报价中价法重判买卖方向并报告识别覆盖率，严禁直接采用原始 BJZZ 次美分口径的失衡信号。
- [ ] **跨券商对照**：用同一组同步订单在多家券商同时下市价单，按 Schwarz et al. (2025) 的设计比较各自的来回执行成本，而不是比较佣金表。

### 场所级反延迟套利设计：IEX `350µs` Speed Bump 与 D-Limit

美股唯一大规模落地的「场所内反延迟套利」设计来自 IEX，机制由两块拼成：

- **`350µs` 速度缓冲（speed bump）的非对称生效点**：外部成员发往 IEX 的入单与撤单统一经过约 `350µs` 盘绕光纤（coiled fiber），而 IEX 内部撮合/重定价引擎直连外部交易所行情、**不经此缓冲**。单纯对称延迟所有订单无法阻止抢跑；正是这一「外部入单过缓冲、内部重定价直连外盘」的不对称窗口，让 IEX 能在抢跑单抵达前完成挂钩单与 D-Limit 的自动改价。
- **Crumbling Quote Signal（CQS）+ D-Limit**：CQS 预测某个报价是否处于「即将失效」状态（大概率在极短时间内被信息性成交打穿），信号触发时 D-Limit 订单自动按新的保护价重新定价，而不是按已陈旧的限价被动成交。D-Limit 于 2020 年获 SEC 批准，并在 *Citadel Securities LLC v. SEC*（D.C. Cir.，2022 年 7 月）判决中获得维持——这一监管确定性是它区别于绝大多数市场设计提案的关键。
- **边界必须写明**：speed bump 只保护**经过本场所撮合**的那部分订单。若某标的的绝大部分主动流仍在其他连续场所，本场所的做市报价依旧会被跨场所抢跑打穿，因此「上了 speed bump 就安全」是错的。它能降低被抢跑的频率，但不消除跨场所延迟套利——租金定义与设计对比见 [延迟套利竞赛与市场设计](latency-arbitrage-races-and-market-design.md)。
- **对做市商的实际含义**：在本场所挂单相当于获得一层「不会被跨场所抢跑」的局部保险，但也意味着放弃其他场所的价格发现与流量；这也是 Rule 605 统计必须按场所分桶、不能汇总成一个数的原因。
- **监管动态补充（Rule 610(c) / 612 与倒挂场所）**：SEC 于 2024-09 通过将 Access Fee Cap 从 30 mils 下调至 10 mils 及半美分报价规则（`34-101070`），经 D.C. 巡回法院 2025-10 维持后，SEC 于 2026-06（`34-105656`）将合规日延期至 **2027 年 11 月首个交易日** 并同期提出评估废除 Rule 611；2027-11 前 Maker-Taker 与 Inverted 场所队列博弈（含 Battalio, Corwin & Jennings 2016 路由冲突实证）及 ATS 暗池与 Wholesaler 份额切分详见下联两卡。

---

## 6. 失效方式与反面证据

- **把“不收 PFOF”直接等同于“最优执行”**：Schwarz et al. (2025) 的零佣金实验证明执行成本跨券商相差近 6.5 倍，决定因素是价格改善档位而非 PFOF 标签。
- **误以为“把零售单全赶回公开盘口一定省钱”**：Dyhrberg et al. (2025) 的低毒性证据与 Ernst、Spatt & Sun 的交叉补贴警示指向同一风险——强制逐笔拍卖可能让小盘低流动性股票失去现有的价格改善。
- **在宽价差小盘股裸下市价单指望批发商救场**：价格改善是相对于报价价差的让渡，面对 `20–50 bps` 量级的宽价差，次美分级改善只是杯水车薪；应改用限价单或拆单。
- **直接拿原始 BJZZ 次美分算法做实盘零售流因子**：`28%` 符号错判加仅 `35%` 识别率，会让失衡因子在近三成股票上退化为噪声。
- **跨市场误用**：加密 CEX 与期货没有 NBBO、没有 Rule 612 次美分限制，也不存在 Wholesaler 内部化结构，本卡的 Rule 605/606 审计方法在这些市场不适用。

---

## 关联卡片

- [交易成本分析 TCA：价差、延迟、市场冲击与逆向选择四项拆解](slippage-decomposition-tca.md)
- [Markout 曲线与逆向选择实证审计](markout-and-adverse-selection-audit.md)
- [美股账户、结算、保证金与熔断制度实务](us-equities-account-margin-settlement-and-luld-rules.md)
- [限价订单簿 LOB 机制、队列优先规则与微价格 Microprice](lob-queue-priority-and-microprice.md)
- [Maker-First 被动限价执行与逆向选择控制](maker-first-and-adverse-selection.md)
- [跨场所智能订单路由（SOR）：费率修正合并簿、延迟均衡化与抵押品影子成本路由](multi-venue-sor-latency-equalization-and-collateral-routing.md)
- [延迟套利竞赛与市场设计：CLOB 结构性租金、租金测度与批次拍卖 / Speed Bump / D-Limit 响应谱](latency-arbitrage-races-and-market-design.md)
- [HFT 公司经济学与速度层级：单户 P&L 解剖与赢家通吃的延迟排名](hft-firm-economics-and-speed-hierarchy.md)
- [倒挂费率场所（Inverted Venues）、复杂订单类型与队列经济学](inverted-venues-complex-order-types-and-queue-economics.md)
- [暗池（ATS）与加密 Block RFQ 微结构：中点撮合、Ping 探测防御与逆向选择博弈](dark-pools-ats-pinging-and-crypto-rfq-adverse-selection.md)
- [加密 CEX/DEX 订单流分层、RPI（零售价格改善）双轨盘口与链上防毒流工具箱](crypto-rpi-orderflow-segmentation-and-anti-toxic-design.md)
- [非对称减速带（Asymmetric Speed Bump）微观结构均衡、幽灵流动性与跨所负外部性](asymmetric-speed-bumps-and-fragmented-liquidity-externalities.md)
- [美股 23/5 隔夜交易微结构：五家 NMS 交易所时段、隔夜 LULD、SIP/TRF 滚动与订单类型边界](us-equities-23-5-overnight-market-structure.md)
