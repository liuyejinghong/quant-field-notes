---
id: sys-live-oms-reconciliation-and-recovery
title: "实盘 OMS 对账与恢复：未知回执分类、启动与周期对账、保护单绑定与硬重启损失矩阵"
domain: 06-research-systems
subdomain: execution-frameworks
kind: architecture
markets: [crypto-perp, crypto-spot, futures, multi-asset]
tags: [oms, reconciliation, client-order-id, inflight-check, stoploss-on-exchange, position-break, recovery, execution-framework]
evidence: practitioner
sources:
  - "nautechsystems/nautilus_trader (LGPL-3.0, develop): crates/live/src/node/config.rs::LiveExecutionEngineConfig L434-497、crates/live/src/execution/manager.rs::check_inflight_orders L2092-2195、crates/live/src/node/reconciliation.rs::run_reconciliation_checks L70-130 与 reconciliation_check_due L711、crates/live/src/execution/reconciliation.rs::create_reconciliation_canceled L1057-1075、crates/live/src/execution/submission.rs::SubmissionRecoveryPolicy、docs/concepts/execution/reconciliation.md 与 reconciliation_runtime.md、docs/concepts/live.md L116"
  - "hummingbot/hummingbot (Apache-2.0, master): hummingbot/connector/client_order_tracker.py L45/L56/L59/L87-91/L105-109/L153-165/L221-265、hummingbot/core/data_type/in_flight_order.py::OrderState L21-32、hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_derivative.py::_handle_update_error_for_active_order L819-836、hummingbot/connector/markets_recorder.py::restore_market_states L344-348、Issue #8576（open，2026-11-18）"
  - "freqtrade/freqtrade (GPL-3.0, stable): freqtrade/freqtradebot.py::cleanup L229-262、startup_update_open_orders L573-618、handle_insufficient_funds L661-685、handle_onexchange_order L687-760、create_stoploss_order L1601-1630、handle_stoploss_on_exchange L1637-1685、manage_trade_stoploss_orders L1693-1731、handle_trailing_stoploss_on_exchange L1734、manage_open_orders L1772-1803；freqtrade/persistence/migrations.py::set_sqlite_to_wal L351-355"
  - "pst-group/pysystemtrade (GPL-3.0, master): sysexecution/stack_handler/fills.py::process_fills_stack L23-381、stack_handler/checks.py::stackHandlerChecks L12-79、stack_handler/create_broker_orders_from_contract_orders.py::preprocess_contract_order L83-115、sysproduction/run_stack_handler.py L17-25、stack_handler/balance_trades.py::create_balance_trade L16-47"
  - "vnpy/vnpy (MIT): vnpy/trader/engine.py::OmsEngine L375-622；vnpy/vnpy_ctastrategy (MIT): vnpy_ctastrategy/engine.py L77/L103-110/L196-221/L693-699/L735-753/L846-861、template.py::get_variables L76-83 与 active_orderids L398/L485/L507"
  - "nautechsystems/nautilus_trader (LGPL-3.0, develop): Polymarket Issues #3221/#3450/#5939 与 PR #5962/#5951/#5967、RFC #4876/#5375（状态截至 2026-12-20：#5967 open PR，Deposit Wallet reservation deadline 释放；#4876 open RFC；#5375 closed/not_planned，无修复 PR）"
updated: 2026-12-22
summary: "本地订单与持仓只是交易所真相的缓存；实盘 OMS 的可靠性来自三件套——启动对账门禁、周期性 inflight / open / position 检查、按计数阈值升级的幂等查单，而不是每日终了报表。"
---

# 实盘 OMS 对账与恢复：未知回执分类、启动与周期对账、保护单绑定与硬重启损失矩阵

> **核心判断**：本地订单与持仓状态只是交易所真相的缓存。实盘 OMS 的可靠性不取决于下单多快，而取决于三件事是否机械化：**启动对账门禁**（差异未解除就不启动）、**周期性 inflight / open / position 检查**、**未知回执按计数阈值升级的幂等查单**。对账不是"每日终了报表"，而是运行时持续运转的状态修正回路；五个生产级开源仓库（NautilusTrader、PySystemTrade、Freqtrade、Hummingbot、vnpy）的源码给出了同一结论的不同实现，也各自暴露了不同的失效边界。

