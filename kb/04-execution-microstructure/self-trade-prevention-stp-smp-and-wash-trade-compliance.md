---
id: exec-self-trade-prevention-stp-smp-and-wash-trade-compliance
title: "自成交预防（STP/SMP）与洗售合规：两层次防御、跨场所原生规格矩阵与防环状态机"
domain: 04-execution-microstructure
subdomain: order-routing
kind: concept
evidence: practitioner
markets: [multi-asset, equities, futures, crypto-perp, crypto-spot]
tags: [self-trade-prevention, stp, smp, wash-trade, compliance, oms, market-making]
sources:
  - "Commodity Exchange Act § 4c(a)（7 U.S.C. § 6c(a)）；CME Rule 534（Wash Trades Prohibited，覆盖共同受益所有人的多账户）"
  - "FINRA Rule 5210 Supplementary Material .02（Self-Trades）：要求维持合理设计的技术控制以防止单一算法/交易台/关联台产生模式化非故意自成交"
  - "CME Globex Self-Match Prevention 官方文档：iLink 2 Tag 7928；iLink 3 Tag 2362 SelfMatchPreventionID 与 Tag 8000 SelfMatchPreventionInstruction；ExecRestatementReason Tag 378 = 103"
  - "NASDAQ Anti-Internalization Qualifier（AIQ）与 SEC 备案 SR-NASDAQ-2024-064：MPID / Org ID / Affiliate 级；OUCH AIQ Cancelled（Type D）指示符 O/o、W/w、D/d"
  - "NYSE Rule 7.31(i)(2) Self Trade Prevention Modifiers：STPN / STPO / STPC / STPD"
  - "Binance Spot & USD-M Futures 官方 STP FAQ：selfTradePreventionMode、tradeGroupId、EXPIRED_IN_MATCH、preventedQuantity"
  - "OKX v5 官方文档（stpMode / acctStpMode，cancel_both 与 fok 组合返回 50016）；Bybit v5 官方文档（smpType / CancelBySmp）；Coinbase Exchange 官方文档（stp 标记 dc/co/cn/cb）"
  - "冷却窗口、BBO 位移阈值等具体数值为从业者经验参考区间"
  - "Databento Blog (2024-08-28), Self-match prevention: Microstructure hack or trading signal, https://databento.com/blog/self-match-prevention"
updated: 2026-12-19
summary: "同一受益所有人在多策略账户里双向在场，穿价量越过自有挂单前的排队队列即必然相撞；本地内存拦截无法保证原子性，必须结合本地预检与交易所原生 STP，并把 STP 终止当作独立终态。"
---

# 自成交预防（STP/SMP）与洗售合规：两层次防御、跨场所原生规格矩阵与防环状态机

> **核心判断**：自成交不是"小概率意外"，而是**多策略/做市账户的结构性常态**——账户同时在两侧挂单时，只要主动穿价量超过排在自有挂单前的外部队列量，两笔单在撮合队列中必然相遇，唯一阻止自成交的是撮合引擎的原子判定。因此本地内存里的"交叉检查"只能当**概率降低器**，真正的防线必须是交易所原生 STP/SMP；而所有 STP 实现的共同工程陷阱，是把 STP 终止当成普通撤单或普通 IOC 过期，从而触发无限立即重发。

| 层次 | 机制 | 能保证什么 | 不能保证什么 |
| :--- | :--- | :--- | :--- |
| L1 本地预检 | 内存内的自成交净额化 + 撤单先行 | 降低相撞概率、避免浪费配额 | 在"发出未确认"与"撤单在途"窗口内必然穿透 |
| L2 交易所原生 | STP/SMP / AIQ / selfTradePreventionMode | **原子**判定，与撮合同一时刻决策 | 不能替你选择"该撤哪一边"、不能修复状态机 |
| L3 合规 | 交易所 ID / 交易组绑定 + 监控 | 让 L2 知道"这两张单属于同一受益所有人" | 跨法律实体的交叉交易仍需事前批准 |

