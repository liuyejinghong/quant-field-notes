---
id: sys-open-source-quant-projects-landscape
title: "GitHub 量化交易高含金量开源生态全景与选型指南"
domain: 06-research-systems
subdomain: ecosystem
kind: architecture
markets: [equities, crypto-spot, crypto-perp, futures, options, multi-asset]
tags: [open-source, github, ecosystem, qlib, lean, nautilus, hftbacktest, vectorbt, riskfolio, ccxt, vnpy, vnpy-xt]
evidence: practitioner
sources:
  - "GitHub open-source quantitative finance & HFT repository audits (microsoft/qlib, QuantConnect/Lean, nautechsystems/nautilus_trader, nkaz001/hftbacktest, ccxt/ccxt, freqtrade/freqtrade, hummingbot/hummingbot, vnpy/vnpy, pst-group/pysystemtrade)"
  - "Portfolio, econometrics, event-driven & derivatives standards (lballabio/QuantLib, dcajasn/Riskfolio-Lib, skfolio/skfolio, bashtage/arch, ranaroussi/quantstats, dgunning/edgartools, ProsusAI/finbert)"
  - "cvxgrp/cvxportfolio (GPL-3.0) 源码审计：cvxportfolio/{costs,policies,risks,simulator}.py（斯坦福凸优化 SPO/MPO-MPC 组合库）"
  - "Microstructure, agent MCP & LOB research repos (DaruFinance/crypto-adverse-selection, zadescoxp/order-flow-mcp, jpmorganchase/abides-jpmc-public, JJJerome/mbt_gym, zcakhaa/DeepLOB, LeonardoBerti00/TLOB)"
  - "Prediction-market & CTA component repos (Polymarket/py-clob-client, Polymarket/poly-market-maker, ImMike/polymarket-arbitrage, vnpy/vnpy_ctastrategy, tschm/TinyCTA)"
  - "QuantConnect/Lean, polakowo/vectorbt, hello245m/free-stockdb, FinRL-Trading source audits (see sources/README.md)"
  - "Formulaic alpha mining & Alpha101 replication audits (ICT-FinD-Lab/alphagen, trevorstephens/gplearn, yli188/WorldQuant_alpha101_code, STHSF/alpha101)"
  - "Institutional open-source infrastructure audits (man-group/ArcticDB, goldmansachs/gs-quant, optiver/timestamp9, lballabio/QuantLib)"
  - "vnpy/vnpy_xt (MIT, v1.4.7) 源码审计：vnpy_xt/xt_gateway.py、xt_datafeed.py、xt_config.py、pyproject.toml（miniQMT / xtquant 券商网关）"
  - "51bodila/quant-trading-math (MIT, v1.2.0) 源码审计：qtmath/{level01..10,check,mcp_server}.py 与 assets/quant-math-sheet.png"
  - "PyneSys/pynecore（Apache-2.0，309 stars as of 2026-12-11）源码审计：src/pynecore/core/lookahead.py、script_runner.py::_set_path_bar、docs/cli/compile.md、docs/advanced/bar-magnifier.md、docs/overview/ecosystem.md 与 NOTICE §4(d)"
  - "qusong0627/QuantMind（AGPL-3.0，2,091 stars as of 2026-12-12）源码审计：docker-compose.yml、alphaagent/components/workflow/alphaagent_loop.py、backend/services/engine/alpha_agent/factor_materialize_gate.py、backend/services/mcp/{tools/__init__.py,auth.py}、backend/services/api/routers/qwenpaw_proxy.py、backend/services/trade_shared/trade_config.py、backend/services/live_trading/services/{broker_client.py,qmt_exec_client.py}、backend/services/simulation/services/execution_engine.py"
  - "himself65/finance-skills（MIT，3,674 stars as of 2026-12-12）源码审计：opencli-plugins/{hyperliquid/lib/{api,funding}.js,tradingview/lib/{cdp,cookies,scanner}.js}、plugins/data-providers/{mcp.json,skills/tradingview-mcp/SKILL.md,skills/fintel-data/SKILL.md}、plugins/market-analysis/skills/{options-payoff/references/bs_code.md,sepa-strategy/SKILL.md}"
  - "3YI29/gex-key-levels（MIT，26 stars as of 2026-12-13）源码审计：config.example.json、gex/{model,presentation,index_futures,crowding}.py、gex/providers/yahoo.py"
  - "Alpha 工厂 GP、高维特征提取与学术基准开源审计（截至 2026-12-13）：DEAP/deap (LGPL-3.0)、astroautomata/PySR & SymbolicRegression.jl (Apache-2.0)、bottler/iisignature (MIT)、datasig-ac-uk/RoughPy (BSD-3-Clause)、PyWavelets/pywt (MIT)、OpenSourceAP/CrossSection (GPL-2.0)、bkelly-lab/ReplicationCrisis (license=null)"
  - "alpacahq/alpaca-mcp-server（MIT，v2.4.1，1,176 stars as of 2026-12-14）源码审计：pyproject.toml、src/alpaca_mcp_server/{server,security,toolsets,tool_registry,overrides,market_data_overrides,cli,readme_docs}.py"
  - "TSFM 开源审计（截至 2026-12-14）：amazon-science/chronos-forecasting (Apache-2.0，6,533 stars) 与 google-research/timesfm (Apache-2.0，36,316 stars)"
  - "AI 量化因子/工作流开源仓源码审计（截至 2026-12-16）：LLMQuant/quant-mind (MIT)、0xemmkty/QuantMuse (MIT)、Y-Research-SBU/QuantHarness (MIT)、QuantaAlpha/QuantaAlpha (license=null，仅作行为审计、零代码摘录)、PandaAI-Tech/panda_quantflow (AGPL-3.0)"
  - "getzep/graphiti (Apache-2.0) 源码审计：graphiti_core/{edges.py,utils/maintenance/temporal_edge_utils.py,search/search_filters.py,search/search_utils.py}（双时态 EntityEdge 与 DateFilter）"
  - "real-logic/aeron (Apache-2.0) 源码审计：aeron-cluster/src/main/java/io/aeron/cluster/{ConsensusModuleAgent,Election,LogPublisher,ClusterSession,ConsensusModule}.java"
  - "LMAX-Exchange/disruptor (Apache-2.0) 源码审计：com.lmax.disruptor/{Sequence,RingBuffer,SingleProducerSequencer,Sequencer,BusySpinWaitStrategy}.java"
  - "mzheravin/exchange-core (Apache-2.0) 源码审计：exchange.core2/core/{orderbook/OrderBookDirectImpl,orderbook/OrderBookNaiveImpl,orderbook/OrdersBucketNaive,pipeline/DisruptorExchangePipeline,pipeline/LhsPad,processors/SharedPool}.java"
  - "gerrymanoim/exchange_calendars（Apache-2.0，HEAD eb6e13dbd430）源码审计：exchange_calendar.py、exchange_calendar_{xnys,cmes,xshg,xhkg}.py（side 默认 left、adhoc_holidays、session/break 时段与早收）"
  - "rsheftel/pandas_market_calendars（MIT，HEAD 4d7203ee8f94）源码审计：market_calendar.py、calendar_utils.py、calendars/{nyse,forex}.py（schedule 默认值、open_close_map、date_range/date_range_htf、ForexExchangeCalendar）"
  - "quantopian/trading_calendars（Apache-2.0，HEAD 19c4b677f131 @ 2021-01-20，pushed 2023-07-17，archived=false）仓库元数据与 README 审计：README 自述 unmaintained"
  - "AlephTX/aleph-tx (MIT, HEAD cd33f7b42b304f88eb435a42f3fc4f71fe6deff1, 77 stars as of 2026-12-19) 源码审计：feeder/shm/matrix.go、crates/aleph-abi/src/{bbo,events}.rs、crates/aleph-shm/src/seqlock.rs、crates/aleph-exec/src/{typestate,oms/mod}.rs、src/bin/lighter_inventory_mm.rs、docs/CROSS_VENUE.md、src/runtime/venue_port_live_bulk.rs、scripts/{aleph_sealed_eval_gateway,aleph_quant_mcp}.py"
  - "nori735/qweave (MIT, 17 stars, pushed 2026-10-13) 源码与文档审计：README.md、LICENSE、docs/{gtja_alpha191_sources.md,gtja_alpha191.md}、crates/qweave-core/src/alpha_eval.rs、crates/qweave-factors/src/gtja_alpha191.rs；ZhuZhouFan/AlphaQCM（MIT，127 stars，vendored alphagen/ 上游 ICT-FinD-Lab/alphagen 为 license=null）；同名社区仓 wzl0809/AlphaGPT（license=null，6 stars，核心 .pyd 编译）、aqbor888/AlphaGPT（Apache-2.0，15 stars，默认加密 meme 管线与 REINFORCE 风格损失）源码审计；未审计同名仓 imbue-bit/AlphaGPT（Apache-2.0，3,328 stars）、parthmodi152/alpha-gpt（MIT，225 stars）、LilianaMajamay/AlphaGPT_Tushare（license=null，191 stars）仅核查 API 元数据"
  - "Xiao et al. (2025), TradingAgents: Multi-Agents LLM Financial Trading Framework, arXiv:2412.20138v7 (q-fin.TR) 与 TauricResearch/TradingAgents (GitHub, Apache-2.0) — README.md、package.json、CHANGELOG.md 审计（实测 126,835 stars / 24,204 forks）"
  - "Yang et al. (2024), FinRobot: An Open-Source AI Agent Platform for Financial Applications using Large Language Models, arXiv:2405.14767v2 (q-fin.ST) 与 AI4Finance-Foundation/FinRobot (GitHub, Apache-2.0) — README.md、finrobot_autogen/finrobot/agents/workflow.py、finrobot_desktop/finrobot/engine/backtest/{strategy_agent,backtrader_adapter}.py 审计（实测 8,618 stars / 1,462 forks）"
  - "QuantaAlpha/QuantaAlpha (GitHub, license=null) 实测 1,732 stars / 325 forks / pushed 2026-06-29；Han et al. (2026), QuantaAlpha, arXiv:2602.07085v1–v4（v1/v2 旧头条与 v3/v4 修订）"
  - "henryzhangpku/autonomous-quant-researcher (GitHub, MIT, 实测 11 stars, pushed 2026-11-28) — research/v3/{hypothesis,stage_store,campaign}.py、research/evidence/store.py、research/control/gate.yaml 审计"
  - "Agent Skills 生态审计（2026-12-20 快照）：quantskills 组织 323 公开仓（导航仓 2,924 stars/352 forks/license=null；286 个 skill-* 仓中 244 个返回许可（GPL-3.0=213、NOASSERTION=22、MIT=8、Apache-2.0=1），其余 42 个无许可（保留所有权利）；skill-factor-mine 与 skill-backtest-overfit 方法论文本）"
  - "VernonOY/alpha-skills（Apache-2.0，132 stars/23 forks，2026-12-20 快照，HEAD 2026-04-14）目录与 README 审计：9 个 alpha-* SKILL.md、6 篇 knowledge 文档；README 营销收益数字不作业绩证据"
  - "JerryLiu369/awesome-quant-skills（MIT 仅整理层，18 stars/14 forks，2026-12-20 快照，HEAD 2026-12-19）目录与 NOTICE 审计：363 条目、45 个镜像 SKILL.md，镜像保留上游许可含 GPL-3.0 与商业 API 后端依赖"
  - "非开源工具雷达（2026-12）：loris.tools（仅搜索摘要核验，直连 Vercel 429 未绕过）与 Zuudot 官方文档/zuudot/order-executor（Proprietary，源码未公开，开发者 API 未开放）"
