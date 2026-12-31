# 更新日志（Changelog）

面向人类读者的精简版本动态：只记录每次更新**新增了什么卡、优化了什么卡、合并了什么卡，以及架构与工具变更**。完整工程审计流水见 [LOG.md](LOG.md)。

## Unreleased · 2026-12-31（505 篇）

- **新增（工具链）**：`kb_capsules.json` v0（505 条触发路由胶囊，38 项封闭 `trigger_tags` 词表，`kb.py build` 确定性生成 + `lint --strict` 硬校验；`SCHEMA.md §1.1` 与模板新增可选 `capsule:` 块；`llms.txt` Entry Points 首推外部 Agent 优先入口）。

- **新增（1 篇）**：`bt-phantom-fills-and-execution-model-bias`（`arXiv:2612.42444v1`：CME MBO 改价吃单事件序造成的幽灵成交、`HftBacktest` L3 FIFO 99.94% 对拍、四种撮合假设 0.41 tick 跨度、L2 队列近似 0.03 tick 偏差与上线前诊断清单）。

## Unreleased · 2026-12-29（504 篇）

- **新增（2 篇，Item 412 P2 组 4–5 收官）**：`case-ctrend-audit-and-crypto-liquidation-fragility`（CTREND *JFQA 2025* 代码级审计与 `INNBCL` 边界、Garcia Seuma 清算瀑布 Kyle 冲击与次临界分支比）；`strat-crypto-basis-shift-equity-perps-and-covered-call-vrp`（Talos 基差迁往股权永续、BIS 保证金强平与 Anchorage BTC 备兑白皮书）。
- **新增（3 篇，Item 412 P1 组 1–3）**：`exec-crypto-spot-etf-fixing-weekend-spillover-and-dual-options`（现货 ETF 定盘/周末溢出/IBIT vs Deribit 偏度三阶段/`ETHB`）；`sys-statistical-jump-model-vs-hmm-and-bocpd`（Jump Model vs HMM/BOCPD 血缘厘清与 2024 *JAM* / 2025 *AOR* 全文表）；`ind-crypto-inverse-leverage-mixed-vol-and-kase-devstop`（加密反向杠杆正反实证、Carver 70/30 vs 65/35 混合波动率口径、Kase DevStop 与双滤波换手偏差）。

## Unreleased · 2026-12-28（499 篇）

- **新增（2 篇）**：`sys-point72-csp-reactive-dag-architecture`（`Point72/csp@379b2ed` 反应式流式 DAG 回测/实盘同构与 `PushGroup` 栅栏同步）；`sys-finos-perspective-wasm-arrow-engine-audit`（`FINOS/Perspective` WASM + Apache Arrow 透视引擎与官方包 `~3.21–5.36 MiB` `gzip-9` 实测红线）。
- **新增（1 篇）+ 增补（1 篇）**：新建 `risk-missing-best-days-clustering-and-concentration-skew`（Estrada 2008、JPM 2026 聚簇、Seyhun 1994 对称剔除与 Bessembinder 2018 正偏度集中）；增补 `strat-williams-bailout-nr7-and-stochastic-audit` §2.1（低乖离+`NR7/Inside Day` 突破组合公开空白及邻近文献勘误）。
- **新增（1 篇）+ 增补（1 篇）**：新建 `strat-williams-bailout-nr7-and-stochastic-audit`（Williams Smash Day/Oops/Bailout 目录核验、Crabel 无条件 ORB 1923–2025 毛夏普衰减至 2010s `0.91`、`NR7`/Squeeze/VCP 自由度阶梯与快慢随机共振空白）；增补 `strat-parabolic-short-exhaustion`（借券/Reg SHO/LULD/永续 Carry 约束与“首阴做空”公开空白）。
- **新增（2 篇，Item 289 方向 4 & 5 收口）**：`risk-threshold-vs-calendar-rebalancing-and-optimal-no-trade-band`（Leland 立方根带宽、Sun–Fan–Chen–Schouwenaars–Albota 2006 DP 表与 Vanguard 三代口径区分）；`strat-crypto-short-horizon-rotation-and-hysteresis-banding`（双阈值滞回 banding 与短周期加密横截面动量扣费实证边界）。
- **新增（3 篇）**：`risk-carver-dynamic-integer-optimisation-and-te-buffering`（贪心整数仓位优化、跟踪误差缓冲与 `0.125/max_pos²` 离散惩罚）；`risk-carver-handcrafting-portfolio-weights`（手工分层聚类配权两版源码对照）；`strat-carver-afts-orthogonal-rules-and-cost-gating`（Carver 2023 非趋势正交规则谱系与 `BITCOIN` vs `SP500_micro` 成本淘汰实证）。

## Unreleased · 2026-12-27（490 篇）

- **新增（1 篇）**：`risk-lifecycle-investing-temporal-diversification-and-sequence-risk`（Ayres & Nalebuff 生命周期动态杠杆与时间分散、三档借贷利差反证及退休序列风险边界）。

## Unreleased · 2026-12-25（489 篇）

- **新增（1 篇）**：`ind-tradingview-top-scripts-source-audit`（TradingView 头部开源指标源码级审计：Lorentzian v2 伪 k-NN 与 `maxBarsBack` 边界、LuxAlgo SMC `lookahead_on` 混写与删块、LazyBear `SQZMOM_LB`/`WT_LB`、UT Bot、VuManChu `f_rsimfi` 无成交量实锤、AlgoAlpha 及 PineCoders 无重绘与 DSP 原语）。
- **优化（核回归口径澄清）**：`ind-kernel-regression-and-knn-indicators`（明确区分 LuxAlgo 居中重绘 NW 与 jdehorty 单侧因果短窗 FIR 核）。

- **新增（2 篇）**：`strat-gold-efp-sge-basis-and-arbitrage-boundaries`（COMEX–LBMA EFP 物理上限与 2025 关税冲击、SGE 配额溢价/折价与 FX 敞口、零售 CFD 延迟套利监管禁令）；`risk-narrow-stop-swing-sizing-and-post-windfall-deceleration`（美股动量波段流派与 USIC 双重幸存者漏斗、窄止损跳空穿损左尾表、次线性复利“大赚后主动减速”与 Wyckoff UTAD 反追高过滤）。
- **优化（KAMA 死区过滤与多资产对照）**：`ind-adaptive-moving-averages`（§4 `AMAF` 一阶变化标准差滞回过滤、零成本 vs 含成本换手拖累对照、Khan 2026 ER 门控失效）。
- **优化（订单流微结构 3 项一手实证缺口增补，3 张主卡）**：`ind-cvd-and-order-flow-delta`（Silantyev 2019、Doan & Vo 2025 小时级失衡快速衰减、SSRN 5020002 / 6993378 与 ΔOI 三元文献空白）、`ind-volume-profile-and-footprint-microstructure`（OFI 包含关系 + ES/NQ 足迹图四形态预注册全 Null 实证 + 分档合并伪“未完成拍卖”）、`strat-crypto-liquidation-cascade-reversal`（Hawkes BTC `~1m` 回归 vs 异质毒性、Mark Price `140s` 延后不阻止与 `55` 分钟恢复、两阶段深度萎缩 `66%–79%`）。

- **优化（定向补强：极端高波锁利 / ADX 滞后失效 / 预测市场链上与谢林点，5 张存量卡）**：`ind-parabolic-sar-and-chandelier-exit`（Le Beau 分段收紧 + Fonseca 2026 棘轮引理 + Viaggi 2026 `0.38 ATR` 噪声地板 + Dolvin & Foltice 2023）、`ind-adx-dmi-and-trend-efficiency`（Formiq 2026 `1,596` 次回测 / `1,348` 次对比随机删单对照与 BTC 4H ADX 悬崖）、`risk-adaptive-breakeven-time-decay-and-tagged-exits`（互链）、`strat-prediction-market-category-strategies-and-pricing`（Galaxy 2026 2.9M 钱包净亏 `$338.9M`、Polytrading 5,900 钱包集中度、Milgrom & Stokey 1982）、`exec-polymarket-arbitrage-negrisk-uma`（矿产 `$7M` 与西装 `$237M` 两宗 UMA 争议案例）。

## Unreleased · 2026-12-24（486 篇）

- **新增（波段出场与单仓状态机定向采矿第一波，1 卡）**：
  - `risk-adaptive-breakeven-time-decay-and-tagged-exits`：波动率归一化 R 倍数保本与杠杆多空非对称换算、`FixedRiskRewardLoss.py` 分母 Bug 警示、Zambelli (2016) 贝叶斯回撤分布追踪止损、ATR 级联时间衰减出场与多模式 `enter_tag` 单仓状态机协同。

## Unreleased · 2026-12-22（485 篇）

- **新增（`Trader-Archives` 开源归档精选蒸馏：套利反猎杀，1 卡）**：
  - `strat-crypto-altcoin-arb-traps-and-negative-funding-squeeze`：梳理低流通山寨与盘前永续的 4 类反杀结构（负费率借币逼空、指数硬钳位锁死、盘前单机盘 ADL 兑现、循环贷退出队列与分账孤立强平）及 6 条可执行准入门禁。
- **优化（2 张存量卡增补 + 3 处互链）**：`strat-crypto-rwa-stock-perp-weekend-oracle-and-arb`（§5.5 大宗永续换月 Rollover 漂移与资金费盈亏平衡）、`strat-turtle-donchian-breakout`（非线性逆 ATR 压缩期仓位缩放与跳空放大警告）；`strat-crypto-cross-exchange-funding-arb`、`exec-perp-funding-mark-algorithm-design-and-adl`、`sys-multi-strategy-virtual-subaccounts-attribution-and-internal-netting` 补互链。

