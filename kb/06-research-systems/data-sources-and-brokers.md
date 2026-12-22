---
id: sys-data-sources-and-brokers
title: "量化数据源、交易所 API 与数据卫生核查清单"
domain: 06-research-systems
subdomain: tooling
kind: tooling
markets: [equities, crypto-spot, crypto-perp, fx, futures]
tags: [data-sources, brokers, apis, tooling, free-data, pit-data, xtquant, a-share]
evidence: practitioner
sources:
  - "Ken French Data Library / FRED / SEC EDGAR / Binance Vision / CCXT Official Documentation"
  - "Vertox (@Vertox_DF) (2026-12-11), X post 2131395871984201920 与数据指南 https://www.vertoxquant.com/p/quant-data-guide（practitioner：data.binance.vision 含 165 个已下架 USDT 本位加密永续、目录约定与 5 分钟 metrics 列名；2026-12-22 核验帖文与指南，未独立下载核验）"
  - "Chen, A. Y. & Zimmermann, T. (2022). *Open Source Cross-Sectional Asset Pricing.* Critical Finance Review, 11(2), 207–264. DOI: 10.1561/104.00000112; OpenSourceAP/CrossSection (GPL-2.0)"
  - "Based on awesome-claude-trading by @RitOnchain (CC BY 4.0, cleaned and restructured)"
  - "hello245m/free-stockdb (MIT; `cpp/src/server.cpp`、`cpp/src/updater.cpp`、`sync_url.txt` 源码审计)"
  - "迅投 xtquant.xtdata / xttrader 公开 SDK 签名与 vnpy/vnpy_xt (MIT, v1.4.7) 源码审计：get_market_data(fill_data, dividend_type)、get_financial_data(report_type)、xt_gateway.py、xt_datafeed.py"
  - "theBigGavin/marketingdashboard (MIT) 源码审计：`server/mcp-server.cjs`（免费爬虫型行情大屏 MCP 的静默口径降级与过期缓存反例）"
  - "AlphaPilot Data Catalog / Docs / Terms / Playbooks（`alphapilot.tech/{data,docs,terms,playbooks}`，截至 2026-12-14 公开 48 表 Schema 与样本行实读）及 `AlphaPilotHQ/alphapilot-plugin`（GitHub `license=null`，仅核查远程 MCP 接入配置）"
  - "Hithink-Tech-Org/Financial-API（MIT, Copyright 2026 HiThink-Tech）审计：LICENSE、README.md、.env.example、skills/hithink-finance-mcp/references/authentication.md、docs/api/a-share/prices.md"
  - "financial-datasets/mcp-server（MIT, Copyright 2025 Financial Datasets）源码审计：LICENSE、server.py、pyproject.toml"
  - "akfamily/akshare (MIT) 与 microsoft/qlib (MIT) 源码审计：stock_hsgt_em.py、index/index_cons.py、stock/research/stock_industry_sw.py、scripts/data_collector/pit/{collector.py,README.md}（详见 ashare-northbound-margin-factors-and-2024-regime-breaks.md 与 ashare-pit-slow-variables-industry-and-universe-pitfalls.md）"
updated: 2026-12-22
summary: "系统梳理股票、宏观、期货期权与加密货币的主流免费/低成本数据源与实盘 API 选型要点，重点标明各免费源的幸存者偏差、修订前视与实盘对接红线。"
---

# 量化数据源、交易所 API 与数据卫生核查清单

> **核心判断**：免费数据足以完成 80% 的策略原型证伪，但**免费数据的最大成本不是钱，而是隐蔽的幸存者偏差与历史修订前视**；未过数据卫生核查就跑回测，所有结论都不可信。

---

## 1. 按资产类别的核心数据源地图

### 股票、基本面与学术因子基准

