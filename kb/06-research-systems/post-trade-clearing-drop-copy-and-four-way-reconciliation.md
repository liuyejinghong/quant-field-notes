---
id: sys-post-trade-clearing-drop-copy-and-four-way-reconciliation
title: "盘后 T+1 清算、独立 Drop Copy 与四方自动对账分诊"
domain: 06-research-systems
subdomain: accounting-ledger
kind: architecture
evidence: practitioner
markets: [equities, futures, options, multi-asset]
tags: [clearing, t-plus-one, drop-copy, reconciliation, corporate-actions, break-management, dtcc]
sources:
  - "SEC Exchange Act Rule 15c6-2（随 T+1 结算周期 Rule 15c6-1(a) 修订采纳的 T 日当日分配/确认/Affirmation 最终规则，Release No. 34-96930，88 FR 13872，Federal Register 2023-03566），https://www.federalregister.gov/documents/2023/03/06/2023-03566/shortening-the-securities-transaction-settlement-cycle"
  - "DTCC ITP T+1 Affirmation Guidance（Trade Affirmations: Key Questions Answered as T+1 Approaches），https://www.dtcc.com/insights/2024/trade-affirmations-key-questions-answered-as-t1-approaches：T 日 19:00 ET 分配建议基准、21:00 ET DTC Affirmation 截止线（CTM Match-to-Instruct / TradeSuite ID）以进入 CNS 净额结算，超时退化为 NDO（Night Delivery Order，T 日 23:30 ET 截止）或 DDO（Day Delivery Order，T+1）"
  - "CME Group Official Drop Copy 4.0 Functional Specification 与 Drop Copy FAQ，https://www.cmegroup.com/solutions/market-access/globex/trade-on-globex/faq-drop-copy.html：独立只读 FIX 通道复制 ExecutionReport / Ack / Trade Bust；单次 ResendRequest(35=2) 上限 2,500 条、同时仅允许 1 个在途补发、回溯窗口限定为仅当前交易周内且自周日开盘（Sunday start-up）起的 48 小时滚动窗口"
  - "OCC Official Information Memos（#59882 / #58140），https://infomemo.theocc.com/：公司行动导致期权代码重命名（如 MOD 到 MOD1、HOUS 到 COMP1）、交割物变为多成分篮子加碎股现金替代，成分股经 NSCC 结算，现金替代部分由 OCC 延迟结算直至金额确定"
  - "各交易所 Drop Copy 规格、FIX 补发字段与结算周期以各地中央存管与交易所当日规范为准；容差金额、告警红线时刻属从业者经验区间"
updated: 2026-12-13
summary: "盘后对账的价值不在“发现差异”而在“在开盘前把差异变成结构化分类与确定性分录”；四方数据源必须互相独立，Drop Copy 只证明交易所侧真相，绝不覆盖清算商的费用与融资科目。"
---

# 盘后 T+1 清算、独立 Drop Copy 与四方自动对账分诊

> **核心判断**：盘后对账的失效几乎从不是"算错了"，而是**四方数据源被当成了同一件事的四个副本**。实际上它们是四种不同粒度的真相：本地账本记的是"我们以为什么发生了"，Drop Copy 记的是"交易所认为什么发生了"，清算商账单记的是"最终被收费什么"，托管流水记的是"钱真的动了吗"。四条链路任一缺失，差异就会被记成"策略亏损"而不是"未捕获的外部事件"。T+1 把这些差异的处置窗口从两天压到一夜。

| 维度 | 盘中 OMS 对账 | 盘后四方对账 |
| :--- | :--- | :--- |
| 目标 | 挂单/成交状态一致 | 持仓、现金、费用、公司行动一致 |
| 时间预算 | 毫秒到秒 | 小时级，硬截止在开盘前 |
| 差异性质 | 状态机分叉 | 外部事件、费用重算、合约调整 |
| 失败代价 | 重复下单或漏撤 | 带错持仓过夜、交割违约、开盘带病交易 |

---

## 1. T+1 的硬时间线：窗口被压缩，退路有价格

美股进入 T+1 结算后，监管要求与运营建议共同构成一条几乎没有冗余的链路。SEC Rule 15c6-2 要求机构成交在 **T 日当日**完成分配、确认与 Affirmation；DTCC 的运营基准把这条要求落到具体时刻：

