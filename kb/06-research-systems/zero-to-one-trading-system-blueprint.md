---
id: sys-zero-to-one-trading-system-blueprint
title: "零到一交易系统装配蓝图：Reuse / Buy / Own 三分红线、四赛道最小栈与渐进交付门禁"
domain: 06-research-systems
subdomain: architecture
kind: architecture
markets: [crypto-perp, crypto-spot, equities, futures, multi-asset]
tags: [blueprint, build-vs-buy, glue-layer, oms, tech-stack, architecture, roadmap, reuse, research-stack, five-layer]
evidence: practitioner
sources:
  - "Practitioner synthesis of the KB's own architecture audits: nautechsystems/nautilus_trader、pst-group/pysystemtrade、freqtrade/freqtrade、hummingbot/hummingbot、vnpy/vnpy_ctastrategy、QuantConnect/Lean、microsoft/qlib、nkaz001/hftbacktest（见 sources/README.md）"
  - "Live OMS reconciliation source audit（nautilus_trader、hummingbot Issue #8576、freqtrade、pysystemtrade、vnpy OmsEngine）→ kb/06-research-systems/live-oms-reconciliation-and-recovery.md"
updated: 2026-12-12
summary: "从零搭交易系统而不重造轮子，关键是把范围严格三分：交易所适配器、指标内核、统计检验、队列仿真一律复用；PIT 数据、逐笔历史、低抖动 VPS 值得买；只有目标仓位到订单意图的翻译、幂等查单、对账循环、保护单绑定、硬风控网关与审计台账必须自己写。"
---

# 零到一交易系统装配蓝图：Reuse / Buy / Own 三分红线、四赛道最小栈与渐进交付门禁

> **核心判断**：从零搭一套交易系统，失败的典型方式不是"写得不够多"，而是把工程精力花在了错的地方——自己写交易所连接器、自己写 GARCH、自己写期权定价，却在最该自己写的确定性胶水层上偷懒。正确的范围划分只有三桶：**Reuse（绝不从零重写）**、**Buy（值得花钱省去隐性陷阱）**、**Own（必须自己掌控的确定性胶水层）**。胶水层之所以必须自写，不是因为它难，而是因为它承载的是"你的仓位与交易所真相是否一致"这一无法外包的责任。

| 分桶 | 一句话边界 | 典型误判 |
|---|---|---|
| Reuse | 协议、算子、检验、仿真：正确性可由社区验证 | 以为自己写的 Binance WebSocket 重连比经过数千次生产事故的连接器更稳 |
| Buy | 数据质量与基础设施：隐性陷阱远贵于订阅费 | 用免费拼接数据做多年回测，退市与修订前视把 Alpha 伪造出来 |
| Own | 订单意图、幂等查单、对账循环、保护单、硬风控、审计台账 | 把对账写成日终报表，或把 OMS 塞进策略 `on_bar` 回调 |

---

## 1. Reuse / Buy / Own 三分红线表