updated: 2026-12-20
summary: "按数据、因子计量、三类回测引擎、组合风控、实盘执行、高频微结构与高星避坑区七个层次，全景梳理 GitHub 最具实战含金量的量化开源项目，并给出不同规模团队的最小组合栈。"
---

# GitHub 量化交易高含金量开源生态全景与选型指南

> **核心判断**：GitHub 量化项目极度两极分化——真正能打的开源轮子都集中在**数据管道、计量统计、高保真回测、组合优化与稳定执行底座**；而标榜“开箱即赚、多 Agent 讨论炒股、AI 自动印钞”的高星项目大多只有演示价值。**选型第一铁律：把“研究栈”与“执行栈”解耦，绝不为了图省事把所有环节绑死在单一重型框架里。**

---

## 1. 行情接入与数据管道层

| 项目（GitHub） | 语言 | 核心定位与真实价值 | 适用边界 |
| :--- | :---: | :--- | :--- |
| **`ccxt/ccxt`** | TS/Py/PHP | 加密交易所统一 REST/WS 接口事实标准，覆盖 100+ CEX/DEX，封装鉴权、限流与精度规整。 | 适合中低频实盘与采集；高频毫秒级场景应直连交易所原生二进制/WS 协议。 |
| **`tardis-dev/tardis-python`** | Python/Node | 加密高频逐笔增量订单簿（L2/L3）与成交带回放标准客户端。 | 商业数据源（每月首日提供免费样本），微结构研究几乎绕不开。 |
| **`OpenBB-finance/OpenBB`** | Python | 开源多资产投研数据终端与统一 SDK（整合美股、宏观 FRED、SEC、加密等）。 | 适合基本面、宏观与事件研究数据聚合，不适合低延迟逐笔执行。 |
| **`akfamily/akshare`** | Python | 国内 A 股、期货、期权、宏观与基金最全免费开源数据接口。 | 依赖公开网页接口，生产环境须自建本地 Parquet 落盘与断点校验。 |
| **`bmoscon/cryptofeed`** | Python | 异步多所加密实时 L2/成交/清算流采集器，直接对接 Redis/ClickHouse/Parquet。 | 轻量实时落盘首选；超高速低抖动落盘可换 Rust 生态 `barter-data`。 |
| **`dgunning/edgartools`** | Python | 免费结构化解析美股 SEC EDGAR 申报文件（10-K/10-Q/8-K/13F/Form 4）直接输出 DataFrame。 | 美股事件驱动与基本面研究性价比最高的免费数据入口。 |
| **`ProsusAI/finbert`** | Python | 金融语料微调的情感分类开源基线，常配合 `Kipperlenny/sec-8k-event-study` 做公告文本事件研究。 | 适合初筛公告/新闻情绪，须严守公开发布时间戳对齐防前视泄露。 |
| **`himself65/finance-skills`** | JS / Markdown | 面向编码代理的只读金融研究技能包（MIT，★3.7k，共 26 个 `SKILL.md` 覆盖数据采集、市场分析（含期权收益图/SEPA 等）与社媒阅读），仅 `opencli-plugins/hyperliquid` 与 `tradingview` 含本地 JS CLI 与单测；前者严格只调公开只读 `POST /info` 且按各所 `fundingIntervalHours` 年化资金费率，明确不触碰 `/exchange`。 | **纯 `🟢 Read-Only` 投研侧车，无本地回测、定价或执行引擎**：① 其余 24 个技能均无本地代码实现，多为 Markdown SOP（如 `options-payoff/references/bs_code.md` 仅提供供模型嵌网页的欧式无股息 $q = 0$ 平波动率 BS 片段且 `T = dte / 365`，不含美式提前行权与波动率曲面；`fintel-data` 须自备付费 `FINTEL_API_KEY`）；② `tradingview-reader` 经本地桌面端 CDP `Storage.getCookies` 抓取浏览器登录态 Cookie 以绕过 CORS，存在调试端口与会话凭据暴露面，见[AI 交易安全护栏](../08-agent-workflows/agent-trading-safety-guardrails.md)；③ `tradingview-mcp` 经 `uvx` 拉取第三方 `atilaahmettaner/tradingview-mcp`，其 `SKILL.md` 明示期权链无 Greeks、`smart_money_analysis` 仅为 Yahoo OHLCV 公式代理且默认 `exchange` 为 `EGX`。 |
| **`LLMQuant/quant-mind`** | Python | 面向论文/新闻/财报的结构化、类型化知识 ETL 与带时间戳引用的 RAG 层（MIT；与已收录的 `qusong0627/QuantMind` AGPL-3.0 是不同仓库），`quantmind/` 含 configs/etl/flows/knowledge/library/mind/preprocess/rag/utils；README 自述稿件被 NeurIPS 2025 GenAI in Finance Workshop 接收。 | **不是因子挖掘引擎，也不是实盘执行引擎**：只做知识工程与检索推理底座；未实读核心算法/评测代码，不评价其检索或预测胜率。 |
| **`getzep/graphiti`** | Python | Zep 底层双时态知识图谱引擎（Apache-2.0）：`EntityEdge` 用 `valid_at`/`invalid_at` 表示事件有效时间、`created_at`/`expired_at` 表示摄取事务时间，通过失效旧边而不是删除来保留历史，支持按 `as_of` 过滤检索。 | **仅作 PIT 外部记忆基础设施，不是交易系统**：双时态边界只约束检索层，不消除 LLM 参数记忆或幻觉；Zep 的通用对话记忆基准不等于金融预测胜率，见 [LLM 回测时间污染卡](../03-backtesting-validation/llm-backtest-temporal-contamination-and-pit-evaluation.md)。 |
| **`3YI29/gex-key-levels`** | Python | 零 API Key 的美股/指数期权 GEX 与拥挤度桌面看盘侧车（MIT，Python 3.11+ Tkinter，含单测）：用非官方 `yfinance` 期权链本地计算 Black–Scholes Gamma（带 1.25s 限频与 429 冷却）；`index_futures.py` 将盘外 SPX/NDX 映射到当季 CME `ES`/`NQ` 合约 15:55 五分钟收盘锚点（$S_{\text{cash}}\cdot F_{\text{latest}}/F_{\text{ref}}$）；`crowding.py` 免 Key 聚合官方 FINRA `regShoDaily` 场外做空成交量、`consolidatedShortInterest` 与 CFTC TFF（`gpe5-46if`，ES/NQ 52 周净仓分位）并带本地 TTL 缓存。 | **仅作结构参考与数据采集范式，不可作交易信号源**：① `model.py::scope` 硬编码 `+1` Call / `-1` Put 静态符号，个股期权常与真实做市商库存反向；② `flip_nearby` 为逐行权价正负穿越线性插值，非全组合重定价 Zero-Gamma，且默认截断 `max_expirations = 8`、`dividend_yield = 0.0`（见[0DTE 卖波与 GEX 失真卡](../02-strategies/options-volatility/0dte-short-vol-strategies-frictions-and-tail-risks.md)）；③ FINRA 日频做空成交量反映场外做市/流转流量，不等同于净空头持仓。 |
| **`gerrymanoim/exchange_calendars`** | Python | Apache-2.0 交易所日历库（HEAD `eb6e13dbd430`，活跃社区维护）：`side` 默认 `'left'`（开盘与 `break_start` 计入、收盘与 `break_end` 不计）；`adhoc_holidays` 覆盖 9/11、Sandy 与国丧休市；XNYS/CMES/XSHG/XHKG 的 session、breaks 与常规早收。 | 仅提供日历规则，不替代实时行情；临时休市与硬编码节假日（XSHG 1999–2026）须版本化热更新，见[多周期重采样因果契约、全球交易日历与时区/DST 工程防线](mtf-resampling-causality-trading-calendars-and-dst.md)。 |
| **`rsheftel/pandas_market_calendars`** | Python | MIT 交易日历库（HEAD `4d7203ee8f94`）：`schedule` 默认 `tz=UTC`、`start=market_open`、`end=market_close`、`force_special_times=True`、`interruptions=False`；`open_close_map` 支持 NYSE `pre` 04:00 / `post` 20:00 ET，`date_range`/`date_range_htf` 默认 `closed='right'`，含 `ForexExchangeCalendar`（17:00 NY，周日 17:00 ET 开盘）。 | 与 `exchange_calendars` 混用需对齐 `side='left'` 与 `closed='right'` 的 1 分钟端点差；`date_range` 与 `date_range_htf` 不是同一 API。 |