| 时刻（ET） | 节点 | 未完成的后果 |
| :--- | :--- | :--- |
| T 16:00 | 连续交易收盘，生成内部成交账本 | 账本不完整则后续全部不可信 |
| T 16:00–16:30 | 拉取独立 Drop Copy 并与本地成交核销 | 漏记成交在 T+1 才暴露 |
| T 19:00 | 多账户分配（Allocation）建议基准 | 分配不全则无法进入中央匹配 |
| T 21:00 | DTC Affirmation 截止（CTM M2i / TradeSuite ID） | 无法进入 CNS 净额结算 |
| T 23:30 | NDO（Night Delivery Order）双边交割指令截止 | 资金占用与操作成本显著上升；错过后须走 T+1 DDO（Day Delivery Order） |
| T+1 开盘前 | 四方对账完成，Break 归零或已分诊 | 带未解决差异开盘 |

**21:00 之后不是"晚一点"，而是换了结算路径**。错过 DTC 截止线的交易无法进入 CNS 的净额结算，只能降级为双边 NDO（Night Delivery Order，T 日 23:30 ET 截止）或 DDO（Day Delivery Order，T+1 日交割）。这条退路的代价是结构性的：净额结算把全市场的应收应付轧差，双边交割则要求逐笔备足券与款，资金占用与 Fail-to-Deliver 风险同时上升。因此在工程上，**21:00 不是给机器的截止线，而是给人留出的介入窗口的终点**：内部告警必须显著早于此，让"未分配"与"未确认"两类问题有时间被人工处置。

从工程视角看，这条时间线决定了一个硬约束：**T+0 盘后到 T+1 开盘前，对账必须是全自动的，人工只处理已分类的例外**。任何需要人工逐笔核对的流程，在这个窗口内都必然失败。

---

## 2. 四方数据源拓扑：四个真相，四条独立链路

```mermaid
flowchart LR
    S1["源 1: 本地 OMS 账本<br/>内部成交与持仓真相"] --> R1{"T 16:30 ET 成交核销<br/>逐笔比对 external_trade_id"}
    S2["源 2: 独立只读 Drop Copy<br/>ExecutionReport / Ack / Trade Bust"] --> R1
    R1 -->|"差异 = 漏记 / 多记 / 已作废"| B1["B1 成交类差异<br/>零容差 阻断该标的开盘"]
    R1 --> ALLOC["T 19:00 分配 -> T 21:00 Affirmation<br/>CTM M2i / TradeSuite 进 CNS"]
    ALLOC --> S3["源 3: PB / FCM / 清算商 T+1 账单<br/>持仓 费用 返佣 融资融券利息"]
    S4["源 4: 托管行现金流水<br/>+ OCC / DTCC 公司行动通告"] --> R2{"T+1 开盘前四方对账<br/>持仓 现金 费用 公司行动"}
    S1 --> R2
    S3 --> R2
    R2 -->|"零差异或容差内"| OPEN["放行开盘交易"]
    R2 -->|"存在 Break"| TRI["Break Taxonomy B1-B5 分诊<br/>P0 阻断 / P1 生成调整分录待审"]
```

四源的角色必须严格区分，混用任意两个都会制造假差异：

**源 1 本地账本**：唯一记录"内部意图"的地方，包括策略归属、成本基础、税务批次。它是自我一致但可能错误的——漏收一条回报时，账本内部毫无矛盾。

**源 2 Drop Copy**：唯一记录"交易所侧发生了什么"的地方，也是**独立于交易进程**的关键价值所在。以 CME Drop Copy 4.0 为可核验的样本：它是独立的只读 FIX 通道（下单请求会被拒绝），实时复制源会话的 `ExecutionReport`、`Ack` 与 **Trade Bust**（成交作废）报文。三个规格数字决定了它的工程边界：

1. **单次 `ResendRequest(35=2)` 上限 2,500 条消息**。剧烈波动日一次断连数分钟就可能产生数万条回报，朴素的"从头全量重发"请求会被直接拒绝或截断。
2. **同时仅允许 1 个在途补发请求**。因此补发必须是串行的窗口队列，不能并发拉取。
3. **回溯窗口限定为仅当前交易周（current business week only）且自周日开盘（Sunday start-up）起的 48 小时滚动窗**。这意味着周日开盘后的周一成交在周二仍可回补，但**上一交易周（周五及之前）以及超出 48 小时滚动窗口的历史回报**将永久无法从 Drop Copy 找回。

这三点合起来给出一个具体结论：**Drop Copy 的可靠性依赖于"断连持续时间"而非"断连次数"**。正确实现是分段窗口化补发（每批显著低于 2,500、串行等待上一批完成），并在 T+0 盘后立刻落盘校验；把"最终兜底"交给清算商账单，但不要指望它逐笔还原盘中时序。

**源 3 清算商账单**：唯一权威的费用与融资科目来源。Drop Copy 只提供交易所实时成交副本，**不包含** FCM/PB 收取的隔夜融资利息、返佣结算与跨所保证金调整。把 Drop Copy 当成"完整真相"是最常见的架构错误：它会让费用类差异永远没有对手方。

