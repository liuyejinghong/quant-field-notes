---
id: sys-mock-venue-chaos-testing-and-invariant-assertions
title: "Mock 交易所混沌测试与不变量断言：十二类故障注入矩阵、DST 架构与安全/活性对偶"
domain: 06-research-systems
subdomain: reliability-testing
kind: architecture
markets: [crypto-perp, crypto-spot, futures, equities]
tags: [chaos-engineering, deterministic-simulation-testing, fault-injection, invariant-assertions, mock-venue, property-based-testing, safety-liveness, order-lifecycle]
evidence: practitioner
sources:
  - "Jingyu Zhou et al. (SIGMOD 2021), FoundationDB: A Distributed Unbundled Transactional Key-Value Store, https://www.foundationdb.org/files/fdb-paper.pdf"
  - "TigerBeetle Internals, The VOPR, https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/internals/vopr.md"
  - "Binance Spot API Docs, rest-api.md (-1007 TIMEOUT / 429 / 418 Retry-After), https://github.com/binance/binance-spot-api-docs/blob/master/rest-api.md"
  - "FIX Trading Community, Technical Standards (Session Layer / PossDupFlag 43 / BodyLength 9 / CxlRejReason 102), https://fixtrading.org/standards/technical-standards/"
  - "EBS Direct FIX (CME Group Client Systems Wiki), Application Layer FIX Message Definitions (OrderCancelReject 35=9 / CxlRejReason 102), https://cmegroupclientsite.atlassian.net/wiki/display/EPICSANDBOX/Application+Layer+FIX+Message+Definitions"
updated: 2026-12-13
summary: "交易所 Testnet 与纸面账户结构上抓不到真实故障；只有把时钟、网络、磁盘换成种子化仿真的 Mock Venue，并对守恒、终态、对账与限额同时断言安全性与活性，事故才会变成可复现用例。"
---

# Mock 交易所混沌测试与不变量断言：十二类故障注入矩阵、DST 架构与安全/活性对偶

> **核心判断**：交易所提供的测试网与纸面账户只能验证“正常路径能不能跑通”，它们在结构上无法产生真实的故障时序——深度失真、无撮合拥塞、无撤单成交竞速、无强平级联。要把线上事故变成可复现用例，必须自建种子化的 Mock Venue，在**网络与帧边界**注入故障，并对一组形式化不变量同时断言安全性与活性。

| 维度 | 结论 |
| :--- | :--- |
| 测试网的价值 | 验证鉴权、报文格式、字段语义；不验证故障时序 |
| Mock Venue 的价值 | 故障可复现（`commit + seed`）、可加速（仿真时间）、可断言（不变量） |
| 注入点选择 | 必须在 socket 与帧边界注入，保留真实编解码器，否则测不到畸形报文 |
| 断言必须成对 | 只断言安全性会写出“永远冻结账户”的实现；必须同时断言有界步数的活性恢复 |
| 适合 | 已有实盘 OMS、正在补齐执行可靠性护栏的团队 |
| 不适合 | 用 Mock Venue 替代交易所适配层的真实协议对接测试 |

---

## 1. 四个结构性原因：测试网与纸面账户为何抓不到事故

| 结构性缺陷 | 测试网/纸面账户的现实 | 线上真实世界 | 后果 |
| :--- | :--- | :--- | :--- |
| 深度与流动性失真 | 盘口只有零星挂单，价差宽、档位浅，成交量近乎为零 | 深度足够吸收你的量，但队列位置竞争激烈，成交概率与队列位置强相关 | 回测出的成交率与滑点在两边都不成立，Mock 必须显式建模队列与穿透规则 |
| 无撮合拥塞与限频压力 | 撮合引擎几乎空闲，没有 504、没有排队延迟、私有流没有积压 | 高峰时段 REST 返回 504、`-1007 TIMEOUT` 表示执行状态未知；429 与 418 带 `Retry-After` 触发退避 | 客户端里“超时就重发”的逻辑在测试网上永远不会暴露其危险性 |
| 撤单成交竞速与私有流乱序 | 撤单总能成功，回报严格按序、毫秒级到达 | 撤单回报可能晚于成交；私有流可能乱序、重复、甚至静默半开 | 撤单失败分支、重复回报幂等分支在测试网上是死代码 |
| 无强平、ADL 与维持保证金级联 | 纸面账户不会强平，不会 ADL，不会因保证金不足拒单 | 交易所强平产生无本地 `clientOrderId` 的成交；ADL 改变持仓；维持保证金率跳升触发连锁减仓 | 本地账本遇到陌生成交时会崩、会重复计账、会把交易所单当外部单忽略 |