---

## 1. 为什么自成交是确定性的，而不是概率事件

设某做市策略在中间价 $P_{\text{mid}}$ 两侧各挂 1 tick 的报价：买 $P_{\text{mid}} - \text{tick}$、卖 $P_{\text{mid}} + \text{tick}$。同一账户下的方向性/执行算法需要买入 $q$ 手且愿意穿价，其限价 $P \ge P_{\text{mid}} + \text{tick}$ 一旦成立，且吃单数量 $q$ 超过该价位排在自有卖单之前的外部队列量，就**必然**与该账户的卖单在撮合队列中相遇——除非有机制在撮合前把其中一边撤掉。换句话说：碰撞不是"运气不好"，而是"两边都在场且穿价触及自有队列位"的确定性结果，唯一的变量是发生在哪一毫秒。

多策略放大这个必然性：做市袖套持续双边挂单，套利袖套在价差收敛时穿价，再平衡袖套按计划调仓——三者的意图在同一个账户里天然对立。此时**唯一**的防线就是 STP，配置缺失等于把自成交当成业务流程的一部分。

### 1.1 法规红线

- **CEA § 4c(a)**（`7 U.S.C. § 6c(a)`）禁止洗售：以买与卖相同产品/到期月的订单相互抵消真实的、善意的市场风险。**CME Rule 534** 进一步明确其覆盖范围——包括**共同受益所有人名下的不同账户**之间的对冲性买卖。因此"分成两个子账户就不算自成交"是错的：交易所按受益所有人聚合。
- **FINRA Rule 5210 Supplementary Material .02** 针对的是**非故意**自成交：会员必须维持合理设计的政策、程序与**技术控制**，防止来自单一算法、单一交易台或关联交易台的**模式化**自成交。工程推论在于：仅靠人工盯盘难以满足持续性的技术控制要求，必须在系统层落实自动阻断。
- **加密场所**普遍将洗售/刷量视为违规并提供原生 STP 参数；工程上建议将 STP 作为默认开启的基础配置，任何关闭操作都须在变更记录中留痕。

结论：STP 不是可选的性能优化项，而是**必须默认开启并纳入部署检查单**的合规基础设施。

---

## 2. 为什么单纯的本地内存拦截必然穿透

本地拦截的伪代码通常是："下单前检查本账户在该价格上是否有反向挂单，有则拒绝或先撤"。它在三个窗口内失效：

1. **发出-确认窗口**：本地状态只在收到 ack 后才更新。设下单速率 $\lambda$、往返时延 RTT，则在任一时刻平均有
   $$N_{\text{blind}} \approx \lambda \cdot \mathrm{RTT}$$
   笔订单"已在交易所、但本地还不知道"。$\lambda = 200$/s、$\mathrm{RTT} = 5$ ms 时为 1 笔；$\lambda = 1{,}000$/s、$\mathrm{RTT} = 20$ ms 时为 20 笔。下一笔订单的自成交检查完全看不到这 20 笔。
2. **撤单在途窗口**：本地发出撤单后若立即把该单从状态机移除，那么从"撤单已发"到"交易所确认撤单"之间，这张单**仍在撮合**。此时新订单的检查认为"对侧已撤"，于是撞上去了。这与[前置风控](../06-research-systems/pre-trade-risk-gateway-15c3-5-and-kill-switches.md)"撤单未确认不得释放预留"是同一条原理的两种表现。
3. **场所侧价格漂移**：peg / trailing / 交易所侧的相对价格单会被**交易所**重新定价，本地不产生任何事件。一张本地记录为"远离盘口"的挂单可能已经跟到你的新订单价格上。任何"按本地价格判断是否交叉"的检查对这类订单天然失效。

