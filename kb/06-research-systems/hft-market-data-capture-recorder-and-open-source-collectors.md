---
id: sys-hft-market-data-capture-recorder-and-open-source-collectors
title: "7×24 行情采集与录制架构：Raw-First 帧、A/B 仲裁、重叠重连与开源采集器源码审计"
domain: 06-research-systems
subdomain: market-data
kind: architecture
markets: [crypto-spot, equities, futures]
tags: [market-data-capture, recorder, raw-first, ring-buffer, backpressure, multicast-arbitration, reconnect, open-source-audit]
evidence: practitioner
sources:
  - "CME Globex MDP 3.0 recovery documentation (A/B arbitration + TCP replay channel) & Cboe Titanium Multicast PITCH spec (Gig-shaped 1 Gbps / WAN-shaped 100 Mbps, Equities WAN-shaped C/D/E 500 Mbps effective 2026-12-14)"
  - "Linux kernel docs: timestamping (SO_TIMESTAMPING / SOF_TIMESTAMPING_SOFTWARE, mutual exclusion with SO_TIMESTAMP & SO_TIMESTAMPNS), https://docs.kernel.org/networking/timestamping.html"
  - "Linux kernel docs: ip-sysctl (net.core.rmem_max, net.core.netdev_max_backlog), networking scaling & net-procs (softnet_stat time_squeeze / dropped), https://docs.kernel.org/networking/ip-sysctl.html & https://docs.kernel.org/networking/scaling.html & https://docs.kernel.org/networking/net-procs.html"
  - "Binance Spot API Docs, sbe-market-data-streams.md (24h connection cap, serverShutdown control frame, 20s PING), https://github.com/binance/binance-spot-api-docs/blob/master/sbe-market-data-streams.md"
  - "nkaz001/hftbacktest (MIT) collector source audit: collector/src/main.rs, collector/src/file.rs, collector/src/binance/mod.rs, collector/src/binance/http.rs"
  - "bmoscon/cryptofeed source audit (AGPL-3.0 + Section 7(b) attribution clause): cryptofeed/connection.py, cryptofeed/backends/backend.py, cryptofeed/backends/redis.py, cryptofeed/feedhandler.py, LICENSE"
  - "tardis-dev/tardis-machine (MPL-2.0) source audit: src/tardismachine.ts, src/http/{replay,replaynormalized}.ts, src/ws/{replay,replaynormalized,streamnormalized,server}.ts"
  - "crypto-crawler/crypto-crawler-rs (Apache-2.0, last commit 2023-03-19) workspace layout audit"
  - "barter-rs/barter-rs (MIT) source audit: barter-integration/src/channel.rs"
  - "databento/dbn (Apache-2.0) source audit: rust/dbn/src/record.rs, rust/dbn/src/v4.rs, rust/dbn/src/v4/framing.rs"
  - "Databento Blog (2023-03-03), Normalized vs. raw data: the pros and cons (lossiness: fixed 10^-9 prices, packet structure, null 0/-1 semantics, ex post cleaning, Tag 60 vs Tag 52, truncated nanosecond timestamps, irreversible symbology, statelessness), https://databento.com/blog/normalized-vs-raw-market-data"
  - "Databento Blog (2023-09-20), Advantages of raw PCAP files (FPGA up to 100 Gbps line rate, SOF ingress timestamps, PTP/GPS, merge and deduplicate up to 50%, CME MDOrderPriority missing from normalized schemas), https://databento.com/blog/pcap-advantages"
updated: 2026-12-19
summary: "录制器的唯一职责是把网卡收到的字节带时间戳原样落盘，解析推迟到离线；开源采集器普遍在背压上是无界的（unbounded channel 或全局单例回调），因此生产环境必须自己加有界环、看门狗与重叠重连状态机。"
---

# 7×24 行情采集与录制架构

> **核心判断**：录制器（Recorder）不是“把行情存进数据库”，而是**把不可重现的事实固化下来**。一旦解析逻辑进入落盘热路径，格式变更、解析 bug 或数据库变慢都会直接变成数据丢失——而丢的是永远无法补回的那一段。因此生产录制的第一原则是 **Raw-First**：先写不可变原始帧，再离线解析；所有背压都必须显式有界，否则“内存慢慢涨”会在某个周末变成 OOM 加上一整天的数据空洞。

