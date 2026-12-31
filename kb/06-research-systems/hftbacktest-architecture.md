---
id: sys-hftbacktest-architecture
title: "HftBacktest 架构评析：逐笔 L2/L3 数据流、队列与延迟仿真及 Rust 加速"
domain: 06-research-systems
subdomain: frameworks
kind: architecture
markets: [crypto-spot, crypto-perp, equities, futures]
tags: [hftbacktest, lob, queue-position, latency-simulation, market-making, rust]
evidence: practitioner
sources:
  - "nkaz001/hftbacktest Issue #345 (2026-11-27, open): L3: an add order that crosses the book removes the opposite side for good (CME MBO from Databento, 2.4.4), https://github.com/nkaz001/hftbacktest/issues/345（2026-12-22 读 issue 核验）"
  - "nkaz001/hftbacktest Issue #333 (2026-09-28, open): ROIVectorMarketDepth.best_bid_qty / best_ask_qty return the price, not the quantity, https://github.com/nkaz001/hftbacktest/issues/333（2026-12-22 读 issue 核验）"
  - "nkaz001/hftbacktest (MIT)"
  - "0voice/Awesome-QuantDev-Learn"
  - "FMZ Digest 5719, 基于逐笔成交的高频回测系统兼论K线回测的缺陷 (2020-06-04), 小草, https://www.fmz.com/digest-topic/5719（作者单品种工程样本，未经独立审计）"
updated: 2026-12-22
summary: "HftBacktest 专为高频做市与挂单策略设计，通过精确建模双向网络延迟与多种盘口队列位置模型，揭穿传统 K 线回测中“挂单必成交”的幻觉。"
---

# HftBacktest 架构评析：逐笔 L2/L3 数据流、队列与延迟仿真及 Rust 加速

> **核心判断**：在高频做市与被动挂单策略中，决定盈亏的往往不是方向预测，而是“**我的限价单排在买一队列的第几位**”以及“**行情到达我再到交易所确认撤单之间的延迟窗口内，是否已经被毒流击穿**”；HftBacktest 是极少数把**双向网络延迟**与**队列位置演化**作为一等公民的高性能开源引擎。

---

## 1. 为什么传统回测对做市策略完全失效？

1. **假定零延迟（Zero Latency）**：传统回测看到买一价下跌就立即撤单，而实盘中“交易所发出行情 → 策略收到 → 策略发出撤单 → 交易所收到撤单”往往需要数毫秒到数十毫秒，这期间你的挂单早已被知情交易者（Toxic Flow）吃掉。
2. **假定无限队列优先权**：只要市场成交价触及挂单价就默认成交，忽略了买一/卖一队列前方可能排着数百万美元的挂单，导致回测虚增大量无逆向选择的“白嫖成交”。

---

## 2. HftBacktest 的核心仿真机制

```text
历史数据流 (L2 Depth + Trades，含 exch_ts 与 local_ts)
   |
   +--> 1. 行情延迟注入: 策略只能在 local_ts 看到交易所 exch_ts 的快照/逐笔
   |
   +--> 2. 订单往返延迟: 策略在 t 发单/撤单，交易所直到 t + order_entry_latency 才处理
   |       (支持常量延迟、历史采集的经验分布插值延迟 IntpOrderLatency)
   |
   +--> 3. 订单簿与队列位置模型 (QueueModel):
           - RiskAdverseQueueModel: 同价位新增挂单排我后面，撤单优先从我前面或后面扣（最保守）
           - ProbQueueModel (Log / Power): 按概率分布估算前方挂单与撤单的扣减比例
           - L3MarketByOrder (MBO): 若具备逐笔委托数据，精确追踪单个 Order ID 队列位置
```