- **新增（Gemini 公域槽 4 补跑：交易所/监管规则变更，1 卡）**：
  - `risk-occ-stans-discount-curve-and-option-margin`：OCC STANS 折现曲线增补 SPX 盒式利率（2026-08-03 批准），盒式利率高于 SOFR 约 20–40 bp，典型日总清算保证金约降 1.41 亿美元（0.27%）。
- **优化（6 张存量卡合入/互链）**：`exec-us-equities-account-margin-settlement-and-luld-rules`（FINRA Notice 26-10/26-11 日内保证金 IML/IMD 机制）、`strat-short-interest`（SEC S7-2026-43 拟撤销 Form SHO）、`strat-crypto-rwa-stock-perp-weekend-oracle-and-arb`（CME 24/7 小型黄金/WTI/白银合约、Bybit 移仓 API、Binance 美股 API）、`strat-spx-0dte-microstructure-and-dealer-hedging-flows`（Cboe Q3 2026：0DTE 占指数期权 56%）、`exec-prediction-markets`（Hyperliquid HIP-4）、`bt-engine-realism-pitfalls`（RQAlpha 6.3.0 部分成交口径，开源版 opt-in）。

- **新增（Gemini 公域高价值波次：买方机构 / 学术前沿 / 聚合雷达 / 开源工程，6 卡）**：
  - `strat-iv-surface-gaussian-field-theory`：IV 曲面二维高斯场论，5 参数局部算符复现 153 节点 11,628 对相关（除天然气外典型误差 1.3%、14 标的均值 1.5%）。
  - `strat-option-replication-price-impact-fixed-point`：含价格冲击的期权复制固定点与非线性 PDE，校准近到期 SPY 解释 85% 平值买卖价差。
  - `case-ai-momentum-crash-july-2026`：2026 年 7 月 AI 拥挤动量崩盘，Barra 动量 +18.0%→−28.9%，聚合约束失效于 CSI 500 成分集中度。
  - `sys-equity-anomaly-capacity-and-partial-adjustment`：35 个美股异象可移植容量（中位 \$1.53B），部分调仓 τ<1 提升 13×–107×。
  - `exec-anomaly-crowding-market-quality`：153 个异象暴露 +1 SD 价差走阔 13%–14%、日内波动 +26%–27%、逆向选择 +13%。
  - `sys-live-oms-reconciliation-races-stale-state`：LEAN #10372/#10298、NautilusTrader #5512、Hummingbot #8524、Passivbot #2413 等实盘对账竞态。
- **优化（18 张存量卡合入/互链）**：`strat-crypto-rwa-stock-perp-weekend-oracle-and-arb`（股息原子测度障碍 arXiv:2610.22839）、`strat-option-to-stock-information-diffusion`（IV 曲面 CNN，AQR JOIM）、`strat-deep-momentum-changepoint-and-network-momentum`（端到端可微夏普 arXiv:2607.00475）、`sys-deep-lob-and-transformer-microstructure`（L3 订单流基础模型 LoRA）、`sys-multi-manager-pod-shop-vs-single-book-architecture` 与 `strat-cta-schools-pure-trend-vs-diversified-and-alternative-markets`（CFM 2026-11 止损级联）、`risk-volatility-drag-and-leverage-decay` 与 `risk-cluster-risk-parity-letf-reversion-and-shared-margin-concurrency`（Murray–Sammon + Quantpedia 做空 LETF 借券费）、`bt-regime-detection-and-structural-breaks`（分段线性体制识别证伪）、`strat-spx-0dte-microstructure-and-dealer-hedging-flows`（Skellam 观察池）、`exec-onchain-data` 与 `case-falsification-log`（BTC 巨鲸预注册 ML 证伪）、`sys-alternative-data-and-nlp-sentiment`（加密恐慌贪婪指数证伪）、`sys-hftbacktest-architecture`（#345/#333）、`bt-vectorbt-simulation-assumptions`（#947/#934）、`sys-lean-engine-architecture`（#10372/#10298）、`sys-nautilus-trader-architecture`（#5512）、`sys-hummingbot-and-freqtrade-comparison`（#8524/#13814/#13576）、`sys-passivbot-architecture`（v9.0.0 / PR #2413）、`sys-trading-infrastructure-opsec-secrets-and-supply-chain`（orjson 钉死）。

- **新增（Grok 扫描 X 热门量化长文波次，6 卡）**：
  - `strat-fundamental-volatility`：14 项财报输入波动 FVOL，月均 0.93%（t=4.09）、8 季度持续，控制 IVOL 后仍显著（未计成本）。
  - `strat-ivol-size-decomposition-and-borrow-costs`：IVOL 异象按市值四组拆解，只活在微盘；半价差成本与 7.8% 借券费吃光净收益。
  - `strat-kapm-kolmogorov-arnold-factor-zoo`：Kolmogorov–Arnold 两层资产定价模型，152 个异象特征压成 8/3 个合成因子，VW 年化 20.19%。
  - `strat-truncated-kurtosis-swaps-tail-risk`：截断峰度互换与 Tail Risk Factor（SSRN 7771784，摘要级核验，全文 403 未打开）。
  - `exec-proportional-portfolio-adjustment-price-impact`：按持仓百分比调仓的价格乘数，大小盘价格乘数相近（SSRN 7721058）。
  - `sys-self-driving-portfolio-agentic-asset-management`：IPS 约束的 44 代理战略资产配置流水线（arXiv 2604.02279 / FAJ 2026，单次示例运行）。
- **优化（8 张存量卡合入）**：`bt-overfitting-six-layer-audit`（SSRN 7730618 与 Moskvina–Schmidt 唯一性）、`strat-low-volatility`（Noax 2026 IVOL 市值分层与成本）、`strat-index-cash-futures-adr-dlc-and-intraday-statarb-epps-effect`（双 ES 合约反推 SPX）、`case-momentum-crash-2009`（1927–2026-10 波动率缩放样本外）、`sys-data-sources-and-brokers`（Binance Vision 165 个下架永续与 5 分钟 metrics 列）、`strat-fx-carry`（Fan & Liu 2026 FLB）、`strat-crypto-rwa-stock-perp-weekend-oracle-and-arb`（glassnode TradFi 永续持仓/换手）。
- **新增（加密合约多空比与主动买盘定位因子）**：`ind-crypto-positioning-and-taker-flow-factors`（Binance 官方四大端点口径与 30 天保留窗、Top 20% 非巨鲸警示、正 Rank IC 遇空头右尾逼空深度亏损合成算例，隔离作者自报未独立复现业绩）
- **优化（Pine v6 打分/止损审计坑点）**：`bt-tradingview-pinescript-backtest-and-repaint-pitfalls` 增补 `na(relVol)`、`timeframe.in_seconds()` 周期守卫与 `tStop` 未更新 3 条排雷（标明上游仓 404）

- **新增（X 关键词波次：币安事件合约 / 5 分钟 BTC 结算 / LLM Kyle 响应规则，3 卡）**：
  - `strat-binance-event-contracts-ai-elliott-wave-framework`：币安事件合约官方机制（10 分钟–1 日到期、无 API、每日亏损上限 10,000 USDT）、从业者 AI 数浪+RSI 框架、0.8 赔率盈亏平衡 55.6%。
  - `exec-polymarket-5m-btc-settlement-chainlink-twap`：Polymarket 5m BTC 改用 Chainlink 60 秒 TWAP 结算、最后 60 秒 Brier 反转、未调基差方向不一致率 17.63%→调整后 1.80%、99¢ 尾盘赔率。
  - `sys-llm-informed-trader-kyle-response-rule`：LLM 在 Kyle (1985) 中误判自身价格冲击（1/5–1/3 订单超 5 倍优势），补一句做市商响应规则可修复。
- **优化（7 张存量卡合入/互链）**：`ind-elliott-wave-and-fibonacci-empirical-falsification`（AI 数浪从业者应用）、`exec-polymarket-arbitrage-negrisk-uma`（2026-11 结算源切换与 5m 微结构）、`exec-prediction-markets`、`strat-prediction-market-category-strategies-and-pricing`（互链）、`sys-multi-agent-llm-trading-frameworks-tradingagents-finrobot`（TradingTeam arXiv:2612.23566）、`bt-llm-backtest-temporal-contamination-and-pit-evaluation`（Trading-R1 评估协议 arXiv:2612.17389）、`sys-ai-agent-quant-boundaries`（互链）。

## 2026-12-21（467 篇）

- **新增（交易方向分类基础卡）**：`ind-trade-direction-classification-lee-ready-tick-bvc`（Lee–Ready / Tick Rule / BVC 口径、CPS 2015 排序、交易所原生 taker 字段校验与 CVD/Footprint/VPIN 污染审计）
- **加厚（5 张实战核心旗舰薄卡 → 148–173 行）**：`bt-trade-loss-forensics` · `exec-maker-first-and-adverse-selection` · `exec-vpin-and-order-flow-toxicity`（补 Andersen–Bondarenko 2014 争鸣） · `risk-var-cvar-and-stress-testing`（修正 Fissler–Ziegel 2016 联合可引出归因） · `sys-crypto-factor-layer`（补 Schmeling 2026 Crypto Carry 与动态资金费契约）
- **优化（4 组 X 私域实战补丁）**：CVD 平方根假吸收替代机制、Kalshi 2026-07-07 官方费率表（含 3 回合 27% 算例）、UMA 争议风控提示与做市亏损速率熔断状态机

