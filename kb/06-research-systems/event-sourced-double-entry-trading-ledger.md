---
id: sys-event-sourced-double-entry-trading-ledger
title: "事件溯源复式记账交易账本：科目表、逐币种守恒、双时态与 TigerBeetle/PostgreSQL 落地"
domain: 06-research-systems
subdomain: accounting-ledger
kind: architecture
markets: [crypto-perp, crypto-spot, futures, equities]
tags: [double-entry, event-sourcing, ledger, bitemporal, idempotency, tigerbeetle, postgresql, chart-of-accounts, fx-clearing]
evidence: practitioner
sources:
  - "TigerBeetle (Apache-2.0), src/tigerbeetle.zig: Account extern struct (id/debits_pending/debits_posted/credits_pending/credits_posted 均为 u128、ledger 分区)、AccountFlags（linked、debits_must_not_exceed_credits、credits_must_not_exceed_debits）、Transfer（pending_id、user_data_64、pending/post_pending_transfer/void_pending_transfer）、CreateTransferResult 溢出结果码 overflows_debits_posted / overflows_credits_posted；https://docs.tigerbeetle.com/coding/data-modeling/"
  - "Martin Fowler (2005), Event Sourcing, https://martinfowler.com/eaaDev/EventSourcing.html"
  - "Martin Fowler (2021), Bitemporal History, https://martinfowler.com/articles/bitemporal-history.html"
  - "Richard T. Snodgrass (2000), Developing Time-Oriented Database Applications in SQL, https://cs.arizona.edu/~rts/tdbbook.pdf"
  - "Square Engineering (2019), Books: An Immutable Double-Entry Accounting Database Service, https://developer.squareup.com/blog/books-an-immutable-double-entry-accounting-database-service/"
  - "PostgreSQL Documentation, CREATE TRIGGER (CONSTRAINT TRIGGER ... DEFERRABLE INITIALLY DEFERRED), https://www.postgresql.org/docs/current/sql-createtrigger.html"
  - "IFRS Foundation, IAS 21 The Effects of Changes in Foreign Exchange Rates, https://www.ifrs.org/issued-standards/list-of-standards/ias-21-the-effects-of-changes-in-foreign-exchange-rates/"
  - "Modern Treasury (2026), Why Sub-Account Reconciliation Breaks, https://www.moderntreasury.com/journal/why-sub-account-reconciliation-breaks-at-100-accounts-and-how-to-design-it-so-it-doesn-t"
updated: 2026-12-13
summary: "交易账本的正确性来自追加写的复式分录加逐币种借贷守恒，而不是可变余额表；再叠加双时态与幂等键，才能同时回答已发生什么、当时以为发生了什么。"
---

# 事件溯源复式记账交易账本：科目表、逐币种守恒、双时态与 TigerBeetle/PostgreSQL 落地

> **核心判断**：交易系统的账本层不应是"一张可以 `UPDATE` 的余额表"，而应是**只追加的分录流**：每一笔经济事件被翻译成至少两条借贷分录，逐币种借方合计等于贷方合计，账户余额只是分录的派生投影。可变余额表把四个独立问题（守恒、并发、可重放、纠错留痕）压缩成一个不可审计的数值；复式加事件溯源把它们拆回各自可验证的形态。

| 维度 | 可变单式余额表 | 追加写复式事件溯源 |
|---|---|---|
| 正确性来源 | 每次写入的调用方自觉 | 结构约束：逐币种借贷恒等，违反即拒 |
| 并发 | 读-改-写丢失更新 | 不可变插入，冲突只发生在约束校验点 |
| 历史风险快照 | 无法重建，只能重新计算覆盖 | 按 `posting_time` / `event_time` 重放即得 |
| 纠错 | `UPDATE` 覆盖，原值消失 | 冲销 + 重述，两笔都留在日志里 |
| 审计成本 | 需要额外对账才能证明 | 对账退化为"检查分录流是否闭合" |
| 代价 | 简单 | 写入量放大、需要快照压缩、读路径需要投影 |

---