**源 4 托管行现金流水与公司行动通告**：唯一记录"钱实际动没动"与"合约被如何调整"的来源。OCC 的调整合约（例如分拆合并后 `MOD` 变为 `MOD1`，交割物变成多成分篮子加碎股现金替代；其中成分股经 NSCC 结算，现金替代部分由 OCC 延迟结算直至最终金额确定）只能从 OCC Information Memo 获知，任何内部推导都不可靠。

---

## 3. 五类差异的分类学与处置契约

对账引擎的输出必须是**结构化分类 + 确定性处置路径**，而不是"仓位不平"这样的文本告警。分类的价值在于每一类有完全不同的容差、阻断规则与分录形式。

| 类别 | 典型诱因 | 容差与阻断 | 处置动作 |
| :--- | :--- | :--- | :--- |
| B1 成交差异 | 漏收回报、Trade Bust 作废、盘后改价、后台手工强平 | 零容差，P0 阻断该标的开盘 | 以 Drop Copy 与清算商账单交叉印证，按 `external_trade_id` 补录或冲销，绝不原地删改历史分录 |
| B2 费用与返佣 | 本地静态费率表 vs 实际阶梯成交量、maker/taker 净返佣、监管规费 | 复合容差（下限 + 比例 + 绝对封顶），超出报 P1 | 以清算商账单为准生成差额调整分录，并触发本地费率表版本核查 |
| B3 融资类科目 | 隔夜资金费、借券费（按当日盯市市值重算）、多币种保证金利息 | 清算商主导科目，本地仅做合理性边界校验 | 解析账单明细写入融资费用与资金损益科目；日费率跳变异常升级核查 |
| B4 公司行动与合约调整 | 分红预扣税、拆并股、分拆、并购现金替代、退市分配、OCC 非标调整 | 零自动静默覆盖，P0/P1 | 冻结旧代码交易，生成双时态调整分录（迁移成本基数、挂新证券 ID 与多成分交割物映射），延迟结算现金挂应收科目 |
| B5 在途现金与结算错配 | T+1 股票交割款、跨币种 FX 交割、出入金在途、交易日口径与结算日口径混用 | 仅超期（如 T+2 仍未交割）升级 P0 | 核对未结算清单，区分正常在途与真实交割违约 |

### 3.1 B2 的复合容差设计

费用差异的容差若只用单一口径会顾此失彼：单一**相对**容差（如 0.5 bps）在小额账单上趋近零金额，正常几美分的舍入就会触发噪声 P1，而在超大名义额账单上 0.5 bps 又高达数千美元（可能静默漏掉真实计费错误）；单一**绝对**容差（如 1 美元）则在大额账单上把全部正常小数舍入都升为 P1。工程上采用带绝对下限与封顶的复合容差（下限、比例与上限均为从业者经验区间，按账户规模标定）：

$$\lvert \Delta \text{fee} \rvert \le \min\!\Big(C_{\max},\; \max\big(1,\ 0.5\,\text{bps} \times \text{notional}\big)\Big)\ \text{(USD)} \;\Rightarrow\; \text{自动挂入费用差异科目}$$

超出容差的差异进入 P1 队列，但**当天仍以清算商账单入账**，同时在内部保留"预期费用"与"实际费用"两套数值供费率表校准。顺序不能反：先按本地预期入账再等对账修正，会让 T+1 的现金视图整体偏移，而 B5 的在途识别依赖现金视图。

### 3.2 B4 是全部分类里唯一不能自动化到底的

其余四类都可以用"差额自动过账 + 事后审计"收敛，B4 不行，原因是它改变的是**合约的定义**而不是数值。OCC 把 `MOD` 调整为 `MOD1`、把交割物从单一正股改成多成分篮子加现金替代后，`MOD1` 的合理价格不再等于原正股价格；此时任何"按原代码重新定价/重新计算风险"的自动动作都会产生看似精确的错误结果。

因此 B4 的处置契约是：**先冻结，后映射，最后才恢复**。冻结旧代码的交易与定价，建立"调整后合约 → 多成分交割篮子"的映射，把延迟结算的现金部分挂到应收科目（在现金最终确定前**绝不计入可用保证金**），确认 OCC 通告与清算商持仓变动一致后才恢复交易。这条规则同时是盘中风险引擎的前置条件：Greeks 与保证金计算若还按原正股定价 `MOD1`，得到的是失真到无意义的 Delta。

### 3.3 B5 需要两套现金余额

交易日口径与结算日口径的混淆会制造大量假差异，因为在 T+1 下两者永远不相等。正确做法是显式维护两个余额并给出可校验的桥接关系：

