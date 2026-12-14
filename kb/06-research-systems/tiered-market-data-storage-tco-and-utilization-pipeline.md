---
id: sys-tiered-market-data-storage-tco-and-utilization-pipeline
title: "分层行情存储 TCO 与下游利用流水线：从 kdb+tick 蓝图到 Hot/Warm/Cold/Frozen 四层开源栈"
domain: 06-research-systems
subdomain: storage
kind: architecture
markets: [multi-asset, equities, options, futures, crypto-perp]
tags: [tiered-storage, tickerplant, cold-archive, tco, s3-glacier, cloudflare-r2, parquet-compaction, markout, data-quality-gates]
evidence: practitioner
sources:
  - "KX kdb+tick architecture documentation (feedhandler -> tickerplant with TP log and fanout -> in-memory RDB sized max_msgs*row_bytes*1.5 -> end-of-day HDB; chained tickerplant & write-only RDB w.q for query isolation), https://code.kx.com/q/architecture/ & https://code.kx.com/q/kb/kdb-tick"
  - "AWS S3 pricing, us-east-1 (Standard, Glacier Instant Retrieval, Deep Archive, data transfer out, request pricing, lifecycle transition requests), https://aws.amazon.com/s3/pricing/"
  - "Cloudflare R2 pricing (zero egress, Standard / Infrequent Access, Class A and Class B operations), https://developers.cloudflare.com/r2/pricing/"
  - "Backblaze B2 pricing (per TB-month, free egress up to 3x average stored data, API calls free), https://www.backblaze.com/cloud-storage/pricing"
  - "Apache Parquet format Encodings.md and Compression.md (DELTA_BINARY_PACKED=5, DELTA_LENGTH_BYTE_ARRAY=6, BYTE_STREAM_SPLIT=9, legacy LZ4 deprecated in favour of LZ4_RAW), https://github.com/apache/parquet-format/blob/master/Encodings.md"
  - "questdb/questdb source audit: core/src/main/java/io/questdb/cairo/TableWriter.java (O3 rewrite counters, commit(o3MaxLag, commitMode), split budget cairo.o3.last.partition.max.splits)"
  - "ClickHouse CODEC documentation and source audit: Delta / DoubleDelta / Gorilla / LZ4 / ZSTD codecs, https://clickhouse.com/docs/en/sql-reference/statements/create/table"
  - "databento/dbn (Apache-2.0) record layout audit: rust/dbn/src/record.rs, rust/dbn/src/v4.rs, rust/dbn/src/lib.rs"
updated: 2026-12-15
summary: "分层存储的成本结构由取回与出网主导而非存储单价：同一份 20 TB 行情，us-east-1 Standard 加一次月出网约 632 美元，R2 约 300 美元，B2 约 139 美元；但原始帧一旦丢弃，任何后续修正都无法重建。"
---

# 分层行情存储 TCO 与下游利用流水线

> **核心判断**：行情数据的分层不是为了省磁盘，而是为了让**不同访问频率的数据付出不同的成本与延迟**。真正的 TCO 由四段组成——存储、出网、请求次数、取回费用——而多数团队的预算表只写了第一段。更关键的是分层必须**单向可追溯**：热层可以从冷层重建，冷层不能从热层重建，因此原始帧是唯一的不可再生资产。

| 层级 | 载体 | 访问延迟 | 主要用途 |
| :--- | :--- | :--- | :--- |
| Ultra-Hot | 共享内存 / IPC 总线 | 微秒级 | 进程间实时分发，解耦录制与消费 |
| Hot | 本地 NVMe + 列式引擎 | 毫秒级 | 当日回放、实时特征、盘中归因 |
| Warm | EOD 压缩列式文件 | 秒级 | 参数寻优、因子回测、跨月对比 |
| Cold | 不可变原始帧归档 | 分钟级 | 事故复现、格式修正、监管审计 |
| Frozen | 对象存储归档档 | 小时级 | 合规留存、历史最低频访问 |

---

## 1. 机构蓝图：kdb+tick 的四段职责

KX 的 kdb+tick 架构之所以成为行业范式，是因为它把“实时”“当日”“历史”“查询”四件事拆给了四个不同组件：