## 1. 可变余额表的五种失效方式

| 失效方式 | 机制 | 可观测症状 | 复式加事件溯源如何消除 |
|---|---|---|---|
| 无守恒约束 | 余额表只有"某账户现在的数"，没有"钱从哪来、到哪去"。单边 `UPDATE balance SET cash = cash - 100` 少写对手方也照样成功 | 总资产与现金流、券商对账单长期小偏差，逐笔无法定位 | 分录必须成对，且同一币种借贷两侧合计相等；单边写入在结构上无法表达 |
| 丢失更新 | 并发读-改-写：两个事务读到同一旧余额，后提交者覆盖前者的扣减 | 高频小额出入金/手续费场景下余额莫名偏高，事后无法复现冲突点 | 追加插行而不覆盖行；守恒断言在提交时校验，冲突要么被拒要么可重排 |
| 历史不可复现 | 风险与归因只存"当前口径"，每次口径变更就重算覆盖 | 事后无法回答"当天 14:32 风控看到的是哪个仓位" | 分录带时间戳，任何历史视图都是过滤 + 折叠，不需要重算 |
| 破坏性纠错 | 发现错账直接改旧的值为新值 | 审计日志中出现"数字变了但没人知道为什么"，错误金额与错误来源一并消失 | 冲销分录（完全镜像）+ 重述分录，错误版本仍可查询 |
| 隐式混币 | 单列 `balance` 同时承载多个币种，或成本与数量混在同一数值 | 汇率一变，账本内部就不闭合；数量与成本互相污染 | 币种是一等维度，逐币种独立守恒；数量与成本分属两个不相交的账本维度（见第 2 节） |

Square 的 Books 服务给出了产业级的同向证据：可变单式 SQL 余额表在并发与规模扩展下难以维持一致性与聚合吞吐，最终迁移到不可变零和复式分录模型。这不是风格选择，而是把不变量从“约定”搬到“结构”。

---

## 2. 五类科目表与守恒不变量

### 2.1 科目表（trading 最小集）

| 科目 | 名称 | 正常方向 | 用途 |
|---|---|---|---|
| 1100 | `Assets:Cash:<CCY>` | 借 | 交易所托管现金，按币种分账户 |
| 1020 | `Assets:Margin:<CCY>` | 借 | 已划转的保证金，与现金分离 |
| 1200 | `Assets:PositionCost:<SYM>` | 借 | 现货/全额出资持仓的**成本基础**（报价币计；永续与期货等衍生品不走名义成本资产，改为变动保证金与费用分录） |
| 1210 | `Assets:PositionUnits:<SYM>` | 借 | 持仓**数量**（标的单位计），独立数量账本维度 |
| 1300 | `Assets:UnrealizedPnl` | 借 | 盯市公允价值调节资产（余额可正可负，仅采用盯市会计政策时与 `4100` 配对启用） |
| 1900 | `Assets:FXClearing:<CCY>` | 借/贷 | 跨币种兑换的桥接清算科目，每个币种各一个 |
| 1910 | `Clearing:Units:<SYM>` | 贷 | 数量维度账本的对手清算科目，与 `1210` 逐标的守恒，不参与货币求和 |
| 2000 | `Liabilities:*` | 贷 | `2100 BorrowedCash:<CCY>`、`2200 AccruedFunding:<CCY>` |
| 3000 | `Equity:Contributed` | 贷 | 入金本金 |
| 3100 | `Equity:Retained` | 贷 | 累计损益结转 |
| 3200 | `Equity:FXTranslation` | 贷 | 合并外国经营外币报表时的累计折算调整（CTA，单一主体外币交易重计量不入此科目） |
| 4000 | `Revenue:RealizedPnl` | 贷 | 已实现毛盈亏（费用单列，不在此净额化） |
| 4010 | `Revenue:RealizedPnl:Contra` | 借 | 亏损的**反向收入**抵减科目 |
| 4100 | `Revenue:UnrealizedPnl` | 贷 | 盯市浮盈（与 `1300` 配对） |
| 4200 | `Revenue:FXGain` | 贷 | 单一主体外币货币性项目期末重计量汇兑收益（亏损走 `5070 Expense:FXLoss`） |
| 5040 | `Expense:RoundingVariance` | 借 | 定点/取整残差吸收 |
| 5050 | `Expense:Funding` | 借 | 保证金借款利息 / 永续资金费支出 |
| 5060 | `Expense:Commission` | 借 | 手续费、交易所费用 |
| 5070 | `Expense:FXLoss` | 借 | 单一主体外币货币性项目期末重计量汇兑损失 |