| 数据源 | 成本 | 核心覆盖 | 主要数据陷阱 |
|---|---|---|---|
| **Yahoo Finance (`yfinance`)** | 免费 | 日线复权 OHLCV、ETF 历史 | **仅含当前存续代码（严重幸存者偏差）**；非官方接口偶发缺口与复权跳变 |
| **SEC EDGAR (`edgartools`)** | 免费 | 美股 10-K/10-Q/8-K/13F 官方原始申报 | 需按 **Filing Date（公告日）** 而非 Fiscal Period End 对齐，否则引入 30–90 天前视 |
| **Polygon / Massive / Databento** | 免费层 / 按量付费 | 美股/期货/期权 1m、逐笔成交与盘口快照（含退市标的） | 历史 Tick/L2 体积大，需用 Parquet + DuckDB 分区存储 |
| **Ken French / AQR / Open Source Asset Pricing** | 免费（`OpenSourceAP/CrossSection` GPL-2.0） | 1926 年起学术因子与 Chen & Zimmermann (2022) 复现的 **319 个**美股横截面特征（原显著 161 个中 `98%` 复现 $t > 1.96$，复现与原 $t$ 值回归斜率 `0.88`、$R^2=82\%$） | 适合做“剥离已知风格因子后是否真有 Alpha”的回归基准；注意复现数据偏重学术样本内构建，实盘须补流动性与做空成本约束 |
| **`hello245m/free-stockdb`（A 股快照镜像）** | 免费（MIT 壳） | A 股日线 / 分钟线与复权因子的本地 LevelDB 快照，经 `manifest.txt` 增量同步 | **上游行情商未披露**（仓库 `sync_url.txt` 只有注释示例），Python 查询引擎闭源 `stockdb.pyd`；退市 / 幸存者处理与复权因子生成均不在仓库，**不可审计**；本地 HTTP 服务无鉴权、`CORS *` 且 `cmd=set` 可写库 |
| **迅投 `xtquant.xtdata`（券商终端行情）** | 随券商终端开通 | 沪深北股票的 K 线 / tick 与财务数据，先 `download_history_data` 落地再查询 | **缺省填充**：`fill_data=True` 把停牌或缺数日填成前收盘价加零成交量的假 K 线；`dividend_type` 缺省不复权；财务数据缺省按报告期而非公告期（前视）；客户端仅 Windows，逐项拆解见[QMT / miniQMT 卡](qmt-xtquant-broker-terminal-quant-platform.md) |
| **`akfamily/akshare`（A 股免费接口聚合）** | 免费（MIT） | 日线 / 财务 / 指数与部分资金面接口的免费聚合 | 北向每日持股明细自 2024-08-19 起停更（代码仅对部分持股函数报错，部分日频/分时接口仍未加断档守卫）；指数成分与权重接口仅返回最新快照；`stock_industry_clf_hist_sw` 读取 SwClass2021 文件且历史覆盖未验证；详见[A 股北向与两融制度断档卡](../09-indicators-factors/ashare-northbound-margin-factors-and-2024-regime-breaks.md)与[A 股 PIT 慢变量卡](../03-backtesting-validation/ashare-pit-slow-variables-industry-and-universe-pitfalls.md) |
| **`microsoft/qlib` PIT 采集器（数据脚本）** | 免费（MIT） | 基于 baostock 的季度 PIT 财务采集与归一化 | `PitNormalize.normalize()` 在缺 `pubDate` 时按自然日 +45 回退且未调用交易日历；`PitCollector.get_data()` 仅接受 `quarterly`，年度 +90 天分支仅在单独调用 `PitNormalize` 时可达，年度累计数据可能提前进入回测；`qlib/data/pit.py` 只做观察时点折叠，不替代真实公告日数据，详见[A 股 PIT 慢变量卡](../03-backtesting-validation/ashare-pit-slow-variables-industry-and-universe-pitfalls.md) |
| **FRED / ALFRED** | 免费 | 80 万+ 宏观经济与利率序列 | **常规 FRED 会事后修订初值**；历史回测必须用 **ALFRED** 获取当时点发布值（PIT） |

### 加密货币与衍生品

