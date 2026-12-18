---
id: sys-aleph-tx-architecture
title: "AlephTX/aleph-tx 架构审计：跨语言共享内存 Seqlock、消费型 Typestate OMS 与封存评估网关"
domain: 06-research-systems
subdomain: execution-frameworks
kind: architecture
markets: [crypto-perp]
tags: [aleph-tx, go, rust, python, shared-memory, seqlock, typestate, oms, risk-domain, mcp]
evidence: practitioner
sources:
  - "AlephTX/aleph-tx (MIT, HEAD cd33f7b42b304f88eb435a42f3fc4f71fe6deff1, pushed 2026-12-18, 77 stars, created 2026-02-13) 源码审计：LICENSE、feeder/shm/matrix.go、crates/aleph-abi/src/{bbo,events}.rs、crates/aleph-shm/src/seqlock.rs"
  - "AlephTX/aleph-tx (HEAD cd33f7b): crates/aleph-exec/src/{typestate,oms/mod}.rs、src/bin/lighter_inventory_mm.rs、docs/CROSS_VENUE.md、src/runtime/venue_port_live_bulk.rs"
  - "AlephTX/aleph-tx (HEAD cd33f7b): scripts/aleph_sealed_eval_gateway.py (1,839 行)、scripts/aleph_quant_mcp.py (666 行)"
updated: 2026-12-19
summary: "MIT 许可的 Go+Rust+Python 多所永续执行与研究基础设施；价值在共享内存 ABI、两级退避 Seqlock、消费型 Typestate 敞口守恒、流动性/风险域分离与只读审计原语，而非开箱印钞或实盘盈利背书。"
---

# AlephTX/aleph-tx 架构审计：跨语言共享内存 Seqlock、消费型 Typestate OMS 与封存评估网关

> **核心判断**：`AlephTX/aleph-tx`（MIT，Go + Rust + Python，HEAD `cd33f7b`，77★，2026-02 创建、2026-12 仍活跃）是面向多所永续的执行与研究基础设施。它的可复用价值是**六项工程原语**——跨语言共享内存 ABI、两级协作退避 Seqlock、消费型 Typestate + RAII 最坏敞口守恒、流动性域/风险域隔离、OS 级单次封存评估网关、纯 stdlib 只读审计 MCP——而不是开箱印钞机，更不构成实盘盈利背书。

| 原语 | 核心机制 | 审计注意 |
| :--- | :--- | :--- |
| 共享内存 ABI | 64B 缓存行 `ShmBboMessage`、ABI v2 `feeder_receipt_ns`、V2 128B 私有事件 | 矩阵实际 1,552 KiB，注释残留 640 KB |
| 两级退避 Seqlock | 1,024 次纯 spin → 32 次 yield → 50 µs sleep，上限 2 ms | 超时返回 `false` 的 fail-closed 语义 |
| 消费型 Typestate OMS | `DispatchedOrder` 线性 RAII 账本与 `PendingFillCoverage` | 逃生舱与未迁移 runner 需单独核验 |
| 域分离 | 流动性域与风险域解耦，跨盘口共享风险域需显式开关 | BULK 文档与代码漂移 |
| 封存评估网关 | `flock` 排他锁 + SHA-256 + 预留记录防重复盲测 | 多窗诊断不等同单窗连续评估 |
| 只读审计 MCP | 纯 stdlib、零下单接口、恰好 8 工具 | 不替代实盘执行或风控网关 |

---

## 1. 跨语言共享内存 ABI 与两级退避 Seqlock

Go 采集侧（`feeder/shm/matrix.go`）与 Rust 消费侧（`crates/aleph-abi/src/bbo.rs`）共用同一 64 字节缓存行对齐布局 `ShmBboMessage`（`#[repr(C, align(64))]`）：