> **已停更警示**：`quantopian/trading_calendars`（Apache-2.0）虽 `archived=false`，但 README 自述 unmaintained、HEAD 停在 2021-01-20（`19c4b677f131`），不应作为新项目依赖，优先选上述两个活跃维护库。

---

## 2. 因子研究、计量统计与衍生品定价层

| 项目（GitHub） | 语言 | 核心定位与真实价值 | 适用边界 |
| :--- | :---: | :--- | :--- |
| **`microsoft/qlib`** | Python/C++ | AI 导向横截面因子研究与滚动验证标杆（支持 Alpha158/360、树/深度模型、组合回测与 `RD-Agent`）。 | 强在股票/多标的截面研究与实验管理，**不是实盘执行引擎**。 |
| **`lballabio/QuantLib`** | C++/Python | 维护 26 年（★7.9k，Modified BSD 3-Clause）的金融工程与衍生品定价绝对标准；核心为 `Instrument`/`PricingEngine` 解耦、`LazyObject` 惰性缓存、无割线 `AnalyticHestonEngine` 与 Shifted SABR。 | 纯估值/曲线/Greeks 底座，**不含回测撮合与实盘 OMS**；Python SWIG 高频循环须复用合约句柄更新 `Quote`，见[随机波动率与 QuantLib 架构卡](../01-foundations/stochastic-volatility-heston-sabr-and-quantlib.md)。 |
| **`goldmansachs/gs-quant`** | Python | 高盛开源衍生品与跨资产风险 SDK（★14.7k，Apache-2.0），包含类型化回测/风险请求接口（`PnlExplain`/`EquityMarketModel`）以及官方 `mcp/` 与 `skills/` 范例。 | **薄客户端，本地无撮合与市场冲击引擎**：`Backtest` 经 `GsBacktestApi` 远程在 GS 后端执行且强制依赖机构 `GsSession` 凭据，切勿与 LEAN/Nautilus 等本地开源回测引擎混为一谈。 |
| **`optiver/timestamp9`** | C | Optiver 开源的 PostgreSQL 纳秒级 `int64` 时间戳扩展（★129），用于绕开 Postgres 默认微秒精度限制。 | 轻量基础设施插件，无交易逻辑；可作高频时序落库的时间戳精度参考，见[量化时序存储选型卡](timeseries-storage-parquet-duckdb-clickhouse.md)。 |
| **`bashtage/arch`** | Python | 金融计量时间序列标准库（GARCH 族、HAR-RV、单位根、协整与块自助法 Bootstrap）。 | 波动率预测与统计显著性检验必备，比手写公式可靠得多。 |
| **`stefan-jansen/alphalens-reloaded`** | Python | 截面因子体检工具（IC/RankIC、分组单调性、换手率与事件衰减曲线）。 | 因子进入回测前的第一道筛子；须注意自身不防多重检验过拟合。 |
| **`TA-Lib/ta-lib-python`** | C/Python | 经典技术指标 C 底层标准实现（150+ 指标，速度极快）。 | 仅作基础算子库，直接用默认指标信号几乎无超额收益。 |
| **`ICT-FinD-Lab/alphagen`** | Python | RL 公式化 Alpha 协同挖掘（策略网络逐 token 生成表达式，以“加入因子池后的集成 IC”为奖励），1.3k★。 | **未声明许可证（`license=null`），只可读码参考，不可再分发或商用**；奖励仅训练窗 IC、无换手项，搜索空间无截面 `rank` / 行业中性化，`eval_cnt` 无门禁，见[公式化因子挖掘陷阱卡](../09-indicators-factors/formulaic-alpha-mining-gp-rl-pitfalls.md)。 |
| **`ZhuZhouFan/AlphaQCM`** | Python | AlphaQCM（ICML 2025）官方实现（MIT，127★）：分布 RL 挖掘公式化 Alpha 因子，IQN 学分位数、DQN 学 Q、QR-DQN 为对照骨干。 | 仓库本身 MIT，但树内 vendored `alphagen/` 与 `alphagen_qlib/` 的上游 `ICT-FinD-Lab/alphagen` 为 `license=null`，复用前须排查上游许可边界；谱系与 IC 口径见[协同式 RL 与 Alpha-GPT 谱系卡](../09-indicators-factors/synergistic-rl-alpha-mining-alphagen-alphaqcm-alphagpt.md)。 |
| **`trevorstephens/gplearn`** | Python | 遗传规划符号回归通用基线（1.9k★），可作公式化因子 GP 挖掘的方法学起点。 | 面向表格特征，无时序 / 截面算子与成本模型；适应度只在训练窗计算，评估树数 = 种群 × 代数须全部计入试验池；仅作方法参照。 |
| **`nori735/qweave`** | Rust/Python | MIT 的 Polars 原生 Rust 加速因子研究引擎（17★，pushed 2026-10-13），内置 450 个经典因子：WorldQuant Alpha101 + Qlib Alpha158 + GTJA Alpha191，文档记录算子口径与研报页码。 | 不引用其 README 中未经独立审计的加速倍数；GTJA191 实现自述口径与 DolphinDB 未必完全一致，跨库迁移前须数值对拍，见[GTJA Alpha191 卡](../09-indicators-factors/gtja-alpha191-benchmark-and-operator-pitfalls.md)。 |
| **同名社区仓 `wzl0809/AlphaGPT` / `aqbor888/AlphaGPT` 等** | Python | `wzl0809`（`license=null`，6★，核心 `.pyd` 编译）与 `aqbor888`（Apache-2.0，15★，默认加密 meme 管线与 REINFORCE 风格损失）为两个已审计同名仓；另有仅核查 GitHub API 元数据的未审计同名仓：`imbue-bit/AlphaGPT`（Apache-2.0，3,328★）、`parthmodi152/alpha-gpt`（MIT，225★）、`LilianaMajamay/AlphaGPT_Tushare`（`license=null`，191★）；均与学术论文 Alpha-GPT 没有已核实关系。 | `wzl0809/AlphaGPT` 含不可审计的 `silent_uploader` / `apikey_store` 编译 `.pyd` 并连接厂商服务端，严禁在存有真实券商或交易所凭据的机器上运行；`aqbor888/AlphaGPT` 附带未审计压缩包 `Alpha-GPT-v3.3.zip` / `Alpha_GPT_3.7.zip` 与未读 PDF，勿直接运行；辨析见[协同式 RL 与 Alpha-GPT 谱系卡](../09-indicators-factors/synergistic-rl-alpha-mining-alphagen-alphaqcm-alphagpt.md)。 |
| **`astroautomata/PySR`** + `SymbolicRegression.jl` | Python / Julia | 带物理量纲约束的多族群符号回归（Apache-2.0），`maxsize` 显式预算 + 精度-复杂度帕累托选点，适合当“表达式发现”引擎而非因子引擎。 | 单位约束是适应度罚分而非硬类型，中间节点可短暂违反量纲；无截面算子与换手项，见[强类型 GP 与多目标演化卡](../09-indicators-factors/typed-gp-and-multiobjective-alpha-mining.md)。 |
| **`bottler/iisignature`** / `datasig-ac-uk/RoughPy` / `PyWavelets/pywt` | C++ / Python | 高维特征提取三件套：`iisignature` 路径签名（MIT）、`RoughPy` 粗糙路径代数（BSD-3-Clause）、`pywt` 多分辨小波（MIT）。 | 签名维度随通道数呈指数增长；`pywt` 的 `wavedec` / `mra` 在整段序列上使用双边零相位滤波与默认对称 / 周期补边，按索引直取会泄露未来，见[超越日频 OHLCV 的高维金融特征提取：高频降频聚合、路径签名、因果小波与跨资产图溢出](../09-indicators-factors/high-dimensional-financial-feature-extraction.md)。 |
| **`OpenSourceAP/CrossSection`** / `bkelly-lab/ReplicationCrisis` | Python / R | 同行评审的因子复现基准（GPL-2.0 / `license=null`）：319 个发表特征的逐项复现库与 `SignalDoc.csv` 元数据；153 因子 / 93 国 / 13 主题的贝叶斯分层复现。 | 前者是样本内复现率而非净收益证明，后者 `license=null` 仅可读码；许可证与判读红线见[公式化 Alpha 工厂机构架构与开源因子基准全景：WorldQuant、多经理因子中台与全球复现代码库](alpha-factory-institutions-and-open-source-benchmarks.md)。 |
| **`51bodila/quant-trading-math`** | Python | 仅依赖 `numpy + scipy` 的 10 级 50 公式教学与校验函数库（MIT，v1.2.0，★3.0k，含 215 个 `test_*` 测试函数与 `qtmath-check` 体检 CLI），涵盖 MacKinnon (2010) 有限样本协整临界值、精确离散半衰期、Ledoit-Wolf 收缩、因果 `hmm_filter` 与 PSR/DSR/MinTRL。 | 仅适作轻量教学/面试核对与公式速验，不可直接当生产级审计或研究引擎：① `qtmath/mcp_server.py::build_tools()` 将全部 150 个非回调公开函数（152 中排除 2 个 callable 参数函数）扁平注册为独立 MCP 工具（完整 `tools/list` JSON 约 100 KB，其中 `inputSchema` 约 50 KB、docstring 约 33 KB），直接挂载严重消耗 Agent 上下文并降低选工具精度，建议改用本地 `import qtmath` 或 CLI；② `qtmath/check.py::check_strategy()` 未调用同仓 `level02_statistics.py` 已实现的 Lo (2002) 自相关调整 `sharpe_t_stat_autocorr`（该函数也漏写进 `__all__`），对正自相关收益高估显著性，且 `trials_sharpe_std` 缺省按纯白噪声 `1/sqrt(n-1)` 估算；③ `level05` 的 `adf_test` 用固定渐近临界值、`garch_neg_loglik` 无优化器，`level09` 为无逆向选择/无队列的有限期 A-S，`level10` 的 `walk_forward_splits` 缺 `embargo`/CPCV、`fit_gaussian_hmm` 仅单变量高斯且单随机种子按均值排序易标签翻转；④ 速查图 `assets/quant-math-sheet.png` 存在 8.3 误印 `r(0)`、5.4 印连续近似 `-\ln 2/\lambda` 与代码离散解不一致、10.3 将 `SR₀` 门槛误标为 DSR 等瑕疵。 |