因此架构必须是两层次：**L1 本地净额预检**（降低发生率、避免无谓配额消耗、把"必然会撞"变成"大概率不撞"）+ **L2 交易所原生原子 STP**（唯一与撮合同时决策的机制）。只有 L1 的系统在压力下必然出现自成交；只有 L2 的系统会在高碰撞率下产生大量被撤单与重发。

---

## 3. 已验证的跨场所原生 STP/SMP 规格矩阵

| 场所 | 机制与关键字段 | 可选枚举/标记 | 终止与回报 |
| :--- | :--- | :--- | :--- |
| CME Globex | SMP；旧 iLink 2 用 Tag 7928，iLink 3 用 Tag 2362 `SelfMatchPreventionID` + Tag 8000 `SelfMatchPreventionInstruction` | 撤销挂单方（Cancel Resting）或撤销主动方（Cancel Aggressing） | `ExecRestatementReason`（Tag 378）= **103** 表示因 SMP 撤销挂单方 |
| NASDAQ 股票（AIQ） | AIQ 支持 **MPID / Org ID / Affiliate** 三个聚合级别（SR-NASDAQ-2024-064） | OUCH AIQ Cancelled（Type D）指示符 `O/o`（撤最老）、`W/w`（撤最新）、`D/d`（双边减量并撤较小方） | Type D 消息，指示符区分层级（大写/小写） |
| NYSE | Rule 7.31(i)(2) STP 修饰符 | `STPN`（撤最新）、`STPO`（撤最老）、`STPC`（两边都撤）、`STPD`（减量并撤） | 按修饰符撤单/减量，回报为撤单/改量 |
| Binance 现货 | `selfTradePreventionMode`；跨子账户用 `tradeGroupId` | `NONE`、`EXPIRE_TAKER`、`EXPIRE_MAKER`、`EXPIRE_BOTH`、`DECREMENT`、`TRANSFER`（`TRANSFER` 要求 maker 与 taker 双方均指定，且账户在同一 tradeGroupId） | 终态 **`EXPIRED_IN_MATCH`**（不是 `CANCELED`），并回报 `preventedQuantity` |
| Binance USD-M 期货 | `selfTradePreventionMode` | `NONE`、`EXPIRE_TAKER`、`EXPIRE_MAKER`、`EXPIRE_BOTH`（**无** `DECREMENT` / `TRANSFER`） | 同上：`EXPIRED_IN_MATCH` + `preventedQuantity` |
| OKX v5 | `stpMode`（单笔）+ `acctStpMode`（账户级） | `cancel_maker`（默认）、`cancel_taker`、`cancel_both` | 按模式撤单；`cancel_both` 与 `fok` 组合直接报 **50016** |
| Bybit v5 | `smpType` | `None`、`CancelMaker`、`CancelTaker`、`CancelBoth` | 被撤订单 `cancelType = CancelBySmp` |
| Coinbase Exchange | `stp` 简写标记 | `dc`（Decrement & Cancel，默认）、`co`（Cancel Oldest）、`cn`（Cancel Newest）、`cb`（Cancel Both） | 按标记撤单/减量 |

三点跨场所差异必须写进代码注释，否则迁移时必然出错：

1. **"撤老/撤新"与"撤 maker/撤 taker"不是同一维度**。`STPO`/`O`/`co` 是"撤更老的那张"（做市常态下即挂单方），`STPN`/`W`/`cn` 是"撤更新的那张"（即主动方）。而 `EXPIRE_MAKER`/`CancelMaker` 与 `Cancel Resting` 直接表述 maker/taker。两者在"老订单一定是 maker"时等价，在**改单保留队列位**、**同侧补单**、**peg 单重定价**的场景下会分叉。
2. **永续与现货的能力不等价**：Binance 现货支持 6 种模式，USD-M 期货只有 4 种。把现货配置直接搬到期货会静默降级（若适配层把未知枚举映射为 `NONE`，STP 事实上被关闭）。
3. **终止回报与原因码是场所特有的**。CME 在撤单回报（`ExecutionReport`）中携带原因码 `ExecRestatementReason`（`Tag 378 = 103`）、Bybit 标记 `cancelType = CancelBySmp`、Binance 则直接给出独立终态 `EXPIRED_IN_MATCH`。OMS 必须逐个场所解析对应状态与原因码，不能只认通用"撤单成功"。

