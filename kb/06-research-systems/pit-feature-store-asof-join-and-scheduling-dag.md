---
id: sys-pit-feature-store-asof-join-and-scheduling-dag
title: "双时态 Feature Store 与定时调度 DAG：PIT As-Of Join 契约、回填不可变性与 DST 防线"
domain: 06-research-systems
subdomain: data-engineering
kind: architecture
evidence: practitioner
markets: [equities, futures, crypto-perp, multi-asset]
tags: [feature-store, point-in-time, asof-join, data-engineering, airflow, dagster, dst, backfill]
sources:
  - "Polars Official Documentation, polars.DataFrame.join_asof, https://docs.pola.rs/api/python/stable/reference/dataframe/api/polars.DataFrame.join_asof.html：strategy 取 backward/forward/nearest、tolerance 时间窗截断、allow_exact_matches 控制 <= 与 <、要求按键有序；当前内存引擎在传入 by 分组键时无法自动校验组内排序"
  - "DuckDB Official Documentation, ASOF Join, https://duckdb.org/docs/1.4/guides/sql_features/asof_join：ON 子句要求排序键上至少一个不等式条件，其余连接条件须为等值（或 NOT DISTINCT）；未在后续 WHERE 显式施加时间差上界时会静默匹配任意久远的历史行"
  - "Feast Official Documentation, Point-in-time joins, https://docs.feast.dev/getting-started/concepts/point-in-time-joins：get_historical_features 相对 entity_df 每行时间戳向前回溯并以 TTL 截断；created_timestamp_column 默认仅用于同 event_timestamp 去重而不做 <= entity_timestamp 过滤，必须显式启用 filter_by_created_timestamp=True（受 offline store 支持矩阵约束）"
  - "Apache Airflow Official Documentation, Time Zones, https://airflow.apache.org/docs/apache-airflow/stable/authoring-and-scheduling/timezone.html：内部与数据库统一以 UTC 存储；固定 timedelta(days=1) 跨 DST 漂移 1 小时，时区感知 cron 跟随本地挂钟，且 pendulum 自带 tzdb 可能滞后于系统 IANA tzdata（DST 切换日当天本地时区 23 小时/25 小时属通用 IANA 时区行为）"
  - "dagster-io/dagster (Apache-2.0) 分区定义与回填策略、feast-dev/feast (Apache-2.0) 离线存储实现、apache/airflow (Apache-2.0) timetables 模块"
  - "覆盖率阈值、Deadline 窗口、容差与特征版本策略的具体取值属从业者经验区间"
updated: 2026-12-13
summary: "特征失真的根因不是算子写错，而是时间轴混淆：必须以 knowledge_ts <= decision_ts 加 TTL 截断定义唯一的 PIT 语义，并让调度由数据就绪而非挂钟驱动，回填只写新版本绝不覆盖历史分区。"
---

# 双时态 Feature Store 与定时调度 DAG：PIT As-Of Join 契约、回填不可变性与 DST 防线

> **核心判断**：离线回测漂亮、实盘崩坏的首要工程原因不是因子无效，而是**特征在生产链路上少了约束**：少一个 `knowledge_ts` 过滤就多一次前视，少一个 `TTL` 截断就把停牌两个月的陈旧特征当今日信号，少一个数据就绪门禁就让调度器在供应商迟到时安静地拿昨日截面下单。这些缺陷都不会报错——它们只会让回测与实盘的差异变成无法归因的黑箱。

| 失真源 | 静默表现 | 硬防线 |
| :--- | :--- | :--- |
| 用 `event_ts` 代替 `knowledge_ts` 过滤 | 回测里"当天就知道"了收盘后才公布的数据 | 双时态表 + `knowledge_ts <= decision_ts` |
| 无 `TTL` 截断 | 停牌/断更标的把数月前特征带入今日截面 | 每次回溯强制 `tolerance` 上界 |
| 调度由挂钟驱动 | 上游迟到时读昨日分区，信号重复 | 分区就绪门禁 + Deadline 阻断 |
| 回填覆盖历史分区 | 用今天才有的信息重写过去 | 不可变版本目录 + `feature_version` 追加 |
| 本地时区聚合 | DST 日 23h/25h 导致挂起或丢窗 | UTC 存储 + 交易所日历映射触发点 |