### 2.2 两条不变量

会计恒等式（任一时刻，按报告币种折算后成立）：

$$\text{Assets} + \text{Expense} = \text{Liabilities} + \text{Equity} + \text{Revenue}$$

逐币种分录守恒（比恒等式更强，且是**写入时**可校验的）：

$$\forall e, c:\ \sum_{i \in \mathrm{entries}(e)} \operatorname{Debit}_i(c) - \sum_{i \in \mathrm{entries}(e)} \operatorname{Credit}_i(c) = 0$$

第一条是事后报表约束，第二条是写入路径上的硬门禁。只校验第一条的系统在写入时仍然可以错，只是错到期末才暴露。

### 2.3 成本基础账本与实物单位账本必须分离

这是最容易埋雷的一处：一笔 `0.1 BTC` 的持仓，经济含义是"0.1 个 BTC 单位"加"6,000 USDT 成本"，这是两个不同量纲的数。把它们塞进同一个借贷求和里，会出现两种典型错误：

- 数量账本被报价币污染：`Debit 0.1` 与 `Credit 6000` 无法在任何币种下平衡，实现者于是放弃校验，守恒约束名存实亡；
- 成本账本被数量污染：部分平仓时按"数量比例"去扣成本，一旦遇到分摊币种或合约乘数变化，成本基础与数量永久失配。

正确做法是**两个互不相交的账本维度**：成本账本以报价币计量（`1200` 对 `1100`/`4000`），数量账本以标的单位计量（`1210` 对 `1910 Clearing:Units:<SYM>`）。数量账本内部同样逐标的守恒，但它永远不参与任何币种求和；两者只通过"同一 `trade_id`"关联。这样 `0.1 BTC` 与 `6,000 USDT` 不会在任何一个 `sum()` 里相遇。

---

## 3. 六笔完整分录与逐笔校验

以下 E1–E3 演示**现货 `BTC-USDT` 全额出资买/卖**（全额名义现金流出/流入），E4–E5 演示独立保证金账户的划转、资金/借币费支出及红字冲销重述，E6 演示跨币种换汇过桥。注：永续合约与期货属于衍生品，开仓不发生全额名义现金流，不应在 `1200 PositionCost` 与 `1100 Cash` 之间做名义扣款，而应仅记录保证金划转、手续费（`5060`）、资金费（`5050`）以及变动保证金盈亏（`1020`/`1100` 对 `4000`/`4010` 或盯市 `1300`/`4100`）。