---

## 4. 策略对 STP 选择矩阵与微观结构论证

| 策略对 | 推荐选择 | 微观结构理由 | 备选与条件 |
| :--- | :--- | :--- | :--- |
| 被动做市 + 信息型穿价 | `EXPIRE_MAKER` / `Cancel Resting` / `STPO` / `O` | 做市挂单在信息到达后已变成"有毒报价"（逆向选择即将发生），撤掉它既避免自成交又免除即将的亏损；主动方的紧急 alpha 必须成交，不能撤 | 若主动方是低紧急度可撤单，则改撤主动方 |
| 队列优先做市 + 低紧急度再平衡 | `DECREMENT` / `STPD` / `dc` | 队列位价值来自时间戳：整单撤销再重挂会丢掉队首位置并重排队尾。减量保留**原时间戳**与剩余数量，只牺牲相撞的那部分 | 场所不支持减量时降级为 `EXPIRE_TAKER`（撤主动方、稍后重发），**不要**降级为撤挂单方 |
| 本应隔离的两个算法意外相撞 | `EXPIRE_BOTH` / `STPC` / `CancelBoth` / `cb` | 配置预期是"永不重叠"，一旦相撞说明路由/参数/账户隔离出了 bug；两边都撤并立即告警，把异常暴露出来而不是静默消化 | 无。此处必须配 P1 告警 |
| 多子账户同一受益所有人 | 先绑定 `tradeGroupId` / SMP ID / AIQ 级别，再选模式 | 不绑定标识，原生 STP 在两个账户之间根本不生效，模式选了也没用 | 绑定后按上面三行选模式 |

### 4.1 剩余数量的恒等式（必须用场所回报，不要本地重算）

Binance 明确给出：

$$\text{availableQty} = \text{origQty} - \text{executedQty} - \text{preventedQuantity}$$

数值自检：原始 100、已成交 30、被阻止 40 → 可成交 30，且 $30 + 40 + 30 = 100$ ✓。漏掉 `preventedQuantity` 项时，本地会认为还有 70 可成交，于是对同一张单继续挂着或重复计入敞口，风控预留与实际不符。

### 4.2 `DECREMENT` 的三分支算术与边界

设挂单剩余量为 $q_{\text{maker}}$、主动单剩余量为 $q_{\text{taker}}$，交易所按"双方同减 $\Delta = \min(q_{\text{maker}}, q_{\text{taker}})$、较小方终止"处理，OMS 必须完整覆盖全部三种分支：

| 数量关系 | 减量 $\Delta$ | Maker 侧状态与剩余量 | Taker 侧状态与剩余量 | 工程注意 |
| :--- | :--- | :--- | :--- | :--- |
| $q_{\text{maker}} > q_{\text{taker}}$（如 100 vs 60） | 60 | 仍在簿，剩余 $40$，**保留原队列位** | 整单终止（`EXPIRED_IN_MATCH`），剩余 $0$ | OMS 须允许"在簿单被 STP 减量后继续工作" |
| $q_{\text{maker}} < q_{\text{taker}}$（如 40 vs 100） | 40 | 整单终止（`EXPIRED_IN_MATCH`），剩余 $0$ | 剩余 $60$ **继续撮合**，可能继续撞上下一张自有挂单 | Taker 单可能在一笔撮合中连续触发多次 STP 减量 |
| $q_{\text{maker}} = q_{\text{taker}}$（如 60 vs 60） | 60 | 整单终止（`EXPIRED_IN_MATCH`），剩余 $0$ | 整单终止（`EXPIRED_IN_MATCH`），剩余 $0$ | 双方同时终态，双边预留同时释放 |

