---
id: exec-us-equities-23-5-overnight-market-structure
title: "美股 23/5 隔夜交易微结构：五家 NMS 交易所时段、隔夜 LULD、SIP/TRF 滚动与订单类型边界"
domain: 04-execution-microstructure
subdomain: us-equities-rules
kind: concept
markets: [equities, etf]
tags: [overnight-trading, us-equities, luld, rule-611, sip, finra-trf, 23-5, blue-ocean-ats, order-types, market-structure]
evidence: practitioner
sources:
  - "Databento Blog (2026-11-23), Upcoming changes to support 23/5 US equities trading, https://databento.com/blog/23-5-trading-changes-2026-11"
  - "Databento Blog (2026-11-16), 23/5 trading in US equities: What you need to know, https://databento.com/blog/us-equities-overnight-trading"
updated: 2026-12-19
summary: "截至 2026-12-06，五家 NMS 交易所（Nasdaq、NYSE Arca、Cboe EDGX、MEMX、24X）已进入 23/5 隔夜体系（Databento 原口径四家首日、24X 具 2027-01-24 后备条款）；静态 ±20% LULD、无 Rule 611、无市价单与竞价单。"
---

# 美股 23/5 隔夜交易微结构：五家 NMS 交易所时段、隔夜 LULD、SIP/TRF 滚动与订单类型边界

> **核心判断**：23/5 不是把 9:30 AM–4:00 PM 的规则简单拉长——隔夜时段**没有跨场所最优价保护（Rule 611 只覆盖 9:30 AM–4:00 PM）**、不接受市价单与开盘竞价单（pegged 单依各所规则：Nasdaq/Arca 禁止，EDGX/MEMX 允许带限价 pegged 单）且没有 9:00 PM 开盘竞价、采用不触发 limit state 的**静态 ±20% LULD 带**，并叠加 SIP 9:00 PM 与 FINRA TRF 8:00 PM 两套不同滚动时点；同时 Blue Ocean 等 ATS 在交易所 8–9 PM 暂停期继续撮合，使官方合并行情在隔夜天然不完整。

---

## 1. 时段结构与上线时间线

23/5 模式把原来分离的盘前、常规、盘后并入更长的交易周：交易周从周日 9:00 PM ET 开始，到周五 8:00 PM ET 结束，每个工作日 8:00 PM–9:00 PM ET 暂停一小时。

| 时段 | 美东时间（ET） | 关键含义 |
| :--- | :--- | :--- |
| Overnight | 9:00 PM – 4:00 AM | 新增隔夜时段；无 9:00 PM 开盘竞价 |
| Pre-market | 4:00 AM – 9:30 AM | 首个竞价在 4:00 AM |
| Regular | 9:30 AM – 4:00 PM | 现有开盘/收盘竞价与 Rule 611 覆盖区间 |
| After-hours | 4:00 PM – 8:00 PM | 延长至 8:00 PM |
| Pause | 8:00 PM – 9:00 PM | 交易所与 SIP 夜间暂停；ATS 可继续交易 |

关键时间节点（间隔按原文日期整理）：

- 2024-11-27：SEC 批准 24X National Exchange，为首家按 23/5 设计的交易所。
- 2025-02-03 至 2025-03-07：NYSE Arca 获批延长交易时段；Cboe 与 Nasdaq 公布 24x5 计划。
- 2026-04-10：SEC 批准 Nasdaq 隔夜时段；2026-05-21 批准 NYSE Arca 隔夜时段；2026-05-29 批准 Cboe EDGX 隔夜时段。
- 2026-06-26 至 2026-06-29：SEC 批准 23 小时 SIP 时间表；DTCC 旗下 NSCC 按 24x5 运行。
- 2026-08-05：隔夜价格带规则获批；2026-09-09：SEC 批准 MEMX 隔夜时段。
- 2026-12-06：截至该日，五家 NMS 交易所（Nasdaq、NYSE Arca、Cboe EDGX、MEMX、24X）已按公告/升级安排进入 23/5 隔夜交易体系（其中 Databento 2026-11 博文原口径为四家首日上线、24X 具备 2027-01-24 条件后备条款）；CTA 与 UTP SIP、交易所与 FINRA 交易报告同步按 23/5 上线。
- 2027-01-24：若 SIP 错过 2026-12-06 上线，24X 可自该日起先交易隔夜，并须免费实时公布隔夜价格、延迟向 tape 报告，直至合并行情上线或最迟 2027-07-02。
- 2027 年初（预期）：SEC 对 2026 年 6 月提出的全面废止 Rule 611 方案作出决定。

