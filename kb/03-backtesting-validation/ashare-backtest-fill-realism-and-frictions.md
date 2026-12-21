---
id: bt-ashare-backtest-fill-realism-and-frictions
title: "A 股回测撮合真实度：T+1、分板涨跌停、集合竞价不可撤、填充 K 线与法定费率"
domain: 03-backtesting-validation
subdomain: engine-realism
kind: pitfall
markets: [equities, china-a]
tags: [backtesting, a-share, t-plus-1, price-limit, bse, fill-simulation, stamp-duty, suspension, slippage, engine-realism]
evidence: practitioner
sources:
  - "上海证券交易所、深圳证券交易所、北京证券交易所交易规则：分板涨跌幅、交易时段与不可撤单窗口、T+1、北交所申报数量与价格笼子（规则截至 2026-01，以交易所现行原文为准）"
  - "印花税自 2023-08-28 起减半至 0.05%（卖出单边）与中国证券登记结算有限责任公司过户费 0.001%（双边）公开口径"
  - "vnpy/vnpy_xt (MIT, v1.4.7) 源码审计：vnpy_xt/xt_datafeed.py::query_tick_history、get_local_data（fill_data、front_ratio、时间戳与日线丢弃逻辑）；公开 xtquant SDK（get_market_data、get_financial_data、is_suspended_stock、UpStopPrice / DownStopPrice 字段）"
  - "microsoft/qlib (MIT) — qlib/contrib/data/handler.py 缺省标签 Ref($close,-2)/Ref($close,-1)-1"
  - "上交所、深交所《可转换公司债券交易实施细则》（2022-08-01 起施行）：T+0、免印花税、上市首日连续竞价 -43.3% / +57.3% 有效申报范围及次日起 ±20% 涨跌幅"
updated: 2026-12-13
summary: "A 股回测失真来自在填充 K 线、涨跌停封板与价格笼子外成交，以及当日买入当日卖出、按报告期使用财报和超低佣金零滑点；修复顺序是可交易性掩码 → 时点对齐 → T+1 状态机与费率，最后才是信号。"
---

# A 股回测撮合真实度：T+1、分板涨跌停、集合竞价不可撤、填充 K 线与法定费率

> **核心判断**：A 股回测失真主要来自三类"现实中不可能发生的成交"——在停牌填充 K 线上成交、在涨跌停封板或价格笼子外成交、在当日买入当日卖出；再加上把按报告期的财务数据和超低佣金零滑点当作默认口径。修复顺序应当是：**可交易性掩码 → 时点对齐 → T+1 状态机与费率 → 最后才是信号**。先修撮合再调信号，否则所有参数都在拟合失真。

---

## 1. 交易规则速查（回测撮合必须实现的约束）

| 规则 | 内容 | 对撮合模型的要求 |
| :--- | :--- | :--- |
| 涨跌幅限制 | 主板 **±10%**；创业板 / 科创板 **±20%**；北交所 **±30%**；主板风险警示（ST）股票 **±5%** | 按标的所属板块与状态取阈值；北交所新股上市首日不设涨跌幅，盘中 30%、60% 两档临时停牌 |
| 涨跌停价 | 以前收盘价为基准按比例计算，四舍五入到 0.01 元 | 优先使用交易所公布的涨跌停价（如 `UpStopPrice` / `DownStopPrice` 字段），不要用浮点重算后直接比较 |
| 交易时段 | 开盘集合竞价 9:15–9:25；连续竞价 9:30–11:30、13:00–14:57；收盘集合竞价 14:57–15:00 | 信号时点与可成交时点分开：收盘后计算的信号最早在次日开盘竞价成交 |
| 不可撤单窗口 | 9:20–9:25 与 14:57–15:00 不接受撤单 | 竞价段禁用撤单逻辑；止损单在这两个窗口"撤不掉"是制度而不是 bug |
| T+1 | 当日买入的股票下一个交易日起才能卖出；资金与证券 T+1 交收 | 持仓拆成"今日买入"与"可卖"两本账；日内换手只能动用存量底仓 |
| 北交所申报数量 | 最低 100 股，100 股以上按 1 股递增；不足 100 股的零股须一次性卖出 | 手数取整规则与主板不同，不能套用"100 股整数倍" |
| 北交所价格笼子 | 连续竞价限价申报的价格相对基准价格不得超过 ±5%，超范围的限价单为废单 | 激进限价单不会"排队等待"而是直接被拒；回测里按废单处理 |
| 北交所投资者适当性 | 申请开通权限前 20 个交易日日均资产不低于 50 万元，且具备 2 年以上证券交易经验 | 决定策略能否参与北交所；回测里当作准入过滤而不是信号 |