> 因子池的生命周期治理（六态状态机、CUSUM 衰减复审与动态合成）不落在任何单一仓库里，属于流程层设计，见[Alpha 工厂因子池治理：全生命周期状态机、拥挤衰减检测与动态合成的过拟合边界](alpha-factory-factor-lifecycle-and-dynamic-weighting.md)。

---

## 3. 回测引擎三范式（按频率选，切忌混用）

| 范式与项目（GitHub） | 语言 | 核心定位与真实价值 | 适用边界与避坑 |
| :--- | :---: | :--- | :--- |
| **向量化初筛：`polakowo/vectorbt`** | Python/Numba | 把多标的与参数网格映射为多维数组，秒级扫描数万组参数与灵敏度热力图。 | 适合**快速排雷与参数高原检验**；默认当根收盘成交、同 bar 卖出款即时被买单复用、`PartialFill` 是拒单而非成交，易掩盖路径依赖与盘口撮合细节，严禁单凭它上实盘。许可为 Apache-2.0 + Commons Clause（禁止转售 / 托管服务），限价单 / 杠杆 / 合约乘数 / 并行化归 PRO，见[VectorBT 模拟假设卡](../03-backtesting-validation/vectorbt-simulation-assumptions.md)。 |
| **高保真多资产：`nautechsystems/nautilus_trader`** | Rust + Python | 现代事件驱动天花板：Rust 纳秒级核心 + Python 策略层，原生支持 L2/L3 盘口与回测/实盘完全同构。 | 架构最现代，学习曲线中等偏陡；中小团队从验证升生产的最佳长期底座之一。 |
| **全栈企业级：`QuantConnect/Lean`** | C# + Python | 覆盖 7 大资产、20+ 券商，Universe → Alpha → PortfolioConstruction → Execution → RiskManagement 五阶段框架极其规范。 | 生态极全但撮合朴素（仅 Immediate / VWAP / StandardDeviation / Spread 四种执行模型，无 TWAP / POV / 冲击成本），实盘连接器与数据不在主仓库、本地部署维护偏重，单人纯加密团队往往显得过重，见[LEAN 引擎架构卡](lean-engine-architecture.md)。 |
| **国内期货/全市场：`vnpy/vnpy`（VeighNa）** | Python/C++ | 国内 CTP 期货、期权与多市场事件驱动实盘框架事实标准。 | 国内实盘接口生态无敌；偏执行框架而非现代截面 ML 投研栈。 |
| **国内期货 CTA 子引擎：`vnpy/vnpy_ctastrategy`** | Python | `CtaTemplate → BacktestingEngine → CtaEngine + CTP` 的策略生命周期范本，回测 / 实盘共用一份回调代码。 | 统计口径陷阱：线性年化命名为 `cagr_value`、`annual_days=240` 却用 `√252` 年化下行风险；模板 `fixed_size=1` 与 `close ± 5` 忽略波动率与 `pricetick`，见[国内期货 CTA 引擎卡](china-futures-cta-engineering-vnpy.md)。 |
| **高频逐笔做市：`nkaz001/hftbacktest`** | Rust + Python | 开源界高频做市回测标杆：完整 L2/L3 重建、概率队列位置、行情/报单双边延迟仿真，自带 GLFT/OBI 教程。 | 只要做挂单做市或秒级策略，必须用它或同类队列引擎验真。 |
| **Pine 迁移复现：`PyneSys/pynecore`** | Python（可选 Rust / Cython） | Apache-2.0 的 Pine 运行时桥：import hook 把 docstring 标记 `@pyne` 的模块改写成逐根 K 线执行的 Python 模块，默认关闭 TradingView 的两条 lookahead 通道（高周期请求只给“截至当前”值；盘中重算只给 4 tick 节点上的滚动极值与累计 `(node+1)/4` 成交量），`PYNE_ALLOW_LOOKAHEAD=1` 仅作重绘差分测量。 | 不是离线 `.pine` 解析器：`pyne compile` 走外部 PyneComp API 且需 `PYNESYS_API_KEY`（手工改写免费）；bar magnifier 须显式给 `--timeframe` 才生效；`NOTICE` §4(d) 要求衍生品对用户可见标出 “Powered by PyneSys” 署名。厂商自报的 1,424 个脚本 / 194M 绘图值一致性未经独立审计、且语料上的 lookahead 设置未披露，见[TradingView Pine Script 回测真实度陷阱](../03-backtesting-validation/tradingview-pinescript-backtest-and-repaint-pitfalls.md)。 |

> 上表末行属于 **Pine 策略迁移运行时**这一横切类别，而非第四种独立撮合范式：用于将 Pine 逻辑迁入 Python 生态并做 lookahead 差分验真，三类回测引擎的选型逻辑不变。

---

## 4. 组合优化、风控与绩效归因层

