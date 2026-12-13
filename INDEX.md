# Quant Field Notes — 知识总目录 (INDEX)

> 本文件由 `scripts/kb.py build` 从 `kb/**/*.md` 的 YAML Frontmatter 自动生成，请勿手工编辑。
> 当前收录 **308** 张结构化原子知识卡，覆盖 **9** 大量化核心域。

## 快速检索（推荐 Agent 与命令行使用）

```bash
python3 scripts/kb.py query "止损 跳空 滑点" --top 5
python3 scripts/kb.py map
```

## 领域总览

| 领域目录 | 中文名 | English | 卡片数 |
| :--- | :--- | :--- | ---: |
| `01-foundations` | [数理基础与术语](#01-foundations) | Foundations & Glossary | 22 |
| `02-strategies` | [策略家族百科](#02-strategies) | Strategy Library | 105 |
| `03-backtesting-validation` | [回测验证与反过拟合](#03-backtesting-validation) | Backtesting & Validation | 19 |
| `04-execution-microstructure` | [执行微结构与链上机制](#04-execution-microstructure) | Execution, Microstructure & On-Chain | 37 |
| `05-risk-portfolio` | [风控与仓位组合](#05-risk-portfolio) | Risk & Portfolio Construction | 23 |
| `06-research-systems` | [量化系统与模型架构](#06-research-systems) | Research Systems, Models & Data | 44 |
| `07-postmortems-cases` | [外部案例与实证尸检](#07-postmortems-cases) | Postmortems & Empirical Case Studies | 21 |
| `08-agent-workflows` | [AI 辅助量化工作流与护栏](#08-agent-workflows) | Agent Workflows & Safety Guardrails | 10 |
| `09-indicators-factors` | [技术指标与量化因子库](#09-indicators-factors) | Indicators & Alpha Factors | 27 |

## 多维快速入口（按市场 / 类型）

- **按市场过滤**（`python3 scripts/kb.py query "<关键词>" --market <market>`）：`equities` (214) · `futures` (150) · `crypto-perp` (147) · `multi-asset` (124) · `crypto-spot` (90) · `fx` (34) · `options` (33) · `commodities` (11) · `crypto` (11) · `defi` (9) · `fixed-income` (8) · `prediction-markets` (7)
- **按类型过滤**（`python3 scripts/kb.py query "<关键词>" --kind <kind>`）：`strategy` (96) · `concept` (89) · `architecture` (49) · `indicator` (24) · `case-study` (21) · `checklist` (16) · `pitfall` (11) · `glossary` (1) · `tooling` (1)

<a id="01-foundations"></a>
## 01-foundations · 数理基础与术语 (Foundations & Glossary)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [术语表](kb/01-foundations/glossary.md) | `—` | `glossary` | `peer-reviewed` | 用平实的语言下定义。词条保留英文原名，方便你在英文资料中查找。 |
| [交易者的机器学习（不自欺版）](kb/01-foundations/machine-learning.md) | `—` | `concept` | `peer-reviewed` | 金融机器学习的核心瓶颈不是模型表达能力，而是极低信噪比、非平稳性与标签重叠泄露；胜负取决于正则化、Purged/Embargoed 验证与扣费后净夏普，而非训练准确率。 |
| [交易者的期权数学](kb/01-foundations/options-math.md) | `—` | `concept` | `peer-reviewed` | 期权本质是对未来已实现波动率与分布偏度的定价合约；掌握看涨看跌平价、Black-Scholes 希腊字母及 Gamma-Theta 动态对冲盈亏方程，才能把波动率差价转化为稳定策略。 |
| [交易者的概率论](kb/01-foundations/probability.md) | `—` | `concept` | `peer-reviewed` | 交易是在厚尾、非遍历且相关系数随时坍缩的环境中反复下注；理解贝叶斯基准率、净期望值、幂律尾指数与危机尾部相关性，才能避免把假阳性当优势、把高斯分布当风控。 |
| [交易者的统计学](kb/01-foundations/statistics.md) | `—` | `concept` | `peer-reviewed` | 量化统计学的核心不是算均值，而是回答策略超额收益能否穿透采样噪声、序列自相关与多重检验通胀；单因子 t>2 已不够，多轮搜索后门槛须抬升至 t>3 乃至 DSR 检验。 |
| [交易者的时间序列](kb/01-foundations/time-series.md) | `—` | `concept` | `peer-reviewed` | 金融时间序列的核心事实是价格非平稳、一阶收益近随机游走而二阶波动高度聚集；建模必须在平稳性与记忆保留间权衡，并对自相关尺度、半衰期与体制漂移做显式检验。 |
| [因果因子投资与去偏机器学习：DAG、DML 与不变预测](kb/01-foundations/causal-factor-investing-and-debiased-ml.md) | `afml` | `concept` | `peer-reviewed` | 因子研究的相关性不等于因果效应：混淆、碰撞与 M-bias 会让控制变量越加越错；DML 用 Neyman 正交得分与交叉拟合去除正则化偏差，ICP 用跨 regime 不变性做保守因果检验，但都不解决未观测时变混淆。 |
| [金融特征重要性与替代效应：MDI / MDA / SFI 与聚类特征重要性](kb/01-foundations/feature-importance-mdi-mda-sfi.md) | `afml` | `concept` | `peer-reviewed` | 金融特征高度共线会导致严重替代效应，稀释单个特征的树分裂权重；MDA 必须在样本外计算，而聚类特征重要性通过先分组再打乱解决共线性稀释问题。 |
| [分数阶差分：在平稳性与历史记忆之间寻找平衡](kb/01-foundations/fractional-differentiation.md) | `afml` | `concept` | `peer-reviewed` | 传统一阶整数差分虽能使价格序列平稳，却彻底抹去了长期支撑阻力与趋势记忆；固定窗口分数阶差分通过寻找最小平稳阶数 d*，同时保留最大历史记忆。 |
| [信息驱动 K 线：成交量柱、成交额柱、Tick 不平衡柱 TIB 对比时间柱](kb/01-foundations/information-driven-bars.md) | `afml` | `concept` | `peer-reviewed` | 时间柱按物理时钟等距采样，导致冷清时段过采样而剧烈行情欠采样；成交额柱与信息不平衡柱按市场信息流速率采样，能显著恢复收益正态性与同方差性。 |
| [重叠标签并发度、样本唯一性与序列自助抽样](kb/01-foundations/sample-weights-and-uniqueness.md) | `afml` | `concept` | `peer-reviewed` | 金融标签跨越多个连续时间步且彼此重叠，违反了经典 ML 的 IID 假设；通过并发度加权与序列自助抽样（Sequential Bootstrap）可防止高度冗余样本主导模型训练。 |
| [三栏位标签 Triple-Barrier 与元标签 Meta-Labeling 框架](kb/01-foundations/triple-barrier-and-meta-labeling.md) | `afml` | `concept` | `peer-reviewed` | 三栏位标签用动态波动率止盈/止损与最大持仓时间取代固定周期收益率标签；元标签则把方向预测与仓位大小（是否过滤该信号）解耦为两阶段模型。 |
| [随机波动率模型（Heston / SABR）数值陷阱与 QuantLib 核心定价架构](kb/01-foundations/stochastic-volatility-heston-sabr-and-quantlib.md) | `derivatives-pricing` | `concept` | `peer-reviewed` | 突破 BSM 常数波动率假设必须引入随机波动率（Heston）与微笑参数化（SABR），但两者在工程落地中分别面临复对数分支割线跳跃（Little Heston Trap）与深度虚值负概率密度陷阱；拆解维护 26 年的开源标准库 QuantLib 的核心定价解耦架构与使用边界。 |
| [卡尔曼滤波与状态空间模型在动态参数估计中的应用](kb/01-foundations/kalman-filter-state-space.md) | `filtering` | `concept` | `peer-reviewed` | 卡尔曼滤波将时变对冲比率或潜变量建模为不可观测状态，通过预测—更新两步递推实现无回望窗口、无未来函数的在线最优线性估计。 |
| [随机微积分核心：布朗运动、伊藤引理与几何布朗运动 GBM](kb/01-foundations/stochastic-calculus-ito-gbm.md) | `stochastic` | `concept` | `peer-reviewed` | 伊藤引理因布朗运动的非零二次变差产生额外的二阶凸性项，这既是几何布朗运动对数收益产生波动率拖拽的根源，也是期权 Gamma 定价的数学基石。 |
| [极值理论 EVT、肥尾分布与 Copula 尾部相依](kb/01-foundations/extreme-value-theory-and-copulas.md) | `tail-risk` | `concept` | `peer-reviewed` | 金融资产崩盘由极值而非均值主导；极值理论通过 POT/GPD 直接建模尾部形状参数，而 Copula 揭示为何平时不相关的资产会在危机时同时暴跌。 |
| [分位数回归与 CAViaR：Pinball 损失、动态 VaR、分位交叉修正与 (VaR, ES) 联合评分](kb/01-foundations/quantile-regression-caviar-and-tail-modeling.md) | `tail-risk` | `concept` | `peer-reviewed` | OLS 只看条件均值且对单调变换不等变；分位数回归用 Pinball 损失直接估计任意条件分位（含尾部），对数收益分位可无损映射回价格，但极端分位样本稀疏，须交给 EVT 或共形校正。 |
| [协整检验：ADF、Engle-Granger 两步法与 Johansen 检验](kb/01-foundations/cointegration-engle-granger-johansen.md) | `time-series` | `concept` | `peer-reviewed` | 相关性只度量短期收益同步，而协整检验寻找非平稳价格序列的平稳线性组合；Engle-Granger 适用于双资产，Johansen 解决多资产协整秩与对称性问题。 |
| [赫斯特指数、方差比检验与趋势/均值回归体制判别](kb/01-foundations/hurst-exponent-and-variance-ratio.md) | `time-series` | `concept` | `peer-reviewed` | 赫斯特指数 H 与 Lo-MacKinlay 方差比检验通过刻画多尺度方差随时间跨度的标度律，量化区分随机游走、持续性趋势与均值回归体制。 |
| [OU 均值回归过程与半衰期 Half-Life 估计](kb/01-foundations/ornstein-uhlenbeck-half-life.md) | `time-series` | `concept` | `peer-reviewed` | Ornstein-Uhlenbeck 过程是连续时间均值回归的标准模型，其离散化对应 AR(1)，半衰期直接决定了配对交易的持仓周期与止损时间窗口。 |
| [VAR / BVAR 与 Granger 因果：伴随矩阵稳定性、Toda–Yamamoto、Cholesky 脉冲响应、Minnesota 先验与价格发现](kb/01-foundations/vector-autoregression-granger-and-bvar.md) | `time-series` | `concept` | `peer-reviewed` | VAR 让 k 个序列互为滞后回归，参数量 k²p+k 随维度爆炸；Granger 因果只是预测先后而非结构因果，Cholesky 识别依赖排序，BVAR 用 Minnesota 先验收缩换取大系统的样本外稳定性。 |
| [GARCH 族模型、EWMA 与 HAR-RV 已实现波动率预测](kb/01-foundations/garch-and-har-rv-volatility.md) | `volatility` | `concept` | `peer-reviewed` | 低频收益率序列用 GARCH/EWMA 捕捉波动率聚集与杠杆效应，而拥有高频数据时 HAR-RV 通过日/周/月三尺度回归即可在样本外稳定击败复杂 GARCH。 |

<a id="02-strategies"></a>
## 02-strategies · 策略家族百科 (Strategy Library)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [商品基差动量与期限曲线内展期套利 Intra-Curve](kb/02-strategies/commodities/commodity-basis-momentum.md) | `commodities` | `strategy` | `peer-reviewed` | 用近月合约与次近月/远月合约过去 12 个月累积动量之差（基差动量）度量期限结构斜率变化，捕捉跨期展期收益与曲线失衡。 |
| [商品裂解价差 Crack Spread 与压榨价差 Crush Spread 统计套利](kb/02-strategies/commodities/commodity-crack-and-crush-spreads.md) | `commodities` | `strategy` | `peer-reviewed` | 利用炼油厂原油-成品油（Crack）与大豆压榨厂大豆-豆粕豆油（Crush）的物理投入产出关系，捕捉加工利润偏离均衡后的均值回归。 |
| [商品动量（横截面期货动量）](kb/02-strategies/commodities/commodity-momentum.md) | `commodities` | `strategy` | `peer-reviewed` | 在能源、金属与农产品期货横截面上，按过去 6–12 个月展期调整后超额收益排序，做多强趋势商品、做空弱势商品并等波动率加权；与商品期限结构套息高度互补，但受小样本截面噪声与现货展期成本制约。 |
| [商品偏度因子（负偏度溢价）](kb/02-strategies/commodities/commodity-skewness.md) | `commodities` | `strategy` | `peer-reviewed` | 在商品期货横截面上按过去 12 个月日收益偏度排序，做多最负偏度商品、做空最正偏度（彩票型）商品；作为与动量和套息低相关的分散化卫星因子有效，但单因子估计噪声极高且易受供给暴涨逼空反噬。 |
| [商品套息（期限结构 / Carry）](kb/02-strategies/commodities/commodity-term-structure.md) | `commodities` | `strategy` | `peer-reviewed` | 根据商品期货期限曲线斜率做多现货升水（Backwardation）品种、做空期货升水（Contango）品种，收割库存短缺驱动的便利收益率与套保压力溢价；需严防季节性曲线失真与深度升水突然反转逼空。 |
| [期货主力合约换月规则、复权方法与展期成本陷阱](kb/02-strategies/commodities/futures-roll-and-continuous-contracts.md) | `commodities` | `concept` | `practitioner` | 期货合约有到期日，拼接连续序列时必须区分配对换月规则与 Panama 价差复权/比例复权，否则会引入虚假跳空或负价格失真。 |
| [跨交易所资金费率套利与跨所保证金/强平错配风险](kb/02-strategies/crypto/crypto-cross-exchange-funding-arb.md) | `crypto` | `strategy` | `practitioner` | 在低费率交易所做多永续、高费率交易所做空等量永续，对冲价格敞口只赚取资金费率差；核心生死线在于跨所保证金无法互通导致的单边强平错配。 |
| [加密因子（规模、动量）](kb/02-strategies/crypto/crypto-cross-sectional-factors.md) | `crypto` | `strategy` | `peer-reviewed` | 在加密币种横截面上构建市场、规模与周度动量三因子多空组合；学术纸面溢价显著，但实盘高度受制于幸存者偏差、微盘币不可成交滑点、永续高费率与山寨季风格剧烈反转。 |
| [网格交易与马丁格尔的数学本质：短伽马收益结构与单边破产条件](kb/02-strategies/crypto/crypto-grid-trading.md) | `crypto` | `strategy` | `practitioner` | 网格交易是预设区间内的离散化被动做市（Short Gamma）：区间内损益分段线性凹、每往返赚一格；破位后退化为满仓多头线性亏损，马丁格尔加仓则指数级放大；鞅价格下期望 PnL 等于负的手续费。 |
| [加密永续合约强平瀑布与去杠杆后流动性反弹](kb/02-strategies/crypto/crypto-liquidation-cascade-reversal.md) | `crypto` | `strategy` | `empirical` | 利用加密市场高杠杆连环强平引发的机械市价抛售与盘口真空，在持仓量（OI）剧烈出清且主动抛压衰竭后捕捉流动性回归反弹。 |
| [交易所新币上线高估值衰减与做空结构性风险](kb/02-strategies/crypto/crypto-new-listing-momentum-and-short.md) | `crypto` | `strategy` | `empirical` | 低流通高 FDV 新币上线后常因早期空投抛压与持续解锁稀释呈现长期均值衰减，但极低流通盘使其极易成为做市商与大户联合逼空的重灾区。 |
| [加密新闻事件交易：极速延迟链路、一手源核验与做市商反制博弈](kb/02-strategies/crypto/crypto-news-trading-latency-and-mm-defense.md) | `crypto` | `strategy` | `practitioner` | 新闻交易的本质是对信息滞后群体抢先定价：从业者经验要求重点满足距一手源 60 秒内、突发、人气载体与盘面干净等判据，以官方原文核验真伪、分钟级持仓、约 1% 硬止损，同时防备做市商延迟探测与拓扑抢跑。 |
| [Perp DEX 机制套利、RFQ/OLP 国库做市与积分挖矿磨损会计](kb/02-strategies/crypto/crypto-perp-dex-mechanism-arb-and-points-ev.md) | `crypto` | `strategy` | `practitioner` | Perp DEX 积分挖矿的账本只有两行：磨损率（手续费 + 双腿滑点 + 净资金费 / 单边交易量）与每分期望价值（FDV × 空投比例 / 总积分）；机制套利（负点差、亏损返还）半衰期极短，规则突变可让 EV 在两周内转负。 |
| [美股与 RWA 永续合约微结构：周末预言机断供、资金费上限与跨市基差套利](kb/02-strategies/crypto/crypto-rwa-stock-perp-weekend-oracle-and-arb.md) | `crypto` | `strategy` | `practitioner` | 股票/大宗永续 7×24 交易，但正股报价只在 5×6.5 时段存在：周末指数冻结或改听自家盘口都会制造可交易的跨所基差，但费率上限、标记价围栏与周一收敛方向共同决定这笔基差是利润还是插针。 |
| [加密原生事件驱动：断崖解锁实证、永续下架清算与协议费用开关重估](kb/02-strategies/crypto/crypto-token-unlocks-delistings-governance.md) | `crypto` | `strategy` | `empirical` | 加密原生结构事件具备大资金难以下手的容量甜蜜区：Keyrock 16,000+ 次解锁实证显示 90% 解锁承压且团队断崖解锁均跌约 25%（须提前 30 天布局而非当日追空）；下架看多空 OI 偏斜，费用开关看现金流重估。 |
| [加密货币趋势跟踪](kb/02-strategies/crypto/crypto-trend-following.md) | `crypto` | `strategy` | `peer-reviewed` | 利用加密货币 7×24 交易下的强正自相关与投资者注意力扩散效应，通过多周期均线/突破信号叠加 365 天波动率目标化仓位，捕获右尾主升浪并截断 70% 以上熊市深撤。 |
| [资金费率套息 / 期现基差（Cash-and-Carry）](kb/02-strategies/crypto/funding-rate-basis.md) | `crypto` | `strategy` | `empirical` | 单交易所内买入现货并等名义做空永续或交割期货，保持 Delta 中性以收割散户杠杆多头支付的资金费率与正基差；与跨所永续套利不同，核心约束是现货占资与统一账户保证金缓冲。 |
| [永续合约无套利定价与 RMA 收敛收益（随机到期 + 钳位资金费）](kb/02-strategies/crypto/perpetual-futures-no-arbitrage-pricing-and-rma.md) | `crypto` | `strategy` | `empirical` | 钳位资金费把永续价格钉在可计算的无套利带上；BTC 无费随机到期套利的 52.55% 收益里约 71.6% 来自价格向现货收敛，而非资金费。 |
| [货币动量（横截面外汇动量）](kb/02-strategies/currencies/currency-momentum.md) | `currencies` | `strategy` | `peer-reviewed` | 基于包含利差的外汇远期超额总收益对货币横截面排序，做多近期强势货币、做空弱势货币；与 FX Carry 相关性低且在避险危机期提供对冲保护，但实证利润高度集中于高摩擦新兴货币且短周期换手昂贵。 |
| [货币价值（购买力平价 PPP / 实际汇率均值回归）](kb/02-strategies/currencies/currency-value.md) | `currencies` | `strategy` | `peer-reviewed` | 度量各国实际汇率相对购买力平价（PPP）或 5 年实际汇率均值的偏离度，做多深度低估货币、做空高估货币；换手极低且与动量高度负相关，但均值回归半衰期长达 3–5 年，单独持有极易承受漫长逆势回撤。 |
| [FX 基准定盘微结构：东京 Nakane、ECB 与伦敦 WMR 16:00 的三定盘日内节律](kb/02-strategies/currencies/fx-benchmark-fixings-gotobi-and-wmr.md) | `currencies` | `strategy` | `peer-reviewed` | 东京 09:55、法兰克福 ECB 与伦敦 16:00 WMR 三个定盘时点把 24 小时 FX 收益切成 W 型；驱动因素是客户美元即时性需求与交易商库存风险管理。 |
| [外汇套息与美元套息（FX Carry & Dollar Carry）](kb/02-strategies/currencies/fx-carry.md) | `currencies` | `strategy` | `peer-reviewed` | 利用无抛补利率平价（UIP）系统性违背，横截面做多高息货币、做空低息融资货币，并结合 Lustig-Roussanov-Verdelhan 美元套息动态择时美元净敞口；长期稳健但存在日元/瑞郎套息踩踏式负偏崩盘尾部。 |
| [伦敦开盘区间突破与跨时区流动性释放](kb/02-strategies/currencies/london-session-breakout.md) | `currencies` | `strategy` | `practitioner` | 利用亚洲盘低波动窄幅箱体与伦敦开盘（08:00 London）机构订单集中释放的结构断层，捕捉早盘单边突破。 |
| [52 周新高动量](kb/02-strategies/equities/52-week-high.md) | `equities` | `strategy` | `peer-reviewed` | 以当前股价与过去 252 日最高价之比刻画投资者锚定偏差，能在不产生长期均值反转的前提下解释大部分经典动量收益；但与低波动率高度共线性且在熊市反弹期同样面临显著崩盘。 |
| [应计异象](kb/02-strategies/equities/accrual-anomaly.md) | `equities` | `strategy` | `peer-reviewed` | 高应计利润因持续性低于现金流且常隐含过度扩张或激进会计确认而长期跑输，但美股经典营运资本应计异象在 2000 年代中期后显著衰减，实盘须升级为现金营业利润或广义净经营资产口径。 |
| [资产增长效应](kb/02-strategies/equities/asset-growth.md) | `equities` | `strategy` | `peer-reviewed` | 总资产同比激进扩张的企业后续长期跑输保守扩张企业，构成 FF5 投资因子 CMA 与 q 因子模型核心，但实盘须区分内生高回报再投资与外延股权融资扩张，并严防小盘集中与行业偏置。 |
| [押注低贝塔（BAB）](kb/02-strategies/equities/betting-against-beta.md) | `equities` | `strategy` | `peer-reviewed` | 通过杠杆放大低贝塔多头并缩减高贝塔空头构建零贝塔组合，收割市场杠杆约束导致的证券市场线平坦化溢价，但实盘高度依赖估值估计、融券成本与融资流动性。 |
| [中国量化策略图谱：指增、中性、CTA、执行算法与 2024 年一季度微盘 / DMA 流动性危机](kb/02-strategies/equities/china-quant-strategy-landscape-and-industry-evolution.md) | `equities` | `concept` | `empirical` | 中国量化股票策略分指增、中性、CTA 与执行算法四类，共同命门是微盘流动性、股指期货贴水与杠杆资金；2024 年一季度微盘拥挤、雪球敲入、IM/IC 深度贴水与约 4 倍杠杆 DMA 强平形成级联（DMA 日均成交约占全市场 3%）。 |
| [Concretum Noise Area 与指数日内动量（IMOM）](kb/02-strategies/equities/concretum-noise-area-intraday-momentum.md) | `equities` | `strategy` | `empirical` | 以过去 14 日同分钟绝对偏离构造日内动态噪声区（Concretum Bands），配 VWAP 追踪止损与 2% 波动率目标（上限 4x）捕捉 SPY/ES 日内动量；但 1,985% 收益主因动态杠杆，且两份独立开源复现证实 2024-05 发表后样本外已显著衰减。 |
| [2 周期 RSI 与趋势过滤超短线均值回归](kb/02-strategies/equities/connors-rsi2-mean-reversion.md) | `equities` | `strategy` | `empirical` | 在 200 日均线确认长期多头趋势的前提下，利用极短周期 RSI(2) 极度超卖（<10）捕捉短期流动性踩踏后的快速反弹。 |
| [基于 Copula 尾部相依的非线性统计套利](kb/02-strategies/equities/copula-pairs-trading.md) | `equities` | `strategy` | `peer-reviewed` | 通过 Sklar 定理分离边缘分布与联合相依结构，利用条件概率 P(U<=u\|V=v) 捕捉非正态、非线性的尾部协同偏离。 |
| [公司行为事件套利：并购负偏态、消失的指数效应与分拆强制抛售](kb/02-strategies/equities/corporate-events-ma-rebalance-spinoff.md) | `equities` | `strategy` | `peer-reviewed` | 三大经典公司行为套利分化显著：并购套利本质是卖出虚值看跌期权的极端负偏态；S&P 500 指数纳入效应已因提前抢跑近乎归零；公司分拆的制度性强制抛售仍是中小资金最有韧性的结构缝隙。 |
| [横截面动量](kb/02-strategies/equities/cross-sectional-momentum.md) | `equities` | `strategy` | `peer-reviewed` | 买入过去 12-1 个月相对强势股并做空弱势股的经典异象，百年跨市场稳健，但隐含熊市末期极端负 Beta 与看涨期权空头结构；不经波动率管理与行业/风格中性化极易遭遇毁灭性动量崩盘。 |
| [币股（DAT / Digital Asset Treasury）：mNAV 溢价、每股含币增速与融资稀释飞轮](kb/02-strategies/equities/digital-asset-treasury-mnav-and-dilution.md) | `equities` | `concept` | `practitioner` | 币股 = 上市公司持币 + 以高于净值的价格增发/发债买币的反射性飞轮：只有“每股含币增速 > 完全稀释股数增速”时融资才增值；mNAV 跌向 1 的瞬间飞轮反转，增发变毁灭性摊薄。 |
| [财报公告溢价](kb/02-strategies/equities/earnings-announcement-premium.md) | `equities` | `strategy` | `peer-reviewed` | 股票在预期财报公告前后数日平均录得显著高于非公告期的超额收益，但该策略极度依赖无前视偏差的预期公告日历，且面临极高换手成本、季报日历集中与公告跳空尾险。 |
| [事件驱动爆发枢轴 Episodic Pivot 与 CANSLIM 成长动量选股](kb/02-strategies/equities/episodic-pivot-and-canslim.md) | `equities` | `strategy` | `practitioner` | 结合 CANSLIM 基本面高成长筛选与财报/重磅催化触发的高换手跳空爆发（Episodic Pivot），捕捉机构建仓启动段。 |
| [行业 / 板块动量](kb/02-strategies/equities/industry-momentum.md) | `equities` | `strategy` | `peer-reviewed` | 在行业或细分板块横截面上买强卖弱，可用低成本 ETF 直接捕捉宏观盈利周期轮动；其统计显著性高度依赖最近 1 个月的行业续涨而非 12-1，且窄池集中度与样本外回撤不可低估。 |
| [信息扩散与动量溢出（Information Diffusion）：供应链、复杂集团、地理与共享分析师传导](kb/02-strategies/equities/information-diffusion-and-lead-lag-spillovers.md) | `equities` | `strategy` | `peer-reviewed` | 由于投资者注意力有限与机构研究分割，基本面新闻不会瞬间传遍全部关联公司；供应链客户、行业龙头、专利技术邻居、同城跨行业公司与复杂集团单业同行均存在系统性领先滞后，并可由共享卖方分析师覆盖网络统一解释。 |
| [IBS 日内相对收盘位置均值回归策略](kb/02-strategies/equities/internal-bar-strength.md) | `equities` | `strategy` | `empirical` | 用单根 K 线收盘价在日内高低点中的相对位置 IBS=(C-L)/(H-L) 度量尾盘失衡，低位买入、高位平仓捕捉隔日反弹。 |
| [卡尔曼滤波动态对冲比率配对交易 vs 静态 OLS 协整](kb/02-strategies/equities/kalman-filter-pairs-trading.md) | `equities` | `strategy` | `peer-reviewed` | 将对冲比率 β_t 视为随时间随机游走的隐藏状态，通过卡尔曼滤波在线递推估计价差均值与方差，克服静态 OLS 协整漂移。 |
| [有限注意力与“懒惰价格”（Lazy Prices）：财报文本变动、分心日与周五效应](kb/02-strategies/equities/lazy-prices-and-limited-attention-signals.md) | `equities` | `strategy` | `peer-reviewed` | 即使全部信息早已公开在 SEC 财报原文中，投资者因注意力稀缺仍只看数字表而忽视长文本改写与扎堆公告；Cohen-Malloy-Nguyen (2020) 证实 10-K/10-Q 文本大幅改动显著预测未来负超额，而财报扎堆日与周五公告会放大后续漂移。 |
| [低波动异象](kb/02-strategies/equities/low-volatility.md) | `equities` | `strategy` | `peer-reviewed` | 低总波动与低特质波动股票在风险调整后长期跑赢高波动股，源于杠杆约束、基准跟踪误差限制与彩票偏好，但实盘高度暴露于防御行业集中、利率久期与盈利质量重叠风险。 |
| [股票市场中性（EMN）：因子中性化与特质波动率定仓](kb/02-strategies/equities/market-neutral-factor-neutralization-and-idiosyncratic-sizing.md) | `equities` | `concept` | `peer-reviewed` | EMN 只承担特质风险：用协方差因子分解 V = XFX' + D 剥离因子暴露，把 alpha 按 IC 与特质波动率标定，再按逆特质波动率定仓；组合端因子约束与信号端残差化不等价，空头券源与借券费决定真实容量。 |
| [横截面机器学习的资产定价：零基准样本外 R²、IPCA 与无套利 SDF](kb/02-strategies/equities/ml-empirical-asset-pricing-and-cross-sectional-models.md) | `equities` | `strategy` | `peer-reviewed` | 横截面 ML 的胜负不在模型容量，而在零基准样本外 R²、动态 beta 与无套利 SDF 的经济约束；扣掉微盘/困境股与卖空摩擦后，多数『高 alpha』迅速消失。 |
| [开盘区间突破（ORB）：经典 Crabel 形态与美股个股 RVOL 筛选](kb/02-strategies/equities/opening-range-breakout.md) | `equities` | `strategy` | `empirical` | 以美股开盘前 5–15 分钟高低点定义日内方向共识；全市场无筛选基础版 ORB 夏普仅 0.48，实盘边际几乎全部依赖相对成交量（RVOL）筛选的催化剂个股（Stocks in Play）与严格止损滑点控制。 |
| [隔夜收益、隔夜漂移消失实证与日内突破时段互补](kb/02-strategies/equities/overnight-vs-intraday.md) | `equities` | `strategy` | `peer-reviewed` | 将日收益率拆解为隔夜与日内两段，区分全隔夜（Close-to-Open）、美东 2–3 a.m. 欧盘漂移与横截面拔河因子；NY Fed 2026 追踪证实 2–3 a.m. 漂移已在 2021–2025 接近归零，并与日内突破组合面临宏观跳空双边连杀风险。 |
| [配对交易](kb/02-strategies/equities/pairs-trading.md) | `equities` | `strategy` | `peer-reviewed` | 捕捉经济同源双资产相对价差均值回归的经典市场中性策略；静态距离法与普通协整在 2002 年后阿尔法已大幅衰减，实盘成败取决于基本面同源筛选、半衰期检验、融券可行性与发散止损纪律。 |
| [抛物线暴涨衰竭做空策略与逼空风控红线](kb/02-strategies/equities/parabolic-short-exhaustion.md) | `equities` | `strategy` | `practitioner` | 针对无基本面支撑的小盘妖股多日连续加速抛物线拉升，严禁在正面（Front-Side）逆势摸顶，仅在情绪衰竭反面（Back-Side）确认破位后轻仓做空。 |
| [PCA 统计套利](kb/02-strategies/equities/pca-statistical-arbitrage.md) | `equities` | `strategy` | `peer-reviewed` | 用滚动主成分（特征组合）剥离股票截面共同因子后，对数百只股票的特质累计残差拟合 OU 均值回归模型并按 s-score 交易；本质是大规模广义配对套利，成败系于因子维数控制、换手执行与极端去杠杆风控。 |
| [Piotroski F 分数](kb/02-strategies/equities/piotroski-f-score.md) | `equities` | `strategy` | `peer-reviewed` | 用 9 项二元会计健康检查在低估值价值股中剥离财务恶化的价值陷阱，原始高收益高度集中于低关注度小盘困境股，机构实盘宜将其改造为连续质量评分或排雷过滤层。 |
| [财报公布后漂移（PEAD）](kb/02-strategies/equities/post-earnings-drift.md) | `equities` | `strategy` | `peer-reviewed` | 盈余超预期后的价格漂移源于投资者对季度盈余自相关的反应不足与有限注意力，但现代美股大盘股漂移已基本在公告当日消化完毕，残余 Alpha 高度集中于中小盘、高交易摩擦与营收/指引复合意外。 |
| [质量 / 毛利率](kb/02-strategies/equities/quality-profitability.md) | `equities` | `strategy` | `peer-reviewed` | 以总资产标度的毛利率与现金营业利润率捕捉高质量企业的持续超额收益，与价值因子负相关且具备危机防御属性，但须严防指标定义过拟合与估值拥挤。 |
| [法定披露事件：SEC Form 4 内部人集群买入、13D 举牌、8-K 与股票回购甄别](kb/02-strategies/equities/regulatory-filings-insider-and-buybacks.md) | `equities` | `strategy` | `peer-reviewed` | 公开法定披露的信息不对称并非全部被瞬间定价：剔除常规计划减持后，高管（CEO/CFO）公开市场集群买入与真金白银缩股的回购仍具中频漂移溢价，而 8-K 首跳已彻底沦为毫秒延迟竞赛。 |
| [残差动量](kb/02-strategies/equities/residual-momentum.md) | `equities` | `strategy` | `peer-reviewed` | 先对 Fama-French 共同因子回归剥离系统性暴露，再按过去 12-1 个月特质残差的信息比率排序；在保持相近毛收益的同时将风险减半、夏普翻倍并大幅削弱动量崩盘左尾。 |
| [空头头寸信号](kb/02-strategies/equities/short-interest.md) | `equities` | `strategy` | `peer-reviewed` | 高空头头寸与高融券费率浓缩了知情卖空者的负面私有信息，使高做空股显著跑输而低做空股温和跑赢，但实盘直接跟空极易受 Special 高借券费、召回风险与散户逼空摧毁。 |
| [短期反转](kb/02-strategies/equities/short-term-reversal.md) | `equities` | `strategy` | `peer-reviewed` | 买近期超跌、卖近期超涨的周度或月度横截面策略，经济本质是向非知情资金流提供流动性赚取隐含价差；毛收益看似惊人，但超高换手、买卖价差反弹幻觉与知情事件逆向选择是主要死因。 |
| [规模（小盘股溢价）](kb/02-strategies/equities/size-small-caps.md) | `equities` | `strategy` | `peer-reviewed` | 纯市值排序的小盘股溢价在 1981 年公开后已基本消失且高度集中于高成本微盘股与一月效应，唯有剔除垃圾股（控制质量）或叠加流动性筛选，规模因子才重新显现稳健溢价。 |
| [月末效应](kb/02-strategies/equities/turn-of-the-month.md) | `equities` | `strategy` | `peer-reviewed` | 股市历史超额收益高度集中在每月最后一个交易日至下月前三个交易日（TOTM），源于养老金与薪资固定日程的机械性资金流入；其独立夏普难以支撑高杠杆单跑，主要价值在于机构大额调仓择时与现金闲置增益。 |
| [价值（账面市值比）](kb/02-strategies/equities/value-book-to-market.md) | `equities` | `strategy` | `peer-reviewed` | 账面市值比捕捉低估值资产的风险与行为溢价，但传统 B/M 因无形资产费用化与价格滞后而弱化，实盘须用 PIT 财报、无形资本调整、行业中性与质量过滤。 |
| [Agency MBS 量化：负凸性、提前偿付 OAS、UMBS TBA 与 Dollar Roll 融资](kb/02-strategies/fixed-income/agency-mbs-negative-convexity-prepayment-oas-and-tba-rolls.md) | `fixed-income` | `strategy` | `peer-reviewed` | 把提前偿付路径、OAS、TBA 交付选择和 Dollar Roll 隐含融资放进同一现金流账本，才能将 MBS 的票息收入与负凸性、CTD 和流动性风险分开。 |
| [公司债横截面因子、CDS 负基差套利与 TRACE 场外执行微结构](kb/02-strategies/fixed-income/corporate-bond-factors-cds-negative-basis-and-otc-execution.md) | `fixed-income` | `strategy` | `peer-reviewed` | 公司债因子先用 DTS 中性化和 IPCA 找横截面补偿，再用可借券、CDS 条款、回购和 TRACE 成交成本判断毛优势能否变成净收益。 |
| [利率互换多曲线、负互换利差、TIPS 通胀错价与 Swaption 波动率立方体](kb/02-strategies/fixed-income/irs-multicurve-ois-negative-swap-spreads-and-tips-inflation.md) | `fixed-income` | `strategy` | `peer-reviewed` | 把 OIS 折现、期限投影、通胀指数与波动率报价拆成可对账现金流，才能判断负利差或 BEI 错价是否覆盖保证金与资本约束。 |
| [国债收益率曲线量化：NS/NSS 拟合、PCA 蝶式与 Repo Specialness](kb/02-strategies/fixed-income/treasury-yield-curve-pca-butterflies-and-repo-specialness.md) | `fixed-income` | `strategy` | `peer-reviewed` | 用平滑曲线定位券级偏离，以 PCA 配平蝶式的水平与斜率风险，再用逐券回购和凸性损益检验收敛能否兑现。 |
| [A 股场内 ETF 与 LOF 套利微结构：PCF 四类现金替代、IOPV 失真与 QDII 限购双杀](kb/02-strategies/market-microstructure/china-etf-pcf-cash-substitution-and-lof-qdii-arbitrage.md) | `market-microstructure` | `strategy` | `practitioner` | A 股 ETF 套利的边界不在溢价率而在 PCF：现金替代标志决定谁承担成分股买不到的成本，15 秒 IOPV 的现金项只是预估，真实结算是 T+1 公布的现金差额；LOF 再叠加深市双登记系统与限购，100 元申购遇 5 元最低佣金即 5% 瞬时损耗。 |
| [跨市场领先-滞后（Lead-Lag）套利与防御：价格发现层级、延迟悬崖与毒流博弈](kb/02-strategies/market-microstructure/cross-venue-lead-lag-arbitrage.md) | `market-microstructure` | `strategy` | `empirical` | 同一资产在不同交易所存在毫秒至秒级价格发现滞后；进攻端靠 Taker 狙击慢盘口但受高费率墙、延迟悬崖与反毒流反制，更可持续的高阶用法是将其转为 0 费 Maker 的防御性公允价预言机。 |
| [ETF 一二级市场套利与授权参与人（AP）申赎机制：公允净值、流动性错配与失效边界](kb/02-strategies/market-microstructure/etf-arbitrage-ap-creation-redemption.md) | `market-microstructure` | `strategy` | `peer-reviewed` | ETF 价格锚定底层一篮子资产依赖授权参与人（AP）在一级市场实物/现金申赎与二级市场做市对冲；但债券等流动性错配资产与跨境额度受限品种在极端压力下会出现巨幅折溢价，无 AP 通道的散户不可盲目做折溢价收敛。 |
| [订单流 / 订单簿失衡（OFI 与 OBI）](kb/02-strategies/market-microstructure/order-book-imbalance.md) | `market-microstructure` | `strategy` | `peer-reviewed` | 通过盘口买卖挂单量静态失衡（OBI）与逐事件排队增量失衡（OFI）预测未来数毫秒至数秒的中间价变动；对非共置低延迟团队而言，其核心价值是优化挂单执行与躲避逆向选择而非独立吃单盈利。 |
| [预测市场全品类策略图谱：跨市场定价公式、微观实证基准与证伪矩阵](kb/02-strategies/market-microstructure/prediction-market-category-strategies-and-pricing.md) | `market-microstructure` | `strategy` | `empirical` | 系统拆解预测市场按品类划分的定价公式（期权触碰/数字期权、体育去水、期限风险率、先验收缩）与微观实证基准；72.1M 笔 Kalshi 成交证实 Taker 普遍支付乐观税（-1.12%），但源码审计揭示所谓 Maker +1.12% 实为互补镜像恒等式而非独立做市实盘收益。 |
| [预测市场 CLOB 做市：三资产库存、A-S/Logit 改造与开源审计](kb/02-strategies/market-microstructure/prediction-market-clob-market-making.md) | `market-microstructure` | `strategy` | `practitioner` | 预测市场做市是 Yes/No/USDC 三资产有界区间库存问题：规则含 p(1-p) 分类费率与奖励评分；A-S 在边界失效，源码审计揭示 poly-market-maker 重复报价、bs-p 填充项分母错写 k、poly-maker 奖励带压制毒性防守。 |
| [中金所股指期货（IH/IF/IC/IM）贴水结构：分红回落剥离、对冲压力与滚贴水指增核算](kb/02-strategies/multi-asset/cffex-index-futures-discount-dividend-and-roll-enhancement.md) | `multi-asset` | `strategy` | `practitioner` | 股指期货基差 ≈ 资金成本 − 分红 − 对冲压力三者的合成；滚贴水指增的真实超额必须对全收益指数核算，忽略分红项会产生约等于股息率的虚假 alpha，忽略保证金闲置现金与日内误触平今 10 倍手续费则会把它吃回去。 |
| [A 股可转债量化：T+0 微结构、强赎 / 下修 / 回售条款博弈、双低拆解与信用排雷](kb/02-strategies/multi-asset/china-convertible-bonds-clauses-double-low-and-credit-risk.md) | `multi-asset` | `strategy` | `empirical` | A 股可转债是 T+0、免印花税、±20% 涨跌幅的条款博弈品种；双低 = 价格 + 100×转股溢价率，其价格敏感度 1+100/CV 在低价券上放大到 2–3 倍，越便宜越危险，必须叠加四道信用排除门槛才可用。 |
| [可转债套利与慢速资本（TF 分解、Delta 中性 Carry 与套利崩溃）](kb/02-strategies/multi-asset/convertible-bond-arbitrage-and-slow-moving-capital.md) | `multi-asset` | `strategy` | `peer-reviewed` | 可转债套利的多头是含信用风险的混合证券、空头是股票与借券：TF 分解把债底按 r+s 贴现、转股价值按 r 贴现，收益来自票息加返息减融资与借券费的正负 carry、Gamma 凸性与便宜度收敛；致命处在融资 haircut 骤升时慢速资本来不及进场，价差可持续数月。 |
| [跨资产信息扩散：股债动量溢出、CDS 领先股票与资本结构传导](kb/02-strategies/multi-asset/credit-to-equity-and-cross-asset-spillovers.md) | `multi-asset` | `strategy` | `peer-reviewed` | 同一企业的股票、公司债与 CDS 是同一资产的不同索取权，却由高度割裂的交易群体定价；股票特质动量向高收益/投资级公司债缓慢溢出，而银行贷后知情流推动 CDS 利差在重大信用恶化前显著领先股票下跌。 |
| [跨资产套息与全球套息因子（Cross-Asset Carry / GCAR）](kb/02-strategies/multi-asset/cross-asset-carry-and-global-carry-factor.md) | `multi-asset` | `strategy` | `peer-reviewed` | 用“价格不变时还能拿到多少收益”这一无模型定义统一股票、债券、商品、外汇、信用与期权的 carry，做多高套息、做空负套息并按波动率加权合成全球套息因子；单资产夏普约 0.5–0.9，组合层越过 1.0，代价是危机中的跨资产同步回撤。 |
| [CTA 流派分岔：纯价格趋势 vs 多策略另类市场，与最大夏普/最大危机凸性的取舍](kb/02-strategies/multi-asset/cta-schools-pure-trend-vs-diversified-and-alternative-markets.md) | `multi-asset` | `concept` | `practitioner` | CTA 并非单一物种：机构研究普遍指出，纯价格趋势侧重危机凸性，多策略加另类市场侧重正交收益流与长期夏普，两者在组合配置中存在显式取舍。 |
| [双动量](kb/02-strategies/multi-asset/dual-momentum.md) | `multi-asset` | `strategy` | `peer-reviewed` | 双动量将跨市场相对强弱与绝对超额收益过滤串联，本质是仅含两只风险资产与一只避险债的极简门控轮动；低换手、容量大，但极度依赖少数历史熊市切换且对单一避险债的股债同跌高度脆弱。 |
| [Dual Thrust 日内区间突破策略](kb/02-strategies/multi-asset/dual-thrust.md) | `multi-asset` | `strategy` | `practitioner` | 基于前 N 日振幅与开盘价构建上下动态突破阈值，允许不对称系数 $K_1, K_2$ 适配多空结构差异。 |
| [Rob Carver EWMAC 多速度均线差趋势预测](kb/02-strategies/multi-asset/ewmac-trend-forecast.md) | `multi-asset` | `strategy` | `practitioner` | 用多组快慢指数均线差除以价格波动率生成连续预测值，经标准乘数缩放到绝对值均值 10、封顶 ±20 后加权合成仓位。 |
| [宏观日历与期权结构事件：Pre-FOMC 漂移衰减、CPI/NFP 波动率塌缩与 OpEx 钉扎](kb/02-strategies/multi-asset/macro-calendar-fomc-cpi-opex.md) | `multi-asset` | `strategy` | `peer-reviewed` | 宏观日历与期权到期构成跨资产波动率锚点：Pre-FOMC 漂移发表后已明显衰减；CPI/NFP 的核心定价博弈在隐含波动幅与事后 IV Crush；OpEx 做市商正负 Gamma 墙会显著扭曲事件前后的日内路径。 |
| [管理期货 CTA 基金层架构：多资产 × 多速度趋势集成、波动率目标、危机 Alpha 与 Carry+趋势互补](kb/02-strategies/multi-asset/managed-futures-cta-architecture.md) | `multi-asset` | `concept` | `peer-reviewed` | CTA 不是一条 TSMOM 信号，而是基金层架构：跨四大资产的多市场广度 × 快中慢多速度趋势集成 × 逆波动率缩放与组合波动率目标 × Carry 等互补袖套，产出危机 Alpha 与正偏度；指数复制省费用，却拿不到展期、执行与小众市场 Alpha。 |
| [R-Breaker 日内突破与反转策略](kb/02-strategies/multi-asset/r-breaker.md) | `multi-asset` | `strategy` | `practitioner` | 基于前一周期高低收计算 6 条关键价格线，将趋势突破（空仓入场）与两步确认反转（持仓遇极端区回落）结合的经典日内策略，但高换手极度依赖低手续费执行。 |
| [风险平价（Risk Parity / Equal Risk Contribution）](kb/02-strategies/multi-asset/risk-parity.md) | `multi-asset` | `strategy` | `peer-reviewed` | 令股票、名义债券、通胀挂钩债与商品等大类资产对组合总方差的边际风险贡献相等，并辅以适度杠杆锚定目标波动率；本质是对杠杆厌恶溢价与全天候宏观分散化的系统收割，但极度脆弱于高通胀加息引发的股债同跌。 |
| [系统宏观与宏观动量（Systematic Global Macro / Macro Momentum）](kb/02-strategies/multi-asset/systematic-global-macro-and-macro-momentum.md) | `multi-asset` | `strategy` | `empirical` | 用商业周期（增长与通胀）、国际贸易、货币政策与风险情绪四个宏观主题替代价格趋势，在四类资产上同时建多空与方向性组合；与趋势跟踪相关性约 0.4、与分散风格溢价约 0.2，尾部互补，但全部业绩为假设性毛收益且事后偏差显著。 |
| [时间序列动量（TSMOM / 跨资产趋势跟踪）](kb/02-strategies/multi-asset/time-series-momentum.md) | `multi-asset` | `strategy` | `peer-reviewed` | 对股指、债券、外汇与商品数十个独立期货市场按自身过去 1–12 个月超额收益符号做多或做空，并以近期波动率倒数缩放单品种风险；提供极具价值的“危机 Alpha”微笑曲线，但无趋势震荡期可连续多年跑输。 |
| [国债现券-期货基差与资金套利（CTD、IRR 与杠杆基差交易）](kb/02-strategies/multi-asset/treasury-cash-futures-basis-and-fi-arbitrage.md) | `multi-asset` | `strategy` | `peer-reviewed` | 现券-期货基差把交付期权价格、回购融资成本与 CTD 选择压缩进净基差与 IRR 两个数字；裸基差收益 100 天常不足 50bp，必须靠 17 倍级金融杠杆放大，代价是回购展期风险叠加期货追加保证金的流动性螺旋。 |
| [趋势跟踪的凸性引擎：方差差恒等式、单日跳空盲区与信号饱和](kb/02-strategies/multi-asset/trend-following-convexity-variance-and-signal-saturation.md) | `multi-asset` | `concept` | `peer-reviewed` | 趋势跟踪的累计盈亏恒等于长期已实现方差减短期已实现方差，因此只对冲持续时间与滤波器尺度匹配的趋势，对单日跳空几乎零收益。 |
| [趋势过滤资产配置（10 个月均线）](kb/02-strategies/multi-asset/trend-filter-asset-allocation.md) | `multi-asset` | `strategy` | `peer-reviewed` | 以月度 10 个月均线对五大类资产独立实施多头/现金二值择时，核心价值是利用波动率聚集截断漫长熊市回撤而非跑赢牛市；高频震荡与 V 型反转是其结构性成本。 |
| [海龟交易法则：唐奇安通道突破与 ATR 风险单位](kb/02-strategies/multi-asset/turtle-donchian-breakout.md) | `multi-asset` | `strategy` | `practitioner` | 以 20/55 日唐奇安通道捕捉趋势突破，并用 ATR 标准化风险单位 N 统一跨品种仓位与金字塔加仓。 |
| [价值 + 动量无处不在](kb/02-strategies/multi-asset/value-and-momentum-everywhere.md) | `multi-asset` | `strategy` | `peer-reviewed` | 在八大市场横截面上同步构建市场中性价值与动量多空组合，利用二者约 -0.4 至 -0.6 的结构性负相关实现低相关性风险对冲，但受共同流动性冲击与跨资产因子自由度约束。 |
| [波动率管理组合（Volatility Targeting / Managed Portfolios）](kb/02-strategies/multi-asset/volatility-targeting.md) | `multi-asset` | `strategy` | `peer-reviewed` | 利用波动率高度聚集而短期预期收益不随波动同步上升的特征，按目标波动率与近期已实现波动率之比动态缩放风险敞口；能显著削减危机厚尾与最大回撤，但高杠杆假设、融资成本与低波期突袭闪崩会明显压缩实盘夏普增益。 |
| [0DTE 卖波策略：半价差量纲、强平与左尾风险](kb/02-strategies/options-volatility/0dte-short-vol-strategies-frictions-and-tail-risks.md) | `options-volatility` | `strategy` | `empirical` | 0DTE 铁鹰的正中位数可以与负均值并存；先校验全腿半价差和手续费的单位，再按账户能否持有到期重建强平、结算与断腿损失。 |
| [备兑看涨（Covered Call）、现金担保看跌（CSP）、车轮策略与领口保护：平价等价性与收益归因](kb/02-strategies/options-volatility/covered-call-csp-wheel-and-collar-mechanics.md) | `options-volatility` | `strategy` | `peer-reviewed` | 由看涨-看跌平价可知，同到期同行权价的备兑看涨（Covered Call）与现金担保看跌（CSP）风险收益完全等价，车轮策略并非无风险收租机器；AQR 实证将其拆解为权益风险溢价、波动率风险溢价及占总风险约 25% 却几乎零补偿的朴素反转赌注。 |
| [币本位反向期权 Inverse Options 的非线性 Delta 与损益结构](kb/02-strategies/options-volatility/crypto-inverse-options.md) | `options-volatility` | `strategy` | `practitioner` | 币本位反向期权以 USD 计价但以 BTC/ETH 结算，导致币本位损益曲线呈现 S/(S) 非线性双曲特征，现货与永续对冲时必须扣除期权自身的币本位价值 Delta。 |
| [离散度交易（相关性风险溢价）](kb/02-strategies/options-volatility/dispersion-trading.md) | `options-volatility` | `strategy` | `peer-reviewed` | 卖出宽基指数波动率并按权买入成分股波动率，保持整体 Vega/Delta 近似中性以收割指数隐含相关性持续高于实际相关性的相关性风险溢价；属于多腿高摩擦专业交易台策略，核心风险是危机期相关性趋近 1。 |
| [动态对冲的影子希腊字母：曲面动态、Vanna-Volga 与已实现波动率估计器](kb/02-strategies/options-volatility/dynamic-hedging-shadow-greeks-and-rv-estimators.md) | `options-volatility` | `strategy` | `peer-reviewed` | BSM 的 Delta 只在连续对冲与恒定波动率下正确：真实曲面的粘性行权价机制、Vanna/Volga 交叉敞口与离散对冲误差共同决定对冲比率，估计器必须与再平衡频率同档。 |
| [Delta 中性 Gamma Scalping：已实现波动率 vs 隐含波动率套利](kb/02-strategies/options-volatility/gamma-scalping.md) | `options-volatility` | `strategy` | `peer-reviewed` | Gamma Scalping 通过对多头期权持续进行 Delta 中性再平衡，把标的日内震荡低买高卖转化为现金流，以覆盖 Theta 租金并赚取 RV 与 IV 之差。 |
| [期权到现货的信息扩散：平价偏离（IV Spread）、波动率偏斜（Smirk）与 O/S 成交量比](kb/02-strategies/options-volatility/option-to-stock-information-diffusion.md) | `options-volatility` | `strategy` | `peer-reviewed` | 由于期权提供高隐含杠杆并可规避股票现货的高额融券限制，掌握私有信息的交易者常率先在期权市场建仓；看涨-看跌平价 IV 偏离、个股波动率偏斜陡峭度与期权/现货成交量比（O/S）是三大经顶刊验证的跨市场领先信号。 |
| [铁鹰价差 Iron Condor、日历价差与期限斜率交易](kb/02-strategies/options-volatility/options-iron-condor-and-calendar.md) | `options-volatility` | `strategy` | `practitioner` | 铁鹰价差通过买入外翼封顶裸卖宽跨式的尾部风险，而日历价差则通过近远月错配直接交易波动率期限结构的斜率回归。 |
| [波动率偏度 Skew 交易与尾部保护策略](kb/02-strategies/options-volatility/options-skew-and-tail-hedging.md) | `options-volatility` | `strategy` | `peer-reviewed` | 波动率偏度反映市场对左尾崩盘与右尾逼空的不对称定价；偏度交易与尾部保护通过结构化价差在正常期降低持仓租金，并在危机爆发时提供凸性赔付。 |
| [跨式 Straddle 与宽跨式 Strangle 波动率交易](kb/02-strategies/options-volatility/options-straddle-and-strangle.md) | `options-volatility` | `strategy` | `practitioner` | 跨式与宽跨式通过同时买卖同到期日的 Call 与 Put 纯粹押注波动率高低，盈利取决于已实现波动与隐含波动率的差值。 |
| [SPX 0DTE 微结构：VIX1D 时钟、到期奇异性与做市商对冲流](kb/02-strategies/options-volatility/spx-0dte-microstructure-and-dealer-hedging-flows.md) | `options-volatility` | `concept` | `empirical` | 滚入到期日的做市商正 Gamma 可缓冲波动，当日投机流和负 Gamma 却可放大冲击；判断尾盘对冲方向须同时看库存、实际路径和 IV 变化。 |
| [VIX 期货基差与展期收益](kb/02-strategies/options-volatility/vix-futures-basis.md) | `options-volatility` | `strategy` | `peer-reviewed` | 交易 VIX 期货期限结构相对现货 VIX 的升贴水基差，升水时做空近月期货并用股指期货对冲股票 Beta 收割正展期收益，倒挂时反手做多；最大致命伤是波动率单日翻倍引发的强平与流动性断层。 |
| [CBOE 无模型 VIX 指数计算与方差互换复制](kb/02-strategies/options-volatility/vix-model-free-calculation.md) | `options-volatility` | `concept` | `peer-reviewed` | VIX 并非某一个平值期权的隐含波动率，而是利用全行权价虚值期权以 1/K^2 加权静态复制 30 天方差互换的无模型隐含方差平方根。 |
| [波动率曲面无套利、远期方差、VVIX 与做市商 Gamma 流向](kb/02-strategies/options-volatility/vol-surface-rv-forward-vol-vvix-and-dealer-flows.md) | `options-volatility` | `concept` | `peer-reviewed` | 曲面无套利把期限结构锁成远期方差；事件方差可剥离、波动率之波动率单独定价，而做市商 Gamma 不平衡与结构化产品供给把期权持仓机械地灌回现货价格。 |
| [波动率风险溢价（卖出看跌期权 / VRP）](kb/02-strategies/options-volatility/volatility-risk-premium.md) | `options-volatility` | `strategy` | `peer-reviewed` | 利用期权隐含方差系统性高于随后已实现方差的结构性保险溢价，通过现金担保卖出指数看跌期权或 Delta 对冲跨式组合收割 VRP；核心生死线在于严控杠杆与防范崩盘左尾跳跃。 |

<a id="03-backtesting-validation"></a>
## 03-backtesting-validation · 回测验证与反过拟合 (Backtesting & Validation)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [回测核心评估指标体系与解读陷阱](kb/03-backtesting-validation/backtest-metrics.md) | `—` | `concept` | `practitioner` | 单看年化收益或毛夏普毫无意义；严谨的回测评审必须联合检验净收益/毛收益衰减、样本外留存、t 统计量、水下时间、换手摩擦与尾部偏度。 |
| [回测上线前检查清单](kb/03-backtesting-validation/preflight-checklist.md) | `—` | `checklist` | `practitioner` | 从经济假设、时点数据、撮合仿真、反过拟合审计到模拟盘护栏的五道硬门禁清单；凡未给出定量阈值与反证结果的策略，一律不得进入真金实盘。 |
| [12 个回测陷阱](kb/03-backtesting-validation/twelve-backtest-pitfalls.md) | `—` | `pitfall` | `practitioner` | 系统梳理导致回测纸面夏普虚高、实盘亏损的 12 类结构性陷阱（前视偏差、幸存者偏差、成本低估、数据窥探等）及其诊断与修正规范。 |
| [时点数据 PIT、拆股分红复权与退市偏差](kb/03-backtesting-validation/point-in-time-and-corporate-actions.md) | `data-hygiene` | `pitfall` | `empirical` | 非时点基本面数据、错误的向前/向后复权方式与缺失退市股票收益，会让股票多因子与选股回测产生严重虚高；必须用 PIT 数据库、总收益复权与强制退市惩罚。 |
| [向量化回测 vs 事件驱动回测与双引擎对账](kb/03-backtesting-validation/event-driven-vs-vectorized.md) | `engine-design` | `architecture` | `practitioner` | 向量化回测用矩阵运算实现毫秒级原型筛选，但极易隐含前视偏差与状态失真；事件驱动回测严格按时间推进并还原实盘状态机，二者必须通过双引擎交叉对账消除实现分歧。 |
| [A 股回测撮合真实度：T+1、分板涨跌停、集合竞价不可撤、填充 K 线与法定费率](kb/03-backtesting-validation/ashare-backtest-fill-realism-and-frictions.md) | `engine-realism` | `pitfall` | `practitioner` | A 股回测失真来自在填充 K 线、涨跌停封板与价格笼子外成交，以及当日买入当日卖出、按报告期使用财报和超低佣金零滑点；修复顺序是可交易性掩码 → 时点对齐 → T+1 状态机与费率，最后才是信号。 |
| [回测引擎真实度 6 大通用失真陷阱与网格 / DCA 专属幻觉修复准则](kb/03-backtesting-validation/backtest-engine-realism-pitfalls.md) | `engine-realism` | `pitfall` | `empirical` | 回测收益虚高往往不是策略本身有效，而是引擎在跳空穿价止损、Maker/Taker 费率极性、滑点静默失效、限价裸触成交与保证金强平上制造了空气收益。 |
| [TradingView Pine Script 回测真实度陷阱：Broker Emulator 4 路径启发式、request.security 重绘矩阵与合成 K 线成交幻觉](kb/03-backtesting-validation/tradingview-pinescript-backtest-and-repaint-pitfalls.md) | `engine-realism` | `pitfall` | `empirical` | Strategy Tester 的漂亮曲线常由撮合器默认假设制造：4 tick 合成路径裁定同根止盈止损先后、不偏移的高周期请求搭配 lookahead_on 把未来收盘注入历史、Heikin-Ashi 合成价成交、成交后重算偷看收盘；迁移前须逐项核销。 |
| [VectorBT 模拟内核假设与 Commons Clause 边界：同 bar 收盘撮合、现金复用与拒单码](kb/03-backtesting-validation/vectorbt-simulation-assumptions.md) | `engine-realism` | `pitfall` | `practitioner` | VectorBT 开源版默认以当根收盘价成交、同 bar 卖出款在同一循环内被买单复用、PartialFill 是拒单而非成交且无成交量约束；它只适合做快速排雷层，且 Apache-2.0 + Commons Clause 禁止转售与托管服务。 |
| [改策略前的交易亏损病因体检框架（Trade Autopsy）](kb/03-backtesting-validation/trade-loss-forensics.md) | `forensics` | `checklist` | `peer-reviewed` | 实盘或回测出现亏损时，切忌凭直觉盲目改止损或加过滤；应先通过执行缺口对账、MAE/MFE 死因分型、入场优势比、插针审计、连亏聚簇与因果元标签定位真正病因。 |
| [回测路径的函数型数据分析：FoSR / Scalar-on-Function 回归、参考相对曲线与开源实现对照](kb/03-backtesting-validation/functional-data-analysis-backtest-paths.md) | `metrics` | `concept` | `empirical` | 夏普 / CAGR / MaxDD 把整条回测压成一个数，丢掉优势何时出现、何时反转、如何随基准状态变化；对窗口化净值曲线做 FoSR / SoFR 函数回归可量化策略对参考路径的条件反应度——只是方法学演示，不是 alpha 证明。 |
| [超越夏普：Sortino、Calmar、Omega、Ulcer Index 与盈亏期望拆解](kb/03-backtesting-validation/risk-adjusted-metrics-deep-dive.md) | `metrics` | `concept` | `empirical` | 夏普比率把向上暴涨也当作惩罚项，且对厚尾与回撤持续时间完全失明；评估策略必须联合 Sortino、Calmar、Omega、Ulcer Index、Tail Ratio 与盈亏期望拆解做多维体检。 |
| [6 层反过拟合与跨标的零重调审计框架](kb/03-backtesting-validation/overfitting-six-layer-audit.md) | `overfitting` | `checklist` | `peer-reviewed` | 单看全样本复利收益和夏普极易自欺；任何策略改动或新参数上线前，必须依次通过复利去偏、样本外分期、离群刀切、多重检验(DSR/PBO/SPA)、参数高原与未触碰跨标的零重调 6 层守门。 |
| [实盘与回测偏差的系统排查手册](kb/03-backtesting-validation/live-backtest-discrepancy-debugging.md) | `reconciliation` | `checklist` | `practitioner` | 实盘与回测不一致时，应按时间对齐、数据同源、订单状态机、撮合队列与延迟四层漏斗逐笔对账，优先排查最容易造成系统性单边漂移的执行与时钟误差。 |
| [市场体制识别与结构断点检验：HMM、CUSUM 与波动率分层](kb/03-backtesting-validation/regime-detection-and-structural-breaks.md) | `regimes` | `concept` | `peer-reviewed` | 金融市场在低波牛市、高波震荡与危机崩盘之间切换；通过隐马尔可夫模型 HMM、CUSUM 变点检验与波动率-相关性分层，可提前识别体制漂移并隔离策略失效期。 |
| [事件研究方法论与统计防坑：CAR/BHAR、日历时间组合与聚簇检验](kb/03-backtesting-validation/event-study-methodology-and-pitfalls.md) | `statistical-tests` | `pitfall` | `peer-reviewed` | 把常规回测直接套在事件驱动策略上极易制造虚假高 t 值；标准事件研究必须严格区分估计窗与事件窗、用 CAR/BHAR 剥离市场 Beta、用日历时间组合或 Kolari-Pynnönen 修正横截面事件聚簇，并把信号时间戳精确钉死在公开接收秒级。 |
| [合成金融数据、噪声照妖镜与极端压力情景](kb/03-backtesting-validation/synthetic-data-and-stress-scenarios.md) | `stress-test` | `concept` | `peer-reviewed` | 真实历史只有一次样本实现且可能缺失极端黑天鹅；通过合成受控人工序列检验策略逻辑、注入厚尾/闪崩压力情景与纯噪声照妖镜，可在实盘前暴露策略盲区。 |
| [蒙特卡洛路径重排、块自助法与 White 现实检验](kb/03-backtesting-validation/monte-carlo-and-permutation-tests.md) | `validation` | `concept` | `peer-reviewed` | 单条回测曲线的夏普和回撤极度依赖历史偶然路径；通过交易重排、块自助法（Block Bootstrap）与价格序列置换检验，可剥离幸运成分并量化真实统计显著性。 |
| [滚动前推 WFO 与组合清除交叉验证 CPCV](kb/03-backtesting-validation/walk-forward-and-cpcv.md) | `validation` | `concept` | `peer-reviewed` | 普通 K 折交叉验证在金融序列上必遭信息泄漏；滚动前推 WFO 检验时间外推稳定性，CPCV 通过清除与禁运期在多条合成路径上直接测算过拟合概率 PBO。 |

<a id="04-execution-microstructure"></a>
## 04-execution-microstructure · 执行微结构与链上机制 (Execution, Microstructure & On-Chain)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [收盘集合竞价微结构：NASDAQ Closing Cross、NOII 失衡披露与价格收敛](kb/04-execution-microstructure/closing-auction-nasdaq-cross-imbalance.md) | `auctions` | `concept` | `practitioner` | 美股收盘集合竞价（NASDAQ Closing Cross）在 16:00:00 ET 通过单价最大成交量撮合生成官方收盘价；理解 15:50–16:00 的 NOII 失衡披露、far_price（仅拍卖单）与 near_price（含连续盘口）的偏离含义，是做收盘执行与失衡流动性提供的核心基础。 |
| [交易所真实度审计（Vol/PoR 与 OI/PoR）与对手方冻结回滚风险](kb/04-execution-microstructure/exchange-por-forensics-and-counterparty-clawback.md) | `counterparty-risk` | `concept` | `practitioner` | 成交量可零成本刷，未平仓合约每张都锁真实保证金；用日均量/核心储备与未平仓名义/核心储备两把尺子，以链上全额锁仓平台为基准识别刷量与储备口径粉饰；盈利后的冻结、回滚与和解是更直接的对手方风险。 |
| [加密永续合约核心机制：指数价、标记价、自动减仓 ADL 与阶梯保证金](kb/04-execution-microstructure/perp-mechanics-mark-adl-margin.md) | `crypto-perp` | `concept` | `practitioner` | 永续合约的强平与未实现盈亏不按最新成交价而是按标记价格结算；大仓位面临阶梯维持保证金率攀升，极端插针行情下保险基金耗尽将触发盈利方强制自动减仓 ADL。 |
| [机构拆单算法：TWAP、VWAP、POV 与 Almgren-Chriss 最优执行](kb/04-execution-microstructure/algorithms-twap-vwap-almgren-chriss.md) | `execution` | `concept` | `peer-reviewed` | 大单直接市价吃单会击穿盘口并暴露意图；TWAP 与 VWAP 按时间或历史成交量曲线均匀拆单，POV 跟踪实时成交占比，Almgren-Chriss 则在冲击成本与价格漂移风险间求解最优执行轨迹。 |
| [执行引擎（EMS）母子单状态机、原生与合成冰山单及崩溃断点续传](kb/04-execution-microstructure/ems-parent-child-fsm-iceberg-and-crash-resumption.md) | `execution` | `architecture` | `practitioner` | 母单轨迹是连续函数，真实执行是离散异步报文；只有把数量守恒做成不变量、撤单未确认就不释放量、剩余量仅在终态归还，并叠加追赶封顶与恢复门禁，超额成交、追赶海啸与重启孤儿单才能在结构上被排除。 |
| [Maker-First 被动限价执行与逆向选择控制](kb/04-execution-microstructure/maker-first-and-adverse-selection.md) | `execution` | `concept` | `practitioner` | 对中高换手策略，将开仓与计划止盈由市价 Taker 切换为受控的 Maker-First 被动限价，可通过降费与少跨价差改善净收益，但须对未成交机会成本与逆向选择做配对回放验证，且保护性止损严禁改被动单。 |
| [CEX 交易费率优化与交易对选择策略](kb/04-execution-microstructure/cex-fees-and-symbol-selection.md) | `fees` | `concept` | `practitioner` | 高换手加密策略中手续费与滑点常吃掉过半毛利；选对低费率计价币对（如 USDC 永续）、叠加平台币折扣与 Maker-First 限价执行，并严格权衡盘口深度与逆向选择，是最直接的零过拟合增厚。 |
| [HFT 公司经济学与速度层级：收入三分法、单户 P&L 解剖、永久/暂时价格分离与赢家通吃的延迟排名](kb/04-execution-microstructure/hft-firm-economics-and-speed-hierarchy.md) | `hft-economics` | `concept` | `peer-reviewed` | HFT 的钱来自三条互不相同的腿——被动做市价差、跨场所延迟套利、短周期方向性 alpha；单户解剖显示价差捕获可能与库存亏损互相抵消，而相对延迟排名以赢家通吃的方式解释跨公司业绩分散。 |
| [高频回测中的概率队列位置与双边延迟建模](kb/04-execution-microstructure/queue-position-and-latency-modeling.md) | `hft-sim` | `concept` | `peer-reviewed` | L2 订单簿缺乏逐笔委托号，被动做市须用概率队列衰减与双边延迟分布防幻影成交；主动吃单（Taker）同样受延迟下的成交条件化逆向选择支配——盈利单高概率失败或滑点恶化、亏损单几乎必成交，静态滑点回测会系统性高估 PnL 22%–34%。 |
| [市场冲击理论：Kyle's Lambda、Amihud 非流动性与平方根冲击定律](kb/04-execution-microstructure/market-impact-kyle-amihud-sqrt.md) | `impact` | `concept` | `peer-reviewed` | 市场冲击非线性增长且存在跨市场普适的平方根定律；利用 Kyle's Lambda、Amihud 非流动性比率与平方根冲击公式，可在上线前定量估算策略的真实资金容量天花板。 |
| [母单冲击动力学：传播子模型、潜在订单簿（LLOB）与大样本慢衰减实证](kb/04-execution-microstructure/metaorder-propagator-latent-liquidity-impact-decay.md) | `impact-dynamics` | `concept` | `peer-reviewed` | 大额机构母单拆分产生的长记忆订单流与价格近似鞅性质之间存在尖锐矛盾；CFM 传播子模型与线性潜在订单簿（LLOB）证明平方根冲击是微结构自然涌现，永久冲击与成交量线性且速率无关，而 ANcerno 超过 800 万笔机构母单揭示冲击呈极慢幂律衰减，约 50 天才收敛至首日冲击的一半。 |
| [限价订单簿 LOB 机制、队列优先规则与微价格 Microprice](kb/04-execution-microstructure/lob-queue-priority-and-microprice.md) | `lob` | `concept` | `peer-reviewed` | 限价订单簿通过价格-时间（FIFO）或按比例（Pro-Rata）撮合排队订单；相比简单中间价，按盘口不平衡度加权的 Microprice 能更准确预测短期真实公允价格移动。 |
| [延迟套利竞赛与市场设计：CLOB 结构性租金、租金测度与批次拍卖 / Speed Bump / D-Limit 响应谱](kb/04-execution-microstructure/latency-arbitrage-races-and-market-design.md) | `market-design` | `concept` | `peer-reviewed` | 连续限价订单簿把「谁的价格更好」的竞争降级为「谁先到达」的竞争，必然产生机械延迟套利租金（单一 ES/SPY 配对约每年 7,500 万美元量级、全球约 50 亿美元/年）；批次拍卖、非对称速度缓冲与 D-Limit 是制度层压回这笔租金的三条不同路径。 |
| [做市核心模型：Avellaneda-Stoikov 与 GLFT 库存偏斜报价](kb/04-execution-microstructure/avellaneda-stoikov-and-glft-mm.md) | `market-making` | `concept` | `peer-reviewed` | 做市商的核心矛盾是赚取买卖价差与承担单边库存暴露之间的权衡；Avellaneda-Stoikov 与 GLFT 通过保留价格（Reservation Price）动态偏斜双边报价，在最优价差下主动消化库存风险。 |
| [Markout 曲线与逆向选择实证审计：做市商与限价执行的生死诊断](kb/04-execution-microstructure/markout-and-adverse-selection-audit.md) | `market-making` | `concept` | `empirical` | Markout 曲线把被动成交拆解为半价差捕获、返佣与成交后逆向漂移；加密永续实证表明裸挂盘口买一/卖一 10 秒净 Markout 普遍为负，靠静态吃价差无法生存。 |
| [加密做市商借币期权协议（Token Loan + Call Option）与低流通控盘足迹](kb/04-execution-microstructure/mm-token-loan-call-option-and-operator-terms.md) | `market-making` | `concept` | `practitioner` | 山寨币做市协议的标准骨架是“借币 + 欧式看涨期权”：项目方零现金借出 1%–5% 流通量，做市商获得免费上行期权并用 Delta 对冲在更高价位持续卖出，形成结构性抛压；MOVE 案例证明条款会在 TGE 当日被兑现为砸盘。 |
| [个人小资金零费率高频做市：Lead-Lag 公允价、GLFT 偏斜、UFR 约束与容量边界](kb/04-execution-microstructure/retail-zero-fee-market-making.md) | `market-making` | `concept` | `empirical` | 零 Maker 费率（如 USDC 永续 0% 挂单或 0/0 链上订单簿）是个人小资金跨过高频做市费率死线的唯一门票；盈利依赖主场 Lead-Lag 公允价与 GLFT 偏斜，但受极低容量、UFR 限频与负偏态黑天鹅硬约束。 |
| [交易者三分法、零和对手方经济学与做市商价差分解（Harris 框架）](kb/04-execution-microstructure/trader-taxonomy-zero-sum-and-dealer-spread-economics.md) | `market-making` | `concept` | `peer-reviewed` | 基于 Larry Harris（2003）第 8–14 章框架，将市场参与者按动机拆为功利型、逐利型与徒劳型，建立策略立项前的零和对手方审问、寄生型订单预测机制与做市商价差及库存漂移分解。 |
| [A 股程序化交易报告制度与高频交易认定：报告字段、300 笔 / 秒阈值与四类异常监控（规则截至 2026-01）](kb/04-execution-microstructure/china-program-trading-reporting-and-hft-rules.md) | `market-rules` | `concept` | `practitioner` | 程序化交易须先报告后交易、重大变更即报；高频交易按单账户申报加撤单每秒 ≥300 笔或单日 ≥20,000 笔认定，附带额外报告、更严监控与差异化收费；四类异常行为应在下单通道上用双窗口限流器事前拦截。 |
| [税务批次（Tax Lots）、成本基础与券商年结对账规范](kb/04-execution-microstructure/tax-lots-cost-basis-and-broker-reconciliation.md) | `market-rules` | `checklist` | `practitioner` | 高换手与跨年实盘若缺少独立税务批次台账，极易在年结时与券商 1099-B 或分红预扣产生巨额差异；本卡梳理分辖区规则要点、FIFO 与特定批次成本基数核算、公司行动分摊及 5 项必查对账清单。 |
| [美股账户、结算、保证金与熔断制度实务：T+1、PDT 改革、LULD 与洗售陷阱](kb/04-execution-microstructure/us-equities-account-margin-settlement-and-luld-rules.md) | `market-rules` | `concept` | `practitioner` | 梳理美股（美国司法辖区）实盘最常触发限仓、强平与税务亏损的五大制度：T+1 与 GFV、FINRA 4210 废除 25,000 美元 PDT 门槛（券商迁移过渡期至 2027-10-20）、Reg T 与组合保证金、MWCB/LULD 熔断及 61 天洗售与增发稀释。 |
| [港股量化微结构：牛熊证 MCE 残值与对冲冲击、CAS 两阶段价限与阶梯价位表新规](kb/04-execution-microstructure/hkex-microstructure-cbbc-mce-cas-and-trading-frictions.md) | `market-structure` | `concept` | `practitioner` | 港股量化的成本与风险结构由三件事决定：牛熊证 MCE 在标的触及收回价时强制收回且残值按观察期极值结算、CAS 第二阶段价限是 16:06 盘口区间而非固定百分比、正股往返法定规费 21.7 bps 是 ETF 与牛熊证 1.7 bps 的 12.8 倍。 |
| [提议者-构建者分离 PBS、私有 RPC 与 DEX-CEX 套利机制](kb/04-execution-microstructure/mev-pbs-and-orderflow-protection.md) | `onchain` | `concept` | `peer-reviewed` | 链上公共内存池的交易排序透明性催生了三明治抢跑与 DEX-CEX 套利；在 PBS 架构下，链上执行策略必须通过私有 RPC 隐藏订单流，并精确核算构建者贿赂与滑点保护。 |
| [链上数据与 PIT 实证边界](kb/04-execution-microstructure/onchain-data.md) | `onchain` | `concept` | `practitioner` | 区块链公开透明不等于链上信号天然有效；真正可用的链上量化指标集中在解锁供应、杠杆强平与稳定币流动性，而实体地址标签的事后回填是链上回测最致命的前视泄露。 |
| [预测市场微结构与错价套利](kb/04-execution-microstructure/prediction-markets.md) | `onchain` | `concept` | `empirical` | 预测市场是离散事件上的二元期权；超额收益来自优于市场的概率校准、互补合约与跨平台无风险套利以及长尾偏好偏差，但实盘生死往往取决于流动性冲击、资金锁定与结算条款争议。 |
| [集中流动性 AMM、再平衡损失 LVR 与 JIT 流动性博弈](kb/04-execution-microstructure/uniswap-v3-lvr-and-jit.md) | `onchain` | `concept` | `peer-reviewed` | 集中流动性（Uniswap v3）虽然成倍放大手续费资本效率，但也以同样倍数放大了 LP 被套利者收割的再平衡损失 LVR；被动 LP 必须与单区块精准插入的 JIT 流动性激烈竞争。 |
| [链上交易基础设施防坑手册：授权钓鱼、稳定币脱锚/冻结、预言机、L2 排序器与跨链桥风险](kb/04-execution-microstructure/onchain-wallet-stablecoin-oracle-and-bridge-risks.md) | `onchain-security` | `pitfall` | `empirical` | 链上量化与 DeFi 交易的最大本金损失往往来自底层基建而非策略亏损：系统梳理 EIP-2612 离线签名授权钓鱼、稳定币黑名单冻结与脱锚、预言机陈旧/操纵、L2 排序器停机强制逃生舱、跨链桥信任模型及蜜罐代币排雷清单。 |
| [期权实盘清算与爆仓防坑：OCC 自动行权、除息提前指派、Pin Risk、AM/PM 结算与 Box Spread](kb/04-execution-microstructure/options-exercise-assignment-pin-risk-and-settlement.md) | `options-clearing` | `concept` | `practitioner` | 期权交易者最惨烈的意外亏损往往不是看错方向，而是栽在清算与到期机制上：OCC $0.01 自动行权与 17:30 ET 盘后反行权窗口引发价差“断腿”裸敞口、除息日前夕被提前指派赔付股息、到期钉扎风险（Pin Risk）以及 SPX AM 结算 SOQ 跳空。 |
| [知情交易概率 PIN/VPIN 与订单流毒性预警](kb/04-execution-microstructure/vpin-and-order-flow-toxicity.md) | `order-flow` | `concept` | `peer-reviewed` | 当市场出现大量单边知情交易时，做市商与被动挂单方会持续遭受逆向选择损失；VPIN 在成交量时钟下实时度量买卖不平衡占比，用于提前预警流动性枯竭与闪崩。 |
| [跨场所智能订单路由（SOR）：费率修正合并簿、延迟均衡化与抵押品影子成本路由](kb/04-execution-microstructure/multi-venue-sor-latency-equalization-and-collateral-routing.md) | `order-routing` | `architecture` | `practitioner` | 原始 NBBO 只是名义价格；真正的路由目标是费率与标记修正后的有效净价，再叠加到达时序约束、抵押品占用与资金费率的影子成本——所有成本项必须显式换算到同一报价币量纲再比较。 |
| [自成交预防（STP/SMP）与洗售合规：两层次防御、跨场所原生规格矩阵与防环状态机](kb/04-execution-microstructure/self-trade-prevention-stp-smp-and-wash-trade-compliance.md) | `order-routing` | `concept` | `practitioner` | 同一受益所有人在多策略账户里双向在场，穿价量越过自有挂单前的排队队列即必然相撞；本地内存拦截无法保证原子性，必须结合本地预检与交易所原生 STP，并把 STP 终止当作独立终态。 |
| [美股订单路由、Wholesaler 内部化与 PFOF：价格改善、Make-Take 利益冲突与 Rule 605 审计](kb/04-execution-microstructure/us-equity-order-routing-pfof-and-internalization.md) | `order-routing` | `concept` | `peer-reviewed` | 零佣金不等于零成本：零售单被批发商以次美分内部化通常可获 NBBO 内侧价格改善（E/Q < 1），但跨券商来回执行损耗仍相差近 6.5 倍，叠加 Make-Take 返佣路由冲突与 BJZZ 方向误判，必须用 Rule 605/606 实测审计。 |
| [永续合约引擎黑盒：资金费率、标记价算法、清算瀑布与 ADL 机制对比](kb/04-execution-microstructure/perp-funding-mark-algorithm-design-and-adl.md) | `perpetual-futures` | `concept` | `practitioner` | 永续引擎三大黑盒：资金费率（利率项 + 溢价项 clamp、动态 8/N 结算）、标记价算法（TWAP vs 深度加权）与清算瀑布三阶段（IOC 砸盘→保险基金→ADL 分段排名），共同决定持仓成本、爆仓价与盈利腿被强平的顺序。 |
| [组合预测市场套利：边际多面体、Bregman 投影与 Polymarket 链上实证纠偏](kb/04-execution-microstructure/combinatorial-prediction-market-arbitrage.md) | `prediction-markets` | `concept` | `peer-reviewed` | 组合预测市场的无套利价格须落在由整数规划刻画的边际多面体内；Bregman/KL 投影仅严格适用于 LMSR 等平滑成本函数 AMM，而 Polymarket 实为 CLOB 订单簿，且 AFT 2025 约 4,000 万美元套利估算含 1 小时滚动窗与零费率口径。 |
| [Polymarket 套利实战：NegRisk 多结局荷兰账本、py-clob-client 下单签名陷阱与跨平台 / UMA 预言机风险](kb/04-execution-microstructure/polymarket-arbitrage-negrisk-and-oracle-risk.md) | `prediction-markets` | `strategy` | `practitioner` | Polymarket 套利的门槛不在看见 ΣP≠1，而在 n 条腿的成交与赎回路径、neg_risk 签名域、按价格建模的费用曲线和 UMA 预言机争议；NegRisk 互补、跨平台对冲、LLM 语义组合三类玩法死法各异。 |
| [美股融券做空微结构：Reg SHO（T+1 强平日历）、Short Rebate 负返息、Recall 强制买回与合成做空 / PIL 边界](kb/04-execution-microstructure/us-stock-loan-reg-sho-rebate-and-buy-in-mechanics.md) | `settlement-lending` | `concept` | `peer-reviewed` | 做空成本不是单一年化费率，而是「借券费 × 盯市市值」与「法定强平日历 × Recall」两段非线性叠加；T+1 生效后所有 S+k 型 Rule 204 死线整体前移一个营业日。 |
| [交易成本分析 TCA：价差、延迟、市场冲击与逆向选择四项拆解](kb/04-execution-microstructure/slippage-decomposition-tca.md) | `tca` | `checklist` | `empirical` | 把实盘滑点笼统归结为“滑点太大”无法指导优化；标准 TCA 将实施缺口拆解为显性费用、延迟漂移、市场冲击与逆向选择四项，精准定位执行损耗的真正源头。 |

<a id="05-risk-portfolio"></a>
## 05-risk-portfolio · 风控与仓位组合 (Risk & Portfolio Construction)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [凯利公式与机构仓位管理](kb/05-risk-portfolio/kelly-criterion.md) | `—` | `concept` | `peer-reviewed` | 凯利公式给出了长期复利增长率最大的理论仓位上限，但参数估计误差与厚尾会让全凯利沦为爆仓加速器；实盘须采用分数凯利，并与波动率目标及等风险贡献协同使用。 |
| [随机矩阵理论（RMT）与高维协方差去噪：Marchenko-Pastur 谱与旋转不变估计量 RIE](kb/05-risk-portfolio/rmt-marchenko-pastur-rie-covariance-cleaning.md) | `covariance-cleaning` | `concept` | `peer-reviewed` | 样本协方差矩阵在高维小样本（N/T 不趋近 0）下严重扭曲特征值与特征向量；CFM 的随机矩阵理论给出 Marchenko-Pastur 噪声谱界与最优旋转不变估计量（RIE），在无先验因子假设下系统性优于线性收缩与硬裁剪。 |
| [资金体量分层进化：杠杆递减阶梯、市场容量迁移与跟单逆向选择](kb/05-risk-portfolio/capital-tier-leverage-ladder-and-venue-migration.md) | `discretionary-practice` | `concept` | `practitioner` | 小资金靠高赔率换生存门槛，大资金靠低回撤保命：资金上台阶后必须主动下调名义杠杆上限、向更深的市场迁移、用“睡得着”校验仓位；而跟单者系统性拿到比领头羊更差的价格。 |
| [盈利提现纪律与场外本金隔离：反复利归零与交易所余额红线](kb/05-risk-portfolio/profit-withdrawal-and-off-exchange-reserve.md) | `discretionary-practice` | `checklist` | `practitioner` | 高杠杆下满仓复利的终点是零：一次穿仓、一次交易所暴雷或一次情绪失控就清空此前全部收益。把“交易所账面数字”换成不可回撤的场外净值，靠的是战役完结定比提现、场内余额硬上限与场外储备 ≥ 场内风险金三条机械规则。 |
| [止损几何学：固定百分比、ATR 止损、时间止损与追踪锁利的收益分布权衡](kb/05-risk-portfolio/stop-loss-geometry-and-tail-cost.md) | `exits` | `concept` | `empirical` | 止损本身不免费创造 Alpha，而是用胜率与震荡摩擦成本换取右偏分布并截断左尾；不同止损几何形制直接决定策略对假突破与跳空的敏感度。 |
| [固收与利率组合风险单位：DV01、关键利率久期（KRD）与凸性残差](kb/05-risk-portfolio/fixed-income-risk-units-dv01-krd-convexity.md) | `fixed-income-risk` | `concept` | `peer-reviewed` | 债券 ETF 与国债期货绝不可按名义本金配置：必须以 DV01 对齐基点风险；但总 DV01 为零只防平行移动，非平行曲线扭曲会通过关键利率久期（KRD）暴露产生巨额残差，大冲击下还须计入二阶凸性损益。 |
| [波动率拖累 Volatility Drag、杠杆 ETF 复利损耗与再平衡溢价 / 波动率收割](kb/05-risk-portfolio/volatility-drag-and-leverage-decay.md) | `leverage` | `concept` | `peer-reviewed` | 几何复利增长率等于算术收益减去一半方差（g ≈ μ - σ²/2），加 L 倍杠杆会把方差拖累放大 L² 倍；同一恒等式反过来读就是再平衡溢价：常数权重组合比成分几何增长的加权平均多出 ½·Σ w_i w_j·var(r_i − r_j)。 |
| [主经纪商（PB）融资与组合保证金架构：Reg T / OCC TIMS / CME SPAN 2、140% 再抵押红线与 Equity TRS](kb/05-risk-portfolio/prime-brokerage-portfolio-margin-tims-span-rehypothecation-and-trs.md) | `margin-financing` | `architecture` | `practitioner` | 保证金不是单一百分比，而是「法定情景网格 + 券商自有加码 - 跨腿抵扣」的可调函数；再抵押上限 140% 只在在岸实体成立，且 TRS 会把监管杠杆与披露同时搬到表外。 |
| [现金流口径下的净值会计：TWR、MWR 与份额化 NAV](kb/05-risk-portfolio/cash-flow-and-nav-accounting-twr-mwr.md) | `nav-accounting` | `concept` | `peer-reviewed` | 同一行情、同一账户，TWR 可 +20% 而 MWR 为 −14.49%：TWR 按外部现金流日切分连乘，衡量策略能力；MWR 解 IRR，衡量真实资金体验；份额化 NAV 是 TWR 的会计实现。 |
| [实时 PnL 状态机：成本基础法、Zero-Crossing 双腿分解与多币种 FX 归因](kb/05-risk-portfolio/real-time-pnl-cost-basis-and-multi-currency-fx-attribution.md) | `pnl-attribution` | `architecture` | `practitioner` | 实时 PnL 的全部正确性集中在两处：成本法只决定已实现与浮动的切分而不决定总额，以及任何穿越零仓的成交换手必须原子拆成平仓腿与开仓腿。 |
| [危机中的相关性趋 1 陷阱与真正低相关多策略组合构建](kb/05-risk-portfolio/correlation-breakdown-and-diversification.md) | `portfolio` | `pitfall` | `empirical` | 常规市场下的分散化在流动性危机中常瞬间失效（相关性趋 1）；真正抗危机的组合依赖跨机制策略低相关、波动率缩仓与结构性正偏度配置。 |
| [层次风险平价 HRP 与嵌套聚类优化 NCO](kb/05-risk-portfolio/hierarchical-risk-parity-hrp.md) | `portfolio` | `concept` | `peer-reviewed` | HRP 通过相关性聚类与二分递归平价绕开协方差矩阵求逆，NCO 则在簇内优化后再做簇间配置，显著降低样本外权重方差。 |
| [均值方差优化脆弱性、Ledoit-Wolf 协方差收缩与 Black-Litterman 模型](kb/05-risk-portfolio/mvo-shrinkage-and-black-litterman.md) | `portfolio` | `concept` | `peer-reviewed` | MVO 是“误差最大化器”；工程落地必须通过 Ledoit-Wolf 收缩改善协方差病态，并用 Black-Litterman 将市场均衡先验与主观观点贝叶斯融合。 |
| [连续权重到可成交离散组合：整手、最小名义额、最低佣金与保证金联合取整](kb/05-risk-portfolio/discrete-portfolio-rounding-and-lot-constraints.md) | `portfolio-construction` | `concept` | `peer-reviewed` | 优化器输出的连续目标权重无法直接下单；逐标的朴素四舍五入在小资金或高单手名义额下会破坏现金/保证金上限并制造严重净敞口漂移，必须按离散整手、最低佣金与敞口容差做联合取整与残差审计。 |
| [主动管理基本定律与有效下注宽度：IC、TC、相关性折损与高频大数定律边界](kb/05-risk-portfolio/fundamental-law-of-active-management-and-breadth.md) | `portfolio-construction` | `concept` | `peer-reviewed` | 信息比率由预测精度（IC）、约束传递系数（TC）与独立下注宽度（√BR）共同决定；但现实中标的横截面相关性、信号自相关、IC 时变策略风险与交易成本会迅速击穿理论上的 √N 放大幻觉。 |
| [多期组合优化与交易成本：SPO / MPC、aim portfolio 与交易净额化](kb/05-risk-portfolio/multi-period-portfolio-optimization-and-transaction-costs.md) | `portfolio-construction` | `concept` | `peer-reviewed` | 把 alpha、风险、交易成本与持有成本写进同一个凸目标，并用有限视野 MPC 只执行第一步，才能同时决定持有什么与换得多快；成本项让更多特征变得可用，而开源实现的默认成本参数系统性偏乐观。 |
| [单仓位状态机的零路径偏移条件缩仓与最小名义占位单](kb/05-risk-portfolio/path-preserving-conditional-sizing.md) | `position-sizing` | `concept` | `practitioner` | 在单仓位或反手互斥状态机中，二元硬过滤删信号会触发路径分叉与混杂归因；改用零路径偏移的条件缩仓或固定最小名义占位单，可在锁死交易路径的同时精准剥离低质风险敞口。 |
| [分层回撤熔断机制 vs 净值曲线择时陷阱](kb/05-risk-portfolio/drawdown-circuit-breakers-and-exit.md) | `risk-control` | `checklist` | `practitioner` | 净值曲线均线择时往往在回撤底部砍仓并错过反弹；实盘应区分“防止破产的分层熔断降仓”与“投机性的策略择时”，并用统计边界判定策略失效。 |
| [Rob Carver 信号标准化、封顶与分散乘数 FDM/IDM 框架](kb/05-risk-portfolio/carver-forecast-scaling-and-idm.md) | `sizing` | `concept` | `practitioner` | Carver 框架将任意策略信号统一标准化为均值绝对值 10、上限 ±20 的 Forecast，再通过 FDM 与 IDM 把分散化红利精确转化为风险预算乘数。 |
| [期货与永续合约保证金仓位计算：名义杠杆、维持保证金缓冲与跨币种联合保证金](kb/05-risk-portfolio/futures-and-margin-sizing.md) | `sizing` | `concept` | `practitioner` | 杠杆交易的仓位上限不由“交易所允许开多少倍”决定，而由“目标风险预算、维持保证金安全垫与最坏跳空情景下不被强平”共同决定。 |
| [马丁格尔、定投 DCA 与反马丁加仓：有限资金破产数学与生产去毒化](kb/05-risk-portfolio/martingale-dca-anti-martingale-sizing.md) | `sizing` | `concept` | `practitioner` | 马丁格尔是“越亏越加倍”的反凯利仓位规则：有限资金下每周期期望为零或负，破产概率随可承受加倍次数指数下降却永不为零；定投 DCA 只降方差不造 Alpha，反马丁/金字塔才是与凯利同向的加仓方式。 |
| [VaR 的次可加性缺陷、条件风险价值 CVaR/ES 与压力测试框架](kb/05-risk-portfolio/var-cvar-and-stress-testing.md) | `tail-risk` | `concept` | `peer-reviewed` | VaR 不满足次可加性且对尾部形状盲视，可能惩罚分散化并掩盖爆仓风险；CVaR（期望损失）是一致性风险度量，实盘需叠加历史与假设情景压力测试。 |
| [调仓缓冲区 No-Trade Band 与交易成本“限速规则”](kb/05-risk-portfolio/buffering-and-turnover-speed-limit.md) | `turnover` | `concept` | `practitioner` | 调仓缓冲区只在目标仓位偏离超过阈值时拉回边界，可削减 30–60% 无效换手；限速规则则从源头拦截成本超标的快信号。 |

<a id="06-research-systems"></a>
## 06-research-systems · 量化系统与模型架构 (Research Systems, Models & Data)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [事件溯源复式记账交易账本：科目表、逐币种守恒、双时态与 TigerBeetle/PostgreSQL 落地](kb/06-research-systems/event-sourced-double-entry-trading-ledger.md) | `accounting-ledger` | `architecture` | `practitioner` | 交易账本的正确性来自追加写的复式分录加逐币种借贷守恒，而不是可变余额表；再叠加双时态与幂等键，才能同时回答已发生什么、当时以为发生了什么。 |
| [盘后 T+1 清算、独立 Drop Copy 与四方自动对账分诊](kb/06-research-systems/post-trade-clearing-drop-copy-and-four-way-reconciliation.md) | `accounting-ledger` | `architecture` | `practitioner` | 盘后对账的价值不在“发现差异”而在“在开盘前把差异变成结构化分类与确定性分录”；四方数据源必须互相独立，Drop Copy 只证明交易所侧真相，绝不覆盖清算商的费用与融资科目。 |
| [AI Agent 加密量化技术栈与确定性边界](kb/06-research-systems/ai-agent-quant-boundaries.md) | `architecture` | `architecture` | `practitioner` | AI Agent 应该作为研究、诊断、监控与复盘的辅助侧车，而真正触碰资金的下单、风控与状态机必须由 100% 确定性代码作为主控制面。 |
| [一人对冲基金（Solo Hedge Fund）：商业经济学、能力边界与多策略对冲架构](kb/06-research-systems/one-person-hedge-fund-economics-and-architecture.md) | `architecture` | `architecture` | `empirical` | 拆解 AI 时代“一人对冲基金”的真实逻辑：技术上个人已可搭建多策略+对冲+统一风控的准机构体系，并坐拥小资金容量甜蜜区；商业上外部募资仍受合规刚性成本与信任赤字约束，必须按资金规模匹配载体。 |
| [零到一交易系统装配蓝图：Reuse / Buy / Own 三分红线、四赛道最小栈与渐进交付门禁](kb/06-research-systems/zero-to-one-trading-system-blueprint.md) | `architecture` | `architecture` | `practitioner` | 从零搭交易系统而不重造轮子，关键是把范围严格三分：交易所适配器、指标内核、统计检验、队列仿真一律复用；PIT 数据、逐笔历史、低抖动 VPS 值得买；只有目标仓位到订单意图的翻译、幂等查单、对账循环、保护单绑定、硬风控网关与审计台账必须自己写。 |
| [RD-Agent 与量化研究自动化层的定位边界](kb/06-research-systems/rd-agent-and-research-automation.md) | `automation` | `architecture` | `practitioner` | RD-Agent 不是直接接交易所的交易机器人，而是围绕“提假设→写代码→跑实验→看反馈→迭代”构建的研发自动化层；它必须架在诚实回测与严格反过拟合门禁之上。 |
| [另类数据与金融文本情绪：财报/新闻/链上特征的对齐陷阱与 Alpha 衰减](kb/06-research-systems/alternative-data-and-nlp-sentiment.md) | `data` | `architecture` | `peer-reviewed` | 另类数据的成败不取决于模型参数量，而取决于严格的发布时间对齐（PIT）、领域词典校准与 LLM 训练语料前视污染；SEC 对 App Annie 的执法划出了 MNPI/PII 合规红线。 |
| [跨标的实时截面冻结：Watermark、迟到事件与不可变决策快照](kb/06-research-systems/cross-sectional-realtime-snapshot-and-watermark.md) | `data-engineering` | `architecture` | `peer-reviewed` | 历史回测天然享有全截面同时到齐的上帝视角，而实盘多标的推送必然乱序与迟到；必须基于事件时间 Watermark、完成屏障与不可变决策快照冻结截面，消除“历史排名 ≠ 实盘排名”的隐蔽失真。 |
| [实时行情接入、L2 订单簿重建、交易日历与特征同源工程](kb/06-research-systems/market-data-ingestion-lob-sync-and-trading-calendars.md) | `data-engineering` | `architecture` | `practitioner` | 实盘行情接入的失败几乎都源于三件事：时间语义没固化、本地订单簿没做严格序列校验、在线与离线特征走了两套代码。三处都要用可复现的确定性契约把住。 |
| [双时态 Feature Store 与定时调度 DAG：PIT As-Of Join 契约、回填不可变性与 DST 防线](kb/06-research-systems/pit-feature-store-asof-join-and-scheduling-dag.md) | `data-engineering` | `architecture` | `practitioner` | 特征失真的根因不是算子写错，而是时间轴混淆：必须以 knowledge_ts <= decision_ts 加 TTL 截断定义唯一的 PIT 语义，并让调度由数据就绪而非挂钟驱动，回填只写新版本绝不覆盖历史分区。 |
| [证券主数据与历史身份映射：PERMNO、FIGI、代码复用与双时态重放](kb/06-research-systems/security-master-and-historical-identifiers.md) | `data-engineering` | `architecture` | `practitioner` | Ticker 会退市复用、CUSIP/ISIN 会随公司行动变更，直接按代码拼接行情与基本面必然污染时间线；必须以永久内部主键（PERMNO/FIGI/自建 sec_id）配生效区间表构建时点证券主数据。 |
| [GitHub 量化交易高含金量开源生态全景与选型指南](kb/06-research-systems/open-source-quant-projects-landscape.md) | `ecosystem` | `architecture` | `practitioner` | 按数据、因子计量、三类回测引擎、组合风控、实盘执行、高频微结构与高星避坑区七个层次，全景梳理 GitHub 最具实战含金量的量化开源项目，并给出不同规模团队的最小组合栈。 |
| [中高频交易工程基础：零拷贝、无锁队列、时钟同步、WebSocket 断线重连与幂等状态机](kb/06-research-systems/low-latency-cpp-rust-quant-basics.md) | `engineering` | `architecture` | `practitioner` | 中高频实盘系统的核心竞争力在确定性与异常恢复能力：通过无锁环形队列、零拷贝反序列化、NTP/PTP 时钟校验及幂等订单状态机消除竞态与重复下单。 |
| [国内期货 CTA 引擎工程：vnpy_ctastrategy 生命周期、回测统计口径陷阱与 CTP 实盘边界](kb/06-research-systems/china-futures-cta-engineering-vnpy.md) | `execution-frameworks` | `architecture` | `practitioner` | vnpy_ctastrategy 是国内期货 CTA 开源引擎标准（CtaTemplate→BacktestingEngine→CTP），但其回测将线性年化命名为 CAGR、240 天年化收益却用 252 天算下行风险，且模板手数与 ±5 偏移忽略波动率与 pricetick。 |
| [确定性事件回放与影子镜像：五类非确定性根因、四支柱状态机与意图差分](kb/06-research-systems/deterministic-event-replay-and-shadow-mirroring.md) | `execution-frameworks` | `architecture` | `practitioner` | 回放能复现事故靠的不是同一份策略代码，而是单线程核心、可注入时钟、入站先序 WAL 与确定性容器四支柱；影子的价值在意图差分，不在影子 PnL。 |
| [LEAN 引擎架构评析：五阶段 Algorithm Framework、撮合模型分层与自托管摩擦](kb/06-research-systems/lean-engine-architecture.md) | `execution-frameworks` | `architecture` | `practitioner` | LEAN 五阶段框架把信号、权重、下单与风控解耦，但撮合保真度受限于各资产 FillModel+FeeModel，且实盘连接器与历史数据不在主仓库，自托管维护成本显著高于 README 宣称。 |
| [实盘 OMS 对账与恢复：未知回执分类、启动与周期对账、保护单绑定与硬重启损失矩阵](kb/06-research-systems/live-oms-reconciliation-and-recovery.md) | `execution-frameworks` | `architecture` | `practitioner` | 本地订单与持仓只是交易所真相的缓存；实盘 OMS 的可靠性来自三件套——启动对账门禁、周期性 inflight / open / position 检查、按计数阈值升级的幂等查单，而不是每日终了报表。 |
| [多交易所统一抽象层的语义泄露与能力矩阵架构](kb/06-research-systems/multi-venue-adapter-semantic-leaks-and-capability-matrix.md) | `execution-frameworks` | `architecture` | `practitioner` | 统一封装必然泄露场所语义；可靠做法不是把差异抹平，而是把差异变成显式的能力契约——能在启动时清楚说出“这个场所不支持什么”，并为每个不支持项声明降级或拒绝启动。 |
| [Passivbot 架构审计：Rust 核心 DCA 机器人、动态间距、unstuck 认亏与回测真实度边界](kb/06-research-systems/passivbot-architecture.md) | `execution-frameworks` | `architecture` | `practitioner` | Passivbot 是 Rust 核心的多币种 DCA/马丁类机器人标杆：钱包敞口硬上限、次几何加仓、动态间距与 unstuck 认亏构成能活下来的风控骨架，但其 K 线穿价成交、同根先止盈后入场与净值下限强平三项假设使回测系统性偏乐观。 |
| [QMT / miniQMT（xtquant）券商终端量化平台：双模块架构、T+1 可卖量与网关过滤陷阱](kb/06-research-systems/qmt-xtquant-broker-terminal-quant-platform.md) | `execution-frameworks` | `architecture` | `practitioner` | QMT 是券商侧量化终端，miniQMT + xtquant 把它拆成 xtdata（行情，免交易登录）与 xttrader（交易）两个外部 Python 模块；接入前先读懂 T+1 可卖量、网关回报静默过滤与零成交量填充 K 线。 |
| [FIX / SBE / ITCH 线协议与会话恢复：141=Y 陷阱、二进制编码对比与四级延迟调优 ROI](kb/06-research-systems/wire-protocols-fix-sbe-itch-and-latency-tuning-roi.md) | `execution-frameworks` | `architecture` | `practitioner` | 会话层错误比策略错误更贵：经典 TradFi FIX 中盘中 141=Y 会永久丢掉断线期间未收的成交，而 Binance Spot FIX 反向强制 141=Y 且不支持重传；SBE 用 blockLength 换前向兼容却带来悬空缓冲风险；延迟调优的 ROI 必须先用预算方程判定交易所侧占比。 |
| [面向 CEX 中低频研究的加密因子层设计](kb/06-research-systems/crypto-factor-layer.md) | `factors` | `architecture` | `practitioner` | 加密量化不应机械照搬股票因子库，而应以动量、波动、流动性为主干，叠加 funding、basis、open interest 等加密原生状态变量，并严格区分方向性 Alpha 与拥挤度风控叠层。 |
| [HftBacktest 架构评析：逐笔 L2/L3 数据流、队列与延迟仿真及 Rust 加速](kb/06-research-systems/hftbacktest-architecture.md) | `frameworks` | `architecture` | `practitioner` | HftBacktest 专为高频做市与挂单策略设计，通过精确建模双向网络延迟与多种盘口队列位置模型，揭穿传统 K 线回测中“挂单必成交”的幻觉。 |
| [加密开源执行框架对比：Freqtrade 方向性 CTA vs Hummingbot 做市与套利](kb/06-research-systems/hummingbot-and-freqtrade-comparison.md) | `frameworks` | `architecture` | `practitioner` | Freqtrade 围绕 K 线与 CCXT 打造方向性 CTA/ML 闭环，Hummingbot 围绕挂单生命周期与做市/套利控制器构建；网格/DCA 层面前者是策略回调槽位加仓，后者只有等差分层与逐层独立止盈。 |
| [ML4T 机器学习交易全链路架构：从数据宇宙、特征工程、因果推断到实盘治理](kb/06-research-systems/ml4t-end-to-end-pipeline.md) | `frameworks` | `architecture` | `practitioner` | ML4T 全链路将金融机器学习拆解为 PIT 数据宇宙、无泄漏特征/标签管道、Purged K-Fold 交叉验证与信号到组合优化的四层架构，核心在防过拟合与可复现治理。 |
| [NautilusTrader 架构评析：Rust 核心 + Python 绑定与回测实盘同构设计](kb/06-research-systems/nautilus-trader-architecture.md) | `frameworks` | `architecture` | `practitioner` | NautilusTrader 以 Rust 实现确定性核心引擎与纳秒级内存消息总线，通过 Cython/PyO3 暴露 Python 策略接口，实现回测与实盘代码的零修改同构运行。 |
| [PySystemTrade 架构评析：Rob Carver 模块化期货 CTA 研究到生产全链路](kb/06-research-systems/pysystemtrade-architecture.md) | `frameworks` | `architecture` | `practitioner` | PySystemTrade 以严格的 DAG 分阶段管道与对象缓存架构，实现了从期货展期拼接、规则标准化到组合配权及 IBKR 自动执行的完整 CTA 闭环。 |
| [Qlib 方法论深度评析与加密市场迁移指南](kb/06-research-systems/qlib-methodology-and-crypto-migration.md) | `frameworks` | `architecture` | `practitioner` | Qlib 不是实盘执行引擎，而是面向 AI/ML 的量化研究操作系统；迁移到加密市场应借其分层研究链路、Score 评价体系与滚动实验纪律，而绝不照搬其股票默认标签与 Alpha158 配置。 |
| [顶级量化机构架构对比：多经理 Pod Shop、Center Book、单一大模型池与结构化做市](kb/06-research-systems/multi-manager-pod-shop-vs-single-book-architecture.md) | `institutional-architecture` | `architecture` | `practitioner` | 系统拆解现代顶级量化机构的三种资本与研究组织范式：多经理 Pod Shop（硬止损、Center Book、内部撮合与 Pass-Through 费用）、单一大模型池（统一信号融合与执行）及结构化定价做市（ETF 申赎套利硬边界与事件驱动特征工程），并指出每种架构的内生风险与对中小团队的借鉴边界。 |
| [深度学习限价订单簿预测（DeepLOB / TLOB）：架构演进与实盘落地边界](kb/06-research-systems/deep-lob-and-transformer-microstructure.md) | `ml-microstructure` | `architecture` | `peer-reviewed` | 梳理从 DeepLOB 到 TLOB 的订单簿深度学习演进，并揭示实盘最大真相：60%–70% 的离线方向准确率几乎全部死在价差、手续费与排队优先权上，唯一靠谱的落地定位是做市公允价偏斜或最优执行择时。 |
| [为什么 Transformer 在股票/低信噪比金融预测中常不敌树模型](kb/06-research-systems/transformer-vs-tabular-in-quant.md) | `modeling` | `concept` | `empirical` | 低信噪比、非平稳且高度表格化的横截面因子预测，归纳偏置天然偏向强正则 GBDT 与轻量时序模型；重型 Transformer 在样本不足与体制漂移下极易拟合过期噪声，不能盲目迷信大模型。 |
| [多策略虚拟子账户、内部净额化与归因：双账本不变量、反逆向选择转移定价与目标-增量聚合](kb/06-research-systems/multi-strategy-virtual-subaccounts-attribution-and-internal-netting.md) | `multi-strategy` | `architecture` | `practitioner` | 多策略共用一个保证金池时，交易所只认一个净仓位：策略级原生止损必然互相踩踏，正确解法是残差袖套恒等式 + 内部净额化 + 延迟盯市转移定价 + 账户级单一灾难止损。 |
| [定点算术与确定性舍入：float64 失效、加宽溢出证明与 RoundingVariance 记账](kb/06-research-systems/fixed-point-arithmetic-and-deterministic-rounding.md) | `numerical-kernel` | `architecture` | `practitioner` | 交易数值层的正确性不靠“小心处理浮点”，而靠三条结构约束：金额只走整数或十进制定点、乘除先加宽再回缩、每次取整的残差进独立方差科目。 |
| [PMS 组合再平衡引擎：凸求解器契约、四级确定性降级阶梯与篮子原子预锁流水线](kb/06-research-systems/pms-portfolio-rebalance-engine-and-solver-fallback.md) | `portfolio-engineering` | `architecture` | `practitioner` | PMS 的核心不是解出 w*，而是把“求解失败”变成确定性降级路径、把“篮子下发”变成三资源原子预锁：求解器状态必须白名单校验并独立复验残差，硬约束绝不为凑可行解而松弛。 |
| [交易所限频治理：闭环校准限流器、P0 撤单保留预算与四级优雅降级](kb/06-research-systems/exchange-rate-limit-governance-token-buckets-and-priority-queuing.md) | `rate-limiting` | `architecture` | `practitioner` | 波动率飙升时先死的是 API 配额而不是保证金：FIFO 会让撤单排在开仓后面、多维耦合限制会让省 weight 的努力失效，唯一解是闭环校准限流器 + 独享撤单保留预算 + 四级降级阶梯。 |
| [整机级故障、灾备演练（RTO/RPO）与单一执行实例防脑裂](kb/06-research-systems/host-failover-dr-and-single-writer-guard.md) | `reliability` | `architecture` | `practitioner` | 给交易系统盲目加一台“心跳超时自动接管的热备机”往往比单机更危险——网络分区或 GC 停顿会触发双写脑裂、杠杆瞬间翻倍；单人/小团队应坚持单一执行实例与 Fencing Token / API Key 吊销隔离，明确 RTO/RPO 并定期演练整机丢失恢复。 |
| [策略四阶段孵化、序贯衰减检验（SPRT/CUSUM）与人工干预双账本](kb/06-research-systems/strategy-incubation-sequential-decay-and-override-accounting.md) | `reliability` | `architecture` | `peer-reviewed` | 孵化期的资金加码必须由执行层指标与序贯统计检验驱动，而不是由短期 Sharpe 驱动；人工干预则必须用双账本把“纯系统反事实”与“实际成交”分离，否则永远无法判断干预是护栏还是漏洞。 |
| [实盘可观测性、防疲劳告警与交易所死人开关（Dead-Man's Switch）工程](kb/06-research-systems/trading-observability-alerting-and-dead-mans-switch.md) | `reliability` | `architecture` | `practitioner` | 交易系统的可观测性不是“多加几个 Grafana 面板”，而是要在交易所侧留下一个“我方还活着”的外部证明；告警则相反，必须靠分层、抖动抑制与抑制规则把噪声压到 P0 永远能被叫醒。 |
| [Mock 交易所混沌测试与不变量断言：十二类故障注入矩阵、DST 架构与安全/活性对偶](kb/06-research-systems/mock-venue-chaos-testing-and-invariant-assertions.md) | `reliability-testing` | `architecture` | `practitioner` | 交易所 Testnet 与纸面账户结构上抓不到真实故障；只有把时钟、网络、磁盘换成种子化仿真的 Mock Venue，并对守恒、终态、对账与限额同时断言安全性与活性，事故才会变成可复现用例。 |
| [内联前置风控网关：15c3-5 监管蓝本、五道确定性硬校验与四级 Kill Switch](kb/06-research-systems/pre-trade-risk-gateway-15c3-5-and-kill-switches.md) | `risk-gateway` | `architecture` | `practitioner` | 前置风控必须是策略之外、同步内联、失败即拒的确定性网关：参考价、价格箍、名义额、最坏情形仓位、reduce-only 五道硬校验，加上不依赖被杀进程的四级 Kill Switch。 |
| [盘中实时组合风险引擎：双速增量 Greeks、二维压力网格与自动去杠杆防振荡](kb/06-research-systems/realtime-portfolio-risk-greeks-and-stress-streaming.md) | `risk-gateway` | `architecture` | `practitioner` | 全组合实时风险的瓶颈不是定价精度而是聚合时延：必须用毫秒级增量维护加二阶泰勒做快路径、秒级确定性 IV 反演与无套利曲面做慢路径，并让 NaN 与陈旧曲面在比较层直接熔断。 |
| [交易基础设施安全（OpSec）：API 权限边界、机密隔离与供应链防盗](kb/06-research-systems/trading-infrastructure-opsec-secrets-and-supply-chain.md) | `security` | `checklist` | `practitioner` | “禁止提币”只能防资金被转出，防不了资产在交易所内部被反向交易抽干；真正的交易 OpSec 是权限边界、机密隔离、跨 UID 签名器与依赖冷却四件事的叠加，缺一层就等于没有。 |
| [量化时序存储选型：Parquet/DuckDB、ClickHouse、ArcticDB 与 QuestDB 分体量对比](kb/06-research-systems/timeseries-storage-parquet-duckdb-clickhouse.md) | `storage` | `architecture` | `practitioner` | 中小体量投研首选 Parquet+DuckDB 零运维组合；百亿行级 Tick/L2 分析选 ClickHouse 或 QuestDB；千万级窄表版本化存储则由 ArcticDB 胜任。 |
| [量化数据源、交易所 API 与数据卫生核查清单](kb/06-research-systems/data-sources-and-brokers.md) | `tooling` | `tooling` | `practitioner` | 系统梳理股票、宏观、期货期权与加密货币的主流免费/低成本数据源与实盘 API 选型要点，重点标明各免费源的幸存者偏差、修订前视与实盘对接红线。 |

<a id="07-postmortems-cases"></a>
## 07-postmortems-cases · 外部案例与实证尸检 (Postmortems & Empirical Case Studies)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [案例拆解：A 股异象复现——469 个异象在市值加权下 83%–87% 不显著与 CH-3 / CH-4 定价](kb/07-postmortems-cases/case-anomaly-replication-in-china-a-shares.md) | `academic-audit` | `case-study` | `peer-reviewed` | Li et al. (2024) 在主板断点 + 市值加权下复现 469 个 A 股异象，83%–87% 不显著；等权加全 A 断点的显著性来自被过度加权的微盘股；CH-3、CH-4 与 q-factor 定价最优。 |
| [案例拆解：Nefedov (2026) 加密因子夏普幻觉、消融阶梯与容量冲击](kb/07-postmortems-cases/case-nefedov-2026-illusory-sharpe.md) | `academic-audit` | `case-study` | `empirical` | 用 S1→S5 五级消融阶梯、累计试验数 N 校正与平方根市场冲击模型，定量剥离加密量化回测中由成本低估、数据窥探和流动性容量制造的虚假夏普。 |
| [学术争论尸检：复杂度之美（Kelly et al. vs 简约原则的高维岭回归边界）](kb/07-postmortems-cases/case-virtue-of-complexity-debate.md) | `academic-audit` | `case-study` | `peer-reviewed` | 2024 年 JF 论文宣称参数量远超样本量的高维岭回归能提升美股择时样本外夏普，引发学界激烈反驳：后续复现揭示其收益高度依赖隐式杠杆波动率放大、极小样本窗口与正态特征生成假设。 |
| [案例尸检：2024 日元套息平仓冲击（跨资产负偏度策略的同步流动性抽离）](kb/07-postmortems-cases/case-carry-trade-unwind-yen-2024.md) | `carry-crash` | `case-study` | `empirical` | 2024 年 8 月初日本央行意外加息叠加美国非农走弱，触发全球数千亿美元日元套息交易同步平仓：USD/JPY 急跌 12%、日经 225 单日暴跌 12.4%、VIX 盘中飙升至 65。 |
| [案例尸检：Amaranth 2006（天然气跨期价差过度集中、误判波动率与平仓陷阱）](kb/07-postmortems-cases/case-amaranth-2006.md) | `concentration` | `case-study` | `empirical` | 2006 年 9 月 Amaranth Advisors 因单名交易员在冬季/非冬季天然气跨期价差上押注过高且占市场未平仓量逾半，遭遇价差逆向走阔与清仓无人接盘，两周亏损 66 亿美元清盘。 |
| [案例尸检：FTX 2022 暴雷（中性套利策略的交易所对手方风险与资金分散纪律）](kb/07-postmortems-cases/case-ftx-2022-counterparty-risk.md) | `counterparty` | `case-study` | `empirical` | 2022 年 11 月全球第二大加密交易所 FTX 因挪用客户资产在 48 小时内暂停提现并破产，导致无数原本低风险的资金费率与期现中性套利量化基金瞬间损失 30%–100% 运营资本。 |
| [案例尸检：Archegos 2021（TRS 隐匿杠杆、多 PB 信息盲区与投行大宗火售囚徒困境）](kb/07-postmortems-cases/case-archegos-2021-trs-hidden-leverage-and-pb-fire-sale.md) | `counterparty-leverage` | `case-study` | `empirical` | 一家资本约 360 亿美元的家族办公室通过多家 PB 的信息隔离与静态互换保证金将总敞口放大至约 1,600 亿美元，崩盘时约 300 亿美元火售令多家投行合计损失超 100 亿美元。 |
| [案例尸检：2007 年 8 月量化地震（拥挤多因子策略的连环去杠杆踩踏）](kb/07-postmortems-cases/case-quant-quake-2007.md) | `crowding` | `case-study` | `peer-reviewed` | 2007 年 8 月初，在美股大盘风平浪静的情况下，众多高杠杆市场中性量化多因子基金因持仓高度重叠，遭遇单一玩家强平引发的 3 天 -20%~-30% 踩踏式回撤，随后迅速 V 型反转。 |
| [案例尸检：加密 3/12 与 5/19 连环清算（宕机、API 限频与跨所脱锚下的风控失效）](kb/07-postmortems-cases/case-crypto-312-and-519-cascades.md) | `crypto-crash` | `case-study` | `empirical` | 2020 年 3 月 12 日与 2021 年 5 月 19 日加密暴跌中，永续合约连环强平引爆交易所撮合拥堵、API 限频、插针脱锚与保证金转账堵塞，暴露了纯理想化执行假设在极端拥堵下的全面失效。 |
| [案例尸检：LUNA/UST 死亡螺旋（算法稳定币套利失效与链上预言机延迟教训）](kb/07-postmortems-cases/case-defi-luna-ust-depeg-2022.md) | `defi-crash` | `case-study` | `empirical` | 2022 年 5 月算法稳定币 UST 脱离 1 美元锚定，因内生铸销机制在信心崩溃时触发 LUNA 无限增发死亡螺旋，同时多协议预言机喂价延迟被套利者掏空池子，一周蒸发逾 400 亿美元市值。 |
| [案例尸检：大宗商品交割与逼空双极值（2020 WTI 负油价与 2022 LME 镍逼空撤单）](kb/07-postmortems-cases/case-commodity-delivery-extremes-wti-negative-2020-and-lme-nickel-2022.md) | `delivery-and-venue-risk` | `case-study` | `empirical` | 两次极值分别击穿两个假设：原油证明价格可以为负、对数正态定价会整体崩溃；LME 镍证明交易所可以追溯撤单，使跨场所套利的对冲腿变成裸敞口。 |
| [案例尸检：2009 动量崩盘与 Daniel-Moskowitz 动态波动率缩放补救](kb/07-postmortems-cases/case-momentum-crash-2009.md) | `factor-crash` | `case-study` | `peer-reviewed` | 2009 年 3–5 月美股危机见底反弹时，传统赢家减输家动量组合因做空高 Beta 崩盘股暴亏逾 40%；Daniel & Moskowitz 揭示其期权性左尾结构并提出动态波动率缩放补救，使夏普几乎翻倍。 |
| [案例尸检：LTCM 1998（高杠杆收敛套利遭遇相关性趋 1 与流动性枯竭）](kb/07-postmortems-cases/case-ltcm-1998.md) | `leverage-crisis` | `case-study` | `empirical` | 1998 年 LTCM 以 25:1 以上高杠杆运行全球固定收益收敛套利，在俄罗斯违约引发的流动性踩踏中遭遇跨策略相关性趋 1，4 个月亏损 46 亿美元并触发系统性救助。 |
| [2025 加密永续引擎双尸检：JELLY 预言机围猎 HLP 与 10·11 USDe 抵押品级联](kb/07-postmortems-cases/case-2025-jelly-oracle-and-usde-collateral-cascade.md) | `market-structure-failure` | `case-study` | `empirical` | JELLY 用碎片化现货污染预言机，把巨亏空头转嫁给共享抵押的 HLP；10·11 全网约 190–200 亿美元爆仓中，Binance 盘内 USDe 砸至 0.65 美元而链上近 1 美元，内部价折算抵押品触发被动加杠杆级联。 |
| [案例尸检：2010 美股闪电崩盘（无价限执行算法、做市商撤单与跨市场流动性真空）](kb/07-postmortems-cases/case-flash-crash-2010.md) | `microstructure` | `case-study` | `empirical` | 2010 年 5 月 6 日，某基金用无价格限制的成交量比例算法抛售 41 亿美元 E-mini 标普期货，引发做市商库存饱和撤单与跨市场传导，道指在 20 分钟内暴跌近千点并出现 1 美分成交荒诞报价。 |
| [案例尸检：Knight Capital 2012（废弃开关复用与漏部署致 45 分钟亏 4.4 亿美元）](kb/07-postmortems-cases/case-knight-capital-2012.md) | `ops-disaster` | `case-study` | `empirical` | 2012 年 Knight Capital 因复用废弃功能开关且 8 台路由服务器漏部署 1 台，开盘 45 分钟内向纽交所狂发数百万笔错单亏损 4.4 亿美元并濒临破产。 |
| [假设证伪日志与量化失败案例库：从 10 类失败机制到可执行回归测试](kb/07-postmortems-cases/case-falsification-log.md) | `postmortem` | `case-study` | `empirical` | 以“主动证伪而非寻找证据”为核心的量化研究纪律：结合 8 步否决清单、12 项杀伤测试与 10 类失败机制分类表，将历史亏损转化为 Markdown + JSONL + Python 可执行回归资产，杜绝高算力下重复犯错。 |
| [案例拆解：djctwo/forex-postmortem（7 个月外汇 ECN 模拟盘系统尸检）](kb/07-postmortems-cases/case-forex-postmortem.md) | `postmortem` | `case-study` | `empirical` | 公开 7 个月外汇 ECN 模拟盘亏损账本尸检：事前写死量化退出门禁，并用“同入场 + 事后上帝视角最优出场”反事实上限，证伪该样本下达成目标期望的可行性并果断关停。 |
| [案例拆解：clee12111/polymarket-autopsy（135 倍模拟盘幻觉与测量 Bug 尸检）](kb/07-postmortems-cases/case-polymarket-autopsy.md) | `postmortem` | `case-study` | `empirical` | 45 天预测市场量化机器人尸检：三类测量 Bug 将模拟盘收益虚增约 135 倍；在 6 套上线架构样本中模拟盘与实盘期望秩相关为负（ρ = -0.43，小样本方向警示）——“高收益第一秒必疑 Bug”。 |
| [案例尸检：2014 一篮子期权杠杆与税务监管红线（美国参议院 PSI 调查报告）](kb/07-postmortems-cases/case-basket-options-tax-leverage-2014.md) | `regulation-leverage` | `case-study` | `empirical` | 2014 年美国参议院 PSI 93 页报告一手披露 RenTech（Medallion）借一篮子期权绕开 Reg T 杠杆限制与短期资本利得税的结构、控制权实质认定及最终触发 70 亿美元 IRS 和解的监管红线。 |
| [案例尸检：2018 波动率末日 XIV 归零（做空波动率反身性踩踏与清算条款）](kb/07-postmortems-cases/case-volmageddon-xiv-2018.md) | `short-vol` | `case-study` | `empirical` | 2018 年 2 月 5 日标普仅跌 4.1%，但 VIX 飙升 115% 触发反向波动率产品 XIV 盘后机械式巨量追买 VIX 期货，引发反身性踩踏并导致 XIV 单日暴跌逾 92% 触发清算条款。 |

<a id="08-agent-workflows"></a>
## 08-agent-workflows · AI 辅助量化工作流与护栏 (Agent Workflows & Safety Guardrails)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [行情与因子数据入库前的 8 项质量审计 SOP](kb/08-agent-workflows/data-quality-audit-sop.md) | `data-ops` | `checklist` | `practitioner` | 量化研发中 80% 的虚幻高夏普源自脏数据：行情与因子入库前必须完成时间戳单调性、前视泄露、复权与展期跳空、幸存者偏差、缺失值与极值刺点等 8 项自动化门禁审计。 |
| [交易前纪律门禁与仓位检查表](kb/08-agent-workflows/pre-trade-discipline-gate.md) | `discipline` | `checklist` | `practitioner` | 实盘发单前必须逐项通过的 7 步硬门禁：论据与失效条件核验、波动率目标定仓、单笔与组合风险预算校验、事件日历避险与盘口流动性检查，防止情绪化与错单入场。 |
| [量化模型 MLOps 治理：数据版本、漂移监控、阴影运行与退役门槛](kb/08-agent-workflows/mlops-governance-for-trading.md) | `governance` | `architecture` | `practitioner` | 量化 ML 模型在实盘比传统规则策略更容易静默退化：必须建立训练数据快照锁死、特征与概念漂移日监控、阴影模式并行验证以及事前写死的强制退役门槛四层治理闭环。 |
| [面向人类与 AI Agent 的渐进式按需知识库设计范式](kb/08-agent-workflows/agent-knowledge-base-progressive-disclosure.md) | `knowledge-ops` | `architecture` | `practitioner` | 把大量文档塞进 Agent 上下文既浪费 Token 预算又拉低信噪比；工程上应采用“编译式原子卡片 + 统一 Frontmatter + 自动生成索引 + 三层渐进式按需检索”并配合离线评测基准验证召回。 |
| [实盘策略升级、参数热切换与灰度回滚变更规范](kb/08-agent-workflows/production-strategy-change-control.md) | `release-ops` | `checklist` | `practitioner` | 实盘代码与参数变更严禁直接在线上热改文件：必须经由不可变制品构建、全量参数/状态契约校验、小资金灰度观察与预设回滚门禁四步事务完成。 |
| [LLM 与检索增强（RAG）在投研中的正确定位与幻觉陷阱](kb/08-agent-workflows/rag-and-llm-in-quant-research.md) | `research-ops` | `architecture` | `empirical` | LLM 在投研中的真实风险不是『不会算』，而是预训练记忆带来的前视偏差与实体知识干扰；只有后训练截止窗口、实体/产品匿名化与冻结版本的成本后评估，才能作为可交易证据。 |
| [平台无关的量化策略 7 步研究流水线](kb/08-agent-workflows/quant-research-pipeline.md) | `research-process` | `checklist` | `practitioner` | 从松散交易想法到小资金实盘的 7 步闭环流程：假设规格化 → 文献转规则 → 诚实回测 → 滚动前推 → 独立挑刺评审 → 模拟盘带护栏验证 → 实盘复盘日志。 |
| [量化策略与回测的独立挑刺审查清单（Skeptic Review）](kb/08-agent-workflows/hostile-quant-review-checklist.md) | `review` | `checklist` | `practitioner` | 以挑剔量化基金经理视角对策略规格、回测代码与实验结果进行冷酷审计的标准化核查清单，要求明确给出 PASS / FIX / REJECT 裁定与下一步必跑测试。 |
| [实盘信号复盘与交易日志归因模板](kb/08-agent-workflows/signal-postmortem-and-journal.md) | `review` | `checklist` | `practitioner` | 每次实盘亏损或周度复盘必须把总盈亏拆解为信号方向 Alpha、执行滑点与手续费损耗、意外延迟与违规操作四部分，严禁用事后看图说话替代定量归因。 |
| [AI 交易系统的平台无关安全护栏原则](kb/08-agent-workflows/agent-trading-safety-guardrails.md) | `safety` | `checklist` | `practitioner` | 把 AI Agent 接入任何行情或交易接口之前必须先建好的 7 条硬护栏：只读先行、默认模拟盘、硬限制写进确定性代码而非提示词、子账户隔离与只追加审计日志。 |

<a id="09-indicators-factors"></a>
## 09-indicators-factors · 技术指标与量化因子库 (Indicators & Alpha Factors)

| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |
| :--- | :--- | :--- | :--- | :--- |
| [Qlib Alpha158/360 与 KunQuant 表达式因子体系](kb/09-indicators-factors/alpha158-and-expression-engines.md) | `alpha-factors` | `indicator` | `empirical` | Alpha158/360 是面向树模型与序列模型的标准开源量价特征集；配合 KunQuant 的算子融合与 SIMD/GPU 编译执行，可将千只标的因子计算加速百倍以上。 |
| [因子预处理、再标准化与中性化流水线：Qlib / AlphaLens 实现对照与顺序陷阱](kb/09-indicators-factors/factor-preprocessing-neutralization-and-composite-pipeline.md) | `alpha-factors` | `concept` | `practitioner` | 因子从原始值到权重的流水线顺序固定：无穷处理 → 去极值 → 标准化 → 再标准化 → 缺失填充 → 中性化 → 合成；填 0 仅在标准化后才是中性，IC 与 ICIR 是流水线的体检指标而不是优化目标。 |
| [公式化因子自动挖掘（GP / RL / LLM）：搜索空间、奖励设计与多重检验陷阱](kb/09-indicators-factors/formulaic-alpha-mining-gp-rl-pitfalls.md) | `alpha-factors` | `pitfall` | `practitioner` | 公式化因子挖掘器只会最大化你写下的奖励函数：alphagen 源码显示搜索空间无截面 rank 与行业中性化、奖励只有训练窗 IC 且零换手惩罚、eval_cnt 不设门禁，万级公式树必须计入 DSR / PBO。 |
| [WorldQuant Alpha101 公式化因子体系、算子排雷与衰减规律](kb/09-indicators-factors/worldquant-101-alphas.md) | `alpha-factors` | `indicator` | `peer-reviewed` | WorldQuant Alpha101 公式因子体系：Kakushadze 公开的 101 个短周期量价截面排序与时序算子 Alpha，含开源算子排雷表与跨市场高换手衰减边界。 |
| [平均 K 线 Heikin-Ashi、砖形图 Renko 与回测成交价幻觉](kb/09-indicators-factors/heikin-ashi-and-renko-bars.md) | `bars` | `indicator` | `empirical` | Heikin-Ashi 与 Renko 通过平滑或等幅离散重采样过滤噪声，但在合成 Bar 上直接按合成开盘/收盘价撮合回测会产生严重脱离真实盘口的虚假高夏普幻觉。 |
| [John Ehlers 数字信号处理滤波：SuperSmoother、Roofing Filter 与 MAMA/FAMA](kb/09-indicators-factors/ehlers-dsp-filters-and-cycles.md) | `dsp-filters` | `indicator` | `practitioner` | 将数字信号处理（巴特沃斯低通、高通去趋势与希尔伯特相位自适应）引入金融序列降噪；核心优势是极低群延迟与抗混叠，核心失效点在于金融周期非平稳漂移。 |
| [抛物线转向 SAR、吊灯止损与动态追踪出场](kb/09-indicators-factors/parabolic-sar-and-chandelier-exit.md) | `exits` | `indicator` | `practitioner` | 对比加速抛物线追踪止损（Parabolic SAR）与基于最高/最低价锚定的吊灯止损（Chandelier Exit）；两者均用于趋势持仓的动态离场，但 SAR 的时间加速因子在慢牛中易过早洗出。 |
| [市场广度指标：腾落线 AD、新高新低比与派发日](kb/09-indicators-factors/market-breadth-and-distribution-days.md) | `market-breadth` | `indicator` | `empirical` | 市场广度通过全市场上涨家数、新高新低比与机构放量派发日计数，捕捉指数被少数权重股掩盖的内部恶化，用于大盘仓位风险开关而非单只标的择时。 |
| [进阶盘口微结构指标：多档 OFI（MLOFI）、Hawkes 自激过程与 Queue-Reactive 模型](kb/09-indicators-factors/multilevel-ofi-hawkes-and-queue-reactive.md) | `microstructure` | `indicator` | `peer-reviewed` | 超越单档买一/卖一的进阶盘口微结构工具箱：多档 OFI（MLOFI）抗假单并捕捉深层撤墙，Stoikov 马尔可夫微价格提供无偏标签，Hawkes 分支比预警自激闪崩，Queue-Reactive 修正排队成交失真。 |
| [核回归（Nadaraya-Watson）与在线 k-NN（Lorentzian）指标的原理与重绘/过拟合陷阱](kb/09-indicators-factors/kernel-regression-and-knn-indicators.md) | `nonparametric-ml` | `indicator` | `empirical` | 拆解图表社区最热门的两类统计/ML 指标：居中核回归本质是未来函数重绘（改为因果即退化为加权均线）；洛伦兹距离 k-NN 对历史窗口与超参高度敏感，极易样本内过拟合。 |
| [主动买卖差 Delta、累积成交量差 CVD 与背离陷阱](kb/09-indicators-factors/cvd-and-order-flow-delta.md) | `order-flow` | `indicator` | `empirical` | Delta 与 CVD 追踪主动市价买单与卖单的净失衡；用于识别被动限价吸收（Absorption）与真假突破，但永续合约单市场 CVD 极易被跨市场对冲与合成口径误导。 |
| [成交量分布 Volume Profile（POC/VA）与 Footprint 足迹图微结构](kb/09-indicators-factors/volume-profile-and-footprint-microstructure.md) | `order-flow` | `indicator` | `practitioner` | 按价格分桶刻画筹码密集区（POC/VAH/VAL/LVN），并用逐笔 Footprint 捕捉价位级主动买卖失衡与被动吸收；核心警告在于图表脚本用次级 K 线近似的假订单流与原生逐笔存在显著失真。 |
| [MACD、PPO 与动量震荡指标 Awesome Oscillator](kb/09-indicators-factors/macd-and-awesome-oscillator.md) | `oscillators` | `indicator` | `practitioner` | MACD 本质是双均线差值的二阶导数（动量加速度），PPO 通过百分比化解决跨资产/跨年代不可比问题；单靠金叉死叉在震荡市磨损严重。 |
| [经典 RSI、2 周期 Connors RSI 与日内位置指标 IBS](kb/09-indicators-factors/rsi-connors-and-ibs.md) | `oscillators` | `indicator` | `empirical` | 对比 14 周期经典 RSI、超短周期 RSI(2)/Connors RSI 与无参数 IBS；短周期震荡指标在均值回归中显著优于长周期 RSI(14)，但必须配合大趋势过滤以防接飞刀。 |
| [指标计算的 6 大工程坑：预热期、重绘、共线性与对齐](kb/09-indicators-factors/technical-indicator-computation-pitfalls.md) | `pitfalls` | `pitfall` | `empirical` | 系统梳理技术指标与量化因子从回测到实盘最常见的 6 类工程事故：TA-Lib 预热期漂移、事后重绘、多指标高度共线性、时间戳未对齐、浮点精度抵消与不可交易合成价。 |
| [CFTC COT 持仓报告、多空拥挤度与逆向极值指标](kb/09-indicators-factors/cot-and-sentiment-positioning.md) | `positioning` | `indicator` | `empirical` | 利用 CFTC COT 商业套保盘与投机盘持仓分化（以及加密市场 OI/资金费率/多空比），识别极端一致预期下的拥挤平仓风险，但需严格处理周频发布延迟。 |
| [江恩摆动图（Gann Swing Chart）、HiLo Activator 与波段突破陷阱](kb/09-indicators-factors/gann-swing-chart-and-pivot-breakout.md) | `price-action` | `indicator` | `practitioner` | 剥离江恩角度线与玄学叙事后，江恩 N 日摆动图本质是事件驱动的价格结构状态机；与固定日历窗口的唐奇安通道不同，其波段拐点不随时间自动衰减，但工程回测极易踩中孕线/包线时序歧义、拐点确认滞后重绘与强牛资产 Beta 伪装 Alpha 陷阱。 |
| [日本蜡烛图形态：跨市场同行评审实证、TA-Lib 源码陷阱与连续 OHLC 重构](kb/09-indicators-factors/japanese-candlestick-patterns-empirical-and-engineering.md) | `price-action` | `indicator` | `peer-reviewed` | 发达市场扣费与数据窥探校正后蜡烛图形态普遍无稳健超额收益，CL 均价退出需在实盘约束下核验；TA-Lib 核心形态无趋势校验且易受切分契约影响，宜改用连续无量纲 OHLC 特征。 |
| [ICT/SMC 量化形式化：FVG 缺口、BOS/CHoCH 与订单块](kb/09-indicators-factors/smart-money-concepts-fvg-ob.md) | `price-action` | `indicator` | `heuristic` | 将主观 ICT/SMC 概念（FVG 失衡缺口、BOS/CHoCH 结构破坏、订单块、流动性扫荡、AMD 假突破）转化为可回测规则；核心警告是多数开源波段识别依赖未来 K 线窗口导致重绘，且“扫荡必反转”缺少同业评审支持并遭止损级联证据部分反驳。 |
| [Barra/Toraniko 多因子风险模型：风格因子与中性化](kb/09-indicators-factors/barra-style-factors.md) | `risk-factors` | `indicator` | `peer-reviewed` | 以市场、行业哑变量与风格因子（市值、价值、动量、波动率等）分解截面收益，用于剥离 Alpha 中的隐性风格暴露并构建因子协方差矩阵。 |
| [EMA/HMA/KAMA/VWMA/SuperTrend 等自适应均线](kb/09-indicators-factors/adaptive-moving-averages.md) | `trend` | `indicator` | `empirical` | 均线设计本质是在滞后性（Lag）与平滑度（Smoothness）之间做帕累托权衡；KAMA 用效率比动态调速，HMA 用加权差值消滞，SuperTrend 用棘轮机制锁定趋势线。 |
| [ADX/DMI、考夫曼效率比 ER 与趋势强度度量](kb/09-indicators-factors/adx-dmi-and-trend-efficiency.md) | `trend` | `indicator` | `practitioner` | ADX 与效率比 ER 剥离方向本身、专门度量趋势“纯度”与信噪比；核心价值在于作为行情状态门控（Regime Filter）切换趋势与震荡子策略，而非直接开仓。 |
| [一目均衡表与唐奇安通道突破机制](kb/09-indicators-factors/ichimoku-and-donchian-channels.md) | `trend` | `indicator` | `empirical` | 唐奇安通道通过滚动最高/最低价实现极简无参数平滑的趋势突破，一目均衡表则将其扩展为多周期中点均线与前移云带；两者均需警惕未来偏移线（Chikou Span）的工程误用。 |
| [ATR 与五种 OHLC 波动率估计量](kb/09-indicators-factors/atr-and-volatility-estimators.md) | `volatility` | `indicator` | `peer-reviewed` | 对比 Wilder ATR 与五种 OHLC 波动率估计量的统计效率、跳空敏感度及漂移无偏性，指导仓位波动率目标、止损距离与期权定价中的波动率度量选型。 |
| [布林带带宽、肯特纳通道与波动率挤压 Squeeze](kb/09-indicators-factors/bollinger-and-keltner-squeeze.md) | `volatility` | `indicator` | `practitioner` | 利用标准差布林带与 ATR 肯特纳通道对极端振幅的不同敏感度，识别波动率极度压缩（Squeeze）后的能量释放窗口，但无法单独预测突破方向。 |
| [量价确认与缩量减仓：信息精度、流动性反转与无前视计算](kb/09-indicators-factors/volume-confirmation-and-low-volume-desizing.md) | `volume` | `indicator` | `peer-reviewed` | 成交量携带价格本身无法揭示的信号精度，但放量兼具“信息延续”与“流动性冲击反转”双刃剑属性；在趋势突破中，仅对异常缩量做无前视减仓比盲目放量加仓更稳健。 |
| [VWAP、Anchored VWAP 与机构成交基准偏离](kb/09-indicators-factors/vwap-and-anchored-vwap.md) | `volume-price` | `indicator` | `practitioner` | VWAP 并非玄学均线，而是由机构按预期成交量拆单与基准考核（买方倾向低于 VWAP 成交、卖方倾向高于 VWAP 成交）共同塑造的真实筹码成本坐标；结合 ±1σ/±2σ 带宽与 Volume Profile 接受度，可区分均衡回归日与单边失衡日，并警惕大单自冲击循环。 |