---

## 1. 三个时间轴与 PIT 语义的唯一数学定义

任何一条特征记录至少携带两个时间戳，缺一不可：

- `event_ts`（业务发生时间）：事实被观测到的标称时刻，例如某财季期末、某根 1 分钟 K 线的收盘时刻。
- `knowledge_ts`（知识可用时间）：该记录真正落库并可对外可见的物理 UTC 时刻，例如财报在某日 21:05:12 UTC 公布、某根迟到 4 秒的 K 线在收盘后 4 秒才写完。
- `decision_ts`（决策查询时间）：回测或实盘触发推理的精确时刻。

严格无前视的 PIT 取值可写成一个只依赖两个过滤条件的 argmax：

$$r^{*}(i, t_d) = \arg\max_{r \in F(i)} \big( r.\text{event\_ts},\; r.\text{knowledge\_ts} \big) \quad \text{s.t.}\quad r.\text{knowledge\_ts} \le t_d \;\wedge\; t_d - r.\text{event\_ts} \le \text{TTL}_F$$

字典序比较先比 `event_ts`（取最近的业务事实）、再比 `knowledge_ts`（同事实取最新修订）。注意：单键 `ASOF JOIN` 仅在无历史修订的只追加序列上等价于该定义；凡存在同 `event_ts` 多版本修订的表，必须先以 `knowledge_ts <= t_d` 过滤再用窗口排序取 Top-1，绝不可直接拿 `knowledge_ts` 充当唯一 ASOF 键（否则今天回填一条 60 天前的旧记录会覆盖昨天的正常记录）。两个约束的性质完全不同，必须分别检查：

**第一个约束是前视约束，方向是上界**。若放宽到 `event_ts <= t_d`，则所有"事件发生在决策前、但知识在决策后才可用"的记录都会被选中——这正是财报与公司行动穿透回测的标准路径。回测里这种偏差表现为"每年都精准避开坏财报"，实盘则完全没有这个能力。

**第二个约束是新鲜度约束，方向是下界**。没有它，`ASOF JOIN` 的语义是"取不晚于 $t_d$ 的最近一条"，而当某标的断更 60 天时，"最近一条"就是 60 天前那条。它的数值看起来完全正常，因此不会触发任何类型检查；下游模型只是把一个陈旧状态当成了当前状态。

### 1.1 `allow_exact_matches`：`<=` 与 `<` 是两种业务假设

Polars 的 `join_asof` 用 `allow_exact_matches` 显式区分 `<=` 与 `<`，这不是 API 细节而是语义选择：当某特征的可用时刻与决策时刻恰好相等（例如都标 `16:00:00`），`True` 表示"假定该特征在决策瞬间已可用"，`False` 表示"必须严格早于决策时刻"。

生产规则应当是：**凡是"由收盘价算出"的特征，一律 `allow_exact_matches=False`**。理由很直接——收盘价只有在收盘那一刻才确定，任何标称 `16:00:00` 完成的计算都必然在 `16:00:00` 之后才真实可用。把它设为 `True`，等于允许模型使用当根 K 线的收盘价做当根决策，这是最常见也最难被察觉的一种前视，因为它在样本内的表现是"预测极其精准"，而不是"结果异常"。反之，对于确实在上游事件时刻就已确定的字段（如开盘前发布的宏观数值），`True` 是正确选择，且能避免因时间戳截断精度导致的意外丢行。

### 1.2 决胜键与"绝不原地改历史"