- **新增（Drift V1 废弃退款金库尸检）**：`case-drift-v1-abandoned-refund-vault-2026`（Grok Build `grok-4.7` 筛查 11 条 X 线索放行 1 新建 + 1 并入；结合 Solana 主网 RPC 直查确认 `authority` 非 null 与金库余额近归零，补退役合约会计守恒与遗留资金清单）
- **优化与去重（A 股 PIT 四路前视反例）**：`bt-ashare-pit-slow-variables-industry-and-universe-pitfalls` 合入 `AlphaPilotHQ/apilot` 四路对照与三条隐藏缺陷，`bt-point-in-time-and-corporate-actions` 改为准确短指针并修正 10.96 年 `34.6%` vs `26×` 自洽性误判

- **新增（Metric.xyz PropAMM 主动池与 LP 经济学）**：`exec-metric-xyz-propamm-markout-lp-economics`（X 18 条精选波次：11 条已在库、#15 拼盘跳过；本卡拆解官方文档机制与 10s markout 毒性快照（区分上线 42 天/近四周/本样本口径））
- **优化与合入（5 张验证与策略卡）**：用 `arXiv:2611.18934v1` 一手 91 篇审计升级 LLM 成本统计，并入 Citadel GQS 记忆召回探针、Man AHL AlphaTrend 校准、海龟加密广度/资金费、Rank IC 正但空头右尾爆亏及跨币种 4H 块自助压测
- **新增（伽马入门、趋势 vs 期权凸性与中国期权对冲实证三卡）**：`found-gamma-positive-negative-primer` · `strat-trend-following-vs-options-gamma-convexity` · `strat-china-options-gamma-scalping-and-dealer-hedging`（伽马专题 #14–#25：厘清三层语义、纳入 F&H/Merton/Man 1M vs 3M 周期与兴证 Theta 三数并列勘误）
- **优化与合入（3 张 GEX/0DTE/波动率曲面卡）**：补齐 SqueezeMetrics 四假设、QuantDaddy 24 年正负 GEX（含负 GEX 均值更高反直觉提示）、Cboe `0.04%–0.17%` 反面证据、同期 ES 换算对照与 Buis et al. (2024) 常态/压力不对称模拟
- **新增（国内商品期货趋势实证、信号等价性与 ML 趋势三卡）**：`strat-china-commodity-futures-trend-empirical` · `strat-trend-signal-equivalence-and-signature-plots` · `strat-deep-momentum-changepoint-and-network-momentum`（CTA 缺口 #1–#13：补齐 JFM 摘要锚点与天风/中金 `secondary` 实证、Levine–Pedersen 线性等价性及 Oxford-Man 三篇 1–3bp 成本审计）
- **优化与合入（3 张 CTA 存量卡）**：`trend-following-convexity-variance-and-signal-saturation` 合入 Sepp & Lucic (2026) 闭式夏普/白噪声偏度与 Carver/Aspect 偏度周期依赖；`cta-schools` 并列 Quantica (2025Q1) 容量研究；`cta-industry-landscape` 增补 GestaltU 费率估算预览与边界
- **新增（股息率、总派息率与股东回报率）**：`strat-dividend-payout-and-shareholder-yield`（覆盖三种派息口径、SEC Rule 10b-18、财税〔2012〕85 号与〔2015〕101 号分段税率及高股息陷阱，互链 8 张存量卡）
- **加厚（8 张 `01-foundations` 基础卡，71–79 行 → ~145–155 行）**：补齐协整、EVT/Copula、Kalman、GARCH/HAR-RV（对齐 Corsi 2009 开方口径）、Hurst/VR、三栏位元标签（修正 $p^*<0.5$ 仓位映射）、OU 半衰期与分数阶差分（修复空断言并实证截断泄漏假平稳）的精确公式、边界与可运行纯 `numpy` 脚本

- **新增（因子动量、分析师修正、PS 流动性、净发行留出期、ML 成本放置、月内动量与分层宏观 ML 共 7 卡）**：`strat-factor-momentum-and-timing-rulers` · `strat-analyst-estimate-revisions` · `strat-liquidity-risk-pastor-stambaugh` · `strat-net-share-issuance-and-preregistered-holdout` · `risk-ml-portfolio-trading-cost-placement` · `strat-intramonth-momentum-cycle` · `sys-hierarchical-ml-global-macro`（Grok Build 投喂 #4–#12，含 Wharton 2025 原始数据复算、FidetoLabs 8 篇留出期全景与双轨盲审 P0/P1 修复；#1–#3 已在 `add39ee` 合入）
- **优化与合入（14 张存量卡）**：`strat-value-and-momentum-everywhere` 新增信号层 Separate Sleeves vs 混合排名对比（含一致 `rf` 口径校正与执行层内部轧差区分）；同步扩写 `asset-growth` / `turn-of-the-month` 并补齐动量/PEAD/ML 组合/PIT 宏观等双向互链
- **新增（横截面因子检验：分层组合排序、Fama-MacBeth 与 Shanken 修正）**：`found-cross-sectional-factor-testing-fama-macbeth`（补齐独立/条件排序、NYSE 断点、HXZ 2020 失败率、FM 两步回归与 Shanken 一阶段残差 $\hat\Sigma_\varepsilon$ 修正，附纯 Python 实现，填平 `Fama-MacBeth` / `因子分层回测` 检索空白）
- **新增（面板标准误：Petersen、双向聚类与 Driscoll-Kraay）**：`found-panel-standard-errors-clustering-and-driscoll-kraay`（四类误差结构、双向聚类容斥与非正定守卫、小簇数 bootstrap-t、DK 时空 HAC 与永久公司效应边界，附完整面板仿真脚本）
- **新增（0DTE 买方执行与凸性叠加）**：`strat-0dte-buyer-execution-premium-budget-and-convexity`（权利金预算置换正股止损、限价执行与 SPX 破翼蝶式回测审读，practitioner 自述）
- **新增（多策略资金池复利分叉与非复利回撤）**：`risk-capital-pool-compounding-and-noncompounding-drawdown`（独立子账 vs 共享权益池算例、亏损杠杆上升警示与固定本金回撤可破 −100% 口径）
- **新增（策略搜索目标函数套利与投研审计轨迹）**：`wf-strategy-search-objective-gaming-and-audit-trail`（3 亿策略利润/闭仓回撤漏洞、LLM 第二大脑工作流与动态标的池变更账本）
- **新增（链上聪明钱跟单 OOS 尸检）**：`case-onchain-smart-money-copy-trading-oos-audit`（近 3 天选样窗 63.4%→32.2%、4,721 笔 OOS 滑点盲跟全负、6 层反捆绑与 3 天新系统准出边界）
- **优化与合入（11 张存量卡 + 8 处互链）**：并入噪声 RF 洗牌泄漏、A 股龙头幸存者偏差、永续漏计资金费、BTC 投降日基准率、篮子配对三因归类、ORB 18 日空窗、QQQ z-score/IV 择时、国债 vs 标普期货融资加点、Avramov et al. 2026 异象容量（SSRN 7524338）与 Quantpedia HMM 体制研究
- **结构与检索治理（Batch 1 + Batch 2）**：拆分动量/趋势同义词并补齐 IC、分层回测、Fama-MacBeth 别名；修复连字符拆词与跨词 bigram 误命中；清零重复 tag、补齐缺失 `subdomain`、统一 `fx`/`etf`/`china-a`/`hk-equities` 市场标签与 5 处 ID 前缀、对齐 `04` 领域名称；`index.json` 瘦身 **−83.9%**（5.95 MiB → 0.96 MiB）；合并重复永续机制卡至 `exec-perp-funding-mark-algorithm-design-and-adl`
- **新增（重叠标签 IC 序列自相关与 HAC 检验）**：`found-overlapping-horizon-ic-hac-and-hansen-hodrick`（推导慢因子 × 重叠 $h$ 期标签的 VIF 闭式放大与 Bartlett 低估偏差，对比 Newey-West 自动滞后 / `h` / `2h`、Hansen-Hodrick 均匀截断与不重叠抽样 `IC[::h]`，附 `statsmodels` 源码陷阱与负方差守卫 Python 实现，互链 4 张存量卡）

## Unreleased · 2026-12-20（444 篇）

- **新增（加密回测捷径消融与 5 项破坏性自检）**：`bt-crypto-backtest-shortcut-ablations-and-smell-tests`（DimaQuant 909 Binance USDT 永续含 167 退市：SR 0.22→1.59 四步捷径链、资金费符号翻号与 5 项自检清单，Practitioner 自述）
- **新增（Upbit KRW 上币公告后首阴做空）**：`strat-upbit-krw-listing-pump-fade-short`（控制组对照、25% 止损上限、资金费成本约 3.7× 手续费与 2025–26 集中度边界，Practitioner 自述）
- **新增（Polymarket 历史订单簿归档数据层与 9 大统计陷阱）**：`sys-polymarket-orderbook-archive-data-layer-and-nine-traps`（PendulumFlow V1–V3.1 语料断层、565h 重发警示、9 个“算得出但意义全错”陷阱与 CC BY-NC 4.0 许可边界）
- **新增（Uniswap TokenJar / Firepit 与 X Layer 衰减阈值拍卖）**：`micro-uniswap-tokenjar-firepit-and-decaying-threshold-auction`（Base 33.35 WETH 案例、X Layer 400k→2k/2天衰减公式与公开账本弹药博弈，严守无许可/AGPL-3.0 零源码摘录与截图边界）
- **优化与合入（13 张存量卡）**：并入 DimaQuant 趋势/突破/资金费/14 项日历效应、路径依赖分段回测偏差与合成网格 Python 复现、AI 套利护栏正反边界，以及 `loris.tools` / `zuudot` / `quantskills` / `alpha-skills` / `awesome-quant-skills` 工具与 Skills 雷达