| 偏移 | 字段 | 类型 | 说明 |
| :--- | :--- | :--- | :--- |
| 0 | `seqlock` | `u32` | 读写一致性序号 |
| 4 | `msg_type` | `u8` | 消息类型 |
| 5 | `exchange_id` | `u8` | 交易所槽位编号 |
| 6 | `symbol_id` | `u16` | 标的编号 |
| 8 | `timestamp_ns` | `u64` | 行情时间戳 |
| 16..48 | `bid_price/bid_size/ask_price/ask_size` | `f64` | 双边价量 |
| 48..56 | `feeder_receipt_ns` / `SHM_MAGIC_V12[0..8]` | `u64` / `[u8; 8]` | 其余槽位为 `feeder_receipt_ns`（ABI v2，0 表未知/旧版 V12）；仅槽位 `[0][0]` 此处与 16 字节魔数 `SHM_MAGIC_V12` 前 8 字节重叠写入 |
| 56..64 | `_Reserved` / `SHM_MAGIC_V12[8..16]` | `[u8; 8]` | 其余槽位为零填充保留区 `_Reserved`（8 字节）；仅槽位 `[0][0]` 由魔数后 8 字节占用 |

- **矩阵真实占用与注释漂移**：维度为 `NUM_SYMBOLS=2048`、`NUM_EXCHANGES=12`（0 保留、1 Hyperliquid、2 Lighter、3..5 legacy、6 Binance、7 Arcus、8 LighterRH、9 Entropy、10 TradeXYZ、11 Extended）。实际尺寸为 `SymbolVersions` 16,384 B（16 KiB）加 `BboMatrix` 1,572,864 B（1,536 KiB），合计 **1,589,248 B（1,552 KiB）**；而 `matrix.go` 结构体注释仍残留旧值 "640 KB (2048×5×64 bytes)"，属于文档/注释漂移。12 个 slot 是矩阵容量，不代表 12 家均已接入实时交易。
- **私有事件双版本**：`crates/aleph-abi/src/events.rs` 定义 V1 64 字节 `ShmPrivateEvent`（已弃用）与 V2 128 字节双缓存行私有事件（`OrderCreated=1`、`OrderFilled=2`、`OrderCanceled=3`、`OrderRejected=4`、`PrivateStreamLost=5`）。
- **线协议与执行边界分工**：共享内存 BBO 线协议用 `f64` 存价量以压低跨进程写入成本；进入 Rust 执行与 OMS 边界后改用 `Decimal` 与 `SizeLots`，避免浮点舍入污染仓位与敞口核算，对应[定点算术与确定性舍入](fixed-point-arithmetic-and-deterministic-rounding.md)的边界原则。
- **两级退避 Seqlock（`crates/aleph-shm/src/seqlock.rs`）**：`DEFAULT_MAX_SPINS=10_000`，前 `FAST_SPINS=1_024` 次仅 `std::hint::spin_loop()`（零系统调用、零时钟读取）；非 miri/loom 下超出后进入慢路径，先 `YIELD_SPINS=32` 次调用 `thread::yield_now()`，随后每次 `thread::sleep(50 µs)`，总协作等待上限 `MAX_COOPERATIVE_WAIT_US=2_000`（2 ms），超时或耗尽返回 `false` 以 fail-closed。此处仅审计源码机制，未运行基准，故不给出任何纳秒级读延迟数值。

## 2. 消费型 Typestate 管线与 `UnifiedOms` 最坏敞口守恒

`crates/aleph-exec` 用类型状态把订单意图的每一步固化为不可跳过的类型转换：

```text
DraftIntent --reserve_risk()--> RiskReservedIntent
  --journal()/journal_with()/journal_with_kind()--> JournaledIntent
  --dispatch()/into_dispatched()--> DispatchedOrder
```