同一 `event_ts` 出现多条记录是常态：财报重述、数据补录、供应商修订。此时必须先施加 `knowledge_ts <= decision_ts` 过滤，再在同 `event_ts` 内取 `knowledge_ts` 最大者。需要特别警惕 **Feast 的默认陷阱**：Feast 官方文档明文指出，`created_timestamp_column` 默认**仅用于同 `event_timestamp` 去重，并不按 `created_timestamp <= entity_timestamp` 过滤**——这意味着事后回填或修正的记录在默认配置下仍会被返回给更早的 `entity_timestamp`；必须显式传入 `filter_by_created_timestamp=True`（并确认所用 offline store 支持该参数，不支持时会抛错）才与本节无前视规则等价。

与之配套的硬约束是**不可原地更新**：若用 `UPDATE` 覆盖原行，历史决策时刻查询到的将是修订后的值，回测结果会随"哪一天跑的回测"而变化，可复现性彻底丧失。正确做法是追加新行、保留 `knowledge_ts`，让时间点查询自然只看到当时可见的版本。这条约束是所有版本化 Feature Store 的共同底线，与[证券主数据与历史身份映射](security-master-and-historical-identifiers.md)中的双时态重放是同一套机制。

---

## 2. 三个引擎的真实工程坑

三个主流实现都能写 `ASOF JOIN`，但**默认行为里带着不同的沉默失效**。下表的每一行都对应官方文档的明确表述。

| 引擎 | 默认行为 | 沉默失效 | 生产配置 |
| :--- | :--- | :--- | :--- |
| Polars `join_asof` | 按键有序时二分匹配 | 传入 `by` 分组键时当前内存引擎**无法校验组内排序** | 入口强制 `sort(["symbol","ts"])`，显式 `tolerance` 与 `allow_exact_matches` |
| DuckDB `ASOF JOIN` | ON 须含排序键不等式，其余条件须为等值 | 无时间差上界时静默匹配任意久远历史行；在 ON 内写第二个不等式会被 Binder 拒绝 | 无修订表用 `ASOF LEFT JOIN` + `SELECT` 投影层 `CASE WHEN` 置空超期特征（保留左行供覆盖率门禁）；有修订表改用 `JOIN` + `QUALIFY row_number()` |
| Feast `get_historical_features` | 相对每行实体时间戳回溯，`TTL` 截断 | 默认不对 `created_timestamp` 做 `<= entity_ts` 过滤（放进回填前视）；本地 pandas 路径无分布式执行 | `created_timestamp_column` 必填且显式开 `filter_by_created_timestamp=True`（核对 store 支持矩阵）；大表走 DuckDB/Spark 离线存储 |

**Polars 的排序陷阱值得单独强调**，因为它违反"引擎会替我校验"的直觉。官方文档说明当前内存引擎在提供 `by` 时无法检查排序性，这意味着 `join_asof(..., by="symbol")` 在一张局部乱序的表上**不报错、返回错误行**。乱序的产生往往与业务无关：多进程写出、按分区拼接、`concat` 时未重排都会造成组内非单调。防线只能是算子级封装——所有 PIT Join 走同一个入口函数，函数内部先排序再 join，业务代码不允许直接调用 `join_asof`。

**DuckDB 的单不等式约束与双时态落地**。DuckDB 文档明确规定 `ASOF JOIN` 的 `ON` 子句只允许一个排序键不等式（其余条件必须为等值或 `IS NOT DISTINCT FROM`），在 `ON` 内写第二个 TTL 不等式会直接被 Binder 拒绝。因此对**无历史修订的只追加特征表**（`event_ts` 单调且 `knowledge_ts` 已知不晚于决策时刻），若要保留全部左表决策行以便下游覆盖率门禁统计缺失，须用 `ASOF LEFT JOIN` 并在 `SELECT` 投影层对超期行置 `NULL`（切忌对 `ASOF LEFT JOIN` 直接加 `WHERE d.decision_ts - f.event_ts <= TTL`，否则会静默丢弃匹配到过期特征的决策行；仅在需要内连接过滤语义时才使用 `ASOF JOIN ... WHERE`）：