**防双扣自检**：在 100 vs 60 的情形中，若交易所回报的剩余量 `40` 已经扣减了 `preventedQuantity = 60`，而本地 OMS 误把 `preventedQuantity` 再从 `40` 上重复扣除一次，就会算出 $-20$ 的负剩余量。正确做法：始终按官方恒等式 $\text{availableQty} = \text{origQty} - \text{executedQty} - \text{preventedQuantity}$ 与交易所回报对账，并断言 $\text{availableQty} \ge 0$。

**`DECREMENT` 的经济学与防双重成交红线**：在 `DECREMENT`（或 Binance 跨子户 `TRANSFER`）模式下，相撞的 $\Delta$ 手已从**买卖双边**同步扣除，账户净仓不变、手续费为零，等价于在撮合引擎里完成了内部抵消，可按[多策略虚拟子账户与内部净额化](../06-research-systems/multi-strategy-virtual-subaccounts-attribution-and-internal-netting.md)的规则记入虚拟子账本。**严禁在 `EXPIRE_TAKER` / `Cancel Aggressing` 模式下直接把 `preventedQuantity` 记为内部成交**：因为此时挂在盘口上的 Maker 单**并未减量、依然全额存活**，若随后被外部对手盘吃掉，账本就会发生双倍成交错账——要记内部成交，必须等待存活 Maker 单被同步下调同量或确认终态之后。

---

## 5. 防环 OMS 状态机

```mermaid
flowchart LR
    A["策略意图<br/>（含价格与数量）"] --> B["L1 本地净额预检<br/>+ 撤单先行"]
    B -->|"通过"| C["发往交易所"]
    B -->|"与本地对侧相撞"| D["虚拟内部抵消<br/>记入子账本"]
    C --> E{"回报状态"}
    E -->|"FILLED"| F["更新仓位与子账本"]
    E -->|"CANCELED / IOC 未成交"| G["按策略规则重发"]
    E -->|"EXPIRED_IN_MATCH<br/>CancelBySmp / 撤单含 Tag 378=103"| H["STP 终态/事件<br/>（独立分支，不当普通撤单）"]
    H --> I{"状态解除检查:<br/>对侧自有单终态或价格不再交叉"}
    I -->|"未解除 / 达到重试上限"| J["停止重发<br/>双边已扣减时记内部抵消"]
    I -->|"已解除（带退避上限）"| K["允许重发（新时间戳）"]
    G --> B
    K --> B
    D --> L["目标-增量重算"]
    F --> L
    J --> L
```

核心机制：**STP 终止/减量必须进入独立状态分支，而不是混在普通撤单里**。原因是对下游的语义完全不同：

- 收到 `CANCELED`（我主动撤）→ 按策略逻辑重新挂单通常是正确的；
- 收到 `EXPIRED_IN_MATCH`（自成交被阻止）→ **只要导致碰撞的对侧自有挂单仍以交叉价格在簿，立即重挂必然再次相撞**。这正是重发风暴的成因。

**重发门禁（以状态解除为前提，禁止纯时间“或”门禁）**：

$$\text{allow\_retry} \iff \Big(\text{opposing\_order\_terminal} \ \lor\ \text{no\_price\_cross}(p_{\text{new}}, p_{\text{opp}})\Big) \ \land\ \left(n_{\text{retry}} < N_{\max}\right)$$

**边界自检**：若仅用"等待 250 ms 或价格变动 $|\Delta P| \ge 1$ tick"的纯时间/无符号价差条件，一是 1 tick 移动既不保证向远离对侧方向移动、也不足以证明交叉已解除，二是仅凭时间流逝放行会导致每 250 ms 规律性重复撞单。正确门禁必须验证**状态条件**（对侧自有单已收到终态确认，或其最新限价与新单不再交叉），并叠加有界指数退避与最大重试次数熔断（超过 $N_{\max}$ 直接转入 `STRATEGY_PAUSED` 并告警）。