| 事件 | 科目 | 借方 | 贷方 | 币种 |
|---|---|---|---|---|
| E1 入金 10,000 | 1100 `Cash:USDT` | 10,000 | | USDT |
| E1 | 3000 `Equity:Contributed` | | 10,000 | USDT |
| E2 现货买入 0.1 BTC @ 60,000，费 3.00 | 1200 `PositionCost:BTC-USDT` | 6,000.00 | | USDT |
| E2 | 5060 `Expense:Commission` | 3.00 | | USDT |
| E2 | 1100 `Cash:USDT` | | 6,003.00 | USDT |
| E2 数量维度 | 1210 `PositionUnits:BTC-USDT` | 0.100000000 | | BTC 单位 |
| E2 数量维度 | 1910 `Clearing:Units:BTC-USDT` | | 0.100000000 | BTC 单位 |
| E3a 现货卖出 0.04 @ 65,000，费 1.30 | 1100 `Cash:USDT` | 2,598.70 | | USDT |
| E3a | 5060 `Expense:Commission` | 1.30 | | USDT |
| E3a | 1200 `PositionCost:BTC-USDT` | | 2,400.00 | USDT |
| E3a | 4000 `Revenue:RealizedPnl` | | 200.00 | USDT |
| E3a 数量维度 | 1910 `Clearing:Units:BTC-USDT` | 0.040000000 | | BTC 单位 |
| E3a 数量维度 | 1210 `PositionUnits:BTC-USDT` | | 0.040000000 | BTC 单位 |
| E3b 现货卖出 0.04 @ 55,000，费 1.10 | 1100 `Cash:USDT` | 2,198.90 | | USDT |
| E3b | 5060 `Expense:Commission` | 1.10 | | USDT |
| E3b | 4010 `RealizedPnl:Contra` | 200.00 | | USDT |
| E3b | 1200 `PositionCost:BTC-USDT` | | 2,400.00 | USDT |
| E3b 数量维度 | 1910 `Clearing:Units:BTC-USDT` | 0.040000000 | | BTC 单位 |
| E3b 数量维度 | 1210 `PositionUnits:BTC-USDT` | | 0.040000000 | BTC 单位 |
| E4a 保证金划转 12.50 | 1020 `Margin:USDT` | 12.50 | | USDT |
| E4a | 1100 `Cash:USDT` | | 12.50 | USDT |
| E4b 保证金资金/借币费支付 12.50 | 5050 `Expense:Funding` | 12.50 | | USDT |
| E4b | 1020 `Margin:USDT` | | 12.50 | USDT |
| E5a 冲销 E4b | 1020 `Margin:USDT` | 12.50 | | USDT |
| E5a | 5050 `Expense:Funding` | | 12.50 | USDT |
| E5b 重述为 10.00 | 5050 `Expense:Funding` | 10.00 | | USDT |
| E5b | 1020 `Margin:USDT` | | 10.00 | USDT |
| E6 100 USD -> 15,000 JPY | 1100 `Cash:JPY` | 15,000 | | JPY |
| E6 | 1900 `FXClearing:JPY` | | 15,000 | JPY |
| E6 | 1900 `FXClearing:USD` | 100 | | USD |
| E6 | 1100 `Cash:USD` | | 100 | USD |

逐笔校验（每笔在同一币种内借贷相等）：

- E1：10,000 = 10,000（USDT）。
- E2：借方 6,000.00 + 3.00 = 6,003.00 = 贷方 6,003.00；数量维度 0.1 = 0.1（BTC）。
- E3a：借方 2,598.70 + 1.30 = 2,600.00 = 贷方 2,400.00 + 200.00；数量维度 0.04 = 0.04（BTC）。毛盈亏为 $0.04 \times (65{,}000 - 60{,}000) = +200$，手续费**不**资本化进成本，而是单列 `5060`：这样“策略毛收益”与“执行成本”可以分开归因，事后也能改费用分摊口径而不动成本基础。
- E3b：借方 2,198.90 + 1.10 + 200.00 = 2,400.00 = 贷方 2,400.00；数量维度 0.04 = 0.04（BTC），此时 `1210` 剩余 $0.10 - 0.04 - 0.04 = 0.02\ \text{BTC}$。亏损不走“负收入”，而走 `4010` 的借方：正数金额、正确方向，报表层做 `4000 - 4010` 净额化。若用负数记收入，会同时破坏“金额恒非负”的领域约束与逐币种求和的可读性。
- E4：两笔各 12.50 自平；先划转、后支付，两笔都是真实发生的资金移动，所以不能合并成一笔“从现金直接扣”。
- E5：冲销笔与 E4b 完全镜像（12.50 对 12.50），重述笔记 10.00。E4b 与 E5 全部保留后，`5050` 净额 10.00；仅看费用相关腿（E4b+E5a+E5b）对 `1020` 的净流出为 10.00，叠加 E4a 划入的 12.50 后 `1020 Margin` 余额为 +2.50，错误版本仍在日志里可查。
- E6：JPY 侧 15,000 对 15,000，USD 侧 100 对 100。**跨币种不求和**：`1900` 在两个币种各留一个余额（USD +100、JPY -15,000），它们是同一笔兑换的两条腿，由 `fx_pair_id` 与成交汇率绑定；单一主体账本中 `Cash:JPY` 等外币货币性项目期末按报告汇率重计量，汇兑差额进入**损益**（`4200 Revenue:FXGain` / `5070 Expense:FXLoss`，符合 IAS 21 对外币交易重计量的原则；`3200 Equity:FXTranslation` 仅用于合并外国经营报表折算，见 [实时 PnL 状态机](../05-risk-portfolio/real-time-pnl-cost-basis-and-multi-currency-fx-attribution.md)）。