```sql
-- 场景 A：无修订表（保留左表全部决策行，超期 TTL 在投影层置 NULL 供覆盖率门禁计数）
SELECT
  d.decision_id, d.symbol, d.decision_ts,
  CASE WHEN d.decision_ts - f.event_ts <= INTERVAL 90 DAY THEN f.val END AS feat_val
FROM decisions d
ASOF LEFT JOIN features f
  ON d.symbol = f.symbol
 AND d.decision_ts >= f.event_ts;

-- 场景 B：存在同 event_ts 多次修订 / 迟到回填的双时态表（精确实现第 1 节字典序公式）
FROM decisions d
JOIN features f
  ON d.symbol = f.symbol
 AND f.event_ts <= d.decision_ts
 AND f.knowledge_ts <= d.decision_ts
 AND d.decision_ts - f.event_ts <= INTERVAL 90 DAY
QUALIFY row_number() OVER (
  PARTITION BY d.decision_id
  ORDER BY f.event_ts DESC, f.knowledge_ts DESC
) = 1;
```

把这两类表混用单键 `ASOF JOIN` 是最隐蔽的线上虫洞：若直接用 `decision_ts >= f.knowledge_ts` 作 ASOF 键，今天补录一条 60 天前的旧 K 线（`knowledge_ts` 为今天、`event_ts` 为 60 天前）会压过昨天的正常特征，随后再被 `event_ts` TTL 滤掉，导致决策静默拿到 `NULL`。

**Feast 的 TTL 是行级的**。这是它与其他实现最实质的差异：`TTL` 相对 `entity_df` 每行的时间戳向前回溯，而不是相对"现在"。因此同一份 `entity_df` 无论今天跑还是三个月后跑，结果完全一致——这正是可复现性所要求的。但其默认本地 pandas 路径不提供分布式执行，高频或全市场回溯必须落到 DuckDB/Spark 等列式引擎，否则瓶颈会从正确性转移到可行性。

---

## 3. 调度 DAG：四类致命事故与硬防线

调度层的事故有一个共同特征：**它们都不在策略代码里，因此策略作者看不见**。

```mermaid
flowchart LR
    CAL["交易所官方日历 + IANA tzdata<br/>动态映射当日真实 UTC 触发点"] --> DAG["DAG 调度器<br/>分区键 (trade_date, session_id)"]
    RAW["上游原始层<br/>双时态 (event_ts, knowledge_ts)"] --> GATE{"数据就绪门禁<br/>分区完成标记 + 覆盖率达标<br/>且未超 Deadline"}
    DAG --> GATE
    GATE -->|"超时或残缺"| HALT["阻断本轮调仓 + P0 告警<br/>禁止静默回退昨日截面"]
    GATE -->|"就绪"| CALC["统一无状态特征算子<br/>严格 PIT ASOF JOIN + TTL"]
    CALC --> SNAP[("不可变版本化快照<br/>Parquet + feature_hash")]
    SNAP -->|"离线训练与回测"| RES["研究回测引擎"]
    SNAP -->|"在线推理"| PMS["组合优化与执行引擎"]
```

### 3.1 上游迟到导致静默读昨日截面

典型形态：DAG 在固定挂钟时间（例如开盘前 90 分钟）触发，而因子计算任务里写着 `WHERE dt = (SELECT MAX(dt) FROM features)`。当供应商当天迟到时，`MAX(dt)` 返回的仍是昨天，任务"成功"完成，策略在今日开盘重复交易昨日截面。

这条 SQL 之所以流行，是因为它在开发期永远正确。它的失效不是概率问题而是时间问题。防线是**把时间驱动换成数据驱动**：分区级就绪标记（`_SUCCESS` 文件或元数据表一行）+ 覆盖率契约（当日应有标的数、应有行数）+ 硬 Deadline。任一不满足即阻断并升级，**绝不回退到上一分区**——回退是最危险的动作，因为它把"数据没到"伪装成"数据到了"。