- **线性 RAII 预留账本**：`ReleaseGuard` 绑定 `AtomicU64` 计步账本 `ExposureReservationLedger`，以 CAS 预留敞口，`Drop` 时最多释放一次；`is_exempt()` 可显式绕过上限。类型系统保证正常路径不会"忘了释放"，但仍需视作需要审计逃生舱的机制。
- **`UnifiedOms` 最坏情况敞口守恒**：维护 `live` 与有界 `retired` 淘汰队列，并以 `TradeDedup` 去重成交。`cancel_locally`：`PendingCreate` 状态直接允许；`PendingCancel` 状态须同时满足 `never_reached_venue`（`!gateway_ack_seen && !exchange_open_seen && order_id.is_none() && filled_qty==0 && pending_modify.is_none()`）与 `pending_cancel.was_pre_open`，其他状态一律拒绝；`PendingCancel` 收到 `on_exchange_open` 且 `recancel_on_open=true` 时，输出 `recancel_required=true`，随后将该标志清零为 `false`（一次性重撤信号）；`enter_venue_terminal` 设置 `PendingFillCoverage`（`venue_filled_qty` 与 `max_fillable_qty`）：在 `venue_filled_qty=Some(venue)` 分支满足 `fills_cover` 时清零 `reserved_qty`，并以布尔判定 `fills_exceed` 作为超额返回标记；在 `venue_filled_qty=None` 分支计算 `uncovered = max(max_fillable_qty - filled_qty, 0)`，仅当 `uncovered` 归零时才清除 `pending_fill_coverage` 并令 `reserved_qty=0`，防止"交易所已终态但迟到成交仍可能回来"时过早释放额度。

**必须单独记录的风险边界**：

1. 逃生舱 `DispatchedOrder::disarm_guard()` 与 `release_terminal()` 允许显式提前解除/释放，属于可在异常路径绕开 RAII 守恒的入口，审计时必须确认调用条件。
2. `finish_terminal()` 在 `oms.get_by_client_id(&self.client_id)` 返回 `None`（订单已被淘汰）时返回 `can_release=true`，即在查不到本地订单记录时选择放行释放。
3. 路由分叉：`src/bin/lighter_inventory_mm.rs` 仍使用独立 `OrderTracker`，并非全仓 runner 都已统一走 `UnifiedOms`。

## 3. 流动性域与风险域隔离及文档漂移

`docs/CROSS_VENUE.md` 与源码区分两层语义：**流动性域**决定盘口/撮合是否同一本账，**风险域**决定保证金与敞口是否合并计算。

| 场所 / 合约族 | 流动性域 | 风险域归属 | 关键约束 |
| :--- | :--- | :--- | :--- |
| 原生 Hyperliquid | 独立盘口 | 共享风险域 | 与 Entropy / TradeXYZ 盘口不同账 |
| Entropy（`io:SYMBOL`） | 独立盘口 | 共享风险域 | 与 TradeXYZ 组合需 `allow_shared_risk_domain: true` |
| TradeXYZ（`xyz:SYMBOL`） | 独立盘口 | 共享风险域 | 同一风险域不等于同一盘口 |
| `lighter`（Core） | Core 盘口 | 保守归入同一 `lighter` 风险域 | 与 Robinhood 版合约、排序器独立 |
| `lighter_robinhood` | Robinhood Chain `466324` 盘口 | 同一 `lighter` 风险域 | 以 USDG 计价，域名 `api.rh.lighter.xyz` |

- **相同 market ID 不代表同一盘口**：`lighter`（Core）与 `lighter_robinhood` 合约与排序器独立，但注册表仍保守归入同一 `lighter` 风险域；USDG 说明也不等价于 USDC 结算保证。
- **文档与代码漂移实证**：`docs/CROSS_VENUE.md` 仍将 BULK 标为 "Read-only integration"，而 `src/runtime/venue_port_live_bulk.rs` 已实现含 `BulkTrading` 签名的实时 `VenuePort` 适配器，且 `classify_bulk_order_receipt` 对互相矛盾的回执 fail-closed 返回 `UncertainTimeout`。文档不可替代源码核验。

## 4. OS 级单次封存评估网关与 8 工具只读审计 MCP