| 维度 | 结论 |
|---|---|
| 未知回执 | 超时 / 5xx / 429 / 断线都不等于确认失败；只能用原 `client_order_id` 查单，达到计数阈值才升级为本地判定（Hummingbot 3 次、Nautilus 5 次 × 5000ms、Freqtrade 5 天） |
| 启动与周期 | 启动对账是门禁（Nautilus 报告不匹配则 actor 与策略不启动；Freqtrade 启动逐单重查）；周期检查是护栏（Nautilus 默认只开 inflight 检查，open / position 周期检查需显式配置间隔） |
| 保护单 | Freqtrade 止损单三分支：全部被撤则重建、trailing 撤旧换新、`InvalidOrder` 则紧急退出；Nautilus 用 `generate_missing_orders` 合成市价单对齐差异 |
| 持久化 | 内存 dict（vnpy）→ 声明变量 JSON（vnpy_ctastrategy）→ 跟踪快照（Hummingbot）→ SQLite WAL（Freqtrade）→ 数据库化订单栈（PySystemTrade）；每一级"硬崩溃后丢什么"都不同 |
| 仓位断层 | PySystemTrade 内部 break 只告警、外部 break 锁品种；Nautilus 把外部单归 `EXTERNAL` 策略，NETTING 账户多策略认领会分裂所有权 |
| 适合 | 自研或二次开发实盘 OMS 的工程师；评估开源框架实盘成熟度的小团队 |
| 不适合 | 把对账当日终报表；把"请求超时"直接当"下单失败"换 ID 重发的团队 |

---

## 1. 未知回执分类与幂等查单矩阵

"请求超时"与"确认不存在"是两种完全不同的事实。前者只说明客户端没收到回执，后者才是交易所给出的负向答案——而即便是后者，成熟框架也不会立即采信，而是计数达到阈值后才做本地判定。

| 回执类型 | 能断定什么 | 不能断定什么 | 正确动作 | 源码依据 |
|---|---|---|---|---|
| 请求超时 / WebSocket 断线 | 客户端在期限内没拿到回执 | 交易所是否收到、是否已成交 | 冻结同 ID 的重发，用原 `client_order_id` 查询；状态机不允许回退 | Nautilus `check_inflight_orders`：以单调时钟计，提交后超过 `inflight_check_threshold_ms=5000` 即向交易所发查单请求；幂等 ID 原则见[中高频工程基础卡](low-latency-cpp-rust-quant-basics.md)第 4 节 |
| HTTP 5xx / 429 / 连接错误（查单失败） | 这一轮没查到 | 订单状态，尤其不能推出"订单不存在" | 跳过本轮、退避后重查；不计入 not-found 计数 | Freqtrade `manage_open_orders`：`ExchangeError` → 记录日志后 `continue`；`startup_update_open_orders`：`ExchangeError` 仅告警，等下一次处理 |
| 交易所明确返回 NOT_FOUND | 交易所当前查不到这个 ID | 订单一定没被接受（可能是索引延迟、超出回看窗或 ID 映射丢失） | 计数超阈值后才本地判定，并保留"仍可能成交"的旁路记录 | Hummingbot `process_order_not_found`：计数 `> lost_order_count_limit=3` 且订单非终态 → 置 `FAILED` 并移入 `_lost_orders`；Nautilus 周期检查：`PARTIALLY_FILLED` 遇 Not found → `CANCELED`（已成交保留），`PENDING_UPDATE` / `PENDING_CANCEL` 遇 Not found → 保持未决 |
| 重试上限耗尽 | 自动恢复预算用完 | 交易所侧结果 | 按预设策略本地收口，并给合成事件打上对账标记 | Nautilus `retry_count >= inflight_check_retries=5` 后进入 `exhaust_submission`；默认 `RetainUnresolved` 保留未确认提交、停止自动逐单恢复查询；`ResolveLocally` 下 `Submitted → Rejected(INFLIGHT_TIMEOUT)`、`PendingCancel → Canceled`；所有合成事件 `reconciliation=true` |
| 订单超过本地时限 | 本地等不下去了 | 是否已部分成交 | 先查单再撤，撤单确认前不改仓位 | Freqtrade 启动对账：`InvalidOrderException` 且订单日期早于 5 天 → 本地按 `TIMEOUT` 撤销；不足 5 天只告警 |

三条可直接落地的规则：

