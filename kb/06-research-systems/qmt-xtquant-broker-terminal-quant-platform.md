---
id: sys-qmt-xtquant-broker-terminal-quant-platform
title: "QMT / miniQMT（xtquant）券商终端量化平台：双模块架构、T+1 可卖量与网关过滤陷阱"
domain: 06-research-systems
subdomain: execution-frameworks
kind: architecture
markets: [equities, china-a]
tags: [qmt, miniqmt, xtquant, xtdata, xttrader, vnpy-xt, broker-terminal, a-share, execution, order-management]
evidence: practitioner
sources:
  - "QMT / miniQMT (XtMiniQmt.exe) + xtquant 官方架构：xtquant.xtdata（行情与财务数据，免交易登录）与 xtquant.xttrader（交易）双模块及公开接口面（迅投官方文档 dict.thinktrader.net；接口签名以官方文档为准）"
  - "vnpy/vnpy_xt (MIT, v1.4.7) 源码审计：vnpy_xt/xt_gateway.py、vnpy_xt/xt_datafeed.py、vnpy_xt/xt_config.py、pyproject.toml、CHANGELOG.md（gh api 核验 2026-12-11）"
  - "公开 xtquant SDK 与 QMT 策略入口源码（qmttools/stgentry.py::run_file、functions.py::passorder、is_suspended_stock；xtdata.py / xttrader.py / xtconstant.py / xttype.py 签名；镜像仓库许可不成立，仅用于读取签名，不作引用来源）"
updated: 2026-12-11
summary: "QMT 是券商侧量化终端，miniQMT + xtquant 把它拆成 xtdata（行情，免交易登录）与 xttrader（交易）两个外部 Python 模块；接入前先读懂 T+1 可卖量、网关回报静默过滤与零成交量填充 K 线。"
---

# QMT / miniQMT（xtquant）券商终端量化平台：双模块架构、T+1 可卖量与网关过滤陷阱

> **核心判断**：QMT 是券商侧的量化终端，miniQMT + `xtquant` 把它拆成"行情数据（`xtdata`）"与"交易（`xttrader`）"两个可从外部 Python 调用的模块——它是**券商柜台之上的一层薄封装**，不是回测引擎，也不是自带数据卫生与 OMS 对账的研究平台。接 miniQMT 之前必须先读懂三件事：T+1 可卖量由柜台字段决定、回报会因缺 `order_remark` 或使用市价单而被开源网关静默丢弃、历史数据会被 `fill_data=True` 填出零成交量假 K 线。

---

## 1. 两种形态：内置终端 vs 外部 Python

| 维度 | 标准 QMT（投研端 / 内置终端） | miniQMT（`XtMiniQmt.exe`）+ `xtquant` |
| :--- | :--- | :--- |
| 运行形态 | 完整 GUI 客户端，内置策略 IDE 与回测 | 轻量精简的无人值守式客户端，只负责连接柜台 |
| Python | 内置 Python 3.6 运行时 | 外部现代 Python（3.8 / 3.10+），`xtquant` 作为普通包导入 |
| 策略入口 | GUI 策略生命周期 `init → after_init → handlebar → on_backtest_finished`（运行器另外绑定 `stop` 与五个行情 / 交易回调） | 用户自己的进程与事件循环，按需调用 `xtdata` / `xttrader` |
| 下单接口 | 旧式函数式兼容层：`passorder`、`order_lots` 等 | 面向对象：`XtQuantTrader` 的 `order_stock` / `order_stock_async` |
| 适用场景 | 在终端内完成"写策略 → 回测 / 仿真 → 实盘"的闭环 | 把券商交易能力接进自研框架（`vnpy_xt`、自研 OMS、AI 编码代理） |

两个容易混淆的点：

- **`order_lots` 不在 `xtquant` 包里**：`passorder(opType, orderType, accountid, orderCode, prType, modelprice, volume, strategyName, quickTrade, userOrderId, C)` 是终端内置的函数式入口；`order_lots` / `order_value` / `order_target` / `set_universe` 这类便捷封装不在公开 SDK 源码中，属于终端内置环境或第三方策略框架提供的封装层，是否可用以所用客户端环境为准，不要默认它们在 miniQMT 的外部进程里存在。教程里混用两套接口的代码，搬到外部 Python 下往往直接 `NameError`。
- **模式切换靠运行器**：`run_file` 把同一个策略文件绑定到 backtest / simulation / trading 三种模式，所以"回测跑通"只说明生命周期回调没有抛异常，不代表撮合与实盘一致（撮合失真清单见[A 股回测撮合真实度卡](../03-backtesting-validation/ashare-backtest-fill-realism-and-frictions.md)）。

---

## 2. `xtdata` 与 `xttrader` 的分工