结论：测试网的定位应当是“协议契约正确性”，而系统可靠性必须在 Mock Venue 上通过故障注入获得。

---

## 2. 十二类“交易所毒药”故障注入矩阵

下表把真实世界中反复出现的故障编译为可注入的离散故障类。`F01`–`F12` 覆盖了会话层、私有流、撮合层、风控层与进程层的全部断点类型。

| 编号 | 注入的协议事实 | 注入点 | 正确行为断言 | 典型错误实现 |
| :--- | :--- | :--- | :--- | :--- |
| `F01` | HTTP 504 或 TCP RST，且订单实际已在交易所侧成交（幽灵成交） | 响应中途断开连接，不放回任何回执 | 状态进入未知在途，随后用原 `clientOrderId` 幂等查单收敛；绝不以“超时等于失败”重发新 ID | 超时即标记失败并换 ID 重发，产生双份持仓 |
| `F02` | 撤单被拒 `35=9` 且 `102=0`（Too late to cancel），且该拒绝**先于**延迟到达的成交回报 | 延迟成交回执 200–800 ms，撤单拒绝立即放回 | 订单在收到撤单拒绝后仍视为在途，继续接受成交直到终态 | 收到撤单拒绝即释放占用并本地平仓，随后真实成交到达造成反向敞口 |
| `F03` | WebSocket 静默半开：对端不发送 FIN、RST 或 Close，帧停止到达 | 停止写入但保持 TCP 连接 | 应用层心跳或看门狗在阈值内判定失联并重连，私有流重连后执行对账 | 依赖 TCP 关闭事件，连接永久半开，止损指令发不出去 |
| `F04` | 私有流乱序：`FILLED` 早于 `PARTIAL_FILL` 或早于 `NEW` 到达 | 重排私有流帧顺序 | 状态机对任意顺序收敛到同一终态，且累计成交单调 | 状态机按到达顺序回退（终态被改回部分成交），累计成交量下降 |
| `F05` | 重复回执：同一 `ExecutionReport` 重放两次并带 `43=Y` | 复制一帧并标记可能重复 | 幂等去重，账本只记一次成交 | 重复计账，持仓翻倍 |
| `F06` | 503/429 风暴，带 `Retry-After`；`418` 表示持续触发 `429` 限频后 IP 被自动封禁（同样附带 `Retry-After`） | 连续返回限频错误一段时间 | 指数退避加抖动，且撤单请求保留独立预算，绝不与普通下单抢配额 | 全局限流下撤单被饿死，风险无法离场 |
| `F07` | 交易所主动强平或 ADL 成交，本地无对应 `clientOrderId` | 直接推送陌生成交 | 归类为外部/强平事件并更新持仓，同时触发保护单重估 | 丢弃无法匹配的成交，本地持仓与交易所永久偏离 |
| `F08` | 脏盘口：交叉簿（最优买价不低于最优卖价）、零价或负价 tick | 单帧注入畸形行情 | 行情层拒绝污染状态，标记数据不可用并暂停依赖该数据的策略 | 用交叉簿计算价差得到负成本，策略疯狂套利虚假机会 |
| `F09` | 时钟跳变导致签名时间戳越界，返回 `recvWindow` 类错误 | 偏移本地时钟或篡改时间戳 | 时钟偏移被监控并纠正；签名字段来自可注入时钟 | 盲目重试，越重试越失败；或硬编码放大窗口掩盖问题 |
| `F10` | 粉尘残量被拒：剩余量低于 `minQty` 或低于 `minNotional` | 目标量不能被最小步长整除 | 提前做步长与最小名义值归一化，残量并入末笔或转为主动放弃并记账 | 撤单-重挂死循环，把限频预算烧光 |
| `F11` | 三时刻 `SIGKILL`（`kill -9`）：写 WAL 后未发、发出后未落 WAL、撤单在途 | 进程级强杀，不执行任何清理 | 重启后按 WAL 与交易所对账恢复；三种时刻均无重复成交与无泄漏占用 | 只在“正常重启”路径做恢复，被强杀后重复下单或丢失在途单 |
| `F12` | 非对称分区：公开行情健康可用，而私有流与下单确认被黑洞 | 只丢弃私有流方向的数据包 | 区分“行情可用”与“交易不可用”，进入交易降级而非全系统停摆 | 因行情仍在更新而误判系统健康，继续下单却看不到任何回执 |

三条设计纪律比矩阵本身更重要：