1. **类型隔离**：查单失败（网络层）与订单不存在（语义层）必须是两个异常类型、两条计数器。Hummingbot 的 Hyperliquid 永续连接器把 `except Exception` 兜底的全部异常（含 HTTP 5xx / 429）一并送入 `process_order_not_found`，见第 6 节 #8576。
2. **确认失败不等于确认消失**：Hummingbot 的"丢失单"仍在 `all_fillable_orders`（active + cached + lost）与 `all_updatable_orders`（active + lost）中，成交与状态回报仍会更新它；Nautilus 在 `RetainUnresolved` 下不让任何订单仅因超时而关闭。本地判定的终态必须能被之后的交易所事实覆盖。
3. **合成事件可识别**：Nautilus 所有对账合成事件带 `reconciliation=true`（如 `create_reconciliation_canceled`），策略与审计日志据此区分"交易所说的"和"本地猜的"。

---

## 2. 启动对账与周期对账机制对比

启动对账回答"重启前发出的单和持仓现在怎样了"，周期对账回答"运行中本地与交易所是否已经漂移"。两者真相源都是交易所报告，差别在触发时机、并发约束与失败处置。

| 引擎 | 启动对账（触发与真相源） | 周期检查 | 串行 / 并发约束 | 失败处置 |
|---|---|---|---|---|
| NautilusTrader | 默认开启：`reconciliation=true`、`reconciliation_startup_delay_secs=10.0`、`reconciliation_lookback_mins` 决定回看窗；拉取交易所订单 / 成交 / 持仓报告重建缓存 | `inflight_check_interval_ms=2000` 默认开启；`open_check_interval_secs` 与 `position_check_interval_secs` 为可选项，不配置即不做周期 open / position 检查；`position_check_lookback_mins=60`、`position_check_retries=3` | inflight / open / position 三类检查由节点循环统一调度；open 单对账进行中则 position 对账延后，position 对账进行中则 open 对账延后，互斥串行 | 报告不匹配则启动失败、actor 与策略不启动；`ShuttingDown` 状态跳过全部检查；position 差异按品种 × 账户计数，重复未解决则暂停该配对的主动对账直至差异消失 |
| PySystemTrade | 无启动门禁；定时循环首项即 `check_external_position_break`（券商 vs 数据库合约仓位） | `process_fills_stack` 每轮按 broker → broker DB → contract → instrument 逐层传递成交 | 单进程定时器顺序执行，无并发对账 | 内部 break 仅 CRITICAL 日志"not locking just warning"；外部 break 锁品种；数据库券商单匹配不到券商订单 → 告警且不传递成交 |
| Freqtrade | `startup` → `startup_update_open_orders`：遍历数据库全部 open orders，逐单 `fetch_order_or_stoploss_order` 后 `update_trade_state`；`dry_run` 或 `skip_open_order_update` 时跳过 | 每轮 `manage_open_orders` 与 `handle_stoploss_on_exchange` 逐单重查 | 单进程事件循环，按 trade 逐个处理 | `InvalidOrderException` 超 5 天 → 本地 `TIMEOUT` 撤销；`ExchangeError` → 告警跳过；退出单超时次数达 `exit_timeout_count` → 紧急退出 |
| Hummingbot | `MarketsRecorder.restore_market_states` 从 SQL 读 `MarketState.saved_state` → `restore_tracking_states`：open 单重新跟踪，FAILED 单恢复为 lost | `ClientOrderTracker` 以 `all_updatable_orders`（active + lost）为集合逐单 `_request_order_status`，查单异常经 `_handle_update_error_for_active_order` 路由，not-found 逐单计数 | 每个 connector 一个 tracker 与一个跟踪任务 | not-found 超限 → `FAILED` + `_lost_orders`；丢失单仍参与状态与成交更新；重启后需人工核对 |
| vnpy | 无：`OmsEngine` 的委托 / 成交 / 持仓 / 活动单全部是 `__init__` 内的内存 dict，类中无 `init()`、无持久化、无对账入口；`CtaEngine.init_engine` 只 `load_strategy_data()` 恢复声明变量 | 无内建周期对账；状态靠网关事件推送（`EVENT_ORDER` / `EVENT_TRADE` / `EVENT_POSITION`）刷新 | 单事件引擎 | 重连后的委托 / 成交 / 持仓查询属于网关层职责，本卡不对其下结论；硬重启后的损失见第 4 节 |

