---
id: sys-hft-capture-capacity-network-hardware-and-clock-sync
title: "采集侧容量、内核丢包四层模型、NVMe 耐久与 PTP 时钟同步：从峰值带宽到微秒时间基准"
domain: 06-research-systems
subdomain: infrastructure
kind: architecture
markets: [equities, options, futures, crypto-spot]
tags: [capture-capacity, packet-drop, rx-ring, nvme-endurance, dwpd, aws-limits, ptp, clock-sync, phc]
evidence: practitioner
sources:
  - "Cboe Titanium Multicast PITCH specification (Gig-shaped 1 Gbps vs WAN-shaped 100 Mbps, Equities WAN-shaped C/D/E 500 Mbps effective 2026-12-14) & CME Globex MDP 3.0 recovery documentation (A/B arbitration + TCP recovery)"
  - "Databento OPRA engineering blog (2024-03-25: OPRA top-of-book ~37.3 Gbps estimated bandwidth requirement, ~7 TB/day compressed PCAP, 53 Gbps with CTA SIP) & Beyond 40 Gbps talk (2025-09-05: peak bursts >50 Gbps, ~8 TB/day zstd), https://databento.com/blog/real-time-tick-data"
  - "Databento Blog (2025-09-05), Beyond 40 Gbps: Processing OPRA in real-time (transcript: >200B regional quotes/NBBO updates/day, 96 channels, 8 shards × 12 channels, 4 GB NIC host buffer per shard, OPRA top-of-book PCAP ~80x Nasdaq MBO, 1–10 ms bursts >50 Gbps, Napatech NT200A02 100G, user-space SDK, NVMe first, drop ~80% non-NBBO, 1.6M instruments, critical-path stalls of a few ms, C++ feed handler + Rust gateway via shared memory, 8 TB/day zstd), https://databento.com/blog/beyond-40-gbps-processing-opra-in-real-time"
  - "Linux kernel docs: ip-sysctl (net.core.rmem_max as SO_RCVBUF upper bound, net.core.netdev_max_backlog per-CPU RPS input queue), networking scaling & net-procs (softnet_stat time_squeeze / dropped), timestamping, https://docs.kernel.org/networking/ip-sysctl.html & https://docs.kernel.org/networking/scaling.html & https://docs.kernel.org/networking/net-procs.html"
  - "Linux ethtool(8) / net-tools documentation (rx_missed_errors via -S, ring sizing via -G, UdpRcvbufErrors in /proc/net/snmp)"
  - "AWS docs: burstable performance instances (t3/t4g CPU credits), cluster placement groups (ENA inter-instance single-flow up to 10 Gbps; internet/Direct Connect single-flow capped at 5 Gbps), EBS volume types (gp3 baseline 3,000 IOPS / 125 MiB/s, max 80,000 IOPS / 2,000 MiB/s; io2 all Block Express since 2025-04-30, max 256,000 IOPS / 4,000 MiB/s, 0.256 MiB/s per IOPS), instance store, EC2 Time Sync (Nitro PHC)"
  - "linuxptp ptp4l(8) and phc2sys(8) man pages, plus config.c source audit: first_step_threshold default 0.00002 s, step_threshold default 0.0"
updated: 2026-12-19
summary: "采集容量必须按突发链路需求定网卡与内核队列、按日均字节定存储：OPRA 官方估算带宽需求 37.3 Gbps（实测微突发超 50 Gbps），而日均压缩 PCAP 仅约 7–8 TB，两者相差近两个数量级；丢包是四层独立的静默事件，时间基准则是微结构结论可信度的真正上限。"
---

# 采集侧容量、内核丢包四层模型、NVMe 耐久与 PTP 时钟同步

> **核心判断**：采集侧的三个瓶颈必须按不同口径分别定容——**网卡与内核队列按微秒级峰值**，**存储容量按日均字节**，**存储耐久按累计写入量**。把三者混成一个“带宽”指标会导致两种典型事故：按日均带宽选网卡，会在开盘瞬间静默丢包；按峰值选存储，会买下数十倍于需要的容量。而比容量更隐蔽的是时间基准：当延迟结论精确到微秒时，**时钟偏差会冒充网络延迟**，且不会留下任何错误日志。