1. **Feedhandler**：协议适配层，负责解码并把消息交给 tickerplant。它不持有状态。
2. **Tickerplant（TP）**：写 **TP log**（仅追加的二进制日志）并向订阅者 **fanout**。TP log 是“唯一的写入事实”，所有下游都可以从它重建。
3. **RDB（Real-time Database）**：内存中的当日表。KX 文档给出的常见内存定容估算式是：

$$
\text{RDB bytes} \approx \text{max\_msgs} \times \text{row\_bytes} \times 1.5
$$

其中 `max_msgs` 为当日预期消息条数、`row_bytes` 为单行字节数、`1.5` 是 KX 文档提到的常见经验冗余系数（flexibility ratio，用于缓冲追加增长与临时计算）。**内存表的实际开销从来不是“行数 × 行长”这么干净。**
4. **HDB（Historical Database）**：收盘时把 RDB 落盘为按日期分区的历史库。

还有两个常被忽略但极具迁移价值的设计：

- **Chained Tickerplant**：TP 可以串接，用于把“写入路径”与“分发路径”分离，避免下游订阅者的数量与慢速影响上游写入。
- **只写 RDB（`w.q`）**：把一个 RDB 实例专门用于写入，查询走另一个实例，从而实现**查询隔离**。这是“分析查询不能拖慢实时写入”的最早标准化解法。

---

## 2. 四层开源映射

现代开源栈可以完整复刻这套职责划分，只是每个槽位有多个候选：

```mermaid
flowchart LR
    V["交易所 / WS"] --> R["Raw 录制器<br/>不可变帧"]
    R --> U["Ultra-Hot<br/>shm / IPC 总线"]
    R --> C["Cold<br/>原始帧归档"]
    U --> H["Hot<br/>NVMe + 列式引擎"]
    H --> W["Warm<br/>EOD Parquet / DBN"]
    C --> W
    W --> F["Frozen<br/>对象存储归档档"]
    H --> X["研究端<br/>DuckDB / Arrow"]
    W --> X
    C --> Q["质量门禁 / 事故复现"]
```

### 2.1 Ultra-Hot：IPC 总线的作用是“解耦”，不是“更快”

共享内存（`shm`）、Aeron、Chronicle 这类总线的价值不在微秒级延迟本身，而在于**把录制进程与消费进程的生命周期彻底分开**：

- 录制进程永远不因下游变慢而阻塞（有界环满时按策略丢并计数）；
- 新消费者可以随时接入而无需重启录制；
- 消费者崩溃不影响事实记录。

反过来说，如果只有一个消费者且其消费能力始终富余，IPC 总线是纯负债——多一层内存拷贝、多一套运维。**判据是“是否有人会在盘中重启消费者”**。

### 2.2 Hot：QuestDB 与 ClickHouse 的分工

两者都能承担当日热层，但机制与适用面不同：

| 维度 | QuestDB | ClickHouse |
| :--- | :--- | :--- |
| 写入协议 | ILP（行式快速追加） | 批量 INSERT，MergeTree 后台合并 |
| 乱序写入 | 显式建模代价（见下） | 由排序键与后台 merge 吸收 |
| 时间对齐 | 原生 `ASOF JOIN` | 逐表设计排序键；join 实现需按目标版本核对 |
| 编码 | 列级压缩 | 可链式 `CODEC`，选择空间更大 |
| 擅长 | 窄表时序流、行情与成交对齐 | 宽表聚合、百亿行扫描、多维统计 |

QuestDB 的乱序（O3）写入代价是**显式可观测**的，这是它最值得学的一点：

- 源码把 `o3RewriteCopiedRows` / `o3RewriteTouchedRows` 与 MERGE（merge-append）分别累计，即“经典 O3 合并重写”与“追加式合并”是两条被分开计量的路径；
- `commit(o3MaxLag, commitMode)` 允许把 lag 窗口内的行留在未提交事务里，用**延迟可见性**换取更少的重写；
- 分裂预算有默认上限：最近分区最多 `cairo.o3.last.partition.max.splits`（默认 `20`）个 split，其余分区默认 `1` 个；
- 非分区表发生乱序插入会**直接报错**，而不是悄悄变慢。

工程结论：**热层表必须按时间分区**，且乱序容忍度（`o3MaxLag`）要与“下游最早何时需要看见这条数据”一起确定。乱序不是异常，跨源采集的时钟抖动必然产生乱序；把乱序当异常处理会导致频繁重建。

ClickHouse 侧的编码器是它的核心优势：