| 分桶 | 模块 | 为什么 | 边界与反模式 |
|---|---|---|---|
| **Reuse** | 交易所协议适配器与 SDK：`ccxt`、官方 SDK、NautilusTrader 适配器、vnpy CTP 网关 | 鉴权、限流、精度规整、断线重连是数千次生产事故磨出来的 | 高频毫秒级场景才需要直连原生二进制协议；其余一律复用，见[开源生态全景](open-source-quant-projects-landscape.md) |
| **Reuse** | 指标 C / SIMD 内核：TA-Lib、KunQuant 类算子库 | 指标正确性可独立验证，自写只会在浮点抵消与窗口对齐上犯错 | 默认指标信号几乎无超额收益，复用的是算子不是策略 |
| **Reuse** | 统计与计量检验：`arch`（GARCH / 块自助法）、`alphalens-reloaded`、六层反过拟合审计 | 显著性检验与多重检验惩罚必须用经同行评审的实现 | 工具自身不防多重检验，仍需记录全量试验池 $N_{\text{total}}$ |
| **Reuse** | 组合优化求解器：`Riskfolio-Lib`、`skfolio`、`PyPortfolioOpt` | 协方差求逆与约束求解是数值分析问题 | 弱信号上不要做病态协方差优化，先用规则化权重 |
| **Reuse** | L2 / L3 队列位置仿真器：`hftbacktest` | 概率队列位置与双边延迟模型无法手写复现 | 只做中低频 K 线策略时不需要，但做市必须用，见[HftBacktest 架构卡](hftbacktest-architecture.md) |
| **Buy** | PIT 基本面与退市数据：Polygon / Massive / Databento 一类含退市标的的源 | 幸存者偏差与历史修订前视是免费数据的默认缺陷 | 买数据不等于免审计，仍要过[数据质量 SOP](../08-agent-workflows/data-quality-audit-sop.md) |
| **Buy** | L2 / L3 历史逐笔：Tardis / Databento | 自建长期录盘的时间成本远高于订阅费 | 只在策略频率真的需要逐笔时才买 |
| **Buy** | 可靠低抖动 VPS（靠近交易所机房） | 尾延迟与断网是实盘事故的常见根因 | 单机 VPS + Docker Compose 够用，不要过早上 Kubernetes / Kafka |
| **Own** | 目标仓位 → 订单意图翻译器 | 目标仓位到"发几张单、什么价、什么量"的翻译决定了回测与实盘的语义一致性 | 严禁让策略回调直接拼交易所 API 参数 |
| **Own** | 幂等 `client_order_id` + 未知回执查单循环 | 超时 / 5xx / 429 与确认 NOT_FOUND 必须分类计数，只能用原 ID 查单 | 换 ID 重发等于双倍成交，见[中高频工程基础卡](low-latency-cpp-rust-quant-basics.md) |
| **Own** | 交易所真相对账循环 | 启动门禁 + 周期检查 + 在途订单 ID 的持久化映射 | 框架各有默认值，但"重启后丢什么"由你的持久化决定，见[实盘 OMS 对账与恢复卡](live-oms-reconciliation-and-recovery.md) |
| **Own** | 保护单绑定 | 有仓位 ⇔ 存在有效保护单，是每次对账都要重算的不变量 | 不要默认开仓时挂的止损单一直存在 |
| **Own** | 与策略无关的硬风控网关与 kill switch | 单笔名义上限、日内亏损熔断、停新单 + 撤全市场挂单 | 护栏必须写在订单网关层，不能靠提示词或调用方自觉，见[安全护栏卡](../08-agent-workflows/agent-trading-safety-guardrails.md) |
| **Own** | 只追加审计日志与实验台账（$N_{\text{total}}$） | 每笔订单意图、交易所原始回执、每个参数试验都要可回溯 | 没有 $N_{\text{total}}$ 就没有 DSR / PBO 审计 |

Own 这一桶的共同特征是：它们都是**确定性的、与策略无关的、出错后直接等于资金损失**的逻辑。它们的规模不大，但必须是你能逐行读懂、能单测、能在故障时解释每一条状态迁移的代码。

### 1.1 研究栈 vs 执行栈与五层解耦边界（合并自原架构薄卡）

不要把“能连交易所发单的程序化交易栈（Execution Stack）”当成“能验证 Alpha 的量化研究栈（Research Stack）”。系统必须按五层物理隔离职责：

1. **L1 数据与特征层**：PIT 清洗、动态周期真实资金费（`1h/4h/8h`，绝不写死 8h）、退市/更名主数据对齐、Parquet/DuckDB 落盘，严禁手修或前视；
2. **L2 研究与验证层**：Pandas 研究 + Polars 重型 ETL + 因子 IC/Rank IC 与 6 层反过拟合审计，严禁触碰实盘 API 密钥；
3. **L3 研究自动化层（可选）**：AI Agent 仅做假设生成、日志诊断与独立盲审，只有在 L2 门禁机械化之后才引入，绝不绕过门禁改线上参数；
4. **L4 组合与风险层**：先用规则化权重（等权/反波动率/风险平价），有稳健 Alpha 后再引入凸优化（CVXPY），统一管理账户总敞口与容量；
5. **L5 执行与运营层**：确定性 OMS/EMS、Maker-First 拆单、保护止损、真相对账与单机 VPS + Docker Compose 灰度运营，演进顺序永远是先打通 `L1 + L2 + L5`，再补 `L4`，最后才按需引入 `L3`。

---

## 2. 四赛道最小不重造轮子装配表