其他板块风险警示股票的幅度、新股上市初期的无涨跌幅安排各有细则，以交易所现行规则为准，不要用单一阈值覆盖全市场。**可转债适用独立的 `T+0`、免印花税、上市首日连续竞价 `-43.3% / +57.3%` 有效申报范围及次日起 `±20%` 涨跌幅规则**，详见[A 股可转债量化：T+0 微结构、强赎 / 下修 / 回售条款博弈、双低拆解与信用排雷](../02-strategies/multi-asset/china-convertible-bonds-clauses-double-low-and-credit-risk.md)。

---

## 2. 撮合与数据失真清单

| 失真源 | 机制（源码级事实） | 回测里的表现 | 修复准则 |
| :--- | :--- | :--- | :--- |
| 零成交量填充 K 线 | `get_market_data(..., fill_data=True)` 在停牌或缺数日把 OHLC 填成前一条收盘价、成交量与成交额置 0 | 价格"连续"，策略在停牌照常买卖 | 以成交量大于 0 与停牌标志做可交易性掩码；填充只用于特征计算，不用于撮合 |
| 涨跌停判定 | 涨跌停价由 `UpStopPrice` / `DownStopPrice` 给出；等比前复权（`front_ratio`）会改写历史价格 | 用复权价重算 ±10% / ±20% 阈值，遇四舍五入与除权就误判 | 用未复权价与交易所涨跌停价判定；涨停买入与跌停卖出默认不可成交 |
| 封板日盘口缺失 | 开源数据适配层仅在 `bid_price_2` 非零时才填 2–5 档，涨跌停一侧为空时两侧深度全部丢失 | 最需要排队信息的日期反而没有盘口 | 当日按"单边封板 + 排队"模型处理，不要套普通滑点模型 |
| 停牌状态查询 | `is_suspended_stock` 查不到结果时缺省为停牌 | 新股、退市整理期被误判为停牌 | 与证券基本表交叉校验，缺省值要可追溯 |
| 时间戳口径 | 数据适配层把 K 线时间戳从结束时刻改成开始时刻；未走完的日线（15:00 前）丢弃；09:29 竞价 K 线并入首根 1 分钟线 | 与"结束时刻"数据源拼接会错位一根 bar，等同于前视一根 | 全部数据源统一到一种口径并对拍 |
| 财务数据报告期 | `get_financial_data` 缺省 `report_type='report_time'`（按报告期），内置终端缺省 `'announce_time'`（按公告期） | 一季报在 3 月 31 日就"可得"，年报在 12 月 31 日就"可得" | 一律按公告时间对齐；报告期只用于字段归属 |
| 标签口径 | Qlib 缺省标签 `Ref($close,-2)/Ref($close,-1)-1` | 信号在 T 日收盘后计算、T+1 收盘买入、T+2 收盘评估 | 回测成交时点与标签一致；若改为 T 日收盘成交，特征只能用到成交前可得的数据 |
| 市价单回报 | 开源网关的订单类型映射只有一项，市价单回报被静默丢弃 | 模拟盘"已成交"而网关侧无状态，重复下单 | 验证阶段只用限价单，或先补齐网关的回报处理 |

---

## 3. 费率：法定下限与可变项

| 费用项 | 费率 | 方向 | 说明 |
| :--- | :--- | :--- | :--- |
| 印花税 | 0.05% | 卖出单边 | 2023-08-28 起减半征收 |
| 过户费 | 0.001%（万分之 0.1） | 双边 | 中国证券登记结算有限责任公司收取 |
| 佣金 | 可协商 | 双边 | 各券商、各渠道不同，回测参数必须取自己账户的真实值 |
| 滑点与冲击 | 随订单规模与流动性变化 | 双边 | 不能默认取 0，与参与率上限联动（见第 4 节） |

往返成本（买卖各一次）的法定下限为 $0.05\% + 2 \times 0.001\% = 0.052\%$，即 5.2 个基点，不含佣金与滑点。用算术而不是经验来设定换手预算：若策略每个交易日把仓位整体换一遍，一年约 240 个交易日，仅法定费用就是 $240 \times 0.052\% \approx 12.5\%$ 的年化拖累。反过来，年换手上限等于年成本预算除以单次往返成本，这条恒等式的用法见[换手缓冲与交易限速卡](../05-risk-portfolio/buffering-and-turnover-speed-limit.md)。

回测默认参数的两个常见错误方向：把佣金设成宣传中的极低值、滑点设为 0，日频高换手策略的回测因此多出两位数的年化"收益"；或者整段历史用同一个费率，忽略 2023-08-28 的印花税减半。费率要带生效日期进配置，跨生效日的回测分段取值。

---

## 4. 成交量参与率上限（practitioner heuristic）

参与率上限没有监管或学术给定的数值，是从业者的经验参数：单笔成交不超过当根 K 线成交量的一个小比例，封板日按排队量与开板次数另行建模，微盘股在压力日的成交额要按危机日而不是均值日估计。它的作用是防止回测把"想买多少就成交多少"当成事实；具体比例应随标的流动性、持仓周期与策略容量做敏感性分析，而不是当成常数写死。微盘股口径对因子结论的影响见[A 股异象复现案例卡](../07-postmortems-cases/case-anomaly-replication-in-china-a-shares.md)。