| `CODEC` | 机制 | 适用的行情列 |
| :--- | :--- | :--- |
| `Delta` | 相邻值差分 | 单调递增的时间戳、成交量累计 |
| `DoubleDelta` | 二阶差分（`a[i] - 2*a[i-1] + a[i-2]`）+ Gorilla 式变宽前缀码 | 等间隔或准等间隔单调时间戳（二阶差分近乎零） |
| `Gorilla` | 当前值与前一值 XOR | 缓变数值：盘口价、指数值 |
| `ZSTD` / `LZ4` | 通用块压缩 | 作为链式末端兜底 |

一个容易被忽略的实现细节：**`DoubleDelta` 不只是单纯做两次差分**——源码注释明确说明它比做两次 delta 变换“多做了一步”：先计算二阶差分，再按 Gorilla 论文（VLDB vol.8 p.1816）扩展至 64 位的变宽位编码打包（其中 32 位范围分支使用 5-bit 前缀，额外多 1 bit）。因此它对准等间隔时间戳极省空间，但在随机剧烈跳变列上反而会因前缀开销劣于普通 `Delta`。

**Append-Only WAL 的定位**：热层引擎之外还应保留一份仅追加的日志（即 §1 的 TP log 现代化版本），因为引擎的表格式与分区策略会随版本升级变化，而 WAL 不会。热层可以被重建，WAL 不能。

### 2.3 Warm：EOD 压实与编码选择

Warm 层的目标只有一个：**用最少的字节支持列级扫描与谓词下推**。Parquet 是默认选择，其编码与压缩是两件不同的事：

| Parquet 编码 | 枚举值 | 适用 |
| :--- | :--- | :--- |
| `DELTA_BINARY_PACKED` | `5` | `INT32` / `INT64` 单调或缓变列（时间戳、价格定点整数） |
| `DELTA_LENGTH_BYTE_ARRAY` | `6` | 变长字节数组（symbol、订单号） |
| `BYTE_STREAM_SPLIT` | `9` | 浮点列（把字节平面拆开，提升压缩率） |

压缩侧有一条**必须遵守的迁移规则**：Parquet 的**旧 `LZ4` 编解码器已弃用**——规范说明它是松散基于 LZ4 且带有未文档化额外帧格式的私有实现（*loosely based on the LZ4 compression algorithm, with an additional undocumented framing scheme*）；应改用标准的 `LZ4_RAW`，或直接用 `ZSTD`。除已弃用的 `LZ4` 外，其余 codec 都直接作用于未压缩数据（即作用于编码后的字节流），因此**编码与压缩是两个独立可调的旋钮**：先选对编码，再选压缩。

同层可选的其他形态：

| 形态 | 优势 | 代价 |
| :--- | :--- | :--- |
| Parquet + `ZSTD` | 通用、生态最广、谓词下推成熟 | 解码 CPU 较高 |
| Parquet + `LZ4_RAW` | 解码最快 | 压缩率低于 `ZSTD` |
| DBN（定长记录） | 零解析成本、`O(1)` 跳读、版本显式 | 无列裁剪，只能整记录读 |
| Arrow IPC | 与内存布局一致、零拷贝喂给计算引擎 | 跨版本兼容与压缩不如 Parquet |
| 定宽二进制数组 | 最简单、可直接 `mmap` 成数组 | 无 schema、无压缩、无谓词下推 |

DBN 的定长特性值得单独说明：`RecordHeader` 在 v2/v3 是 16 B（`length` 为 `u8`，以 32-bit word 计），v4 扩至 24 B（`length` 为 `u16`，改为头部后的纯字节数），`MboMsg` 相应为 56 B / 64 B，均可实现 `O(1)` 跳读。**因此“记录宽度”永远要连版本一起说**，落盘时也应把版本写进文件元数据。

**Row Group 大小的口径纪律**：Parquet 格式规范**不定义**默认 row group 大小。工程上常见的 64–128 MB 区间是**运维经验值**（压缩率、谓词下推粒度与解码内存的折中），不是规范要求，也不应当写成“规范默认”。任何把它当规范常量的代码都会在列数或行长变化时失效。

### 2.4 Cold：原始帧为什么永不丢弃

Cold 层的唯一职责是**保真**。理由可以压缩成一句话：**热层与 Warm 层都是“有损投影”，只有原始帧是无损事实**。

