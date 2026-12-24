# Quant Style Maps · 量化流派与实战路线图

> **双视图架构说明**：本知识库底层物理目录（`kb/01`–`kb/09`）严格按**研发与交易职能流水线**正交划分（避免跨流派重复与归属打架，方便 AI Agent 按阶段精准召回）；本文件作为**逻辑流派视图（Style / Playbook View）**，在不移动底层文件的前提下，将全库原子卡片按 **9 大量化流派与实战路线** 串联为可按顺序精读和排查的端到端地图。

## 快速选型矩阵（按流派定位你的主战场）

| # | 流派 / 路线 | 核心收益来源 | 关键瓶颈与主要死因 | 适合起步体量 | 直达地图 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **全栈量化系统工程（一人量化底座）** | 通用基础设施（不单独造 Alpha，决定风控与执行下限） | 回测失真、OMS 漏单/重单、脑裂双写、静默 Bug | 全阶段必读 | [进入路线 1](#track-1-systems-engineering) |
| **2** | **横截面多因子与股票市场中性（Alpha Factory / EMN）** | 宽截面弱信号 × 独立下注宽度（$\sqrt{\text{BR}}$） | 多重检验过拟合、因子拥挤踩踏、借券费与微盘流动性 | 中高资金 / 股票池 | [进入路线 2](#track-2-alpha-factors-emn) |
| **3** | **技术指标工具箱、择时波段与伪信号排雷** | 降噪过滤、波动率状态门控、突破/短周期回归 | 重绘与未来函数、共线性堆砌、合成 K 线成交幻觉 | 小中资金 / 个人入门 | [进入路线 3](#track-3-indicators-technicals) |
| **4** | **统计套利、均值回归与事件驱动** | 经济同源价差收敛、有限注意力漂移、制度性强制流 | 协整结构断裂、慢速资本流动性挤压、并购负偏态 | 小中到大资金 | [进入路线 4](#track-4-statarb-event-driven) |
| **5** | **期货 CTA、趋势跟踪与系统化宏观** | 跨资产多速度趋势凸性、套息（Carry）、危机 Alpha | 无趋势震荡期多年回撤、通胀期股债同跌、展期磨损 | 中大资金 / 期货多品种 | [进入路线 5](#track-5-cta-macro) |
| **6** | **做市、高频微结构与最优执行** | 买卖价差捕获、队列优先权、毒流防御、降费省滑点 | 逆向选择（负 Markout）、单边库存穿仓、延迟悬崖 | 小资金零费窗口 / 机构 | [进入路线 6](#track-6-market-making-execution) |
| **7** | **期权与波动率交易** | 波动率风险溢价（VRP）、曲面斜率、离散度、Gamma 流 | 左尾跳跃反身性踩踏、杠杆爆仓、17:30 行权断腿 | 中资金 / 衍生品专精 | [进入路线 7](#track-7-options-volatility) |
| **8** | **加密量化、链上套利与预测市场** | 资金费率/基差、7×24 趋势、原生事件、跨所/组合套利 | 交易所对手方暴雷、ADL/脱锚级联、预言机与链上安全 | 小资金甜蜜区 | [进入路线 8](#track-8-crypto-defi-prediction) |
| **9** | **固定收益、利率曲线与信用相对价值** | 曲线蝶式收敛、现券-期货基差、信用 DTS、MBS 负凸性 | 高杠杆回购展期挤压、非平行 KRD 残差、OTC 流动性枯竭 | 机构 / 专业固收 | [进入路线 9](#track-9-fixed-income-rates) |

> **使用建议**：先走完 **路线 1** 的核心门禁，再选定 **1–2 条主战场流派**按“① 底座 → ② 信号/策略 → ③ 专属验证与执行坑 → ④ 组合风控 → ⑤ 必读尸检”顺序精读；每读完一类策略，先看其「失效方式与反面证据」，再动手写代码。

---

<a id="track-1-systems-engineering"></a>
## 路线 1：全栈量化系统工程与一人对冲基金（Solo Quant & Trading Systems）

**解决的核心问题**：从零构建一套不重造轮子的量化交易系统，构建后如何科学验证、如何做故障与统计测试，以及实盘上线后如何防脑裂、防漏单与防静默退化。

### 1.1 定位、研究流程与装配边界
- [一人对冲基金（Solo Hedge Fund）：商业经济学、能力边界与多策略对冲架构](kb/06-research-systems/one-person-hedge-fund-economics-and-architecture.md) · [夹缝市场理论：机构容量约束、资金规模递减效应与一人量化的 10k–500k 美元结构性甜蜜区](kb/06-research-systems/capacity-constrained-niche-markets-and-small-capital-edge.md) · [中低频策略容量上限估算：平方根冲击律、净夏普衰减曲线与最薄腿瓶颈](kb/06-research-systems/strategy-capacity-ceiling-and-sqrt-impact-decay.md)
- [零到一交易系统装配蓝图：Reuse / Buy / Own 三分红线、四赛道最小栈与渐进交付门禁](kb/06-research-systems/zero-to-one-trading-system-blueprint.md) · [轻量级回测-实盘同构架构、多周期 K 线闭合竞态与券商 API 实盘陷阱](kb/06-research-systems/backtest-live-isomorphism-and-clock-alignment.md)
- [GitHub 量化交易高含金量开源生态全景与选型指南](kb/06-research-systems/open-source-quant-projects-landscape.md) · [国内外量化研究与策略平台情报图谱：学术转化、社区因子库、实盘平台与信息源排雷](kb/06-research-systems/global-and-china-quant-research-portals-landscape.md) · [公开量化信息源、交流社区与 2025–2026 热门流派地图](kb/06-research-systems/public-quant-communities-and-trend-map.md) · [LEAN 引擎架构评析：五阶段 Algorithm Framework、撮合模型分层与自托管摩擦](kb/06-research-systems/lean-engine-architecture.md)
- [平台无关的量化策略 7 步研究流水线](kb/08-agent-workflows/quant-research-pipeline.md) · [面向人类与 AI Agent 的渐进式按需知识库设计范式](kb/08-agent-workflows/agent-knowledge-base-progressive-disclosure.md)
- [AI Agent 加密量化技术栈与确定性边界](kb/06-research-systems/ai-agent-quant-boundaries.md) · [Multi-Agent LLM 交易框架：TradingAgents 与 FinRobot 的架构边界与回测口径](kb/06-research-systems/multi-agent-llm-trading-frameworks-tradingagents-finrobot.md) · [Self-Driving Portfolio：受投资政策声明（IPS）约束的机构资产配置多代理流水线](kb/06-research-systems/self-driving-portfolio-agentic-asset-management.md) · [LLM 知情交易者与 Kyle 响应规则：算得出价格冲击，不等于懂对手盘如何读单](kb/06-research-systems/llm-informed-trader-kyle-response-rule.md)
- [顶级量化机构架构对比：多经理 Pod Shop、Center Book、单一大模型池与结构化做市](kb/06-research-systems/multi-manager-pod-shop-vs-single-book-architecture.md)

### 1.2 数据底座、存储与 PIT 时点契约
- [量化数据源、交易所 API 与数据卫生核查清单](kb/06-research-systems/data-sources-and-brokers.md) · [行情数据过滤链 L0–L3 与 SIP/直连经济学：Non-Display 费率、DBN 字节布局与加密数据的历史缺口](kb/06-research-systems/hft-market-data-hierarchy-sip-direct-feeds-and-source-economics.md)
- [行情与因子数据入库前的 8 项质量审计 SOP](kb/08-agent-workflows/data-quality-audit-sop.md)
- [证券主数据与历史身份映射：PERMNO、FIGI、代码复用与双时态重放](kb/06-research-systems/security-master-and-historical-identifiers.md)
- [实时行情接入、L2 订单簿重建、交易日历与特征同源工程](kb/06-research-systems/market-data-ingestion-lob-sync-and-trading-calendars.md) · [7×24 行情采集与录制架构：Raw-First 帧、A/B 仲裁、重叠重连与开源采集器源码审计](kb/06-research-systems/hft-market-data-capture-recorder-and-open-source-collectors.md) · [采集侧容量、内核丢包四层模型、NVMe 耐久与 PTP 时钟同步：从峰值带宽到微秒时间基准](kb/06-research-systems/hft-capture-capacity-network-hardware-and-clock-sync.md)
- [双时态 Feature Store 与定时调度 DAG：PIT As-Of Join 契约、回填不可变性与 DST 防线](kb/06-research-systems/pit-feature-store-asof-join-and-scheduling-dag.md) · [多周期重采样因果契约、全球交易日历与时区/DST 工程防线](kb/06-research-systems/mtf-resampling-causality-trading-calendars-and-dst.md)
- [量化时序存储选型：Parquet/DuckDB、ClickHouse、ArcticDB 与 QuestDB 分体量对比](kb/06-research-systems/timeseries-storage-parquet-duckdb-clickhouse.md) · [分层行情存储 TCO 与下游利用流水线：从 kdb+tick 蓝图到 Hot/Warm/Cold/Frozen 四层开源栈](kb/06-research-systems/tiered-market-data-storage-tco-and-utilization-pipeline.md)

### 1.3 回测验证、统计测谎与亏损归因
- [12 个回测陷阱](kb/03-backtesting-validation/twelve-backtest-pitfalls.md) · [LLM 回测的时间污染：参数记忆、匿名化失真与双时态知识图谱 PIT 评估](kb/03-backtesting-validation/llm-backtest-temporal-contamination-and-pit-evaluation.md)
- [回测引擎真实度 6 大通用失真陷阱与网格 / DCA 专属幻觉修复准则](kb/03-backtesting-validation/backtest-engine-realism-pitfalls.md)
- [向量化回测 vs 事件驱动回测与双引擎对账](kb/03-backtesting-validation/event-driven-vs-vectorized.md) · [VectorBT 模拟内核假设与 Commons Clause 边界：同 bar 收盘撮合、现金复用与拒单码](kb/03-backtesting-validation/vectorbt-simulation-assumptions.md)
- [6 层反过拟合与跨标的零重调审计框架](kb/03-backtesting-validation/overfitting-six-layer-audit.md) · [加密回测捷径消融与 5 项破坏性自检：0.22 到 1.59 夏普的四种日常捷径](kb/03-backtesting-validation/crypto-backtest-shortcut-ablations-and-smell-tests.md) · [单笔极值主导收益的统计审计：区分真实右尾结构与单笔运气过拟合](kb/03-backtesting-validation/outlier-dominated-returns-and-right-tail-verification.md) · [低频估值的 NAV 平滑、去平滑与夏普虚高](kb/03-backtesting-validation/nav-smoothing-unsmoothing-and-sharpe-inflation.md) · [LLM Alpha 挖掘过程审计与单次 Holdout 纪律：QBX 与 Hard to Fool 协议](kb/03-backtesting-validation/llm-alpha-mining-process-audit-and-single-holdout.md) · [PEG-Bench 审计：预测排名、扣费后行动映射与代理分数边界](kb/03-backtesting-validation/peg-bench-forecast-to-action-ranking-audit.md) · [相关陪审团与打分撕裂：Unanimously Bullish 的 LLM 交易信号审计](kb/03-backtesting-validation/llm-ensemble-correlated-bias-and-scoring-mismatch.md)
- [改策略前的交易亏损病因体检框架（Trade Autopsy）](kb/03-backtesting-validation/trade-loss-forensics.md)
- [滚动前推 WFO 与组合清除交叉验证 CPCV](kb/03-backtesting-validation/walk-forward-and-cpcv.md) · [True Backtesting 与组合估计：对称、只写、输入收缩、池化与成本](kb/03-backtesting-validation/true-backtesting-and-portfolio-estimation.md)
- [蒙特卡洛路径重排、块自助法与 White 现实检验](kb/03-backtesting-validation/monte-carlo-and-permutation-tests.md)
- [合成金融数据、噪声照妖镜与极端压力情景](kb/03-backtesting-validation/synthetic-data-and-stress-scenarios.md) · [自回归扩散生成订单簿事件：事件分类头、流匹配与原子平滑](kb/06-research-systems/autoregressive-diffusion-orderbook-event-generation.md)
- [回测核心评估指标体系与解读陷阱](kb/03-backtesting-validation/backtest-metrics.md) · [超越夏普：Sortino、Calmar、Omega、Ulcer Index 与盈亏期望拆解](kb/03-backtesting-validation/risk-adjusted-metrics-deep-dive.md) · [回测路径的函数型数据分析：FoSR / Scalar-on-Function 回归、参考相对曲线与开源实现对照](kb/03-backtesting-validation/functional-data-analysis-backtest-paths.md)
- [回测上线前检查清单](kb/03-backtesting-validation/preflight-checklist.md) · [量化策略与回测的独立挑刺审查清单（Skeptic Review）](kb/08-agent-workflows/hostile-quant-review-checklist.md) · [策略搜索目标函数套利、投研第二大脑与标的池变更账本](kb/08-agent-workflows/strategy-search-objective-gaming-and-audit-trail.md)

### 1.4 实盘核心控制面、对账与系统级测试
- [实盘 OMS 异步对账竞态与状态漂移：LEAN 期权误指派、NautilusTrader 卡死 ACCEPTED、Hummingbot 端口脑裂](kb/06-research-systems/live-oms-reconciliation-races-and-stale-state.md)
- [实盘 OMS 对账与恢复：未知回执分类、启动与周期对账、保护单绑定与硬重启损失矩阵](kb/06-research-systems/live-oms-reconciliation-and-recovery.md) · [AlephTX 架构审计：Go+Rust 共享内存 Seqlock、Typestate OMS 与封存评估网关](kb/06-research-systems/aleph-tx-architecture.md) · [Polymarket 实盘对账：6 位小数 Overfill、结算状态机与 Protocol V2 权限边界](kb/06-research-systems/prediction-market-live-reconciliation-overfills-and-settlement.md)
- [内联前置风控网关：15c3-5 监管蓝本、五道确定性硬校验与四级 Kill Switch](kb/06-research-systems/pre-trade-risk-gateway-15c3-5-and-kill-switches.md)
- [执行引擎（EMS）母子单状态机、原生与合成冰山单及崩溃断点续传](kb/04-execution-microstructure/ems-parent-child-fsm-iceberg-and-crash-resumption.md)
- [多交易所统一抽象层的语义泄露与能力矩阵架构](kb/06-research-systems/multi-venue-adapter-semantic-leaks-and-capability-matrix.md)
- [交易所限频治理：闭环校准限流器、P0 撤单保留预算与四级优雅降级](kb/06-research-systems/exchange-rate-limit-governance-token-buckets-and-priority-queuing.md)
- [确定性事件回放与影子镜像：五类非确定性根因、四支柱状态机与意图差分](kb/06-research-systems/deterministic-event-replay-and-shadow-mirroring.md) · [量化代码自动化验证矩阵：前缀截断防前视单测、性质/差分测试与纸盘-实盘统计等价验收](kb/03-backtesting-validation/automated-leakage-property-and-paper-live-testing.md)
- [Mock 交易所混沌测试与不变量断言：十二类故障注入矩阵、DST 架构与安全/活性对偶](kb/06-research-systems/mock-venue-chaos-testing-and-invariant-assertions.md)
- [定点算术与确定性舍入：float64 失效、加宽溢出证明与 RoundingVariance 记账](kb/06-research-systems/fixed-point-arithmetic-and-deterministic-rounding.md)
- [事件溯源复式记账交易账本：科目表、逐币种守恒、双时态与 TigerBeetle/PostgreSQL 落地](kb/06-research-systems/event-sourced-double-entry-trading-ledger.md)
- [多策略虚拟子账户、内部净额化与归因：双账本不变量、反逆向选择转移定价与目标-增量聚合](kb/06-research-systems/multi-strategy-virtual-subaccounts-attribution-and-internal-netting.md)
- [实时 PnL 状态机：成本基础法、Zero-Crossing 双腿分解与多币种 FX 归因](kb/05-risk-portfolio/real-time-pnl-cost-basis-and-multi-currency-fx-attribution.md) · [现金流口径下的净值会计：TWR、MWR 与份额化 NAV](kb/05-risk-portfolio/cash-flow-and-nav-accounting-twr-mwr.md)

### 1.5 上线孵化、运维监控、变更与安全
- [策略四阶段孵化、序贯衰减检验（SPRT/CUSUM）与人工干预双账本](kb/06-research-systems/strategy-incubation-sequential-decay-and-override-accounting.md)
- [实盘与回测偏差的系统排查手册](kb/03-backtesting-validation/live-backtest-discrepancy-debugging.md)
- [实盘可观测性、防疲劳告警与交易所死人开关（Dead-Man's Switch）工程](kb/06-research-systems/trading-observability-alerting-and-dead-mans-switch.md)
- [整机级故障、灾备演练（RTO/RPO）与单一执行实例防脑裂](kb/06-research-systems/host-failover-dr-and-single-writer-guard.md)
- [盘后 T+1 清算、独立 Drop Copy 与四方自动对账分诊](kb/06-research-systems/post-trade-clearing-drop-copy-and-four-way-reconciliation.md)
- [实盘策略升级、参数热切换与灰度回滚变更规范](kb/08-agent-workflows/production-strategy-change-control.md)
- [量化模型 MLOps 治理：数据版本、漂移监控、阴影运行与退役门槛](kb/08-agent-workflows/mlops-governance-for-trading.md)
- [交易基础设施安全（OpSec）：API 权限边界、机密隔离与供应链防盗](kb/06-research-systems/trading-infrastructure-opsec-secrets-and-supply-chain.md)
- [AI 交易系统的平台无关安全护栏原则](kb/08-agent-workflows/agent-trading-safety-guardrails.md)

### 1.6 必读工程与测试尸检
- [案例尸检：Knight Capital 2012（废弃开关复用与漏部署致 45 分钟亏 4.4 亿美元）](kb/07-postmortems-cases/case-knight-capital-2012.md)
- [案例尸检：网络维护暴露的六重缺陷——超时不取消、非原子资源与惊群重连](kb/07-postmortems-cases/case-network-partition-six-bugs-and-thundering-herd.md)
- [案例拆解：clee12111/polymarket-autopsy（135 倍模拟盘幻觉与测量 Bug 尸检）](kb/07-postmortems-cases/case-polymarket-autopsy.md)
- [假设证伪日志与量化失败案例库：从 10 类失败机制到可执行回归测试](kb/07-postmortems-cases/case-falsification-log.md)

---

<a id="track-2-alpha-factors-emn"></a>
## 路线 2：横截面多因子与股票市场中性（Alpha Factory & EMN）

**解决的核心问题**：如何系统化构造、挖掘、预处理、中性化与动态合成 Alpha 因子，在严格控制风格暴露、换手成本与借券约束的前提下，构建高信息比率的截面多空或指增组合。

### 2.1 理论与机器学习防泄露底座
- [主动管理基本定律与有效下注宽度：IC、TC、相关性折损与高频大数定律边界](kb/05-risk-portfolio/fundamental-law-of-active-management-and-breadth.md) · [事后业绩与因子归因：Brinson 三分解、TC 平方方差折减与 Barra 自定义因子](kb/05-risk-portfolio/ex-post-performance-and-factor-attribution-brinson-barra.md)
- [交易者的概率论](kb/01-foundations/probability.md) · [交易者的统计学](kb/01-foundations/statistics.md) · [交易者的时间序列](kb/01-foundations/time-series.md) · [交易者的机器学习（不自欺版）](kb/01-foundations/machine-learning.md)
- [因果因子投资与去偏机器学习：DAG、DML 与不变预测](kb/01-foundations/causal-factor-investing-and-debiased-ml.md)
- [金融特征重要性与替代效应：MDI / MDA / SFI 与聚类特征重要性](kb/01-foundations/feature-importance-mdi-mda-sfi.md)
- [重叠标签并发度、样本唯一性与序列自助抽样](kb/01-foundations/sample-weights-and-uniqueness.md) · [重叠标签 IC 序列自相关与 HAC 检验：VIF、Bartlett 偏差与 Hansen-Hodrick](kb/01-foundations/overlapping-horizon-ic-hac-and-hansen-hodrick.md) · [横截面因子检验：分层组合排序、Fama-MacBeth 两步回归与 Shanken 修正](kb/01-foundations/cross-sectional-factor-testing-quantile-sort-and-fama-macbeth.md) · [面板标准误：Petersen 误差结构、双向聚类与 Driscoll-Kraay 时空 HAC](kb/01-foundations/panel-standard-errors-clustering-and-driscoll-kraay.md) · [三栏位标签 Triple-Barrier 与元标签 Meta-Labeling 框架](kb/01-foundations/triple-barrier-and-meta-labeling.md)
- [在线学习、概念漂移检测与专家聚合：遗忘因子 RLS、FTRL、Hedge 与金融假阳性](kb/01-foundations/online-learning-concept-drift-and-expert-aggregation.md)

### 2.2 因子流水线、自动挖掘与 Alpha 工厂治理
- [因子预处理、再标准化与中性化流水线：Qlib / AlphaLens 实现对照与顺序陷阱](kb/09-indicators-factors/factor-preprocessing-neutralization-and-composite-pipeline.md)
- [Barra/Toraniko 多因子风险模型：风格因子与中性化](kb/09-indicators-factors/barra-style-factors.md)
- [WorldQuant Alpha101 公式化因子体系、算子排雷与衰减规律](kb/09-indicators-factors/worldquant-101-alphas.md) · [GTJA Alpha191 短周期因子基准、算子口径陷阱与跨库复现边界](kb/09-indicators-factors/gtja-alpha191-benchmark-and-operator-pitfalls.md)
- [Qlib Alpha158/360 与 KunQuant 表达式因子体系](kb/09-indicators-factors/alpha158-and-expression-engines.md)
- [超越日频 OHLCV 的高维金融特征提取：高频降频聚合、路径签名、因果小波与跨资产图溢出](kb/09-indicators-factors/high-dimensional-financial-feature-extraction.md)
- [公式化因子自动挖掘（GP / RL / LLM）：搜索空间、奖励设计与多重检验陷阱](kb/09-indicators-factors/formulaic-alpha-mining-gp-rl-pitfalls.md) · [协同式 RL、动态组合与人机交互 Alpha 挖掘谱系：AlphaGen、AlphaQCM、AlphaForge 与 Alpha-GPT](kb/09-indicators-factors/synergistic-rl-alpha-mining-alphagen-alphaqcm-alphagpt.md)
- [强类型遗传规划与多目标演化因子挖掘：量纲约束、抗树膨胀、NSGA-II 与 GP-LLM 混合架构](kb/09-indicators-factors/typed-gp-and-multiobjective-alpha-mining.md) · [LLM 演化因子挖掘的 AST 去重与序贯在线 FDR：AlphaAgent、R&D-Agent-Quant 与 LORD / SAFFRON](kb/09-indicators-factors/llm-evolutionary-alpha-mining-ast-dedup-and-online-fdr.md) · [LLM Agent 自主 Alpha 挖掘：CoCo-Alpha 的 POMDP/OPSD 与 QuantaAlpha v4 的演化修订](kb/09-indicators-factors/llm-agent-alpha-mining-coco-alpha-and-quantalpha.md)
- [截面排序损失、非交换共形预测与因子拥挤对称正交：预测到组合的三层现代校准](kb/09-indicators-factors/ranking-losses-conformal-prediction-and-factor-crowding.md) · [Alpha 因子合成全链路：加权去冗余、多期限衰减耦合、GBDT 截面合成与实盘归因漏损](kb/09-indicators-factors/alpha-combination-multi-horizon-and-gbdt-factor-synthesis.md)
- [Alpha 工厂因子池治理：全生命周期状态机、拥挤衰减检测与动态合成的过拟合边界](kb/06-research-systems/alpha-factory-factor-lifecycle-and-dynamic-weighting.md)
- [公式化 Alpha 工厂机构架构与开源因子基准全景：WorldQuant、多经理因子中台与全球复现代码库](kb/06-research-systems/alpha-factory-institutions-and-open-source-benchmarks.md)

### 2.3 经典股票因子与建模范式对比
- [股票市场中性（EMN）：因子中性化与特质波动率定仓](kb/02-strategies/equities/market-neutral-factor-neutralization-and-idiosyncratic-sizing.md)
- [横截面机器学习的资产定价：零基准样本外 R²、IPCA 与无套利 SDF](kb/02-strategies/equities/ml-empirical-asset-pricing-and-cross-sectional-models.md) · [Kolmogorov–Arnold 资产定价模型（KAPM）：因子动物园的两层非线性压缩与三因子结构](kb/02-strategies/equities/kapm-kolmogorov-arnold-factor-zoo.md)
- [为什么 Transformer 在股票/低信噪比金融预测中常不敌树模型](kb/06-research-systems/transformer-vs-tabular-in-quant.md) · [时间序列基础模型（TSFM）在量化中的实证边界：Chronos、TimesFM 源码机制与收益/波动率分化](kb/06-research-systems/time-series-foundation-models-chronos-timesfm-in-quant.md)
- [横截面动量](kb/02-strategies/equities/cross-sectional-momentum.md) · [残差动量](kb/02-strategies/equities/residual-momentum.md) · [52 周新高动量](kb/02-strategies/equities/52-week-high.md) · [行业 / 板块动量](kb/02-strategies/equities/industry-momentum.md) · [因子动量与因子择时标尺](kb/02-strategies/equities/factor-momentum-and-timing-rulers.md) · [月内动量周期与 6 日窗口复核](kb/02-strategies/equities/intramonth-momentum-cycle.md)
- [价值（账面市值比）](kb/02-strategies/equities/value-book-to-market.md) · [质量 / 毛利率](kb/02-strategies/equities/quality-profitability.md) · [Piotroski F 分数](kb/02-strategies/equities/piotroski-f-score.md) · [应计异象](kb/02-strategies/equities/accrual-anomaly.md) · [资产增长效应](kb/02-strategies/equities/asset-growth.md) · [净股票发行与预注册留出期复现](kb/02-strategies/equities/net-share-issuance-and-preregistered-holdout.md) · [股息率、总派息率与股东回报率：口径、回购替代与 A 股税后检验](kb/02-strategies/equities/dividend-payout-and-shareholder-yield.md) · [流动性风险因子（Pástor–Stambaugh）](kb/02-strategies/equities/liquidity-risk-pastor-stambaugh.md)
- [押注低贝塔（BAB）](kb/02-strategies/equities/betting-against-beta.md) · [低波动异象](kb/02-strategies/equities/low-volatility.md) · [规模（小盘股溢价）](kb/02-strategies/equities/size-small-caps.md) · [短期反转](kb/02-strategies/equities/short-term-reversal.md) · [特质波动率异象的市值分层与借券成本](kb/02-strategies/equities/ivol-size-decomposition-and-borrow-costs.md) · [财报输入波动率（Fundamental Volatility）](kb/02-strategies/equities/fundamental-volatility.md)
- [Qlib 方法论深度评析与加密市场迁移指南](kb/06-research-systems/qlib-methodology-and-crypto-migration.md) · [ML4T 机器学习交易全链路架构：从数据宇宙、特征工程、因果推断到实盘治理](kb/06-research-systems/ml4t-end-to-end-pipeline.md) · [RD-Agent 与量化研究自动化层的定位边界](kb/06-research-systems/rd-agent-and-research-automation.md)

### 2.4 组合优化、实盘摩擦与市场专有约束
- [美股异象容量基准与部分调仓：35 个异象的中位容量 \$1.53B 与 13×–107× 扩容](kb/06-research-systems/equity-anomaly-capacity-and-partial-adjustment.md) · [异象拥挤与市场质量侵蚀：153 个异象暴露每 +1 SD 价差走阔 13%–14%、逆向选择 +13%](kb/04-execution-microstructure/anomaly-crowding-and-market-quality-erosion.md)
- [多期组合优化与交易成本：SPO / MPC、aim portfolio 与交易净额化](kb/05-risk-portfolio/multi-period-portfolio-optimization-and-transaction-costs.md)
- [随机矩阵理论（RMT）与高维协方差去噪：Marchenko-Pastur 谱与旋转不变估计量 RIE](kb/05-risk-portfolio/rmt-marchenko-pastur-rie-covariance-cleaning.md)
- [均值方差优化脆弱性、Ledoit-Wolf 协方差收缩与 Black-Litterman 模型](kb/05-risk-portfolio/mvo-shrinkage-and-black-litterman.md)
- [PMS 组合再平衡引擎：凸求解器契约、四级确定性降级阶梯与篮子原子预锁流水线](kb/06-research-systems/pms-portfolio-rebalance-engine-and-solver-fallback.md)
- [连续权重到可成交离散组合：整手、最小名义额、最低佣金与保证金联合取整](kb/05-risk-portfolio/discrete-portfolio-rounding-and-lot-constraints.md) · [调仓缓冲区 No-Trade Band 与交易成本“限速规则”](kb/05-risk-portfolio/buffering-and-turnover-speed-limit.md) · [ML 组合的交易成本放置位置](kb/05-risk-portfolio/ml-portfolio-trading-cost-placement.md)
- [时点数据 PIT、拆股分红复权与退市偏差](kb/03-backtesting-validation/point-in-time-and-corporate-actions.md) · [跨标的实时截面冻结：Watermark、迟到事件与不可变决策快照](kb/06-research-systems/cross-sectional-realtime-snapshot-and-watermark.md)
- [美股融券做空微结构：Reg SHO（T+1 强平日历）、Short Rebate 负返息、Recall 强制买回与合成做空 / PIL 边界](kb/04-execution-microstructure/us-stock-loan-reg-sho-rebate-and-buy-in-mechanics.md) · [空头头寸信号](kb/02-strategies/equities/short-interest.md)
- [A 股回测撮合真实度：T+1、分板涨跌停、集合竞价不可撤、填充 K 线与法定费率](kb/03-backtesting-validation/ashare-backtest-fill-realism-and-frictions.md) · [A 股 PIT 慢变量与股票池状态表：申万 2021 切换、法定披露期限、指数调样与 PE 负值](kb/03-backtesting-validation/ashare-pit-slow-variables-industry-and-universe-pitfalls.md) · [A 股北向资金与两融因子的 2024 年披露断档、做空约束八步收紧与因子退役](kb/09-indicators-factors/ashare-northbound-margin-factors-and-2024-regime-breaks.md) · [A 股涨停磁吸、封板排队逆向选择与龙虎榜披露：微观博弈与成交条件化偏差](kb/04-execution-microstructure/ashare-limit-up-magnet-effect-queue-and-dragon-tiger.md) · [中国量化策略图谱：指增、中性、CTA、执行算法与 2024 年一季度微盘 / DMA 流动性危机](kb/02-strategies/equities/china-quant-strategy-landscape-and-industry-evolution.md) · [QMT / miniQMT（xtquant）券商终端量化平台：双模块架构、T+1 可卖量与网关过滤陷阱](kb/06-research-systems/qmt-xtquant-broker-terminal-quant-platform.md)

### 2.5 必读因子暴雷与证伪尸检
- [2026 年 7 月 AI 拥挤动量崩盘：Barra 动量单月 +18.0%→−28.9% 与 CSI 500 成分集中度失效](kb/07-postmortems-cases/case-ai-momentum-crash-july-2026.md)
- [案例尸检：2007 年 8 月量化地震（拥挤多因子策略的连环去杠杆踩踏）](kb/07-postmortems-cases/case-quant-quake-2007.md)
- [案例尸检：2009 动量崩盘与 Daniel-Moskowitz 动态波动率缩放补救](kb/07-postmortems-cases/case-momentum-crash-2009.md)
- [案例拆解：A 股异象复现——469 个异象在市值加权下 83%–87% 不显著与 CH-3 / CH-4 定价](kb/07-postmortems-cases/case-anomaly-replication-in-china-a-shares.md)
- [学术争论尸检：复杂度之美（Kelly et al. vs 简约原则的高维岭回归边界）](kb/07-postmortems-cases/case-virtue-of-complexity-debate.md)

---

<a id="track-3-indicators-technicals"></a>
## 路线 3：技术指标工具箱、择时波段与伪信号排雷（Indicators & Systematic Timing）

**解决的核心问题**：先扫清技术指标里的重绘、合成 K 线和不可证伪玄学，再按“趋势 / 波动率 / 震荡 / 量价 / 订单流 / 状态门控”六个正交槽位正确装配指标工具层。

### 3.1 指标避雷与祛魅（先读再写一行指标代码）
- [指标计算的 6 大工程坑：预热期、重绘、共线性与对齐](kb/09-indicators-factors/technical-indicator-computation-pitfalls.md) · [指标库流式一致性与数值审计：五个开源库的种子、常数与重绘差异](kb/09-indicators-factors/indicator-libraries-streaming-parity-and-numerical-audit.md) · [流式指标 O(1) 数值稳定性与无重绘市场结构原语](kb/09-indicators-factors/streaming-indicators-numerical-stability-and-structure-primitives.md) · [技术指标工程化装配法：连续标准化、去共线性、平滑状态门控与跨市场体制开关](kb/09-indicators-factors/indicator-signal-engineering-and-regime-blending.md)
- [高发网红与伪科学指标避雷审计：ZigZag、TD 九转、谐波形态、零延迟均线与枢轴点实证边界](kb/09-indicators-factors/retail-trap-indicators-audit-zigzag-td-harmonics.md)
- [TradingView Pine Script 回测真实度陷阱：Broker Emulator 4 路径启发式、request.security 重绘矩阵与合成 K 线成交幻觉](kb/03-backtesting-validation/tradingview-pinescript-backtest-and-repaint-pitfalls.md) · [Pine Script v6 计算语义与无重绘绘图上限规范](kb/06-research-systems/pine-script-v6-computation-and-drawing-specification.md) · [K 线绘图渲染栈、OHLC-Safe 降采样与视觉防前视契约](kb/06-research-systems/kline-rendering-stack-downsampling-and-visual-anti-lookahead.md)
- [平均 K 线 Heikin-Ashi、砖形图 Renko 与回测成交价幻觉](kb/09-indicators-factors/heikin-ashi-and-renko-bars.md) · [非时间价格图表族：P&F、Kagi、三线反转、Range Bars 与 Equivolume](kb/09-indicators-factors/point-and-figure-kagi-tlb-and-range-bars.md)
- [核回归（Nadaraya-Watson）与在线 k-NN（Lorentzian）指标的原理与重绘/过拟合陷阱](kb/09-indicators-factors/kernel-regression-and-knn-indicators.md)
- [艾略特波浪与斐波那契比率的数学不可证伪性与实证否定证据](kb/09-indicators-factors/elliott-wave-and-fibonacci-empirical-falsification.md)
- [日本蜡烛图形态：跨市场同行评审实证、TA-Lib 源码陷阱与连续 OHLC 重构](kb/09-indicators-factors/japanese-candlestick-patterns-empirical-and-engineering.md) · [经典几何图表形态：核回归算法、前视泄露与跨时代实证](kb/09-indicators-factors/classical-chart-patterns-algorithms-lookahead-and-empirical-evidence.md)

### 3.2 六类正交指标工具层（各司其职，严禁同类堆砌）
- **降噪与趋势方向**：[EMA/HMA/KAMA/VWMA/SuperTrend 等自适应均线](kb/09-indicators-factors/adaptive-moving-averages.md) · [一目均衡表与唐奇安通道突破机制](kb/09-indicators-factors/ichimoku-and-donchian-channels.md) · [John Ehlers 数字信号处理滤波：SuperSmoother、Roofing Filter 与 MAMA/FAMA](kb/09-indicators-factors/ehlers-dsp-filters-and-cycles.md)
- **趋势纯度与状态门控**：[ADX/DMI、考夫曼效率比 ER 与趋势强度度量](kb/09-indicators-factors/adx-dmi-and-trend-efficiency.md) · [市场体制识别与结构断点检验：HMM、CUSUM 与波动率分层](kb/03-backtesting-validation/regime-detection-and-structural-breaks.md) · [LPPLS 泡沫奇点做空：混合参数拟合、物理约束与回撤风险](kb/02-strategies/equities/lppls-bubble-singularity-shorting.md)
- **波动率刻度与挤压**：[ATR 与五种 OHLC 波动率估计量](kb/09-indicators-factors/atr-and-volatility-estimators.md) · [布林带带宽、肯特纳通道与波动率挤压 Squeeze](kb/09-indicators-factors/bollinger-and-keltner-squeeze.md)
- **动量与超短均值回归**：[MACD、PPO 与动量震荡指标 Awesome Oscillator](kb/09-indicators-factors/macd-and-awesome-oscillator.md) · [经典 RSI、2 周期 Connors RSI 与日内位置指标 IBS](kb/09-indicators-factors/rsi-connors-and-ibs.md)
- **量价、广度与拥挤度**：[量价确认与缩量减仓：信息精度、流动性反转与无前视计算](kb/09-indicators-factors/volume-confirmation-and-low-volume-desizing.md) · [VWAP、Anchored VWAP 与机构成交基准偏离](kb/09-indicators-factors/vwap-and-anchored-vwap.md) · [市场广度指标：腾落线 AD、新高新低比与派发日](kb/09-indicators-factors/market-breadth-and-distribution-days.md) · [CFTC COT 持仓报告、多空拥挤度与逆向极值指标](kb/09-indicators-factors/cot-and-sentiment-positioning.md) · [加密合约持仓多空比与主动买盘因子：API 口径、30 天保留窗与空头右尾陷阱](kb/09-indicators-factors/crypto-positioning-and-taker-flow-factors.md)
- **动态出场**：[抛物线转向 SAR、吊灯止损与动态追踪出场](kb/09-indicators-factors/parabolic-sar-and-chandelier-exit.md) · [止损几何学：固定百分比、ATR 止损、时间止损与追踪锁利的收益分布权衡](kb/05-risk-portfolio/stop-loss-geometry-and-tail-cost.md) · [分批止盈最优停时、跳跃扩散过冲与多子规则单槽仲裁偏误](kb/05-risk-portfolio/optimal-stopping-scaling-out-and-single-slot-arbitration.md) · [自适应保本、级联时间衰减出场与多模式单仓状态机协同](kb/05-risk-portfolio/adaptive-breakeven-time-decay-and-tagged-exits.md)

### 3.3 价格行为与订单流形式化
- [威科夫方法论的量化形式化：三大定律、无前视事件与 Phase 标签隔离](kb/09-indicators-factors/wyckoff-methodology-quantitative-formalization.md)
- [江恩摆动图（Gann Swing Chart）、HiLo Activator 与波段突破陷阱](kb/09-indicators-factors/gann-swing-chart-and-pivot-breakout.md)
- [缠论形式化审计：六级递归状态机、确认滞后重绘与开源实现对照](kb/09-indicators-factors/chan-theory-formalization-and-repainting-audit.md)
- [ICT/SMC 量化形式化：FVG、PD Array、Killzone 与重绘审计](kb/09-indicators-factors/smart-money-concepts-fvg-ob.md)
- [主动买卖差 Delta、累积成交量差 CVD 与背离陷阱](kb/09-indicators-factors/cvd-and-order-flow-delta.md) · [交易方向分类：Tick Rule、Lee-Ready 与 BVC 的口径、误差传播与审计](kb/09-indicators-factors/trade-direction-classification-lee-ready-tick-bvc.md) · [成交量分布 Volume Profile（POC/VA）与 Footprint 足迹图微结构](kb/09-indicators-factors/volume-profile-and-footprint-microstructure.md)

### 3.4 典型规则化日内 / 波段策略与风控纪律
- [开盘区间突破（ORB）：经典 Crabel 形态与美股个股 RVOL 筛选](kb/02-strategies/equities/opening-range-breakout.md) · [Concretum Noise Area 与指数日内动量（IMOM）](kb/02-strategies/equities/concretum-noise-area-intraday-momentum.md) · [市场日内动量（IMOM）：首尾半小时预测、跨市场分化与纯 OHLCV 证伪](kb/02-strategies/multi-asset/market-intraday-momentum-first-to-last-half-hour.md) · [隔夜收益、隔夜漂移消失实证与日内突破时段互补](kb/02-strategies/equities/overnight-vs-intraday.md) · [月末效应](kb/02-strategies/equities/turn-of-the-month.md)
- [2 周期 RSI 与趋势过滤超短线均值回归](kb/02-strategies/equities/connors-rsi2-mean-reversion.md) · [IBS 日内相对收盘位置均值回归策略](kb/02-strategies/equities/internal-bar-strength.md)
- [Dual Thrust 日内区间突破策略](kb/02-strategies/multi-asset/dual-thrust.md) · [R-Breaker 日内突破与反转策略](kb/02-strategies/multi-asset/r-breaker.md) · [伦敦开盘区间突破与跨时区流动性释放](kb/02-strategies/currencies/london-session-breakout.md) · [跨资产日内季节性、宏观公告盘口抽离与周末跳空边界](kb/02-strategies/multi-asset/intraday-seasonality-macro-withdrawal-and-weekend-gaps.md)
- [事件驱动爆发枢轴 Episodic Pivot 与 CANSLIM 成长动量选股](kb/02-strategies/equities/episodic-pivot-and-canslim.md) · [抛物线暴涨衰竭做空策略与逼空风控红线](kb/02-strategies/equities/parabolic-short-exhaustion.md)
- [单仓位状态机的零路径偏移条件缩仓与最小名义占位单](kb/05-risk-portfolio/path-preserving-conditional-sizing.md) · [分层回撤熔断机制 vs 净值曲线择时陷阱](kb/05-risk-portfolio/drawdown-circuit-breakers-and-exit.md) · [Prop 交易台日内风控、会话治理与日内清仓经济学（DLL、追踪回撤与 U 型门控）](kb/05-risk-portfolio/intraday-prop-risk-dll-flat-overnight-and-session-gating.md) · [组合保险（CPPI / OBPI / TIPP）：Gap Risk 穿底、Cash-Lock 现金锁定与跨市场跳跃尾部](kb/05-risk-portfolio/cppi-obpi-portfolio-insurance-gap-risk-and-cash-lock.md) · [马丁格尔、定投 DCA 与反马丁加仓：有限资金破产数学与生产去毒化](kb/05-risk-portfolio/martingale-dca-anti-martingale-sizing.md) · [交易前纪律门禁与仓位检查表](kb/08-agent-workflows/pre-trade-discipline-gate.md)
- [案例拆解：djctwo/forex-postmortem（7 个月外汇 ECN 模拟盘系统尸检）](kb/07-postmortems-cases/case-forex-postmortem.md)

---

<a id="track-4-statarb-event-driven"></a>
## 路线 4：统计套利、均值回归与事件驱动（StatArb & Event-Driven）

**解决的核心问题**：捕捉经济同源价差偏离、公司行为强制流动与有限注意力滞后，重点防范伪协整、发散止损失效与融资流动性挤压。

### 4.1 均值回归与相依结构数理底座
- [协整检验：ADF、Engle-Granger 两步法与 Johansen 检验](kb/01-foundations/cointegration-engle-granger-johansen.md)
- [OU 均值回归过程与半衰期 Half-Life 估计](kb/01-foundations/ornstein-uhlenbeck-half-life.md)
- [赫斯特指数、方差比检验与趋势/均值回归体制判别](kb/01-foundations/hurst-exponent-and-variance-ratio.md)
- [卡尔曼滤波与状态空间模型在动态参数估计中的应用](kb/01-foundations/kalman-filter-state-space.md)
- [极值理论 EVT、肥尾分布与 Copula 尾部相依](kb/01-foundations/extreme-value-theory-and-copulas.md)
- [VAR / BVAR 与 Granger 因果：伴随矩阵稳定性、Toda–Yamamoto、Cholesky 脉冲响应、Minnesota 先验与价格发现](kb/01-foundations/vector-autoregression-granger-and-bvar.md)
- [分数阶差分：在平稳性与历史记忆之间寻找平衡](kb/01-foundations/fractional-differentiation.md)

### 4.2 配对、广义统套与商品加工价差
- [配对交易](kb/02-strategies/equities/pairs-trading.md) · [三角化统计套利：配对网络展平、一致性投票与单人运营经济学](kb/02-strategies/equities/triangulated-stat-arb-portfolio-of-mispriced-legs.md) · [卡尔曼滤波动态对冲比率配对交易 vs 静态 OLS 协整](kb/02-strategies/equities/kalman-filter-pairs-trading.md)
- [基于 Copula 尾部相依的非线性统计套利](kb/02-strategies/equities/copula-pairs-trading.md)
- [PCA 统计套利](kb/02-strategies/equities/pca-statistical-arbitrage.md) · [零空间矩阵统计套利：子空间稳定性、Q/F 双统计量与整数保真度](kb/02-strategies/equities/zero-space-matrix-statistical-arbitrage.md)
- [商品裂解价差 Crack Spread 与压榨价差 Crush Spread 统计套利](kb/02-strategies/commodities/commodity-crack-and-crush-spreads.md)

### 4.3 公司行为、信息扩散与另类文本事件
- [事件研究方法论与统计防坑：CAR/BHAR、日历时间组合与聚簇检验](kb/03-backtesting-validation/event-study-methodology-and-pitfalls.md)
- [公司行为事件套利：并购负偏态、消失的指数效应与分拆强制抛售](kb/02-strategies/equities/corporate-events-ma-rebalance-spinoff.md) · [零股要约收购套利：Rule 13e-4 的优先配售缝隙与 99 股容量硬顶](kb/02-strategies/equities/odd-lot-tender-offer-arbitrage-and-rule-13e4.md)
- [财报公布后漂移（PEAD）](kb/02-strategies/equities/post-earnings-drift.md) · [财报公告溢价](kb/02-strategies/equities/earnings-announcement-premium.md) · [分析师预期修正与评级调整](kb/02-strategies/equities/analyst-estimate-revisions.md)
- [法定披露事件：SEC Form 4 内部人集群买入、13D 举牌、8-K 与股票回购甄别](kb/02-strategies/equities/regulatory-filings-insider-and-buybacks.md)
- [有限注意力与“懒惰价格”（Lazy Prices）：财报文本变动、分心日与周五效应](kb/02-strategies/equities/lazy-prices-and-limited-attention-signals.md)
- [信息扩散与动量溢出（Information Diffusion）：供应链、复杂集团、地理与共享分析师传导](kb/02-strategies/equities/information-diffusion-and-lead-lag-spillovers.md)
- [跨资产信息扩散：股债动量溢出、CDS 领先股票与资本结构传导](kb/02-strategies/multi-asset/credit-to-equity-and-cross-asset-spillovers.md)
- [另类数据与金融文本情绪：财报/新闻/链上特征的对齐陷阱与 Alpha 衰减](kb/06-research-systems/alternative-data-and-nlp-sentiment.md) · [LLM 与检索增强（RAG）在投研中的正确定位与幻觉陷阱](kb/08-agent-workflows/rag-and-llm-in-quant-research.md)

### 4.4 结构性相对价值与跨市场套利
- [可转债套利与慢速资本（TF 分解、Delta 中性 Carry 与套利崩溃）](kb/02-strategies/multi-asset/convertible-bond-arbitrage-and-slow-moving-capital.md)
- [A 股可转债量化：T+0 微结构、强赎 / 下修 / 回售条款博弈、双低拆解与信用排雷](kb/02-strategies/multi-asset/china-convertible-bonds-clauses-double-low-and-credit-risk.md)
- [ETF 一二级市场套利与授权参与人（AP）申赎机制：公允净值、流动性错配与失效边界](kb/02-strategies/market-microstructure/etf-arbitrage-ap-creation-redemption.md)
- [A 股场内 ETF 与 LOF 套利微结构：PCF 四类现金替代、IOPV 失真与 QDII 限购双杀](kb/02-strategies/market-microstructure/china-etf-pcf-cash-substitution-and-lof-qdii-arbitrage.md)
- [中金所股指期货（IH/IF/IC/IM）贴水结构：分红回落剥离、对冲压力与滚贴水指增核算](kb/02-strategies/multi-asset/cffex-index-futures-discount-dividend-and-roll-enhancement.md)
- [币股（DAT / Digital Asset Treasury）：mNAV 溢价、每股含币增速与融资稀释飞轮](kb/02-strategies/equities/digital-asset-treasury-mnav-and-dilution.md)

### 4.5 必读收敛失败尸检
- [案例尸检：LTCM 1998（高杠杆收敛套利遭遇相关性趋 1 与流动性枯竭）](kb/07-postmortems-cases/case-ltcm-1998.md)
- [案例尸检：Amaranth 2006（天然气跨期价差过度集中、误判波动率与平仓陷阱）](kb/07-postmortems-cases/case-amaranth-2006.md)
- [案例尸检：Archegos 2021（TRS 隐匿杠杆、多 PB 信息盲区与投行大宗火售囚徒困境）](kb/07-postmortems-cases/case-archegos-2021-trs-hidden-leverage-and-pb-fire-sale.md)

---

<a id="track-5-cta-macro"></a>
## 路线 5：期货 CTA、趋势跟踪与系统化宏观（CTA & Systematic Macro）

**解决的核心问题**：跨越股指、债券、商品与外汇数十个低相关市场，通过多速度趋势集成、波动率目标与互补套息袖套获取正偏度与危机保护。

### 5.1 CTA 架构与趋势凸性原理
- [管理期货 CTA 基金层架构：多资产 × 多速度趋势集成、波动率目标、危机 Alpha 与 Carry+趋势互补](kb/02-strategies/multi-asset/managed-futures-cta-architecture.md)
- [CTA 流派分岔：纯价格趋势 vs 多策略另类市场，与最大夏普/最大危机凸性的取舍](kb/02-strategies/multi-asset/cta-schools-pure-trend-vs-diversified-and-alternative-markets.md)
- [趋势跟踪的凸性引擎：方差差恒等式、单日跳空盲区与信号饱和](kb/02-strategies/multi-asset/trend-following-convexity-variance-and-signal-saturation.md) · [趋势信号等价性与特征曲线（Levine & Pedersen）](kb/02-strategies/multi-asset/trend-signal-equivalence-and-signature-plots.md) · [中国商品期货趋势实证与合约选择](kb/02-strategies/multi-asset/china-commodity-futures-trend-empirical.md) · [深度动量网络、拐点检测与跨资产网络动量](kb/02-strategies/multi-asset/deep-momentum-changepoint-and-network-momentum.md)
- [Rob Carver 信号标准化、封顶与分散乘数 FDM/IDM 框架](kb/05-risk-portfolio/carver-forecast-scaling-and-idm.md) · [CTA 组合层动态相关性、有效独立押注数（ENB）与趋势速度配置边界](kb/05-risk-portfolio/cta-dynamic-correlation-enb-and-speed-allocation.md)
- [期货主力合约换月规则、复权方法与展期成本陷阱](kb/02-strategies/commodities/futures-roll-and-continuous-contracts.md) · [CTA 拥挤调仓足迹、换月冲击与执行跨度](kb/04-execution-microstructure/cta-crowding-rebalancing-footprint-and-roll-congestion.md)
- [CTA 机构图谱、权威基准（SG/BTOP50）、CFTC COT 拥挤度与数据库偏差治理](kb/02-strategies/multi-asset/cta-industry-landscape-benchmarks-cot-and-database-biases.md) · [CTA 资金与产品机制：名义资金、抵押品现金收益与复制 ETF（DBMF/KMLM）](kb/02-strategies/multi-asset/cta-notional-funding-collateral-yield-and-replication-etfs.md)

### 5.2 核心趋势、宏观与跨资产配置策略
- [时间序列动量（TSMOM / 跨资产趋势跟踪）](kb/02-strategies/multi-asset/time-series-momentum.md) · [Rob Carver EWMAC 多速度均线差趋势预测](kb/02-strategies/multi-asset/ewmac-trend-forecast.md) · [海龟交易法则：唐奇安通道突破与 ATR 风险单位](kb/02-strategies/multi-asset/turtle-donchian-breakout.md) · [短周期 CTA、STTI 与反趋势策略谱系](kb/02-strategies/multi-asset/short-term-cta-stti-and-counter-trend.md)
- [跨资产套息与全球套息因子（Cross-Asset Carry / GCAR）](kb/02-strategies/multi-asset/cross-asset-carry-and-global-carry-factor.md) · [价值 + 动量无处不在](kb/02-strategies/multi-asset/value-and-momentum-everywhere.md)
- [系统宏观与宏观动量（Systematic Global Macro / Macro Momentum）](kb/02-strategies/multi-asset/systematic-global-macro-and-macro-momentum.md) · [宏观时点状态变量：双时态 Vintage 矩阵、顺序标准化与 JPMaQS 工程边界](kb/06-research-systems/pit-macro-quantamental-state-variables-jpmaqs.md) · [全球宏观策略的分层机器学习](kb/06-research-systems/hierarchical-ml-global-macro.md)
- [风险平价（Risk Parity / Equal Risk Contribution）](kb/02-strategies/multi-asset/risk-parity.md) · [波动率管理组合（Volatility Targeting / Managed Portfolios）](kb/02-strategies/multi-asset/volatility-targeting.md) · [固定权重机构月末/季末再平衡流：TDF 与养老金逆向对冲](kb/02-strategies/multi-asset/fixed-weight-rebalancing-tdf-and-pension-flows.md)
- [双动量](kb/02-strategies/multi-asset/dual-momentum.md) · [趋势过滤资产配置（10 个月均线）](kb/02-strategies/multi-asset/trend-filter-asset-allocation.md) · [宏观日历与期权结构事件：Pre-FOMC 漂移衰减、CPI/NFP 波动率塌缩与 OpEx 钉扎](kb/02-strategies/multi-asset/macro-calendar-fomc-cpi-opex.md)

### 5.3 商品与外汇专属因子
- [商品套息（期限结构 / Carry）](kb/02-strategies/commodities/commodity-term-structure.md) · [商品动量（横截面期货动量）](kb/02-strategies/commodities/commodity-momentum.md) · [商品基差动量与期限曲线内展期套利 Intra-Curve](kb/02-strategies/commodities/commodity-basis-momentum.md) · [商品偏度因子（负偏度溢价）](kb/02-strategies/commodities/commodity-skewness.md) · [商品基本面量化：仓储理论、显性仓单与 EIA/WASDE PIT 预期差](kb/02-strategies/commodities/quantamental-inventories-eia-wasde-lme-and-pit-surprises.md) · [硬商品物理季节性、Full Carry 跨期/蝶式价差与美股商品传导边界](kb/02-strategies/commodities/commodity-seasonality-calendar-butterfly-and-equity-transmission.md)
- [外汇套息与美元套息（FX Carry & Dollar Carry）](kb/02-strategies/currencies/fx-carry.md) · [货币动量（横截面外汇动量）](kb/02-strategies/currencies/currency-momentum.md) · [货币价值（购买力平价 PPP / 实际汇率均值回归）](kb/02-strategies/currencies/currency-value.md) · [FX 基准定盘微结构：东京 Nakane、ECB 与伦敦 WMR 16:00 的三定盘日内节律](kb/02-strategies/currencies/fx-benchmark-fixings-gotobi-and-wmr.md) · [钉住汇率防御、Carry-to-Peg 与 SNB 2015-01-15 脱离下限](kb/02-strategies/currencies/fx-pegs-carry-to-peg-and-snb-2015-break.md)

### 5.4 仓位分配、开源框架与必读尸检
- [凯利公式与机构仓位管理](kb/05-risk-portfolio/kelly-criterion.md) · [概率凯利、定期提款与偏度/左尾风险定价](kb/05-risk-portfolio/probabilistic-kelly-withdrawals-and-skew-pricing.md) · [期货与永续合约保证金仓位计算：名义杠杆、维持保证金缓冲与跨币种联合保证金](kb/05-risk-portfolio/futures-and-margin-sizing.md)
- [层次风险平价 HRP 与嵌套聚类优化 NCO](kb/05-risk-portfolio/hierarchical-risk-parity-hrp.md) · [高波动杠杆 ETF 路径非对称、跨资产聚类风险平价与联合保证金并发安全缓冲](kb/05-risk-portfolio/cluster-risk-parity-letf-reversion-and-shared-margin-concurrency.md) · [拓扑数据分析（TDA）Mapper 聚类组合构建：PCA/UMAP 投影、DBSCAN 与层级配权](kb/05-risk-portfolio/tda-mapper-clustering-portfolio-construction.md) · [波动率拖累 Volatility Drag、杠杆 ETF 复利损耗与再平衡溢价 / 波动率收割](kb/05-risk-portfolio/volatility-drag-and-leverage-decay.md) · [多策略资金池复利分叉与非复利回撤口径](kb/05-risk-portfolio/capital-pool-compounding-and-noncompounding-drawdown.md)
- [资本效率叠加与再平衡择时运气：Return Stacking 融资拖累与 RTL 错期叠层](kb/05-risk-portfolio/return-stacking-portable-alpha-and-rebalance-timing-luck.md) · [危机中的相关性趋 1 陷阱与真正低相关多策略组合构建](kb/05-risk-portfolio/correlation-breakdown-and-diversification.md)
- [PySystemTrade 架构评析：Rob Carver 模块化期货 CTA 研究到生产全链路](kb/06-research-systems/pysystemtrade-architecture.md) · [国内期货 CTA 引擎工程：vnpy_ctastrategy 生命周期、回测统计口径陷阱与 CTP 实盘边界](kb/06-research-systems/china-futures-cta-engineering-vnpy.md) · [中国商品期货专属微结构与交易制度：平今锁仓、单边大保证金、夜盘盲区与三板强减](kb/04-execution-microstructure/china-commodity-futures-microstructure-and-institutional-rules.md)
- [案例尸检：2024 日元套息平仓冲击（跨资产负偏度策略的同步流动性抽离）](kb/07-postmortems-cases/case-carry-trade-unwind-yen-2024.md) · [案例尸检：大宗商品交割与逼空双极值（2020 WTI 负油价与 2022 LME 镍逼空撤单）](kb/07-postmortems-cases/case-commodity-delivery-extremes-wti-negative-2020-and-lme-nickel-2022.md)

---

<a id="track-6-market-making-execution"></a>
## 路线 6：做市、高频微结构与最优执行（Market Making, HFT & Execution）

**解决的核心问题**：理解盘口微观动力学与对手方经济学，在“被动赚价差/省手续费”与“被知情大单扫穿（逆向选择）”之间取得净正收益。

### 6.1 对手方经济学与市场设计
- [交易者三分法、零和对手方经济学与做市商价差分解（Harris 框架）](kb/04-execution-microstructure/trader-taxonomy-zero-sum-and-dealer-spread-economics.md)
- [HFT 公司经济学与速度层级：收入三分法、单户 P&L 解剖、永久/暂时价格分离与赢家通吃的延迟排名](kb/04-execution-microstructure/hft-firm-economics-and-speed-hierarchy.md)
- [延迟套利竞赛与市场设计：CLOB 结构性租金、租金测度与批次拍卖 / Speed Bump / D-Limit 响应谱](kb/04-execution-microstructure/latency-arbitrage-races-and-market-design.md)
- [限价订单簿 LOB 机制、队列优先规则与微价格 Microprice](kb/04-execution-microstructure/lob-queue-priority-and-microprice.md) · [Pro-Rata 撮合、超额挂单博弈与一跳市场队列控制](kb/04-execution-microstructure/pro-rata-matching-overquoting-and-queue-games.md) · [隐含订单与多腿订单簿微结构：CME 隐含引擎、美股期权 COB 与加密组合簿](kb/04-execution-microstructure/implied-orders-and-multi-leg-orderbook-microstructure.md) · [整数关口止损簇与真假突破盘口辨别：补单率、OFI 衰减与 OI 分解](kb/04-execution-microstructure/round-number-clustering-and-breakout-orderflow-discrimination.md)
- [信息驱动 K 线：成交量柱、成交额柱、Tick 不平衡柱 TIB 对比时间柱](kb/01-foundations/information-driven-bars.md)

### 6.2 做市报价、毒流监测与冲击动力学
- [做市核心模型：Avellaneda-Stoikov 与 GLFT 库存偏斜报价](kb/04-execution-microstructure/avellaneda-stoikov-and-glft-mm.md) · [多资产协同做市：协方差交叉库存偏斜、内部化与外部 Taker 对冲边界](kb/04-execution-microstructure/multi-asset-market-making-cross-skew-and-hedging.md) · [期权自动做市（OMM）：无套利 SVI 曲面、组合 Greeks 偏斜与 Mass Quote/MMP 保护](kb/04-execution-microstructure/automated-option-market-making-svi-mass-quote-mmp.md)
- [Markout 曲线与逆向选择实证审计：做市商与限价执行的生死诊断](kb/04-execution-microstructure/markout-and-adverse-selection-audit.md) · [PropAMM 主动池 LP 经济学：Metric 费用分成、Markout 毒性与策展人激励错配](kb/04-execution-microstructure/metric-xyz-propamm-markout-lp-economics.md)
- [知情交易概率 PIN/VPIN 与订单流毒性预警](kb/04-execution-microstructure/vpin-and-order-flow-toxicity.md)
- [订单流 / 订单簿失衡（OFI 与 OBI）](kb/02-strategies/market-microstructure/order-book-imbalance.md) · [进阶盘口微结构指标：多档 OFI（MLOFI）、Hawkes 自激过程与 Queue-Reactive 模型](kb/09-indicators-factors/multilevel-ofi-hawkes-and-queue-reactive.md)
- [市场冲击理论：Kyle's Lambda、Amihud 非流动性与平方根冲击定律](kb/04-execution-microstructure/market-impact-kyle-amihud-sqrt.md) · [按持仓百分比调仓的价格冲击：为什么大小盘的价格乘数相近](kb/04-execution-microstructure/proportional-portfolio-adjustment-and-flow-price-impact.md)
- [母单冲击动力学：传播子模型、潜在订单簿（LLOB）与大样本慢衰减实证](kb/04-execution-microstructure/metaorder-propagator-latent-liquidity-impact-decay.md) · [瞬时冲击弹性与无动态套利执行：Obizhaeva–Wang 模型、Gatheral NDA 条件与 AFS 形状扩展](kb/04-execution-microstructure/transient-impact-obizhaeva-wang-and-no-dynamic-arbitrage.md)
- [深度学习限价订单簿预测（DeepLOB / TLOB）：架构演进与实盘落地边界](kb/06-research-systems/deep-lob-and-transformer-microstructure.md) · [强化学习用于拆单执行、做市报价与深度对冲：MDP 建模、离线防外推与三类结构性死穴](kb/06-research-systems/rl-for-execution-market-making-and-portfolio-control.md)

### 6.3 最优执行、路由与跨市场微结构实务
- [机构拆单算法：TWAP、VWAP、POV 与 Almgren-Chriss 最优执行](kb/04-execution-microstructure/algorithms-twap-vwap-almgren-chriss.md)
- [Maker-First 被动限价执行与逆向选择控制](kb/04-execution-microstructure/maker-first-and-adverse-selection.md) · [被动追价执行微结构与 Maker-to-Taker 最优切换：非成交机会成本、脉冲控制与队列竞态](kb/04-execution-microstructure/limit-chasing-and-maker-to-taker-optimal-switching.md) · [整点 K 线边界毒性、资金费结算脉冲与执行错峰调度（Jitter）](kb/04-execution-microstructure/bar-boundary-toxicity-funding-settlement-and-execution-jitter.md) · [交易成本分析 TCA：价差、延迟、市场冲击与逆向选择四项拆解](kb/04-execution-microstructure/slippage-decomposition-tca.md)
- [跨场所智能订单路由（SOR）：费率修正合并簿、延迟均衡化与抵押品影子成本路由](kb/04-execution-microstructure/multi-venue-sor-latency-equalization-and-collateral-routing.md) · [信号所与执行所分离：跨所价格发现（IS/CS）、瞬时基差跳脱与解耦净滑点](kb/04-execution-microstructure/cross-venue-signal-execution-decoupling-and-price-discovery.md)
- [跨市场领先-滞后（Lead-Lag）套利与防御：价格发现层级、延迟悬崖与毒流博弈](kb/02-strategies/market-microstructure/cross-venue-lead-lag-arbitrage.md) · [个人小资金零费率高频做市：Lead-Lag 公允价、GLFT 偏斜、UFR 约束与容量边界](kb/04-execution-microstructure/retail-zero-fee-market-making.md) · [Perp DEX 做市微结构：费率/延迟二元权衡、防毒流排序与拥塞配额博弈](kb/04-execution-microstructure/perp-dex-market-making-microstructure-and-fee-latency-tradeoff.md) · [Perp DEX 协议级被动做市与清算国库：HLP、LLP、MegaVault 与 GMX V2 收益分解及坏账边界](kb/04-execution-microstructure/perp-dex-protocol-vaults-hlp-llp-megavault-gmx.md) · [加密 CEX/DEX 订单流分层、RPI（零售价格改善）双轨盘口与链上防毒流工具箱](kb/04-execution-microstructure/crypto-rpi-orderflow-segmentation-and-anti-toxic-design.md) · [非对称减速带（Asymmetric Speed Bump）微观结构均衡、幽灵流动性与跨所负外部性](kb/04-execution-microstructure/asymmetric-speed-bumps-and-fragmented-liquidity-externalities.md) · [24×7 链上 RWA 与美股永续做市引擎：三时段定价、内部预言机滚仓与跨世界对冲边界](kb/04-execution-microstructure/rwa-24x7-perp-market-making-and-cross-world-hedging.md) · [新一代链上 CLOB 架构横评：BFT 链上撮合、ABCI++ Memclob、ZK 可验证执行与链上 FBA](kb/04-execution-microstructure/onchain-clob-architectures-consensus-zk-verifiable-and-fba.md) · [链上订单簿的验证者/排序器 MEV 实证审计与 L1 逃生舱（Escape Hatch）风控边界](kb/04-execution-microstructure/onchain-clob-validator-mev-and-l1-escape-hatch-mechanics.md)
- [收盘集合竞价微结构：NASDAQ Closing Cross、NOII 失衡披露与价格收敛](kb/04-execution-microstructure/closing-auction-nasdaq-cross-imbalance.md) · [杠杆 / 反向与单股杠杆 ETF 尾盘机械再平衡流及非弹性市场乘数](kb/04-execution-microstructure/leveraged-etf-rebalancing-flows-and-inelastic-markets.md) · [跨族群规则化资金流同步耦合与联合去杠杆反应函数](kb/04-execution-microstructure/systematic-cohorts-coupled-flows-and-deleveraging.md) · [被动指数重构、需求弹性与现代对手方实证账本](kb/04-execution-microstructure/passive-indexing-reconstitution-elasticity-and-counterparty-ledger.md)
- [美股订单路由、Wholesaler 内部化与 PFOF：价格改善、Make-Take 利益冲突与 Rule 605 审计](kb/04-execution-microstructure/us-equity-order-routing-pfof-and-internalization.md) · [美股 23/5 隔夜交易微结构：五家 NMS 交易所时段、隔夜 LULD、SIP/TRF 滚动与订单类型边界](kb/04-execution-microstructure/us-equities-23-5-overnight-market-structure.md) · [倒挂费率场所（Inverted Venues）、复杂订单类型与队列经济学](kb/04-execution-microstructure/inverted-venues-complex-order-types-and-queue-economics.md) · [暗池（ATS）与加密 Block RFQ 微结构：中点撮合、Ping 探测防御与逆向选择博弈](kb/04-execution-microstructure/dark-pools-ats-pinging-and-crypto-rfq-adverse-selection.md) · [做市商侧 RFQ 主动定价引擎：五态删失似然、Hit-Ratio 闭环与聚合器晋升门控](kb/04-execution-microstructure/rfq-dealer-pricing-engine-hit-ratio-and-winners-curse.md) · [做市引擎在线校准、队首排队价值与跨所库存内部化](kb/04-execution-microstructure/mm-online-calibration-queue-value-and-internalization.md) · [多腿非原子套利断腿风险、外汇/现货三角套利与 CFMM 多跳凸优化路由](kb/04-execution-microstructure/multi-leg-legging-risk-triangular-and-cfmm-routing-arbitrage.md) · [指数期现、ADR/双重上市跨市场套利与日内高频统计套利（Epps 效应与微结构噪声）](kb/02-strategies/multi-asset/index-cash-futures-adr-dlc-and-intraday-statarb-epps-effect.md) · [L3/MBO 冰山单检测与盘口被动吸收量化](kb/04-execution-microstructure/l3-mbo-iceberg-detection-and-passive-absorption.md) · [OTC 外汇微结构：Last Look 期权、聚合器泄漏与做市商内部化](kb/04-execution-microstructure/otc-fx-microstructure-last-look-and-internalization.md) · [港股量化微结构：牛熊证 MCE 残值与对冲冲击、CAS 两阶段价限与阶梯价位表新规](kb/04-execution-microstructure/hkex-microstructure-cbbc-mce-cas-and-trading-frictions.md)

### 6.4 高频仿真、低延迟工程、合规与尸检
- [高频回测中的概率队列位置与双边延迟建模](kb/04-execution-microstructure/queue-position-and-latency-modeling.md) · [HftBacktest 架构评析：逐笔 L2/L3 数据流、队列与延迟仿真及 Rust 加速](kb/06-research-systems/hftbacktest-architecture.md)
- [行情数据过滤链 L0–L3 与 SIP/直连经济学](kb/06-research-systems/hft-market-data-hierarchy-sip-direct-feeds-and-source-economics.md) · [7×24 行情采集与录制架构与开源采集器源码审计](kb/06-research-systems/hft-market-data-capture-recorder-and-open-source-collectors.md) · [采集侧容量、内核丢包四层模型与 PTP 时钟同步](kb/06-research-systems/hft-capture-capacity-network-hardware-and-clock-sync.md) · [分层行情存储 TCO 与下游利用流水线](kb/06-research-systems/tiered-market-data-storage-tco-and-utilization-pipeline.md)
- [中高频交易工程基础：零拷贝、无锁队列、时钟同步、WebSocket 断线重连与幂等状态机](kb/06-research-systems/low-latency-cpp-rust-quant-basics.md) · [FIX / SBE / ITCH 线协议与会话恢复：141=Y 陷阱、二进制编码对比与四级延迟调优 ROI](kb/06-research-systems/wire-protocols-fix-sbe-itch-and-latency-tuning-roi.md) · [撮合引擎三代演进：按市场分片写线程、状态变更 binlog 组提交与热路径低分配内核](kb/06-research-systems/exchange-matching-engine-architecture.md) · [撮合引擎高可用复制与订单簿内存结构：Raft 共识热备、无锁环形缓冲与缓存行隔离](kb/06-research-systems/matching-engine-ha-replication-and-orderbook-structures.md)
- [Jane Street 工程范式：类型边界、Incremental DAG 与尾延迟/测试纪律](kb/06-research-systems/jane-street-trading-systems-engineering-and-incremental-dag.md) · [Jane Street 高性能工程：消息总线索引、IPT 追踪剖析、分配器权衡与零分配热路径](kb/06-research-systems/jane-street-performance-engineering-profiling-allocators-and-message-bus.md)
- [自成交预防（STP/SMP）与洗售合规：两层次防御、跨场所原生规格矩阵与防环状态机](kb/04-execution-microstructure/self-trade-prevention-stp-smp-and-wash-trade-compliance.md) · [高频市场操纵的微观足迹与防御：Spoofing、Layering、Quote Stuffing、Momentum Ignition 及加密跨市场红线](kb/04-execution-microstructure/spoofing-layering-quote-stuffing-and-defense.md) · [A 股程序化交易报告制度与高频交易认定：报告字段、300 笔 / 秒阈值与四类异常监控（规则截至 2026-01）](kb/04-execution-microstructure/china-program-trading-reporting-and-hft-rules.md)
- [案例尸检：2010 美股闪电崩盘（无价限执行算法、做市商撤单与跨市场流动性真空）](kb/07-postmortems-cases/case-flash-crash-2010.md)

---

<a id="track-7-options-volatility"></a>
## 路线 7：期权与波动率交易（Options & Volatility Trading）

**解决的核心问题**：将波动率、偏度与相关性作为独立资产类别定价与交易，精确对冲高阶 Greeks，同时严防负偏态尾部跳跃与期权清算断腿事故。

### 7.1 数理定价、波动率预测与曲面动力学
- [隐含波动率曲面的高斯场论与内禀度量：5 参数局部算符与 1.3% 相关张量误差](kb/02-strategies/options-volatility/iv-surface-gaussian-field-theory-intrinsic-metric.md) · [含价格冲击的期权复制：对冲流反身性、不动点方程与 85% 买卖价差解释力](kb/02-strategies/options-volatility/option-replication-with-price-impact-fixed-point.md)
- [交易者的期权数学](kb/01-foundations/options-math.md) · [随机微积分核心：布朗运动、伊藤引理与几何布朗运动 GBM](kb/01-foundations/stochastic-calculus-ito-gbm.md) · [伽马、正伽马与负伽马入门：三层语义与对冲方向](kb/01-foundations/gamma-positive-negative-primer.md)
- [随机波动率模型（Heston / SABR）数值陷阱与 QuantLib 核心定价架构](kb/01-foundations/stochastic-volatility-heston-sabr-and-quantlib.md) · [局部波动率、粗糙波动率与局部随机波动率（LSV）曲面动态](kb/01-foundations/local-rough-and-local-stochastic-volatility.md)
- [GARCH 族模型、EWMA 与 HAR-RV 已实现波动率预测](kb/01-foundations/garch-and-har-rv-volatility.md) · [分位数回归与 CAViaR：Pinball 损失、动态 VaR、分位交叉修正与 (VaR, ES) 联合评分](kb/01-foundations/quantile-regression-caviar-and-tail-modeling.md)
- [CBOE 无模型 VIX 指数计算与方差互换复制](kb/02-strategies/options-volatility/vix-model-free-calculation.md) · [波动率曲面无套利、远期方差、VVIX 与做市商 Gamma 流向](kb/02-strategies/options-volatility/vol-surface-rv-forward-vol-vvix-and-dealer-flows.md) · [波动率期限结构：事件方差清洗、Shadow Theta 与期货期权 h²](kb/02-strategies/options-volatility/vol-term-structure-events-shadow-theta-and-futures-gamma.md)

### 7.2 波动率策略谱系与交易台闭环
- [波动率风险溢价（卖出看跌期权 / VRP）](kb/02-strategies/options-volatility/volatility-risk-premium.md) · [跨标的与横截面期权波动率溢价：行业/油金 VRP 与个股期权因子](kb/02-strategies/options-volatility/cross-underlying-option-vol-premia-and-equity-option-factors.md) · [Delta 中性 Gamma Scalping：已实现波动率 vs 隐含波动率套利](kb/02-strategies/options-volatility/gamma-scalping.md) · [趋势跟踪与期权伽马/凸性对照](kb/02-strategies/options-volatility/trend-following-vs-options-gamma-convexity.md) · [中国期权 Gamma Scalping 与做市商对冲实证](kb/02-strategies/options-volatility/china-options-gamma-scalping-and-dealer-hedging.md)
- [跨式 Straddle 与宽跨式 Strangle 波动率交易](kb/02-strategies/options-volatility/options-straddle-and-strangle.md) · [铁鹰价差 Iron Condor、日历价差与期限斜率交易](kb/02-strategies/options-volatility/options-iron-condor-and-calendar.md)
- [波动率偏度 Skew 交易与尾部保护策略](kb/02-strategies/options-volatility/options-skew-and-tail-hedging.md) · [离散度交易（相关性风险溢价）](kb/02-strategies/options-volatility/dispersion-trading.md) · [VIX 期货基差与展期收益](kb/02-strategies/options-volatility/vix-futures-basis.md) · [截断峰度互换与尾部风险因子：把严重亏损从方差和偏度里拆出来](kb/02-strategies/options-volatility/truncated-kurtosis-swaps-and-tail-risk-premium.md)
- [备兑看涨（Covered Call）、现金担保看跌（CSP）、车轮策略与领口保护：平价等价性与收益归因](kb/02-strategies/options-volatility/covered-call-csp-wheel-and-collar-mechanics.md) · [币本位反向期权 Inverse Options 的非线性 Delta 与损益结构](kb/02-strategies/options-volatility/crypto-inverse-options.md) · [加密期权四维选品器：凸性、期限、IV 曲面残差与执行流动性](kb/02-strategies/options-volatility/crypto-options-four-dimensional-selector.md)
- [SPX 0DTE 微结构：VIX1D 时钟、到期奇异性与做市商对冲流](kb/02-strategies/options-volatility/spx-0dte-microstructure-and-dealer-hedging-flows.md) · [0DTE 卖波策略：半价差量纲、强平与左尾风险](kb/02-strategies/options-volatility/0dte-short-vol-strategies-frictions-and-tail-risks.md) · [0DTE 买方：限价执行、权利金预算置换与凸性叠加](kb/02-strategies/options-volatility/0dte-buyer-execution-premium-budget-and-convexity.md) · [自动赎回与雪球结构化产品（Autocallable / Snowball）：交易商障碍对冲流与跨市场踩踏](kb/02-strategies/options-volatility/autocallable-snowball-dealer-hedging-and-crashes.md) · [期权做市商持仓识别：Total OI 启发式、Signed Open-Close 与 GEX / Vanna / Charm 实证边界](kb/04-execution-microstructure/dealer-inventory-identification-gex-vanna-charm.md) · [系统化期权供给端：JHEQX 季度领口展期、Covered-Call 与 Buffer ETF](kb/02-strategies/options-volatility/systematic-option-supply-jheqx-collar-and-covered-call-etfs.md)
- [动态对冲的影子希腊字母：曲面动态、Vanna-Volga 与已实现波动率估计器](kb/02-strategies/options-volatility/dynamic-hedging-shadow-greeks-and-rv-estimators.md) · [期权定仓、情景尾部对冲与保险成本包络](kb/02-strategies/options-volatility/option-sizing-tail-hedge-and-hedging-cost.md) · [期权相对价值交易台闭环：跨截面 VRP 漏斗、非线性定仓与机构流拥挤边界](kb/02-strategies/options-volatility/relative-value-vol-trading-desk-workflow-and-sizing.md) · [期权到现货的信息扩散：平价偏离（IV Spread）、波动率偏斜（Smirk）与 O/S 成交量比](kb/02-strategies/options-volatility/option-to-stock-information-diffusion.md)

### 7.3 实盘清算、实时风险引擎与必读尸检
- [期权实盘清算与爆仓防坑：OCC 自动行权、除息提前指派、Pin Risk、AM/PM 结算与 Box Spread](kb/04-execution-microstructure/options-exercise-assignment-pin-risk-and-settlement.md) · [期权无套利平价深水区：Conversion/Reversal、Jelly Roll、除息提前行权博弈与 Box Spread 融资](kb/02-strategies/options-volatility/options-parity-conversion-jelly-roll-dividend-play-and-box-financing.md)
- [盘中实时组合风险引擎：双速增量 Greeks、二维压力网格与自动去杠杆防振荡](kb/06-research-systems/realtime-portfolio-risk-greeks-and-stress-streaming.md) · [VaR 的次可加性缺陷、条件风险价值 CVaR/ES 与压力测试框架](kb/05-risk-portfolio/var-cvar-and-stress-testing.md)
- [案例尸检：2018 波动率末日 XIV 归零（做空波动率反身性踩踏与清算条款）](kb/07-postmortems-cases/case-volmageddon-xiv-2018.md) · [案例尸检：2014 一篮子期权杠杆与税务监管红线（美国参议院 PSI 调查报告）](kb/07-postmortems-cases/case-basket-options-tax-leverage-2014.md)

---

<a id="track-8-crypto-defi-prediction"></a>
## 路线 8：加密量化、链上套利与预测市场（Crypto, DeFi & Prediction Markets）

**解决的核心问题**：把握个人与小团队最具容量优势的 7×24 新兴市场结构缝隙，同时建立对永续引擎黑盒、交易所对手方违约与链上安全红线的硬防御。

### 8.1 永续合约机制、费率与对手方审计
- [永续合约引擎黑盒：资金费率、标记价算法、清算瀑布与 ADL 机制对比](kb/04-execution-microstructure/perp-funding-mark-algorithm-design-and-adl.md) · [永续合约标记价触发止损的双刃剑：EMA 滞后穿仓、指数成分钳位与触发源切换](kb/04-execution-microstructure/perp-mark-price-stop-loss-lag-overshoot-and-trigger-selection.md) · [HIP-3 第三方部署永续 DEX：质押罚没、预言机硬钳位与 Backstop / ADL 流动性风险](kb/04-execution-microstructure/builder-deployed-perp-dex-hip3-oracle-and-liquidity-risks.md)
- [永续合约无套利定价与 RMA 收敛收益（随机到期 + 钳位资金费）](kb/02-strategies/crypto/perpetual-futures-no-arbitrage-pricing-and-rma.md)
- [CEX 交易费率优化与交易对选择策略](kb/04-execution-microstructure/cex-fees-and-symbol-selection.md)
- [交易所真实度审计（Vol/PoR 与 OI/PoR）与对手方冻结回滚风险](kb/04-execution-microstructure/exchange-por-forensics-and-counterparty-clawback.md) · [加密做市商借币期权协议（Token Loan + Call Option）与低流通控盘足迹](kb/04-execution-microstructure/mm-token-loan-call-option-and-operator-terms.md)

### 8.2 CEX 与 Perp DEX 核心策略族
- [资金费率套息 / 期现基差（Cash-and-Carry）](kb/02-strategies/crypto/funding-rate-basis.md) · [跨交易所资金费率套利与跨所保证金/强平错配风险](kb/02-strategies/crypto/crypto-cross-exchange-funding-arb.md) · [山寨与盘前永续套利反猎杀：负费率借币逼空、指数硬钳位、ADL 兑现与退出队列错配](kb/02-strategies/crypto/crypto-altcoin-arb-traps-and-negative-funding-squeeze.md) · [Boros 资金费率利率空间：三腿/四腿到期净额、计费起点与保证金错配](kb/02-strategies/crypto/boros-funding-rate-spread-hedging.md)
- [加密货币趋势跟踪](kb/02-strategies/crypto/crypto-trend-following.md) · [趋势策略的非价格正交条件化：资金费率拥挤度、跨资产龙头约束与多空非对称风控](kb/02-strategies/crypto/trend-conditioning-funding-crowding-and-asymmetric-risk.md) · [加密因子（规模、动量）](kb/02-strategies/crypto/crypto-cross-sectional-factors.md) · [面向 CEX 中低频研究的加密因子层设计](kb/06-research-systems/crypto-factor-layer.md) · [APFF 多品种永续自适应因子工厂：预算保留、双重成本考核与订单对账](kb/02-strategies/crypto/apff-adaptive-perpetual-factor-factory.md) · [加密永续 Stat Arb 特征、IC 衰减与信号合成](kb/02-strategies/crypto/crypto-stat-arb-features-ic-decay-and-combination.md) · [24h Roll-Out 显示窗口效应：可预测的机械涨跌幅移出与注意力冲击](kb/02-strategies/crypto/24h-rollout-display-window-effect.md)
- [加密永续合约强平瀑布与去杠杆后流动性反弹](kb/02-strategies/crypto/crypto-liquidation-cascade-reversal.md) · [加密原生事件驱动：断崖解锁实证、永续下架清算与协议费用开关重估](kb/02-strategies/crypto/crypto-token-unlocks-delistings-governance.md) · [交易所新币上线高估值衰减与做空结构性风险](kb/02-strategies/crypto/crypto-new-listing-momentum-and-short.md) · [Upbit KRW 上币公告后的 Binance 永续首阴做空：控制组、25% 止损上限与资金费成本](kb/02-strategies/crypto/upbit-krw-listing-pump-fade-short.md)
- [加密新闻事件交易：极速延迟链路、一手源核验与做市商反制博弈](kb/02-strategies/crypto/crypto-news-trading-latency-and-mm-defense.md) · [美股与 RWA 永续合约微结构：周末预言机断供、资金费上限与跨市基差套利](kb/02-strategies/crypto/crypto-rwa-stock-perp-weekend-oracle-and-arb.md)
- [Perp DEX 机制套利、RFQ/OLP 国库做市与积分挖矿磨损会计](kb/02-strategies/crypto/crypto-perp-dex-mechanism-arb-and-points-ev.md) · [网格交易与马丁格尔的数学本质：短伽马收益结构与单边破产条件](kb/02-strategies/crypto/crypto-grid-trading.md)
- [币安事件合约：对手方结构、AI 波浪纠偏框架与 0.8 赔率盈亏平衡](kb/02-strategies/crypto/binance-event-contracts-ai-elliott-wave-framework.md)

### 8.3 链上 DeFi 与预测市场套利
- [集中流动性 AMM、再平衡损失 LVR 与 JIT 流动性博弈](kb/04-execution-microstructure/uniswap-v3-lvr-and-jit.md) · [提议者-构建者分离 PBS、私有 RPC 与 DEX-CEX 套利机制](kb/04-execution-microstructure/mev-pbs-and-orderflow-protection.md) · [链上 MEV 供应链、订单流拍卖与扩容边界：从 PBS 四拍卖到 spam 税与并行构建](kb/04-execution-microstructure/mev-supply-chain-ofa-and-scaling-limits.md) · [链上排序隐私与延迟极限：FCFS 抢跑延迟下界、FHE 盲套利与 TEE 区块构建](kb/04-execution-microstructure/onchain-ordering-fcfs-fhe-tee.md) · [链上 backrun 竞争与 1inch 限价单接流：从抢区块到做被成交方](kb/04-execution-microstructure/onchain-backrun-and-1inch-limit-order-arbitrage.md) · [DeFi 借贷协议微结构：拐点与自适应利率曲线、清算激励、递归循环贷与坏账螺旋](kb/04-execution-microstructure/defi-lending-microstructure-irm-liquidations-looping-and-bad-debt.md) · [Uniswap TokenJar / Firepit 与 X Layer 衰减阈值：协议费公开账本的固定行权价套利](kb/04-execution-microstructure/uniswap-tokenjar-firepit-and-decaying-threshold-auction.md)
- [链上数据与 PIT 实证边界](kb/04-execution-microstructure/onchain-data.md) · [链上交易基础设施防坑手册：授权钓鱼、稳定币脱锚/冻结、预言机、L2 排序器与跨链桥风险](kb/04-execution-microstructure/onchain-wallet-stablecoin-oracle-and-bridge-risks.md)
- [预测市场微结构与错价套利](kb/04-execution-microstructure/prediction-markets.md) · [预测市场全品类策略图谱：跨市场定价公式、微观实证基准与证伪矩阵](kb/02-strategies/market-microstructure/prediction-market-category-strategies-and-pricing.md)
- [预测市场 CLOB 做市：三资产库存、A-S/Logit 改造与开源审计](kb/02-strategies/market-microstructure/prediction-market-clob-market-making.md) · [组合预测市场套利：边际多面体、Bregman 投影与 Polymarket 链上实证纠偏](kb/04-execution-microstructure/combinatorial-prediction-market-arbitrage.md) · [Polymarket 套利实战：NegRisk 多结局荷兰账本、py-clob-client 下单签名陷阱与跨平台 / UMA 预言机风险](kb/04-execution-microstructure/polymarket-arbitrage-negrisk-and-oracle-risk.md) · [Polymarket 历史订单簿归档数据层：V1–V3.1 语料分级、9 大统计陷阱与回放边界](kb/06-research-systems/polymarket-orderbook-archive-data-layer-and-nine-traps.md) · [Polymarket 5 分钟 BTC 结算微结构：Chainlink 60 秒 TWAP、Binance 基差与最后 60 秒 Brier 反转](kb/04-execution-microstructure/polymarket-5m-btc-settlement-chainlink-twap-vs-binance.md)

### 8.4 开源框架、资金生死纪律与必读尸检
- [加密开源执行框架对比：Freqtrade 方向性 CTA vs Hummingbot 做市与套利](kb/06-research-systems/hummingbot-and-freqtrade-comparison.md) · [Passivbot 架构审计：Rust 核心 DCA 机器人、动态间距、unstuck 认亏与回测真实度边界](kb/06-research-systems/passivbot-architecture.md) · [NautilusTrader 架构评析：Rust 核心 + Python 绑定与回测实盘同构设计](kb/06-research-systems/nautilus-trader-architecture.md)
- [资金体量分层进化：杠杆递减阶梯、市场容量迁移与跟单逆向选择](kb/05-risk-portfolio/capital-tier-leverage-ladder-and-venue-migration.md) · [盈利提现纪律与场外本金隔离：反复利归零与交易所余额红线](kb/05-risk-portfolio/profit-withdrawal-and-off-exchange-reserve.md)
- [案例尸检：加密 3/12 与 5/19 连环清算（宕机、API 限频与跨所脱锚下的风控失效）](kb/07-postmortems-cases/case-crypto-312-and-519-cascades.md) · [案例尸检：FTX 2022 暴雷（中性套利策略的交易所对手方风险与资金分散纪律）](kb/07-postmortems-cases/case-ftx-2022-counterparty-risk.md) · [案例尸检：LUNA/UST 死亡螺旋（算法稳定币套利失效与链上预言机延迟教训）](kb/07-postmortems-cases/case-defi-luna-ust-depeg-2022.md) · [2025 加密永续引擎双尸检：JELLY 预言机围猎 HLP 与 10·11 USDe 抵押品级联](kb/07-postmortems-cases/case-2025-jelly-oracle-and-usde-collateral-cascade.md) · [案例拆解：Nefedov (2026) 加密因子夏普幻觉、消融阶梯与容量冲击](kb/07-postmortems-cases/case-nefedov-2026-illusory-sharpe.md) · [案例尸检：链上聪明钱跟单 OOS 审计——4,721 笔样本、刷量清洗与 3 天新系统](kb/07-postmortems-cases/case-onchain-smart-money-copy-trading-oos-audit.md) · [案例尸检：Drift V1 废弃退款金库被抽空（2026，状态不变量破缺与退役入口盲区）](kb/07-postmortems-cases/case-drift-v1-abandoned-refund-vault-2026.md)

---

<a id="track-9-fixed-income-rates"></a>
## 路线 9：固定收益、利率曲线与信用相对价值（Fixed Income, Rates & Credit RV）

**解决的核心问题**：围绕久期/关键利率久期（DV01/KRD）、回购融资与交付期权构建可对账的现金流账本，剥离高杠杆基差与非平行扭曲下的隐蔽风险。

- **风险度量底座**：[固收与利率组合风险单位：DV01、关键利率久期（KRD）与凸性残差](kb/05-risk-portfolio/fixed-income-risk-units-dv01-krd-convexity.md) · [主经纪商（PB）融资与组合保证金架构：Reg T / OCC TIMS / CME SPAN 2、140% 再抵押红线与 Equity TRS](kb/05-risk-portfolio/prime-brokerage-portfolio-margin-tims-span-rehypothecation-and-trs.md) · [OCC STANS 折现曲线修正：SPX 盒式利率、深度实值期权定价与清算保证金](kb/05-risk-portfolio/occ-stans-discount-curve-and-option-margin.md)
- **国债、互换与基差套利**：[国债收益率曲线量化：NS/NSS 拟合、PCA 蝶式与 Repo Specialness](kb/02-strategies/fixed-income/treasury-yield-curve-pca-butterflies-and-repo-specialness.md) · [国债现券-期货基差与资金套利（CTD、IRR 与杠杆基差交易）](kb/02-strategies/multi-asset/treasury-cash-futures-basis-and-fi-arbitrage.md) · [利率互换多曲线、负互换利差、TIPS 通胀错价与 Swaption 波动率立方体](kb/02-strategies/fixed-income/irs-multicurve-ois-negative-swap-spreads-and-tips-inflation.md) · [美国国债一级拍卖：Concession、Tail 与 Treasury Buyback 项目](kb/02-strategies/fixed-income/us-treasury-auctions-concession-tails-and-buybacks.md)
- **信用债与抵押支持证券**：[公司债横截面因子、CDS 负基差套利与 TRACE 场外执行微结构](kb/02-strategies/fixed-income/corporate-bond-factors-cds-negative-basis-and-otc-execution.md) · [Fallen Angels：评级迁移强制卖出与 ETF 实现](kb/02-strategies/fixed-income/fallen-angels-hy-forced-selling-and-etf-implementation.md) · [Agency MBS 量化：负凸性、提前偿付 OAS、UMBS TBA 与 Dollar Roll 融资](kb/02-strategies/fixed-income/agency-mbs-negative-convexity-prepayment-oas-and-tba-rolls.md) · [跨资产信息扩散：股债动量溢出、CDS 领先股票与资本结构传导](kb/02-strategies/multi-asset/credit-to-equity-and-cross-asset-spillovers.md)
- **必读固收尸检**：[案例尸检：LTCM 1998（高杠杆收敛套利遭遇相关性趋 1 与流动性枯竭）](kb/07-postmortems-cases/case-ltcm-1998.md) · [案例尸检：2022 英国 LDI 与金边债危机（久期杠杆、保证金螺旋与临时购债）](kb/07-postmortems-cases/case-ldi-gilt-crisis-2022.md)

---

## 跨流派通用必查清单（每次上线前过一遍）

- **统一语言**：[术语表](kb/01-foundations/glossary.md)
- **研究与挑刺**：[平台无关的量化策略 7 步研究流水线](kb/08-agent-workflows/quant-research-pipeline.md) · [量化策略与回测的独立挑刺审查清单（Skeptic Review）](kb/08-agent-workflows/hostile-quant-review-checklist.md) · [策略搜索目标函数套利、投研第二大脑与标的池变更账本](kb/08-agent-workflows/strategy-search-objective-gaming-and-audit-trail.md) · [实盘信号复盘与交易日志归因模板](kb/08-agent-workflows/signal-postmortem-and-journal.md)
- **实盘制度与税务**：[美股账户、结算、保证金与熔断制度实务：T+1、PDT 改革、LULD 与洗售陷阱](kb/04-execution-microstructure/us-equities-account-margin-settlement-and-luld-rules.md) · [税务批次（Tax Lots）、成本基础与券商年结对账规范](kb/04-execution-microstructure/tax-lots-cost-basis-and-broker-reconciliation.md)