### 核心工程特性
- **双时间戳机制（`exch_ts` vs `local_ts`）**：强制区分交易所撮合时间与本地接收时间，真实还原网络抖动（Latency Spike）对策略的杀伤力。
- **Rust 核心 + Numba/Python 双接口**：底层采用 Rust（`hftbacktest` crate）构建高速事件循环与环形缓冲区，支持直接编译为实盘交易节点（Live Bot Connector），实现做市策略的研究—实盘一体化。
- **内置标准做市基准**：社区广泛使用其复现 Avellaneda-Stoikov、GLFT（Guéant-Lehalle-Tapia）等最优做市报价模型。

---

## 3. 工程取舍与适用场景

- **强适用场景**：加密永续/现货高频做市（Maker Rebate 策略）、盘口失衡（OBI）微结构抢单、延迟敏感型套利、检验挂单撤单率与逆向选择成本。
- **不适用场景**：中低频日线/小时线 CTA 或多因子选股（数据体量与 L2/L3 清洗成本过高，属于杀鸡用牛刀）。
- **数据门槛极高**：必须拥有未降采样的逐笔成交（Trades）+ 逐笔增量深度（Order Book Diff + Snapshot），通常需对接 Tardis.dev、Databento 或自建本地长期录盘服务。

---

## 4. 逐笔成交订单流回测（Tick-Orderflow Replay）与 K 线回测缺陷（FMZ 5719）

HftBacktest 之外，FMZ 5719（小草，2020-06-04）给出了一条更轻量的逐笔成交订单流回放路径，并系统列出 K 线回测的三类结构性缺陷，可作为理解“为何逐笔队列仿真不可省略”的对照样本。

### K 线回测的三大缺陷

1. **开收盘时间被强行同步**：一根 K 线只含 OHLC、起止时间与区间成交量，最高/最低价没有时间戳，开盘与收盘也不是真实成交时刻。即使不算冷门的品种也可能十几秒无成交；多品种回测默认各标的同一根 K 线收盘价同时可得，会凭空构造出并不存在的跨品种价差。原文例举：10:01 看到 A 收盘 100、B 收盘 112 的 12 元价差，实际 A 可能在 10:00:45 成交、B 在 10:00:58 成交，10:01 时刻两个价格都不存在，且当时 A 盘口可能已是 101.9–102.1。
2. **没有盘口与队列撮合**：K 线不含买一卖一与挂单队列，无法刻画价格优先、时间优先的真实撮合，也无法区分主动吃单与被动挂单的成交条件。
3. **没有自身冲击**：小资金回测时影响不大，但成交占比高时买单会抢占原本属于其他交易者的流动性并改变后续价格；K 线回测无法量化这种反身性，只得出“资金放大一倍、收益线性放大一倍”的幻觉。FMZ 的实盘级 20 档深度+秒级 tick 回放解决了前两点，但同样未建模自身冲击，且数据量巨大（原文称累计 700 多亿条、单次通常只能回测约两天）。

### 逐笔成交订单流回放机制

当数据仅有逐笔成交的成交价、数量与主动方向（主动买/主动卖）时，可按以下方式近似重建盘口与撮合：

- **由主动方向反推买一卖一**：主动卖出成交价视为当时的买一（bid），主动买入成交价视为当时的卖一（ask）；有新成交才更新对应一侧，未更新的一侧保留上一次结果。
- **自身限价单与后续逐笔成交撮合**：挂单记录 `maker`、`priority` 与剩余量等属性；以买单为例，价格介于买一与卖一之间视为 maker 并获得优先撮合，此后价格不高于挂单价的逐笔成交按挂单价与逐笔成交量撮合成交；若价格高于卖一则为 taker，按逐笔成交价撮合。每笔成交先撮合已有挂单，再用最新价驱动策略下单。
- **按历史成交量自然封顶**：每笔撮合量取 `min(自身剩余量, 该笔历史成交量)`，本质上是把历史中真实存在的对手单替换成自己的订单，因此策略容量天然受市场真实成交量约束，不会出现仓位放大后收益等比例放大。代价是忽略了盘口挂单量，且 taker 无法在下一笔到来前立即成交，存在成交时点与价格近似误差。
- **区分 maker/taker 费率**：原文回测网格策略（挂单密度 `0.3%`、休眠 `1000 ms`）时设 maker 手续费 `-0.00002`（返佣）、taker 手续费 `0.0003`；`maker` 标记还会在部分成交后按最新成交价重新判定，避免把大单剩余部分永久当作同一种角色。

