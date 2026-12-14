---
id: sys-timeseries-storage-parquet-duckdb-clickhouse
title: "量化时序存储选型：Parquet/DuckDB、ClickHouse、ArcticDB 与 QuestDB 分体量对比"
domain: 06-research-systems
subdomain: storage
kind: architecture
markets: [multi-asset, equities, futures, crypto-perp]
tags: [parquet, duckdb, clickhouse, arcticdb, questdb, time-series, storage]
evidence: practitioner
sources:
  - "man-group/ArcticDB (BSL 1.1 → Apache-2.0 after 2y, 2.9k★) source audit: LICENSE.txt, cpp/arcticdb/version/version_map.hpp, version/snapshot.hpp, column_store/block.hpp, python/arcticdb/options.py"
  - "optiver/timestamp9 (C PostgreSQL int64 nanosecond extension) source audit"
  - "pst-group/pysystemtrade (GPL-3.0)"
  - "0voice/Awesome-QuantDev-Learn"
  - "questdb/questdb source audit: core/src/main/java/io/questdb/cairo/TableWriter.java (o3RewriteCopiedRows / o3RewriteTouchedRows vs MERGE, commit(o3MaxLag, commitMode), cairo.o3.last.partition.max.splits default 20 / older partitions default 1, non-partitioned O3 insert error)"
  - "ClickHouse CODEC documentation and source audit: src/Compression/CompressionCodec{Delta,DoubleDelta,Gorilla,LZ4,ZSTD}.cpp (Gorilla VLDB vol.8 p.1816 basis, 32-bit delta extra 1-bit prefix), https://clickhouse.com/docs/en/sql-reference/statements/create/table"
  - "Apache Parquet format Encodings.md / Compression.md (DELTA_BINARY_PACKED=5, DELTA_LENGTH_BYTE_ARRAY=6, BYTE_STREAM_SPLIT=9; legacy LZ4 deprecated in favour of LZ4_RAW), https://github.com/apache/parquet-format/blob/master/Encodings.md"
  - "databento/dbn (Apache-2.0) record layout audit: rust/dbn/src/record.rs, rust/dbn/src/v4.rs, rust/dbn/src/lib.rs (RecordHeader 16 B in v2/v3 vs 24 B in v4, MboMsg 56 B vs 64 B, FIXED_PRICE_SCALE=1e9)"
updated: 2026-12-15
summary: "中小体量投研首选 Parquet+DuckDB 零运维组合；百亿行级 Tick/L2 分析选 ClickHouse 或 QuestDB；千万级窄表版本化存储则由 ArcticDB 胜任。"
---

# 量化时序存储选型：Parquet/DuckDB、ClickHouse、ArcticDB 与 QuestDB 分体量对比

> **核心判断**：量化团队最常见的基建浪费，是在数据量只有 20GB 时就重金运维分布式时序数据库集群，或在 TB 级逐笔盘口数据上强行用 Pandas 读零散 CSV；**存储选型必须严格按“数据体量 × 查询模式（宽表截面 vs 窄表时序流）× 团队运维带宽”三轴匹配**。

---

## 1. 四大主流方案架构与核心指标对比

| 方案 | 底层存储形态 | 核心优势 | 致命短板 / 适用边界 |
| :--- | :--- | :--- | :--- |
| **Parquet + DuckDB / Polars** | 本地/S3 列式文件 + 嵌入式 OLAP 引擎 | **零服务端运维**、极高压缩比、SQL/Arrow 零拷贝直接喂给 Python/Rust | 无原生并发写入锁、不适合高频实时流式增量追加（Append） |
| **ArcticDB (Man Group)** | C++ 核心 + 7 种后端（S3 / LMDB / Mongo / Azure / File / Memory / Coalesced） | 原生为 **DataFrame 版本化与 PIT 快照**设计，支持亿行级快速切片、时间旅行与 `PANDAS`/`PYARROW`/`POLARS` 零拷贝输出 | **许可证红线：BSL 1.1 禁止用于对外“Database Service”**（每版发布 2 年后转 Apache-2.0）；跨语言 SQL 与流式聚合弱于 ClickHouse |
| **ClickHouse** | 分布式列式 OLAP 数据库（MergeTree） | **百亿行级聚合查询极快**（分钟/Tick 统计、因子计算）、高压缩、SQL 完备 | 内存与磁盘 IO 消耗大，不适合高频单点 Update/Delete，运维复杂度中等 |
| **QuestDB** | 专门针对金融时序优化的列式库（内存映射 + SIMD） | **极高写入吞吐（百万行/秒）**、原生 `ASOF JOIN`（行情与成交对齐神器）、支持 ILP 协议 | 复杂多表关联与分布式生态不如 ClickHouse 成熟 |