覆盖率门禁需要明确的量纲，例如 $\text{cov}(t) = \frac{\lvert\{i : \text{has\_feature}(i,t)\}\rvert}{N_{\text{expected}}(t)}$，分母必须来自当日交易日历与证券主数据（含当日停牌），而不是上一日的标的集合。阈值取经验区间（如 99% 以上放行、95%–99% 告警放行、低于 95% 阻断），具体值应结合策略对缺数的敏感度实测确定。

### 3.2 回填污染历史分区

修复一处上游 Bug 后重跑过去一年，若任务用 `OVERWRITE` 直接写回原分区，就会把"今天才拿到的退市名单、修订财报、新复权参数"写进历史日期。结果是**回测绩效随时间推移自行上涨**——因为每次回填都往过去注入了未来信息。

防线是分区不可变：回填写入新版本目录（`feature_version` 或 `run_id`），推理与回测通过版本指针读取。这样"某个历史日期到底有哪些版本"成为可查询的事实，而不是靠 git 提交时间猜。配套要求是研究与生产共用同一套算子库与版本哈希，否则"同一份特征"在两条链路上仍有细微差异，而这差异恰好只体现在实盘。

### 3.3 非幂等重试导致双写与重复发单

网络超时后调度器自动重试，是调度器最正确的行为，也是数据层最危险的输入。两类后果：特征表行数翻倍（若无主键约束则静默重复，聚合类特征直接翻倍），以及向下游推送两份调仓指令（若下游只按标的去重，则两次调仓被合并成一次双倍规模）。

防线是**幂等主键 + 原子可见性**：所有节点以 `(logical_date, market_session_id, run_version)` 为幂等键；数据写入走"临时路径写完再原子 rename/分区交换"，使"分区存在"与"分区完整"成为同一个事实；调仓信号必须携带确定性 `rebalance_id`（由输入快照哈希与逻辑日期派生），下游按该 ID 去重。派生式 ID 优于随机 UUID，因为重试与人工重跑会生成同一个 ID。

### 3.4 DST 切换与跨市场时差错位

Airflow 官方文档在 Time Zones 章节明确了三条调度机制：内部与数据库统一以 UTC 存储；固定 `timedelta(days=1)` 跨 DST 切换时会相对本地挂钟漂移 1 小时，而时区感知的 cron 跟随本地挂钟；且 pendulum 内置时区库可能滞后于系统 IANA `tzdata`。叠加通用 DST 历法事实——春季跳表日当天本地时区仅有 **23 个真实小时**（按 24 个本地小时分区等待汇总的 DAG 会永远等不到缺失的那 1 小时），秋季回拨日有 **25 个真实小时**（重复小时的本地分区键会被覆盖或丢弃）——这就是"为什么任务在三月某天提前一小时或无限挂起"的直接根因。

更隐蔽的一层是跨市场：美国与欧洲的 DST 切换日期并不相同，春秋两季各有约 1–3 周的错位窗口，期间两地开盘时刻的 UTC 差偏移 1 小时；亚洲主要市场不实行夏令时。因此**任何写死的 UTC 触发时刻（例如把美股开盘写成固定的 UTC 时间）每年至少有两次会错一小时**，而错一小时的调仓在有开盘竞价的市场里是完全不同的流动性环境。

防线三条，缺一不可：

1. **存储与调度 100% UTC**，本地时区只作为展示层。
2. **触发点由交易所官方日历动态映射**：把"该交易所本地 09:30"交给交易日历的 Timetable 计算当日真实 UTC，而不是配置里写死偏移。Airflow 同时提示其内置时区库与系统 IANA tzdata 可能版本不同步，容器镜像必须随系统更新 `tzdata`，否则日历库认为的切换日与实际不符。
3. **把 DST 切换做成可演练的事件**：在切换周前用历史日期回放一次完整 DAG，断言"触发时刻、分区数量、窗口边界"三项符合预期。这类演练的价值在于它能在无人值守的凌晨之前发现问题。