> 口径差异：Databento 2026-11-23 公告称 2026-12-06「四家美股交易所」开始 23/5（对应五套数据集：Nasdaq、NYSE Arca、Cboe EDGX、MEMX 的四个交易所主体）；截至 2026-12-06，五家 NMS 交易所（Nasdaq、NYSE Arca、Cboe EDGX、MEMX、24X）已按公告/升级安排进入 23/5 隔夜交易体系（其中 Databento 2026-11 博文原口径为四家首日上线、24X 具备 2027-01-24 条件后备条款）。隔夜规则总览文章把 Nasdaq、NYSE Arca、Cboe EDGX、MEMX 与 24X 并列为五家 NMS 隔夜场所，其中 24X 依托 MEMX 技术、2025 年 10 月已先运行日间时段。

---

## 2. 五家 NMS 场所与 Blue Ocean ATS 的隔夜规则差异

| 场所 | 隔夜时段与竞价安排 | 订单类型与关键约束 | 4:00 AM 处理 |
| :--- | :--- | :--- | :--- |
| Nasdaq | Night Session 9:00 PM–4:00 AM；无 9:00 PM 开盘竞价；9:30 AM/4:00 PM 竞价不变；PSX 与 Nasdaq Texas 不参与首轮 | 拒绝市价单、pegged 单、MOO/MOC/LOC 等竞价单及 M-ELO、Discretion；限价保护拒绝偏离参考价超过 10% 或 \$0.50 中较大者的限价单；需独立 Night Session 端口 | 4:00 AM 未成交的隔夜单被撤销，不顺延进日间（Nasdaq 实际交易公告口径（Trader Alert #2026-72 / GTH FAQ，据多家公开转述）为撮合至 3:55 AM ET、3:55 AM 全撤未成交夜单、4:00 AM 重开输入，存在 5 分钟空窗；注：该时点仍可能调整）；公司行动停牌代码 M1，8:00 AM 通过竞价恢复 |
| NYSE Arca | Overnight 9:00 PM–4:00 AM；Early 4:00–9:30 AM；Core 9:30 AM–4:00 PM；Late 4:00–8:00 PM；无 9:00 PM 开盘竞价，当日首个竞价在 4:00 AM | 隔夜拒绝市价单、Pegged 单、MOO、MOC、LOC、Primary Only 与 Directed 订单；穿带订单拒单 | 依 NYSE Arca RM-26-08 / NYSE Pillar 文档：订单须声明 `TradingSessionID`（0–7）并在声明时段内有效（仅标隔夜的订单 4:00 AM 失效，标跨时段者延续至 Early/Core/Late）；挂单默认重设至带价并重排；作为美股 ETF 最大上市场所，其公司行动停牌对 ETF 影响显著 |
| Cboe EDGX | Overnight Trading Session 9:00 PM–4:00 AM；8:55 PM 起接受订单排队，9:00 PM 直接开始交易，无开盘竞价；BZX、BYX、EDGA 维持原时段 | 沿用早期时段规则；支持 IOC、FOK、DAY、GTC、GTX、GTD；pegged 单须带限价；非清算会员须先提交单独的隔夜 Clearing Letter of Guarantee | 按其早期时段与 TIF 规则处理；市场数据协议与时间戳字段已扩展 |
| MEMX | Overnight 9:00 PM–4:00 AM；无盘前排队，9:00 PM 起直接接受并撮合 | 接受限价单与带明确限价的 pegged 单；沿用现有连接、MEMO 端口与风控；可路由至其他交易所隔夜场，另有阻止隔夜成交的设置 | **不自动撤单**：隔夜录入的 DAY 单可留在簿上穿过盘前与常规时段，至 4:00 PM 到期 |
| 24X National Exchange | 首家获批 23/5 的交易所（2024-11）；按 MEMX 技术运行；2027-01-24 为 SIP 缺位时的隔夜后备启动日 | 若 SIP 未按时上线，须免费实时发布隔夜价格并延迟报送成交；最迟至 2027-07-02 或合并行情上线 | 依其规则执行；过渡期安排受 SEC 临时豁免约束 |