| 维度 | 结论 |
| :--- | :--- |
| 落盘顺序 | 原始帧先落盘，解析离线做；解析失败可重跑，帧丢了不可重来 |
| 帧结构 | 定长头 + 原始字节，头里带四类时间戳（墙钟/单调/硬件/序号） |
| 背压 | 所有队列必须有界；无界 channel 只是把丢包换成了 OOM |
| 传输仲裁 | TradFi 用 A/B 组播 + TCP 恢复；加密用冗余 WS + 序号缺口补快照 |
| 连接生命周期 | 交易所会主动断开（24 h 上限、计划内 `serverShutdown`），必须重叠重连 |
| 静默冻结 | 连接活着但没数据是最危险的故障，必须靠“最后消息时间”看门狗兜底 |
| 开源现状 | 主流开源采集器在背压与轮换上都留有缺口，不能直接当生产件 |

---

## 1. Raw-First：帧格式与为什么解析必须离线

### 1.1 记录结构

一条原始记录的结构应当是：

```
Record = <magic, venue_id, channel_id, t_recv_wall, t_recv_mono, t_nic_hw, len, raw_bytes>
```

逐字段的必要性：

| 字段 | 类型 | 为什么必须有 |
| :--- | :--- | :--- |
| `magic` | `u32` | 崩溃后从任意偏移恢复扫描，区分“新文件”与“上次写坏的文件尾巴” |
| `venue_id` / `channel_id` | `u16` | 同一文件可混合多源；`channel_id` 对应 stream/session 而非 symbol，避免代码映射变更后历史错标 |
| `t_recv_wall` | `i64` ns | 与其他系统日志、成交回报对齐的唯一起点 |
| `t_recv_mono` | `i64` ns | 不受 NTP/PTP 跳变影响的间隔测量基准；跨机不可比 |
| `t_nic_hw` | `i64` ns | 网卡硬件时间戳，最接近“线路到达时刻” |
| `len` | `u32` | 定长头 + 变长体的唯一边界来源，绝不靠分隔符 |
| `raw_bytes` | 变长 | **不改写、不重排、不补字段**的交易所原始帧 |

四类时间戳不是冗余：`t_recv_wall` 负责“对齐事实”，`t_recv_mono` 负责“测量间隔”，`t_nic_hw` 负责“剥离软件栈抖动”。只用其一都会在特定故障下失效——墙钟会被校时跳变污染，单调钟跨机不可比，硬件时间戳在虚拟化或驱动不支持时可能整列缺失。

### 1.2 Raw-First vs 内联解析入库

| 维度 | Raw-First（推荐） | 内联解析入库 |
| :--- | :--- | :--- |
| 格式变更 | 解析器可重写后重跑历史 | 历史数据永久冻结在旧 schema，或需停机迁移 |
| 解析 bug | 修好后重放，损失为零 | 已写入的错误只能靠原始数据重建，而原始数据可能没留 |
| 热路径开销 | 只做 `memcpy` + 时间戳 | 反序列化 + 校验 + 写索引 + 事务提交 |
| 下游耦合 | 采集不依赖数据库可用性 | 数据库变慢/主从切换直接造成丢帧 |
| 磁盘占用 | 更大（未列式化） | 更小（压缩+列式） |
| 恢复语义 | 重放幂等 | 半写事务需人工判断 |

结论不是“永远不解析”，而是**解析位置必须后移**：采集进程只负责 `read` → 打时间戳 → 写帧；解析、分层压缩、列式物化全部放到离线流水线（见[分层存储 TCO 与利用流水线](tiered-market-data-storage-tco-and-utilization-pipeline.md)）。这也是为什么成熟的交易所级格式把“固定记录 + 版本号”作为第一设计目标——例如 DBN 用定长 `RecordHeader`（v2/v3 为 16 B、`length` 以 32-bit word 计；v4 为 24 B、`length` 改为头部后的纯字节数）实现 `O(1)` 跳读，解析器永远不该硬编码记录宽度。

### 1.3 文件布局：日切、原子改名与 `fsync`

最小的可靠落盘纪律：

1. **按 UTC 日期切分**，文件名含日期与 `venue/channel`，避免单文件无限增长导致回放时随机读退化。
2. **写完即 `fsync` 再原子改名**（`xxx.tmp` → `xxx.done`）。没有原子改名的采集器在崩溃后会留下半截文件，下游无法区分“文件结束”与“写坏了”。
3. **`fsync` 的频率是可用性与吞吐的显式权衡**：每帧一次会让吞吐降一到两个数量级，按块或按秒批量 `fsync` 是常见折中；这个选择必须写在运行手册里，而不是藏在常量里。
4. **写入端不做压缩以外的任何变换**。压缩是唯一允许的“便宜的”变换，因为解压后可逐字节还原。