更稳的路径是在支持**双边同步减量**的模式下（`DECREMENT` / `TRANSFER`），把双边均已扣减的 `preventedQuantity` 记入虚拟子账本内部抵消，使重发需求自然消失；若处于单边取消且 Maker 存活的模式（`EXPIRE_TAKER`），则严禁直接记内部成交，必须先撤减或等存活 Maker 终态后再推进（防止双重成交）。

---

## 6. 工程陷阱与失效边界

1. **终态解析漏了 `EXPIRED_IN_MATCH` 等 STP 回报**：订单停在"挂单中"，前置风控的预留永不释放，表现为可用额度持续下降、重启后突然恢复。同类漏项还有 `CancelBySmp` 与撤单回报中的原因码 `Tag 378 = 103`。
2. **把 STP 终止映射成普通 `CANCELED`**：下游重发逻辑立刻重新发单，与仍在场的对侧挂单再次相撞，形成每秒数百笔的 STP 循环——消耗配额、污染订单流与成交效率指标，却几乎不产生成交（还会触发 OTR / 撤单率断路器，见[交易所限频治理](../06-research-systems/exchange-rate-limit-governance-token-buckets-and-priority-queuing.md)）。
3. **多子账户未绑定交易组**：把策略拆到不同子账户"避免自成交"，但没绑定 `tradeGroupId` / SMP ID / AIQ 级别——原生 STP 不生效，同时构成了跨账户的对冲性买卖（CME Rule 534 的适用面）。拆账户是**合规动作**，必须与标识绑定一起做。
4. **`DECREMENT` 后本地重复扣减剩余量**：见 §4.2，把交易所已扣减的剩余量再扣一次 `preventedQuantity` 会算出负数量。必须按官方恒等式与场所回报对齐。
5. **非法参数组合**：OKX 的 `cancel_both` 与 `fok` 同时指定返回 **50016**。适配层若把"下单失败"统一映射成"重试"，会陷入固定的 50016 无限重试；参数组合校验必须在**发送前**完成（这也是前置风控"确定性校验"的一部分）。
6. **现货配置复制到永续**：Binance USD-M 没有 `DECREMENT`/`TRANSFER`，静默降级为 `NONE` 等于关闭 STP。适配层遇到不支持的枚举必须**启动即报错**，而不是选一个"最近的"。
7. **以为 L1 足够**：只在本地做交叉检查、不开交易所 STP，在 RTT 抖动、撤单在途、peg 单重定价三种场景下都会被穿透（§2）。
8. **同一价格不同"层级"的标识混用**：NASDAQ 的 MPID / Org / Affiliate 是三个聚合粒度，OUCH 的 `O/o`、`W/w`、`D/d` 用大小写区分层级。用错一层，STP 的覆盖面就会与预期不同（过宽会误撤自己的正常报价，过窄会漏掉关联台）。

**能力边界**：STP 只处理"同一受益所有人的两张单在撮合时相遇"。它不处理：跨场所的自成交（不同交易所之间没有共享撮合，但在同一产品上对敲仍可能构成监管问题）、跨产品/跨月的洗售（例如期货换月时的对敲）、以及"意图上的"对冲性买卖（同一账户两笔方向相反、时间错开的成交）。这三类属于**行为监控**范畴（成交序列分析、账户级 wash-trade 扫描），不能靠 STP 字段解决。

---

## 7. SMP 作为微结构信号与原子撤单（命名与监管边界）

### 7.1 跨场所命名与合规定位