**Blue Ocean ATS 与并行 ATS 市场**：Blue Ocean ATS 自 2021 年起运行 Blue Ocean Session（周日–周四 8:00 PM–4:00 AM ET），只接受在会话结束时到期的限价单，并拒绝偏离参考价（7:30 PM 的最后交易所成交价）超过 20% 的订单；成交经 FINRA 交易报告设施上报并由 NSCC 清算。2026 年初其处理了约 **90%** 的隔夜成交量，其余多数由 Bruce ATS（PEAK6）与 MOON ATS（OTC Markets）分享，Interactive Brokers 另有 IBKR Eos。与 NMS 交易所不同，这些 ATS 在 8:00–9:00 PM ET 暂停期继续交易，而 SIP 在该小时不发布实时合并成交与报价（仅 9:00 PM 前发布会话开始消息）。

---

## 3. 隔夜制度断层：Rule 611、静态 LULD 与稀薄流动性

### 3.1 无跨所最优价保护与替代约束

- **Rule 611（Order Protection Rule）只在 9:30 AM–4:00 PM 生效**：隔夜时段某场所的成交可以**穿越**另一场所更优的挂牌价（trade-through）而成交，官方规则本身不提供跨所最优价保证；FINRA Rule 5310 的最佳执行义务在延长时段继续适用，但属于经纪商行为义务而非撮合层的硬性价格保护。
- 2026 年 6 月 SEC 已提出全面废止 Rule 611 的提案，最终决定预计在 2027 年初；若废止，常规时段的跨所保护也将重构，隔夜与日间的制度差异可能迁移。

### 3.2 隔夜静态 ±20% LULD 价格带

隔夜价格带由**主要上市交易所**按与日间不同的方法计算，有两个参考价：官方收盘价与截至 7:30 PM ET 的合并最后整手成交价（均按公司行动调整）。设较高、较低参考价分别为 $r_{\text{hi}}$ 与 $r_{\text{lo}}$，上带位于 $r_{\text{hi}}$ 上方 20%、下带位于 $r_{\text{lo}}$ 下方 20%，同时受最低偏移 $m$ 约束（单位：美元）：

$$
m=\begin{cases}1, & c_{\text{close}}<1\\ 3, & c_{\text{close}}\ge 1\end{cases}
$$

其中 $c_{\text{close}}$ 为官方收盘价。算例核验：收盘 0.50 美元时 20% 幅度为 0.10 美元，小于 1 美元最低偏移；收盘 10 美元时 20% 为 2 美元，小于 3 美元下限；收盘 100 美元时 20% 为 20 美元，此时百分比幅度超过 3 美元下限。对杠杆 ETP，百分比与最低美元偏移都按杠杆倍数 $\lambda$ 同步缩放：对收盘价 $\ge$ 1 美元的 3 倍杠杆 ETP 为 ±60% 与 \$9；若收盘价 $<$ 1 美元，基础偏移为 \$1，3 倍缩放后为 \$3（而非沿用 20% 与 3 美元）。

隔夜带是**静态**的：不触发 limit state，也不触发通常的 5 分钟暂停；交易中心只需阻止价格带之外的成交与显示报价。UTP SIP 自 2026-12-06 起已新增两个 LULD 指示符：**G** 表示隔夜价格带更新，**H** 表示将价格带归零。

### 3.3 流动性体量

2026 年 8 月隔夜交易仅约占美国股票成交量的 **0.9%**，但较上年同期增长 **359%**；成交量最高的十只股票占隔夜总量的 **43%**。官方收盘价仍在 4:00 PM 设定，指数与基金估值锚点不变。

---

## 4. SIP、FINRA TRF 与成交/统计语义

| 系统 | 滚动时点 | 隔夜数据语义与工程影响 |
| :--- | :--- | :--- |
| CTA/UTP SIP | 9:00 PM ET | 新交易日自 9:00 PM 开始；9:00 PM–午夜成交归属下一交易日 trade date，但保留真实成交时间戳 |
| FINRA TRF | 8:00 PM ET | 比 SIP 早一小时；8:00–9:00 PM 成交归属下一交易日 |
| FINRA TRF 报告 | 23/5 运行 | 一般要求成交后 10 秒内报告；前一时段成交、撤单与更正可通过 Prior Day 消息到达；仍有临时豁免允许部分合格隔夜成交延迟报告 |
| 熔断与 SSR | 跨会话延续 | 未解除的监管停牌与卖空限制跨交易时段延续；SIP 在 8:55 PM 重发继承状态，系统不得在 4:00 AM 或 9:30 AM 重置 |
| 成交条件与统计 | 隔夜成交 | 一般以 Form T（晚报或乱序为 Form U）报告；计入合并成交量，但**不更新**合并最后成交价与日内最高/最低统计 |

