---
id: sys-security-master-and-historical-identifiers
title: "证券主数据与历史身份映射：PERMNO、FIGI、代码复用与双时态重放"
domain: 06-research-systems
subdomain: data-engineering
kind: architecture
markets: [equities, futures, crypto-spot, crypto-perp, multi-asset]
tags: [security-master, permno, figi, cusip, ticker-reuse, symbology, bitemporal, point-in-time]
evidence: practitioner
sources:
  - "CRSP (Center for Research in Security Prices) identifier schema: PERMNO, PERMCO, STOCKNAMES (namedt/nameenddt), and CRSP-Compustat Merged (CCM) LINKDT/LINKENDDT"
  - "Bloomberg OpenFIGI standard (Share Class / Composite / Exchange Listing permanent FIGI identifiers)"
updated: 2026-12-12
summary: "Ticker 会退市复用、CUSIP/ISIN 会随公司行动变更，直接按代码拼接行情与基本面必然污染时间线；必须以永久内部主键（PERMNO/FIGI/自建 sec_id）配生效区间表构建时点证券主数据。"
---

# 证券主数据与历史身份映射：PERMNO、FIGI、代码复用与双时态重放

> **核心判断**：复权解决的是“同一只证券的价格连续性”，而 **证券主数据**（Security Master）解决的是更底层的问题——“**历史上某一天叫 `ABC` 的合约，今天到底是谁**”。用裸 Ticker 或裸 CUSIP 跨表关联行情、财报与另类数据，是多年多资产回测中最隐蔽、最难事后察觉的数据污染源之一。

---

## 1. 主流证券标识符生命周期对照

| 标识符 | 覆盖与颁发方 | 永久性 | 复用 / 变更风险 | 典型用途 |
| :--- | :--- | :--- | :--- | :--- |
| **CRSP `PERMNO`** | 美股单只证券（CRSP） | **永久（Issue 级）** | **永不复用**；更名、换代码、合并前均保持不变 | 学术研究与美股历史回测基准 |
| **CRSP `PERMCO`** | 美股发行人（CRSP） | **永久（公司级）** | **永不复用**；可聚合同一公司多类普通股（多个 PERMNO） | 公司级敞口聚合与多类股映射 |
| **OpenFIGI（`FIGI`）** | 全球多资产（Bloomberg 开源标准） | **永久（分 Share Class / Composite / Listing 三层）** | **永不复用**；免费开放跨交易所映射 | 现代独立量化多源跨市场主数据锚点 |
| **`CUSIP`（9 位）** | 北美证券 | **时点有效（Point-in-Time）** | 一般不给无关公司，但**并购、更名、拆并结构调整时会变更** | 清算结算、跨供应商时点对齐 |
| **`ISIN`（12 位）** | 全球证券 | **时点有效** | 证券基础条款或结构重大变更时重新分配 | 全球清算与监管报送 |
| **`Ticker` / 交易对名** | 单一交易所短码 | **高度易变** | **频繁复用**：旧公司退市后数年常被分配给完全无关的新上市公司 | 人类盘面显示、实时行情订阅（**严禁作数据库主键**） |

---

## 2. 故障反例：裸 Ticker 关联制造的“幽灵时间线”

1. **美股代码复用污染**：设老公司 A 使用代码 `XYZ` 交易至 `2018-06-30` 破产退市（收盘归零）；`2021-03-15` 新公司 B 以同一代码 `XYZ` IPO 上市。若回测库以 `(ticker, date)` 作为主键，在 `2021-03-15` 计算 252 日动量或读取财报滞后值时，窗口会直接跨过退市缺口把公司 A 的历史价格拼接到公司 B 头上，或者用今日代码表回查历史财报导致公司 B 继承公司 A 的资产负债表。
2. **加密交易对更名与合约换标**：交易所下架旧币后重用同名/相近符号（或同一交易对在永续合约上经历 `1000x` 面值拆合、品牌重塑换币），若系统仅按字符串 `symbol` 存储 K 线，合并后会在切换瞬间制造虚假 `-99.9%` 或 `+1000x` 收益跳变。
3. **跨源 Link 区间越界**：在 CRSP 行情与 Compustat 财报合并（CCM）中，即使使用 `GVKEY` 与 `PERMNO`，若忽略 `LINKDT <= as_of_date <= LINKENDDT` 有效区间直接按 ID 等值 Join，也会在并购重组前后把母子公司财报错误挂到同一段行情上。

---

## 3. 最小双时态 Security Master 数据模型（DuckDB / SQL）

个人与小团队无需重型商业主数据系统，仅需在 Parquet / DuckDB 中维护两张核心表即可彻底根治身份漂移：