| 维度 | 结论 |
| :--- | :--- |
| 链路需求 vs 日均 | OPRA 估算带宽需求 37.3 Gbps（实测微突发超 50 Gbps），日均约 7–8 TB 压缩 PCAP，相差近两个数量级 |
| 丢包定位 | 四层独立计数器：网卡环 → SoftIRQ → backlog → socket 缓冲区，逐层排除 |
| NVMe 耐久 | 追加写场景下耐久几乎从不是约束，容量保留天数才是 |
| 云上陷阱 | 突发型实例（`t3`/`t4g`）受 CPU credit 限制，不可承载持续采集 |
| 时钟 | Chrony NTP 毫秒级；AWS Time Sync 走 Nitro PHC 微秒级；`linuxptp` 才拿到硬件时间戳 |
| 适合 | 自建/自托管全量采集节点的定容、选型与故障定位 |
| 不适合 | 只订阅 `L0`/`L1` 的轻量采集——本节多数结论的边际收益为零 |

---

## 1. 两个口径：峰值定链路，日均定存储

### 1.1 已核实的 TradFi 量级

| 数据源 | 已核实规格 | 对应的部署决策 |
| :--- | :--- | :--- |
| Cboe Multicast PITCH | Gig-shaped 需 **1 Gbps** 链路；WAN-shaped 常规 **100 Mbps**（自 2026-12-14 起美股 WAN-shaped C/D/E 通道升至 **500 Mbps**） | 跨城/备份站点只能拿裁剪版；不能假定与机房内等价 |
| OPRA 全量美股期权（L1 顶档 SIP） | 官方估算带宽需求 **37.3 Gbps**、日均约 **7 TB** 压缩 PCAP（Databento 2024-03 口径）；2025-09 实测微突发超 **50 Gbps**、单日 zstd 压缩约 **8 TB** | 需 **100G 单口或分流多口**（按 40G 配置会被 >50 Gbps 突发击穿）；日均字节决定盘容 |
| OPRA + CTA SIP 合计 | 官方估算带宽需求合计约 **53 Gbps**（Databento 2024-03 口径） | 同时订阅两个 SIP 时链路预算必须叠加 |

这里有一个必须点明的口径差异：**37.3 Gbps 与 7 TB/日 不能相乘互推**。前者是官方给出的线路配置需求估算（并非平均吞吐，也低于实测 >50 Gbps 微突发），后者是日均压缩落盘体积。把 7 TB/日换算为 24 小时均摊速率，就能看出差距：

$$
\text{日均等效速率} = \frac{7\times10^{12}\ \text{B}}{86{,}400\ \text{s}} \approx 81\ \text{MB/s} \approx 648\ \text{Mbps}
$$

全天均摊的压缩落盘速率仅约 648 Mbps，仅为 37.3 Gbps 配置需求的约 **1/58**（相对实测 >50 Gbps 微突发更差近两个数量级）。这个数量级差本身就是设计依据：**用日均字节反推网卡会严重欠配**；反过来用链路配置上限 × 86,400 去估盘容，则会高估数十倍（且还漏了压缩比与休市时段）。

### 1.2 加密侧：只有代数，没有可引用的交易所峰值

加密市场没有公开的、可核对的“官方峰值 msg/s 与单连接带宽”规格，因此本卡**不给出任何交易所的实测峰值**。可用的只有代数定容：

$$
\text{节点峰值带宽} = \sum_{j \in \text{streams}} \bar r_j \cdot \bar s_j \cdot \beta \quad [\text{byte/s}]
$$

其中 $\bar r_j$ 为第 $j$ 条流的平均消息率（msg/s），$\bar s_j$ 为其平均帧长（byte），$\beta \ge 1$ 为峰值/均值比（burst factor）。$\beta$ 的取值必须来自**自己节点的实测分位数**，不能借用别家数字。

### 1.3 OPRA 实测采集架构：从 96 通道分片到关键路径隔离

Databento 2025-09-05 的工程分享（厂商自述口径）同时描述了**无损采集/录盘路径**与**实时分发路径（Serving gapless live data）**，两者不可混为一谈：前者以 96 通道 8×12 分片、Napatech NT200A02、先落 NVMe 保全原始数据、不丢弃约 80% 数据；后者针对仅订阅 NBBO 的互联网客户，在分发侧丢弃约 80% 非 NBBO 区域报价，关键路径只保留收包、归一化、发布。