| 数据源 | 成本 | 核心覆盖 | 主要数据陷阱 |
|---|---|---|---|
| **`data.binance.vision`（官方归档）** | 免费 | 现货/永续 1m K 线、`aggTrades` 逐笔、`bookTicker`、资金费率、OI/多空比；历史覆盖所有曾上市永续（含 165 个已下架 USDT 本位加密永续，不含 `TRADIFI_PERPETUAL` 股票永续与零成交合约，可做无生存者偏差样本）；按交易对分目录，已完成月份用月文件、最近日期用日文件；5 分钟 metrics 含 `sum_open_interest`、`sum_open_interest_value`、`count_toptrader_long_short_ratio`、`sum_toptrader_long_short_ratio`、`count_long_short_ratio`、`sum_taker_long_short_vol_ratio` | 合约指标（OI/多空比）历史深度短于 K 线；需核对 USDT 与 USDC 合约上线时间与费率差异；下架合约留在归档中但需自行清洗下架日与交割 |
| **CCXT（100+ 交易所统一接口）** | 开源免费 | 实时/历史 K 线、盘口、资金费率与下单执行 | 各交易所 REST 历史深度有限、时间戳单位与 `isBuyerMaker` 语义存在差异 |
| **DefiLlama / CoinGecko / 链上 RPC** | 免费层 / 付费 | TVL、稳定币净流入、DEX 池子与协议收入 | 链上钱包标签常为事后标注；需警惕非交易性内部转账污染 |

### 跨市场免费聚合平台与远程 MCP 数据源（以 `alphapilot.tech/data` 实测为例）

新一代 AI 量化平台开始以“研究数据免费 + 远程 HTTP MCP 拉取”形式提供多市场清洗表（截至 2026-12-14 实读 `alphapilot.tech/data` 共公开 **48 张表**，覆盖宏观 `macro/1d/us` 与 12 期限美债 `treasury/1d/us`、加密 Binance/Hyperliquid 1h/1d K 线与含 `interval_hours` 的资金费率/OI/多空比/协议收入、美股 1d 与含盘前盘后夜盘的 1h K 线及 SEC 原始申报、A 股 2015 起含退市股日线与主要指数每日历史成分股、以及港股日线与财报/除权，经远程 HTTP MCP `https://api.alphapilot.tech/mcp` OAuth 登录接入本地编码代理）。此类多市场免费聚合源极适合早期原型验证，但实测暴露四类结构性边界，接入前必须逐项核验：

1. **同平台异构 PIT 与退市覆盖不对称**：同一目录内不同市场的历史完整性差异极大——例如 `kline/1d/cn` 明确声明含退市股（`delisted stocks included`）且 `index_members/cn` 提供 `start`/`end` 历史成分股区间，而同平台的 `kline/1d/us` 与 `kline/1d/hk` 未声明退市覆盖、`index_members/us` 仅含 `['index', 'symbol']` 当前快照、`metrics_ttm/{us,cn,hk}` 为当日截面快照、港股财报公开样本行出现 `acceptedDate == filingDate == date` 零滞后塌缩（逐项 PIT 排雷见[时点数据与复权卡](../03-backtesting-validation/point-in-time-and-corporate-actions.md)）。
2. **跨交易所历史起点错位**：同属加密模块，`funding/1h/binance` 显式带动态 `interval_hours`（样本行如 `4` 小时）且始于 `2020-01`，但 `kline/1h/hyperliquid` 与 `kline/1h/hyperliquid-spot` 仅始于 `2025-03`（`kline/1d/hyperliquid` 始于 `2023`，`funding/1h/hyperliquid` 始于 `2023-05`）；若把 2020–2024 年基于 Binance 数据的回测直接映射到 Hyperliquid 实盘，等于跨越了原生盘口与流动性空白期。
3. **托管沙盒计费额度耦合实盘敞口**：其官方文档（`/docs`）明示沙盒按分钟计费（实盘 1h 周期约 4 credits/天，当前实盘执行对接 Hyperliquid），且“**额度耗尽后停止对话与研究，运行中的实盘策略会保留现有持仓并停止做任何新决策**”——计费余额不足会演变为“停风控不停仓位”的裸露状态，严禁把托管云沙盒的计费周期耦合进实盘止损链路。
4. **条款与许可证红线**：平台服务条款（`/terms`）仅授予个人或内部业务使用的有限可撤销许可，**禁止未经书面同意复制、转售、再分发或自动抓取**，且对数据准确性与完整性免责；配套仓库 `AlphaPilotHQ/alphapilot-plugin` 未声明开源许可证（`license=null`），仅含远程 MCP 配置清单而无本地可审计计算代码；平台策略广场（`/playbooks`）展示的高收益回测亦未披露全量试验池 $N_{\text{total}}$，不可当作样本外证据直接跟单。

