# Quant Field Notes — 知识总目录 (INDEX)

> 本文件由 `scripts/kb.py build` 从 `kb/**/*.md` 的 YAML Frontmatter 自动生成，请勿手工编辑。
> 当前收录 **83** 张结构化原子知识卡，覆盖 **8** 大量化核心域。

## 快速检索（推荐 Agent 与命令行使用）

```bash
python3 scripts/kb.py query "止损 跳空 滑点" --top 5
python3 scripts/kb.py map
```

## 领域总览

| 领域目录 | 中文名 | English | 卡片数 |
| :--- | :--- | :--- | ---: |
| `01-foundations` | [数理基础与术语](#01-foundations) | Foundations & Glossary | 6 |
| `02-strategies` | [策略家族百科](#02-strategies) | Strategy Library | 45 |
| `03-backtesting-validation` | [回测验证与反过拟合](#03-backtesting-validation) | Backtesting & Validation | 6 |
| `04-execution-microstructure` | [执行微结构与链上机制](#04-execution-microstructure) | Execution, Microstructure & On-Chain | 5 |
| `05-risk-portfolio` | [风控与仓位组合](#05-risk-portfolio) | Risk & Portfolio Construction | 3 |
| `06-research-systems` | [量化系统与模型架构](#06-research-systems) | Research Systems, Models & Data | 10 |
| `07-postmortems-cases` | [外部案例与实证尸检](#07-postmortems-cases) | Postmortems & Empirical Case Studies | 4 |
| `08-agent-workflows` | [AI 辅助量化工作流与护栏](#08-agent-workflows) | Agent Workflows & Safety Guardrails | 4 |

<a id="01-foundations"></a>
## 01-foundations · 数理基础与术语 (Foundations & Glossary)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [术语表](kb/01-foundations/glossary.md) | `—` | `glossary` | `peer-reviewed` | 用平实的语言下定义。词条保留英文原名，方便你在英文资料中查找。 |
| [交易者的机器学习（不自欺版）](kb/01-foundations/machine-learning.md) | `—` | `concept` | `peer-reviewed` | 机器学习在金融中既强大又危险：市场噪声大，数据有限，未来也不像过去。关键技能不是花哨的模型，而是**验证**。 |
| [交易者的期权数学](kb/01-foundations/options-math.md) | `—` | `concept` | `peer-reviewed` | 期权让你交易波动率，而不只是方向。你只需要几个关键概念，不需要完整的随机微积分。 |
| [交易者的概率论](kb/01-foundations/probability.md) | `—` | `concept` | `peer-reviewed` | 交易就是在不确定中反复下注。概率就是描述它的语言。 |
| [交易者的统计学](kb/01-foundations/statistics.md) | `—` | `concept` | `peer-reviewed` | t 统计量 ≈ 夏普比率 × √(年数) |
| [交易者的时间序列](kb/01-foundations/time-series.md) | `—` | `concept` | `peer-reviewed` | 价格是时间上的序列，几乎每个量化概念都在讨论今天与昨天的关系。 |

<a id="02-strategies"></a>
## 02-strategies · 策略家族百科 (Strategy Library)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [商品动量](kb/02-strategies/commodities/commodity-momentum.md) | `commodities` | `strategy` | `peer-reviewed` | 一直在涨的商品往往还会再涨一段时间。 |
| [商品偏度](kb/02-strategies/commodities/commodity-skewness.md) | `commodities` | `strategy` | `peer-reviewed` | 做空像彩票一样的商品，买入负偏度的商品。 |
| [商品套息（期限结构）](kb/02-strategies/commodities/commodity-term-structure.md) | `commodities` | `strategy` | `peer-reviewed` | 买入现货升水（backwardation）的商品，做空期货升水（contango）的商品。 |
| [加密因子（规模、动量）](kb/02-strategies/crypto/crypto-cross-sectional-factors.md) | `crypto` | `strategy` | `peer-reviewed` | 在加密货币的横截面中，小币和近期赢家获得了溢价。 |
| [加密货币趋势跟踪](kb/02-strategies/crypto/crypto-trend-following.md) | `crypto` | `strategy` | `peer-reviewed` | 比特币和以太坊有趋势时跟上，没有时离场。 |
| [资金费率套息 / 期现基差](kb/02-strategies/crypto/funding-rate-basis.md) | `crypto` | `strategy` | `peer-reviewed` | 持有现货，做空永续合约，赚取资金费率。 |
| [货币动量](kb/02-strategies/currencies/currency-momentum.md) | `currencies` | `strategy` | `peer-reviewed` | 一直在升值的货币往往会继续升值。 |
| [货币价值（PPP）](kb/02-strategies/currencies/currency-value.md) | `currencies` | `strategy` | `peer-reviewed` | 买入相对公允价值便宜的货币，卖出昂贵的货币。 |
| [美元套息](kb/02-strategies/currencies/dollar-carry.md) | `currencies` | `strategy` | `peer-reviewed` | 根据美国利差决定做多还是做空美元。 |
| [外汇套息交易](kb/02-strategies/currencies/fx-carry.md) | `currencies` | `strategy` | `peer-reviewed` | 借入低利率货币，投资高利率货币。 |
| [52 周新高动量](kb/02-strategies/equities/52-week-high.md) | `equities` | `strategy` | `peer-reviewed` | 接近 52 周高点的股票会继续向上漂移。 |
| [应计异象](kb/02-strategies/equities/accrual-anomaly.md) | `equities` | `strategy` | `peer-reviewed` | 有现金支撑的利润，胜过由会计应计构成的利润。 |
| [资产增长效应](kb/02-strategies/equities/asset-growth.md) | `equities` | `strategy` | `peer-reviewed` | 资产负债表扩张过快的公司，后来往往令人失望。 |
| [押注低贝塔（BAB）](kb/02-strategies/equities/betting-against-beta.md) | `equities` | `strategy` | `peer-reviewed` | 加杠杆做多低贝塔股票，做空高贝塔股票。 |
| [横截面动量](kb/02-strategies/equities/cross-sectional-momentum.md) | `equities` | `strategy` | `peer-reviewed` | 买入近期赢家，卖出近期输家。 |
| [财报公告溢价](kb/02-strategies/equities/earnings-announcement-premium.md) | `equities` | `strategy` | `peer-reviewed` | 股票在公布财报的那几周里，收益异常地高。 |
| [行业 / 板块动量](kb/02-strategies/equities/industry-momentum.md) | `equities` | `strategy` | `peer-reviewed` | 轮动到正在领涨的板块。 |
| [低波动异象](kb/02-strategies/equities/low-volatility.md) | `equities` | `strategy` | `peer-reviewed` | 平淡安静的股票，收益和疯狂的股票差不多，风险却更低。 |
| [隔夜收益与日内收益](kb/02-strategies/equities/overnight-vs-intraday.md) | `equities` | `strategy` | `peer-reviewed` | 股票收益到底来自一天中的哪个时段？ |
| [配对交易](kb/02-strategies/equities/pairs-trading.md) | `equities` | `strategy` | `peer-reviewed` | 两兄弟走散时，押注它们会重新走到一起。 |
| [PCA 统计套利](kb/02-strategies/equities/pca-statistical-arbitrage.md) | `equities` | `strategy` | `peer-reviewed` | 对冲掉市场的隐藏因子，交易剩下的部分。 |
| [Piotroski F 分数](kb/02-strategies/equities/piotroski-f-score.md) | `equities` | `strategy` | `peer-reviewed` | 用 9 分会计检查清单，把真正的便宜股和价值陷阱分开。 |
| [财报公布后漂移（PEAD）](kb/02-strategies/equities/post-earnings-drift.md) | `equities` | `strategy` | `peer-reviewed` | 财报大幅超预期之后，价格会朝同一方向持续漂移数周。 |
| [质量 / 毛利率](kb/02-strategies/equities/quality-profitability.md) | `equities` | `strategy` | `peer-reviewed` | 盈利强、稳定、财务稳健的公司表现更好。 |
| [残差动量](kb/02-strategies/equities/residual-momentum.md) | `equities` | `strategy` | `peer-reviewed` | 剔除市场和因子噪声后的动量，崩盘更少。 |
| [空头头寸信号](kb/02-strategies/equities/short-interest.md) | `equities` | `strategy` | `peer-reviewed` | 被大量做空的股票往往跑输；很少被做空的表现不错。 |
| [短期反转](kb/02-strategies/equities/short-term-reversal.md) | `equities` | `strategy` | `peer-reviewed` | 上周的输家会反弹，上周的赢家会回吐。 |
| [规模（小盘股溢价）](kb/02-strategies/equities/size-small-caps.md) | `equities` | `strategy` | `peer-reviewed` | 小公司历史上赚得更多，但有前提条件。 |
| [月末效应](kb/02-strategies/equities/turn-of-the-month.md) | `equities` | `strategy` | `peer-reviewed` | 股市的大部分收益集中在月末前后。 |
| [价值（账面市值比）](kb/02-strategies/equities/value-book-to-market.md) | `equities` | `strategy` | `peer-reviewed` | 长期来看，便宜的股票历史上跑赢昂贵的股票。 |
| [做市（Avellaneda–Stoikov）](kb/02-strategies/market-microstructure/market-making.md) | `market-microstructure` | `strategy` | `peer-reviewed` | 双边报价，赚取价差，管理库存。 |
| [最优执行（VWAP / 执行落差）](kb/02-strategies/market-microstructure/optimal-execution.md) | `market-microstructure` | `strategy` | `peer-reviewed` | 如何买入大额仓位而不把价格推向对自己不利的方向。 |
| [订单流 / 订单簿失衡](kb/02-strategies/market-microstructure/order-book-imbalance.md) | `market-microstructure` | `strategy` | `peer-reviewed` | 盘口买方压力更大，往往预示价格上涨。 |
| [预测市场错误定价](kb/02-strategies/market-microstructure/prediction-market-mispricing.md) | `market-microstructure` | `strategy` | `peer-reviewed` | 价格就是概率：当你的概率更准时交易。 |
| [双动量](kb/02-strategies/multi-asset/dual-momentum.md) | `multi-asset` | `strategy` | `peer-reviewed` | 在美股和全球股票中选更强的，而且它必须跑赢现金。 |
| [万圣节效应（「五月卖出」）](kb/02-strategies/multi-asset/halloween-sell-in-may.md) | `multi-asset` | `strategy` | `peer-reviewed` | 股票的大部分收益出现在 11 月到 4 月。 |
| [R-Breaker 日内突破与反转策略](kb/02-strategies/multi-asset/r-breaker.md) | `multi-asset` | `strategy` | `practitioner` | 基于前一周期高低收计算 6 条关键价格线，将趋势突破（空仓入场）与两步确认反转（持仓遇极端区回落）结合的经典日内策略，但高换手极度依赖低手续费执行。 |
| [风险平价](kb/02-strategies/multi-asset/risk-parity.md) | `multi-asset` | `strategy` | `peer-reviewed` | 在资产类别之间平衡风险，而不是平衡金额。 |
| [时间序列动量（趋势跟踪）](kb/02-strategies/multi-asset/time-series-momentum.md) | `multi-asset` | `strategy` | `peer-reviewed` | 每个市场单独看：一直在涨就做多，一直在跌就做空。 |
| [趋势过滤资产配置（10 个月均线）](kb/02-strategies/multi-asset/trend-filter-asset-allocation.md) | `multi-asset` | `strategy` | `peer-reviewed` | 只在资产价格高于 10 个月均线时持有它。 |
| [价值 + 动量无处不在](kb/02-strategies/multi-asset/value-and-momentum-everywhere.md) | `multi-asset` | `strategy` | `peer-reviewed` | 在每个资产类别中结合便宜和趋势；二者相互对冲。 |
| [波动率管理组合](kb/02-strategies/multi-asset/volatility-targeting.md) | `multi-asset` | `strategy` | `peer-reviewed` | 市场疯狂时少冒险，平静时多冒险。 |
| [离散度交易](kb/02-strategies/options-volatility/dispersion-trading.md) | `options-volatility` | `strategy` | `peer-reviewed` | 卖出指数波动率，买入个股波动率：押注相关性。 |
| [VIX 期货基差](kb/02-strategies/options-volatility/vix-futures-basis.md) | `options-volatility` | `strategy` | `peer-reviewed` | 交易 VIX 期货与现货 VIX 之间的差距。 |
| [波动率风险溢价（卖出看跌期权）](kb/02-strategies/options-volatility/volatility-risk-premium.md) | `options-volatility` | `strategy` | `peer-reviewed` | 期权的定价通常预期了比实际更大的波动；卖方赚取差额。 |

<a id="03-backtesting-validation"></a>
## 03-backtesting-validation · 回测验证与反过拟合 (Backtesting & Validation)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [真正重要的指标](kb/03-backtesting-validation/backtest-metrics.md) | `—` | `concept` | `practitioner` | `code/` 中的脚本会打印这样一张表（数字仅为示例）： |
| [回测上线前检查清单](kb/03-backtesting-validation/preflight-checklist.md) | `—` | `checklist` | `practitioner` | 把它复制到你的项目里，在相信结果之前诚实地逐项打勾。 |
| [12 个回测陷阱](kb/03-backtesting-validation/twelve-backtest-pitfalls.md) | `—` | `pitfall` | `practitioner` | 每一个都曾让某个策略在纸面上光彩夺目、实盘却亏钱。每一个都包括：**是什么**、**如何发现**、**如何修正**。 |
| [回测引擎真实度 6 大失真陷阱与修复准则](kb/03-backtesting-validation/backtest-engine-realism-pitfalls.md) | `engine-realism` | `pitfall` | `empirical` | 回测收益虚高往往不是策略本身有效，而是引擎在跳空穿价止损、Maker/Taker 费率极性、滑点静默失效、限价裸触成交与保证金强平上制造了空气收益。 |
| [改策略前的交易亏损病因体检框架（Trade Autopsy）](kb/03-backtesting-validation/trade-loss-forensics.md) | `forensics` | `checklist` | `peer-reviewed` | 实盘或回测出现亏损时，切忌凭直觉盲目改止损或加过滤；应先通过执行缺口对账、MAE/MFE 死因分型、入场优势比、插针审计、连亏聚簇与因果元标签定位真正病因。 |
| [6 层反过拟合与跨标的零重调审计框架](kb/03-backtesting-validation/overfitting-six-layer-audit.md) | `overfitting` | `checklist` | `peer-reviewed` | 单看全样本复利收益和夏普极易自欺；任何策略改动或新参数上线前，必须依次通过复利去偏、样本外分期、离群刀切、多重检验(DSR/PBO/SPA)、参数高原与未触碰跨标的零重调 6 层守门。 |

<a id="04-execution-microstructure"></a>
## 04-execution-microstructure · 执行微结构与链上机制 (Execution, Microstructure & On-Chain)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [Maker-First 被动限价执行与逆向选择控制](kb/04-execution-microstructure/maker-first-and-adverse-selection.md) | `execution` | `concept` | `empirical` | 对高换手策略而言，将开仓与常规平仓由市价 Taker 切换为受控的 Maker-First 被动挂单，往往比调优信号参数具有更高确定性的零过拟合收益，但保护性止损绝不可改为被动单。 |
| [CEX 交易费率优化与交易对选择策略](kb/04-execution-microstructure/cex-fees-and-symbol-selection.md) | `fees` | `concept` | `practitioner` | 高换手加密策略中手续费可吃掉过半毛利；选对计价币对（如低/零 Maker 费率的 USDC 永续）、叠加平台币折扣并配合受控限价单，同时兼顾盘口深度，是最直接的零过拟合增厚。 |
| [面向量化的 DeFi 与 AMM](kb/04-execution-microstructure/defi-and-amms.md) | `onchain` | `concept` | `practitioner` | Uniswap v2 式的池子持有两种代币，储备分别为 x 和 y，并保持二者乘积不变。价格为 y / x。买入代币 X 会移出 X、加入 Y，于是价格沿曲线移动：大额交易会大幅推动价格（**价格冲击**）。 |
| [链上数据](kb/04-execution-microstructure/onchain-data.md) | `onchain` | `concept` | `practitioner` | 区块链是公开的数据库：每一笔转账、兑换和清算都有记录。这是一个独特的数据源，但网上看到的大多数「链上阿尔法」都是未经检验的故事。像对待其他信号一样对待它：假设 → 诚实的回测。 |
| [预测市场](kb/04-execution-microstructure/prediction-markets.md) | `onchain` | `concept` | `practitioner` | 我的概率估计是否比市场**校准得更好**，并且差距超过手续费 + 价差？ |

<a id="05-risk-portfolio"></a>
## 05-risk-portfolio · 风控与仓位组合 (Risk & Portfolio Construction)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [回撤与崩盘](kb/05-risk-portfolio/drawdowns-and-crashes.md) | `—` | `concept` | `practitioner` | 所需涨幅 = 1 / (1 − 亏损) − 1。📘 [亏损回本（3D）](https://hft.md/formulas/mental-math/loss-recovery/) |
| [凯利公式](kb/05-risk-portfolio/kelly-criterion.md) | `—` | `concept` | `peer-reviewed` | f\\* = p − q / b |
| [仓位管理](kb/05-risk-portfolio/position-sizing.md) | `—` | `concept` | `practitioner` | 仓位 =（权益 × 风险 %）/（入场价 − 止损价） |

<a id="06-research-systems"></a>
## 06-research-systems · 量化系统与模型架构 (Research Systems, Models & Data)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [AI Agent 加密量化技术栈与确定性边界](kb/06-research-systems/ai-agent-quant-boundaries.md) | `architecture` | `architecture` | `practitioner` | AI Agent 应该作为研究、诊断、监控与复盘的辅助侧车，而真正触碰资金的下单、风控与状态机必须由 100% 确定性代码作为主控制面。 |
| [加密量化系统五层架构总图](kb/06-research-systems/crypto-quant-five-layer-architecture.md) | `architecture` | `architecture` | `practitioner` | 从数据准备、研究验证、研究自动化、组合与风险、执行与运营五层划分加密量化系统边界，避免把研究探索、回测验证和实盘资金控制揉成一团。 |
| [程序化交易栈 vs 真正的量化研究栈](kb/06-research-systems/quant-research-stack-overview.md) | `architecture` | `architecture` | `practitioner` | 接行情、写规则、跑回测、连交易所只是程序化交易栈；真正的量化研究栈必须一等公民地支持特征工程、因子评分诊断、横截面排序、组合优化与实验管理。 |
| [RD-Agent 与量化研究自动化层的定位边界](kb/06-research-systems/rd-agent-and-research-automation.md) | `automation` | `architecture` | `practitioner` | RD-Agent 不是直接接交易所的交易机器人，而是围绕“提假设→写代码→跑实验→看反馈→迭代”构建的研发自动化层；它必须架在诚实回测与严格反过拟合门禁之上。 |
| [开源量化生态项目横向评析](kb/06-research-systems/open-source-quant-projects-landscape.md) | `ecosystem` | `architecture` | `practitioner` | 从工程成熟度与落地可行性将主流开源量化项目分为三档：生产级基础设施（Qlib / LEAN / VeighNa）、研究与演示型多 Agent/RL 框架（TradingAgents / FinRL）以及偏教学原型项目。 |
| [面向 CEX 中低频研究的加密因子层设计](kb/06-research-systems/crypto-factor-layer.md) | `factors` | `architecture` | `practitioner` | 加密量化不应机械照搬股票因子库，而应以动量、波动、流动性为主干，叠加 funding、basis、open interest 等加密原生状态变量，并严格区分方向性 Alpha 与拥挤度风控叠层。 |
| [Qlib 方法论深度评析与加密市场迁移指南](kb/06-research-systems/qlib-methodology-and-crypto-migration.md) | `frameworks` | `architecture` | `practitioner` | Qlib 不是实盘执行引擎，而是面向 AI/ML 的量化研究操作系统；迁移到加密市场应借其分层研究链路、Score 评价体系与滚动实验纪律，而绝不照搬其股票默认标签与 Alpha158 配置。 |
| [为什么 Transformer 在股票/低信噪比金融预测中常不敌树模型](kb/06-research-systems/transformer-vs-tabular-in-quant.md) | `modeling` | `concept` | `empirical` | 低信噪比、非平稳且高度表格化的因子排序任务，归纳偏置天然偏向 GBDT（LightGBM/XGBoost）与轻量时序模型；Transformer 参数过重且易拟合过期噪声，不能盲目迷信大模型。 |
| [量化数据源、券商 API 与免费替代清单](kb/06-research-systems/data-sources-and-brokers.md) | `tooling` | `tooling` | `practitioner` | 汇总美股、宏观、期权、加密货币与链上量化常用数据源、券商/交易所 API 及零成本起步替代方案。 |
| [量化系统 10 维度技术选型指南](kb/06-research-systems/quant-tech-stack-selection.md) | `tooling` | `architecture` | `practitioner` | 用成熟开源组件搭建量化研究栈，不为基础设施重造轮子：Pandas 研究 + Polars ETL + Parquet/DuckDB 存储 + 薄研究引擎配合专业执行仿真框架做交叉验证。 |

<a id="07-postmortems-cases"></a>
## 07-postmortems-cases · 外部案例与实证尸检 (Postmortems & Empirical Case Studies)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [案例拆解：Nefedov (2026) 加密因子夏普幻觉、消融阶梯与容量冲击](kb/07-postmortems-cases/case-nefedov-2026-illusory-sharpe.md) | `academic-audit` | `case-study` | `peer-reviewed` | 用 S1→S5 五级消融阶梯、累计试验数 N 校正与平方根市场冲击模型，定量剥离加密量化回测中由成本低估、数据窥探和流动性容量制造的虚假夏普。 |
| [案例拆解：raphaelbgr/falsification-log（假设证伪日志与执行现实主义）](kb/07-postmortems-cases/case-falsification-log.md) | `postmortem` | `case-study` | `empirical` | 以“主动证伪而非寻找证据”为核心的量化研究纪律：通过 12 项杀伤测试与 8 步否决清单在投入开发前快速枪毙脆弱假设，并警惕 K 线采样频率与真实轮询执行脱节。 |
| [案例拆解：djctwo/forex-postmortem（7 个月外汇自动化系统实盘尸检）](kb/07-postmortems-cases/case-forex-postmortem.md) | `postmortem` | `case-study` | `empirical` | 公开真实亏损账本的 7 个月外汇 EA 尸检：事前写死量化退出门禁，并用“同入场 + 事后上帝视角最优出场”反事实上限，彻底证伪系统入场边际并果断止损关停。 |
| [案例拆解：clee12111/polymarket-autopsy（135 倍模拟盘幻觉与测量 Bug 尸检）](kb/07-postmortems-cases/case-polymarket-autopsy.md) | `postmortem` | `case-study` | `empirical` | 45 天预测市场量化机器人尸检：三类测量 Bug 将模拟盘收益虚增 135 倍，且模拟盘期望与实盘期望呈显著负相关（ρ = -0.43）——“高收益第一秒必疑 Bug”。 |

<a id="08-agent-workflows"></a>
## 08-agent-workflows · AI 辅助量化工作流与护栏 (Agent Workflows & Safety Guardrails)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [面向人类与 AI Agent 的渐进式按需知识库设计范式](kb/08-agent-workflows/agent-knowledge-base-progressive-disclosure.md) | `knowledge-ops` | `architecture` | `empirical` | 把大量文档塞进 Agent 上下文不仅烧 Token，还会显著拉低安全与准确率；正确做法是“编译式原子卡片 + 统一 Frontmatter + 自动生成索引 + 三层渐进式按需检索”。 |
| [平台无关的量化策略 7 步研究流水线](kb/08-agent-workflows/quant-research-pipeline.md) | `research-process` | `checklist` | `practitioner` | 从松散交易想法到小资金实盘的 7 步闭环流程：假设规格化 → 文献转规则 → 诚实回测 → 滚动前推 → 独立挑刺评审 → 模拟盘带护栏验证 → 实盘复盘日志。 |
| [量化策略与回测的独立挑刺审查清单（Skeptic Review）](kb/08-agent-workflows/hostile-quant-review-checklist.md) | `review` | `checklist` | `practitioner` | 以挑剔量化基金经理视角对策略规格、回测代码与实验结果进行冷酷审计的标准化核查清单，要求明确给出 PASS / FIX / REJECT 裁定与下一步必跑测试。 |
| [AI 交易系统的平台无关安全护栏原则](kb/08-agent-workflows/agent-trading-safety-guardrails.md) | `safety` | `checklist` | `practitioner` | 把 AI Agent 接入任何行情或交易接口之前必须先建好的 7 条硬护栏：只读先行、默认模拟盘、硬限制写进确定性代码而非提示词、子账户隔离与只追加审计日志。 |