| 环节 | 实测/设计口径 | 对应的定容含义 |
| :--- | :--- | :--- |
| 入站拓扑 | OPRA 为 **96 条独立通道**，分为 **8 个 shard × 12 通道**，每 shard 在网卡中分配 **4 GB 主机缓冲**（合计 32 GB 为推导值；网卡缓冲并非全量独占） | 通道并行、按包速率定期重平衡 shard，避免某 shard 突发叠加；缓冲要按分片而非整卡总量算 |
| 数据规模 | 每日 **>200B（2,000 亿）条**区域报价/NBBO 更新；OPRA 顶档日 PCAP 约为 Nasdaq MBO 日 PCAP 的 **80 倍**；约 **1.6M** 个期权合约 | 合约数与 BBO 更新量共同决定带宽与存储，而非成交笔数 |
| 微突发 | **1–10 ms** 内峰值可 **>50 Gbps** | 需 100G 级网卡；40G/10G 配置会被击穿 |
| 网卡与旁路 | Napatech **NT200A02 100G**（FPGA，大缓冲可灵活分配）、厂商用户态 SDK（避免内核往返，定制 `tcpdump` 直接读卡缓冲） | 用户态取包 + 大缓冲是吸收微突发的前提 |
| 落盘路径（无损采集/录盘路径） | 先写 **NVMe**，再转存机械盘集群；单日 zstd 压缩约 **8 TB** | NVMe 作峰值写入缓冲，容量由日均字节决定 |
| 实时分发裁剪（Serving gapless live data，仅限 NBBO 订阅客户） | 在分发侧丢弃约 **80%** 非 NBBO 区域报价 | 这是实时分发路径的有损裁剪，不用于无损采集/录盘路径 |
| 关键路径 | 1.6M 合约每秒 bar/BBO 子采样若放在关键路径，会造成**数毫秒停顿**并开始丢包；已移到带外计算 | 关键路径只保留收包、归一化、发布 |
| 语言分工 | **C++23 feed handler** 与 **Rust distribution gateway** 经**共享内存**协作 | 选型与边界见[低延迟 C++/Rust 工程基础](low-latency-cpp-rust-quant-basics.md) |

可迁移的不是具体型号，而是三条顺序：**先按 1–10 ms 微突发配 100G 网卡与分片缓冲 → 再按日均 8 TB 定量存储 → 最后把一切非必要计算移出关键路径**。

---

## 2. 微突发与静默丢包：Linux 四层 RX 队列

行情丢包最恶劣的形态是**静默**：进程照常运行、日志干净、收到的每一帧都合法，只是中间少了一段。内核在四个独立位置缓冲入站数据，每一层溢出都有**自己的**计数器，且**上层看不到下层丢了什么**。

| 层 | 缓冲 | 溢出计数器 | 调参入口 |
| :--- | :--- | :--- | :--- |
| L1 网卡 RX 环 | NIC descriptor ring | `rx_missed_errors`（`ethtool -S`） | `ethtool -G <dev> rx <n>` |
| L2 SoftIRQ 处理 | 每 CPU 的 poll 预算 | `softnet_stat` 的 `time_squeeze` | 提高每轮 poll 预算（内核可调，按目标内核版本核对） |
| L3 输入队列（仅启用 RPS/RFS 时存在） | 每 CPU backlog | `softnet_stat` 的 `dropped` | `net.core.netdev_max_backlog` |
| L4 socket 接收缓冲 | `struct sock` 接收队列 | `UdpRcvbufErrors`（`/proc/net/snmp`） | `net.core.rmem_max` + `SO_RCVBUF` |

三条关键事实：

1. **`net.core.rmem_max` 是 `SO_RCVBUF` 的硬上限**。应用通过 `setsockopt(SO_RCVBUF)` 申请的值会被内核先翻倍（用于元数据开销）并静默截断在上限之内——若系统未调高 `rmem_max`，代码里写“256 MB”只会默默回退到系统默认上限，且不返回错误。
2. **`net.core.netdev_max_backlog` 仅在启用 RPS/RFS 时生效且按每 CPU 计数**。Linux scaling 文档明确指出，默认关闭 RPS（掩码为 0）时数据包直接在触发中断的 CPU 上处理，不经过该 backlog；启用 RPS 后它是每 CPU 队列而非全局总量，须与 RPS 掩码及 CPU 亲和一起设计。
3. **`time_squeeze` 是“预算用尽”而非“丢包”**。它是 L2 层唯一的预警信号：一旦 `time_squeeze` 持续增长，说明 SoftIRQ 每轮处理不完，随后的 `dropped` 才会真正丢数据。**监控 `time_squeeze` 是提前量，监控 `dropped` 是事后讣告。**