- **新增（K 线绘图渲染栈、OHLC-Safe 降采样与视觉防前视契约）**：`sys-kline-rendering-stack-and-downsampling`（实读 5 个开源渲染栈协议/依赖/架构：`lightweight-charts` v5.4.0 含 NOTICE 归属、`KLineChart` v10.1.1、`echarts` v6.1.0 `candlestick` 不走 `dataSample`、`finplot` 1.9.8、`mplfinance` v0.12.10b0；M4/OHLC 分桶与 LTTB 9 点极值丢失反例、去休市跳空与视觉防前视契约）
- **新增（流式指标 O(1) 数值稳定性与无重绘市场结构原语）**：`ind-streaming-indicators-numerical-stability-and-structure`（Welford/双端滑窗方差防消减与周期重锚、`talipp`/`ta-rs`/`TA-Lib`/`tulipindicators`/`KunQuant` 源码对照、Swing/BOS/CHoCH/FVG 双时间戳因果状态机与 Prefix-Parity 可运行参考代码）
- **新增（Pine Script v6 计算语义与无重绘绘图上限规范）**：`sys-pine-script-v6-computation-and-drawing-spec`（v6 严格布尔/惰性求值/动态请求/`force_overlay`、64 plot / 500 line-box-label / 100 polyline / `bar_index -10000/+500` 硬上限与显式 LRU 回收无重绘模板）
- **新增（非时间价格图表族：P&F、Kagi、三线反转、Range Bars 与 Equivolume）**：`ind-point-and-figure-kagi-tlb-and-range-bars`（状态机与同 Bar 路径歧义、Phantom Range Bars 警示、`mplfinance`/`stocktrends`/`dhelm-pnf` 源码差异与 Anderson & Faff 2008 / Pastukhov 2005 边界）
- **新增（经典几何图表形态：核回归算法、前视泄露与跨时代实证）**：`ind-classical-chart-patterns-algorithms-and-evidence`（LMW 2000 核回归 10 形态、双边核前视泄露对比与合成峰验算、PIP/斜率包络线/CNN 图像范式、1962–2023 顶刊实证矩阵及 `TechnicalAnalysisAutomation`/`trendln`/`findpeaks`/`PatternPy` 审计）
- **优化与合入（13 张存量卡）**：补齐 `ichimoku`、`gann`、`tradingview-pinescript`、`indicator-libraries`、`technical-indicator-computation-pitfalls`、`chan-theory`、`smart-money-concepts`、`heikin-ashi-and-renko`、`information-driven-bars`、`japanese-candlestick`、`retail-trap-indicators`、`episodic-pivot-and-canslim` 与 `overfitting-six-layer-audit` 轻量说明与双向互链

- **新增（PEG-Bench 预测榜单 vs 扣费后行动绩效审计）**：`bt-peg-bench-forecast-to-action-ranking-audit`（`arXiv:2612.23048v1` 与 `computational-decision-lab/peg-bench` MIT 源码核验：六面板 LightGBM 预测全胜但 3 bps 扣费后 4/6 面板活跃榜首翻转、正领先估计日级 95% CI 全部跨零、四类 Forecast-to-Action 映射与零换手 RR@1=1.000 陷阱、样本计数缩放代理分非年化夏普与 6 条实盘差异边界）
- **新增（独立 LLM 相关买偏、陪审团坍缩与打分口径撕裂）**：`bt-llm-ensemble-correlated-bias-scoring-mismatch`（`arXiv:2611.38503v1`：三家 LLM 零通信错误相关 $\rho=0.96$、有效独立票数仅 $1.03$、三家同时调用的三票事件中 All-Buy 占比 `97.0%/95.6%`（一致事件中 `99.0%/97.1%`）；逐次打分 Beta `0.69` vs 美元组合 Beta `1.63`、MU+AMD 贡献超 100% 净利、账本价滞后 1 交易日审计）
- **新增（Polymarket 实盘对账：6 位小数 Overfill、结算状态机与 V2 权限边界）**：`sys-prediction-market-live-reconciliation-overfills-settlement`（`nautilus_trader` `#3221/#3450/#5939/#5962/#5951` 已修复链路、`#5967` 开放 PR / `#4876` 开放 RFC / `#5375` 于 2026-12-17 按 `not_planned` 关闭且无修复 PR、Protocol V2 `pUSD`/`PositionManager` 权限与 `ctf-exchange-v2` BSL-1.1 许可事实）
- **优化与合入（9 张存量卡）**：`overfitting-six-layer-audit` 与 `statistics` 补 Vertox 有效检验次数三条要求、Index Curve 区间与 Galwey 复制单调性反例及 DSR 2014 精确锚点；其余 7 张卡补 PEG-Bench / LLM 相关误差 / Polymarket 实盘对账互链

- **新增（公开量化信息源、交流社区与 2025–2026 热门流派地图）**：`sys-public-quant-communities-and-trend-map`（来源性质/信噪比与 P0/P1 优先级分列的信源表、五框架 GitHub 社区入口逐仓核实、六大讨论方向与既有深挖卡映射、周期性巡航白名单与失效边界）；合入 `sys-global-and-china-quant-research-portals-landscape`（新增“社区与信息流层”补充小节与双向互链）
- **新增（LLM Agent 自主 Alpha 挖掘：CoCo-Alpha 与 QuantaAlpha v4 的演化修订）**：`ind-llm-agent-alpha-mining-coco-alpha-and-quantalpha`（CoCo-Alpha 把 Alpha 挖掘建为 POMDP，用 alpha-skill 自蒸馏 + GRPO 训练单个 4B Agent；QuantaAlpha v4 用轨迹级 mutation/crossover 与语义一致/复杂度/冗余约束；如实记录 v1/v2→v3/v4 头条数字大幅下修、作者自报与 license=null 边界）
- **新增（Multi-Agent LLM 交易框架：TradingAgents 与 FinRobot 的架构边界与回测口径）**：`sys-multi-agent-llm-trading-frameworks-tradingagents-finrobot`（TradingAgents 七类角色辩论与 3 个月无成本回测、仓库 126,835★ 已转为不下单的 research CLI；FinRobot 四层 Whitepaper 与 V0/V1/V2 仓库定位、无交易执行实证；研报/研究框架 ≠ 实盘交易智能体）
- **新增（LLM Alpha 挖掘过程审计与单次 Holdout 纪律：QBX 与 Hard to Fool 协议）**：`bt-llm-alpha-mining-process-audit-and-single-holdout`（QBX 的 process/integrity/outcome 11 项指标、16 runs/2,086 候选与 37 个跨行依赖候选被拒；Hard to Fool 的 discovery/validation/holdout 物理隔离、绝对 gate 合取、消费即毁单次 holdout、hash-chained ledger；QQQ 0DTE 2.94→0.26 案例）
- **优化与合入**：`ind-formulaic-alpha-mining-gp-rl-pitfalls`（补 QuantaAlpha v4 论文口径与版本修订）、`ind-llm-evolutionary-alpha-mining-ast-dedup-and-online-fdr`（补 CoCo-Alpha/QuantaAlpha v4 邻近路线与互链）、`sys-open-source-quant-projects-landscape`（补 TradingAgents / FinRobot / autonomous-quant-researcher 与 QuantaAlpha 实测 stars/license/仓库定位）

- **新增（2022 英国 LDI 金边债危机、SNB 2015 钉住断裂、美债一级拍卖与 2024 Buyback、NAV 平滑与去平滑审计 4 篇 + 4 处双向互链）**：`case-ldi-gilt-crisis-2022`、`strat-fx-pegs-carry-to-peg-snb-2015-break`、`strat-us-treasury-auctions-concession-tails-buybacks`、`bt-nav-smoothing-unsmoothing-and-sharpe-inflation`
- **新增（跨所信号执行分离、单笔极值右尾审计、标记价止损滞后与平方根冲击容量上限 4 篇 + 10 处双向互链）**：`exec-cross-venue-signal-execution-decoupling-and-price-discovery`、`bt-outlier-dominated-returns-and-right-tail-verification`、`exec-perp-mark-price-stop-loss-lag-overshoot-and-trigger-selection`、`sys-strategy-capacity-ceiling-and-sqrt-impact-decay`
- **新增（趋势停时/单槽仲裁、非价格条件化、被动追价/整点毒性与联合保证金 5 篇 + 11 处双向互链）**：`risk-optimal-stopping-scaling-out-and-single-slot-arbitration`、`strat-trend-conditioning-funding-crowding-and-asymmetric-risk`、`exec-limit-chasing-and-maker-to-taker-optimal-switching`、`exec-bar-boundary-toxicity-funding-settlement-and-execution-jitter`、`risk-cluster-risk-parity-letf-reversion-and-shared-margin-concurrency`
- **新增（CTA 机构生态、权威基准与资金/复制机制 2 篇）**：`strat-cta-industry-landscape-benchmarks-cot-and-database-biases`（机构流派与数据信噪比分层、SG/BTOP50 编制细则、CFTC COT/TFF 拥挤度与数据库偏差实证）、`strat-cta-notional-funding-collateral-yield-and-replication-etfs`（NFA 2-34 名义资金杠杆/费率放大、抵押品现金收益拆解与 DBMF/KMLM 复制机制边界）
- **优化与合入（2 张存量升级 + 6 处双向互链）**：深度升级 `strat-turtle-donchian-breakout`（修正 1N/2N 止损笔误、满载 4 Units `5.0%` 与跳空穿仓推导、Last-Trade Filter 与历史回撤消融、后海龟向连续 CTA 桥接），更新 `sys-pysystemtrade-architecture` 至 `pst-group/pysystemtrade` 最新维护现况

