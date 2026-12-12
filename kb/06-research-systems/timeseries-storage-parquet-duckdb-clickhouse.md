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
updated: 2026-12-10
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
   - **实时写入 + 行情对齐首选 QuestDB**（利用原生 `ASOF JOIN` 毫秒级对齐盘口快照与成交）；
   - **历史全市场多维统计分析首选 ClickHouse**（按 `symbol, toYYYYMM(ts)` 分区与排序键设计）。

---

## 3. 工程避坑准则

1. **严禁“百万小文件灾难”**：切勿按“每品种每天一个 10KB Parquet”存储，元数据读取会拖垮文件系统；单 Parquet 文件目标大小应控制在 **64MB–512MB**（或按月/年合并 Compaction）。
2. **时区与精度统一**：全库统一使用 **UTC 纳秒或微秒级整数时间戳（`int64`）**，严禁混用本地时区字符串或浮点数时间戳（若底层使用 PostgreSQL 存高频时序，可参考 Optiver 开源的 `optiver/timestamp9` C 扩展，用 `int64` 原生存储 Unix Epoch 纳秒时间戳以绕开 Postgres 默认微秒 `timestamptz` 截断）。
3. **价格与数量精度**：存储原始撮合数据时使用 `Decimal` 或定点数整数，避免 `float32` 导致长序列累加或微结构价差计算出现精度漂移。

---

## 4. 失效方式与局限边界

1. **宽表截面查询 vs 窄表时序流错配**：在 ClickHouse/QuestDB 中按 `timestamp` 顺序存全市场 5000 只股票的宽表（每只股票一列）会触发列数上限与元数据爆炸；股票多因子宽表应采用长表（`ts, symbol, factor_1..N`）或 Parquet 分区存储。
2. **实盘写入与离线回测争用 I/O**：高频录盘进程与研究端全表扫描若共享同一块机械盘或普通云盘，会导致录盘队列阻塞丢包；生产环境必须将实时写入库与历史冷归档（S3/Parquet）物理隔离。
3. **忽略数据修正的不可变性**：直接覆写（Overwrite）历史 Parquet 文件会破坏旧实验的可复现性；重要修正应通过新版本快照（如 ArcticDB Version 或带时间戳的分区目录）保留审计链。

---

## 关联卡片

- [零到一交易系统装配蓝图：Reuse / Buy / Own 三分红线、四赛道最小栈与渐进交付门禁](zero-to-one-trading-system-blueprint.md)
- [PySystemTrade 架构评析：Rob Carver 模块化期货 CTA 研究到生产全链路](pysystemtrade-architecture.md)
- [HftBacktest 架构评析：逐笔 L2/L3 数据流、队列与延迟仿真及 Rust 加速](hftbacktest-architecture.md)
- [量化数据源、券商 API 与免费替代清单](data-sources-and-brokers.md)