### 2.1 溢出判据

对第 $k$ 层，设入站峰值速率 $\lambda_{\text{peak}}$（byte/s）、该层排空速率 $\mu_{\text{drain}}$（byte/s）、微突发持续 $\Delta t_{\text{burst}}$（s）、该层缓冲容量 $B_k$（byte），则溢出条件为：

$$
(\lambda_{\text{peak}} - \mu_{\text{drain}}) \, \Delta t_{\text{burst}} > B_k
$$

量纲核对：$\text{byte/s} \cdot \text{s} = \text{byte}$，与 $B_k$ 一致。定容取 $B_k = \alpha(\lambda_{\text{peak}}-\mu_{\text{drain}})\Delta t_{\text{burst}}$（$\alpha \ge 2$）。

这个不等式在四层里**逐层成立且互不替代**：加大 `rmem_max` 不能让网卡环多存一个包；加大网卡环也不能阻止 SoftIRQ 预算用尽。因此正确的调优顺序是**自下而上**（先确认 `rx_missed_errors` 为 0，再看 `time_squeeze`，再看 `UdpRcvbufErrors`），否则你会在错误的层反复加内存而没有效果。

### 2.2 一个容易踩的反例

“加大 `SO_RCVBUF` 就能解决丢包”在两种情况下完全无效：

- 丢在 L1/L2/L3：数据从未到达 socket，缓冲区多大都无关；
- 应用读取代码是**单线程顺序处理 + 每包做重活**（例如在读取循环里解析 JSON 并写数据库）：此时 socket 缓冲只是把背压推迟了几百毫秒，最终仍然溢出，只是溢出点从 L2 挪到了 L4。

第二种情况才是真实项目里的主因——**采集进程必须只做 `recv` + 打时间戳 + 入环**，任何解析都放到消费者线程或离线流水线（与[采集器架构](hft-market-data-capture-recorder-and-open-source-collectors.md)的 Raw-First 原则同源）。

---

## 3. NVMe 耐久：`DWPD`、`TBW` 与写放大

### 3.1 三个定义式

$$
\text{TBW} = \text{DWPD} \times C_{\text{TB}} \times 365 \times Y
$$

其中 $C_{\text{TB}}$ 为标称容量（TB，十进制），$Y$ 为保修年数，TBW 单位 TB。反向解 `DWPD`：

$$
\text{DWPD} = \frac{\text{TBW}}{C_{\text{TB}} \times 365 \times Y}
$$

写放大定义为“写入闪存介质的字节 / 主机请求写入的字节”（无量纲）：

$$
\text{WAF} = \frac{W_{\text{nand}}}{W_{\text{host}}}
$$

于是设备的可支撑天数：

$$
N_{\text{life}} = \frac{\text{TBW} \times 1000\ \text{GB/TB}}{W_{\text{host,GB/day}} \times \text{WAF}}
$$

（此处把 TB 定义为 1000 GB，与 `DWPD` 的十进制口径一致；若用 TiB/GiB，必须在全表统一后重算，混用会产生约 7%–10% 的系统性误差。**另须注意**：厂商标称 TBW 本身已是特定参考负载下的主机写入额度，若再叠加 $\text{WAF}$ 折算属于保守双计——当实际负载写放大高于厂商基准时才需要用实际 WAF 相对基准 WAF 的比值修正。）

### 3.2 示例演算：为什么耐久通常不是约束

以 $C_{\text{TB}} = 3.84$、$\text{DWPD} = 1$、$Y = 5$ 代入：

$$
\text{TBW} = 1 \times 3.84 \times 365 \times 5 = 7008\ \text{TB}
$$

再设主机写入 $W_{\text{host}} = 100$ GiB/day、$\text{WAF} = 1.2$。先把 GiB 换成 GB（$\times 1.0737$）：$100\ \text{GiB} = 107.4\ \text{GB}$，乘写放大得 $128.9$ GB/day 的介质写入，于是：