恒等式快照（E1–E5 结束后，报告币 USDT）：

- `1100 Cash`：$10{,}000 - 6{,}003.00 + 2{,}598.70 + 2{,}198.90 - 12.50 = 8{,}782.10$
- `1020 Margin`：$12.50 - 12.50 + 12.50 - 10.00 = 2.50$
- `1200 PositionCost`：$6{,}000 - 2{,}400 - 2{,}400 = 1{,}200$（0.02 BTC，单位成本仍 60,000）

资产合计 9,984.60，费用合计 $3.00 + 1.30 + 1.10 + 10.00 = 15.40$，左侧合计 10,000.00；右侧为 负债 0 + 权益 10,000 + 收入净额 $200 - 200 = 0$，亦为 10,000.00。恒等式闭合。

注意 `1200` 记的是成本不是市价：若在 55,000 盯市，浮亏 -100 属于派生视图（见 [实时 PnL 状态机](../05-risk-portfolio/real-time-pnl-cost-basis-and-multi-currency-fx-attribution.md)），默认不落分录；只有采用盯市会计政策时才同时记 `1300` 与 `4100`。

---

## 4. 双时态：`event_time` 与 `posting_time`

单时间戳账本无法区分"事情何时发生"和"我们何时知道"。交易所补发的成交、事后订正的资金费、延迟到达的清算文件，都会让二者错位。

| 时间维度 | 字段 | 语义 | 典型来源 |
|---|---|---|---|
| 有效时间（valid time） | `event_time` | 经济事实生效的时点 | 交易所成交时间、资金费结算时间 |
| 事务时间（transaction time） | `posting_time` | 该分录被账本接受的时点 | 系统入库时间、人工补录时间 |

两种查询必须分开，混用会产生"用今天的知识回答昨天的问题"这一类系统性偏差：

$$\text{AS-AT}(T_p, T_e) = \{\, e \mid \text{posting\_time}(e) \le T_p \ \wedge\ \text{event\_time}(e) \le T_e \,\}$$

$$\text{AS-OF}(T_e) = \{\, e \mid \text{event\_time}(e) \le T_e \,\}$$

- `AS-AT(T_p, T_e)` 回答“在事务时点 $T_p$，我们对截至 $T_e$ 的事实知道什么”——风控复盘、事后追责、事故回放用它。它是**冻结**的：之后的所有分录都不会改变答案。
- `AS-OF(T_e)` 回答“按当前掌握的全部事实，截至 $T_e$ 真实发生了什么”——当期损益、监管报表、期末净值用它。因为冲销笔 E5a 与原笔 E4b 的 `event_time` 均归属于原事件时点且互为完全镜像，求和时 E4b + E5a 自动相消归零，仅留 E5b 的正确金额（`5050` 净额 `12.50 - 12.50 + 10.00 = 10.00`、`1020` 余额 `+2.50`）。

**严禁单边过滤冲销原笔**：如果既写入了镜像冲销 E5a，又在查询里只过滤掉被冲销的 E4b（`superseded(E4b)=true` 但保留 E5a），就会发生**双重冲销**（`5050` 变成 `-12.50 + 10.00 = -2.50`，`1020` 虚增至 `15.00`，即 `12.50 + 12.50 - 10.00`）。若报表层需要隐藏冲销噪音，必须使用**成对谓词** `NOT (reversed_by(e) IS NOT NULL OR reverses(e) IS NOT NULL)` 同时隐藏 E4b 与 E5a——成对剔除与全量求和在余额上严格等价。