---

## 2. 按数据体量与场景的分档推荐

1. **个人 / 小团队（$< 500\text{ GB}$，K 线 + 资金费率 + 财报 + 中低频 Tick）**：
   - **首选：分区 Parquet（按 `symbol/date` 或 `year/month` 分区）+ DuckDB + Polars**。
   - 无需启动任何数据库守护进程，单机 NVMe SSD 上 DuckDB 扫描上亿行 K 线仅需数百毫秒，且天然兼容对象存储（S3/R2）。
2. **多研究员协同 / 需严格 Point-in-Time 数据版本回溯（$500\text{ GB} \sim 10\text{ TB}$）**：
   - **首选：ArcticDB**（Man Group 开源，亦为 PySystemTrade 默认生产后端之一）。
   - 每次写入新批次特征或修正历史复权因子自动生成不可变版本（Snapshot），保证去年跑的回测今天能 100% 复现完全相同的输入矩阵。
   - **源码审计细节（`man-group/ArcticDB`）**：默认切分参数为 `rows_per_segment=100_000`、`columns_per_segment=127`（`python/arcticdb/options.py`，开启 `dynamic_schema=True` 时退化为单列切片）；版本管理由 `version_map.hpp` 的 `VersionMapImpl` 与 tombstone 机制维护（调用 `remove_and_rewrite_version_keys` 清理旧键时源码明确警告版本号与时间戳可能偏离预期）；原生支持 `OutputFormat.{PANDAS, PYARROW, POLARS}`。**商业选型务必核查 `LICENSE.txt`**：其为 BSL 1.1 协议，内部自研投研免费，但 Additional Use Grant 明确禁止拿它搭建面向第三方的托管“Database Service”（每版发布满 2 年后转为 Apache-2.0）。
3. **高频做市 / 全市场 L2/L3 逐笔录盘与实时大盘监控（$1\text{ TB} \sim 50\text{ TB+}$）**：
   - **实时写入 + 行情对齐首选 QuestDB**（利用原生 `ASOF JOIN` 高效对齐盘口快照与成交）；
   - **历史全市场多维统计分析首选 ClickHouse**（按 `symbol, toYYYYMM(ts)` 分区与排序键设计）。

---

## 3. 引擎级调优机制：乱序代价、编码器与压缩

前三轴（体量 / 查询模式 / 运维带宽）决定选用哪个引擎，这一节决定**同一个引擎能跑多快**。三条机制都有源码或格式规范级依据。

### 3.1 QuestDB：乱序（O3）写入的代价是显式可观测的

QuestDB 把乱序插入当成一等公民来建模，而不是当作异常：

| 机制 | 源码事实 | 工程含义 |
| :--- | :--- | :--- |
| 重写 vs 合并 | `o3RewriteCopiedRows` / `o3RewriteTouchedRows` 与 MERGE（merge-append）分开累计，区别于经典 REWRITE 路径 | 可以区分“多少个行被搬家”与“多少个行被重新合并”，定位乱序成本来源 |
| 延迟提交 | `commit(o3MaxLag, commitMode)` 允许把 lag 窗口内的行留在未提交事务 | 用“延迟可见性”换“更少的重写”，lag 越小越实时、越大越省 I/O |
| 分裂预算 | 最近分区最多 `cairo.o3.last.partition.max.splits`（默认 `20`），其余分区默认 `1` | 乱序写入的历史分区只能拿到一个 split，**把乱序写进老分区代价陡增** |
| 硬约束 | 非分区表的乱序插入直接报错（`cannot insert rows out of order to non-partitioned table`） | 热层表必须按时间分区，否则离线补数据会整条流水线失败 |