- **封存评估网关（`scripts/aleph_sealed_eval_gateway.py`，纯 Python stdlib，兼容 `python3 -I/-S`，1,839 行）**：校验 clean Git working tree、白名单评估器 `cross_venue`（子命令 `basis-portfolio-replay`）与 `track01_track02_shadow`，以及 manifest/config/tape/可选 evaluator 的 SHA-256；用 `fcntl.flock(LOCK_EX)` 对 `sealed_eval_ledger.jsonl` 加排他锁并先写预留记录（`_reserve_attempt`）防止重复盲测；剥离 `raw_fills/ticks/frames/quotes/rows/orderbook_snapshots` 返回字段（长 list > 32 脱敏）；支持单窗连续评估与多窗诊断清单，后者各自重置状态，不等同于连续 10 小时。
- **只读审计 MCP（`scripts/aleph_quant_mcp.py`，纯 Python stdlib，666 行，零下单接口）**：恰好注册 8 个量化审计工具——`audit_series_stats`、`audit_multiple_testing`（含 `N_eff`/`M_cum` DSR 及时间戳感知 purged/embargoed CSCV PBO）、`audit_corr_and_shrinkage`（PSD/条件数/Ledoit-Wolf）、`audit_portfolio_risk_budget`（逆波权重/Euler RC/ES/限幅凯利/5D 永续压力）、`audit_cointegration_screen`（EG + MacKinnon 2010 + 离散半衰期）、`calc_turnover_and_fee_economics`（`$/M` 磨损）、`calc_funding_rate_convert`（按 `interval_ms` 折算）、`calc_sqrt_impact_capacity`。

| 对比维度 | `aleph_quant_mcp.py` | `quant-trading-math`（150 工具） | `alpaca-mcp-server` |
| :--- | :--- | :--- | :--- |
| 工具面 | 恰好 8 个只读审计工具 | 150 个函数扁平注册，上下文膨胀 | 多组 OpenAPI 操作，读行情与下单混装 |
| 边界 | 纯 stdlib，零下单接口 | 教学/速验，不直接作生产审计 | 官方券商代理，不是前置风控网关 |

## 5. 失效方式与适用边界

1. **无实盘盈利背书**：仓库活跃但年轻（77★），源码审计只能证明工程原语存在，不能推出策略正收益或生产稳定性。
2. **统一 OMS 尚未覆盖全仓**：至少 `lighter_inventory_mm.rs` 仍走独立 `OrderTracker`，逃生舱与淘汰即放行逻辑需按调用方逐一审计。
3. **共享内存与撮合假设**：跨进程 ABI 依赖固定 64/128 字节布局与对齐；研究回放仍受 L2 队列位置假设限制，不能把撮合仿真当作真实排队。
4. **激励非现金收益**：平台积分或返佣激励应按其规则单独估值，不应直接计入策略预期现金收益。
5. **部署环境未经外部审计**：生产路径 `/var/lib/aleph-vault` 及其网关封存账本未由外部独立审计，不能因脚本存在即认定环境安全。

---

## 关联卡片

- [GitHub 量化交易高含金量开源生态全景与选型指南](open-source-quant-projects-landscape.md)
- [实盘 OMS 对账与恢复：未知回执分类、启动与周期对账、保护单绑定与硬重启损失矩阵](live-oms-reconciliation-and-recovery.md)
- [确定性事件回放与影子镜像：五类非确定性根因、四支柱状态机与意图差分](deterministic-event-replay-and-shadow-mirroring.md)
- [零到一交易系统装配蓝图：Reuse / Buy / Own 三分红线、四赛道最小栈与渐进交付门禁](zero-to-one-trading-system-blueprint.md)
- [中高频交易工程基础：零拷贝、无锁队列、时钟同步、WebSocket 断线重连与幂等状态机](low-latency-cpp-rust-quant-basics.md)
- [定点算术与确定性舍入：float64 失效、加宽溢出证明与 RoundingVariance 记账](fixed-point-arithmetic-and-deterministic-rounding.md)