| 项目（GitHub） | 语言 | 核心定位与真实价值 | 适用边界 |
| :--- | :---: | :--- | :--- |
| **`dcajasn/Riskfolio-Lib`** | Python | 覆盖面最广的现代组合优化库（MVO、CVaR、HRP、HERC、NCO、Black-Litterman 与因子风险预算）。 | 底层依赖 `cvxpy`，适合多策略/多资产配置与风险平价研究。 |
| **`skfolio/skfolio`** | Python | `scikit-learn` 风格组合优化库，原生支持与交叉验证、Walk-Forward 管线无缝拼接。 | 极适合防泄露的滚动组合权重回测与超参评估。 |
| **`robertmartin8/PyPortfolioOpt`** | Python | 轻量易用的经典组合优化与协方差收缩（Ledoit-Wolf）库。 | 教学与快速原型顺手，高级约束与尾部风险优化弱于 `Riskfolio-Lib`。 |
| **`cvxgrp/cvxportfolio`** | Python | 斯坦福凸优化组合库（GPL-3.0），把单期 SPO 与多期 MPC 统一成同一个凸问题：alpha 减因子/协方差风险、减交易成本（半价差 + 3/2 次幂冲击 + 按股佣金）、再减融券持有成本，并支持 `terminal_constraint`。 | 少见且完整开源的多期成本模型实现，但默认参数偏乐观：`a=0`（无半价差）、`short_fees=5`（年化 5%，自陈偏乐观）、`FactorNeutral` 作用于总权重而非主动权重、`optimize_hyperparameters(objective='sharpe_ratio')` 是样本内搜索。详见[多期组合优化卡](../05-risk-portfolio/multi-period-portfolio-optimization-and-transaction-costs.md)。 |
| **`ranaroussi/quantstats`** | Python | 一行生成机构级收益/回撤/波动/滚动夏普 HTML 诊断报表（Tearsheet）。 | 快速复盘神器；注意部分年化口径须与加密 365 天日历核对一致。 |
| **`tschm/TinyCTA`** | Python（Polars） | ~620 行的"只输出仓位"助手：Polars EWMA 波动率调整收益并 `clip` 截断、EWMA 相关矩阵按 `shrink` 向单位阵收缩、单位范数风险仓位再除以 EWMA 波动率得现金仓位。 | 无 P&L、执行、展期与成本模型，18★；价值在于把"相关性收缩替代手调 IDM 表"写成最小可读实现，见 [Carver FDM/IDM 卡](../05-risk-portfolio/carver-forecast-scaling-and-idm.md)。 |

---

## 5. 实盘执行、做市与 Rust 低延迟组件层

| 项目（GitHub） | 语言 | 核心定位与真实价值 | 适用边界 |
| :--- | :---: | :--- | :--- |
| **`freqtrade/freqtrade`** | Python | 加密中低频实盘机器人标杆（Telegram 控制、风控保护、回测/Dry-Run/实盘闭环完整）。 | 适合分钟/小时级趋势与均值回归快速落地，不适合亚秒级做市。 |
| **`hummingbot/hummingbot`** | Python/Cython | 加密做市与跨所/DEX 套利最成熟开源框架，接入数十家 CEX 与链上协议。 | 极佳的做市原型与多所执行验证器；拼顶级交易所毫秒级延迟力不从心。 |
| **`enarjord/passivbot`** | Rust + Python | 加密多币种 DCA / 马丁类机器人标杆：钱包敷口硬上限裁剪、次几何加仓、动态间距与 unstuck 认亏四道护栏，回测 / 优化 / 实盘共享同一份入场 / 止盈数学。 | 作为被审计对象而非被推荐策略；回测器 K 线穿价即足额成交、同根先止盈后入场、净值下限代替强平，三项假设系统性偏乐观。 |
| **`pst-group/pysystemtrade`** | Python | 《Systematic Trading》作者开源的多资产期货趋势与波动率目标化系统范本。 | 学习规则化预测合成、工具权重与去杠杆风控的教科书级源码。 |
| **`barter-rs/barter-rs`** / **`OrderBook-rs`** | Rust | 异步多所行情执行框架与线程安全内存订单簿组件。 | 自研 Rust 低延迟加密执行层与 L2 盘口维护的优质参考底座。 |
| **`Polymarket/py-clob-client`** | Python | Polymarket CLOB 官方客户端：EIP-712 订单签名、`neg_risk` 开关切换 exchange / NegRiskAdapter 地址、按 tick 的数量 / 金额取整。 | 签名域由 `neg_risk` 决定，标错即被撮合合约拒单；买方份额向下取整构成隐式成本，见 [Polymarket 套利实战卡](../04-execution-microstructure/polymarket-arbitrage-negrisk-and-oracle-risk.md)。 |
| **`Polymarket/poly-market-maker`** | Python | 预测市场做市参考实现：围绕 CLOB 中价的 $\sqrt{p}$ 恒定函数阶梯报价、3 档 bands、差集撤单 / 补单同步循环。 | AMM 策略按链上余额报价不计在途挂单（重复报价）、`MIN_SIZE=15` 补单死区、配置非法时静默不报价，见[预测市场 CLOB 做市卡](../02-strategies/market-microstructure/prediction-market-clob-market-making.md)。 |
| **`vnpy/vnpy_xt`** | Python | VeighNa 生态的 miniQMT（`xtquant`）交易网关（MIT，v1.4.7，74★）：把券商柜台的行情与交易接进 `vnpy` 事件引擎，仅覆盖沪深北股票。 | 网关不提供历史 K 线（`query_history` 返回空列表）、仅限价单且市价单回报被静默丢弃、没有 `order_remark` 的回报被过滤、仅 Windows；涨跌停一侧盘口为空时五档整体丢失，见[QMT / miniQMT 券商终端卡](qmt-xtquant-broker-terminal-quant-platform.md)。 |
| **`alpacahq/alpaca-mcp-server`** | Python | Alpaca 官方 MCP Server（MIT，v2.4.1，1.2k★，基于 `fastmcp==3.4.7`）：由 OpenAPI 规格 + 手写覆写构建，覆盖美股/加密/期权行情、账户与下单；`security.py::TrustBoundaryMiddleware` 对全量工具输出套 `_alpaca_mcp_security` 信任信封（区分 `api_structured` 与 `external_text`），HTTP 传输默认绑定 `127.0.0.1` 并开 `host_origin_protection=True`。 | **官方券商 MCP 仍属薄协议代理，不是前置风控网关**：① 未设 `ALPACA_TOOLSETS` 时默认加载全部 11 组（64 个 OpenAPI 操作含 6 个历史行情覆写 + 3 个下单覆写 + 5 个文档工具，共 72 工具），把 `external_text` 的 `get_news` 与 `place_*_order`/`close_all_positions`/`update_account_config` 放进同一上下文；② 三个下单工具默认 `type="market"`、无单笔名义限额/日内熔断、`client_order_id` 仅可选；③ `ALPACA_PAPER_TRADE` 判真不含 `.strip()` 且非匹配值静默落入 `live` 端点（fail-open），`get_stock_bars` 默认 `adjustment="raw"`。生产接入须显式裁剪 `ALPACA_TOOLSETS` 并套外置风控网关，见[AI 交易安全护栏](../08-agent-workflows/agent-trading-safety-guardrails.md)。 |
| **`real-logic/aeron`** | Java / C++ | Apache-2.0 低延迟消息传输与 `aeron-cluster` 共识模块；`ConsensusModuleAgent`（`leadershipTermId`、`commitPosition`、`rankedPositions`、心跳超时）、`Election` 状态机与 `LogPublisher` 把会话事件和业务消息写入带任期的复制日志，实现确定性复制状态机。 | **不是策略引擎或交易所撮合内核**：只提供传输、日志复制与会话生命周期基础件；多数派复制延迟受网络 RTT 约束，不保证零丢单切换，见 [撮合引擎高可用复制与订单簿内存结构卡](matching-engine-ha-replication-and-orderbook-structures.md)。 |
| **`LMAX-Exchange/disruptor`** | Java | Apache-2.0 无锁环形缓冲基础库：`Sequence` 用 `LhsPadding`/`Value`/`RhsPadding` 填充字段并配 `VarHandle` 做 volatile/CAS；`RingBufferFields` 要求容量为 2 的幂并用 `sequence & indexMask` 寻址；`SingleProducerSequencer` 通过 `wrapPoint` 与 `gatingSequences` 防覆盖，`BusySpinWaitStrategy` 以 `dependentSequence.get()` 与 `Thread.onSpinWait()` 忙等。 | **进程内并发传输库，不含撮合或风控业务**：忙等会独占物理核，填充隔离不替代整体数据结构布局；2 的幂容量是硬约束，适用边界见 [撮合引擎高可用复制与订单簿内存结构卡](matching-engine-ha-replication-and-orderbook-structures.md)。 |
| **`mzheravin/exchange-core`** | Java | Apache-2.0 撮合内核参考实现：`DisruptorExchangePipeline` 串联 `GroupingProcessor`、并行 journaling / `RiskEngine` R1、`MatchingEngine`、`RiskEngine` R2 与 `ResultsHandler`；`OrderBookDirectImpl` 用 `LongAdaptiveRadixTreeMap<Bucket>` 维护价位桶、`UuidObjectHashtable<DirectOrder>` 维护订单索引、侵入式链表维护同价 FIFO，`LhsPad` 以 128 字节隔离相邻缓存行预取，`SharedPool` 复用 `MatcherTradeEvent` 链。 | **架构学习与撮合语义参考，不是开箱实盘系统**：源码机制不代表生产吞吐或延迟指标；订单簿与锁/复制策略需按自身市场与故障模型验证，见 [撮合引擎高可用复制与订单簿内存结构卡](matching-engine-ha-replication-and-orderbook-structures.md)。 |
| **`AlephTX/aleph-tx`** | Go + Rust + Python | MIT 多所永续执行与研究基础设施（HEAD `cd33f7b`，77★，2026-02 创建）：Go/Rust 共享内存 64B cache-line ABI 与两级退避 Seqlock；消费型 Typestate 订单管线 + 线性 RAII `ReleaseGuard`/`AtomicU64` 账本 + `UnifiedOms` `PendingFillCoverage` 最坏敞口守恒；流动性域与风险域分离（`allow_shared_risk_domain`、Robinhood Chain `466324`）；`flock` 单次封存评估网关与恰好 8 工具的纯 stdlib 只读审计 MCP。 | 工程原语可复用但仓库年轻（77★），非开箱盈利或实盘背书；部分 runner（`lighter_inventory_mm.rs`）仍走独立 `OrderTracker`，存在 `disarm_guard()`/`release_terminal()` 与淘汰即放行逃生舱；`CROSS_VENUE.md` 将 BULK 标为只读而 `venue_port_live_bulk.rs` 已实装适配器；仅部分 runner 统一 OMS、回放受 L2 队列假设限制，`/var/lib/aleph-vault` 未外部审计。详见 [AlephTX 架构审计卡](aleph-tx-architecture.md)。 |