实用推论：跨源采集必然产生乱序（时钟抖动、多路冗余仲裁），**不要试图消灭乱序，而要把它限制在最近分区内**；离线补历史数据应走独立的分区与独立写入路径，而不是插回在线表。

### 3.2 ClickHouse：五个可链式 `CODEC` 的适用面

ClickHouse 的 MergeTree 列级 `CODEC` 可串联，选型按列的**数值形态**而非业务含义：

| `CODEC` | 机制 | 适用列 | 常见误用 |
| :--- | :--- | :--- | :--- |
| `Delta` | 相邻值差分 | 单调递增时间戳、累计成交量 | 用在震荡剧烈的价格列上几乎无收益 |
| `DoubleDelta` | 二阶差分（`a[i] - 2*a[i-1] + a[i-2]`）+ Gorilla（VLDB vol.8 p.1816）64 位扩展变宽前缀码（32 位分支用 5-bit 前缀） | 等间隔或准等间隔单调时间戳 | 误用于剧烈随机跳变或非等间隔列时会因前缀开销劣于普通 `Delta` |
| `Gorilla` | 当前值与前一值 XOR | 缓变数值：盘口价、指数值 | 用在跳变大的列上会退化成近乎原样存储 |
| `ZSTD` | 通用块压缩 | 链式末端兜底 | 单独使用而不用前置编码，浪费压缩机会 |
| `LZ4` | 快速通用压缩 | 解码速度优先的场景 | 与 Parquet 的 legacy `LZ4` 不是同一回事，不要混淆 |

链式顺序的纪律：**先做数值编码（`Delta` / `DoubleDelta` / `Gorilla`），再做通用压缩（`ZSTD` / `LZ4`）**；反过来先把浮点字节压一遍再编码，收益会基本消失。

### 3.3 Parquet：编码（encoding）与压缩（compression）是两个旋钮

这是最常被混谈的一点。Parquet 的编码作用于值，压缩作用于编码后的字节流：

| 编码 | 枚举值 | 适用类型与场景 |
| :--- | :--- | :--- |
| `DELTA_BINARY_PACKED` | `5` | `INT32` / `INT64` 的单调或缓变列（纳秒时间戳、定点价格） |
| `DELTA_LENGTH_BYTE_ARRAY` | `6` | 变长字节数组（`symbol`、订单号、venue 代码） |
| `BYTE_STREAM_SPLIT` | `9` | 浮点列：把字节平面拆开后再压缩，提升浮点压缩率 |

压缩侧只有一条**必须遵守的迁移规则**：Parquet 的**旧 `LZ4` 编解码器已弃用**——规范说明它是松散基于 LZ4 且带有未文档化额外帧格式的私有实现（*loosely based on the LZ4 compression algorithm, with an additional undocumented framing scheme*）；应改用标准 `LZ4_RAW`，或直接用 `ZSTD`。除已弃用的 `LZ4` 外，其余 codec 都直接作用于未压缩数据，因此“编码 + 压缩”可以独立调优：**先选对编码，再选压缩**。

两条口径纪律：

- **Row Group 大小不是规范默认值**。Parquet 格式规范不定义默认 row group 大小；工程上常见的“单文件/单行组目标字节数”是运维经验值（压缩率、谓词下推粒度与解码内存的折中），不得当规范常量写进代码。
- **定长二进制格式是另一个极致**。DBN 用定长 `RecordHeader`（v2/v3 为 16 B、`length` 以 `u8` 计 32-bit word；v4 为 24 B、`length` 改为 `u16` 计头部后纯字节数）实现 `O(1)` 跳读，价格以 `FIXED_PRICE_SCALE = 1e9` 存 `int64`；代价是没有列裁剪与谓词下推，只能整记录读。**任何“记录宽度”断言都必须连版本一起说。**

