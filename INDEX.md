# Quant Field Notes — 知识总目录 (INDEX)

> 本文件由 `scripts/kb.py build` 从 `kb/**/*.md` 的 YAML Frontmatter 自动生成，请勿手工编辑。
> 当前收录 **191** 张结构化原子知识卡，覆盖 **9** 大量化核心域。

## 快速检索（推荐 Agent 与命令行使用）

```bash
python3 scripts/kb.py query "止损 跳空 滑点" --top 5
python3 scripts/kb.py map
```

## 领域总览

| 领域目录 | 中文名 | English | 卡片数 |
| :--- | :--- | :--- | ---: |
| `01-foundations` | [数理基础与术语](#01-foundations) | Foundations & Glossary | 18 |
| `02-strategies` | [策略家族百科](#02-strategies) | Strategy Library | 69 |
| `03-backtesting-validation` | [回测验证与反过拟合](#03-backtesting-validation) | Backtesting & Validation | 14 |
| `04-execution-microstructure` | [执行微结构与链上机制](#04-execution-microstructure) | Execution, Microstructure & On-Chain | 15 |
| `05-risk-portfolio` | [风控与仓位组合](#05-risk-portfolio) | Risk & Portfolio Construction | 13 |
| `06-research-systems` | [量化系统与模型架构](#06-research-systems) | Research Systems, Models & Data | 18 |
| `07-postmortems-cases` | [外部案例与实证尸检](#07-postmortems-cases) | Postmortems & Empirical Case Studies | 16 |
| `08-agent-workflows` | [AI 辅助量化工作流与护栏](#08-agent-workflows) | Agent Workflows & Safety Guardrails | 10 |
| `09-indicators-factors` | [技术指标与量化因子库](#09-indicators-factors) | Indicators & Alpha Factors | 18 |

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
| [金融特征重要性与替代效应：MDI / MDA / SFI 与聚类特征重要性](kb/01-foundations/feature-importance-mdi-mda-sfi.md) | `afml` | `concept` | `peer-reviewed` | 金融特征高度共线会导致严重替代效应，稀释单个特征的树分裂权重；MDA 必须在样本外计算，而聚类特征重要性通过先分组再打乱解决共线性稀释问题。 |
| [分数阶差分：在平稳性与历史记忆之间寻找平衡](kb/01-foundations/fractional-differentiation.md) | `afml` | `concept` | `peer-reviewed` | 传统一阶整数差分虽能使价格序列平稳，却彻底抹去了长期支撑阻力与趋势记忆；固定窗口分数阶差分通过寻找最小平稳阶数 d*，同时保留最大历史记忆。 |
| [信息驱动 K 线：成交量柱、成交额柱、Tick 不平衡柱 TIB 对比时间柱](kb/01-foundations/information-driven-bars.md) | `afml` | `concept` | `peer-reviewed` | 时间柱按物理时钟等距采样，导致冷清时段过采样而剧烈行情欠采样；成交额柱与信息不平衡柱按市场信息流速率采样，能显著恢复收益正态性与同方差性。 |
| [重叠标签并发度、样本唯一性与序列自助抽样](kb/01-foundations/sample-weights-and-uniqueness.md) | `afml` | `concept` | `peer-reviewed` | 金融标签跨越多个连续时间步且彼此重叠，违反了经典 ML 的 IID 假设；通过并发度加权与序列自助抽样（Sequential Bootstrap）可防止高度冗余样本主导模型训练。 |
| [三栏位标签 Triple-Barrier 与元标签 Meta-Labeling 框架](kb/01-foundations/triple-barrier-and-meta-labeling.md) | `afml` | `concept` | `peer-reviewed` | 三栏位标签用动态波动率止盈/止损与最大持仓时间取代固定周期收益率标签；元标签则把方向预测与仓位大小（是否过滤该信号）解耦为两阶段模型。 |
| [卡尔曼滤波与状态空间模型在动态参数估计中的应用](kb/01-foundations/kalman-filter-state-space.md) | `filtering` | `concept` | `peer-reviewed` | 卡尔曼滤波将时变对冲比率或潜变量建模为不可观测状态，通过预测—更新两步递推实现无回望窗口、无未来函数的在线最优线性估计。 |
| [随机微积分核心：布朗运动、伊藤引理与几何布朗运动 GBM](kb/01-foundations/stochastic-calculus-ito-gbm.md) | `stochastic` | `concept` | `peer-reviewed` | 伊藤引理因布朗运动的非零二次变差产生额外的二阶凸性项，这既是几何布朗运动对数收益产生波动率拖拽的根源，也是期权 Gamma 定价的数学基石。 |
| [极值理论 EVT、肥尾分布与 Copula 尾部相依](kb/01-foundations/extreme-value-theory-and-copulas.md) | `tail-risk` | `concept` | `peer-reviewed` | 金融资产崩盘由极值而非均值主导；极值理论通过 POT/GPD 直接建模尾部形状参数，而 Copula 揭示为何平时不相关的资产会在危机时同时暴跌。 |
| [协整检验：ADF、Engle-Granger 两步法与 Johansen 检验](kb/01-foundations/cointegration-engle-granger-johansen.md) | `time-series` | `concept` | `peer-reviewed` | 相关性只度量短期收益同步，而协整检验寻找非平稳价格序列的平稳线性组合；Engle-Granger 适用于双资产，Johansen 解决多资产协整秩与对称性问题。 |
| [赫斯特指数、方差比检验与趋势/均值回归体制判别](kb/01-foundations/hurst-exponent-and-variance-ratio.md) | `time-series` | `concept` | `peer-reviewed` | 赫斯特指数 H 与 Lo-MacKinlay 方差比检验通过刻画多尺度方差随时间跨度的标度律，量化区分随机游走、持续性趋势与均值回归体制。 |
| [OU 均值回归过程与半衰期 Half-Life 估计](kb/01-foundations/ornstein-uhlenbeck-half-life.md) | `time-series` | `concept` | `peer-reviewed` | Ornstein-Uhlenbeck 过程是连续时间均值回归的标准模型，其离散化对应 AR(1)，半衰期直接决定了配对交易的持仓周期与止损时间窗口。 |
| [GARCH 族模型、EWMA 与 HAR-RV 已实现波动率预测](kb/01-foundations/garch-and-har-rv-volatility.md) | `volatility` | `concept` | `peer-reviewed` | 低频收益率序列用 GARCH/EWMA 捕捉波动率聚集与杠杆效应，而拥有高频数据时 HAR-RV 通过日/周/月三尺度回归即可在样本外稳定击败复杂 GARCH。 |

<a id="02-strategies"></a>
## 02-strategies · 策略家族百科 (Strategy Library)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [商品基差动量与期限曲线内展期套利 Intra-Curve](kb/02-strategies/commodities/commodity-basis-momentum.md) | `commodities` | `strategy` | `peer-reviewed` | 用近月合约与次近月/远月合约过去 12 个月累积动量之差（基差动量）度量期限结构斜率变化，捕捉跨期展期收益与曲线失衡。 |
| [商品裂解价差 Crack Spread 与压榨价差 Crush Spread 统计套利](kb/02-strategies/commodities/commodity-crack-and-crush-spreads.md) | `commodities` | `strategy` | `peer-reviewed` | 利用炼油厂原油-成品油（Crack）与大豆压榨厂大豆-豆粕豆油（Crush）的物理投入产出关系，捕捉加工利润偏离均衡后的均值回归。 |
| [商品动量](kb/02-strategies/commodities/commodity-momentum.md) | `commodities` | `strategy` | `peer-reviewed` | 一直在涨的商品往往还会再涨一段时间。 |
| [商品偏度](kb/02-strategies/commodities/commodity-skewness.md) | `commodities` | `strategy` | `peer-reviewed` | 做空像彩票一样的商品，买入负偏度的商品。 |
| [商品套息（期限结构）](kb/02-strategies/commodities/commodity-term-structure.md) | `commodities` | `strategy` | `peer-reviewed` | 买入现货升水（backwardation）的商品，做空期货升水（contango）的商品。 |
| [期货主力合约换月规则、复权方法与展期成本陷阱](kb/02-strategies/commodities/futures-roll-and-continuous-contracts.md) | `commodities` | `concept` | `practitioner` | 期货合约有到期日，拼接连续序列时必须区分配对换月规则与 Panama 价差复权/比例复权，否则会引入虚假跳空或负价格失真。 |
| [跨交易所资金费率套利与跨所保证金/强平错配风险](kb/02-strategies/crypto/crypto-cross-exchange-funding-arb.md) | `crypto` | `strategy` | `practitioner` | 在低费率交易所做多永续、高费率交易所做空等量永续，对冲价格敞口只赚取资金费率差；核心生死线在于跨所保证金无法互通导致的单边强平错配。 |
| [加密因子（规模、动量）](kb/02-strategies/crypto/crypto-cross-sectional-factors.md) | `crypto` | `strategy` | `peer-reviewed` | 在加密货币的横截面中，小币和近期赢家获得了溢价。 |
| [网格交易与马丁格尔的数学本质：短伽马收益结构与单边破产条件](kb/02-strategies/crypto/crypto-grid-trading.md) | `crypto` | `strategy` | `empirical` | 网格交易本质上是无到期日的被动做市（Short Gamma）：在区间震荡中持续高胜率收割买卖价差，但单边破网时线性或指数级累积逆势库存导致净值非对称崩塌。 |
| [加密永续合约强平瀑布与去杠杆后流动性反弹](kb/02-strategies/crypto/crypto-liquidation-cascade-reversal.md) | `crypto` | `strategy` | `empirical` | 利用加密市场高杠杆连环强平引发的机械市价抛售与盘口真空，在持仓量（OI）剧烈出清且主动抛压衰竭后捕捉流动性回归反弹。 |
| [交易所新币上线高估值衰减与做空结构性风险](kb/02-strategies/crypto/crypto-new-listing-momentum-and-short.md) | `crypto` | `strategy` | `empirical` | 低流通高 FDV 新币上线后常因早期空投抛压与持续解锁稀释呈现长期均值衰减，但极低流通盘使其极易成为做市商与大户联合逼空的重灾区。 |
| [加密货币趋势跟踪](kb/02-strategies/crypto/crypto-trend-following.md) | `crypto` | `strategy` | `peer-reviewed` | 比特币和以太坊有趋势时跟上，没有时离场。 |
| [资金费率套息 / 期现基差](kb/02-strategies/crypto/funding-rate-basis.md) | `crypto` | `strategy` | `peer-reviewed` | 持有现货，做空永续合约，赚取资金费率。 |
| [货币动量](kb/02-strategies/currencies/currency-momentum.md) | `currencies` | `strategy` | `peer-reviewed` | 一直在升值的货币往往会继续升值。 |
| [货币价值（PPP）](kb/02-strategies/currencies/currency-value.md) | `currencies` | `strategy` | `peer-reviewed` | 买入相对公允价值便宜的货币，卖出昂贵的货币。 |
| [美元套息](kb/02-strategies/currencies/dollar-carry.md) | `currencies` | `strategy` | `peer-reviewed` | 根据美国利差决定做多还是做空美元。 |
| [外汇套息交易](kb/02-strategies/currencies/fx-carry.md) | `currencies` | `strategy` | `peer-reviewed` | 借入低利率货币，投资高利率货币。 |
| [伦敦开盘区间突破与跨时区流动性释放](kb/02-strategies/currencies/london-session-breakout.md) | `currencies` | `strategy` | `practitioner` | 利用亚洲盘低波动窄幅箱体与伦敦开盘（08:00 London）机构订单集中释放的结构断层，捕捉早盘单边突破。 |
| [52 周新高动量](kb/02-strategies/equities/52-week-high.md) | `equities` | `strategy` | `peer-reviewed` | 接近 52 周高点的股票会继续向上漂移。 |
| [应计异象](kb/02-strategies/equities/accrual-anomaly.md) | `equities` | `strategy` | `peer-reviewed` | 有现金支撑的利润，胜过由会计应计构成的利润。 |
| [资产增长效应](kb/02-strategies/equities/asset-growth.md) | `equities` | `strategy` | `peer-reviewed` | 资产负债表扩张过快的公司，后来往往令人失望。 |
| [押注低贝塔（BAB）](kb/02-strategies/equities/betting-against-beta.md) | `equities` | `strategy` | `peer-reviewed` | 加杠杆做多低贝塔股票，做空高贝塔股票。 |
| [2 周期 RSI 与趋势过滤超短线均值回归](kb/02-strategies/equities/connors-rsi2-mean-reversion.md) | `equities` | `strategy` | `empirical` | 在 200 日均线确认长期多头趋势的前提下，利用极短周期 RSI(2) 极度超卖（<10）捕捉短期流动性踩踏后的快速反弹。 |
| [基于 Copula 尾部相依的非线性统计套利](kb/02-strategies/equities/copula-pairs-trading.md) | `equities` | `strategy` | `peer-reviewed` | 通过 Sklar 定理分离边缘分布与联合相依结构，利用条件概率 P(U<=u\|V=v) 捕捉非正态、非线性的尾部协同偏离。 |
| [横截面动量](kb/02-strategies/equities/cross-sectional-momentum.md) | `equities` | `strategy` | `peer-reviewed` | 买入近期赢家，卖出近期输家。 |
| [财报公告溢价](kb/02-strategies/equities/earnings-announcement-premium.md) | `equities` | `strategy` | `peer-reviewed` | 股票在公布财报的那几周里，收益异常地高。 |
| [事件驱动爆发枢轴 Episodic Pivot 与 CANSLIM 成长动量选股](kb/02-strategies/equities/episodic-pivot-and-canslim.md) | `equities` | `strategy` | `practitioner` | 结合 CANSLIM 基本面高成长筛选与财报/重磅催化触发的高换手跳空爆发（Episodic Pivot），捕捉机构建仓启动段。 |
| [行业 / 板块动量](kb/02-strategies/equities/industry-momentum.md) | `equities` | `strategy` | `peer-reviewed` | 轮动到正在领涨的板块。 |
| [IBS 日内相对收盘位置均值回归策略](kb/02-strategies/equities/internal-bar-strength.md) | `equities` | `strategy` | `empirical` | 用单根 K 线收盘价在日内高低点中的相对位置 IBS=(C-L)/(H-L) 度量尾盘失衡，低位买入、高位平仓捕捉隔日反弹。 |
| [卡尔曼滤波动态对冲比率配对交易 vs 静态 OLS 协整](kb/02-strategies/equities/kalman-filter-pairs-trading.md) | `equities` | `strategy` | `peer-reviewed` | 将对冲比率 β_t 视为随时间随机游走的隐藏状态，通过卡尔曼滤波在线递推估计价差均值与方差，克服静态 OLS 协整漂移。 |
| [低波动异象](kb/02-strategies/equities/low-volatility.md) | `equities` | `strategy` | `peer-reviewed` | 平淡安静的股票，收益和疯狂的股票差不多，风险却更低。 |
| [开盘区间突破 ORB 与 Noise Area 日内动量](kb/02-strategies/equities/opening-range-breakout.md) | `equities` | `strategy` | `empirical` | 以开盘前 N 分钟高低点或历史分位噪声区（Noise Area）为基准，在量价共振突破时顺势入场并尾盘平仓。 |
| [隔夜收益与日内收益](kb/02-strategies/equities/overnight-vs-intraday.md) | `equities` | `strategy` | `peer-reviewed` | 股票收益到底来自一天中的哪个时段？ |
| [配对交易](kb/02-strategies/equities/pairs-trading.md) | `equities` | `strategy` | `peer-reviewed` | 两兄弟走散时，押注它们会重新走到一起。 |
| [抛物线暴涨衰竭做空策略与逼空风控红线](kb/02-strategies/equities/parabolic-short-exhaustion.md) | `equities` | `strategy` | `practitioner` | 针对无基本面支撑的小盘妖股多日连续加速抛物线拉升，严禁在正面（Front-Side）逆势摸顶，仅在情绪衰竭反面（Back-Side）确认破位后轻仓做空。 |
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
| [Dual Thrust 日内区间突破策略](kb/02-strategies/multi-asset/dual-thrust.md) | `multi-asset` | `strategy` | `practitioner` | 基于前 N 日振幅与开盘价构建上下动态突破阈值，允许不对称系数 $K_1, K_2$ 适配多空结构差异。 |
| [Rob Carver EWMAC 多速度均线差趋势预测](kb/02-strategies/multi-asset/ewmac-trend-forecast.md) | `multi-asset` | `strategy` | `practitioner` | 用多组快慢指数均线差除以价格波动率生成连续预测值，经标准乘数缩放到均值 10、封顶 ±20 后加权合成仓位。 |
| [万圣节效应（「五月卖出」）](kb/02-strategies/multi-asset/halloween-sell-in-may.md) | `multi-asset` | `strategy` | `peer-reviewed` | 股票的大部分收益出现在 11 月到 4 月。 |
| [R-Breaker 日内突破与反转策略](kb/02-strategies/multi-asset/r-breaker.md) | `multi-asset` | `strategy` | `practitioner` | 基于前一周期高低收计算 6 条关键价格线，将趋势突破（空仓入场）与两步确认反转（持仓遇极端区回落）结合的经典日内策略，但高换手极度依赖低手续费执行。 |
| [风险平价](kb/02-strategies/multi-asset/risk-parity.md) | `multi-asset` | `strategy` | `peer-reviewed` | 在资产类别之间平衡风险，而不是平衡金额。 |
| [时间序列动量（趋势跟踪）](kb/02-strategies/multi-asset/time-series-momentum.md) | `multi-asset` | `strategy` | `peer-reviewed` | 每个市场单独看：一直在涨就做多，一直在跌就做空。 |
| [趋势过滤资产配置（10 个月均线）](kb/02-strategies/multi-asset/trend-filter-asset-allocation.md) | `multi-asset` | `strategy` | `peer-reviewed` | 只在资产价格高于 10 个月均线时持有它。 |
| [海龟交易法则：唐奇安通道突破与 ATR 风险单位](kb/02-strategies/multi-asset/turtle-donchian-breakout.md) | `multi-asset` | `strategy` | `practitioner` | 以 20/55 日唐奇安通道捕捉趋势突破，并用 ATR 标准化风险单位 N 统一跨品种仓位与金字塔加仓。 |
| [价值 + 动量无处不在](kb/02-strategies/multi-asset/value-and-momentum-everywhere.md) | `multi-asset` | `strategy` | `peer-reviewed` | 在每个资产类别中结合便宜和趋势；二者相互对冲。 |
| [波动率管理组合](kb/02-strategies/multi-asset/volatility-targeting.md) | `multi-asset` | `strategy` | `peer-reviewed` | 市场疯狂时少冒险，平静时多冒险。 |
| [币本位反向期权 Inverse Options 的非线性 Delta 与损益结构](kb/02-strategies/options-volatility/crypto-inverse-options.md) | `options-volatility` | `strategy` | `practitioner` | 币本位反向期权以 USD 计价但以 BTC/ETH 结算，导致币本位损益曲线呈现 S/(S) 非线性双曲特征，现货与永续对冲时必须扣除期权自身的币本位价值 Delta。 |
| [离散度交易](kb/02-strategies/options-volatility/dispersion-trading.md) | `options-volatility` | `strategy` | `peer-reviewed` | 卖出指数波动率，买入个股波动率：押注相关性。 |
| [Delta 中性 Gamma Scalping：已实现波动率 vs 隐含波动率套利](kb/02-strategies/options-volatility/gamma-scalping.md) | `options-volatility` | `strategy` | `peer-reviewed` | Gamma Scalping 通过对多头期权持续进行 Delta 中性再平衡，把标的日内震荡低买高卖转化为现金流，以覆盖 Theta 租金并赚取 RV 与 IV 之差。 |
| [铁鹰价差 Iron Condor、日历价差与期限斜率交易](kb/02-strategies/options-volatility/options-iron-condor-and-calendar.md) | `options-volatility` | `strategy` | `practitioner` | 铁鹰价差通过买入外翼封顶裸卖宽跨式的尾部风险，而日历价差则通过近远月错配直接交易波动率期限结构的斜率回归。 |
| [波动率偏度 Skew 交易与尾部保护策略](kb/02-strategies/options-volatility/options-skew-and-tail-hedging.md) | `options-volatility` | `strategy` | `peer-reviewed` | 波动率偏度反映市场对左尾崩盘与右尾逼空的不对称定价；偏度交易与尾部保护通过结构化价差在正常期降低持仓租金，并在危机爆发时提供凸性赔付。 |
| [跨式 Straddle 与宽跨式 Strangle 波动率交易](kb/02-strategies/options-volatility/options-straddle-and-strangle.md) | `options-volatility` | `strategy` | `practitioner` | 跨式与宽跨式通过同时买卖同到期日的 Call 与 Put 纯粹押注波动率高低，盈利取决于已实现波动与隐含波动率的差值。 |
| [VIX 期货基差](kb/02-strategies/options-volatility/vix-futures-basis.md) | `options-volatility` | `strategy` | `peer-reviewed` | 交易 VIX 期货与现货 VIX 之间的差距。 |
| [CBOE 无模型 VIX 指数计算与方差互换复制](kb/02-strategies/options-volatility/vix-model-free-calculation.md) | `options-volatility` | `concept` | `peer-reviewed` | VIX 并非某一个平值期权的隐含波动率，而是利用全行权价虚值期权以 1/K^2 加权静态复制 30 天方差互换的无模型隐含方差平方根。 |
| [波动率风险溢价（卖出看跌期权）](kb/02-strategies/options-volatility/volatility-risk-premium.md) | `options-volatility` | `strategy` | `peer-reviewed` | 期权的定价通常预期了比实际更大的波动；卖方赚取差额。 |

<a id="03-backtesting-validation"></a>
## 03-backtesting-validation · 回测验证与反过拟合 (Backtesting & Validation)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [真正重要的指标](kb/03-backtesting-validation/backtest-metrics.md) | `—` | `concept` | `practitioner` | `code/` 中的脚本会打印这样一张表（数字仅为示例）： |
| [回测上线前检查清单](kb/03-backtesting-validation/preflight-checklist.md) | `—` | `checklist` | `practitioner` | 把它复制到你的项目里，在相信结果之前诚实地逐项打勾。 |
| [12 个回测陷阱](kb/03-backtesting-validation/twelve-backtest-pitfalls.md) | `—` | `pitfall` | `practitioner` | 每一个都曾让某个策略在纸面上光彩夺目、实盘却亏钱。每一个都包括：**是什么**、**如何发现**、**如何修正**。 |
| [时点数据 PIT、拆股分红复权与退市偏差](kb/03-backtesting-validation/point-in-time-and-corporate-actions.md) | `data-hygiene` | `pitfall` | `empirical` | 非时点基本面数据、错误的向前/向后复权方式与缺失退市股票收益，会让股票多因子与选股回测产生严重虚高；必须用 PIT 数据库、总收益复权与强制退市惩罚。 |
| [向量化回测 vs 事件驱动回测与双引擎对账](kb/03-backtesting-validation/event-driven-vs-vectorized.md) | `engine-design` | `architecture` | `practitioner` | 向量化回测用矩阵运算实现毫秒级原型筛选，但极易隐含前视偏差与状态失真；事件驱动回测严格按时间推进并还原实盘状态机，二者必须通过双引擎交叉对账消除实现分歧。 |
| [回测引擎真实度 6 大失真陷阱与修复准则](kb/03-backtesting-validation/backtest-engine-realism-pitfalls.md) | `engine-realism` | `pitfall` | `empirical` | 回测收益虚高往往不是策略本身有效，而是引擎在跳空穿价止损、Maker/Taker 费率极性、滑点静默失效、限价裸触成交与保证金强平上制造了空气收益。 |
| [改策略前的交易亏损病因体检框架（Trade Autopsy）](kb/03-backtesting-validation/trade-loss-forensics.md) | `forensics` | `checklist` | `peer-reviewed` | 实盘或回测出现亏损时，切忌凭直觉盲目改止损或加过滤；应先通过执行缺口对账、MAE/MFE 死因分型、入场优势比、插针审计、连亏聚簇与因果元标签定位真正病因。 |
| [超越夏普：Sortino、Calmar、Omega、Ulcer Index 与盈亏期望拆解](kb/03-backtesting-validation/risk-adjusted-metrics-deep-dive.md) | `metrics` | `concept` | `peer-reviewed` | 夏普比率把向上暴涨也当作惩罚项，且对厚尾与回撤持续时间完全失明；评估策略必须联合 Sortino、Calmar、Omega、Ulcer Index、Tail Ratio 与盈亏期望拆解做多维体检。 |
| [6 层反过拟合与跨标的零重调审计框架](kb/03-backtesting-validation/overfitting-six-layer-audit.md) | `overfitting` | `checklist` | `peer-reviewed` | 单看全样本复利收益和夏普极易自欺；任何策略改动或新参数上线前，必须依次通过复利去偏、样本外分期、离群刀切、多重检验(DSR/PBO/SPA)、参数高原与未触碰跨标的零重调 6 层守门。 |
| [实盘与回测偏差的系统排查手册](kb/03-backtesting-validation/live-backtest-discrepancy-debugging.md) | `reconciliation` | `checklist` | `practitioner` | 实盘与回测不一致时，应按时间对齐、数据同源、订单状态机、撮合队列与延迟四层漏斗逐笔对账，优先排查最容易造成系统性单边漂移的执行与时钟误差。 |
| [市场体制识别与结构断点检验：HMM、CUSUM 与波动率分层](kb/03-backtesting-validation/regime-detection-and-structural-breaks.md) | `regimes` | `concept` | `peer-reviewed` | 金融市场在低波牛市、高波震荡与危机崩盘之间切换；通过隐马尔可夫模型 HMM、CUSUM 变点检验与波动率-相关性分层，可提前识别体制漂移并隔离策略失效期。 |
| [合成金融数据、噪声照妖镜与极端压力情景](kb/03-backtesting-validation/synthetic-data-and-stress-scenarios.md) | `stress-test` | `concept` | `peer-reviewed` | 真实历史只有一次样本实现且可能缺失极端黑天鹅；通过合成受控人工序列检验策略逻辑、注入厚尾/闪崩压力情景与纯噪声照妖镜，可在实盘前暴露策略盲区。 |
| [蒙特卡洛路径重排、块自助法与 White 现实检验](kb/03-backtesting-validation/monte-carlo-and-permutation-tests.md) | `validation` | `concept` | `peer-reviewed` | 单条回测曲线的夏普和回撤极度依赖历史偶然路径；通过交易重排、块自助法（Block Bootstrap）与价格序列置换检验，可剥离幸运成分并量化真实统计显著性。 |
| [滚动前推 WFO 与组合清除交叉验证 CPCV](kb/03-backtesting-validation/walk-forward-and-cpcv.md) | `validation` | `concept` | `peer-reviewed` | 普通 K 折交叉验证在金融序列上必遭信息泄漏；滚动前推 WFO 检验时间外推稳定性，CPCV 通过清除与禁运期在多条合成路径上直接测算过拟合概率 PBO。 |

<a id="04-execution-microstructure"></a>
## 04-execution-microstructure · 执行微结构与链上机制 (Execution, Microstructure & On-Chain)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [加密永续合约核心机制：指数价、标记价、自动减仓 ADL 与阶梯保证金](kb/04-execution-microstructure/perp-mechanics-mark-adl-margin.md) | `crypto-perp` | `concept` | `empirical` | 永续合约的强平与未实现盈亏不按最新成交价而是按标记价格结算；大仓位面临阶梯维持保证金率攀升，极端插针行情下保险基金耗尽将触发盈利方强制自动减仓 ADL。 |
| [机构拆单算法：TWAP、VWAP、POV 与 Almgren-Chriss 最优执行](kb/04-execution-microstructure/algorithms-twap-vwap-almgren-chriss.md) | `execution` | `concept` | `peer-reviewed` | 大单直接市价吃单会击穿盘口并暴露意图；TWAP 与 VWAP 按时间或历史成交量曲线均匀拆单，POV 跟踪实时成交占比，Almgren-Chriss 则在冲击成本与价格漂移风险间求解最优执行轨迹。 |
| [Maker-First 被动限价执行与逆向选择控制](kb/04-execution-microstructure/maker-first-and-adverse-selection.md) | `execution` | `concept` | `empirical` | 对高换手策略而言，将开仓与常规平仓由市价 Taker 切换为受控的 Maker-First 被动挂单，往往比调优信号参数具有更高确定性的零过拟合收益，但保护性止损绝不可改为被动单。 |
| [CEX 交易费率优化与交易对选择策略](kb/04-execution-microstructure/cex-fees-and-symbol-selection.md) | `fees` | `concept` | `practitioner` | 高换手加密策略中手续费可吃掉过半毛利；选对计价币对（如低/零 Maker 费率的 USDC 永续）、叠加平台币折扣并配合受控限价单，同时兼顾盘口深度，是最直接的零过拟合增厚。 |
| [高频回测中的概率队列位置与双边延迟建模](kb/04-execution-microstructure/queue-position-and-latency-modeling.md) | `hft-sim` | `concept` | `peer-reviewed` | L2 深度数据不包含逐笔订单编号，无法直接追踪精准排队序号；参考 hftbacktest，必须通过概率队列衰减模型与行情/下单双边延迟分布，才能避免做市与被动单回测的幻影成交。 |
| [市场冲击理论：Kyle's Lambda、Amihud 非流动性与平方根冲击定律](kb/04-execution-microstructure/market-impact-kyle-amihud-sqrt.md) | `impact` | `concept` | `peer-reviewed` | 市场冲击非线性增长且存在跨市场普适的平方根定律；利用 Kyle's Lambda、Amihud 非流动性比率与平方根冲击公式，可在上线前精确测算策略的真实资金容量天花板。 |
| [限价订单簿 LOB 机制、队列优先规则与微价格 Microprice](kb/04-execution-microstructure/lob-queue-priority-and-microprice.md) | `lob` | `concept` | `peer-reviewed` | 限价订单簿通过价格-时间（FIFO）或按比例（Pro-Rata）撮合排队订单；相比简单中间价，按盘口不平衡度加权的 Microprice 能更准确预测短期真实公允价格移动。 |
| [做市核心模型：Avellaneda-Stoikov 与 GLFT 库存偏斜报价](kb/04-execution-microstructure/avellaneda-stoikov-and-glft-mm.md) | `market-making` | `concept` | `peer-reviewed` | 做市商的核心矛盾是赚取买卖价差与承担单边库存暴露之间的权衡；Avellaneda-Stoikov 与 GLFT 通过保留价格（Reservation Price）动态偏斜双边报价，在最优价差下主动消化库存风险。 |
| [面向量化的 DeFi 与 AMM](kb/04-execution-microstructure/defi-and-amms.md) | `onchain` | `concept` | `practitioner` | Uniswap v2 式的池子持有两种代币，储备分别为 x 和 y，并保持二者乘积不变。价格为 y / x。买入代币 X 会移出 X、加入 Y，于是价格沿曲线移动：大额交易会大幅推动价格（**价格冲击**）。 |
| [提议者-构建者分离 PBS、私有 RPC 与 DEX-CEX 套利机制](kb/04-execution-microstructure/mev-pbs-and-orderflow-protection.md) | `onchain` | `concept` | `peer-reviewed` | 链上公共内存池的交易排序透明性催生了三明治抢跑与 DEX-CEX 套利；在 PBS 架构下，链上执行策略必须通过私有 RPC 隐藏订单流，并精确核算构建者贿赂与滑点保护。 |
| [链上数据](kb/04-execution-microstructure/onchain-data.md) | `onchain` | `concept` | `practitioner` | 区块链是公开的数据库：每一笔转账、兑换和清算都有记录。这是一个独特的数据源，但网上看到的大多数「链上阿尔法」都是未经检验的故事。像对待其他信号一样对待它：假设 → 诚实的回测。 |
| [预测市场](kb/04-execution-microstructure/prediction-markets.md) | `onchain` | `concept` | `practitioner` | 我的概率估计是否比市场**校准得更好**，并且差距超过手续费 + 价差？ |
| [集中流动性 AMM、再平衡损失 LVR 与 JIT 流动性博弈](kb/04-execution-microstructure/uniswap-v3-lvr-and-jit.md) | `onchain` | `concept` | `peer-reviewed` | 集中流动性（Uniswap v3）虽然成倍放大手续费资本效率，但也以同样倍数放大了 LP 被套利者收割的再平衡损失 LVR；被动 LP 必须与单区块精准插入的 JIT 流动性激烈竞争。 |
| [知情交易概率 PIN/VPIN 与订单流毒性预警](kb/04-execution-microstructure/vpin-and-order-flow-toxicity.md) | `order-flow` | `concept` | `peer-reviewed` | 当市场出现大量单边知情交易时，做市商与被动挂单方会持续遭受逆向选择损失；VPIN 在成交量时钟下实时度量买卖不平衡占比，用于提前预警流动性枯竭与闪崩。 |
| [交易成本分析 TCA：价差、延迟、市场冲击与逆向选择四项拆解](kb/04-execution-microstructure/slippage-decomposition-tca.md) | `tca` | `checklist` | `empirical` | 把实盘滑点笼统归结为“滑点太大”无法指导优化；标准 TCA 将实施缺口拆解为显性费用、延迟漂移、市场冲击与逆向选择四项，精准定位执行损耗的真正源头。 |

<a id="05-risk-portfolio"></a>
## 05-risk-portfolio · 风控与仓位组合 (Risk & Portfolio Construction)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [回撤与崩盘](kb/05-risk-portfolio/drawdowns-and-crashes.md) | `—` | `concept` | `practitioner` | 所需涨幅 = 1 / (1 − 亏损) − 1。📘 [亏损回本（3D）](https://hft.md/formulas/mental-math/loss-recovery/) |
| [凯利公式](kb/05-risk-portfolio/kelly-criterion.md) | `—` | `concept` | `peer-reviewed` | f\\* = p − q / b |
| [仓位管理](kb/05-risk-portfolio/position-sizing.md) | `—` | `concept` | `practitioner` | 仓位 =（权益 × 风险 %）/（入场价 − 止损价） |
| [止损几何学：固定百分比、ATR 止损、时间止损与追踪锁利的收益分布权衡](kb/05-risk-portfolio/stop-loss-geometry-and-tail-cost.md) | `exits` | `concept` | `empirical` | 止损本身不免费创造 Alpha，而是用胜率与震荡摩擦成本换取右偏分布并截断左尾；不同止损几何形制直接决定策略对假突破与跳空的敏感度。 |
| [波动率拖累 Volatility Drag、杠杆 ETF 复利损耗与路径依赖数学](kb/05-risk-portfolio/volatility-drag-and-leverage-decay.md) | `leverage` | `concept` | `peer-reviewed` | 几何复利增长率等于算术收益减去一半方差（g ≈ μ - σ²/2）；加 L 倍杠杆会使方差放大 L² 倍，导致高波动震荡市下必然出现复利侵蚀。 |
| [危机中的相关性趋 1 陷阱与真正低相关多策略组合构建](kb/05-risk-portfolio/correlation-breakdown-and-diversification.md) | `portfolio` | `pitfall` | `empirical` | 常规市场下的分散化在流动性危机中常瞬间失效（相关性趋 1）；真正抗危机的组合依赖跨机制策略低相关、波动率缩仓与结构性正偏度配置。 |
| [层次风险平价 HRP 与嵌套聚类优化 NCO](kb/05-risk-portfolio/hierarchical-risk-parity-hrp.md) | `portfolio` | `concept` | `peer-reviewed` | HRP 通过相关性聚类与二分递归平价绕开协方差矩阵求逆，NCO 则在簇内优化后再做簇间配置，显著降低样本外权重方差。 |
| [均值方差优化脆弱性、Ledoit-Wolf 协方差收缩与 Black-Litterman 模型](kb/05-risk-portfolio/mvo-shrinkage-and-black-litterman.md) | `portfolio` | `concept` | `peer-reviewed` | MVO 是“误差最大化器”；工程落地必须通过 Ledoit-Wolf 收缩改善协方差病态，并用 Black-Litterman 将市场均衡先验与主观观点贝叶斯融合。 |
| [分层回撤熔断机制 vs 净值曲线择时陷阱](kb/05-risk-portfolio/drawdown-circuit-breakers-and-exit.md) | `risk-control` | `checklist` | `practitioner` | 净值曲线均线择时往往在回撤底部砍仓并错过反弹；实盘应区分“防止破产的分层熔断降仓”与“投机性的策略择时”，并用统计边界判定策略失效。 |
| [Rob Carver 信号标准化、封顶与分散乘数 FDM/IDM 框架](kb/05-risk-portfolio/carver-forecast-scaling-and-idm.md) | `sizing` | `concept` | `practitioner` | Carver 框架将任意策略信号统一标准化为均值绝对值 10、上限 ±20 的 Forecast，再通过 FDM 与 IDM 把分散化红利精确转化为风险预算乘数。 |
| [期货与永续合约保证金仓位计算：名义杠杆、维持保证金缓冲与跨币种联合保证金](kb/05-risk-portfolio/futures-and-margin-sizing.md) | `sizing` | `concept` | `practitioner` | 杠杆交易的仓位上限不由“交易所允许开多少倍”决定，而由“目标风险预算、维持保证金安全垫与最坏跳空情景下不被强平”共同决定。 |
| [VaR 的次可加性缺陷、条件风险价值 CVaR/ES 与压力测试框架](kb/05-risk-portfolio/var-cvar-and-stress-testing.md) | `tail-risk` | `concept` | `peer-reviewed` | VaR 不满足次可加性且对尾部形状盲视，可能惩罚分散化并掩盖爆仓风险；CVaR（期望损失）是一致性风险度量，实盘需叠加历史与假设情景压力测试。 |
| [调仓缓冲区 No-Trade Band 与交易成本“限速规则”](kb/05-risk-portfolio/buffering-and-turnover-speed-limit.md) | `turnover` | `concept` | `practitioner` | 调仓缓冲区只在目标仓位偏离超过阈值时拉回边界，可削减 30–60% 无效换手；限速规则则从源头拦截成本超标的快信号。 |

<a id="06-research-systems"></a>
## 06-research-systems · 量化系统与模型架构 (Research Systems, Models & Data)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [AI Agent 加密量化技术栈与确定性边界](kb/06-research-systems/ai-agent-quant-boundaries.md) | `architecture` | `architecture` | `practitioner` | AI Agent 应该作为研究、诊断、监控与复盘的辅助侧车，而真正触碰资金的下单、风控与状态机必须由 100% 确定性代码作为主控制面。 |
| [加密量化系统五层架构总图](kb/06-research-systems/crypto-quant-five-layer-architecture.md) | `architecture` | `architecture` | `practitioner` | 从数据准备、研究验证、研究自动化、组合与风险、执行与运营五层划分加密量化系统边界，避免把研究探索、回测验证和实盘资金控制揉成一团。 |
| [程序化交易栈 vs 真正的量化研究栈](kb/06-research-systems/quant-research-stack-overview.md) | `architecture` | `architecture` | `practitioner` | 接行情、写规则、跑回测、连交易所只是程序化交易栈；真正的量化研究栈必须一等公民地支持特征工程、因子评分诊断、横截面排序、组合优化与实验管理。 |
| [RD-Agent 与量化研究自动化层的定位边界](kb/06-research-systems/rd-agent-and-research-automation.md) | `automation` | `architecture` | `practitioner` | RD-Agent 不是直接接交易所的交易机器人，而是围绕“提假设→写代码→跑实验→看反馈→迭代”构建的研发自动化层；它必须架在诚实回测与严格反过拟合门禁之上。 |
| [另类数据与金融文本情绪：财报/新闻/链上特征的对齐陷阱与 Alpha 衰减](kb/06-research-systems/alternative-data-and-nlp-sentiment.md) | `data` | `architecture` | `empirical` | 另类数据的成败不取决于模型参数量，而取决于严格的发布时间对齐（PIT）、防 LLM 训练语料前视污染，以及对极短半衰期拥挤 Alpha 的成本约束。 |
| [开源量化生态项目横向评析](kb/06-research-systems/open-source-quant-projects-landscape.md) | `ecosystem` | `architecture` | `practitioner` | 从工程成熟度与落地可行性将主流开源量化项目分为三档：生产级基础设施（Qlib / LEAN / VeighNa）、研究与演示型多 Agent/RL 框架（TradingAgents / FinRL）以及偏教学原型项目。 |
| [中高频交易工程基础：零拷贝、无锁队列、时钟同步、WebSocket 断线重连与幂等状态机](kb/06-research-systems/low-latency-cpp-rust-quant-basics.md) | `engineering` | `architecture` | `practitioner` | 中高频实盘系统的核心竞争力在确定性与异常恢复能力：通过无锁环形队列、零拷贝反序列化、NTP/PTP 时钟校验及幂等订单状态机消除竞态与重复下单。 |
| [面向 CEX 中低频研究的加密因子层设计](kb/06-research-systems/crypto-factor-layer.md) | `factors` | `architecture` | `practitioner` | 加密量化不应机械照搬股票因子库，而应以动量、波动、流动性为主干，叠加 funding、basis、open interest 等加密原生状态变量，并严格区分方向性 Alpha 与拥挤度风控叠层。 |
| [HftBacktest 架构评析：逐笔 L2/L3 数据流、队列与延迟仿真及 Rust 加速](kb/06-research-systems/hftbacktest-architecture.md) | `frameworks` | `architecture` | `practitioner` | HftBacktest 专为高频做市与挂单策略设计，通过精确建模双向网络延迟与多种盘口队列位置模型，揭穿传统 K 线回测中“挂单必成交”的幻觉。 |
| [加密开源执行框架对比：Freqtrade 方向性 CTA vs Hummingbot 做市与套利](kb/06-research-systems/hummingbot-and-freqtrade-comparison.md) | `frameworks` | `architecture` | `practitioner` | Freqtrade 围绕 K 线与 CCXT 打造方向性 CTA/ML 闭环，Hummingbot 则围绕订单簿挂单、CEX/DEX 连接器与做市/套利控制器构建；选型取决于策略微结构。 |
| [ML4T 机器学习交易全链路架构：从数据宇宙、特征工程、因果推断到实盘治理](kb/06-research-systems/ml4t-end-to-end-pipeline.md) | `frameworks` | `architecture` | `practitioner` | ML4T 全链路将金融机器学习拆解为 PIT 数据宇宙、无泄漏特征/标签管道、Purged K-Fold 交叉验证与信号到组合优化的四层架构，核心在防过拟合与可复现治理。 |
| [NautilusTrader 架构评析：Rust 核心 + Python 绑定与回测实盘同构设计](kb/06-research-systems/nautilus-trader-architecture.md) | `frameworks` | `architecture` | `practitioner` | NautilusTrader 以 Rust 实现确定性核心引擎与纳秒级内存消息总线，通过 Cython/PyO3 暴露 Python 策略接口，实现回测与实盘代码的零修改同构运行。 |
| [PySystemTrade 架构评析：Rob Carver 模块化期货 CTA 研究到生产全链路](kb/06-research-systems/pysystemtrade-architecture.md) | `frameworks` | `architecture` | `practitioner` | PySystemTrade 以严格的 DAG 分阶段管道与对象缓存架构，实现了从期货展期拼接、规则标准化到组合配权及 IBKR 自动执行的完整 CTA 闭环。 |
| [Qlib 方法论深度评析与加密市场迁移指南](kb/06-research-systems/qlib-methodology-and-crypto-migration.md) | `frameworks` | `architecture` | `practitioner` | Qlib 不是实盘执行引擎，而是面向 AI/ML 的量化研究操作系统；迁移到加密市场应借其分层研究链路、Score 评价体系与滚动实验纪律，而绝不照搬其股票默认标签与 Alpha158 配置。 |
| [为什么 Transformer 在股票/低信噪比金融预测中常不敌树模型](kb/06-research-systems/transformer-vs-tabular-in-quant.md) | `modeling` | `concept` | `empirical` | 低信噪比、非平稳且高度表格化的因子排序任务，归纳偏置天然偏向 GBDT（LightGBM/XGBoost）与轻量时序模型；Transformer 参数过重且易拟合过期噪声，不能盲目迷信大模型。 |
| [量化时序存储选型：Parquet/DuckDB、ClickHouse、ArcticDB 与 QuestDB 分体量对比](kb/06-research-systems/timeseries-storage-parquet-duckdb-clickhouse.md) | `storage` | `architecture` | `practitioner` | 中小体量投研首选 Parquet+DuckDB 零运维组合；百亿行级 Tick/L2 分析选 ClickHouse 或 QuestDB；千万级窄表版本化存储则由 ArcticDB 胜任。 |
| [量化数据源、券商 API 与免费替代清单](kb/06-research-systems/data-sources-and-brokers.md) | `tooling` | `tooling` | `practitioner` | 汇总美股、宏观、期权、加密货币与链上量化常用数据源、券商/交易所 API 及零成本起步替代方案。 |
| [量化系统 10 维度技术选型指南](kb/06-research-systems/quant-tech-stack-selection.md) | `tooling` | `architecture` | `practitioner` | 用成熟开源组件搭建量化研究栈，不为基础设施重造轮子：Pandas 研究 + Polars ETL + Parquet/DuckDB 存储 + 薄研究引擎配合专业执行仿真框架做交叉验证。 |

<a id="07-postmortems-cases"></a>
## 07-postmortems-cases · 外部案例与实证尸检 (Postmortems & Empirical Case Studies)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [案例拆解：Nefedov (2026) 加密因子夏普幻觉、消融阶梯与容量冲击](kb/07-postmortems-cases/case-nefedov-2026-illusory-sharpe.md) | `academic-audit` | `case-study` | `peer-reviewed` | 用 S1→S5 五级消融阶梯、累计试验数 N 校正与平方根市场冲击模型，定量剥离加密量化回测中由成本低估、数据窥探和流动性容量制造的虚假夏普。 |
| [学术争论尸检：复杂度之美（Kelly et al. vs 简约原则的高维岭回归边界）](kb/07-postmortems-cases/case-virtue-of-complexity-debate.md) | `academic-audit` | `case-study` | `peer-reviewed` | 2024 年 JF 论文宣称参数量远超样本量的高维岭回归能提升美股择时样本外夏普，引发学界激烈反驳：后续复现揭示其收益高度依赖隐式杠杆波动率放大、极小样本窗口与正态特征生成假设。 |
| [案例尸检：2024 日元套息平仓冲击（跨资产负偏度策略的同步流动性抽离）](kb/07-postmortems-cases/case-carry-trade-unwind-yen-2024.md) | `carry-crash` | `case-study` | `empirical` | 2024 年 8 月初日本央行意外加息叠加美国非农走弱，触发全球数千亿美元日元套息交易同步平仓：USD/JPY 急跌 12%、日经 225 单日暴跌 12.4%、VIX 盘中飙升至 65。 |
| [案例尸检：Amaranth 2006（天然气跨期价差过度集中、误判波动率与平仓陷阱）](kb/07-postmortems-cases/case-amaranth-2006.md) | `concentration` | `case-study` | `empirical` | 2006 年 9 月 Amaranth Advisors 因单名交易员在冬季/非冬季天然气跨期价差上押注过高且占市场未平仓量逾半，遭遇价差逆向走阔与清仓无人接盘，两周亏损 66 亿美元清盘。 |
| [案例尸检：FTX 2022 暴雷（中性套利策略的交易所对手方风险与资金分散纪律）](kb/07-postmortems-cases/case-ftx-2022-counterparty-risk.md) | `counterparty` | `case-study` | `empirical` | 2022 年 11 月全球第二大加密交易所 FTX 因挪用客户资产在 48 小时内暂停提现并破产，导致无数原本低风险的资金费率与期现中性套利量化基金瞬间损失 30%–100% 运营资本。 |
| [案例尸检：2007 年 8 月量化地震（拥挤多因子策略的连环去杠杆踩踏）](kb/07-postmortems-cases/case-quant-quake-2007.md) | `crowding` | `case-study` | `peer-reviewed` | 2007 年 8 月初，在美股大盘风平浪静的情况下，众多高杠杆市场中性量化多因子基金因持仓高度重叠，遭遇单一玩家强平引发的 3 天 -20%~-30% 踩踏式回撤，随后迅速 V 型反转。 |
| [案例尸检：加密 3/12 与 5/19 连环清算（宕机、API 限频与跨所脱锚下的风控失效）](kb/07-postmortems-cases/case-crypto-312-and-519-cascades.md) | `crypto-crash` | `case-study` | `empirical` | 2020 年 3 月 12 日与 2021 年 5 月 19 日加密暴跌中，永续合约连环强平引爆交易所撮合拥堵、API 限频、插针脱锚与保证金转账堵塞，暴露了纯理想化执行假设在极端拥堵下的全面失效。 |
| [案例尸检：LUNA/UST 死亡螺旋（算法稳定币套利失效与链上预言机延迟教训）](kb/07-postmortems-cases/case-defi-luna-ust-depeg-2022.md) | `defi-crash` | `case-study` | `empirical` | 2022 年 5 月算法稳定币 UST 脱离 1 美元锚定，因内生铸销机制在信心崩溃时触发 LUNA 无限增发死亡螺旋，同时多协议预言机喂价延迟被套利者掏空池子，一周蒸发逾 400 亿美元市值。 |
| [案例尸检：2009 动量崩盘与 Daniel-Moskowitz 动态波动率缩放补救](kb/07-postmortems-cases/case-momentum-crash-2009.md) | `factor-crash` | `case-study` | `peer-reviewed` | 2009 年 3–5 月美股危机见底反弹时，传统赢家减输家动量组合因做空高 Beta 崩盘股暴亏逾 40%；Daniel & Moskowitz 揭示其期权性左尾结构并提出动态波动率缩放补救，使夏普几乎翻倍。 |
| [案例尸检：LTCM 1998（高杠杆收敛套利遭遇相关性趋 1 与流动性枯竭）](kb/07-postmortems-cases/case-ltcm-1998.md) | `leverage-crisis` | `case-study` | `empirical` | 1998 年 LTCM 以 25:1 以上高杠杆运行全球固定收益收敛套利，在俄罗斯违约引发的流动性踩踏中遭遇跨策略相关性趋 1，4 个月亏损 46 亿美元并触发系统性救助。 |
| [案例尸检：2010 美股闪电崩盘（无价限执行算法、做市商撤单与跨市场流动性真空）](kb/07-postmortems-cases/case-flash-crash-2010.md) | `microstructure` | `case-study` | `empirical` | 2010 年 5 月 6 日，某基金用无价格限制的成交量比例算法抛售 41 亿美元 E-mini 标普期货，引发做市商库存饱和撤单与跨市场传导，道指在 20 分钟内暴跌近千点并出现 1 美分成交荒诞报价。 |
| [案例尸检：Knight Capital 2012（废弃开关复用与漏部署致 45 分钟亏 4.4 亿美元）](kb/07-postmortems-cases/case-knight-capital-2012.md) | `ops-disaster` | `case-study` | `empirical` | 2012 年 Knight Capital 因复用废弃功能开关且 8 台路由服务器漏部署 1 台，开盘 45 分钟内向纽交所狂发数百万笔错单亏损 4.4 亿美元并濒临破产。 |
| [案例拆解：raphaelbgr/falsification-log（假设证伪日志与执行现实主义）](kb/07-postmortems-cases/case-falsification-log.md) | `postmortem` | `case-study` | `empirical` | 以“主动证伪而非寻找证据”为核心的量化研究纪律：通过 12 项杀伤测试与 8 步否决清单在投入开发前快速枪毙脆弱假设，并警惕 K 线采样频率与真实轮询执行脱节。 |
| [案例拆解：djctwo/forex-postmortem（7 个月外汇自动化系统实盘尸检）](kb/07-postmortems-cases/case-forex-postmortem.md) | `postmortem` | `case-study` | `empirical` | 公开真实亏损账本的 7 个月外汇 EA 尸检：事前写死量化退出门禁，并用“同入场 + 事后上帝视角最优出场”反事实上限，彻底证伪系统入场边际并果断止损关停。 |
| [案例拆解：clee12111/polymarket-autopsy（135 倍模拟盘幻觉与测量 Bug 尸检）](kb/07-postmortems-cases/case-polymarket-autopsy.md) | `postmortem` | `case-study` | `empirical` | 45 天预测市场量化机器人尸检：三类测量 Bug 将模拟盘收益虚增 135 倍，且模拟盘期望与实盘期望呈显著负相关（ρ = -0.43）——“高收益第一秒必疑 Bug”。 |
| [案例尸检：2018 波动率末日 XIV 归零（做空波动率反身性踩踏与清算条款）](kb/07-postmortems-cases/case-volmageddon-xiv-2018.md) | `short-vol` | `case-study` | `empirical` | 2018 年 2 月 5 日标普仅跌 4.1%，但 VIX 飙升 115% 触发反向波动率产品 XIV 盘后机械式巨量追买 VIX 期货，引发反身性踩踏并导致 XIV 单日暴跌逾 92% 触发清算条款。 |

<a id="08-agent-workflows"></a>
## 08-agent-workflows · AI 辅助量化工作流与护栏 (Agent Workflows & Safety Guardrails)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [行情与因子数据入库前的 8 项质量审计 SOP](kb/08-agent-workflows/data-quality-audit-sop.md) | `data-ops` | `checklist` | `practitioner` | 量化研发中 80% 的虚幻高夏普源自脏数据：行情与因子入库前必须完成时间戳单调性、前视泄露、复权与展期跳空、幸存者偏差、缺失值与极值刺点等 8 项自动化门禁审计。 |
| [交易前纪律门禁与仓位检查表](kb/08-agent-workflows/pre-trade-discipline-gate.md) | `discipline` | `checklist` | `practitioner` | 实盘发单前必须逐项通过的 7 步硬门禁：论据与失效条件核验、波动率目标定仓、单笔与组合风险预算校验、事件日历避险与盘口流动性检查，防止情绪化与错单入场。 |
| [量化模型 MLOps 治理：数据版本、漂移监控、阴影运行与退役门槛](kb/08-agent-workflows/mlops-governance-for-trading.md) | `governance` | `architecture` | `practitioner` | 量化 ML 模型在实盘比传统规则策略更容易静默退化：必须建立训练数据快照锁死、特征与概念漂移日监控、阴影模式并行验证以及事前写死的强制退役门槛四层治理闭环。 |
| [面向人类与 AI Agent 的渐进式按需知识库设计范式](kb/08-agent-workflows/agent-knowledge-base-progressive-disclosure.md) | `knowledge-ops` | `architecture` | `empirical` | 把大量文档塞进 Agent 上下文不仅烧 Token，还会显著拉低安全与准确率；正确做法是“编译式原子卡片 + 统一 Frontmatter + 自动生成索引 + 三层渐进式按需检索”。 |
| [实盘策略升级、参数热切换与灰度回滚变更规范](kb/08-agent-workflows/production-strategy-change-control.md) | `release-ops` | `checklist` | `practitioner` | 实盘代码与参数变更严禁直接在线上热改文件：必须经由不可变制品构建、全量参数/状态契约校验、小资金灰度观察与预设回滚门禁四步事务完成。 |
| [LLM 与检索增强（RAG）在投研中的正确定位与幻觉陷阱](kb/08-agent-workflows/rag-and-llm-in-quant-research.md) | `research-ops` | `architecture` | `practitioner` | LLM 与 RAG 在量化投研中最适合承担非结构化文献检索、结构化事件抽取与假设生成，但绝不能直接担任数值计算器、无校验回测裁判或实盘下单决策者。 |
| [平台无关的量化策略 7 步研究流水线](kb/08-agent-workflows/quant-research-pipeline.md) | `research-process` | `checklist` | `practitioner` | 从松散交易想法到小资金实盘的 7 步闭环流程：假设规格化 → 文献转规则 → 诚实回测 → 滚动前推 → 独立挑刺评审 → 模拟盘带护栏验证 → 实盘复盘日志。 |
| [量化策略与回测的独立挑刺审查清单（Skeptic Review）](kb/08-agent-workflows/hostile-quant-review-checklist.md) | `review` | `checklist` | `practitioner` | 以挑剔量化基金经理视角对策略规格、回测代码与实验结果进行冷酷审计的标准化核查清单，要求明确给出 PASS / FIX / REJECT 裁定与下一步必跑测试。 |
| [实盘信号复盘与交易日志归因模板](kb/08-agent-workflows/signal-postmortem-and-journal.md) | `review` | `checklist` | `practitioner` | 每次实盘亏损或周度复盘必须把总盈亏拆解为信号方向 Alpha、执行滑点与手续费损耗、意外延迟与违规操作四部分，严禁用事后看图说话替代定量归因。 |
| [AI 交易系统的平台无关安全护栏原则](kb/08-agent-workflows/agent-trading-safety-guardrails.md) | `safety` | `checklist` | `practitioner` | 把 AI Agent 接入任何行情或交易接口之前必须先建好的 7 条硬护栏：只读先行、默认模拟盘、硬限制写进确定性代码而非提示词、子账户隔离与只追加审计日志。 |

<a id="09-indicators-factors"></a>
## 09-indicators-factors · 技术指标与量化因子库 (Indicators & Alpha Factors)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [Qlib Alpha158/360 与 KunQuant 表达式因子体系](kb/09-indicators-factors/alpha158-and-expression-engines.md) | `alpha-factors` | `indicator` | `empirical` | Alpha158/360 是面向树模型与序列模型的标准开源量价特征集；配合 KunQuant 的算子融合与 SIMD/GPU 编译执行，可将千只标的因子计算加速百倍以上。 |
| [WorldQuant 101 公式化 Alpha 体系与衰减规律](kb/09-indicators-factors/worldquant-101-alphas.md) | `alpha-factors` | `indicator` | `peer-reviewed` | Kakushadze 公开的 101 个实盘公式化短周期 Alpha 集合，以量价截面排序与时序算子组合为核心，但高换手特性使其极度依赖低摩擦执行且已大幅拥挤衰减。 |
| [平均 K 线 Heikin-Ashi、砖形图 Renko 与回测成交价幻觉](kb/09-indicators-factors/heikin-ashi-and-renko-bars.md) | `bars` | `indicator` | `empirical` | Heikin-Ashi 与 Renko 通过平滑或等幅离散重采样过滤噪声，但在合成 Bar 上直接按合成开盘/收盘价撮合回测会产生严重脱离真实盘口的虚假高夏普幻觉。 |
| [抛物线转向 SAR、吊灯止损与动态追踪出场](kb/09-indicators-factors/parabolic-sar-and-chandelier-exit.md) | `exits` | `indicator` | `practitioner` | 对比加速抛物线追踪止损（Parabolic SAR）与基于最高/最低价锚定的吊灯止损（Chandelier Exit）；两者均用于趋势持仓的动态离场，但 SAR 的时间加速因子在慢牛中易过早洗出。 |
| [市场广度指标：腾落线 AD、新高新低比与派发日](kb/09-indicators-factors/market-breadth-and-distribution-days.md) | `market-breadth` | `indicator` | `empirical` | 市场广度通过全市场上涨家数、新高新低比与机构放量派发日计数，捕捉指数被少数权重股掩盖的内部恶化，用于大盘仓位风险开关而非单只标的择时。 |
| [主动买卖差 Delta、累积成交量差 CVD 与背离陷阱](kb/09-indicators-factors/cvd-and-order-flow-delta.md) | `order-flow` | `indicator` | `empirical` | Delta 与 CVD 追踪主动市价买单与卖单的净失衡；用于识别被动限价吸收（Absorption）与真假突破，但永续合约单市场 CVD 极易被跨市场对冲与合成口径误导。 |
| [MACD、PPO 与动量震荡指标 Awesome Oscillator](kb/09-indicators-factors/macd-and-awesome-oscillator.md) | `oscillators` | `indicator` | `practitioner` | MACD 本质是双均线差值的二阶导数（动量加速度），PPO 通过百分比化解决跨资产/跨年代不可比问题；单靠金叉死叉在震荡市磨损严重。 |
| [经典 RSI、2 周期 Connors RSI 与日内位置指标 IBS](kb/09-indicators-factors/rsi-connors-and-ibs.md) | `oscillators` | `indicator` | `empirical` | 对比 14 周期经典 RSI、超短周期 RSI(2)/Connors RSI 与无参数 IBS；短周期震荡指标在均值回归中显著优于长周期 RSI(14)，但必须配合大趋势过滤以防接飞刀。 |
| [指标计算的 6 大工程坑：预热期、重绘、共线性与对齐](kb/09-indicators-factors/technical-indicator-computation-pitfalls.md) | `pitfalls` | `pitfall` | `empirical` | 系统梳理技术指标与量化因子从回测到实盘最常见的 6 类工程事故：TA-Lib 预热期漂移、事后重绘、多指标高度共线性、时间戳未对齐、浮点精度抵消与不可交易合成价。 |
| [CFTC COT 持仓报告、多空拥挤度与逆向极值指标](kb/09-indicators-factors/cot-and-sentiment-positioning.md) | `positioning` | `indicator` | `empirical` | 利用 CFTC COT 商业套保盘与投机盘持仓分化（以及加密市场 OI/资金费率/多空比），识别极端一致预期下的拥挤平仓风险，但需严格处理周频发布延迟。 |
| [ICT/SMC 量化形式化：FVG 缺口、BOS/CHoCH 与订单块](kb/09-indicators-factors/smart-money-concepts-fvg-ob.md) | `price-action` | `indicator` | `heuristic` | 将主观 ICT/SMC 概念（FVG 失衡缺口、BOS/CHoCH 结构破坏、订单块、流动性扫荡）转化为可回测规则；核心警告在于多数开源波段识别依赖未来 K 线窗口导致严重重绘。 |
| [Barra/Toraniko 多因子风险模型：风格因子与中性化](kb/09-indicators-factors/barra-style-factors.md) | `risk-factors` | `indicator` | `peer-reviewed` | 以市场、行业哑变量与风格因子（市值、价值、动量、波动率等）分解截面收益，用于剥离 Alpha 中的隐性风格暴露并构建因子协方差矩阵。 |
| [EMA/HMA/KAMA/VWMA/SuperTrend 等自适应均线](kb/09-indicators-factors/adaptive-moving-averages.md) | `trend` | `indicator` | `empirical` | 均线设计本质是在滞后性（Lag）与平滑度（Smoothness）之间做帕累托权衡；KAMA 用效率比动态调速，HMA 用加权差值消滞，SuperTrend 用棘轮机制锁定趋势线。 |
| [ADX/DMI、考夫曼效率比 ER 与趋势强度度量](kb/09-indicators-factors/adx-dmi-and-trend-efficiency.md) | `trend` | `indicator` | `practitioner` | ADX 与效率比 ER 剥离方向本身、专门度量趋势“纯度”与信噪比；核心价值在于作为行情状态门控（Regime Filter）切换趋势与震荡子策略，而非直接开仓。 |
| [一目均衡表与唐奇安通道突破机制](kb/09-indicators-factors/ichimoku-and-donchian-channels.md) | `trend` | `indicator` | `empirical` | 唐奇安通道通过滚动最高/最低价实现极简无参数平滑的趋势突破，一目均衡表则将其扩展为多周期中点均线与前移云带；两者均需警惕未来偏移线（Chikou Span）的工程误用。 |
| [ATR 与五种 OHLC 波动率估计量](kb/09-indicators-factors/atr-and-volatility-estimators.md) | `volatility` | `indicator` | `peer-reviewed` | 对比 Wilder ATR 与五种 OHLC 波动率估计量的统计效率、跳空敏感度及漂移无偏性，指导仓位波动率目标、止损距离与期权定价中的波动率度量选型。 |
| [布林带带宽、肯特纳通道与波动率挤压 Squeeze](kb/09-indicators-factors/bollinger-and-keltner-squeeze.md) | `volatility` | `indicator` | `practitioner` | 利用标准差布林带与 ATR 肯特纳通道对极端振幅的不同敏感度，识别波动率极度压缩（Squeeze）后的能量释放窗口，但无法单独预测突破方向。 |
| [VWAP、Anchored VWAP 与机构成交基准偏离](kb/09-indicators-factors/vwap-and-anchored-vwap.md) | `volume-price` | `indicator` | `practitioner` | VWAP 衡量给定锚定区间内市场真实平均持仓成本；作为机构执行基准与动态支撑阻力，其偏离度标准差常用于日内均值回归与趋势回踩确认。 |