```sql
-- 1. 永久主表：内部不可变代理主键 sec_id（可选绑定 FIGI / PERMNO）
CREATE TABLE security_master (
    sec_id         BIGINT PRIMARY KEY,
    asset_class    VARCHAR NOT NULL,   -- equity | future | crypto_spot | crypto_perp
    figi_share     VARCHAR,            -- OpenFIGI Share Class 级永久标识
    permno         INTEGER,            -- CRSP PERMNO（美股）
    listed_date    DATE,
    delisted_date  DATE,
    delist_reason  VARCHAR
);

-- 2. 符号生效区间表：禁止覆写历史行，改名/复用一律截断旧行 valid_to 并追加新行
CREATE TABLE symbol_history (
    sec_id         BIGINT NOT NULL,
    venue          VARCHAR NOT NULL,   -- NASDAQ | NYSE | BINANCE_PERP ...
    raw_symbol     VARCHAR NOT NULL,   -- 当时使用的 Ticker / CUSIP / 交易对
    id_type        VARCHAR NOT NULL,   -- ticker | cusip | isin | venue_symbol
    valid_from     TIMESTAMP NOT NULL,
    valid_to       TIMESTAMP NOT NULL, -- 生效中记为 '9999-12-31 00:00:00'
    recorded_at    TIMESTAMP NOT NULL  -- 录入时间（支持双时态回放）
);

-- 3. 严格时点区间 Join（把原始行情流安全解析到永久 sec_id）
SELECT q.trade_ts, h.sec_id, q.venue, q.raw_symbol, q.close
FROM raw_quotes q
JOIN symbol_history h
  ON q.venue = h.venue
 AND h.id_type = 'venue_symbol'
 AND q.raw_symbol = h.raw_symbol
 AND q.trade_ts >= h.valid_from
 AND q.trade_ts <  h.valid_to;
```

---

## 4. 四项跨源映射冲突与重放门禁（上线必检）

1. **区间零重叠断言（Unique Resolution）**：对任意 `(venue, id_type, raw_symbol)`，任意两条指向不同 `sec_id` 的历史记录其 `[valid_from, valid_to)` 区间**严禁重叠**；一旦 SQL 检测到 `1-to-N` 命中立即 fail-closed 中断 ETL；
2. **未映射符号拒收（No Silent Drop）**：原始行情、成交或财报流中出现主数据表未登记的 `raw_symbol` 时，直接落入隔离表告警，绝不静默丢弃（静默丢弃正是退市股与新上市股消失的常见根源）；
3. **退市日硬截断**：行情表与持仓估值表在 `delisted_date` 之后严禁继续 `ffill` 最后收盘价，须按真实退市返还/清算价结清（配合[PIT 与公司行动卡](../03-backtesting-validation/point-in-time-and-corporate-actions.md)）；
4. **双时态历史重放**：对需要追溯监管或复现历史实盘决策的系统，保留 `recorded_at`（系统知晓时间），使回测既能按“当时有效代码”查，也能按“当时已知映射”重放。

---

## 5. 失效方式与反面证据

1. **用“今日静态映射表”反推十年历史**：许多免费脚本在初始化时调用一次 OpenFIGI 或券商 API 拉取当前 `ticker -> FIGI` 对照表并套用到过去 10 年数据——这等价于把今天复用的新代码错误映射给历史退市公司，比不映射更具欺骗性；
2. **把公司级 ID 与证券级 ID 混用**：如把 `PERMCO` 或公司名当作单只股票主键，会把同一公司的 A/B 类股（如 `GOOG` vs `GOOGL`）或优先股行情混叠在一起；
3. **只做股票主数据、忽略期货连续合约与加密合约规格变更**：期货换月（Roll）与加密合约乘数变更（如 `PEPE` vs `1000PEPE`）同样属于主数据身份切换，必须独立版本化记录合约乘数 `contract_multiplier` 与换月日历；
4. **过早自研全市场主数据爬虫**：个人/小团队在美股优先直接购买含退市与历史映射表的 PIT 数据源（如带 `FIGI`/`PERMNO` 的供应商），只把自建重心放在上述 4 条冲突断言与内部代理主键持久化上。

---

## 关联卡片

- [时点数据（PIT）、公司行动与复权陷阱](../03-backtesting-validation/point-in-time-and-corporate-actions.md)
- [时序存储架构：Parquet、DuckDB 与 ClickHouse](timeseries-storage-parquet-duckdb-clickhouse.md)
- [另类数据、NLP 情绪与实体消歧](alternative-data-and-nlp-sentiment.md)
- [量化数据质量审计 8 项标准 SOP](../08-agent-workflows/data-quality-audit-sop.md)