---

## 4. 工程避坑准则

1. **严禁“百万小文件灾难”**：切勿按“每品种每天一个 10KB Parquet”存储，元数据读取会拖垮文件系统；单 Parquet 文件目标大小应控制在 **64MB–512MB**（或按月/年合并 Compaction）。
2. **时区与精度统一**：全库统一使用 **UTC 纳秒或微秒级整数时间戳（`int64`）**，严禁混用本地时区字符串或浮点数时间戳（若底层使用 PostgreSQL 存高频时序，可参考 Optiver 开源的 `optiver/timestamp9` C 扩展，用 `int64` 原生存储 Unix Epoch 纳秒时间戳以绕开 Postgres 默认微秒 `timestamptz` 截断）。
3. **价格与数量精度**：存储原始撮合数据时使用 `Decimal` 或定点数整数，避免 `float32` 导致长序列累加或微结构价差计算出现精度漂移。

---

## 5. 失效方式与局限边界

1. **宽表截面查询 vs 窄表时序流错配**：在 ClickHouse/QuestDB 中按 `timestamp` 顺序存全市场 5000 只股票的宽表（每只股票一列）会触发列数上限与元数据爆炸；股票多因子宽表应采用长表（`ts, symbol, factor_1..N`）或 Parquet 分区存储。
2. **实盘写入与离线回测争用 I/O**：高频录盘进程与研究端全表扫描若共享同一块机械盘或普通云盘，会导致录盘队列阻塞丢包；生产环境必须将实时写入库与历史冷归档（S3/Parquet）物理隔离。
3. **忽略数据修正的不可变性**：直接覆写（Overwrite）历史 Parquet 文件会破坏旧实验的可复现性；重要修正应通过新版本快照（如 ArcticDB Version 或带时间戳的分区目录）保留审计链。
4. **在剧烈随机跳变列上滥用 `DoubleDelta`**：它在二阶差分后叠加 Gorilla（VLDB vol.8 p.1816）式变宽前缀编码，适合准等间隔时间戳，选错列形态会劣于普通 `Delta`。
5. **继续使用 Parquet 旧 `LZ4`**：它是已弃用的非标准私有帧实现，跨引擎互操作性无保证；应迁移到 `LZ4_RAW` 或 `ZSTD`。
6. **在非分区表上做乱序补数**：QuestDB 对非分区表的乱序插入直接报错，且乱序写入历史分区只能拿到默认 `1` 个 split（最近分区默认 `20`），代价随分区年龄陡增。
7. **把 Row Group 经验值当规范默认**：格式规范不给默认值，硬编码会在列数或行长变化时失效。

---

## 关联卡片

- [零到一交易系统装配蓝图：Reuse / Buy / Own 三分红线、四赛道最小栈与渐进交付门禁](zero-to-one-trading-system-blueprint.md)
- [PySystemTrade 架构评析：Rob Carver 模块化期货 CTA 研究到生产全链路](pysystemtrade-architecture.md)
- [HftBacktest 架构评析：逐笔 L2/L3 数据流、队列与延迟仿真及 Rust 加速](hftbacktest-architecture.md)
- [分层行情存储 TCO 与下游利用流水线](tiered-market-data-storage-tco-and-utilization-pipeline.md)
- [行情数据过滤链 L0–L3 与 SIP/直连经济学](hft-market-data-hierarchy-sip-direct-feeds-and-source-economics.md)
- [7×24 行情采集与录制架构：Raw-First 帧与开源采集器审计](hft-market-data-capture-recorder-and-open-source-collectors.md)
- [采集侧容量、内核丢包四层模型、NVMe 耐久与时钟同步](hft-capture-capacity-network-hardware-and-clock-sync.md)
- [量化数据源、券商 API 与免费替代清单](data-sources-and-brokers.md)