---

## 4. 陷阱与失效边界

1. **把 `ASOF JOIN` 当成"补齐特征"的通用工具**。它的语义是"取最近一条不晚于决策时刻的记录"，因此对**累积型特征**（如"过去 20 日收益"）必须在上游按事件窗口算好再落库，而不能靠 join 拼装。用 join 拼多行再聚合，等于在 join 结果上做了一次隐式的窗口定义，其边界随数据缺失而漂移。
2. **只用 `event_ts` 建分区**。按事件日期分区是自然的，但 PIT 查询的过滤键是 `knowledge_ts`，二者需要在同一张表上分别建索引/排序键，否则每次回溯都要全表扫描。分区键与过滤键的错配是 PIT 查询慢一个数量级的主因。
3. **`tolerance` 设得过大**。把 TTL 设成一年"以免丢数"，等价于取消了新鲜度约束。TTL 应由特征自身的更新频率决定（日频因子取数个交易日、财务数据取一个报告期加缓冲），并且**按特征而非按表**配置。
4. **用"分区存在"判断数据就绪**。生产里最常见的半成品是分区目录已创建、文件正在写入。就绪判定必须基于完成标记或可校验的行数/校验和，绝不能基于路径存在性。
5. **回填跑在生产读取路径上**。回填期间若版本指针未切换，推理可能读到正在写入的新版本。版本切换必须是原子的元数据操作，且回填默认写"不可见"的候选版本。
6. **时区感知 cron 与交易日历混用**。时区感知 cron 只解决"本地挂钟"，不解决"当天是否交易日、是否有半日市、是否有临时休市"。半日市的收盘提前会让依赖"收盘后 30 分钟"的任务落在盘后数据尚未生成的窗口上。
7. **把特征版本当作纯工程元数据**。版本必须进入模型训练记录与交易决策留痕，否则"这条信号由哪个版本的特征产生"无法回答，事故复盘时只能靠时间戳推测。
8. **适用边界**：本卡覆盖日频到分钟频的中低频链路。Tick 级与盘口级特征的同步问题（Watermark、迟到事件、快照冻结）属于[跨标的实时截面冻结](cross-sectional-realtime-snapshot-and-watermark.md)与[实时行情接入与交易日历](market-data-ingestion-lob-sync-and-trading-calendars.md)的范畴；入库前的内容级质量审计见[数据质量审计 SOP](../08-agent-workflows/data-quality-audit-sop.md)。本卡保证的是"时间语义无前视、链路可复现"，它无法修复上游数据本身错误——那需要内容审计，而不是时间约束。

---

## 关联卡片

- [时点数据 PIT、拆股分红复权与退市偏差](../03-backtesting-validation/point-in-time-and-corporate-actions.md)
- [跨标的实时截面冻结：Watermark、迟到事件与不可变决策快照](cross-sectional-realtime-snapshot-and-watermark.md)
- [实时行情接入、L2 订单簿重建、交易日历与特征同源工程](market-data-ingestion-lob-sync-and-trading-calendars.md)
- [多周期重采样因果契约、全球交易日历与时区/DST 工程防线](mtf-resampling-causality-trading-calendars-and-dst.md)
- [证券主数据与历史身份映射：PERMNO、FIGI、代码复用与双时态重放](security-master-and-historical-identifiers.md)
- [行情与因子数据入库前的 8 项质量审计 SOP](../08-agent-workflows/data-quality-audit-sop.md)
- [PMS 组合再平衡引擎：凸求解器契约、四级确定性降级阶梯与篮子原子预锁流水线](pms-portfolio-rebalance-engine-and-solver-fallback.md)
- [时序存储选型：Parquet / DuckDB / ClickHouse](timeseries-storage-parquet-duckdb-clickhouse.md)