| 场景 | 有 Warm 层能否恢复 | 有原始帧能否恢复 |
| :--- | :--- | :--- |
| 解析器有 bug（字段映射错位） | 不能，错误已固化 | 能，重放即可 |
| 交易所新增/变更字段 | 不能，旧投影缺该字段 | 能 |
| 需要在更细粒度上重算特征 | 部分（受采样与聚合限制） | 能 |
| 复盘“当时到底收到了什么” | 不能（投影已含判断） | 能 |
| 上游给了修订数据 | 不能（修订前的版本已丢） | 能 |

因此归档纪律是：**原始帧按日打包、校验和固定、永不被后续流程改写**；所有清洗、修正、异常标记都以“旁路标注”的形式存在，而不是回写原始文件（见 §4）。

---

## 3. 云对象存储 TCO 分解

### 3.1 四段成本

$$
\text{TCO} = V \, p_{\text{store}} + V_{\text{egress}} \, p_{\text{egress}} + N_{\text{req}} \, p_{\text{req}} + V_{\text{retr}} \, p_{\text{retr}}
$$

量纲核对：$V$ 与 $V_{\text{egress}}$、$V_{\text{retr}}$ 为 GB（或 GB-月），$p_{\text{store}}$ 为 货币/GB-月，$p_{\text{egress}}$ 与 $p_{\text{retr}}$ 为 货币/GB，$N_{\text{req}}$ 为请求数（按千次计价的要除以 1000），$p_{\text{req}}$ 为 货币/千次请求。**四项单位不同，不换算就不能相加。**

### 3.2 已核实价目（仅 `us-east-1`）

| 项目 | AWS S3 `us-east-1` | Cloudflare R2 | Backblaze B2 |
| :--- | :--- | :--- | :--- |
| 标准存储 | `$0.023`/GB-月（首 50 TB） | `$0.015`/GB-月（2027-01-01 起新户 `$0.0185`，存量按量户 2027-03-15 起同步切换） | `$6.95`/TB-月（即 `$0.00695`/GB-月，首 10 GB 免费） |
| 低频/归档档 | Glacier Instant `$0.004`/GB-月；Deep Archive `$0.00099`/GB-月（180 天最低存储，取回 12–48 h） | IA `$0.01`/GB-月 + 取回 `$0.01`/GB | 单一档位 |
| 出网 | `$0.09`/GB（含 100 GB 免费额度） | `$0.00` | 免费额度为月均存储量的 3 倍，超出 `$0.01`/GB |
| 请求 | PUT/LIST `$0.005`/千次 | Class A `$4.50`/百万，Class B `$0.36`/百万 | API 调用免费 |
| 生命周期转移 | 转入 Deep Archive `$0.05`/千个对象 | — | — |

**口径警示**：以上全部仅限 AWS `us-east-1`。其他区域的存储单价、出网单价与请求单价各不相同，本卡不给任何非 `us-east-1` 的数字；预算表必须按目标区域重新拉取。

### 3.3 示例演算：同一份 20 TB 行情的月度 TCO

设定：在线存储 $V = 20{,}000$ GB（20 TB，十进制；以下简化演示忽略 10 GB 微小免费存储额度与 R2 首 100 万次 Class A 免费请求额度，故 R2 的 `$0.45` 请求费为上界），每月出网 $V_{\text{egress}} = 2{,}000$ GB（S3 计费扣除 100 GB 免费额度，即按 1,900 GB 计），每月 PUT 100,000 次（$N_{\text{req}} = 100$ 千次），无取回费用。R2 按 2026 现行价 `$0.015` 计算（2027 年切换至 `$0.0185` 后，20 TB 存储费升至 `$370.00`、月合计约 `$370.00–$370.45`，仍显著低于 S3 Standard）。

| 项 | S3 `us-east-1` Standard | R2 Standard | B2 |
| :--- | :--- | :--- | :--- |
| 存储 | $20{,}000 \times 0.023 = 460.00$ | $20{,}000 \times 0.015 = 300.00$ | $20 \times 6.95 = 139.00$ |
| 出网 | $(2{,}000 - 100) \times 0.09 = 171.00$ | $0$ | $0$（2 TB 远低于月均 20 TB 的 3 倍额度） |
| 请求 | $100 \times 0.005 = 0.50$ | $0.1 \times 4.50 = 0.45$ | $0$ |
| 合计（美元/月） | **631.50** | **300.45** | **139.00** |

三个可迁移的结论：