原文样本为币安 XTZ 永续最近 **5 天**共 **213,000 条**逐笔成交（作者单品种样本，并非全市场统计）。在该样本震荡行情下，网格持仓名义价值从 100 放大到 1000、10000、100000 时，已实现收益占持仓名义价值的比例分别为 28.4%、27.5%、26.9% 与 22.6%，四组回测总耗时 1.3 秒；收益占比随规模递减，直观体现了成交量封顶带来的容量曲线。该机制仍属于作者单品种、短窗口的工程实证，不能替代带真实队列与延迟参数的 L2/L3 仿真。

---

## 5. 失效方式与局限边界

1. **L2 数据的队列估计固有不确定性**：在仅提供聚合价位深度（L2 MBP）而不提供逐笔委托号（L3 MBO）的交易所（如绝大多数加密货币交易所），任何概率队列模型都只是近似，极端插针瞬间的排队成交误差仍可能达 20%–40%。
2. **未建模自身大单对盘口的反射性冲击**：回测假定你的挂单与撤单不会改变其他高频做市商的报价行为（无博弈反馈）；当自身挂单量占买一深度比例过高时，回测结果会偏乐观。
3. **交易所撮合优先级特例**：部分交易所对做市商 VIP 通道、Iceberg 单或特定类型订单有独立队列/费率规则，标准仿真器默认按标准价格-时间优先（Price-Time Priority）处理。

---

## 6. 2026 H2 实证缺陷：#345 与 #333

- **#345（2026-11-27，open）**：L3 队列模型（`l3_fifo_queue_model`）下，穿价加单撤单后不恢复对侧最优档——对侧订单被移除且永不回来，此后订单簿永久缺少真实档位且无警告；CME MBO（Databento，ES 期货）数据上 17/120 交易日报 `wait_next_feed` 错误 12。issue 引用 #236 的说明：对侧订单应留在簿内仅隐藏直到其 delete 到达，但实测并非如此。
- **#333（2026-09-28，open）**：`ROIVectorMarketDepth.best_bid_qty` / `best_ask_qty` 误调价格函数 `roivecdepth_best_bid` / `roivecdepth_best_ask`，返回最优价而非数量（如 1.0419 而非 23266.0）；`HashMapMarketDepth` 正常。

## 关联卡片

- [NautilusTrader 架构评析：Rust 核心 + Python 绑定与回测实盘同构设计](nautilus-trader-architecture.md)
- [中高频交易工程基础：零拷贝、无锁队列、时钟同步、WebSocket 断线重连与幂等状态机](low-latency-cpp-rust-quant-basics.md)
- [加密开源执行框架对比：Freqtrade 方向性 CTA vs Hummingbot 做市与套利](hummingbot-and-freqtrade-comparison.md)
- [量化时序存储选型：Parquet/DuckDB、ClickHouse、ArcticDB 与 QuestDB 分体量对比](timeseries-storage-parquet-duckdb-clickhouse.md)
- [7×24 行情采集与录制架构：Raw-First 帧、A/B 仲裁、重叠重连与开源采集器源码审计](hft-market-data-capture-recorder-and-open-source-collectors.md)
- [分层行情存储 TCO 与下游利用流水线：从 kdb+tick 蓝图到 Hot/Warm/Cold/Frozen 四层开源栈](tiered-market-data-storage-tco-and-utilization-pipeline.md)
- [深度学习限价订单簿预测（DeepLOB / TLOB）与实盘落地边界](deep-lob-and-transformer-microstructure.md)
- [幽灵成交与执行模型失真：CME MBO 改价吃单事件序如何反转做市回测结论](../03-backtesting-validation/bt-phantom-fills-and-execution-model-bias.md)