对 Nautilus 的两点补充：其一，`submission_recovery_policy` 默认 `RetainUnresolved`，官方文档明示 submission recovery **不跨重启**（`live.md` L116：does not implement recovery across restarts），崩溃时在途的提交只能交给下一次启动对账；其二，周期 open 检查会跳过"最后更新时间早于回看窗"的缺失单并只告警一次，长期挂在本地又不在交易所的陈旧单不会自动收敛。

---

## 3. 保护单（止损 / 止盈）绑定与孤儿清扫

保护单的要害是它与持仓的绑定关系必须是一个**可重算的不变量**（有仓位 ⇔ 存在一张有效的保护单），每次对账都要重新校验这个不变量，而不是开仓时挂一次就默认它一直存在。

| 场景 | Freqtrade `stoploss_on_exchange` 的处理 | 代码位置 |
|---|---|---|
| 止损单状态为 `closed` / `triggered` | 记 `exit_reason = STOPLOSS_ON_EXCHANGE`，通知并按止损处理 | `handle_stoploss_on_exchange` |
| 入场已成交但交易所上没有止损单 | `create_stoploss_order` 立即补挂；补挂失败且已被强平则终止本轮 | `handle_stoploss_on_exchange` → `create_stoploss_order` |
| 止损单全部被撤（手工或交易所） | 用 `stoploss_or_liquidation` 重建一张；重建失败只告警 | `manage_trade_stoploss_orders` |
| trailing / 自定义止损移动了价位 | 先撤旧单再挂新单，`stoploss_on_exchange_interval` 默认 60 秒内不重复操作 | `handle_trailing_stoploss_on_exchange` |
| 补挂时资金不足 `InsufficientFundsError` | `handle_insufficient_funds` 逐单重查；仍无法解释则 `handle_onexchange_order` 用 `fetch_orders` 找回不在数据库的单，收编为该 trade 的订单并标 `SOLD_ON_EXCHANGE` | `create_stoploss_order` → `handle_insufficient_funds` → `handle_onexchange_order` |
| 补挂时 `InvalidOrderException` | 记录错误后 `emergency_exit` 市价强平 | `create_stoploss_order` |
| 进程退出 | `cleanup` 按 `cancel_open_orders_on_exit` 决定是否 `cancel_all_open_orders`，再 `check_for_open_trades` | `cleanup` |

NautilusTrader 走的是另一条路：`generate_missing_orders=true` 时，对账发现本地缺失而交易所存在的差异，就合成 MARKET 单把本地状态对齐到报告值；没有缓存单的 `FillReport` 会合成一张带 `FILL_REPORT` 标签的市价单。但文档同时写明：关闭生成也不允许未解决的报告通过启动——**对齐差异可以自动，放行启动不能自动**。

把两者放在一起看，保护单绑定有三个必须自己承担的设计点：保护单 ID 与持仓 ID 的持久化映射（重启后还能找到那张单）；"保护单被撤"的检测周期（决定了裸露时间上限）；补挂失败时的降级路径（强平还是告警人工）。

---

## 4. 状态持久化分级与硬重启损失矩阵

"能不能重启"取决于崩溃瞬间丢的是什么。五个仓库恰好覆盖了从纯内存到数据库化订单栈的完整谱系。