---

## 5. 幂等键、去重与 EOD 检查点

追加写系统的头号故障是**重复入账**：WebSocket 重连补推、HTTP 超时重试、清算文件重放，都会让同一笔成交到达两次。余额表时代重复扣款会被下一次人工对账发现；追加写时代重复分录会永久留在日志里并且看起来完全合法。

| 场景 | 幂等键构造 | 说明 |
|---|---|---|
| 交易所成交 / 资金费 / 划转 | `(venue, account_id, external_event_type, external_event_id, leg_seq)` | 前四项来自交易所，`leg_seq` 区分同一事件的多腿（如成交伴随的手续费腿） |
| 客户主动指令（下单、撤单） | 客户端生成确定性 `u128`（如 `hash(strategy_id, signal_id, order_intent_id)` 截断） | 网络超时重试必须携带完全相同的键，**绝不可把重试计数 `attempt` 编入键内**（递增 `attempt` 会产生新键导致重复下单）；若是撤单后发起业务级新单，应分配新的 `order_intent_id` |
| 内部衍生事件（冲销、重述、取整残差） | `(parent_journal_id, revision_seq, leg_seq)` | 通过 `revision_seq` 区分同一原凭证下的冲销（E5a）与重述（E5b），避免两笔衍生分录共享同一 `leg_seq` 撞键 |
| 快照 / 检查点 | `(account_id, checkpoint_seq)` | 检查点本身也追加写，不覆盖旧检查点 |

落地约束：唯一索引建在幂等键上，插入冲突即视为"已入账"并返回原 `journal_id`（而不是报错），让上游重试成为安全操作。

EOD 检查点做三件事：把当日分录折叠成余额快照（使重放成本从 $O(N_{\text{total}})$ 降到 $O(N_{\text{day}})$）、记录当日最后一个 `posting_time` 与 `event_time` 水位、把折叠结果与交易所对账单做闭合校验。检查点必须**可重建**：任何快照都能由“上一检查点 + 其后的分录流”确定性重算出完全相同的值，否则快照本身成了第二个真相源。

---

## 6. 落地对比：TigerBeetle 原生复式 vs PostgreSQL 追加写

| 维度 | TigerBeetle | PostgreSQL 追加写 |
|---|---|---|
| 数据模型与币种分区 | `Account` 内建 `debits_pending/debits_posted/credits_pending/credits_posted`（`u128`）及 `ledger` 分区；同 `ledger` 内账户方可直转，天然隔离币种/标的维度 | 自建 `journal_entries` 表，借贷由多行表达，须显式加 `currency` 列并逐币种校验 |
| 复式守恒与余额约束 | **守恒是结构性的**（单笔 `Transfer` 同额一借一贷）；余额下限靠 `AccountFlags` 的 `debits_must_not_exceed_credits` / `credits_must_not_exceed_debits`（检查 `debits_pending + debits_posted + amount > credits_posted`）防透支 | 逐分录守恒靠触发器或提交前汇总校验；余额下限须额外加行锁或 `SERIALIZABLE` 防写偏斜 |
| 多腿原子性与跨币种 | `flags.linked` 把多笔 transfer 串成同批全成/全败的原子链（链尾不设 `linked`，受单批上限约束），原生支持跨 `ledger` 的 FX 桥接兑换 | 单事务内多行插入，天然原子 |
| 两阶段 | `pending` / `post_pending_transfer` / `void_pending_transfer`（配 `pending_id`），原生表达“预扣-入账-释放” | 需额外状态列与状态机 |
| 双时态与溢出 | 系统自带 `timestamp` 为事务写入时点，业务 `event_time` 可写入 `user_data_64` 建模双时态；`CreateTransferResult` 显式返回 `overflows_debits_posted` / `overflows_credits_posted` 拒绝溢出 | `event_time` / `posting_time` 双列原生索引；`numeric` 或整数列需显式范围检查 |
| 金额表示 | 整数 `u128`，无小数点 | 建议整数最小单位或固定标度 `numeric` |
| 查询灵活性 | 面向账户/转账原语，分析与报表需外挂投影 | 任意 SQL 聚合、窗口、双时态过滤 |
| 运维 | 专用分布式复制集群（多副本共识拓扑，单副本仅限开发），需接受其运维模型 | 成熟生态，可用现有备份/复制/权限体系 |