---

## 2. 容量方程：日增量、保留天数与环大小

以下三个方程必须在部署前算出数值，而不是上线后观察。

**日均原始字节**（$\bar r$ 为平均消息速率，单位 msg/s；$\bar s$ 为平均记录长度，单位 byte，含定长头）：

$$
D_{\text{raw}} = 86{,}400 \cdot \bar r \cdot \bar s \quad [\text{byte/day}]
$$

**压缩后日增量**（$\rho$ 为压缩比，$\rho \ge 1$）：

$$
D_{\text{disk}} = \frac{D_{\text{raw}}}{\rho}
$$

**可保留天数**（$C_{\text{vol}}$ 为该卷可用容量，byte）：

$$
N_d = \left\lfloor \frac{C_{\text{vol}}}{D_{\text{disk}}} \right\rfloor
$$

**环缓冲区防溢出条件**。设生产速率 $\lambda_{\text{peak}}$（byte/s）、消费（落盘）速率 $\mu_{\text{drain}}$（byte/s）、突发持续时长 $\Delta t_{\text{burst}}$（s）、第 $k$ 级队列容量 $B_k$（byte），则溢出判据是：

$$
(\lambda_{\text{peak}} - \mu_{\text{drain}}) \, \Delta t_{\text{burst}} > B_k
$$

左侧量纲为 $\text{byte/s} \cdot \text{s} = \text{byte}$，与右侧一致。工程取值应留安全系数 $\alpha$：

$$
B_k = \alpha \, (\lambda_{\text{peak}} - \mu_{\text{drain}}) \, \Delta t_{\text{burst}}, \quad \alpha \ge 2
$$

注意三个常被忽略的细节：

- 当 $\lambda_{\text{peak}} \le \mu_{\text{drain}}$ 时不等式左侧为负，环**不增长**——这说明“平均负载下测不出问题”是常态，突发才是唯一真实考验。
- $\Delta t_{\text{burst}}$ 应取“盘卡顿事件”的时长（GC 停顿、`fsync` 排队、RAID 重建），而不是行情消息突发时长；前者往往更长。
- $B_k$ 是**每级队列**的容量。整机内存下界是 $\sum_k n_k B_k$，其中 $n_k$ 为该级队列实例数（每 CPU、每 socket、每 stream 分片各一份）。

**示例演算（纯代数示例，不代表任何交易所实测值）**：假设某条流 $\bar r = 2\times10^{4}$ msg/s、$\bar s = 300$ B、$\rho = 5$，则 $D_{\text{raw}} = 86{,}400 \times 2\times10^{4} \times 300 \approx 5.18\times10^{11}$ byte/day（约 483 GiB/day），$D_{\text{disk}} \approx 97$ GiB/day；若 $C_{\text{vol}} = 4$ TiB，则 $N_d \approx 42$ 天。再设 $\lambda_{\text{peak}} = 300$ MB/s、$\mu_{\text{drain}} = 250$ MB/s、$\Delta t_{\text{burst}} = 10$ s，则单条流即需 $B_k = 2 \times 50 \times 10 = 1{,}000$ MB——若单机并行承载数十条同量级流，纯内存环预算很快升至数十 GB，说明仅靠扩大内存环吸收长盘卡顿很快触顶，必须配合压缩与分层降级（先写环形文件再后台整理）。

> 注：上面的速率与压缩比是纯粹用于验证代数口径的假设值，不来自任何交易所的实测规格。

---

## 3. 传输层仲裁：A/B 组播与冗余 WS 的两种哲学

### 3.1 TradFi：A/B 双路组播 + TCP 恢复

CME Globex MDP 3.0 的恢复模型是业界范式：**A/B 两路独立组播**同时推送同一逻辑流，接收端逐包比较并抢占（先到者胜、重复者丢弃），配合一条**独立的 TCP 恢复通道**用于补缺口。

这个设计的两条工程推论：

1. **仲裁器必须有确定的“同序号选路”规则**。A/B 两路的延迟差在正常情况下是微秒级，但在某一路丢包时会出现“B 路先到 3 个包再 A 路补上”的乱序段。规则应当是：按序号推进，序号小于已提交进度的包直接丢弃，序号等于期望值的包取先到者。
2. **恢复通道与实时通道是不同的失效域**。组播丢包时 TCP 恢复可能同时拥塞，因此“缺口持续时长”必须作为独立监控指标，而不是混在“消息延迟”里。