1. 每个故障类都必须有**独立开关与组合能力**。真实事故很少只触发一类：`F12` 叠加 `F03` 再叠加 `F09` 才是“以为一切正常，其实什么都没收到”的经典形态。
2. 故障注入要能按事件序号精确定位，而不是随机时刻。这样失败的种子可以直接缩成最小复现用例。
3. 每一类都要有“应当观测到的反应”作为断言，而不是仅验证“没有崩溃”。

---

## 3. DST 架构：单一 PRNG 种子驱动的确定性仿真

确定性仿真测试（Deterministic Simulation Testing，DST）的核心不是“模拟交易所”，而是“把整个运行环境变成可重放的纯函数”。FoundationDB 的做法是把生产代码直接跑在模拟的时钟、网络、磁盘与进程崩溃之上，用单一 PRNG 种子驱动全部非确定性，使 `代码 + 种子` 成为逐位精确的复现键（Zhou et al., SIGMOD 2021）。TigerBeetle 的 VOPR 沿用同一范式：桩化时钟、网络与磁盘，从 `(git_commit, seed)` 复现任意失败，并把时间任意加速——一分钟仿真时间可以覆盖真实世界数天的测试量，从而在丢包、重排、分区、磁盘损坏下同时验证安全性与活性。

落地到交易系统，架构约束有四条：

| 约束 | 具体做法 | 违反后的后果 |
| :--- | :--- | :--- |
| 单线程驱动器 | 事件循环单线程推进，所有随机决策来自一个可复现的 PRNG 实例 | 多线程引入交错，种子无法复现失败 |
| 时间由仿真器推进 | 仿真时间可直接跳转；`sleep` 变成“推进到下一定时器” | 真实 `sleep` 让测试既慢又不可复现 |
| 故障注入在 socket 与帧边界 | 替换传输层：放回截断帧、畸形 JSON、HTML 502 页面、半帧、乱序帧 | 若在对象回调层注入，真实编解码与解析代码路径根本没被执行 |
| 真实编解码器保留 | 线上用的解析器、FIX 引擎、签名逻辑原样运行 | 换成假解析器等于只测了 Mock |

第四条是最容易被做错的一条。故障注入若发生在“已经解析成领域对象之后”，那么下面这些真实世界的杀手级输入永远不会被测到：

- 网关在限流时返回一段 HTML 502 页面而不是 JSON，解析器必须优雅失败而不是抛未捕获异常；
- WebSocket 分片导致半帧（前半帧到达后连接挂起），解析器必须缓冲而不是把半帧当完整帧；
- FIX 报文字段顺序变化、可选字段缺失、`BodyLength(9)` 与实际长度不一致；
- UTF-8 或多字节字符被切断在帧边界。

因此 Mock Venue 的正确形态是：**协议层真实，传输层虚拟**。虚拟传输层负责按种子注入截断、重排、延迟、丢弃与重复，并向真实解析器投递字节流。

---

## 4. 六条形式化不变量断言

不变量必须是可从外部状态判定的等式或不等式，而不依赖内部实现细节。以下六条构成最小充分集。

| 编号 | 断言 | 判据来源 | 捕获的真实缺陷 |
| :--- | :--- | :--- | :--- |
| `INV-1` | 母子单数量守恒 | 本地订单状态机 | 重复下单、漏下子单、残量丢失 |
| `INV-2` | 终态不可逆且累计成交单调 | 事件流回放 | 乱序回报导致的终态回退 |
| `INV-3` | 全部终态后无泄漏的预留保证金与预留仓位 | 本地账本 | 撤单失败路径不释放占用，导致后续被拒 |
| `INV-4` | 对账后本地与交易所双向收敛 | 对账器输出 | 幻觉成交、漏记成交、外部单被丢弃 |
| `INV-5` | 交易所侧硬限额从未被突破 | Mock Venue 的权威状态 | 只看本地缓存做风控，在途单未计入暴露 |
| `INV-6` | 请求速率不超过预算且能退避 | 传输层计数 | 重试风暴把撤单预算烧光，风险无法离场 |

`INV-1` 的守恒式与[执行引擎（EMS）母子单状态机、原生与合成冰山单及崩溃断点续传](../04-execution-microstructure/ems-parent-child-fsm-iceberg-and-crash-resumption.md)中的五桶守恒同源（其中 $Q_{\mathrm{open}}(p) \equiv Q_{\mathrm{working}}(p) + Q_{\mathrm{pend}}(p)$，即**在撤未决量 `Q_pend` 必须留在 `Q_open` 桶而绝不提前回流 `Q_rem`**；各数量均取无符号幅值，空头母单同样适用，且 `Q_rem` 仅在收到终态确认后增长）：