| 级别 | 实现 | 持久化了什么 | 硬崩溃重启后会丢什么 | 源码依据 |
|---|---|---|---|---|
| L0 纯内存 dict | vnpy `OmsEngine` | 什么都不存：`ticks` / `orders` / `trades` / `positions` / `active_orders` 全是 `__init__` 内的 dict | 全部本地订单、成交、持仓与活动单映射；文件内 `load_json` / `save_json` 只属于 `WechatEngine` | `vnpy/trader/engine.py` L386-397 |
| L1 声明变量 JSON | vnpy_ctastrategy `cta_strategy_data.json` | 只存 `get_variables()` 返回、由策略在 `variables` 中声明的属性；`sync_strategy_data` 仅在成交回报、优雅 `stop_strategy` 与 `sync_data()` 时触发 | `active_orderids` 不是变量，必丢；`orderid_strategy_map` 必丢，旧单的成交回报找不到策略；最后一次成交之后的 `pos` 变动；内置 ATR-RSI 模板的 `variables` 连 `pos` 都未列入 | `engine.py` L196-221 / L693-699 / L735-753 / L852-861，`template.py` L76-83 / L398 / L485 / L507 |
| L2 跟踪快照 | Hummingbot `ClientOrderTracker`（经 `MarketsRecorder` 落入 SQL `MarketState.saved_state`） | 序列化的 in-flight 订单状态 | 快照之后的订单状态变化；重启后 open 单恢复跟踪、FAILED 单恢复为 lost，仍需人工核对 | `client_order_tracker.py` L153-165，`markets_recorder.py` L344-348 |
| L3 SQLite WAL | Freqtrade `Trade` / `Order` 表，`PRAGMA journal_mode=wal` | 交易、订单、止损单及状态 | 已提交事务不丢；但源码注释承认 SQLite 不强制外键，手工删 trade 会留下无主 Order，启动时只告警并忽略；交易所侧状态仍要逐单重查 | `migrations.py` L351-355，`freqtradebot.py` L573-618 |
| L4 数据库化订单栈 | PySystemTrade 三层订单栈 + 合约 / 策略仓位表；Nautilus 启动时从交易所报告重建缓存 | 订单栈记录、仓位表、成交 | PySystemTrade 的保护来自每轮用券商订单重新匹配数据库券商单；Nautilus 明示 submission recovery 不跨重启，在途提交交给启动对账 | `fills.py` L35-68，`live.md` L116 |

两条推论：第一，持久化级别越高，"重启后丢什么"越少，但没有任何一级能免除启动对账——L3 仍然要逐单重查，L4 仍然要重做仓位断层检查。第二，最容易丢的不是"仓位"而是"工作单的 ID 映射"：vnpy 丢 `vt_orderid → strategy`，Hummingbot 丢跟踪状态，Freqtrade 靠数据库保住了 Order 但仍需交易所确认；自研 OMS 若只持久化仓位不持久化在途订单 ID，崩溃后 `cancel_all` 一定撤不到旧单。

---

## 5. 外部手工单与仓位断层（Position Break）处置

外部手工单指绕过 OMS 直接在交易所下的单。它一定会出现，问题只是系统发现后做什么。

| 引擎 | 断层检测 | 处置 | 代码依据 |
|---|---|---|---|
| NautilusTrader | 启动与周期对账发现无主订单 / 成交 / 持仓 | 未认领的交易所订单归 `EXTERNAL` 策略并打 `VENUE` 标签，仓位对账合成单归 `EXTERNAL` 并打 `RECONCILIATION` 标签；策略可按 instrument 认领，认领后订单与成交改挂认领策略 ID；`filter_unclaimed_external_orders` 可直接丢弃无主事件 | `reconciliation.md` L390-401 |
| PySystemTrade | 定时循环首项 `check_external_position_break`：券商 vs 数据库合约仓位；另有 `check_internal_position_break`：策略 vs 合约仓位 | 内部 break 仅 CRITICAL"not locking just warning"；外部 break → CRITICAL + `add_lock_for_instrument`；锁定后 `preprocess_contract_order` 直接返回 `missing_order` 且不打日志（注释：避免刷屏），合约单静默不生成券商单；断层消失自动 `remove_lock_for_instrument`；`panic_order` 绕过全部检查与缩量；`create_balance_trade` 用券商成交合成合约 / 策略 balance 单回写数据库仓位 | `checks.py` L12-79，`create_broker_orders_from_contract_orders.py` L83-115，`balance_trades.py` L16-47，`run_stack_handler.py` L17-25 |
| Freqtrade | 资金不足时 `handle_onexchange_order`：`fetch_orders(since = 开仓时间 − 10 秒)` 找出不在数据库的同交易对订单 | 收编为该 trade 的订单并标 `exit_reason = SOLD_ON_EXCHANGE`；若 trade 只有被全部撤销的入场单则从数据库删除 | `freqtradebot.py` L687-760 |

两个设计分野值得记住。其一是**锁还是不锁**：PySystemTrade 对内部断层（策略层 vs 合约层）只告警，对外部断层（券商 vs 数据库）才锁品种——前者是自家逻辑分歧，后者意味着有人在系统外动了仓位，fail-closed 更安全。其二是**NETTING 账户的所有权分裂**：交易所只报账户级净仓，而 Nautilus 允许多个策略各持同一账户同一品种的缓存仓位，文档建议每个 NETTING 账户 / 品种只由一个策略认领外部状态，否则净仓对上去了、每个策略各自的对账却对不上。