### 官方商业 API 与 MCP 数据源（2026-12 源码审计）

| 来源 | 许可与接入 | 覆盖与边界 |
|---|---|---|
| **`Hithink-Tech-Org/Financial-API`（同花顺官方）** | MIT；托管于 `fuyao.aicubes.cn`（管理页 `fuyao.aicubes.cn/admin`）；REST/MCP 用 `X-api-key`（环境变量 `HITHINK_FINANCE_API_KEY`），CLI/插件支持同花顺账号 OAuth；仓库含 Python SDK、本地 DuckDB `marketdb`、Node CLI 与 Agent Skills | 覆盖 A 股行情/K 线/复权因子/财报/估值/涨跌停池/炸板/连板/龙虎榜、指数板块、公募基金、公开期货期权、港股新股与资讯；**官方 README 明确不含分钟 K、tick、L2、港美股、宏观与新闻原文**；权限与频率以账号授权为准，免费额度与限流阈值未核实，不可按免费无限量假设 |
| **`financial-datasets/mcp-server`** | MIT；基于 FastMCP，封装商业接口 `https://api.financialdatasets.ai`（可选 `FINANCIAL_DATASETS_API_KEY`）；`make_request` 每次新建 `httpx.AsyncClient`（`timeout=30.0`），异常被捕获后直接返回 `{"Error": ...}` | 已读 `server.py` 工具涵盖三大财报（利润表/资产负债表/现金流量表）、当前/历史股价、公司新闻、加密 ticker 与加密价格；调用方必须校验返回键名，否则易把错误文本喂给下游；上游定价、PIT 与复权规则不在客户端仓库可审范围 |

---

## 2. 券商与交易所执行 API 选型清单

| 平台类别 | 代表平台 | 沙盒 / 测试网 | 实盘接入必查项 |
|---|---|---|---|
| **美股 / 多资产券商** | Interactive Brokers (IBKR)、Alpaca、tastytrade | 均提供 Paper/Sandbox | 确认 API 限频、融资融券利率（Short Borrow Fee）、盘前盘后委托类型支持 |
| **加密中心化交易所** | Binance、OKX、Bybit、Kraken、Coinbase | 均提供 Testnet（但流动性失真） | API 密钥必须**禁用提现 + 绑定 IP 白名单**；核对 `GTX/Post-Only`、`reduceOnly` 与 `MARK_PRICE` 条件单语义 |
| **链上永续 / 预测市场** | Hyperliquid、dYdX、Polymarket、Kalshi | Testnet / 小额实测 | 关注签名私钥隔离、Nonce 冲突、链上确认延迟与预言机结算争议 |
| **A 股券商终端** | QMT / miniQMT + `xtquant`（经券商开通） | 终端内“仿真交易”开关，只验证链路与状态机 | `fill_data=True` 填充、`report_type` 缺省 `report_time`（按报告期而非公告期，前视）、复权口径要固定、客户端仅 Windows；回报过滤与 T+1 可卖量见[QMT / miniQMT 卡](qmt-xtquant-broker-terminal-quant-platform.md) |

---

## 3. 入库与回测前数据卫生核查（Data Hygiene Checklist）