$$
N_{\text{life}} = \frac{7008 \times 1000}{128.9} \approx 54{,}400\ \text{day} \approx 149\ \text{year}
$$

结论很明确：**追加写（append-only）录制场景下，NVMe 耐久几乎永远不是约束**，真正的约束是 §2 的容量保留天数与峰值写入带宽。反过来说，任何以“怕磨损盘”为由限制录制的决策，通常是算错了口径——真正该担心的是**随机小写 + 频繁元数据更新**把 WAF 推到 3–5，或把盘写满后触发 GC 抖动。

### 3.3 SLC 缓存写穿之后的稳态

消费级与企业级 SSD 普遍用一段伪 SLC 区域吸收突发写入，缓存写满后回落到 TLC/QLC 直写速率。对采集节点的含义是：

- **突发可用的带宽 ≠ 可持续的带宽**。按前几秒的写速去验证“峰值期能否扛住”，会在缓存写穿后崩掉。
- 验证方法只有一个：**持续写入直至超过 SLC 缓存容量数倍，再测稳态**。
- 具体型号的 SLC 缓存容量与出崖后速率属厂商规格，**必须逐型号查 datasheet，本文不给数值**。

---

## 4. 云、裸金属与托管：三类不可替代的约束

采集节点的选型不是“哪家便宜”，而是三条硬约束的交集：**持续 CPU**、**单流网络带宽**、**可预期的磁盘 IOPS**。

### 4.1 突发型实例的 credit 陷阱

`t3` / `t4g` 属于突发性能实例，受 **CPU credit** 机制限制：长时间满载会耗尽 credit 并被降频到基线。对采集进程这是致命的——它不是“慢一点”，而是**从某一刻起处理不过来，开始静默丢包**，且降频时刻与该时刻的丢包在监控上完全不相关。

结论：**7×24 采集绝不用突发型实例**。这条约束与“实例看起来 CPU 利用率只有 20%”不矛盾——credit 是按持续负载累计的，短期均值掩盖了长期透支。

### 4.2 单流带宽：Cluster Placement Group、ENA 与公网 5 Gbps 上限

AWS 的单流带宽上限与实例的累计带宽上限是两个不同的数，且**按流量目标区分**：

- **同 Cluster Placement Group 内实例互联**：ENA 单流最高可达 **10 Gbps**；
- **出入公网或经 AWS Direct Connect 连本地机房**：单流带宽上限被封顶在 **5 Gbps**（即便实例累计带宽更高）。

这条对采集的意义是：

- 公网或 Direct Connect 接入交易所行情时，单条 TCP/UDP 流天然受制于 **5 Gbps 单流封顶**，Cluster Placement Group 的 10 Gbps 仅加速同一集群内采集机到下游策略机/存储机的内网扇出，无法突破交易所外部入站的单流限制；
- 若单条交易所行情流或合并入站通道需要超过 5 Gbps，必须在云上做多流分片，或迁移至裸金属/机房托管；
- 一旦为网络带宽选了大机型，CPU 与内存也被迫超配——**这是云上采集的主要成本来源**，也是“托管/裸金属更便宜”的常见真实原因（不是硬件便宜，而是不必为网络带宽买整机）。

### 4.3 EBS 两档与实例存储

| 存储 | 基线 | 上限 | 采集场景判断 |
| :--- | :--- | :--- | :--- |
| EBS `gp3` | 3,000 IOPS / 125 MiB/s | 80,000 IOPS / 2,000 MiB/s | 单流顺序写够用；元数据/多流并发写易触顶 |
| EBS `io2`（2025-04-30 起全量为 Block Express） | 按配置 | 256,000 IOPS / 4,000 MiB/s，每 IOPS 对应 0.256 MiB/s | 上限最高，但成本按预置容量与 IOPS 计价 |
| 实例存储（本地 NVMe） | 随实例 | 随实例 | 吞吐最好，但**实例停止即数据消失**，只能做写入缓冲 |

`io2` 的“每 IOPS 0.256 MiB/s”是一条**配比约束**，可以直接算出打满吞吐所需的最小 IOPS：

$$
\frac{4000\ \text{MiB/s}}{0.256\ \text{MiB/s per IOPS}} = 15{,}625\ \text{IOPS}
$$