官方收盘价继续在常规时段一般于 4:00 PM 确定。由于 SIP 在 8–9 PM 暂停期不发布实时合并行情，要获得完整隔夜实时视图仍需 Blue Ocean 等 ATS 的专有行情源，以及覆盖 8–9 PM 的原始包或归一化数据。

---

## 5. 数据商归一化与 Schema 破坏性变更（2026-11 文章时点口径）

以下为 Databento 2026-11-23 公告的厂商迁移口径，属于**数据归一化与历史修复说明**，不是交易所规则本体；其中变更 2、3、5 追溯适用于完整历史。

| 影响数据集 | 变更 | 破坏性/兼容性要点 |
| :--- | :--- | :--- |
| XNAS.ITCH、XNAS.BASIC、ARCX.PILLAR、EDGX.PITCH、MEMX.MEMOIR | 新增隔夜时段覆盖 | 交易日从 ET 前一日历日开始；例：2026-12-08 交易日自 ET 2026-12-07 9:00 PM 起，UTC 区间为 2026-12-08T02:00 至 2026-12-09T01:00 |
| ARCX.PILLAR、EDGX.PITCH、MEMX.MEMOIR | 延长盘后覆盖 | 旧口径在 00:00 UTC（= 7:00 PM EST）截止，EST 期间缺失盘后最后一小时 7:00–8:00 PM ET（00:00–01:00 UTC），更新后每个 UTC 日期以该小时开头；周五盘后也会在 EST 跨 UTC 午夜而出现在 UTC 周六 |
| ARCX.PILLAR、EDGX.PITCH、MEMX.MEMOIR | 00:00 UTC 午夜快照 | MBO、definition、status 模式在请求区间含 00:00 UTC 时自动返回快照；EST 期间周二至周六、EDT 期间周二至周五可用 |
| XNAS.ITCH | 底层源切换为 Nasdaq TotalView Plus | 数据集 ID、schema、publisher 与字段不变；TotalView Plus 虽含其他 Nasdaq 运营交易所，但 XNAS.ITCH 仍只覆盖 The Nasdaq Stock Market；授权与套餐不变 |
| XNAS.BASIC | 成交用 Nasdaq Last Sale Plus 5.0，报价用 Nasdaq Basic Plus | 同上保持 ID/schema/字段；Nasdaq 表示不打算对延长时段数据额外收费（待 SEC 批准）；隔夜与日间 stock locate code 可能不同，`raw_instrument_id` 含 locate code，建议改用 `instrument_id` 识别标的 |
| ARCX.PILLAR（历史归一化修复） | 非显示成交与 Cross 成交的 `order_id` | 重新生成（修复后）数据在 `order_id` 中携带 TradeID/CrossID，旧数据不带 |
| ARCX.PILLAR（历史归一化修复） | **Breaking**：MBP-1 中成交不再作为独立记录 | 旧口径产生「成交记录 + 撤单记录」，新口径只有撤单；依赖 MBP-1 记录数或序列的应用必须先在预览环境对账 |
| MEMX.MEMOIR（历史归一化修复） | status schema 的 `is_trading` | 开盘前 pre-open 阶段不再把 `is_trading` 置位 |

发布时间表：2026-11-23 起 ARCX.PILLAR、EDGX.PITCH、MEMX.MEMOIR 的历史修订数据在预览环境开放测试，截至 2026-12-06 已生产上线并关闭预览（五家 NMS 交易所（Nasdaq、NYSE Arca、Cboe EDGX、MEMX、24X）已按公告/升级安排进入 23/5 隔夜交易体系；其中 Databento 2026-11 博文原口径为四家首日上线、24X 具备 2027-01-24 条件后备条款）；XNAS.ITCH 的同类历史修订已于 2026-10-31 引入，XNAS.BASIC 计划于 2027 年初跟进，因此 Nasdaq 数据集不在该预览环境内。

---

## 失效方式与边界风险