| 模块 | 是否需要交易登录 | 典型调用 | 工程含义 |
| :--- | :--- | :--- | :--- |
| **`xtquant.xtdata`** | 不需要 | `download_history_data`、`subscribe_quote`、`get_market_data_ex` / `get_market_data`、`get_financial_data` | 行情与财务数据的取数口；默认值里埋着填充、复权与报告期三类口径问题（见第 4 节） |
| **`xtquant.xttrader`** | 需要 | `XtQuantTrader(path, session)`、`order_stock` / `order_stock_async`、`cancel_order_stock`、回调 `on_stock_order` / `on_stock_trade` | 交易主体；一切状态以柜台回报为准，本地只维护"委托映射 + 可卖量" |

交易接口的三个语义要点：

1. **异步下单签名**：`order_stock_async(account, stock_code, order_type, order_volume, price_type, price, strategy_name, order_remark)`。常量约定：买入 `STOCK_BUY = 23`、卖出 `STOCK_SELL = 24`、限价 `FIX_PRICE = 11`、废单 `ORDER_JUNK = 57`。`order_remark` 是客户端自定义标签，也是事后把回报对回自己订单的唯一线索。
2. **撤单要柜台编号**：`cancel_order_stock` 按委托编号撤单，另有 `cancel_order_stock_sysid_async(account, market, sysid)` 走市场 + 柜台系统号。撤单前必须先从活动委托映射里查到这张单，映射缺失就撤不掉。
3. **持仓以 `can_use_volume` 为准**：`XtPosition` 同时给出 `volume`、`can_use_volume`、`frozen_volume`、`on_road_volume`、`yesterday_volume`。当日买入计入 `volume` 但不计入 `can_use_volume`，T+1 约束在接口层就是这样体现的——任何"当日买入当日卖出"的逻辑都和柜台语义冲突。

---

## 3. `vnpy_xt` 网关源码审计（MIT，v1.4.7）

`vnpy/vnpy_xt` 是把 miniQMT 接入 VeighNa 生态的官方网关包（`pyproject.toml` 声明 `xtquant>=250516.1.1`、Python ≥ 3.10，描述串还误写成 RQData——README 口径不能代替读码）。读实现而不是 README，得到的是一张"静默过滤清单"：

| 文件 / 位置 | 代码事实 | 后果与对策 |
| :--- | :--- | :--- |
| `xt_gateway.py::query_history` | 直接返回 `[]` | 网关不提供历史 K 线；历史数据必须另走 `xtdata`，回测与实盘的数据源天然是两套 |
| 交易标的与订单类型 | 仅支持沪、深、北三所股票；订单类型映射只有一项（`50 → LIMIT`），注释自述市价单回报为 `88` | 市价单回报在 `on_stock_order` 里被静默丢弃：单子可能已成，策略却永远收不到状态。只发限价单，或先改网关再上 |
| 回报过滤 | 没有 `order_remark` 的委托 / 成交回报被直接过滤 | 手工下的单、未带备注的单在网关里"不存在"；对账必须另查柜台持仓与成交 |
| `cancel_order` | 沪市 `market = 0`、其余 `1`，依赖活动委托映射取号 | 映射丢失即无法撤单；保护性撤单不能只依赖内存映射（见[实盘 OMS 对账与恢复卡](live-oms-reconciliation-and-recovery.md)） |
| 路径 | 用户目录用 `"\\userdata"` 字符串拼接 | 仅 Windows 可用；跨平台部署要自己处理路径 |
| 连接 | 断线后用新 session 重连；`XtMdApi.close()` 为空实现 | 重连期间的回报会丢；行情连接不随网关停止而释放，长期运行要盯句柄与连接数 |
| 持仓转换 | 净持仓方向；`yd_volume = can_use_volume`，`frozen = volume - can_use_volume` | 当日买入与挂单冻结被合并记为 `frozen`，策略侧要自己区分"T+1 锁定"和"已挂卖单" |
| `xt_datafeed.py` 复权 | `get_local_data(..., -1, "front_ratio", False)` 硬编码等比前复权 | 复权后的价格不能直接判断涨跌停，见[A 股回测撮合真实度卡](../03-backtesting-validation/ashare-backtest-fill-realism-and-frictions.md) |
| `xt_datafeed.py` 时间戳 | K 线时间戳由结束时刻改为开始时刻；未走完的日线（15:00 前）丢弃；09:29 竞价 K 线并入首根 1 分钟线 | 与"结束时刻"数据源拼接会错位一根 bar，等同于前视一根 |
| `xt_datafeed.py` tick 深度 | 仅当 `bid_price_2` 非零才填 2–5 档 | 涨跌停一侧盘口为空时，买卖两侧深度整体丢失——最需要盘口的日期没有盘口 |
| `xt_config.py` | 硬编码行情地址与端口 58620 | 券商环境不同就得改配置或源码，部署前先核对 |

---

## 4. 接入前必查的数据与对账口径

