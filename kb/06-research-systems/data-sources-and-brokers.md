---
id: sys-data-sources-and-brokers
title: "量化数据源、券商 API 与免费替代清单"
domain: 06-research-systems
subdomain: tooling
kind: tooling
markets: [equities, crypto-spot, crypto-perp, fx, futures]
tags: [data-sources, brokers, apis, tooling, free-data]
evidence: practitioner
sources:
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "汇总美股、宏观、期权、加密货币与链上量化常用数据源、券商/交易所 API 及零成本起步替代方案。"
---

# 量化数据源、券商 API 与免费替代清单

## 数据源地图

<sub>[工具](data-sources-and-brokers.md)</sub>

好的研究始于你真正理解的数据。免费数据足够学习使用；在相信结果之前，要了解它的局限。

### 股票与 ETF

| 来源 | 成本 | 说明 |
|---|---|---|
| Yahoo Finance，通过 [yfinance](https://github.com/ranaroussi/yfinance) | 免费 | 日度复权价格，历史较长；非官方，偶有缺口；只有**当前**代码（幸存者偏差） |
| Alpha Vantage | 免费密钥 / 付费 | 价格、基本面、带希腊字母的期权、指标；有面向 Claude 的官方 MCP |
| Massive（原 Polygon） | 免费层 / 付费 | 股票、期权、外汇、加密、新闻；官方 MCP |
| Financial Datasets | 付费 | 为 AI 智能体整理的价格、财报和申报文件 |
| [SEC EDGAR](https://www.sec.gov/edgar/search/) | 免费 | 美国官方申报；使用 [edgartools](https://github.com/dgunning/edgartools) 或 SEC EDGAR MCP |
| 券商 API（Alpaca、IBKR、Zerodha……） | 需开户 | 往往是最好的免费实时数据，见[券商与 API](data-sources-and-brokers.md) |
| quants.md 上的印度市场 | 免费 / 需开户 | 通过 Kite MCP 和社区服务器获取 NSE/BSE |

### 因子与学术数据

| 来源 | 说明 |
|---|---|
| [Ken French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) | 免费的因子收益（市场、规模、价值、动量、盈利能力、投资），可追溯到 1926 年。检查「我的阿尔法是不是只是一个因子？」的必备工具 |
| [AQR datasets](https://www.aqr.com/Insights/Datasets) | 免费的因子和策略收益序列（价值、动量、质量、BAB、时间序列动量） |
| [Open Source Asset Pricing](https://www.openassetpricing.com/) | 200 多个已发表股票收益预测因子的免费复现 |

### 宏观

| 来源 | 说明 |
|---|---|
| [FRED](https://fred.stlouisfed.org/) | 80 万多个美国及全球宏观序列；有面向 Claude 的 FRED MCP。注意数据修订：需要历史时点数据时使用 ALFRED 的历史版本 |
| [World Bank](https://data.worldbank.org/)、[IMF](https://data.imf.org/)、[OECD](https://data.oecd.org/) | 跨国宏观数据 |

### 期货、外汇与期权

| 来源 | 说明 |
|---|---|
| 券商 API（IBKR） | 开户后可获得期货和期权数据 |
| [CBOE](https://www.cboe.com/) | VIX 和指数期权数据，部分免费 |
| QuantConnect | 平台内的大型多资产数据集；官方 MCP |

### 加密与链上

| 来源 | 说明 |
|---|---|
| 通过 [CCXT](https://github.com/ccxt/ccxt) 访问交易所 API | 来自 100 多家交易所的免费 K 线、订单簿、资金费率 |
| CoinGecko | 免费、无需密钥的市场数据；托管 MCP |
| DexPaprika | 30 多条链上的 DEX 池子和交易，无需密钥 |
| [DefiLlama](https://defillama.com/) | TVL、收益率、费用、稳定币；面向 Claude 的技能 |
| Bitquery | 链上交易分析 |
| 0xArchive | Hyperliquid 和 Lighter 的历史订单簿、成交和资金费率 |

值得衡量什么，见[链上数据](../04-execution-microstructure/onchain-data.md)。

### 谁在交易什么（公开申报）

13F 持仓、内部人交易、国会议员交易、空头头寸和巨鲸钱包：hft.md 列出了 **[58 个免费追踪工具](https://hft.md/insider/)**，**[Jane Street 实时终端](https://hft.md/js-live/)**展示 Jane Street 申报的持仓。

### 数据卫生检查清单

- [ ] 已针对拆股/分红复权（或你自己复权）
- [ ] 包含已消亡/退市的资产，或者已承认存在幸存者偏差
- [ ] 时间戳和时区已对齐
- [ ] 历史时点：基本面/宏观数据是**当时**已知的，而不是后来修订的
- [ ] 抽查过：画出来，找找尖峰和平线

---

## 券商、交易所与 API

<sub>[工具](data-sources-and-brokers.md)</sub>

根据 **API**、**模拟交易**、**成本**和**你需要的市场**来选择券商。只有在装好[安全护栏](../08-agent-workflows/agent-trading-safety-guardrails.md)之后，才把它连接到 Claude Code。

| 平台 | 市场 | 模拟交易 | Claude Code 工具 |
|---|---|---|
| **Alpaca** | 美股、ETF、期权、加密 | ✅ 免费 | quants.md/brokers/alpaca |
| **Interactive Brokers（盈透）** | 全球股票、期货、期权、外汇、债券 | ✅ | quants.md/brokers/interactive-brokers |
| **tastytrade** | 美国期权、期货、股票 | 沙盒 | quants.md/brokers/tastytrade |
| **Charles Schwab（嘉信）** | 美股、期权 | 视情况而定 | schwab-mcp |
| **Public / Webull / Robinhood** | 美国多资产 | 视情况而定 | Public · Webull · Robinhood |
| **Zerodha（Kite）** | 印度 NSE/BSE、期货期权 | 通过第三方 | quants.md/brokers/zerodha |
| **Trading 212** | 欧洲/英国股票和 ETF | 模拟账户 | quants.md/brokers/trading212 |
| **MetaTrader 5** | 外汇、差价合约 | 模拟账户 | quants.md/brokers/metatrader |
| **Binance / OKX / Kraken / Bitget / Coinbase** | 加密现货与衍生品 | 测试网 | Binance · OKX · Kraken · Bitget · Coinbase |
| **CCXT**（100 多家交易所） | 加密 | 交易所测试网 | quants.md/brokers/ccxt |
| **Hyperliquid** | 链上永续合约 | 测试网 | quants.md/brokers/hyperliquid |
| **Polymarket / Kalshi** | 预测市场 | — | Polymarket · Kalshi |
| **QuantConnect** | 研究 + 通过多家券商实盘 | ✅ | quants.md/brokers/quantconnect |
| **TradingView** | 图表、Pine Script、提醒 | 模拟 | quants.md/brokers/tradingview |

> 功能、费用和可用性会变化，也因国家而异。开户前请查看各平台官网。

### 选择前要检查什么

- [ ] API 是否文档齐全、稳定、限流友好？
- [ ] 是否有与实盘 API 相同的**模拟/沙盒**环境？
- [ ] API 密钥能否限制权限（禁止提现、IP 白名单、子账户）？
- [ ] 真实成本：佣金、价差、换汇、融券、资金费率、数据费
- [ ] 在你所在地区是否受监管？客户资产如何受保护？

全部 24 个平台及其 MCP 服务器和技能：**quants.md/brokers**

---

## 低成本与免费替代方案

<sub>[工具](data-sources-and-brokers.md)</sub>

学习量化交易不需要每年 2.5 万美元的终端。hft.md 维护着大量定期更新的免费选项清单。下面是各自涵盖的内容：

| 替代…… | 免费清单 | 内容 |
|---|---|---|
| **Bloomberg 终端** | [84 个免费 Bloomberg 替代品](https://hft.md/bloomberg/) | 网页终端、开源终端、免费数据、28 个 Claude 插件、AI 分析师团队 |
| **TradingView（付费版）** | [127 个免费 TradingView 替代品](https://hft.md/tradingview/) | 图表网站、选股器、开源图表库、Pine Script 替代方案、回测器、Claude MCP |
| **付费「聪明钱」数据** | [58 个免费内部人与巨鲸追踪工具](https://hft.md/insider/) | 内部人、对冲基金 13F、政客、卖空者、加密巨鲸、Polymarket 下注者 |
| **自建基金技术栈** | [93 个开源对冲基金系统](https://hft.md/open-hf/) | AI 智能体基金、机器人、回测器和完整量化栈，附许可证和活跃度 |
| **付费课程** | [Quant Tube：11 个直播频道、1,500 多场讲座](https://hft.md/quant-tube/) | 概率、随机微积分、期权、高频、统计、机器学习 |
| **买一整书架的书** | [量化书架：216 本书](https://hft.md/quant-books/) | 从基础到交易的阅读路线 |
| **付费提示词包** | [1,569 个 AI 交易提示词与技能](https://hft.md/prompts/) | 每个的用途、许可证、是否会动用资金 |
| **Jane Street 式学习** | [97 个免费 Jane Street 资源](https://hft.md/jane-street/) | 概率指南、Figgie、模拟面试、谜题、数据集 |
| **价值投资研究工具** | [巴菲特工具包](https://hft.md/warren-buffett/) | 所有致股东信、股东大会视频、提示词、技能和智能体 |
| **Grok 用户** | [315 个交易 Grok 机器人](https://hft.md/grok-bots/) | 交易台、回测、风控、预测市场、期权、加密 |

### 一套 0 元起步组合

| 需求 | 免费选项 |
|---|---|
| 学习 | 本仓库 + [hft.md](https://hft.md) |
| 数据 | [yfinance](https://github.com/ranaroussi/yfinance)、[FRED](https://fred.stlouisfed.org/)、[Ken French 因子](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)、[CCXT](https://github.com/ccxt/ccxt) |
| 研究 | Python + pandas + `code/` 中的脚本 |
| AI 助手 | Claude，配合本仓库的提示词 |
| Claude Code 工具 | quants.md 上的只读 MCP |
| 模拟交易 | 券商模拟账户（例如 Alpaca），见[券商](data-sources-and-brokers.md) |
| 交易日志 | 一个 CSV + [日志提示词](../08-agent-workflows/quant-research-pipeline.md) |