手工单的正确处置只有两种：收编（归到某个策略或 `EXTERNAL`）或隔离（锁品种直至人工处理）。删除本地记录假装交易没发生过，是[变更控制规范](../08-agent-workflows/production-strategy-change-control.md)明令禁止的恢复方式。

---

## 6. 失效方式与反面证据

1. **Hummingbot Issue #8576（Hyperliquid 永续连接器，open，2026-11-18）**：`_handle_update_error_for_active_order` 的 `except Exception` 兜底把所有异常（含 HTTP 500 / 502 / 429 与连接错误）送入 `process_order_not_found`。超过 3 次后仍在交易所挂着的活单被判 `FAILED`，会重发失败单的策略（issue 以 V2 grid executor 为例）在原单之上重复下单，原单无人跟踪却继续成交；报告者称约 5 分钟的 HTTP 500 窗口内记录 949 次错误、468 张订单被判丢失并被网格重下，事后 `stop-bot` 只撤到了仍被跟踪的单。教训：把"查不到"与"不存在"合并成一个计数器，等价于把交易所故障放大成仓位事故。该路由在 Hyperliquid 永续连接器上经源码确认，其他连接器的异常路由不在确认范围。
2. **回看窗之前的外部单导致仓位漂移**：Nautilus 文档明示，早于 `reconciliation_lookback_mins` 的外部单会让按成交重建的仓位与交易所净仓不一致；只能加大窗口、恢复保留的执行状态，或以权威持仓报告对齐数量。
3. **缺失开仓成交会阻断启动**：若从缺少开仓成交的成交记录重建线性品种的净仓（含加仓与部分减仓），数量可能对上但均价超出容差；当报告要求均价匹配时，启动校验直接阻止节点启动。
4. **`RetainUnresolved` 下没有订单会仅因超时而关闭**：若交易所的撤单事件丢失，恢复到命令前状态的订单需要后续事件或报告才能关闭；不开启周期 open 检查，它就会一直挂着。
5. **SQLite 无外键**：Freqtrade 源码注释承认 SQLite 不强制外键约束，手工删除 trade 会留下无主 Order；启动对账对此只告警并忽略，不会修复。
6. **vnpy 工作单 `vt_orderid` 失联**：`active_orderids` 与 `orderid_strategy_map` 都不持久化，硬重启后 `cancel_all` 遍历的是空集合，旧单撤不到；旧单的成交回报查不到策略而被直接丢弃，`pos` 从此与交易所脱节。
7. **"丢失"状态语义过载**：Hummingbot `OrderState` 没有 LOST，丢失 = `FAILED` + 旁路字典 `_lost_orders`；策略看到 `FAILED` 会按"被拒"处理而重发，而丢失单其实仍可能成交，#8576 正是这一语义缺口与异常路由缺口的叠加。
8. **静默跳过**：PySystemTrade 锁品种后合约单静默不生成、Nautilus 跳过回看窗之前的缺失单只告警一次——这类"不打日志"的设计在故障时表现为订单莫名没发出去，运维必须另有"预期订单 vs 实际订单"的独立核对。
9. **静态源码审计范围边界**：Nautilus 条件单绑定（`protection.rs`）、Hummingbot 非 Hyperliquid 连接器的异常路由、vnpy `StopOrder` 本地止损与 CTP 重连查询、ccxt / Lean / barter-rs 的事务处理均未读码，不作为本卡结论。
10. **链上混合 CLOB 的合法小额 BUY overfill 例外**：Polymarket 链上份额为 6 位小数，签名 `makerAmount` / `takerAmount` 只锁定比例，价格改善与签名截断会让 BUY 实际成交份额略高于签名量（实测 6 micro-shares；tick=0.001 单次舍入步上界 +10 micro-shares，不含价格改善与多笔拆分）。若 OMS 把任何多出份额一律拒收，本地会停在 ACCEPTED 0 filled 而链上已持仓；Nautilus 以 `requires_authoritative_fills=true` 与恢复时点补记终态报告处理，且不开启 `allow_overfills`，详见 [Polymarket 实盘对账卡](prediction-market-live-reconciliation-overfills-and-settlement.md)。

---

## 关联卡片