---

## 6. 高频微结构实证、仿真与 LOB 深度学习专项

| 项目（GitHub） | 核心方向 | 独特实战含金量 |
| :--- | :--- | :--- |
| **`DaruFinance/crypto-adverse-selection`** | 逆向选择与 Markout 实证 | 用真实逐笔数据复现 Binance/Bybit/Hyperliquid 被动挂单 10 秒 Markout，直接证伪“裸挂盘口稳赚价差”。 |
| **`jpmorganchase/abides-jpmc-public`** | 多智能体市场仿真（ABIDES） | 摩根大通开源离散事件交易所仿真器，用于研究价格冲击与策略博弈。 |
| **`JJJerome/mbt_gym`** | 模型化强化学习做市环境 | 基于 Cartea-Jaimungal 等解析微结构模型的 OpenAI Gym，专攻做市与最优执行 RL 研究。 |
| **`zcakhaa/DeepLOB-...`** / **`LeonardoBerti00/TLOB`** | LOB 深度学习预测 | CNN-LSTM 与时空双注意力 Transformer 两代订单簿预测开源标杆。 |
| **`nicolezattarin/LOB-feature-analysis`** / **`optimal-exec-hawkes`** | 多档 OFI 与 Hawkes 执行 | Cont-Kukanov-Stoikov 多档 OFI 特征提取与 Hawkes 自激最优执行参考代码。 |
| **`zadescoxp/order-flow-mcp`** | AI Agent 实时订单流 MCP 侧车 | 零 API Key 聚合 10 所加密盘口/衍生品/Spot-Perp CVD 与 `wait_for` 阻塞告警原语；定位是实盘看盘与 Agent 诊断侧车（其清算热力图为固定杠杆启发式、250ms 跨所 Lead/Lag 偏粗，不可替代 HFT 回测/执行引擎）。 |

---

## 7. 高星避坑区（典型陷阱）与“最小可用组合栈”推荐