Cboe Multicast PITCH 的链路规格给出了另一个维度的约束：**Gig-shaped 需 1 Gbps 链路，WAN-shaped 常规为 100 Mbps（按 Cboe 带宽通告，自 2026-12-14 起美股 WAN-shaped C/D/E 通道升至 500 Mbps）**。也就是说同一条逻辑流存在“本机房版”与“跨城版”，后者是带宽被裁剪的子集——**跨城采集不能假定与本机房采集等价**，这直接决定备份站点能否做全量回放。

### 3.2 加密：没有组播，只有冗余 WS 与序号缺口

加密交易所普遍只提供 WebSocket 单播，没有 A/B 双路，因此冗余只能靠**多条独立连接订阅同一 stream**，再用 payload 内的序号（如 Binance 深度流的 `U`/`u` 区间）做仲裁与缺口检测。

关键差异：TradFi 的缺口可以**从专用恢复通道按序号补**，加密的缺口通常只能**重抓一份全量快照**。这带来一个隐蔽的顺序问题——快照与后续增量可能来自不同时间点，若把快照直接插入同一个写入通道，快照与增量的先后顺序**没有保证**，重叠区间必须由下游去重。开源实现里这一点往往是显式留白而非显式处理：

> `nkaz001/hftbacktest` 的 Binance Spot 采集器在检测到 `U != prev_u + 1` 时打印 `missing depth feed` 警告，并 `tokio::spawn` 去抓一份 `limit=1000` 的 REST 深度快照注入同一个 writer 通道；源码不保证快照与后续 diff 的顺序，重叠去重留给下游，REST 抓取有 `Throttler::new(100)` 限流。

这个设计在功能上是可用的，但它把“一致性责任”推给了消费者，因此任何自研录制器都应当**显式写入快照标记帧**（例如 `record_type = snapshot`），让下游无需猜测边界。

---

## 4. 连接生命周期：重叠轮换与静默冻结

### 4.1 三类断开原因，只有一类是“故障”

| 类型 | 触发 | 正确响应 |
| :--- | :--- | :--- |
| 计划内轮换 | 交易所硬性连接时长上限（Binance Spot 单连接最长 24 小时） | **重叠**建立新连接，新旧并行一小段，确认新连接已进流后再关旧连接 |
| 计划内停机 | 控制帧通知（Binance `serverShutdown`，与二进制 SBE 帧同连接混流） | 按通知时刻对齐，主动停止重连尝试，避免撞在维护窗口上 |
| 非计划断连 | 心跳超时（Binance 服务端每 20 s 发 PING，1 分钟内无 PONG 即断开）、网络故障 | 指数退避重连，但**必须有上限**，并保留“重连期间数据空洞”标记 |

“重叠”是这里唯一不能省的设计：如果先关旧连接再建新连接，两者之间必然产生一段空洞，而这段空洞在加密侧无法靠恢复通道补齐。

### 4.2 状态机

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Connecting: 启动
    Connecting --> Streaming: 认证通过
    Connecting --> Backoff: 认证失败
    Backoff --> Connecting: 退避到期
    Streaming --> OverlapWarmup: 存活接近 24h 上限
    OverlapWarmup --> DualStreaming: 新连接已进流
    OverlapWarmup --> Streaming: 新连接失败，旧连接继续
    DualStreaming --> Streaming: 关闭旧连接，进度合并
    Streaming --> Draining: 收到 serverShutdown
    Draining --> Idle: 到达通知时刻
    Streaming --> Suspended: 看门狗判定静默冻结
    Suspended --> Connecting: 重置序号上下文
    Streaming --> Backoff: 心跳超时断开