1. **出网在 S3 上是第二大的成本项**（本例占 27%），而它对 R2/B2 是零。因此“回测时反复拉历史数据”这种读多写少的模式，云厂商选择会带来数倍差异。
2. **B2 的免费出网额度是“月均存储量的 3 倍”**，这是一个**随存储量增长的动态额度**：存得越多，可免费读出的越多。这让“大存量 + 中等读取”的场景极便宜，但“小存量 + 大读取”（例如刚起步就反复回放全部历史）会迅速触发 `$0.01`/GB 的超额费用。
3. **S3 的优势在分层而非单价**。Deep Archive 的 `$0.00099`/GB-月 比 B2 便宜近 7 倍，配合生命周期规则可以把“只留不留看”的合规数据压到极低；代价是 180 天最低存储期、12–48 小时取回、以及每千个对象 `$0.05` 的转移请求费。**因此 S3 的正确用法是“热层放一点、冷层放很多”，而不是全放 Standard。**

### 3.4 本地 ZFS NAS + 异地原始备份

自建方案的真实成本结构与云完全不同：

| 成本项 | 特征 |
| :--- | :--- |
| 硬件 | 一次性，3–5 年折旧；容量单价随盘位增加递减 |
| 运维 | 持续人力 + 备件；RAID 重建期间的性能退化必须纳入峰值预算 |
| 校验 | ZFS 的块级校验和可发现静默损坏；这是自建相对对象存储的实质优势 |
| 异地 | 必须另有异地原始备份，否则单点火灾即永久失去全部历史 |
| 弹性 | 零弹性：扩容需要采购与重建 |

判据：**当冷数据总量超过数十 TB 且访问模式可预测时，自建的单位成本开始低于云**；但只要存在“偶发大流量回放”或“多人异地协作”，云的零运维与出网策略仍然更划算。这也是为什么常见做法是**热/温在云、冷在本地 NAS、异地只留原始帧**的三段组合。

---

## 4. 下游利用流水线

存储的价值只有在被消费时才兑现。四段流水线的顺序不可颠倒：

### 4.1 自动质量门禁（在 Raw 之上加标注，不改 Raw）

| 检查 | 判据 | 处置 |
| :--- | :--- | :--- |
| 缺口率 | 序号间断次数 / 总消息数 | 超阈值则该时间窗标记为不可用于延迟研究 |
| 交叉盘口 | 买一价 ≥ 卖一价 的时长与占比 | 标记为“快照错位窗口”，不删除 |
| 单调性 | 时间戳与序号是否单调 | 违反则定位到具体帧，标记采集侧问题 |
| 时钟漂移 | PHC 与系统时钟偏差、`slew` 速率 | 超阈值告警并标记该段延迟测量不可信 |
| 离群值 | 消息间隔的分位数尾部 | **打标签**而非剔除 |

最后一条是纪律核心：**剔除离群值等于销毁证据**。特征计算阶段可以用标签过滤，但原始帧与标注必须同时保留，否则事后无法判断“异常”是市场行为还是采集故障。

### 4.2 实测 RTT 注入仿真

仿真器需要的是**延迟分布**，不是延迟均值。正确做法是把自采的 Order-Ack RTT 遥测（同一时钟域内的环路测量，不受跨机时钟偏移污染）拟合成经验分布，按分位数注入回测的下单/撤单路径；再配合行情侧的分层延迟（`t_nic_hw` → 应用可见时刻）形成端到端预算。回放与注入的实现边界见[HftBacktest 架构](hftbacktest-architecture.md)与[确定性事件回放](deterministic-event-replay-and-shadow-mirroring.md)。

### 4.3 微结构特征物化

从 `L2` 增量层物化的标准特征族：

| 特征 | 定义要点 | 对数据层的要求 |
| :--- | :--- | :--- |
| OFI（订单流不平衡） | 买/卖两侧最优档的新增、取消、成交分别计数后加权 | 必须 `L2` 增量，快照不可行 |
| OBI（盘口失衡） | 前 $N$ 档买卖量之比或差 | `L2` Top-N 即可，但 $N$ 必须与实盘一致 |
| Microprice（微价格） | 以对侧挂单量加权的最优价 | `L1` 即可，但对时间对齐极敏感 |
| VPIN | 按成交量分桶的买卖不平衡均值 | 需逐笔成交 + 方向分类 |