| 赛道 | 研究与存储底座 | 回测验真 | 实盘执行框架 | 对账真相源 | 必自写核心 | 切勿自写 |
|---|---|---|---|---|---|---|
| 加密 CEX 中低频（5m / 1h / 1d） | Pandas / Polars + Parquet / DuckDB；逐笔进 ClickHouse 仅在 TB 级 | vectorbt 初筛 → Freqtrade 回测（K 线撮合幻觉须 Dry-Run 影子跑）或 NautilusTrader 事件驱动 | Freqtrade（方向性 CTA）/ Hummingbot（做市 / 套利）；秒级或多所统一仓位时升 NautilusTrader | 交易所订单 / 成交 / 仓位查询 + Freqtrade SQLite WAL / Hummingbot tracker 快照 | 目标仓位→订单意图、幂等 ID 与查单循环、保护单不变量、kill switch | 交易所连接器、WS 增量订单簿维护、指标库 |
| 美股 / 多资产 | Qlib / alphalens / OpenBB / edgartools + Parquet / DuckDB；PIT 复权与退市处理自检 | vectorbt 初筛 + Lean 或 NautilusTrader 事件驱动；双引擎对账 | Lean（券商连接器经 lean-cli 分发）或 NautilusTrader IBKR 适配器 | 券商侧成交与持仓报告为准 | 同上 + PIT 复权与退市处理的自检脚本 | 券商 FIX 协议栈、期权定价库（用 QuantLib）、基本面数据管道 |
| 国内期货 CTA | akshare / 付费数据 + `vnpy_ctastrategy` 回测（统计口径外部重算） | `BacktestingEngine` BAR / TICK + 真实换月日历 | vnpy `CtaEngine` + CTP 网关 | 柜台委托 / 成交 / 持仓查询（网关层）+ 自建持久化（`OmsEngine` 不持久化） | 在途 `vt_orderid` 持久化映射、重连对账、流控队列、夜盘 / 涨跌停日切 | CTP 封装、柜台协议、Tick 解码 |
| HFT / 做市 | Tardis / Databento 逐笔 + ClickHouse / QuestDB | `hftbacktest`（队列位置 + 双边延迟仿真） | Rust（`hftbacktest` live、`barter-rs` 参考）或 NautilusTrader Rust 核心 | 交易所订单 / 成交流 + 自建 Rust OMS | 全部 OMS、对账与风控——这个频率没有框架替你兜底 | 逐笔回放格式、队列位置模型（复用 `hftbacktest`） |

读表的方法是先定赛道，再只看"必自写核心"一列：四赛道里不变的是订单意图翻译、幂等查单、对账循环、保护单与风控网关五件事；变化的是它们要对接的真相源与持久化级别。

---

## 3. 资金规模 × 频率默认栈与升级决策树

本节的资金分档与触发条件是 **`heuristic` 从业者默认值**，只引用本库已有口径，不是实证结论。

| 阶段 | 资金与频率画像 | 默认栈 | 升级触发条件 |
|---|---|---|---|
| 起步 | 自有资金、1h / 日频、单所或单券商 | Pandas + Parquet / DuckDB；vectorbt 初筛；单所官方 SDK 或 CCXT；Freqtrade / vnpy 开箱即用；单机 VPS + Docker Compose | 模拟盘毕业门槛达成（见第 4 节 Phase 3）之前不换任何框架 |
| 成型 | 多策略、多所 / 多品种、5m 级 | 加入事件驱动回测（NautilusTrader / Lean）；多所统一引入 CCXT 之外的官方 SDK；规则化组合权重 | 见下方"迁到 NautilusTrader"的四条 |
| 专职 | 一人基金形态、容量 \$50 万–\$500 万的缝隙市场 | 研究栈与执行栈彻底解耦；自写胶水层全部落地；只追加审计与月度尸检制度化 | 年固定成本约 \$1k–\$10k 的自营阶段不必募资；对外募资的合规固定成本见[一人对冲基金卡](one-person-hedge-fund-economics-and-architecture.md) |
| 微结构 | 秒级 / 逐笔、做市 | Tardis / Databento + `hftbacktest` + Rust 执行 | 见下方"何时必须 Rust" |

**何时从 CCXT 脚本 / Freqtrade 迁到 NautilusTrader**（满足其一即应评估）：

1. 回测与实盘必须是同一份代码——Freqtrade 的 K 线撮合对限价 / 止盈挂单偏乐观，Dry-Run 影子跑已解释不了回测与实盘的差额；
2. 需要多账户、多交易所的统一仓位与保证金视图，而不是"每个 bot 各管一个交易对"；
3. 需要可配置的在途订单恢复策略（`submission_recovery_policy`、inflight 阈值与重试次数）与条件单语义；
4. 策略频率进入秒级，K 线驱动的回调模型已经成为瓶颈。