```

四条实现纪律：

1. **轮换必须由本地定时器驱动，不能依赖对端断开**。交易所的 24 小时上限意味着“被动等断”会得到一个非确定性的空洞窗口；而开源实现里恰好常见“没有主动轮换定时器、靠交易所关闭后走重连分支”的写法（`hftbacktest` Binance Spot 采集器即如此），这在生产上不可接受。
2. **`Suspended` 与 `Backoff` 必须分开**。静默冻结（连接活着但零消息）不能靠重连解决——重连本身可能成功，但序号上下文已错，需要显式重置并重新对齐快照。
3. **退避分档要能真正生效**。`hftbacktest` 的重连代码把档位写成 `>3 → 1s`、`else if >10 → 5s`、`else if >20 → 10s`，后两档被第一档完全覆盖而不可达，实际退避恒为 1 s；且 `error_count` 仅在连接存活超过 30 s 时清零。这是“看起来有退避、实际没有”的典型——上线前必须用单测锁定分档边界。
4. **`serverShutdown` 需要与二进制帧共用同一条读取路径**。若解析器只处理二进制帧、把文本帧丢弃，就会看不到停机通知。

### 4.3 静默冻结看门狗

判定量只有一个：**距最后一条有效业务消息的时长**。`hftbacktest` 用 `last_ping.elapsed() > 30 s` 判 `Ping timeout`；`cryptofeed` 则维护 `ConnectionStats`，把 `reconnects` 与 `watchdog_trips` 作为可观测计数暴露出来。

生产口径应当再拆一层：

- **心跳级看门狗**：多久没收到任何字节 → 连接疑似死；
- **业务级看门狗**：多久没收到该 channel 的业务消息 → 订阅可能被服务端静默剔除；
- **序号级看门狗**：序号多久没有推进 → 上游在“发重复内容”。

三者阈值不同、处置不同，合并成一个会让真正的故障被心跳噪音掩盖。

---

## 5. 背压隔离：三处会丢数据的地方

### 5.1 为什么用 SPSC 环而不是 `unbounded_channel`

无界 channel 的语义是“永不阻塞生产者”，代价是**内存随消费者落后而无限增长**，最终 OOM 杀掉整个进程——丢的是整个进程内所有流，而不是一条流。开源实现里两种典型：

- `hftbacktest` 采集器：`main.rs` 与 `run_collection` 全程使用 `tokio::sync::mpsc::unbounded_channel()`，**无背压上限**。
- `barter-rs`：`barter-integration/src/channel.rs` 的 `Channel::new()` 内部直接封装 `tokio::sync::mpsc::UnboundedSender`（`mpsc_unbounded()`），默认通道同样无有界上限，慢消费者场景下内存持续增长。

正确形态是**每 socket 一条 SPSC（单生产者单消费者）有界环**，落盘线程作为唯一消费者：

| 属性 | 收益 |
| :--- | :--- |
| 单生产者单消费者 | 无需原子 CAS 循环，可用原子索引 + 内存序实现无锁 |
| 有界 | 溢出是**显式事件**（计数 + 告警 + 标记空洞），不是静默 OOM |
| 每流独立 | 一条流的消费者卡住不拖垮其他流；故障域隔离 |
| 定长槽位 | 避免碎片与 GC；容量在上线前由 §2 的 $B_k$ 方程算定 |

### 5.2 三处丢数据点

1. **环满**：生产者写不进 → 只能丢或阻塞。选择“丢+计数+写入空洞标记”，绝不静默覆盖。
2. **后端队列满**：`cryptofeed` 的 `BackendQueue` 是少见的**有界**实现——默认 `max_depth=10_000`，`overflow` 可选 `block` / `drop_oldest` / `drop_new`（默认 `drop_oldest`），配套 `batch_max=500`、`batch_interval=0.5 s`、`flush_deadline=5.0`，队列满时**仅首次**打印 `queue full ... dropping data` 警告，并通过 `dropped_overflow` / `dropped_failed` / `retries` 三个计数暴露损失。
3. **内核层丢包**：socket 接收缓冲区不足（`UdpRcvbufErrors` / `rmem_max` 上限）、SoftIRQ backlog 溢出等，属于采集进程**看不到**的丢包，只能靠 `ss`/`netstat`/`softnet_stat` 计数发现。这一层详见[采集侧容量与时钟](hft-capture-capacity-network-hardware-and-clock-sync.md)。

`cryptofeed` 的另一处结构性风险值得单独指出：它的写入器与 feed 运行在**同一个 asyncio 事件循环**（TaskGroup，可选 uvloop）。这意味着后端一旦变慢，会同时拖慢行情读取路径——这正是 `BackendQueue` 需要 `overflow` 策略的原因。其 Redis 后端使用 `pipeline(transaction=False)` 批量提交以降低往返次数。

### 5.3 Raw 录制器的全局单例陷阱

`cryptofeed` 提供框架级的 raw 录制能力，但实现方式是**全局单例**：`Connection.raw_data_callback` 是类属性，`FeedHandler` 启动时把它赋成 `self.recorder`、退出时置 `None`；并且 WS 读取路径里是**直接 `await` 调用** `await self.raw_data_callback.on_ws_message(...)`。

由此可得出两条直接的工程风险：

- 多个 `FeedHandler` 实例共存时，类属性会被后启动者覆盖，先启动实例的录制回调被替换而悄然失去录制；
- 录制器实现若自身较重，会**直接拖慢解析路径**，因为它就在读取协程的 `await` 链上。

> 边界：录制器内部是否把文件 I/O offload 到后台线程或 executor 尚未核实，因此本文**不对其落盘是否阻塞事件循环下结论**。

---

## 6. 时间戳：`SO_TIMESTAMPING` 与内核旁路的边界

Linux 的 socket 时间戳有三套选项，其中两套必须避开：

- `SO_TIMESTAMP` 与 `SO_TIMESTAMPNS` **不能与 `SO_TIMESTAMPING` 混用**；需要软件时间戳时应走 `SO_TIMESTAMPING` 的 `SOF_TIMESTAMPING_SOFTWARE` 标志。
- Linux 内核文档明确说明了混用的后果：若将 `SO_TIMESTAMP` 或 `SO_TIMESTAMPNS` 与带 `SOF_TIMESTAMPING_SOFTWARE` 的 `SO_TIMESTAMPING` 同时启用，在缺少真实软件时间戳时，内核会在 `recvmsg()` 中生成**虚假的软件时间戳**并写入 `ts[0]`——程序不报错，但读到的是被污染的时刻。

边界问题：一旦采集路径绕过 socket 层（例如 `AF_XDP` 或 DPDK 等内核旁路），`SO_TIMESTAMPING` 这个 **socket 选项本身不再参与**，时间戳必须由网卡/PHC 硬件或用户态收包路径自行提供（本文未核实具体内核旁路路径的 ring 结构与时间戳源）。可执行的选型纪律只有一条：

> 若你的延迟预算还停留在“毫秒级可接受”，`SO_TIMESTAMPING` + 大页 + CPU 隔离足够；只有当内核栈抖动被量化证明是瓶颈后，才值得支付内核旁路的运维与内存安全代价。

这与[线协议与延迟调优 ROI](wire-protocols-fix-sbe-itch-and-latency-tuning-roi.md)的四级阶梯是同一套排序逻辑：**先量化，再付费**。

---

## 7. Normalized vs Raw：失真清单与 PCAP 的保真边界

归一化不是“免费标准化”，而是可能改写语义的变换。Databento 2023-03 的失真清单可直接当作数据采购与验收检查表：

| 失真类型 | 典型机制 | 对回测/实盘的破坏 |
| :--- | :--- | :--- |
| 价格精度 | 定点整数以 `10^-9` 为单位 vs 浮点仅保留约 6 位小数 | 小价格变动与负价品种出现舍入误差，撮合与盈亏不可复现 |
| 丢包与包内结构丢失 | 归一化流主动丢弃数据；多个事件同包发布却不保留包边界 | 包内任意两事件之间看似出现“可交易机会”的虚假套利，且丢包不可见 |
| null 语义 | 缺失价用 `0` 或 `-1` 表示 | 下游当作真实价格参与计算，负价品种尤其危险 |
| ex post cleaning | 归一化时用未来信息删/改历史（post-session canceled trades，即事后删除盘后被撤销的成交记录；按未来分红/展期调价） | 引入前视偏差，回测收益不可实现 |
| 时间戳丢失 | 原始同时含撮合（Tag 60）与发送（Tag 52）时间戳但只留其一；纳秒被截断到毫秒 | 延迟与排队分析失真，微结构结论不可信 |
| 代码映射不可逆 | 自有 symbology 无法映回源符号（如只保留近月合约而丢弃远月） | 历史合约丢失，无法与交易所原始文件对齐 |
| 无状态 | 只给增量，不提供快照或回放 | 断线或迟到接入后订单簿状态无法恢复 |

此外，缓冲导致陈旧数据、coalescing 降粒度聚合、conflation 批量合并、丢弃/重映射原始序号与主动丢包同属归一化常见隐性损失。与之相对，Databento 自述其 PCAP 采集架构可维持高达 **100 Gbps 线速**（厂商自述口径）：每包在入向 **SOF（Start of Frame）** 打时间戳，全部采集机经 PTP 同步到 GPS 时钟源；交付前可先合并去重，将存储、带宽与传输成本最多降低 **50%**。归一化 schema 还可能直接丢失关键字段——例如 CME 的归一化数据不提供 `MDOrderPriority`，而它对依赖排队优先级的 Lead Market Maker（LMM）策略可能具有较高价值（can be valuable）。

## 8. 开源采集器横向审计

### 8.1 对比表

| 项目 | 许可证 | 定位 | 背压 | 落盘格式 | 生产可用性判断 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `nkaz001/hftbacktest`（collector） | MIT | Binance Spot 采集器，raw-first | 无界（`unbounded_channel`） | 按 UTC 日的 `.gz`，行式 `ts_nanos raw_json` | 研究级；缺 `fsync`/原子改名/主动轮换 |
| `bmoscon/cryptofeed` | AGPL-3.0 + Section 7(b) | 多交易所统一 feed 框架 + 多后端 | 有界（`BackendQueue`，默认 `drop_oldest`） | 交给后端（Redis/QuestDB/Kafka/…） | 功能最全；许可证与全局单例是硬约束 |
| `tardis-dev/tardis-machine` | MPL-2.0 | 本地缓存 + 回放/实时 HTTP/WS 代理 | 不适用（薄服务层） | 由 `tardis-dev` 包管理 | 适合回放与代理，不是录制器 |
| `crypto-crawler/crypto-crawler-rs` | Apache-2.0 | 多交易所 WS 抓取工作区 | 未评估（内部实现未审计） | crate 边界清晰（raw 与 parse 分离） | 维护停滞约 3.7 年，不宜新接入 |
| `barter-rs/barter-rs` | MIT | 交易系统工具集（含数据通道） | 默认无界（`mpsc_unbounded()`） | 由使用方决定 | 组件库，不是采集器 |
| `databento/dbn` | Apache-2.0 | 二进制编码格式参考实现 | 不适用 | DBN 定长记录 + 版本号 | 格式设计范本，可直接借字节布局 |

### 8.2 逐个深挖

**`hftbacktest` collector（MIT）**——最接近“正确的 raw-first 直觉”，但可靠性工程不足：

- `handle()` 只做 `serde_json` 取值加序号检查，然后写入 `(recv_time, symbol, 原始 JSON 字符串)`，**不做结构化解析**——这一条是它最大的优点，也证明 raw-first 在加密侧同样可行。
- 文件层用 `flate2` 的 `GzEncoder(Compression::default)` 按 UTC 日期切分 `{path}_{YYYYMMDD}.gz`，行格式 `{timestamp_nanos} {raw_json}` 加换行；**没有 zstd、没有 `fsync`、没有原子改名**。
- 缺口处理依赖 REST 快照注入（见 §3.2），限流 `Throttler::new(100)`。
- 重连退避分档不可达（见 §4.2），`error_count` 仅在连接存活 >30 s 时清零。
- 二进制帧被显式丢弃（`Message::Binary(_) => {}`），因此**不支持 SBE 流**；代码中也没有 24 小时主动轮换定时器。
- 结论适用范围：**只对 Binance Spot 这条采集路径成立**，同仓库其他交易所的采集实现未审计，不可外推。

**`cryptofeed`（AGPL-3.0 + Section 7(b)）**——能力最完整，但两条红线必须先评估：

1. **许可证**：LICENSE 正文含 Section 7(b) 附加署名条款（要求保留特定归属声明），API 侧识别为 `NOASSERTION`。把它嵌入闭源产品或对外服务前必须做法务评估；“开源可用”不等于“可任意集成”。
2. **全局单例录制器 + 同事件循环写入**（见 §5.3）。若要多实例采集，必须自己串行化或改造。

其余可复用的设计点：连接默认 `ping_interval=20` / `ping_timeout=60` / `max_size=None` / `max_queue=1024`；后端清单覆盖 clickhouse / http / influxdb / kafka / mongo / postgres / quest / redis / socket / zmq；`BackendQueue` 的 `dropped_overflow` / `dropped_failed` / `retries` 计数是所有自研录制器都应该抄的可观测性设计。

**`tardis-machine`（MPL-2.0）**——薄服务层，价值在“接口形状”而非实现：

- 选项只有 `{apiKey, cacheDir, clearCache}`，缓存初始化与清理直接调用 `tardis-dev` 包导出的 `init()` / `clearCache()`；
- 暴露 `/replay`、`/replay-normalized`（HTTP）与 `/ws-replay`、`/ws-replay-normalized`、`/stream-normalized`（WS），`start(port)` 同时监听 HTTP 端口与 WS 端口 `port+1`。
- **不能据本仓推断分块粒度**：磁盘缓存的分块与淘汰策略在 `tardis-dev` 包内，未被读取，因此本文不给 chunk 大小、LRU 行为或压缩格式。

**`crypto-crawler-rs`（Apache-2.0）**——架构上最讲究职责分离，但已停滞：

- 工作区按职责拆 crate：`crypto-crawler` 负责 10+ 交易所 WebSocket 抓取，`crypto-msg-parser` 独立承载解析，`crypto-client` 是交易所 REST，`crypto-markets` 是标的元数据。**raw 与 parse 分属不同 crate 边界**，方向是对的。
- 最后提交为 2023-03-19 的 `cargo upgrade`，约 3.7 年未更新，视为维护停滞；新接入意味着自己承担全部交易所 API 变更。
- 边界：`msg.rs` 内部是否保留原始文本、序号如何校验未审计，本文**不对此下结论**。

**`barter-rs`（MIT）**——不是采集器，是“通道语义”的反面教材：`Channel::new()` 直接封装 `tokio::sync::mpsc::UnboundedSender`，默认无界。原 `barter-rs/barter-data-rs` 仓库已 404，`barter-data` 已并入 `barter-rs/barter-rs` monorepo——**任何仍指向旧仓库路径的教程与配置都已失效**。

**`databento/dbn`（Apache-2.0）**——把它当格式范本而非采集器：定长 `RecordHeader`（v2/v3 16 B、`length` 以 `u8` 计 32-bit word；v4 24 B、`length` 改为 `u16` 计头部后纯字节数）、`MboMsg` 从 56 B 增至 64 B（v4 恰好一个 cache line）、`FIXED_PRICE_SCALE = 1e9` 定点价格、v4 加入可按 `length`/`trailer_length` 跳过的帧记录（`rtype` 在 `0x00F0`–`0x00FF`）。**任何“记录宽度”断言都必须先问版本**（详见[数据层级与 DBN 布局](hft-market-data-hierarchy-sip-direct-feeds-and-source-economics.md)）。

---

## 9. 失效边界与反面证据

1. **无界队列不是“没有背压问题”，而是“把丢包换成了 OOM”**。`hftbacktest` 与 `barter-rs` 都默认无界；一旦消费者落后，进程被杀，损失覆盖**全部**流。
2. **退避写了但不可达**。分档条件被更宽松的前一档吞掉时，代码看起来有指数退避、实际恒为 1 s。必须用单测锁边界，而不是靠 code review。
3. **没有主动轮换定时器**，等于把“24 小时上限”变成非确定性空洞窗口。
4. **全局单例回调使多实例录制静默失效**。类属性被后启动者覆盖，先启动实例的录制回调被替换，主流程继续运行而难以察觉。
5. **同一事件循环里做落盘**会把磁盘抖动反向注入读取路径；`cryptofeed` 用有界 `BackendQueue` 缓解，但缓解不是隔离。
6. **靠分隔符切帧**（如按换行或按 JSON 括号平衡）在交易所加字段、加转义或切分 TCP 流时立刻出错；定长头 + `length` 是唯一稳健解。
7. **混用 `SO_TIMESTAMP`/`SO_TIMESTAMPNS` 与 `SO_TIMESTAMPING`** 会在 `recvmsg()` 中往 `ts[0]` 注入虚假软件时间戳——比没有时间戳更危险，因为下游会把它当真。
8. **把“样本时间戳”当“交易所发送时刻”**：第三方回放数据的时间戳是采集节点侧的，与你的托管位置无关。
9. **许可证红线**：AGPL-3.0 + Section 7(b) 的框架不能按“宽松 MIT”假设集成；MPL-2.0 的文件级 copyleft 也需要逐文件核对。
10. **重连后未重置序号上下文**：静默冻结恢复后若沿用旧序号进度，会把新连接的早期消息全部当作“重复”丢弃。

---

## 关联卡片

- [行情数据过滤链 L0–L3 与 SIP/直连经济学](hft-market-data-hierarchy-sip-direct-feeds-and-source-economics.md)
- [采集侧容量、内核丢包四层模型、NVMe 耐久与时钟同步](hft-capture-capacity-network-hardware-and-clock-sync.md)
- [分层行情存储 TCO 与下游利用流水线](tiered-market-data-storage-tco-and-utilization-pipeline.md)
- [行情摄入与 LOB 同步：序列契约、缺口重同步与交易日历](market-data-ingestion-lob-sync-and-trading-calendars.md)
- [确定性事件回放与影子镜像](deterministic-event-replay-and-shadow-mirroring.md)
- [HftBacktest 架构评析：逐笔 L2/L3 数据流、队列与延迟仿真及 Rust 加速](hftbacktest-architecture.md)
- [FIX / SBE / ITCH 线协议与会话恢复](wire-protocols-fix-sbe-itch-and-latency-tuning-roi.md)