PostgreSQL 侧的两条关键配方：

```sql
-- 1) 分录表只允许追加
REVOKE UPDATE, DELETE ON journal_entries FROM ledger_writer;

-- 2) 延迟约束触发器（PostgreSQL 规定 CONSTRAINT TRIGGER 必须为 AFTER ... FOR EACH ROW）
--    使用 WHEN (NEW.leg_seq = 1) 让每笔分录在 COMMIT 时仅执行一次聚合校验，避免按腿数放大
CREATE CONSTRAINT TRIGGER journal_balanced
AFTER INSERT ON journal_entries
DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW
WHEN (NEW.leg_seq = 1)
EXECUTE FUNCTION assert_entry_balanced();
```

PostgreSQL 官方 `CREATE TRIGGER` 规范明确规定 `DEFERRABLE` 仅允许用于 `CONSTRAINT TRIGGER`，且 `CONSTRAINT TRIGGER` 只能声明为 `AFTER ... FOR EACH ROW`（不能写成 `FOR EACH STATEMENT`）。若不加过滤条件，一条 6 腿分录会在 `COMMIT` 时重复跑 6 次汇总查询。生产有三种合规解法：(a) 保留延迟约束触发器并附加 `WHEN (NEW.leg_seq = 1)`（`WHEN` 在插入瞬间即求值，只把首腿排入提交队列；注意须以写入层或约束强制每笔分录必含 `leg_seq = 1`，否则漏写首腿会静默跳过校验，更稳妥的做法是方案 b）；(b) 增设 `journal_headers` 头表，所有腿插完后再插头行并在头表上挂延迟约束触发器；(c) 要求应用层用单条多行 `INSERT` 一次写入全部腿，改用普通 `AFTER INSERT ... REFERENCING NEW TABLE AS inserted FOR EACH STATEMENT` 过渡表触发器在语句结束时一次校验。

并发侧的坑不在“单笔分录自平”（只追加插行天然无锁冲突），而在**跨分录的余额下限约束**（对应 TigerBeetle 的防透支标志）：在默认 `READ COMMITTED` 隔离级别下，延迟触发器在 `COMMIT` 时看不到其他并发未提交事务插入的分录，两笔并发扣款可以各自通过“余额 ≥ 0”检查后同时提交，造成**写偏斜**（Write Skew）透支。因此涉及余额下限校验的多账户事务必须使用 `SERIALIZABLE` 或显式 `SELECT ... FOR UPDATE` 锁定账户余额行；多账户加锁必须**全局按 `account_id` 升序加锁**，把环状等待变成固定全序以消除死锁。热账户上的行锁争用是真实的吞吐瓶颈，但不破坏账本正确性。

---

## 7. 分录流与派生视图

```mermaid
flowchart LR
    A["Venue Event (fill / funding / transfer)"] --> B["Idempotency Key (venue, acct, type, id, leg_seq)"]
    B --> C["Journal Draft (>= 2 legs)"]
    C --> D{"Per-currency Debit - Credit == 0 ?"}
    D -- "No" --> E["Reject + Quarantine"]
    D -- "Yes" --> F["Append-only journal_entries"]
    F --> G["Deferred Constraint at COMMIT"]
    G --> H["Derived: balances / position / PnL views"]
    H --> I["EOD Checkpoint Snapshot"]
    I --> J["AS-AT (posting_time <= Tp)"]
    I --> K["AS-OF (event_time <= Te)"]
```