1. **复权与退市（PIT Universe）**：股票确认已按拆股/分红复权，且要么纳入退市标的，要么显式声明并量化幸存者偏差上限。
2. **时间戳锚定**：统一转换为 UTC 并以 **Bar Close Timestamp（可交易时刻）** 作为索引，禁止 Open/Close 混拼。
3. **缺口与脏点扫描**：检查 `high < low`、零成交量长平线、异常单根 >50% 脏刺、以及休市/交易所维护窗口断档。
4. **基本面/宏观发布滞后**：财报、COT、宏观 CPI/非农数据一律以**真实可获取时间戳**入表，不按统计归属期对齐。
5. **沙盒与实盘一致性**：交易所 Testnet 盘口深度通常严重失真，测试网只用于验证**状态机、鉴权与异常恢复**，绝不可用于评估滑点或策略收益。

---

## 4. 失效方式与常见陷阱

- **免费源“静默回填/覆盖”**：部分免费 API 会在事后静默修正历史 K 线或退市剔除标的，导致同一脚本隔月重跑结果漂移；生产研究必须将拉取的原始语料按版本号本地冻结（如不可变 Parquet 快照）。
- **把 API 限流当成偶发网络错**：实盘高并发轮询触发 HTTP 418/429 封禁会导致整点漏单或保护单漏挂，必须优先采用 WebSocket 推送 + 共享权重预算控制。
- **免费爬虫型行情大屏 MCP 的静默降级与过期缓存陷阱**：面向人工看盘的开源行情大屏常通过抓取门户公开接口并包一层 MCP 供 AI Agent 调用（源码审计例：`theBigGavin/marketingdashboard` `server/mcp-server.cjs`），为保证大屏“不报错”，其在 `get_money_flow` 东财主源失败时会静默回退至新浪涨跌幅榜 `handleRank("changepercent")`（字段语义从主力资金流被悄然偷换成涨跌幅），且上游退避期默认向调用方返回内存中的过期缓存（stale data）而非抛出异常。这类“优雅降级”对 TV 看板友好，但接入自动化投研或交易决策会静默污染因子与信号；生产级 Agent 数据源必须 **fail-closed + 带数据新鲜度时间戳与源字段契约校验**。

---

## 关联卡片

- [时序数据存储：Parquet、DuckDB 与 ClickHouse 选型](timeseries-storage-parquet-duckdb-clickhouse.md)
- [时点数据（PIT）、复权与公司行动处理](../03-backtesting-validation/point-in-time-and-corporate-actions.md)
- [数据质量审计 SOP](../08-agent-workflows/data-quality-audit-sop.md)
- [AI 交易系统的平台无关安全护栏原则](../08-agent-workflows/agent-trading-safety-guardrails.md)
- [QMT / miniQMT（xtquant）券商终端量化平台：双模块架构、T+1 可卖量与网关过滤陷阱](qmt-xtquant-broker-terminal-quant-platform.md)
- [A 股回测撮合真实度：T+1、分板涨跌停、集合竞价不可撤、填充 K 线与法定费率](../03-backtesting-validation/ashare-backtest-fill-realism-and-frictions.md)
- [行情数据过滤链 L0–L3 与 SIP/直连经济学：Non-Display 费率、DBN 字节布局与加密数据的历史缺口](hft-market-data-hierarchy-sip-direct-feeds-and-source-economics.md)
- [7×24 行情采集与录制架构：Raw-First 帧、A/B 仲裁、重叠重连与开源采集器源码审计](hft-market-data-capture-recorder-and-open-source-collectors.md)
- [国内外量化研究与策略平台情报图谱](global-and-china-quant-research-portals-landscape.md)
- [A 股北向资金与两融因子的 2024 披露断档、做空约束八步收紧与因子退役](../09-indicators-factors/ashare-northbound-margin-factors-and-2024-regime-breaks.md)
- [A 股 PIT 慢变量与股票池状态表：申万 2021 切换、法定披露期限、指数调样与 PE 负值](../03-backtesting-validation/ashare-pit-slow-variables-industry-and-universe-pitfalls.md)