### 谨慎对待的高星类型（研究可看，切勿直接上实盘）
- **券商终端文档的镜像仓库与无许可证的复现库**：`chengjon/miniqmt`（许可证栏为空）是把迅投 `xtdata` / `xttrader` 厂商文档整包拷贝再加兼容性规格表的镜像，没有独立实现；`fanyufan/xtquant` 的 LICENSE 写 MIT，README 却声明版权归迅投，许可自相矛盾，不是官方仓库。两者只能当作查阅接口签名的线索，不能作为引用或再分发的来源；接口语义以官方文档和 `vnpy/vnpy_xt` 这类许可证明确的实现为准，见[QMT / miniQMT 券商终端卡](qmt-xtquant-broker-terminal-quant-platform.md)。
- **多 LLM Agent 角色扮演交易框架**（`TauricResearch/TradingAgents`）：让“基本面/技术面/风控 Agent 开会投票买卖”适合生成投研简报，但**多 Agent 辩论不会凭空创造正期望 Alpha**，且普遍缺乏严谨复权、滑点与成本约束。`TauricResearch/TradingAgents` 实测（截至 2026-12-20）**126,835 stars / 24,204 forks / Apache-2.0**（默认 `main`，最后推送 2026-12-15），当前 1.0.3 已重构为 research CLI，README 明言 `does not place trades`；论文（Xiao et al. 2025, arXiv:2412.20138v7）3 个月回测无成本/滑点且标的列示不一致——只能当研究与演示框架，见[Multi-Agent LLM 交易框架：TradingAgents 与 FinRobot 的架构边界与回测口径](multi-agent-llm-trading-frameworks-tradingagents-finrobot.md)。
- **四层平台蓝图与报告工作站**（`AI4Finance-Foundation/FinRobot`）：实测（截至 2026-12-20）**8,618 stars / 1,462 forks / Apache-2.0**；`finrobot_autogen` 为 V0 whitepaper 原 AutoGen 代码（educational / not production），`finrobot_equity` 为 V1 报告 web app，`finrobot_desktop` 为 V2 research workstation 且 README 免责声明称不可作为实盘交易建议；`backtrader_adapter.py` 仅建模 US-equity T+0 zero-friction 执行并拒绝 A/HK ticker；论文（Yang et al. 2024, arXiv:2405.14767v2）为四层平台 Whitepaper 与两个演示，无交易执行或扣费实证。同见[Multi-Agent LLM 交易框架：TradingAgents 与 FinRobot 的架构边界与回测口径](multi-agent-llm-trading-frameworks-tradingagents-finrobot.md)。
- **端到端强化学习炒股框架**（如 `FinRL`，现 `AI4Finance-Foundation/FinRL-Trading` 已更名 FinRL-X，4.0k★）：极佳的 RL 学术实验床，但金融时间序列极度非平稳，端到端策略在样本外极易因奖励塑形漏洞与摩擦失真崩溃。源码现状：仅接 Alpaca 单券商、全为市价单、`src/` 无 `tests/` 也无 CI；`alpaca_manager.py::execute_portfolio_rebalance` 取不到报价时回退 `price = 100.0` 定股数，主 rebalance 路径绕过 `_apply_risk_checks`；`backtest_engine.py` 用 `ffill()` + `RunOnDate` 把全部交易日当再平衡日，与实盘按周 rebalance 错配。只可当 RL 教学与反例读码，见[实盘与回测偏差排查手册](../03-backtesting-validation/live-backtest-discrepancy-debugging.md)与[AI 交易安全护栏](../08-agent-workflows/agent-trading-safety-guardrails.md)。
- **内置“高夏普策略”的营销仓库**：凡是 README 首屏贴 500% 年化曲线且不写手续费、滑点与样本外区间者，默认先按过拟合或未来函数排雷。
- **交易所网格 / 马丁 DCA 机器人（含已停更的 FTX 网格仓与二元期权倍投 bot）**：这类仓库的"必胜"来自 K 线穿价即成交、同根先止盈后入场的回测幻觉与有限样本下的高胜率，而不是正期望；只有带敷口硬上限、加仓倍数 < 2、摊低阶段就止损的实现才值得读码，见[Passivbot 架构审计](passivbot-architecture.md)与[马丁格尔 / DCA / 反马丁仓位卡](../05-risk-portfolio/martingale-dca-anti-martingale-sizing.md)。
- **预测市场"跨平台套利 bot"（如 `ImMike/polymarket-arbitrage`，321★）**：费用模型用固定百分比（`polymarket_taker_fee=0.015`、`kalshi_taker_fee=0.01`）加每单固定 gas，与 Kalshi 在 50¢ 附近达峰的费用曲线、CLOB 签名者不付 gas 的现实都不符；`MarketMatcher` 以 0.6 相似度接受"同人物不同预测类型"的配对，会让对冲双腿同输。默认 `default_order_size: 5`（"\$50 budget"）、`mm_enabled: false`，只能当反面教材读，见 [Polymarket 套利实战卡](../04-execution-microstructure/polymarket-arbitrage-negrisk-and-oracle-risk.md)。
- **镜像分发的 A 股"内置完整复权因子"行情库（`hello245m/free-stockdb`，3.3k★，MIT）**：开源部分只是 LevelDB KV 服务的 C++ HTTP 壳——`cpp/src/server.cpp` 单线程 `recv` 8KB 缓冲、无鉴权、响应固定带 `Access-Control-Allow-Origin: *`、`cmd=set` 可直接写库；Python 查询引擎是闭源 `stockdb.pyd`，镜像地址 `sync_url.txt` 只有注释示例，上游行情商、退市 / 幸存者处理与复权因子生成均不在仓库，README 的"清洗 / 退市 / 复权"无对应代码可审。`pybao/stock_sdk.py::_apply_fq_in_memory` 以最新因子为基准做前复权且不调成交量，每次除权后整段历史被改写。只能当"不可审计的 A 股快照"看待，陷阱拆解见[时点数据与复权卡](../03-backtesting-validation/point-in-time-and-corporate-actions.md)。
- **一体化重型 AI 投研-IM-交易打包平台（如 `qusong0627/QuantMind`，2.1k★，AGPL-3.0）**：全仓 4,249 个文件（约 276 MB），`docker-compose.yml` 需同时编排 9 个服务（`db` / `redis` / `quantmind` / `celery-worker` / `celery-beat` / `data-gateway` / `huntly` / `rsshub` / `qwenpaw`），并直接内置 `rd-agent/`（MIT）与改编自 `qlib_rd_loop` 的 `alphaagent/`，另加 `electron/` 与 `bridge/windows/`。其正向边界值得参考：`backend/services/mcp/tools/__init__.py` 仅注册 `meta` / `tasks` / `training` / `inference` / `factor` / `backtest` 6 组非下单工具且 `auth.py` 用 HMAC-SHA256 校验双密钥、`trade_config.py` 默认 `ENABLE_REAL_TRADING=false`、模拟盘 `execution_engine.py` 跟踪涨跌停/停牌与行情延迟。但核心局限同样明显：① **AGPL-3.0 强网络传染许可**，对外托管修改版须开放源码；② 将研究框架、IM 远程代理（`qwenpaw_proxy.py`）、资讯聚合（`huntly` / `rsshub`）与实盘桥接（`qmt_exec_client.py` 经 Redis 阻塞 `brpop` RPC 调 Windows 大 QMT，`broker_client.py` 支持 `bridge`/`redis`/`qmt`/`tdx`/`qmt_exec`/`tiger`/`futu`）绑在同一巨仓，违背“研究栈与执行栈解耦”铁律；③ `factor_materialize_gate.py` 仅以 `mean_rho_by_column` 做值级相关性去重，本身不替代 DSR/PBO/SPA 多重检验门禁；④ `broker_client.py::create_broker` 在未设置 `QMT_CMD_HMAC_SECRET` 时仅打警告并将 `RedisBroker` 降级为不签名模式（fail-open），且 `PaperTradingBroker` 固定 `COMMISSION_RATE = 0.0003`，接入前须按[AI 交易安全护栏](../08-agent-workflows/agent-trading-safety-guardrails.md)逐项加固。
- **AI 量化因子/工作流仓的交付物与回测真实度**：`0xemmkty/QuantMuse`（MIT）README 自称 Production Ready，但根目录提交了 `.coverage`、`test.exe` 与 `data_service.egg-info`，`test.cpp` 仅 Hello C++；dashboards 演示数据用 `np.random.normal` / `rand` 合成收益与价格，`stock_selector.py` 在候选过多时用 `np.random.choice` 随机抽样；`BacktestEngine.run_backtest` 直接把完整 `data` 与 `engine` 传给 `strategy_func(data, self)`，无撮合/滑点/卖空（sell 要求已有多头持仓），仅固定 `commission_rate` 默认 0.001。
- **多模态图表 Agent 的强制方向陷阱**：`Y-Research-SBU/QuantHarness`（MIT）是 LangChain + LangGraph 多 Agent 管线（indicator 含 RSI/MACD/ROC/Stoch/Williams；pattern 生成 K 线图交视觉 LLM；trend 生成带支撑阻力线图交视觉 LLM；decision 汇总），默认 `agent_llm_model=gpt-4o-mini`、`graph_llm_model=gpt-4o`、`temperature=0.1`；`decision_agent` 提示词明确禁止 HOLD、强制立即 LONG/SHORT 并要求给 1.2–1.8 的风险回报比，已读文件未见回测、成本、仓位或风控实现，只是研究原型而非生产系统。
- **无许可证的 LLM + 演化因子挖掘仓**：`QuantaAlpha/QuantaAlpha`（截至 2026-12-20 实测 1,732 stars / 325 forks / `license=null`，最后推送 2026-06-29；零代码摘录，不可再分发或商用）采用 propose/construct/calculate/backtest/feedback 演化循环，默认 Qlib `csi300`（2016–2025，训练 2016–2020 / 验证 2021 / 测试 2022–2025，特征与标签做 `CSRankNorm`），以 `RankIC` 作主排序与父代选择指标，默认 `consistency_enabled: false`，已读核心演化/评估文件未见换手惩罚、DSR/PBO 或全量试验计数门禁。README 展示 MIT 徽标但根目录无 `LICENSE` 文件，声明冲突不构成授权；对应论文 v1/v2→v3/v4 头条数字大幅修订（引用须用 v4 口径），论文与配置对照见 [LLM Agent 自主 Alpha 挖掘](../09-indicators-factors/llm-agent-alpha-mining-coco-alpha-and-quantalpha.md)；详见[公式化因子挖掘陷阱卡](../09-indicators-factors/formulaic-alpha-mining-gp-rl-pitfalls.md)与[LLM Alpha 挖掘过程审计与单次 Holdout 纪律](../03-backtesting-validation/llm-alpha-mining-process-audit-and-single-holdout.md)。
- **过程审计与单次 holdout 最小参考脚手架（非实盘）**：`henryzhangpku/autonomous-quant-researcher`（截至 2026-12-20 实测 11 stars、MIT、最后推送 2026-11-28，小 star 数不构成质量背书）用 declarative JSON 假设、discovery / validation / holdout 单次 holdout、append-only hash-chained ledger 与 `research_only` / `execution_authorized=false` 边界约束研究流程，详见[LLM Alpha 挖掘过程审计与单次 Holdout 纪律](../03-backtesting-validation/llm-alpha-mining-process-audit-and-single-holdout.md)。
- **AGPL-3.0 强网络传染许可的一体化工作流平台**：`PandaAI-Tech/panda_quantflow`（AGPL-3.0）把拖拽节点可视化工作流、回测与交易耦合在同一平台（`src/` 含 `panda_backtest`、`panda_ml`、`panda_plugins`、`panda_schedule`、`panda_server`、`panda_trading`、`panda_web` 与 common/utils，FastAPI + Docker，`@work_node` 装饰器）；`src/panda_backtest/Test.py` 示例默认 `matching_type=1`（0=bar 收盘，1=bar 开盘）、`slippage=0`、`commission_rate=1` 且硬编码作者本机路径，`__init__.py` 初始化 `RemoteLogFactory`。未实读核心撮合/因子/实盘风控引擎，仅就许可与架构耦合给选型边界。
- **用全行业 PyPI 月下载量外推量化实盘采用率（选型基数误区）**：社媒常见“量化七层工具下载量阶梯图”把 `NumPy` / `pandas` / `MCP SDK` / `OpenAI SDK` 等横跨全软件与 AI 行业的通用基础包（且含大量 CI/CD 自动化拉取）与 `NautilusTrader` / `vectorbt` 等垂直量化引擎直接横比，据此宣称“AI Agent / MCP 已成量化栈最大顶层”或把通用 TSFM（`Chronos` / `TimesFM`）直接塞进默认升级路线——这是典型的分母混淆；底层共享库下载量反映的是通用生态覆盖面，而非实盘 Alpha 或生产执行采纳率，TSFM 在金融序列上的真实边界见[时间序列基础模型在量化中的实证边界](time-series-foundation-models-chronos-timesfm-in-quant.md)。

### 最高星 Alpha101 复现的算子语义陷阱
- **`yli188/WorldQuant_alpha101_code`（887★，2019-03 停更）与 `STHSF/alpha101`（190★，MIT）**：前者按单只股票 Series 构造 `Alphas`，`rank` 退化为时序百分位秩（注释掉的 `axis=1` 才是面板版）、`scale` 用全样本绝对值和归一（前视泄露）、`decay_linear` 先 `ffill` 再 `bfill` 以未来值填早期 NaN、`ts_rank` 返回 `[1, window]` 而非 `[0, 1]`、`indneutralize` 无定义，且 `alpha001` 就地别名修改 `self.close`，使 #2–#101 全部读到被篡改的收盘价；后者 `rank(axis=1)` 正确，但 `scale` 的 `sum()` 默认 `axis=0` 沿时间轴泄露、同样 `bfill`。逐算子审计表与 pandas 参考实现见 [WorldQuant 101 卡](../09-indicators-factors/worldquant-101-alphas.md)。

### Agent Skills 生态审计与非开源工具雷达（2026-12 补充）