物化策略上有个反直觉结论：**特征应当在 Warm 层预计算并版本化，而不是每次回测现算**。原因是特征定义会随研究迭代变化，现算意味着“今天跑的回测无法复现”，而版本化物化（把特征公式与数据快照一起标记）才能保住可复现性。

### 4.4 Markout 归因

成交质量的标准化度量是 Markout（标记价格变动）：

$$
\text{Markout}(\Delta) = \text{side} \cdot \left(m_{t+\Delta} - p_{\text{fill}}\right)
$$

其中 $\text{side} = +1$ 为买入、$-1$ 为卖出，$m_{t+\Delta}$ 为成交后 $\Delta$ 时刻的中价（或微价格），$p_{\text{fill}}$ 为成交价。符号核对：买入后中价上行（$m > p$）得正值，卖出后中价下行（$m < p$）得正值——即正值代表“成交后价格朝我方有利方向移动”。

实现细节上，$t+\Delta$ 的取价必须用 **`ASOF JOIN`（向后最近一条）**，而不是“最近时间差在容差内的任意一条”：前者是确定性语义，后者在不同引擎上的容差行为不一致，会让同一份数据在不同工具里算出不同的 Markout。这也是 `ASOF JOIN` 在时序引擎里被当作一等公民的原因。

---

## 5. 失效边界与反面证据

1. **只算存储单价**：S3 Standard 的月度 TCO 里出网可能占三成；只比 `$0.023` 与 `$0.015` 会得出错误结论。
2. **把 Deep Archive 当在线层**：180 天最低存储期 + 12–48 小时取回，意味着任何“临时取一下”都是灾难性体验与额外费用。
3. **忽略请求费的数量级**：生命周期转移按**每千个对象**计价，小文件策略（每日每品种一个文件）会把对象数放大几个数量级，转移成本反超存储节省。
4. **丢弃原始帧**：一旦丢弃，任何格式变更、解析 bug、上游修订都不可恢复；这是唯一不可逆的错误。
5. **把 Row Group 经验值当规范**：格式规范不定义默认值，硬编码会在列数/行长变化时失效。
6. **继续使用 Parquet 旧 `LZ4`**：它是私有实现且已弃用，跨引擎互操作性没有保证，应换 `LZ4_RAW` 或 `ZSTD`。
7. **在非均匀跳变列上滥用 `DoubleDelta`**：它在二阶差分后叠加 Gorilla 式变宽前缀编码，适合准等间隔时间戳，在剧烈随机跳变列上会因前缀开销劣于普通 `Delta`。
8. **热层表不分区**：QuestDB 对非分区表的乱序插入直接报错，离线补数据会整条流水线失败。
9. **乱序当异常**：跨源采集必然产生乱序，正确做法是设定 `o3MaxLag` 与分裂预算，而不是反复重建表。
10. **剔除离群值**：等于销毁证据；应打标签并在特征阶段过滤。
11. **靠现算特征求可复现**：特征定义会迭代，必须物化并版本化。
12. **把 Markout 的 $\Delta$ 取价实现成“容差内最近”**：非确定性语义，会让同一份数据在不同工具里得出不同结论。
13. **非 `us-east-1` 套用本文价目**：区域价差不小，本文不给其他区域数字。

---

## 关联卡片

- [行情数据过滤链 L0–L3 与 SIP/直连经济学](hft-market-data-hierarchy-sip-direct-feeds-and-source-economics.md)
- [7×24 行情采集与录制架构：Raw-First 帧与开源采集器审计](hft-market-data-capture-recorder-and-open-source-collectors.md)
- [采集侧容量、内核丢包四层模型、NVMe 耐久与时钟同步](hft-capture-capacity-network-hardware-and-clock-sync.md)
- [量化时序存储选型：Parquet/DuckDB、ClickHouse、ArcticDB 与 QuestDB](timeseries-storage-parquet-duckdb-clickhouse.md)
- [HftBacktest 架构评析：逐笔 L2/L3 数据流、队列与延迟仿真及 Rust 加速](hftbacktest-architecture.md)
- [确定性事件回放与影子镜像](deterministic-event-replay-and-shadow-mirroring.md)
- [PIT 特征存储、ASOF Join 与调度 DAG](pit-feature-store-asof-join-and-scheduling-dag.md)
- [行情摄入与 LOB 同步：序列契约、缺口重同步与交易日历](market-data-ingestion-lob-sync-and-trading-calendars.md)