即：当预置 IOPS 低于 15,625 时，卷是 **IOPS 受限**；高于该值后才进入**吞吐受限**区间，再加 IOPS 不会更快。这就是“按 IOPS 买盘”与“按吞吐买盘”的分界线，也是容量规划表里最容易被算错的一格。

本地实例存储的正确定位是**写入缓冲与热层**，冷层必须尽快落到可持久化的介质；否则一次宿主机回收事件就带走全部未上传数据。

---

## 5. 时钟同步：从毫秒到微秒的三级台阶

### 5.1 三级台阶

| 方案 | 时间源 | 量级 | 依赖 | 适用 |
| :--- | :--- | :--- | :--- | :--- |
| Chrony + NTP | 网络 NTP 服务器 | 毫秒级 | 公网/内网对称性 | `L0`/`L1` 研究、日志对齐 |
| AWS Time Sync | Nitro 本地 PHC | 微秒级 | 仅 EC2 内部 | 云上采集节点的墙钟基准 |
| `linuxptp`（`ptp4l` + `phc2sys`） | 支持 PTP 的网卡 PHC（硬件时间戳） | 微秒及以下 | 需支持硬件时间戳的网卡与交换机 PTP | 微结构研究与延迟标定 |

`ptp4l` 与 `phc2sys` 是两个不同职责的进程：前者同步**网卡 PHC**（硬件时钟）到主时钟，后者把 PHC 同步到**系统时钟**（`CLOCK_REALTIME`）。只跑 `ptp4l` 而不跑 `phc2sys`，结果是“网卡时间准、系统时间不准”——如果你的代码用 `clock_gettime()` 打点，那么还是错的。

### 5.2 启动 `step` 与稳态 `slew`

`linuxptp` 的两个阈值容易被误读：

| 参数 | 默认值 | 语义 |
| :--- | :--- | :--- |
| `first_step_threshold` | `0.00002` s（20 µs） | **仅启动期**：偏移超过该阈值时允许一次性 `step` |
| `step_threshold` | `0.0` | **稳态**：默认 `0.0` 意味着稳态永不 `step`，只做 `slew`（平滑调整频率） |

工程含义分三层：

1. **默认配置在稳态是单调的**。`ptp4l` 的 `step_threshold = 0.0` 约束网卡 PHC，而 `phc2sys` 自身的 `step_threshold = 0.0` 约束系统 `CLOCK_REALTIME`，两者默认均只在稳态平滑调频（slew）而不瞬移——这是微结构间隔测量的底线要求。
2. **启动期偏移超过 20 µs 即执行整额一次性 `step`**。`first_step_threshold`（默认 `0.00002` s）定义的是“首次更新允许通过调频吸收的**最大偏移阈值**”，而非步进幅度本身：若启动时初始偏差达数毫秒，它超过 20 µs 后就会直接触发一次**毫秒级**的时钟跳变。要彻底禁止启动期 step，应显式配置 `first_step_threshold = 0.0`（以目标版本 `ptp4l(8)`/`phc2sys(8)` 手册为准），并让采集进程在时钟收敛后再开始写帧。
3. **PTP 的收敛需要时间**。启动后立刻开始录制的数据段，其时间基准与稳态不同——这一段应当在元数据里打标记，而不是与稳态数据混在一起做延迟统计。

### 5.3 单向延迟与时钟偏移不可分离

这是整张卡最重要的一条。设本地接收时刻 $t_{\text{recv}}^{\text{local}}$、交易所发送时刻 $t_{\text{send}}^{\text{exch}}$，观测到的“延迟”实际是：

$$
\Delta_{\text{obs}} = t_{\text{recv}}^{\text{local}} - t_{\text{send}}^{\text{exch}} = d_{\text{one-way}} + \left(C_{\text{local}} - C_{\text{exch}}\right)
$$

右侧第二项是**两台机器时钟的偏移**，它与真实单向延迟在网络侧完全不可区分。由此得出三条纪律：