SMP 指撮合引擎或交易规则阻止同一参与者在同一场所的订单互相成交，主要目的是防止市场操纵；据 Databento 文章述评，自 2018 年 MiFID II/MiFIR 监管框架生效前后，欧美主要交易所陆续普及原生 SMP。尚未强制实施 SMP 的弱监管市场（尤其加密市场）中，自成交可被用来制造虚增成交量或兴趣；SMP 的附带收益是通过把反向订单内部抵消来降低参与者交易成本。命名差异：**ICE 称 Self-Trade Prevention Functionality（STPF）**，**LME 称 Self-Execution Protection（SEP）**，CME 的 FAQ 则使用 SMP 这一泛称并给出通用解释。

### 7.2 作为交易信号的 SMP 事件

零售与非知情交易者通常只建立方向性暴露，不会把反向挂单盘到临近穿价成交前；双边挂单需要订单簿记账、订单状态管理与处理在途竞态的连通环境，大多数非知情交易者不具备。于是「刚穿价成交、同时撤掉另一侧挂单」的同步行为可用于过滤知情交易。可复现该行为的数据前提是：

- 撮合引擎发布的事件允许从外部反推 SMP，例如**同一 `tag 60` 时间戳上出现两侧同时的成交与撤单**；
- 需要**归一化且时间戳正确**的 MBO（L3）数据（推论：原始 MBP 无法可靠还原）；
- 事件需足够频繁以积累样本，且可能与 mass quote/cancel、交易所侧风险限制自动撤单、显示数量补单等复合订单事件混淆，部分情形不可判定。

### 7.3 原子撤单的双刃剑

SMP 允许一次提交新单并**同时**取消一张或多张订单，形成交易所侧的**原子事件**，与 mass quoting、风控自动撤单、显示量补单类似，可用于获得延迟优势。该特性可被用于 spoofing 或获取/搜寻隐藏流动性：参与者先在某一价位挂出带 SMP 标识的大额订单，制造虚假兴趣或扭曲其他参与者的订单簿失衡特征，诱导其跟单；随后发送激进订单翻转表观仓位，**原子地**撤掉被动单并吃掉跟单者。由于撤单与成交瞬间完成，被诱导者来不及对撤单作出反应。文章明确提示：在受监管市场，这种行为很可能招致执法行动，属于合规红线而非可常态化的 alpha 来源。

---

## 关联卡片

- [限价订单簿 LOB 机制、队列优先规则与微价格 Microprice](lob-queue-priority-and-microprice.md)
- [个人小资金零费率高频做市：Lead-Lag 公允价、GLFT 偏斜、UFR 约束与容量边界](retail-zero-fee-market-making.md)
- [A 股程序化交易报告制度与高频交易认定：报告字段、300 笔 / 秒阈值与四类异常监控（规则截至 2026-01）](china-program-trading-reporting-and-hft-rules.md)
- [内联前置风控网关：15c3-5 监管蓝本、五道确定性硬校验与四级 Kill Switch](../06-research-systems/pre-trade-risk-gateway-15c3-5-and-kill-switches.md)
- [多策略虚拟子账户、内部净额化与归因：双账本不变量、反逆向选择转移定价与目标-增量聚合](../06-research-systems/multi-strategy-virtual-subaccounts-attribution-and-internal-netting.md)
- [交易所限频治理：闭环校准限流器、P0 撤单保留预算与四级优雅降级](../06-research-systems/exchange-rate-limit-governance-token-buckets-and-priority-queuing.md)
- [实盘 OMS 对账与恢复：未知回执分类、启动与周期对账、保护单绑定与硬重启损失矩阵](../06-research-systems/live-oms-reconciliation-and-recovery.md)
- [Spoofing、Layering、Quote Stuffing 与防御](spoofing-layering-quote-stuffing-and-defense.md)
- [美股 23/5 隔夜交易微结构](us-equities-23-5-overnight-market-structure.md)
- [链上 MEV 供应链、订单流拍卖与扩容边界](mev-supply-chain-ofa-and-scaling-limits.md)
- [链上排序隐私与延迟极限：FCFS、FHE 与 TEE](onchain-ordering-fcfs-fhe-tee.md)