$$
Q_{\mathrm{filled}}(p) + Q_{\mathrm{open}}(p) + Q_{\mathrm{inflight}}(p) + Q_{\mathrm{rem}}(p) = Q_{\mathrm{target}}(p)
$$

$$
Q_{\mathrm{filled}}(p) \le Q_{\mathrm{target}}(p)
$$

（各项非负时第二式为第一式蕴含，但在断言实现中保留为独立校验以直接捕获负桶 bug。）

`INV-3`：所有订单进入终态后，预留资源必须归零。

$$
M_{\mathrm{reserved}} = 0,\qquad Q_{\mathrm{reserved}} = 0
$$

`INV-4`：对账收敛是双向的，缺任一向都会掩盖偏差。

$$
\mathrm{Pos}_{\mathrm{local}} = \mathrm{Pos}_{\mathrm{venue}},\qquad \mathrm{OpenOrders}_{\mathrm{local}} = \mathrm{OpenOrders}_{\mathrm{venue}}
$$

`INV-5` 必须在 Mock Venue 的权威状态上校验，而不是在本地缓存上校验——本地缓存正是可能出错的那一侧；且必须同时约束同向加仓与反向超调翻仓后的最坏净敞口：

$$
\max\!\Bigl(\left|\mathrm{Pos}_{\mathrm{venue}}(s,t) + Q_{\mathrm{open,buy}}(s,t)\right|,\ \left|\mathrm{Pos}_{\mathrm{venue}}(s,t) - Q_{\mathrm{open,sell}}(s,t)\right|\Bigr) \le L_{\max}(s)
$$

`INV-6`：

$$
R_{\mathrm{sent}}(\Delta t) \le R_{\mathrm{budget}}(\Delta t)
$$

并附加行为断言：在连续收到限频或 5xx 的窗口内，客户端必须触发退避或熔断，且撤单类请求保有独立预算。

---

## 5. 安全性与活性的对偶：最危险的单边断言

这是混沌测试里最容易写出“通过率 100% 的错误系统”的地方。一个把“收到 504 或 `CancelReject` 就把账户冻结”的实现，在 `INV-1` 到 `INV-5` 上会取得满分：它不再下单，所以数量守恒、无泄漏、无限额突破、终态稳定。但它在真实世界里会因为**拒绝执行止损平仓**而被动承担一次真实强平。

- 安全性（Safety）：任何时刻都不出现违反不变量的事，形式上即“坏事永不发生”。
- 活性（Liveness）：在故障消失后，系统必须能在**有界步数**内回到可交易状态，形式上即“好事终将发生”。

DST 的断言因此必须成对：

| 场景 | 只断言安全性会得到 | 必须补的活性断言 |
| :--- | :--- | :--- |
| 连续 `F01` 504 | 账户永久冻结，全部订单停在未知在途 | 在有限步数与有限仿真时间内，未知在途全部收敛为终态或确认为活 |
| `F02` 撤单被拒 | 撤单请求永不重试，订单长期挂在簿上 | 在有限步数内完成“重查-决策-再撤或接受成交”的闭环 |
| `F03` 半开连接 | 无新请求，因此无错误 | 心跳阈值内必须检出并重连，且重连后对账完成 |
| `F06` 限频风暴 | 停止一切请求，包括撤单 | 撤单预算独立且在退避结束后恢复，最坏情况仍有离场路径 |
| `F12` 非对称分区 | 全系统停摆 | 行情与交易两条健康通道分别判定，交易降级而监控继续 |

实现上，活性最实用的表述是“最大恢复步数”与“最大恢复仿真时间”两个上界，由仿真器测量而非人工估计。任何一次运行中超过上界即判失败，失败种子直接进入回归集。

---

## 6. 订单生命周期：未知在途与待撤状态

下图把 `F01`（504 未知在途）与 `F02`（`102=0` 撤单被拒）在状态机里的正确表达画出来。关键点是：`PendingCancel` 不是终态，`UnknownInFlight` 也不是终态，二者都必须能继续接收成交并最终收敛。