1. **PTP/NTP 只能测环路（round-trip），再假设路径对称来估算单向**。一旦去程与回程走不同路由（非对称路由、不同光纤长度、不同交换跳数），残差会直接进入偏移估计，且**方向性偏差**会让“我们比对手慢”这种结论完全失真。
2. **交易所时间戳不能当“发送时刻”用**。它来自交易所自己的时钟，与你的时钟之间有一个未知偏移；把 `t_recv - t_exch` 直接当网络延迟，会把时钟偏移算进网络。
3. **可引用的下限是 `min(RTT)/2`**。多日样本的最小 RTT 除以二给出单向延迟的下界估计（假设最短路径近似对称），任何声称“单向 30 µs”的说法都应当先给出对应的最小 RTT 分布。

这也解释了为什么“自采 Order-Ack RTT 遥测”比任何外部延迟表都更可信：它是**同一时钟域内**的环路测量，不需要跨越两台机器的时钟边界。

---

## 6. 失效边界与陷阱清单

1. **用日均压缩落盘速率选网卡**：OPRA 日均仅 ~648 Mbps 而实测微突发超 50 Gbps，按日均选型会差近两个数量级，开盘/数据发布瞬间必然丢包。
2. **用线路配置上限 × 86,400 估盘容**：会把所需存储高估数十倍，且忽略休市时段与压缩比。
3. **只盯 `dropped` 不盯 `time_squeeze`**：前者是已发生的事实，后者才是唯一的提前量。
4. **以为加大 `SO_RCVBUF` 万能**：超过 `net.core.rmem_max` 的值会被静默截断；而丢在 L1–L3 的数据与 socket 缓冲无关。
5. **认为 `netdev_max_backlog` 是全局值或默认生效**：它仅在启用 RPS/RFS 时生效且按每 CPU 计数，必须与 RPS 掩码和 CPU 亲和一起设计。
6. **在读取循环里做重活**：这是 L4 溢出的真实主因，任何缓冲区调参都只是推迟溢出时刻。
7. **以“怕磨损”限制录制**：追加写场景下 `DWPD` 几乎不构成约束，真正的约束是容量与稳态写入带宽。
8. **用突发型云实例跑持续采集**：`t3`/`t4g` 的 CPU credit 耗尽后是静默降频，监控上看不出与丢包的因果关系。
9. **把 Cluster Placement Group 的 10 Gbps 单流误当作外部行情入站上限**：公网与 AWS Direct Connect 单流上限为 5 Gbps，10 Gbps 仅适用于同集群组内实例互联。
10. **只跑 `ptp4l` 不跑 `phc2sys`**：网卡时间准了，应用打点用的系统时钟还是不准。
11. **把 `t_recv - t_exch` 当单向延迟**：时钟偏移会冒充网络延迟，且偏差方向不可自证。
12. **把 WAN-shaped（常规 100 Mbps，2026-12-14 起美股 C/D/E 通道 500 Mbps）当作 Gig-shaped（1 Gbps）的等价备份**：跨城链路拿到的是被裁剪的子集，不能支撑全量回放。
13. **把整卡缓冲当成每 shard 可用缓冲**：OPRA 96 通道按 8 shard × 12 通道分片后，每 shard 仅分到 4 GB 主机缓冲；某 shard 的通道突发叠加会先于整卡带宽打满该片缓冲。
14. **把 bar/BBO 子采样等重计算放在关键路径**：对 1.6M 合约每秒执行一次会在 1–10 ms 微突发中制造数毫秒停顿，足以触发丢包；必须移到带外。

---

## 关联卡片

- [行情数据过滤链 L0–L3 与 SIP/直连经济学](hft-market-data-hierarchy-sip-direct-feeds-and-source-economics.md)
- [7×24 行情采集与录制架构：Raw-First 帧、A/B 仲裁与开源采集器审计](hft-market-data-capture-recorder-and-open-source-collectors.md)
- [分层行情存储 TCO 与下游利用流水线](tiered-market-data-storage-tco-and-utilization-pipeline.md)
- [回测与实盘同构及时钟对齐](backtest-live-isomorphism-and-clock-alignment.md)
- [FIX / SBE / ITCH 线协议与四级延迟调优 ROI](wire-protocols-fix-sbe-itch-and-latency-tuning-roi.md)
- [行情摄入与 LOB 同步：序列契约、缺口重同步与交易日历](market-data-ingestion-lob-sync-and-trading-calendars.md)
- [交易可观测性、告警与死人开关](trading-observability-alerting-and-dead-mans-switch.md)