## v1.7.0 · 2026-12-20（413 篇）

- **全库周期性体检与图谱加固**：针对 `v1.6.0→v1.7.0` 累积新增的 26 篇新卡与全库 413 篇卡片完成结构整理，清零全部 6 张 `in=1` 弱连接卡并补齐 6 条双向互链（全库内链 `3,269 → 3,275`，0 孤岛）；清理 `scripts/synonyms.json` 10 个跨义/子串泛词（`doctor` 告警 `107 → 60`），清零 3 组近重复标签（`ashare`、`structural-breaks`、`transaction-costs`），修复 5 项跨卡口径与算术矛盾（期权价差净赔率 `9.0:1`、Panama/backadjusted 前复权术语、美股 23/5 四家上线 vs 24X 后备日、加密动态资金费结算周期、Unichain 200ms Flashblocks 时效），同步压缩本地 `qmd` 向量索引回收孤儿分片
- **新增（Wave 4：RobotWealth 免费长文精选 4 篇）**：`strat-fallen-angels-forced-selling-and-etf-implementation`、`strat-triangulated-stat-arb-portfolio-of-mispriced-legs`、`strat-cross-underlying-option-vol-premia-and-equity-option-factors`、`strat-crypto-stat-arb-features-ic-decay-and-combination`
- **优化与合入（11 篇合入 9 张存量卡 + 5 处双向互链）**：补齐 `strat-pairs-trading`、`wf-rag-and-llm-in-quant-research`、`sys-strategy-incubation-decay-and-override-accounting`、`risk-buffering-and-turnover-speed-limit`、`strat-volatility-risk-premium`、`strat-overnight-vs-intraday`、`strat-relative-value-vol-trading-desk-workflow-and-sizing`、`found-sample-weights-and-uniqueness` 与 `strat-risk-parity`

- **新增（Wave 3：Jane Street + QuantConnect + VN.PY A 级精选 5 篇）**：`sys-jane-street-performance-engineering`、`case-network-partition-six-bugs`、`sys-autoregressive-diffusion-market-data`、`strat-lppls-bubble-singularity`、`port-tda-mapper-clustering-portfolio`
- **优化与合入（14 篇合入 11 张存量卡 + 10 处双向互链）**：补齐 `exec-latency-arbitrage-races-and-market-design`、`sys-ml4t-end-to-end-pipeline`、`strat-pairs-trading`、`exec-algorithms-twap-vwap-almgren-chriss`、`strat-options-parity-conversion-jelly-roll-dividend-play-and-box-financing`、`strat-lazy-prices-and-limited-attention-signals`、`strat-volatility-risk-premium`、`strat-opening-range-breakout`、`strat-low-volatility`、`ind-alpha158-and-expression-engines`、`strat-futures-roll-and-continuous-contracts` 与 `sys-china-futures-cta-engineering-vnpy`

- **新增（Robert Carver + Moontower Meta S 级精选 4 篇）**：`bt-true-backtesting-and-portfolio-estimation`、`strat-option-sizing-tail-hedge-and-hedging-cost`、`strat-vol-term-structure-events-shadow-theta-and-futures-gamma`、`risk-probabilistic-kelly-withdrawals-and-skew-pricing`
- **优化与合入（14 篇增量合入 + 7 篇双向互链）**：补齐 `bt-walk-forward-and-cpcv`、`bt-regime-detection-and-structural-breaks`、`risk-mvo-shrinkage-and-black-litterman`、`risk-buffering-and-turnover-speed-limit`、`strat-volatility-targeting`、`strat-cta-schools-pure-trend-vs-diversified-and-alternative-markets`、`risk-cta-dynamic-correlation-enb-and-speed-allocation`、`strat-dynamic-hedging-shadow-greeks-and-rv-estimators`、`strat-gamma-scalping`、`strat-options-skew-and-tail-hedging`、`strat-vol-surface-rv-forward-vol-vvix-and-dealer-flows`、`strat-options-iron-condor-and-calendar`、`risk-kelly-criterion` 与 `risk-profit-withdrawal-and-off-exchange-reserve`（全量标注 `practitioner` 实证口径）

- **新增（A 股因子基准、协同 RL/Alpha-GPT 谱系与 2024 制度断档/PIT 慢变量 4 篇）**：`factor-gtja-alpha191-benchmark-and-operator-pitfalls`（Alpha143 `>=` 与 `qweave` `gt` 平盘清零分歧）、`factor-synergistic-rl-alpha-mining-alphagen-alphaqcm-alphagpt`（AlphaQCM 官方实现 `ZhuZhouFan/AlphaQCM` MIT 与 vendored 上游许可边界、同名仓及 OpSec 警示）、`factor-ashare-northbound-margin-factors-and-2024-regime-breaks`（via the program round-tripping、战配上市后前 5 交易日出借窗口）、`bt-ashare-pit-slow-variables-industry-and-universe-pitfalls`（PE 排序/口径三类陷阱与 `1/PE≡EPS/P≡EP`、Qlib `PitNormalize` 自然日 +45 回退且年度 +90 仅独立调用可达）
- **优化与合入（7 篇增量合入 + 10 篇双向互链）**：补齐 `factor-formulaic-alpha-mining-gp-rl-pitfalls`（AlphaQCM/AlphaForge 谱系指针）、`factor-worldquant-101-alphas`（WQ101/Alpha158/GTJA191 跨基准对照）、`factor-preprocessing-neutralization-and-composite-pipeline`（PE 排序/口径三类陷阱与 EP 连续变换、A 股经验量级与六项自查/候选记账）、`risk-buffering-and-turnover-speed-limit`（30/80 排名缓冲带与单边/往返换手粗账纠错）、`bt-point-in-time-and-corporate-actions`（A 股慢变量、PE/EP 口径与 Qlib PIT 边界指针）、`sys-data-sources-and-brokers`（akshare 北向/指数快照与 Qlib PIT 自然日回退）及 `sys-open-source-quant-projects-landscape`（`nori735/qweave`、`ZhuZhouFan/AlphaQCM` 与同名 AlphaGPT 仓库审计警示）

- **新增（Databento + Flashbots 微结构与链上排序 3 篇）**：`exec-us-equities-23-5-overnight-market-structure`、`exec-mev-supply-chain-ofa-and-scaling-limits`、`exec-onchain-ordering-fcfs-fhe-tee`
- **优化与合入（Databento 工程与撮合实证 9 篇）**：补齐 `exec-pro-rata-matching-overquoting-and-queue-games`（CME 算法家族份额与 TOP/Split/Leveling）、`exec-self-trade-prevention-stp-smp-and-wash-trade-compliance`（SMP 微结构信号与原子撤单）、`exec-queue-position-and-latency-modeling`（队尾撤单偏置与 MBP-10 删失）、`exec-latency-arbitrage-races-and-market-design`（CME Aurora 托管拓扑与 287 µs 光纤）、`sys-hft-market-data-hierarchy-sip-direct-feeds-and-source-economics`（SIP vs 直连与 MBO 七用途）、`sys-hft-capture-capacity-network-hardware-and-clock-sync`（OPRA 96 通道 50Gbps 微突发）、`sys-hft-market-data-capture-recorder-and-open-source-collectors`（Normalized 失真与 Raw PCAP）、`sys-low-latency-cpp-rust-quant-basics`（14M msg/s 下 C++23 vs Rust 分工）与 `sys-backtest-live-isomorphism-and-clock-alignment`（统一零拷贝 Market Replay）及 8 处双向互链
- **新增（FMZ 文库精选深挖 6 篇）**：`strat-boros-funding-rate-spread-hedging`、`strat-crypto-options-four-dimensional-selector`、`strat-zero-space-matrix-statistical-arbitrage`、`exec-onchain-backrun-and-1inch-limit-order-arbitrage`、`strat-24h-rollout-display-window-effect`、`strat-apff-adaptive-perpetual-factor-factory`
- **优化与合入**：补齐 `strat-crypto-rwa-stock-perp-weekend-oracle-and-arb`（特别除息/Pre-IPO Rebase/EWY 三腿）、`strat-crypto-grid-trading`（盯市权益分数凯利预算）、`strat-crypto-token-unlocks-delistings-governance`（下架永续空头网格）、`exec-polymarket-arbitrage-negrisk-and-oracle-risk`、`exec-prediction-markets`、`strat-order-book-imbalance`、`exec-uniswap-v3-lvr-and-jit`、`found-online-learning-concept-drift-and-expert-aggregation`、`strat-funding-rate-basis`、`sys-hftbacktest-architecture`、`sys-transformer-vs-tabular-in-quant`（含 Google Research TabFM 400M）、`wf-agent-trading-safety-guardrails` 与 `strat-crypto-new-listing-momentum-and-short` 实战边界及 5 处双向互链

## v1.6.0 · 2026-12-19（387 篇）