- **把隔夜成交当作有 Rule 611 兜底的连续价格**：隔夜时段完全没有跨所 trade-through 保护，回测若套用常规时段「合并 NBBO 保证最优价」假设，会系统性低估成交价穿越更优异地报价的概率。
- **忽略各所 4:00 AM 处理规则不对称**：Nasdaq 夜单实际按公告撮合至 3:55 AM、3:55 AM 全撤未成交夜单并于 4:00 AM 重开输入（存在 5 分钟空窗），MEMX 的 DAY 单却可留在簿上穿过盘前与常规时段至 4:00 PM；同一策略迁移场所时若默认「4 AM 全部清零」，会产生虚假挂单与错误库存。
- **忽略无开盘竞价与订单类型限制**：9:00 PM 没有开盘竞价，Nasdaq 与 NYSE Arca 隔夜拒绝市价单与 pegged 单，EDGX/MEMX 的 pegged 单必须带限价；依赖开盘集合竞价成交或市价单直穿的逻辑在隔夜无法复现。
- **把静态 LULD 当成日间动态带**：隔夜带不触发 limit state 或 5 分钟暂停，且只按收盘价与 7:30 PM 两个静态参考价设定；低股价股票受 1 美元最低偏移、杠杆 ETP 受 $\lambda$ 倍缩放影响，不能直接沿用日间带参数。
- **忽略 SIP 9 PM 与 TRF 8 PM 的时点错位**：任何以日期为键的 ETL、持仓归属或日更聚合，在 8–9 PM 与 9 PM–午夜会出现 trade date 与 UTC 日期错位；未处理 Prior Day 消息还会把跨会话更正错配到当日。
- **在 4:00 AM/9:30 AM 重置熔断或 SSR**：SIP 在 8:55 PM 重发继承状态，擅自重置会让隔夜卖空限制或停牌风控失效。
- **用 Form T/U 成交更新 last sale 或日内高低**：隔夜成交计入合并成交量但不更新合并最后成交价与日内高低，把其混入常规价量统计会污染参考价与波动率估计。
- **忽略 8–9 PM 暂停期的 ATS 交易**：SIP 不发布该小时实时合并行情，只用 SIP 会漏掉 Blue Ocean 等 ATS 在暂停期的成交；同时 24X 的 2027-01-24 后备启动与延迟报送安排意味着「合并行情已完整覆盖隔夜」在过渡期也不成立。
- **按旧数据口径写死 MBP-1 序列**：ARCX.PILLAR 移除独立成交记录的 Breaking 变更会改变 MBP-1 记录序列；`raw_instrument_id` 的 stock locate code 隔夜/日间可能不同；MEMX `is_trading` 语义变化都会让基于旧 schema 的回放或特征失效，须在预览期按数据集独立校验。
- **制度与流动性外推风险**：2026 年 8 月隔夜量仅约 0.9%、前十只股票占 43%，且没有任何机构被强制交易隔夜；把 23/5 上线等同于隔夜流动性充足或把当前规则当作稳态，都超出原文可核验范围。

---

## 关联卡片

- [链上 MEV 供应链、订单流拍卖与扩容边界](mev-supply-chain-ofa-and-scaling-limits.md)
- [链上排序隐私与延迟极限：FCFS、FHE 与 TEE](onchain-ordering-fcfs-fhe-tee.md)
- [Pro-Rata 撮合、超额挂单博弈与一跳市场队列控制](pro-rata-matching-overquoting-and-queue-games.md)
- [自成交预防（STP/SMP）与洗售合规](self-trade-prevention-stp-smp-and-wash-trade-compliance.md)
- [高频回测中的概率队列位置与双边延迟建模](queue-position-and-latency-modeling.md)
- [延迟套利竞赛与市场设计](latency-arbitrage-races-and-market-design.md)
- [美股账户保证金、结算与 LULD 规则](us-equities-account-margin-settlement-and-luld-rules.md)
- [美股订单路由、Wholesaler 内部化与 PFOF](us-equity-order-routing-pfof-and-internalization.md)
- [收盘集合竞价、Nasdaq Cross 与失衡单](closing-auction-nasdaq-cross-imbalance.md)
- [限价订单簿 LOB 机制、队列优先规则与微价格](lob-queue-priority-and-microprice.md)
- [L3/MBO 原生冰山检测、合成冰山删失与价位被动吸收](l3-mbo-iceberg-detection-and-passive-absorption.md)