- **零成交量填充 K 线**：`get_market_data(..., dividend_type='none', fill_data=True)` 在停牌或缺数日把 OHLC 填成前一条收盘价、成交量与成交额置 0。不看成交量就成交，等于在停牌日交易。
- **复权类型**：`dividend_type` 取 `none / front / back / front_ratio / back_ratio`。回测用哪一种要固定并记录；涨跌停判断必须回到未复权价与交易所公布的 `UpStopPrice` / `DownStopPrice`。
- **财务数据默认按报告期**：`get_financial_data` 缺省 `report_type='report_time'`（按报告期），而内置终端的 `ContextInfo.get_financial_data` 缺省 `'announce_time'`（按公告期）。两边各取一次数据再拼接，就把尚未公告的财报提前用了。
- **停牌判定**：`is_suspended_stock` 查不到结果时缺省为 `True`。保守方向是对的，但会把"查不到"的新股、退市整理期证券一并当成停牌。
- **仿真不是实盘**：终端的"仿真交易"开关只验证链路与状态机，撮合、盘口与成交概率都不代表实盘。

---

## 5. 与其他国内网关的定位对比

| 网关 | 覆盖 | 成熟度与定位 |
| :--- | :--- | :--- |
| `vnpy` CTP（期货） | 国内商品与金融期货、期权 | 国内期货实盘的事实标准，生态最全，见[国内期货 CTA 引擎卡](china-futures-cta-engineering-vnpy.md) |
| `vnpy_xt` / miniQMT | 沪、深、北三所股票 | 把券商柜台能力接进框架，适合股票中低频与日内；受第 3 节过滤清单约束 |
| Ptrade 等其他券商量化终端 | 视券商开通情况 | 未做源码审计；开通条件、权限与部署方式以各券商说明为准，本卡不写门槛数字 |

三者不是替代关系：期货走 CTP，股票走券商柜台终端；同一套策略要跨这两类网关时，订单状态机与对账必须自己统一。

---

## 6. 接入检查清单

1. 每张单带唯一 `order_remark`，本地持久化 `order_id ↔ remark ↔ 策略订单` 的映射；
2. 只用限价单；若必须用市价单，先确认网关对市价回报的处理路径；
3. 可卖数量只认 `can_use_volume`，当日买入单独记账，次日开仓前不进卖出池；
4. 启动与定时任务用柜台持仓和成交回报对账，覆盖被网关过滤掉的回报；
5. 历史数据固定 `dividend_type` 与 `fill_data` 策略，把成交量、停牌、涨跌停价做成可交易性掩码；
6. 部署在 Windows，核对路径与行情地址配置；重连后先对账再恢复下单。

---

## 失效方式与反面证据

- **把网关当 OMS**：`vnpy_xt` 不持久化订单状态，回报还会被过滤；进程重启后内存里的活动委托清零，撤单与保护单全部失联。
- **回测与实盘数据源不一致**：网关不提供历史数据，回测只能走 `xtdata` 的下载与填充逻辑，实盘走订阅推送；两套时间戳口径（开始 vs 结束）会让同一策略在两边错位。
- **市价单幻觉**：策略发出市价单后在网关侧看不到任何回报，很容易被误判为"未成交"而重复下单。
- **盘口缺失日误判流动性**：涨跌停日五档被整体丢弃，任何基于盘口深度的信号在这些日子读到的是"空盘口"，而不是"单边封板"。
- **本卡边界**：迅投官方文档未逐页核对，接口签名取自公开 SDK 源码；QMT 内置回测的佣金、滑点与印花税默认参数，以及各券商开通门槛未核验，均不写入。

---

## 关联卡片

- [A 股回测撮合真实度：T+1、分板涨跌停、集合竞价不可撤、填充 K 线与法定费率](../03-backtesting-validation/ashare-backtest-fill-realism-and-frictions.md)
- [A 股程序化交易报告制度与高频交易认定](../04-execution-microstructure/china-program-trading-reporting-and-hft-rules.md)
- [量化数据源、交易所 API 与数据卫生核查清单](data-sources-and-brokers.md)
- [国内期货 CTA 引擎工程：vnpy_ctastrategy 生命周期与统计口径陷阱](china-futures-cta-engineering-vnpy.md)
- [实盘 OMS 对账与恢复：未知回执分类、启动与周期对账、保护单绑定与硬重启损失矩阵](live-oms-reconciliation-and-recovery.md)
- [AI Agent 加密量化技术栈与确定性边界](ai-agent-quant-boundaries.md)
- [GitHub 量化交易高含金量开源生态全景与选型指南](open-source-quant-projects-landscape.md)
- [实盘与回测偏差的系统排查手册](../03-backtesting-validation/live-backtest-discrepancy-debugging.md)
- [交易前纪律门禁与仓位检查表](../08-agent-workflows/pre-trade-discipline-gate.md)