- **全库周期性体检与图谱加固**：针对 `v1.5.0→v1.6.0` 累积新增的 21 篇新卡与全库 387 篇卡片完成结构整理，清零全部 `in=1` 弱连接卡并补齐 29 条双向互链（全库内链 `2,967 → 2,996`，0 孤岛）；清理 `scripts/synonyms.json` 6 个跨义/泛词（`doctor` 告警 `115 → 104`），归一 3 处语义近重复标签，修正 `strat-crypto-rwa-stock-perp-weekend-oracle-and-arb` WTI 滚仓跨卡口径与 3 处 Wave U 遗留微瑕，同步压缩本地 `qmd` 向量索引回收孤儿分片
- **新增（Wave V 日内交易、高频套利与主动做市深水区 8 篇）**：`exec-mm-online-calibration-queue-value-and-internalization`、`exec-rfq-dealer-pricing-engine-hit-ratio-and-winners-curse`、`exec-multi-leg-legging-risk-triangular-and-cfmm-routing-arbitrage`、`strat-options-parity-conversion-jelly-roll-dividend-play-and-box-financing`、`strat-index-cash-futures-adr-dlc-and-intraday-statarb-epps-effect`、`strat-market-intraday-momentum-first-to-last-half-hour`、`exec-l3-mbo-iceberg-detection-and-passive-absorption`、`risk-intraday-prop-risk-dll-flat-overnight-and-session-gating`
- **新增（Wave U + Perp DEX 微结构 7 篇）**：`exec-perp-dex-market-making-microstructure-and-fee-latency-tradeoff`、`exec-perp-dex-protocol-vaults-hlp-llp-megavault-gmx`、`exec-crypto-rpi-orderflow-segmentation-and-anti-toxic-design`、`exec-asymmetric-speed-bumps-and-fragmented-liquidity-externalities`、`exec-rwa-24x7-perp-market-making-and-cross-world-hedging`、`exec-onchain-clob-architectures-consensus-zk-verifiable-and-fba`、`exec-onchain-clob-validator-mev-and-l1-escape-hatch-mechanics`
- **优化与合入**：修正 `exec-retail-zero-fee-market-making` 的 Lighter 减速带权衡；补齐 `ind-volume-profile-and-footprint-microstructure`、`ind-cvd-and-order-flow-delta`、`strat-crypto-liquidation-cascade-reversal`、`exec-avellaneda-stoikov-and-glft-mm`、`exec-dark-pools-ats-pinging-and-crypto-rfq-adverse-selection`、`exec-markout-and-adverse-selection-audit`、`case-2025-jelly-oracle-and-usde-collateral-cascade` 与 `exec-mm-token-loan-call-option-and-operator-terms` 增量锚点及双向互链

## v1.5.1 · 2026-12-19（372 篇）

- **新增（`sys-aleph-tx-architecture`）**：实读 `AlephTX/aleph-tx`（MIT，`HEAD cd33f7b`）源码，提炼 Go+Rust 64B Seqlock ABI 与两级退避、消费型 Typestate + RAII `ReleaseGuard`、`UnifiedOms` 最坏敞口守恒、`Liquidity/Risk Domain` 隔离与 `flock` 单次封存评估网关 / 8 工具纯 stdlib 只读审计 MCP
- **新增（约束驱动机械资金流专题 5 篇）**：`exec-systematic-cohorts-coupled-flows-and-deleveraging`、`exec-dealer-inventory-identification-gex-vanna-charm`、`strat-systematic-option-supply-jheqx-collar-and-covered-call-etfs`、`strat-fixed-weight-rebalancing-tdf-and-pension-flows`、`exec-passive-indexing-reconstitution-elasticity-and-counterparty-ledger`
- **优化与合入**：补入 2026 年 OKX/Bybit 迁入 AWS 东京（`ap-northeast-1`）与 2025-04-15 单区宕机风险至 `strat-cross-venue-lead-lag-arbitrage`；补入加密永续资金费率逆风与滚动流动性池至 `strat-turtle-donchian-breakout`；精选合入 4 条闭式/工程原语至 `wf-rag-and-llm-in-quant-research`；同步更新 `sys-open-source-quant-projects-landscape`、`sys-live-oms-reconciliation-and-recovery` 及 8 张机械资金流相关存量卡互链

## v1.5.0 · 2026-12-17（366 篇）

- **全库体检与图谱加固**：针对 `v1.3.0→v1.4.9` 累积新增的 44 篇新卡与全库 366 篇卡片执行周期性结构整理，为全部 10 张单入链弱连接卡与近期专题对补齐 33 条双向互链（全库内链 `2,754 → 2,787`，0 孤岛）
- **检索同义词与元数据卫生**：清理 `scripts/synonyms.json` 18 个高频泛词并互斥拆分 3 组混装主题桶（`309 组 2,081 词 → 313 组 2,063 词`，`doctor` 告警 `151 → 114`）；消除唯一近重复标签（`trading-calendars → trading-calendar`），修复 `sys-deep-lob-and-transformer-microstructure` 与 `strat-crypto-inverse-options` 摘要偏差
- **跨卡数值纠偏**：统一 `case-volmageddon-xiv-2018` 与 `strat-vix-futures-basis` 对 2018-02-05 XIV 盘后收盘指示性净值跌幅的双基准口径（较当日 16:00 常规收盘约 \$99 跌约 95.7% 至 \$4.22，较前日收盘 \$115.55 跌超 96%）
- **向量索引压缩**：同步执行 `qmd update && qmd embed && qmd cleanup`，回收累积孤儿向量分片

## v1.4.9 · 2026-12-17（366 篇）

- **新增**：`found-local-rough-and-local-stochastic-volatility`、`strat-autocallable-snowball-dealer-hedging-and-crashes`、`exec-leveraged-etf-rebalancing-flows-and-inelastic-markets`、`exec-defi-lending-microstructure-irm-liquidations-looping-and-bad-debt`（Wave S 四大空白专题：Dupire 局部波动率/粗糙波动率与 LSV 曲面动态、Autocallable/雪球障碍对冲流与韩/欧/中三市场踩踏、美股杠杆/单股杠杆 ETF 尾盘机械再平衡流与非弹性市场乘数边界、DeFi 借贷微结构及 Aave v3/Morpho Blue 合约源码与循环贷坏账实证）
- **优化**：同步补齐 8 张波动率、期指贴水、收盘竞价、复利损耗与链上安全/MEV 存量卡双向互链

## v1.4.8 · 2026-12-17（362 篇）

- **新增**：`exec-transient-impact-obizhaeva-wang-and-no-dynamic-arbitrage`、`risk-cppi-obpi-portfolio-insurance-gap-risk-and-cash-lock`（补齐 Obizhaeva–Wang 瞬时冲击弹性/Gatheral NDA 两组必要条件/AFS 一般形状显式解，以及组合保险 CPPI/OBPI/TIPP 封顶与未封顶穿底阈值、Cont–Tankov 跳跃尾部与 Cash-Lock 现金锁定）
- **优化**：同步补齐 6 张执行与风控存量卡双向互链；加固 `scripts/kb.py` 多行 `$$` 尾收公式块后的 CommonMark 粗体扫描状态机并补充单元测试

## v1.4.7 · 2026-12-17（360 篇）

- **新增**：`exec-china-commodity-futures-microstructure-and-institutional-rules`、`strat-short-term-cta-stti-and-counter-trend`、`strat-quantamental-inventories-eia-wasde-lme-and-pit-surprises`、`strat-commodity-seasonality-calendar-butterfly-and-equity-transmission`、`risk-cta-dynamic-correlation-enb-and-speed-allocation`、`exec-cta-crowding-rebalancing-footprint-and-roll-congestion`（Wave R CTA 深水区 6 篇：中国商品期货平今锁仓/单边大保证金/夜盘盲区/三板强减、短周期 CTA/STTI 成本悬崖与反趋势偏度边界、商品基本面仓储理论/LME 仓单与 EIA/WASDE 双时态 PIT 预期差、硬商品物理季节性/Full Carry 跨期蝶式价差与美股商品传导边界、CTA 组合动态相关性/ENB/趋势速度杠铃定理与加密下行 BTC-Beta 上限、CTA 拥挤调仓足迹/可预测换月韧性反证与平方根冲击执行跨度）
- **优化**：同步补齐 `sys-china-futures-cta-vnpy`、`strat-managed-futures-cta-architecture`、`strat-trend-convexity-variance-and-saturation`、`strat-commodity-term-structure`、`strat-futures-roll-and-continuous-contracts`、`strat-crypto-trend-following` 6 张存量卡双向互链

## v1.4.6 · 2026-12-17（354 篇）

- **新增**：`exec-pro-rata-matching-overquoting-and-queue-games`、`exec-implied-orders-and-multi-leg-orderbook-microstructure`、`exec-multi-asset-market-making-cross-skew-and-hedging`、`exec-automated-option-market-making-svi-mass-quote-mmp`、`exec-inverted-venues-complex-order-types-and-queue-economics`、`exec-dark-pools-ats-pinging-and-crypto-rfq-adverse-selection`、`exec-spoofing-layering-quote-stuffing-and-defense`（Wave Q HFT 深水区 7 篇：CME Pro-Rata/Algorithm K 队列博弈、隐含订单与美股期权 COB/加密组合簿、多资产协同做市与交叉对冲、期权自动做市 OMM/SSVI/MMP、倒挂费率场所与美股/加密复杂单、暗池 ATS/Ping 防御与加密 Block RFQ、高频操纵检测/合法做市留痕与加密刷量/指数操纵红线）
- **优化**：同步补齐 `exec-lob-queue-priority-and-microprice`、`exec-queue-position-and-latency-modeling`、`exec-us-equity-order-routing-pfof-and-internalization`、`case-flash-crash-2010`、`ind-multilevel-ofi-hawkes-and-queue-reactive` 双向互链与监管/研究增量注记

## v1.4.5 · 2026-12-17（347 篇）