```mermaid
stateDiagram-v2
    [*] --> SENT
    SENT --> ACKED: 收到 NEW 回执
    SENT --> UNKNOWN_IN_FLIGHT: 504 或 RST 或无回执
    UNKNOWN_IN_FLIGHT --> ACKED: 幂等查单命中活单
    UNKNOWN_IN_FLIGHT --> FILLED: 查单返回已成交
    UNKNOWN_IN_FLIGHT --> REJECTED: 查单确认未接受
    ACKED --> PARTIAL: 部分成交
    ACKED --> PENDING_CANCEL: 零成交撤单出站
    ACKED --> FILLED: 一步全成
    PARTIAL --> PENDING_CANCEL: 撤单报文出站
    PENDING_CANCEL --> CANCEL_TOO_LATE: 35=9 且 102=0
    PENDING_CANCEL --> CANCELED: 撤单成功终态
    PENDING_CANCEL --> FILLED: 撤单前全部成交
    CANCEL_TOO_LATE --> FILLED: 延迟到达的成交终态
    CANCEL_TOO_LATE --> CANCELED: 查单或延迟回报确认已撤
    PARTIAL --> FILLED: 累计成交等于目标量
    FILLED --> [*]
    CANCELED --> [*]
    REJECTED --> [*]
```

`CxlRejReason(102)` 的标准 FIX 枚举（如 EBS Direct FIX 规格所示）包含 `0`（Too late to cancel）、`1`（Unknown order）、`3`（Already in Pending Cancel）等取值。状态机必须按原因码分流：`0` 与 `3` 意味着订单仍可能已成交或在途，绝不能释放占用；仅当结合 `OrdStatus(39)` 或后续 `ExecutionReport`/查单确认终态后才允许本地收口。把所有 `35=9` 一律当作撤单成功，是最常见的记账黑洞。

---

## 7. 失效边界与反面证据

- **Mock Venue 的规则永远是近似的**。队列位置、撮合优先级、隐藏流动性都无法忠实复制。因此它的用途是“验证系统在异常时序下的正确性”，而不是“预测策略收益”。用 Mock Venue 的回测结果做容量决策是范畴错误。
- **种子覆盖率不等于故障覆盖率**。单一种子只会命中一条故障路径；实践上用种子扫描（数千次运行）加故障权重偏置，并对每个未覆盖的故障类设置最低触发次数。
- **仿真加速会掩盖真实时间相关的缺陷**。把仿真时间跳跃后，依赖真实墙钟的外部组件（NTP 校时、证书过期、日志轮转）不再被测试，需要单独的真实时间集成测试。
- **真实协议细节无法在测试网获得**。加密货币交易所的 `-1007 TIMEOUT` 语义（执行状态未知而非拒绝）、`429`/`418` 与 `Retry-After` 的具体形态都必须以官方 API 文档为准建模，不能凭经验猜测。
- **混沌测试不能替代生产灰度**。它能证明“已知故障类别下系统正确”，不能证明“未知故障类别下系统安全”，后者仍依赖生产环境的限流、熔断与人工干预预案（见[交易所限频治理：闭环校准限流器、P0 撤单保留预算与四级优雅降级](exchange-rate-limit-governance-token-buckets-and-priority-queuing.md)）。

---

## 关联卡片

- [确定性事件回放与影子镜像：五类非确定性根因、四支柱状态机与意图差分](deterministic-event-replay-and-shadow-mirroring.md)：混沌测试产生的故障事件流需要确定性回放才能复现与缩例。
- [FIX / SBE / ITCH 线协议与会话恢复：141=Y 陷阱、二进制编码对比与四级延迟调优 ROI](wire-protocols-fix-sbe-itch-and-latency-tuning-roi.md)：`F01`–`F05` 的协议事实来源与畸形帧构造依据。
- [执行引擎（EMS）母子单状态机、原生与合成冰山单及崩溃断点续传](../04-execution-microstructure/ems-parent-child-fsm-iceberg-and-crash-resumption.md)：`INV-1` 守恒式与 `F11` 崩溃续传的上游定义。
- [实盘 OMS 对账与恢复：未知回执分类、启动与周期对账、保护单绑定与硬重启损失矩阵](live-oms-reconciliation-and-recovery.md)：`INV-4` 对账收敛与未知回执分类的工程实现。
- [实盘与回测偏差的系统排查手册](../03-backtesting-validation/live-backtest-discrepancy-debugging.md)：从线上差异反推需要补哪类故障注入。
- [中高频交易工程基础：零拷贝、无锁队列、时钟同步、WebSocket 断线重连与幂等状态机](low-latency-cpp-rust-quant-basics.md)：半开连接检测与幂等状态机的底层机制。
- [交易所限频治理：闭环校准限流器、P0 撤单保留预算与四级优雅降级](exchange-rate-limit-governance-token-buckets-and-priority-queuing.md)：`F06` 与 `INV-6` 的限流器实现细节。
- [事件溯源复式记账交易账本：科目表、逐币种守恒、双时态与 TigerBeetle/PostgreSQL 落地](event-sourced-double-entry-trading-ledger.md)：`INV-3` 预留资源归零在复式账本中的表达。