**何时必须 Rust**：当 Alpha 来自队列位置或延迟竞争（只有 L3 逐笔委托流才能精确还原排队顺序）；当 Python `asyncio` 事件循环的撤单速度已慢于毒流（单实例做市数十个交易对或高频撤改单时）；当你需要回测与实盘共用同一份 Rust 内核。只做中低频 CTA 时，Rust 是负收益投资。

**何时不该迁移**：回测夏普尚未在模拟盘兑现时，换框架只会把未验证的假设搬到更贵的地方。

---

## 4. 四阶段渐进交付路线与准出硬门禁

每个阶段都有事前写死的准出条件，任一条不满足就不得进入下一阶段。

| 阶段 | 交付物 | 准出硬门禁 |
|---|---|---|
| Phase 1 数据卫生与时点基线 | PIT 清洗、复权、退市处理、缺失值规则全部落盘为可重跑脚本 | [8 项质量审计](../08-agent-workflows/data-quality-audit-sop.md)全过；任意一天的数据快照可按时间点重建 |
| Phase 2 诚实回测、双引擎对账与反过拟合 | 向量化粗筛 + 事件驱动全真验证；全量试验台账 | 向量化与事件驱动逐笔对账差额在阈值内，见[双引擎对账卡](../03-backtesting-validation/event-driven-vs-vectorized.md)；[6 层反过拟合审计](../03-backtesting-validation/overfitting-six-layer-audit.md)通过；$N_{\text{total}}$ 记录完整 |
| Phase 3 带硬护栏的模拟盘与实盘对账演练 | 7 条护栏、幂等查单循环、对账循环、保护单绑定 | [安全护栏](../08-agent-workflows/agent-trading-safety-guardrails.md)全部落地；通过[7 步研究流水线](../08-agent-workflows/quant-research-pipeline.md)的模拟盘工程准出参考门禁（运维零异常、实测滑点对齐、尾部熔断隔离，不把短模拟盘误当统计显著性证明）；并完成一次“在途订单期间硬重启 + 启动对账”演练与一次“查单 5xx 注入”演练，验收标准见[实盘 OMS 对账与恢复卡](live-oms-reconciliation-and-recovery.md) |
| Phase 4 最小子账户实盘、亏损归因与灰度变更 | 子账户隔离、只追加审计、月度尸检、变更事务 | 按[7 步研究流水线](../08-agent-workflows/quant-research-pipeline.md)闭环；每月用[亏损病因体检](../03-backtesting-validation/trade-loss-forensics.md)区分执行问题与信号问题；任何代码或参数变更走[变更控制规范](../08-agent-workflows/production-strategy-change-control.md)的影子 → 撤单快照 → 灰度 → 全量四阶段 |

Phase 3 的两条演练是整条路线里最常被跳过、又最接近真实事故的环节：对账循环只有在"进程被 `kill -9` 时恰好有在途订单"和"交易所查单接口连续返回 5xx"两种情况下才会暴露缺陷。

---

## 5. 失效方式与架构反模式

1. **GPL-3.0 传染**：Freqtrade 与 PySystemTrade 均为 GPL-3.0，内部自用部署不受限制，但基于它们做闭源 SaaS 或分发二进制会触发传染条款；Hummingbot（Apache-2.0）、vnpy（MIT）、Lean（Apache-2.0）对闭源更友好；vectorbt 是 Apache-2.0 加 Commons Clause（禁止转售 / 托管服务），选型时须按商业模式核对，见[开源生态全景](open-source-quant-projects-landscape.md)。
2. **上游连接器 bug 需要 fork 与热修能力**：Hummingbot Issue #8576（Hyperliquid 永续连接器，已读码确认）把 HTTP 5xx / 429 当作订单不存在计数，活单被判丢失后被网格重复下单。选框架之前先确认三件事：能 fork、能打补丁、升级路径可复现；否则一次上游故障就是一次仓位事故。
3. **把 OMS / 对账塞进策略 `on_bar` 回调**：策略回调只应产生订单意图，对账与风控必须独立于策略回调运转——但各开源框架的原生对账完整度差异极大（如 `vnpy` `OmsEngine` 并无内建周期真相对账，必须外建持久化与对账守护进程；各框架源码审计实情以[实盘 OMS 对账与恢复卡](live-oms-reconciliation-and-recovery.md)为唯一权威口径）。一旦对账依赖策略回调触发，策略停了护栏就没了。
4. **过早微服务、Kafka、K8s**：单机 VPS + Docker Compose 是个人与小团队的默认答案，运维复杂度本身就是一种失效方式。
5. **把重型全能框架当实盘执行引擎**：Qlib 是研究平台而不是 OMS / EMS；Lean 的实盘连接器与数据不在主仓库、自托管偏重，单人纯加密团队往往过重，见[Qlib 方法论卡](qlib-methodology-and-crypto-migration.md)与[LEAN 架构卡](lean-engine-architecture.md)。
6. **只持久化仓位、不持久化在途订单 ID**：vnpy `OmsEngine` 纯内存、`cta_strategy_data.json` 只存声明变量，硬重启后 `cancel_all` 撤不到旧单；自写胶水层若复制这个模型，崩溃后必然留下无人跟踪的活单。
7. **Reuse / Buy / Own 边界划错**：自己写交易所连接器是最常见的时间黑洞；买了 L2 历史数据却仍用 K 线回测做市，是把 Buy 的投入浪费在 Reuse 缺位上。