- **新增**：`exec-otc-fx-microstructure-last-look-and-internalization`、`strat-intraday-seasonality-macro-withdrawal-and-weekend-gaps`、`sys-mtf-resampling-causality-trading-calendars-and-dst`、`exec-round-number-clustering-and-breakout-orderflow-discrimination`（Wave P 四大纵深盲区：OTC 外汇 Last Look 期权/聚合器扫单泄漏与做市商内部化、定时宏观公告盘口抽离/跨资产日内节律与周末跳空边界、多周期重采样因果契约/全球交易日历库源码审计与 DST/POSIX 时区防线、整数关口聚类实证与真假突破四维订单流/OI 强平判别）
- **优化**：`sys-open-source-quant-projects-landscape`（登记 `gerrymanoim/exchange_calendars` 与 `rsheftel/pandas_market_calendars` 源码审计，并附 `quantopian/trading_calendars` 已停更警示），同步补齐 5 张关联卡双向互链

## v1.4.4 · 2026-12-17（343 篇）

- **优化**：`ind-smart-money-concepts-fvg-ob`（全量升级为 ICT/SMC 七阶段量化形式化与证伪主卡：30 余术语压缩为 5 个基础原语、PD Array/OTE 覆盖率膨胀与 Tsinaslanidis 2022 实证质疑、Killzone/Silver Bullet/DST 纽约时区与 Andersen–Bollerslev 1998 / Ranaldo 2009 / Breedon–Ranaldo 2013 时段微结构、以及 `smc.py` v0.0.27 与 `forever-model` 逐函数前视重绘/删除止损历史审计），同步补齐 `strat-london-session-breakout` 与 `ind-elliott-wave-and-fibonacci-empirical-falsification` 双向互链

## v1.4.3 · 2026-12-16（343 篇）

- **新增**：`sys-matching-engine-ha-replication-and-orderbook-structures`、`exec-builder-deployed-perp-dex-hip3-oracle-and-liquidity-risks`、`bt-llm-backtest-temporal-contamination-and-pit-evaluation`、`exec-ashare-limit-up-magnet-effect-queue-and-dragon-tiger`、`ind-llm-evolutionary-alpha-mining-ast-dedup-and-online-fdr`（Wave O 五大纵深盲区：撮合引擎 Raft 复制与订单簿内存结构、HIP-3 第三方部署永续 DEX 质押罚没与 Backstop/ADL 风险、LLM 回测参数记忆时间污染与双时态知识图谱 PIT 评估、A 股涨停磁吸/封板排队逆向选择与龙虎榜披露实证、LLM 演化因子 AST 去重与序贯在线 FDR `LORD`/`SAFFRON`）
- **优化**：`sys-open-source-quant-projects-landscape`（登记 `real-logic/aeron`、`LMAX-Exchange/disruptor`、`mzheravin/exchange-core`、`getzep/graphiti` 四个 Apache-2.0 仓源码审计）

## v1.4.2 · 2026-12-16（338 篇）

- **新增**：`sys-exchange-matching-engine-architecture`（补齐交易所撮合引擎架构演进专卡：单线程 `operlog` → 状态变更 `binlog` → 按市场分片写线程、1ms 组提交与 `barrier fork` 快照，含 `jemalloc`/缓存局部性/`sdec` 定点低分配内核与默认无 `fsync` 边界）
- **优化**：`strat-crypto-rwa-stock-perp-weekend-oracle-and-arb`（补齐 Hyperliquid HIP-3 第三方部署规则与挂墙锁价退出陷阱）、`bt-tradingview-pinescript-backtest-and-repaint-pitfalls`（`ai-agent-lens.pine` 4 处源码陷阱）、`sys-data-sources-and-brokers`（同花顺 `Financial-API` 与 `financial-datasets/mcp-server` 审计）、`sys-open-source-quant-projects-landscape` 与 `ind-formulaic-alpha-mining-gp-rl-pitfalls`（`quant-mind`、`QuantMuse`、`QuantHarness`、`QuantaAlpha`、`panda_quantflow` 源码审计）

## v1.4.1 · 2026-12-15（337 篇）

- **新增**：`sys-hft-market-data-hierarchy-sip-direct-feeds-and-source-economics`、`sys-hft-market-data-capture-recorder-and-open-source-collectors`、`sys-hft-capture-capacity-network-hardware-and-clock-sync`、`sys-tiered-market-data-storage-tco-and-utilization-pipeline`（补齐 HFT 市场数据全栈盲区：L0–L3 过滤链与 SIP/直连及 Non-Display 费率经济学、Raw-First 7×24 录盘与 6 大开源采集器源码/许可证审计、采集侧微突发/Linux 四层 RX 丢包/NVMe 耐久与 PTP 时钟同步、kdb+tick 蓝本到 Hot/Warm/Cold/Frozen 四层开源栈与 S3/R2/B2 对象存储 TCO 模型及下游利用流水线）
- **优化**：`sys-timeseries-storage-parquet-duckdb-clickhouse`（深化 QuestDB O3 乱序重写与分裂预算、ClickHouse 链式 CODEC 与 Parquet `DELTA_BINARY_PACKED`/`LZ4_RAW` 引擎级机制）

## v1.4.0 · 2026-12-14（333 篇）

- **架构**：上线 **双视图导航**——新增 [量化流派与实战路线图（STYLES.md）](STYLES.md)（按 9 大量化流派串联全库 100% 卡片，并接入在线站首页与顶栏导航），不破坏底层职能目录与 URL
- **新增**：`sys-time-series-foundation-models-chronos-timesfm`、`sys-backtest-live-isomorphism-and-clock-alignment`、`bt-automated-leakage-property-and-paper-live-testing`、`ind-signal-engineering-and-regime-blending`、`ind-libraries-streaming-parity-and-numerical-audit`、`ind-retail-trap-indicators-audit-zigzag-td-harmonics`、`ind-alpha-combination-multi-horizon-and-gbdt-factor-synthesis`、`risk-ex-post-performance-and-factor-attribution-brinson-barra`、`sys-capacity-constrained-niche-markets-and-small-capital-edge`、`strat-odd-lot-tender-offer-arbitrage-and-rule-13e4`、`sys-global-and-china-quant-research-portals-landscape`（补齐时间序列基础模型 Chronos/TimesFM、轻量六边形同构与交易所 API 陷阱、前缀截断/性质测试/TOST/置信序列验证矩阵、指标装配与 5 大指标库批流源码审计、网红指标避雷、Alpha 合成与 Brinson/TC 平方/Barra 事后归因、夹缝市场理论与零股要约收购套利、国内外量化研究平台图谱）
- **优化**：`sys-data-sources-and-brokers`、`bt-point-in-time-and-corporate-actions`、`sys-open-source-quant-projects-landscape`、`wf-agent-trading-safety-guardrails`、`sys-ai-agent-quant-boundaries`（合入 Alpaca MCP / AlphaPilot 48 表异构 PIT 与伪公告日审计）

## v1.3.0 · 2026-12-13（322 篇）

- **维护**：全库周期性体检收口（322 篇，0 errors / 0 孤岛，链接边 `2325 → 2334`）：清理 7 处跨概念同义词串词、补强 6 张低入链卡双向互链、修复 Autocallable 对冲方向与离散度价差方向表述及 Chen–Zimmermann（2022）`0.88 / 82%` 口径对齐，并完成本地 `qmd` 孤儿向量压缩

- **新增**：`ind-typed-gp-and-multiobjective-alpha-mining`、`ind-high-dimensional-financial-feature-extraction`、`sys-alpha-factory-factor-lifecycle-and-dynamic-weighting`、`sys-alpha-factory-institutions-and-open-source-benchmarks`（补齐公式化 Alpha 工厂全链路：强类型遗传规划 STGP/抗膨胀/NSGA-II 与 GP-LLM 源码审计、高频降频 $RSJ$/路径签名/MODWT 因果防泄露/跨资产图特征、六态因子生命周期/固定基线 CUSUM/动态合成过拟合边界、WorldQuant BRAIN/Paleologo 因子中台与 15 个高价值开源仓库许可证矩阵）
- **优化**：`sys-open-source-quant-projects-landscape` 增补 PySR、路径签名/小波特征与 `OpenSourceAP/CrossSection`、`ReplicationCrisis` 学术复现基准指引

- **新增**：`ind-chan-theory-formalization-and-repainting-audit`、`ind-wyckoff-methodology-quantitative-formalization`、`ind-elliott-wave-and-fibonacci-empirical-falsification`（补齐主观价格行为三大流派量化形式化与去魅：缠论六级递归状态机/确认滞后 R 倍数坍缩/开源 `chan.py` & `czsc` 实读与前缀不变性、威科夫三大定律与 Amihud/CGW/Llorente/Osler 2003–2005 微结构锚定及 Phase 事后贴标隔离、艾略特波浪四重自由度不可证伪性与斐波那契覆盖率幻觉/反面方法学警示）

- **新增**：`sys-jane-street-trading-systems-engineering-and-incremental-dag`、`strat-relative-value-vol-trading-desk-workflow-and-sizing`、`risk-return-stacking-portable-alpha-and-rebalance-timing-luck`、`sys-pit-macro-quantamental-state-variables-jpmaqs`（收割顶级机构与实战派精华：Jane Street 跨语言类型边界与 Incremental DAG 事件流失效界、期权交易台等 Vega/等 Theta 精确 BSM 区分与非线性定仓、Return Stacking 融资门槛与 Rebalance Timing Luck 错期叠层、Macrosynergy/JPMaQS 双时态宏观状态变量与 `iis=False` 冷启动防线）
- **优化**：`wf-quant-research-pipeline` 增补 RobotWealth 上引擎前“置换检验 + 扣费可执行”两道快筛闸门