左半段是写入路径（事件 -> 幂等 -> 分录 -> 守恒门禁 -> 追加），右半段是读路径（派生视图 -> 检查点 -> 两种时态查询）。两条路径之间唯一的耦合是分录流本身：读路径可以随时重建，写入路径不需要知道上层在看什么报表。

---

## 8. 失效边界与反面证据

| 反面模式 | 为什么看起来可行 | 为什么最终失效 |
|---|---|---|
| 单边写入 + 事后对账 | 平时差异很小，对账总能“调平” | Modern Treasury 对账实务指出，持续增长的悬疑/调节余额是系统性 bug 的早期信号而非无害噪声；手工调平反而抹掉定位线索 |
| 只校验会计恒等式 | 期末报表确实平了 | 平的是折算后的汇总，逐币种、逐事件仍然可以错，且错误互相抵消 |
| 把手续费折进成本基础 | 少两条分录，PnL 看起来一样 | 毛收益与执行成本无法分离归因，改费率口径需要重写历史 |
| 用负数记亏损收入 | 求和结果正确 | 破坏金额非负约束，报表符号约定蔓延到所有下游 |
| 跨币种单向求和 | 代码更短 | 汇率一变内部不闭合，且数量/成本/币种三者互相污染 |
| 每条分录都做行级校验 | 实现简单 | 校验成本随腿数线性放大，成为写入路径的第一瓶颈 |
| 只存一个时间戳 | 满足当期报表 | 无法回答"当时我们以为发生了什么"，事故复盘退化为猜测 |

另有两条结构性局限值得记住：账本只能保证"分录内部一致"，不能保证"事件被正确翻译成分录"——交易所回执语义误解仍会产出完全平衡的错误分录（参见 [实盘 OMS 对账与恢复](../06-research-systems/live-oms-reconciliation-and-recovery.md)）；以及账本不解决定价与归因口径之争，它只是把口径差异显式化到科目层面。

---

## 9. 工程检查清单

| 检查项 | 通过标准 |
|---|---|
| 分录不可变 | 应用角色无 `UPDATE`/`DELETE` 权限；任何修正都是新分录 |
| 逐币种守恒 | 每条分录插入前，同币种借贷差为 0；跨币种兑换必须有 `fx_pair_id` |
| 数量与成本分离 | 数量账本与成本账本无共同求和路径；两者通过 `trade_id` 关联 |
| 金额恒非负 | 亏损走对手科目（如 `4010` 借方），不写负金额 |
| 幂等键 | 所有外部事件写入前经过唯一键；重试返回原 `journal_id` |
| 双时态 | `event_time` 与 `posting_time` 都非空且不可由应用层覆盖 |
| 冲销可查 | 冲销分录完全镜像且带 `reverses_journal_id`；`AS-OF` 全量求和自动相消（展示过滤须成对剔除），`AS-AT` 仍可见原分录 |
| 检查点可重建 | 任一快照可由“上一快照 + 其后分录”逐字节重算一致 |
| 残差可见 | 取整/分摊残差进 `5040`，按累计发生额（而非定期核销后的余额）做单调性与阈值告警 |
| 锁序 | 多账户事务按 `account_id` 升序加锁 |

## 关联卡片

- [实时 PnL 状态机：成本基础法、Zero-Crossing 双腿分解与多币种 FX 归因](../05-risk-portfolio/real-time-pnl-cost-basis-and-multi-currency-fx-attribution.md)
- [定点算术与确定性舍入：float64 失效、加宽溢出证明与 RoundingVariance 记账](./fixed-point-arithmetic-and-deterministic-rounding.md)
- [实盘 OMS 对账与恢复：未知回执分类、启动与周期对账、保护单绑定与硬重启损失矩阵](./live-oms-reconciliation-and-recovery.md)
- [多策略虚拟子账户、内部净额化与归因：双账本不变量、反逆向选择转移定价与目标-增量聚合](./multi-strategy-virtual-subaccounts-attribution-and-internal-netting.md)
- [现金流口径下的净值会计：TWR、MWR 与份额化 NAV](../05-risk-portfolio/cash-flow-and-nav-accounting-twr-mwr.md)