---

## 关联卡片

- [实盘 OMS 对账与恢复：未知回执分类、启动与周期对账、保护单绑定与硬重启损失矩阵](live-oms-reconciliation-and-recovery.md)
- [内联前置风控网关：15c3-5 监管蓝本、五道确定性硬校验与四级 Kill Switch](pre-trade-risk-gateway-15c3-5-and-kill-switches.md)
- [多策略虚拟子账户、内部净额化与归因：双账本不变量、反逆向选择转移定价与目标-增量聚合](multi-strategy-virtual-subaccounts-attribution-and-internal-netting.md)
- [交易所限频治理：闭环校准限流器、P0 撤单保留预算与四级优雅降级](exchange-rate-limit-governance-token-buckets-and-priority-queuing.md)
- [多交易所统一抽象层的语义泄露与能力矩阵架构](multi-venue-adapter-semantic-leaks-and-capability-matrix.md)
- [GitHub 量化交易高含金量开源生态全景与选型指南](open-source-quant-projects-landscape.md)
- [AI Agent 加密量化技术栈与确定性边界](ai-agent-quant-boundaries.md)
- [一人对冲基金（Solo Hedge Fund）：商业经济学、能力边界与多策略对冲架构](one-person-hedge-fund-economics-and-architecture.md)
- [平台无关的量化策略 7 步研究流水线](../08-agent-workflows/quant-research-pipeline.md)
- [AI 交易系统的平台无关安全护栏原则](../08-agent-workflows/agent-trading-safety-guardrails.md)
- [量化数据源、交易所 API 与数据卫生核查清单](data-sources-and-brokers.md)
- [实时行情接入、L2 订单簿重建、交易日历与特征同源工程](market-data-ingestion-lob-sync-and-trading-calendars.md)
- [策略四阶段孵化、序贯衰减检验（SPRT/CUSUM）与人工干预双账本](strategy-incubation-sequential-decay-and-override-accounting.md)
- [实盘可观测性、防疲劳告警与交易所死人开关（Dead-Man's Switch）工程](trading-observability-alerting-and-dead-mans-switch.md)
- [交易基础设施安全（OpSec）：API 权限边界、机密隔离与供应链防盗](trading-infrastructure-opsec-secrets-and-supply-chain.md)
- [确定性事件回放与影子镜像：五类非确定性根因、四支柱状态机与意图差分](deterministic-event-replay-and-shadow-mirroring.md)
- [Mock 交易所混沌测试与不变量断言：十二类故障注入矩阵、DST 架构与安全/活性对偶](mock-venue-chaos-testing-and-invariant-assertions.md)
- [FIX / SBE / ITCH 线协议与会话恢复：141=Y 陷阱、二进制编码对比与四级延迟调优 ROI](wire-protocols-fix-sbe-itch-and-latency-tuning-roi.md)
- [Jane Street 交易系统工程与增量计算 DAG：类型驱动边界、Incremental 稳定化、GC 尾延迟与反归纳市场观](jane-street-trading-systems-engineering-and-incremental-dag.md)
- [轻量级回测-实盘同构架构、多周期 K 线闭合竞态与券商 API 实盘陷阱](backtest-live-isomorphism-and-clock-alignment.md)
- [量化代码自动化验证矩阵：前缀截断防前视单测、性质/差分测试与纸盘-实盘统计等价验收](../03-backtesting-validation/automated-leakage-property-and-paper-live-testing.md)
- [夹缝市场理论：机构容量约束、资金规模递减效应与一人量化的 10k–500k 美元结构性甜蜜区](capacity-constrained-niche-markets-and-small-capital-edge.md)
- [国内外量化研究与策略平台情报图谱](global-and-china-quant-research-portals-landscape.md)