- [NautilusTrader 架构评析：Rust 核心 + Python 绑定与回测实盘同构设计](nautilus-trader-architecture.md)
- [AlephTX/aleph-tx 架构审计：跨语言共享内存 Seqlock、消费型 Typestate OMS 与封存评估网关](aleph-tx-architecture.md)
- [PySystemTrade 架构评析：Rob Carver 模块化期货 CTA 研究到生产全链路](pysystemtrade-architecture.md)
- [加密开源执行框架对比：Freqtrade 方向性 CTA vs Hummingbot 做市与套利](hummingbot-and-freqtrade-comparison.md)
- [国内期货 CTA 引擎工程：vnpy_ctastrategy 生命周期、回测统计口径陷阱与 CTP 实盘边界](china-futures-cta-engineering-vnpy.md)
- [内联前置风控网关：15c3-5 监管蓝本、五道确定性硬校验与四级 Kill Switch](pre-trade-risk-gateway-15c3-5-and-kill-switches.md)
- [多策略虚拟子账户、内部净额化与归因：双账本不变量、反逆向选择转移定价与目标-增量聚合](multi-strategy-virtual-subaccounts-attribution-and-internal-netting.md)
- [自成交预防（STP/SMP）与洗售合规：两层次防御、跨场所原生规格矩阵与防环状态机](../04-execution-microstructure/self-trade-prevention-stp-smp-and-wash-trade-compliance.md)
- [交易所限频治理：闭环校准限流器、P0 撤单保留预算与四级优雅降级](exchange-rate-limit-governance-token-buckets-and-priority-queuing.md)
- [执行引擎（EMS）母子单状态机、原生与合成冰山单及崩溃断点续传](../04-execution-microstructure/ems-parent-child-fsm-iceberg-and-crash-resumption.md)
- [多交易所统一抽象层的语义泄露与能力矩阵架构](multi-venue-adapter-semantic-leaks-and-capability-matrix.md)
- [中高频交易工程基础：零拷贝、无锁队列、时钟同步、WebSocket 断线重连与幂等状态机](low-latency-cpp-rust-quant-basics.md)
- [零到一交易系统装配蓝图：Reuse / Buy / Own 三分红线、四赛道装配表与渐进交付门禁](zero-to-one-trading-system-blueprint.md)
- [整机级故障、灾备演练（RTO/RPO）与单一执行实例防脑裂](host-failover-dr-and-single-writer-guard.md)
- [AI 交易系统的平台无关安全护栏原则](../08-agent-workflows/agent-trading-safety-guardrails.md)
- [实盘策略升级、参数热切换与灰度回滚变更规范](../08-agent-workflows/production-strategy-change-control.md)
- [实盘与回测偏差的系统排查手册](../03-backtesting-validation/live-backtest-discrepancy-debugging.md)
- [GitHub 量化交易高含金量开源生态全景与选型指南](open-source-quant-projects-landscape.md)
- [实盘可观测性、防疲劳告警与交易所死人开关（Dead-Man's Switch）工程](trading-observability-alerting-and-dead-mans-switch.md)
- [交易基础设施安全（OpSec）：API 权限边界、机密隔离与供应链防盗](trading-infrastructure-opsec-secrets-and-supply-chain.md)
- [事件溯源复式记账交易账本：科目表、逐币种守恒、双时态与 TigerBeetle/PostgreSQL 落地](event-sourced-double-entry-trading-ledger.md)
- [定点算术与确定性舍入：float64 失效、加宽溢出证明与 RoundingVariance 记账](fixed-point-arithmetic-and-deterministic-rounding.md)
- [确定性事件回放与影子镜像：五类非确定性根因、四支柱状态机与意图差分](deterministic-event-replay-and-shadow-mirroring.md)
- [Mock 交易所混沌测试与不变量断言：十二类故障注入矩阵、DST 架构与安全/活性对偶](mock-venue-chaos-testing-and-invariant-assertions.md)
- [盘后 T+1 清算、独立 Drop Copy 与四方自动对账分诊](post-trade-clearing-drop-copy-and-four-way-reconciliation.md)
- [Polymarket 实盘对账：6 位小数 Overfill、结算状态机与 Protocol V2 权限边界](prediction-market-live-reconciliation-overfills-and-settlement.md)
- [实盘 OMS 异步对账竞态与状态漂移：LEAN 期权误指派、NautilusTrader 卡死 ACCEPTED、Hummingbot 端口脑裂](live-oms-reconciliation-races-and-stale-state.md)
