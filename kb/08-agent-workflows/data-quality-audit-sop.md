---
id: wf-data-quality-audit-sop
title: "行情与因子数据入库前的 8 项质量审计 SOP"
domain: 08-agent-workflows
subdomain: data-ops
kind: checklist
markets: [multi-asset, equities, crypto-perp, futures]
tags: [data-quality, sop, point-in-time, survivorship-bias, timestamp, pipeline]
evidence: practitioner
sources:
  - "stefan-jansen/machine-learning-for-trading (MIT): Market & Fundamental Data Cleaning / PIT Alignment"
  - "Carver, R. / pst-group/pysystemtrade (GPL-3.0): Price & Futures Roll Data Validation Checks"
updated: 2026-12-10
summary: "量化研发中 80% 的虚幻高夏普源自脏数据：行情与因子入库前必须完成时间戳单调性、前视泄露、复权与展期跳空、幸存者偏差、缺失值与极值刺点等 8 项自动化门禁审计。"
---

# 行情与因子数据入库前的 8 项质量审计 SOP

> **核心判断**：脏数据不会在回测时报错，只会安静地伪造出诱人的高夏普比率。**所有行情、基本面与另类数据在进入回测特征库或实盘缓存之前，必须先通过确定性自动化质量门禁**。

---

## 1. 入库前 8 项强制审计清单

- [ ] **1. 时区统一与时间戳单调性（UTC & Monotonicity）**：全部时间戳统一转换为 UTC 毫秒/纳秒整数；严格检查是否存在时间戳倒退、重复主键值或夏令时切换导致的 1 小时错位/重叠。
- [ ] **2. 时点可用性（Point-in-Time, PIT）与发布延迟校验**：财报、宏观数据、因子快照是否带有真实的 `as_of_time` / `release_timestamp`？严禁把事后修订（Restated）的财务数据或收盘后才公布的统计值对齐到盘中/开盘。
- [ ] **3. 幸存者偏差覆盖度（Survivorship Coverage）**：股票/加密合约池是否包含已退市、合并、破产或下架标的？下架前最后一根 K 线是否正确结算归零或按最后可成交价退出？
- [ ] **4. 复权、拆股与期货展期连续性（Corporate Actions & Roll）**：
  - 股票回测必须核对除权除息日价格跳空是否已正确复权；计算收益率与做下单名义价格映射时不可混用未复权与后复权口径。
  - 期货/永续换月必须验证展期调整（Back-Adjustment）是否产生虚假负价格或虚假跳空信号。
- [ ] **5. 异常刺点与零值/负值拦截（Spike & Sanity Filter）**：检查单根 K 线涨跌幅是否超过合理阈值（如无重大公告下偏离前后中位数 >10 倍 ATR）、成交量是否为负、High < Low 或 Close 超出 `[Low, High]` 区间。
- [ ] **6. 缺失区间与停牌/维护窗口标记（Gap & Halt Tagging）**：连续缺失超过 N 个周期时，必须显式打上 `is_missing` 或 `is_halted` 标记，**严禁不加区分地用未来值插值（Backward-Fill）**，前向填充（Forward-Fill）也必须设最大有效期上限。
- [ ] **7. 交易日历与开闭市对齐（Calendar Alignment）**：跨市场、跨资产合并数据时（如美股与加密 24/7 数据对齐），明确非交易时段不产生虚假信号与虚假零波动率填充。
- [ ] **8. 来源对账与哈希指纹留存（Cross-Source & Lineage）**：关键标的抽样比对第二数据源（如主交易所 vs 聚合行情源）的收盘价与成交量差异；记录每次入库的数据版本号与 Schema 哈希，确保回测可精确复现。

---

## 2. 自动化门禁阈值建议表

| 审计项 | 阻断级红线（Fail-Closed） | 告警级黄线（人工复核） |
|---|---|---|
| 时间戳单调性 | 任意重复主键或时间倒流 | 单次间隔超出常规周期但标注为休市 |
| 价格逻辑合法性 | `High < Low`、负成交量、收盘价越界 | 单根涨跌幅 `> 10x` 滚动 ATR |
| 缺失率与停牌 | 活跃交易时段连续缺失 `> 5` 根且无 `is_halted` 标记 | 边缘冷门标的偶发单根空洞 |
| 跨源对账偏差 | 抽样收盘价偏差 `> 0.5%` 或成交量偏差 `> 20%` | 毫秒级聚合口径引起的微小偏差 |

---

## 3. 入库流水线执行顺序（不可颠倒）

1. **原始落地（Raw Immutable Landing）**：保留交易所/数据源原始报文与拉取时间戳，禁止原地覆盖。
2. **契约与脏点清洗（Sanitize）**：执行上述 8 项检查，拦截异常刺点与缺失黑洞。
3. **版本固化（Snapshot & Hash）**：生成只读特征输入表并写入版本清单，供回测与实盘共享。

---

## 4. 常见反面误区（Anti-Patterns）

1. **全表 `bfill()`（向后填充）修补缺失值**：这是最隐蔽的前视泄露，直接把未来价格抄进历史缺失位置。
2. **用全样本均值/标准差做归一化（Look-Ahead Scaling）**：在划分训练/测试集之前对整张表做 `StandardScaler`，把未来分布均值泄露给历史样本。
3. **忽略交易所接口返回“当前最新 K 线尚未收盘”**：实盘拉取 K 线时若未剔除 `is_closed == False` 的进行中 K 线，会导致盘中信号频繁闪烁且回测与实盘完全不一致。
4. **把“退市/下架标的缺失”直接 `dropna()` 过滤**：直接丢弃生命周期结束的标的，会系统性高估动量与小盘股策略的历史表现。
5. **混用不同数据源的时区或夏令时规则**：美股冬夏令时切换（UTC-5 vs UTC-4）若未统一转 UTC 时间戳，会导致连续数周信号错位一小时。
6. **未校验衍生品资金费率与分红现金流口径**：回测永续合约或高股息股票时遗漏资金费率/股息调整，会使多空对比基准系统性失真。

---

## 关联卡片

- [12 个常见回测陷阱](../03-backtesting-validation/twelve-backtest-pitfalls.md)
- [数据源与券商接口选型](../06-research-systems/data-sources-and-brokers.md)
- [量化模型 MLOps 治理：数据版本、漂移监控与退役](mlops-governance-for-trading.md)
- [回测前检查清单](../03-backtesting-validation/preflight-checklist.md)