---

## 5. T+1 状态机（回测必须维护的两本账）

```text
买入成交  ->  today_bought += qty          （当日不可卖）
卖出委托  ->  仅允许 qty <= sellable
sellable  =  昨日收盘持仓 - 未成交卖单冻结
日切      ->  today_bought 并入 sellable，冻结清零
```

"底仓 T+0"是在这个状态机内合法实现的：持有存量底仓的策略当日买入新股后，可以卖出等量的存量股票，得到日内换手的效果，但净持仓不变。回测里若直接允许卖出当日买入的部分，换手率与收益都会被高估。接口层面它对应柜台持仓的 `can_use_volume`，见[QMT / miniQMT 卡](../06-research-systems/qmt-xtquant-broker-terminal-quant-platform.md)。

---

## 失效方式与反面证据

- **过度保守同样是失真**：把所有封板日一律设为不可成交，会漏掉排队成交与开板后的成交；把所有停牌都按零成交处理，会忽略停牌前后的跳空风险。掩码要区分"不可成交"、"排队成交"与"跳空复牌"三种状态。
- **参与率上限是经验值**：把它当成监管或学术结论，会在容量估算上产生虚假的精确感。
- **规则会变**：印花税减半、北交所规则、集合竞价时段都调整过；费率与时段必须带生效日期，跨生效日的回测分段取值。
- **北交所流动性分布未知**：本卡只有规则，没有北交所成交额分布的数据，不对北交所策略的容量下结论。
- **撮合模型不能替代实盘对账**：成交假设的真伪只能靠仿真与实盘的成交回报对账来校准，排查方法见[实盘与回测偏差的系统排查手册](live-backtest-discrepancy-debugging.md)。

---

## 关联卡片

- [回测引擎真实度 6 大通用失真陷阱](backtest-engine-realism-pitfalls.md)
- [回测十二大陷阱](twelve-backtest-pitfalls.md)
- [实盘与回测偏差的系统排查手册](live-backtest-discrepancy-debugging.md)
- [时点数据 PIT、拆股分红复权与退市偏差](point-in-time-and-corporate-actions.md)
- [VectorBT 模拟内核假设](vectorbt-simulation-assumptions.md)
- [A 股程序化交易报告制度与高频交易认定](../04-execution-microstructure/china-program-trading-reporting-and-hft-rules.md)
- [QMT / miniQMT（xtquant）券商终端量化平台](../06-research-systems/qmt-xtquant-broker-terminal-quant-platform.md)
- [WorldQuant Alpha101 公式化因子体系、算子排雷与衰减规律](../09-indicators-factors/worldquant-101-alphas.md)
- [因子预处理、再标准化与中性化流水线](../09-indicators-factors/factor-preprocessing-neutralization-and-composite-pipeline.md)
- [中国量化策略图谱：指增、中性、CTA、执行算法与 2024 年一季度微盘 / DMA 流动性危机](../02-strategies/equities/china-quant-strategy-landscape-and-industry-evolution.md)
- [调仓缓冲区 No-Trade Band 与交易成本"限速规则"](../05-risk-portfolio/buffering-and-turnover-speed-limit.md)
- [隔夜收益、隔夜漂移消失实证与日内突破时段互补](../02-strategies/equities/overnight-vs-intraday.md)
- [A 股可转债量化：T+0 微结构、强赎 / 下修 / 回售条款博弈、双低拆解与信用排雷](../02-strategies/multi-asset/china-convertible-bonds-clauses-double-low-and-credit-risk.md)
- [中金所股指期货（IH/IF/IC/IM）贴水结构：分红回落剥离、对冲压力与滚贴水指增核算](../02-strategies/multi-asset/cffex-index-futures-discount-dividend-and-roll-enhancement.md)
- [A 股场内 ETF 与 LOF 套利微结构：PCF 四类现金替代、IOPV 失真与 QDII 限购双杀](../02-strategies/market-microstructure/china-etf-pcf-cash-substitution-and-lof-qdii-arbitrage.md)
- [A 股涨停磁吸、封板排队逆向选择与龙虎榜披露：微观博弈与成交条件化偏差](../04-execution-microstructure/ashare-limit-up-magnet-effect-queue-and-dragon-tiger.md)
- [A 股 PIT 慢变量与股票池状态表：申万 2021 切换、法定披露期限、指数调样与 PE 负值](ashare-pit-slow-variables-industry-and-universe-pitfalls.md)
- [A 股北向资金与两融因子的 2024 披露断档、做空约束八步收紧与因子退役](../09-indicators-factors/ashare-northbound-margin-factors-and-2024-regime-breaks.md)