$$C_{\text{settle}}(t) = C_{\text{trade}}(t) - \sum_{p \in \text{pending}(t)} \sigma_p \, a_p$$

$\sigma_p = +1$ 表示应收（卖出待收款）、$-1$ 表示应付（买入待付款），$a_p$ 为单笔交割金额。两套余额都必须能回答"当前可动用多少"这个不同的问题：交易口径回答"我还能买多少"（受结算前限制），结算口径回答"我明天实际有多少钱"。**只有超期未交割（即真正的 Fail-to-Deliver / Fail-to-Receive）才升级为 P0**，把正常在途一律当差异，会让对账系统在每天开盘前制造几十条噪声告警，最终被忽略——这是对账系统最常见的死法。

---

## 4. 陷阱与失效边界

1. **用 Drop Copy 替代清算商账单**。Drop Copy 是交易所成交副本，不含融资、返佣、监管规费与跨所保证金调整。把它当完整真相，B2/B3 类差异将永久无解，且系统会"自我证明"为对账通过。
2. **对账引擎只输出总数差异**。`positions_match=false` 这种输出无法驱动处置。必须输出"标的 × 类别 × 差异量 × 建议动作 × 阻断级别"，否则每个 Break 都要人工回到原始报文重新分析，而窗口只有一夜。
3. **Trade Bust 被当成普通撤单**。Trade Bust 作废的是一笔已成交的交易，后续的持仓、成本基础、税务批次、已计提费用全部要回滚；把它当"撤单"处理会留下一笔幽灵持仓，而这类持仓在 T+1 账单上表现为"券商多了一个仓位"，方向相反。
4. **补发请求并发化**。CME Drop Copy 只允许 1 个在途补发，并发请求会被拒绝并可能进一步拉长恢复时间。相应地，补发队列必须有速率与批量上界（2,500 条是硬上限，实务应留余量）。
5. **把 48 小时当前交易周窗口当作可依赖的存储**。它只是短期补发窗口，不是历史归档。所有落盘的成交必须在本地持久化并可回放，否则跨过周末或超出 48 小时滚动窗后，上一交易周（周五及之前）及超时区间的回报将彻底不可恢复。
6. **公司行动按数值差异处理**。B4 的本质是身份与合约定义的变更，差额过账无法表达"交割物变成了篮子"。这类差异必须走结构化映射表（新代码 → 成分与权重），并与[证券主数据与历史身份映射](security-master-and-historical-identifiers.md)的标识符映射共用一套真相。
7. **对账通过即放行，不检查对账本身的完整性**。若某标的当天根本没有出现在任一源里，它对账"无差异"。放行条件必须包含"覆盖率"：当日应有持仓/应有成交的标的全集都必须被至少两个源覆盖。
8. **跨司法辖区与跨交易所的边界**。本节时间线只适用于美国证券 T+1 市场：欧洲、亚太的结算周期与中央存管截止时刻各不相同，跨国策略必须按市场分别配置截止线与退路，不能共用一套时钟。同理，Drop Copy 的具体报文规格、补发上限与作废报文语义按交易所而异——本卡以 CME Drop Copy 4.0 为可核验样本，其他交易所必须逐个对照其官方规范，**不得把 CME 的数字外推到 Nasdaq / NYSE / Eurex**。此外，清算商账单的文件格式与科目粒度属机构合约约定，公开资料无法给出通用字段表，这部分必须以实际账单为准做适配。

---

## 关联卡片

- [实盘 OMS 对账与恢复：未知回执分类、启动与周期对账、保护单绑定与硬重启损失矩阵](live-oms-reconciliation-and-recovery.md)
- [事件溯源复式记账交易账本：科目表、逐币种守恒、双时态与落地](event-sourced-double-entry-trading-ledger.md)
- [税务批次（Tax Lots）、成本基础与券商年结对账规范](../04-execution-microstructure/tax-lots-cost-basis-and-broker-reconciliation.md)
- [FIX / SBE / ITCH 线协议与会话恢复：141=Y 陷阱与四级延迟调优 ROI](wire-protocols-fix-sbe-itch-and-latency-tuning-roi.md)
- [证券主数据与历史身份映射：PERMNO、FIGI、代码复用与双时态重放](security-master-and-historical-identifiers.md)
- [主经纪商（PB）融资与组合保证金架构：Reg T / OCC TIMS / CME SPAN 2 与再抵押红线](../05-risk-portfolio/prime-brokerage-portfolio-margin-tims-span-rehypothecation-and-trs.md)
- [盘中实时组合风险、期权 Greeks 曲面与二维压力网格流式引擎](realtime-portfolio-risk-greeks-and-stress-streaming.md)