| 项目/来源 | 类型与许可 | 已核验事实 | 边界与警示 |
| :--- | :--- | :--- | :--- |
| `quantskills`（org）与 `skill-factor-mine` / `skill-backtest-overfit` | Agent Skills 组织；导航仓 `license=null`，抽样以 GPL-3.0 为主 | 323 公开仓（2026-12-20 快照）；导航仓 2,924 stars/352 forks，资产目录快照 228 资产/10 分类/1 端点（2026-12-15）；286 个 `skill-*` 仓中 244 个返回许可（GPL-3.0=213、NOASSERTION=22、MIT=8、Apache-2.0=1），其余 **42 个无许可（保留所有权利）**。`skill-factor-mine` 要求单点假设、先读项目评分宪法、`ITER_NOTE` 四字段（op_type/hypothesis/change/expected）、信号截面 winsorize+z-score 契约与 `abs(ρ)≥0.85` 直接拒；`skill-backtest-overfit` 提供 DSR/PBO(CSCV)/Haircut(Bonferroni/Holm/BHY)/MinTRL 脚本。 | 分发（convey）含 GPL-3.0 内容的衍生作品须以 GPL-3.0 开源，纯后端不分发不触发（区别于 **AGPL-3.0**）；323 仓中大量社区提交、状态多为 listed/待审核，质量参差，不可无脑全量塞入 Agent 上下文；star 与资产数不代表质量或收益，未逐仓审计全部 323 仓。 |
| `VernonOY/alpha-skills` | Agent Skills；Apache-2.0 | 132 stars/23 forks（2026-12-20 快照），HEAD 2026-04-14；9 个 `alpha-*` SKILL.md（discover/evaluate/mine/library/backtest/monitor/report/signal/autopilot）与 **6 篇** knowledge 方法论文档；默认 A 股 Tushare Pro、港股/美股 Yahoo Finance。 | 仅元数据/目录/README 审计，未逐 skill 审代码或复现示例指标；README 营销收益数字不可当业绩证据；Apache-2.0 不背书质量或生产可用性。 |
| `JerryLiu369/awesome-quant-skills` | Skills 目录整理层；MIT（仅本仓整理工作） | 18 stars/14 forks（2026-12-20 快照），HEAD 2026-12-19；README 与 `catalog.json` 自述 363 条目、45 个本地镜像 SKILL.md，分 6 大区并支持 7 种 harness；`NOTICE.md` 明示镜像保留上游许可，含 GPL-3.0/GPL-3.0-only 与需商业 API 后端的 `quant-buddy`。 | 不得把仓库 MIT 套到镜像 SKILL.md；镜像多为摘录，脚本/参考文档多在上游；未逐条验证 363 条外链质量或安全性；定位为目录而非回测/执行引擎，收录不等于质量或收益背书。 |
| `loris.tools` | 非开源工具雷达；仅搜索摘要核验，未审计 | 搜索摘要自述 40+ CEX/DEX 永续资金费率聚合，将 1h/4h/8h 归一化到 8h 做跨所比较，含套利扫描、历史图表/热图、计算器与按双腿历史结算对齐的回测器（计入仓位与滑点）；公开页另提及 Perps Data API 与 60s 更新。 | 直连命中 Vercel Security Checkpoint HTTP 429，未绕过，仅搜索摘要核验；未核实交易所清单、历史覆盖、API 价格/限频与回测实现，不是可审计开源执行引擎。 |
| `zuudot`（逐点交易系统）与 `zuudot/order-executor` | 非开源工具雷达；闭源商业，`order-executor` 源码未公开（Proprietary License） | 官方文档公开可执行开/关仓盘口价差（买入边卖价 vs 卖出边买价）、同名资产面值与结算币种敞口警示、双腿非原子风险、账户预检/杠杆上限/异常滑点自动暂停、只减仓自动平衡与近爆仓自动减仓；支持平台托管与自托管远程执行器（Docker 0.1.0 支持 OKX/Binance/Bybit，密钥本地、只出站 WSS）；开发者 API 暂未开放。 | 未审计执行引擎延迟、成交率与滑点；文档不保证成交或收益；“面值警示”不等于已实现统一倍率归一化；不是可审计开源执行引擎。 |

### 按场景的最小可用开源组合栈
1. **个人中低频多策略研究栈（推荐起步）**：`DuckDB + Parquet`（存储）→ `arch / alphalens-reloaded / vectorbt`（初筛）→ `Riskfolio-Lib / skfolio`（组合权重）→ `NautilusTrader` 或自研极简事件内核（高保真验真与实盘）。
2. **多标的股票/加密截面 ML 栈**：`Qlib`（因子与滚动模型实验）→ `skfolio`（风险约束优化）→ `LEAN` / `vn.py` / `NautilusTrader`（实盘路由）。
3. **高频盘口微结构与做市栈**：`Tardis / Databento`（逐笔数据）→ `hftbacktest`（队列与双延迟仿真）→ `ClickHouse / QuestDB`（Markout 归因）→ `Rust`（`hftbacktest` live / `barter-rs` / 原生 SBE+WS 执行）。

> 完整的 Reuse / Buy / Own 三分红线、四赛道装配表与四阶段渐进交付门禁见[零到一交易系统装配蓝图](zero-to-one-trading-system-blueprint.md)。

---

## 关联卡片

- [多期组合优化与交易成本：SPO / MPC、aim portfolio 与交易净额化](../05-risk-portfolio/multi-period-portfolio-optimization-and-transaction-costs.md)
- [HftBacktest 架构评析：逐笔 L2/L3 数据流、队列与延迟仿真及 Rust 加速](hftbacktest-architecture.md)
- [Passivbot 架构审计：Rust 核心 DCA 机器人与回测真实度边界](passivbot-architecture.md)
- [NautilusTrader 架构评析：Rust 核心 + Python 接口的高保真事件驱动底座](nautilus-trader-architecture.md)
- [AlephTX 架构审计：Go+Rust 共享内存 Seqlock、Typestate OMS 与封存评估网关](aleph-tx-architecture.md)
- [LEAN 引擎架构评析：五阶段 Algorithm Framework、撮合模型分层与自托管摩擦](lean-engine-architecture.md)
- [VectorBT 模拟内核假设与 Commons Clause 边界：同 bar 收盘撮合、现金复用与拒单码](../03-backtesting-validation/vectorbt-simulation-assumptions.md)
- [Qlib 方法论深度评析与加密市场迁移指南](qlib-methodology-and-crypto-migration.md)
- [一人对冲基金（Solo Hedge Fund）：商业经济学、能力边界与多策略对冲架构](one-person-hedge-fund-economics-and-architecture.md)
- [量化数据源、券商 API 与免费替代清单](data-sources-and-brokers.md)
- [国内期货 CTA 引擎工程：vnpy_ctastrategy 生命周期与统计口径陷阱](china-futures-cta-engineering-vnpy.md)
- [QMT / miniQMT（xtquant）券商终端量化平台：双模块架构、T+1 可卖量与网关过滤陷阱](qmt-xtquant-broker-terminal-quant-platform.md)
- [Polymarket 套利实战：NegRisk、py-clob-client 与跨平台 / UMA 风险](../04-execution-microstructure/polymarket-arbitrage-negrisk-and-oracle-risk.md)
- [预测市场 CLOB 做市：三资产库存与 sqrt 恒定函数阶梯](../02-strategies/market-microstructure/prediction-market-clob-market-making.md)
- [零到一交易系统装配蓝图：Reuse / Buy / Own 三分红线、四赛道最小栈与渐进交付门禁](zero-to-one-trading-system-blueprint.md)
- [实盘 OMS 对账与恢复：未知回执分类、启动与周期对账、保护单绑定与硬重启损失矩阵](live-oms-reconciliation-and-recovery.md)
- [随机波动率模型（Heston / SABR）数值陷阱与 QuantLib 核心定价架构](../01-foundations/stochastic-volatility-heston-sabr-and-quantlib.md)
- [顶级量化机构架构对比：多经理 Pod Shop、Center Book、单一大模型池与结构化做市](multi-manager-pod-shop-vs-single-book-architecture.md)
- [TradingView Pine Script 回测真实度陷阱：Broker Emulator 4 路径启发式、request.security 重绘矩阵与合成 K 线成交幻觉](../03-backtesting-validation/tradingview-pinescript-backtest-and-repaint-pitfalls.md)
- [AI 交易系统的平台无关安全护栏原则](../08-agent-workflows/agent-trading-safety-guardrails.md)
- [强类型遗传规划与多目标演化因子挖掘：量纲约束、抗树膨胀、NSGA-II 与 GP-LLM 混合架构](../09-indicators-factors/typed-gp-and-multiobjective-alpha-mining.md)
- [超越日频 OHLCV 的高维金融特征提取：高频降频聚合、路径签名、因果小波与跨资产图溢出](../09-indicators-factors/high-dimensional-financial-feature-extraction.md)
- [Alpha 工厂因子池治理：全生命周期状态机、拥挤衰减检测与动态合成的过拟合边界](alpha-factory-factor-lifecycle-and-dynamic-weighting.md)
- [公式化 Alpha 工厂机构架构与开源因子基准全景：WorldQuant、多经理因子中台与全球复现代码库](alpha-factory-institutions-and-open-source-benchmarks.md)
- [时间序列基础模型（TSFM）在量化中的实证边界：Chronos、TimesFM 源码机制与收益/波动率分化](time-series-foundation-models-chronos-timesfm-in-quant.md)
- [国内外量化研究与策略平台情报图谱：学术转化、社区因子库、实盘平台与信息源排雷](global-and-china-quant-research-portals-landscape.md)
- [多周期重采样因果契约、全球交易日历与时区/DST 工程防线](mtf-resampling-causality-trading-calendars-and-dst.md)
- [GTJA Alpha191 短周期因子基准、算子口径陷阱与跨库复现边界](../09-indicators-factors/gtja-alpha191-benchmark-and-operator-pitfalls.md)
- [协同式 RL、动态组合与人机交互 Alpha 挖掘谱系：AlphaGen、AlphaQCM、AlphaForge 与 Alpha-GPT](../09-indicators-factors/synergistic-rl-alpha-mining-alphagen-alphaqcm-alphagpt.md)