- **新增**：`sys-rl-for-execution-market-making-and-portfolio-control`、`found-online-learning-concept-drift-and-expert-aggregation`、`ind-ranking-losses-conformal-prediction-and-factor-crowding`（补齐量化 ML 与多因子深水区：RL 拆单/做市/Deep Hedging 与 CQL/IQL 离线边界、遗忘因子 RLS/FTRL/Fixed-Share/ADWIN 在线自适应与 GARCH 假阳性、截面排序损失/ACI-EnbPI 共形缩仓/Löwdin 对称正交与因子拥挤/Factor Timing 边界）

- **新增**：`sys-pms-portfolio-rebalance-engine-and-solver-fallback`、`sys-pit-feature-store-asof-join-and-scheduling-dag`、`sys-post-trade-clearing-drop-copy-and-four-way-reconciliation`、`sys-realtime-portfolio-risk-greeks-and-stress-streaming`（完成交易系统工程上下游收官：补齐 PMS 求解器四级降级与三资源原子预锁、双时态 Feature Store PIT As-Of Join 与 DST 调度防线、T+1 四方清算与 Drop Copy 自动分诊、盘中双速增量实时风险/Greeks 与滞回带自动去杠杆）
- **优化**：`sys-multi-venue-adapter-semantic-leaks-and-capability-matrix` 增补 IBKR TWS API 双超速失败姿态/1100–1102 恢复语义与 CCXT Pro 盘口同步暗坑
- **新增**：`exec-combinatorial-prediction-market-arbitrage`（组合预测市场边际多面体、Bregman 投影与 Polymarket 链上实证纠偏），同步优化 `strat-macro-calendar-fomc-cpi-opex`、`strat-0dte-short-vol-strategies-frictions-and-tail-risks` 与 `sys-open-source-quant-projects-landscape`

- **新增**：`sys-deterministic-event-replay-and-shadow-mirroring`、`sys-mock-venue-chaos-testing-and-invariant-assertions`、`sys-wire-protocols-fix-sbe-itch-and-latency-tuning-roi`（补齐比特级确定性事件回放与影子意图差分、12 类交易所毒药混沌测试与 DST 安全/活性不变量断言、FIX/SBE/ITCH-OUCH 线协议会话恢复与四级低延迟调优 ROI 边界）

- **新增**：`sys-event-sourced-double-entry-trading-ledger`、`risk-real-time-pnl-cost-basis-and-multi-currency-fx-attribution`、`sys-fixed-point-arithmetic-and-deterministic-rounding`（全库达 **300 篇**里程碑：补齐事件溯源不可变复式总账与双时态/TigerBeetle-PostgreSQL 落地、盘中实时 PnL/穿零翻仓/多币种 FX 归因与外币融资自然对冲、定点数值精度溢出证明与方向性保守取整/`RoundingVariance` 记账）

- **新增**：`exec-ems-parent-child-fsm-iceberg-and-crash-resumption`、`exec-multi-venue-sor-latency-equalization-and-collateral-routing`、`sys-multi-venue-adapter-semantic-leaks-and-capability-matrix`（补齐 EMS 母子单零超额成交状态机/冰山单/崩溃断点续传、跨场所智能路由 SOR 延迟均衡化与抵押品影子成本、多交易所统一抽象层八维语义泄露与显式能力矩阵）
- **新增**：`sys-pre-trade-risk-gateway-15c3-5-and-kill-switches`、`sys-multi-strategy-virtual-subaccounts-attribution-and-internal-netting`、`exec-self-trade-prevention-stp-smp-and-wash-trade-compliance`、`sys-exchange-rate-limit-governance-token-buckets-and-priority-queuing`（补齐多策略中台事前硬风控网关与四级 Kill Switch、虚拟子账本与内部净额化归因、跨场所原生 STP/SMP 与洗售合规、网关闭环限频与 P0 预留撤单优先队列）
- **新增**：`exec-us-stock-loan-reg-sho-rebate-and-buy-in-mechanics`、`risk-prime-brokerage-portfolio-margin-tims-span-rehypothecation-and-trs`、`case-archegos-2021-trs-hidden-leverage-and-pb-fire-sale`、`case-commodity-delivery-extremes-wti-negative-2020-and-lme-nickel-2022`（补齐美股融券 Reg SHO `T+1` 强平与负返息、主经纪商组合保证金 TIMS/SPAN 2 与 140% 再抵押/TRS、Archegos 2021 与 WTI 负油价/LME 镍逼空撤单尸检）
- **新增**：`strat-china-convertible-bonds-clauses-double-low-and-credit-risk`、`strat-cffex-index-futures-discount-dividend-and-roll-enhancement`、`strat-china-etf-pcf-cash-substitution-and-lof-qdii-arbitrage`、`exec-hkex-microstructure-cbbc-mce-cas-and-trading-frictions`（补齐 A 股可转债条款博弈与违约排雷、中金所股指期货贴水与滚贴水核算、沪深 ETF PCF / LOF-QDII 限购套利及港股牛熊证 MCE / CAS / 价位表新规）
- **新增**：`sys-market-data-ingestion-lob-sync-and-calendars`、`sys-strategy-incubation-decay-and-override-accounting`、`sys-trading-observability-alerting-and-dms`、`sys-trading-infrastructure-opsec-and-supply-chain`（补齐 0→1 实盘工程、策略孵化、监控告警/死人开关与基础设施安全）
- **优化**：`bt-ashare-backtest-fill-realism-and-frictions` 补齐可转债独立 `T+0` / 零印花税 / 价格笼子外链指针
- **工具**：`ethan-audit` 与 `ethan-diagnose` 升级至 v0.3.1，收紧样本外损失门禁、多周期覆盖与 33 项边界加固；新增每日聚合自动发版工作流（`vX.Y.Z+1`）

## v1.2.0 · 2026-12-12（278 篇）

- **新增**：正式设立**固定收益**策略子域，新增 `strat-treasury-yield-curve-pca-butterflies-repo-specialness`、`strat-irs-multicurve-ois-negative-swap-spreads-tips`、`strat-corporate-bond-factors-cds-negative-basis-otc`、`strat-agency-mbs-negative-convexity-prepayment-oas-tba`；新增 SPX 0DTE 双卡（`strat-spx-0dte-microstructure-and-dealer-hedging-flows`、`strat-0dte-short-vol-strategies-frictions-and-tail-risks`）与通用方法论双卡（`risk-path-preserving-conditional-sizing`、`ind-volume-confirmation-and-low-volume-desizing`）
- **优化**：定向合入 `risk-stop-loss-geometry-and-tail-cost`、`wf-quant-research-pipeline`、`bt-monte-carlo-and-permutation-tests`、`case-falsification-log`、`sys-open-source-quant-projects-landscape` 与 `wf-agent-trading-safety-guardrails`（含开源仓源码实读审计）
- **维护**：全库体检修复 4 处跨卡公式与口径偏差、闭环 7 处单向断链，消除 `SoFR` 与利率 `SOFR` 同形撞词

## v1.1.0 · 2026-12-12（270 篇）

- **新增**：补齐 7 张实盘高频盲区专卡（`risk-cash-flow-and-nav-accounting-twr-mwr`、`risk-discrete-portfolio-rounding-and-lot-constraints`、`risk-fixed-income-risk-units-dv01-krd-convexity`、`exec-tax-lots-cost-basis-and-broker-reconciliation`、`sys-security-master-and-historical-identifiers`、`sys-cross-sectional-realtime-snapshot-and-watermark`、`sys-host-failover-dr-and-single-writer-guard`）及蜡烛图形态实证卡（`ind-japanese-candlestick-patterns-empirical`）
- **合并**：将 3 张重叠架构薄卡合并收口至 `sys-zero-to-one-trading-system-blueprint`
- **优化**：纠偏 14 张存量卡的事实、公式与证据分级，清零全部 11 条缺失效边界告警
- **工具**：修复 `ethan-audit`（防伪造 OOS / 对称收益单位）与 `ethan-diagnose`（精确二分图对账）P0 缺陷；`kb.py` 新增希腊符号归一化、上下文预算与 H3 章节抽读

## v1.0.0 · 2026-12-11（265 篇）

- **新增**：完成七大机构量化流派深度扫库，覆盖 HFT/做市（`exec-latency-arbitrage-races-and-market-design`、`exec-hft-firm-economics-and-speed-hierarchy`）、统计套利/市场中性（`risk-multi-period-portfolio-optimization-and-transaction-costs`、`strat-market-neutral-factor-neutralization-and-idiosyncratic-sizing`）、CTA 趋势凸性（`strat-trend-convexity-variance-and-saturation`、`strat-cta-schools-pure-trend-vs-alternative-markets`）、系统宏观与跨资产套息（`strat-cross-asset-carry-global-carry-factor`、`strat-systematic-global-macro-macro-momentum`）、波动率曲面与动态对冲（`strat-dynamic-hedging-shadow-greeks-rv-estimators`、`strat-vol-surface-rv-forward-vol-vvix-dealer-flows`）、国债基差与可转债套利（`strat-treasury-cash-futures-basis-fi-arbitrage`、`strat-convertible-bond-arbitrage-slow-moving-capital`）及横截面 ML 与因果因子（`strat-ml-empirical-asset-pricing-cross-sectional`、`found-causal-factor-investing-debiased-ml`）
- **架构**：4 个实战 Skill 统一收口为 `ethan-*` 个人套件（`ask-ethan`、`ethan-scan`、`ethan-audit`、`ethan-diagnose`），新增无状态全库体检 `kb.py doctor` 与统一发版门禁 `kb.py gate`
- **维护**：完成首轮全库跨卡矛盾清洗、消除 0 入链孤岛与同义词跨组重叠
