---
id: sys-public-quant-communities-and-trend-map
title: "公开量化信息源、交流社区与 2025–2026 热门流派地图"
domain: 06-research-systems
subdomain: ecosystem
kind: checklist
markets: [equities, futures, options, crypto-perp, prediction-markets]
tags: [information-sources, online-communities, quantocracy, quantpedia, signal-noise, strategy-trends, monitoring, reddit, github]
evidence: practitioner
sources:
  - "arXiv q-fin.TR recent 列表（arxiv.org/list/q-fin.TR/recent，当页可读 15 entries；q-fin.ST 为同族入口，未逐页核验）"
  - "SSRN（papers.ssrn.com 返回 403 与 Cloudflare 拦截，仅保留一级来源名称并注明自动抓取受限）"
  - "Quantpedia 官方站点与 Screener 页自述：约 70 free、Premium 900+、数据库/API 1200+ 策略；Screener 页另述 1000+ 策略、2000+ 论文、800+ 回测与双周更新，两处口径略有差异"
  - "Quantocracy（quantocracy.com）：聚合外部量化博客摘要，提供 FeedBurner RSS 与 Email summaries（1–3 天一封、最多每日一封）"
  - "RobotWealth / Robot Wealth（robotwealth.com 与 /rw-pro/）：研究实验室 + 博客长文 + RW Pro 会员区/社区"
  - "Reddit r/algotrading 与 r/quant：仅定性定位（r/quant 返回 403，r/algotrading 抓到旧缓存页），不写订阅数、热帖比例或收益分布"
  - "X/Twitter 加密量化圈：未做账号级核验，仅作为 practitioner 经验中的高噪传播提示（不纳入自动巡航）"
  - "QuantConnect Community Forum（quantconnect.com/forum/）：Research / Announcements / Lean / Data Issues 栏目、LEAN 开源与社区评审；不写统一用户数"
  - "GitHub 五仓库 gh api 元数据与 README：hummingbot/hummingbot（Apache-2.0，Discussions 关闭）、enarjord/passivbot（Unlicense，关闭）、freqtrade/freqtrade（GPL-3.0，关闭）、nautechsystems/nautilus_trader（LGPL-3.0，开启）、nkaz001/hftbacktest（MIT，开启）"
  - "FMZ 发明者量化（fmz.com）：SINCE 2012、JS/Python/Rust/Pine、Docker 独立部署、AI 助手与 MCP、免费回测、实盘按小时计费、Digest 栏目"
  - "JoinQuant / RiceQuant / MyQuant 官网可达性核查：joinquant.com 与 ricequant.com/welcome 返回 200 及首页标题，myquant.cn 返回 403；不补未实测功能、额度或计费"
  - "Loris Tools (loris.tools) — 仅搜索引擎摘要核验（直连命中 Vercel Security Checkpoint HTTP 429，未绕过；未核实站内交易所清单、历史覆盖与回测实现）"
  - "Zuudot（逐点交易系统）官方文档 docs.zuudot.com 与 zuudot/order-executor 仓库（Proprietary，HEAD 2026-09-24）：闭源商业跨所套利、可执行盘口价差、面值警示、双腿非原子、自托管 WSS 执行器、开发者 API 未开放"
  - "GitHub 组织 quantskills 与抽样 skill-* 仓库审计（2026-12-20 快照）：public_repos=323、导航仓 2,924 stars/license=null、228 资产快照（2026-12-15）；286 个 skill-* 仓中 244 个返回许可（GPL-3.0=213、NOASSERTION=22、MIT=8、Apache-2.0=1），其余 42 个无许可（保留所有权利）；skill-factor-mine 与 skill-backtest-overfit 方法论文本"
  - "VernonOY/alpha-skills（Apache-2.0，132 stars/23 forks，2026-12-20 快照，HEAD 2026-04-14）目录与 README 审计：9 个 alpha-* SKILL.md、6 篇 knowledge 文档、examples；README 营销收益数字不作业绩证据"
  - "JerryLiu369/awesome-quant-skills（MIT 仅整理层，18 stars/14 forks，2026-12-20 快照，HEAD 2026-12-19）目录与 NOTICE 审计：363 条目、45 个镜像 SKILL.md，镜像保留上游许可含 GPL-3.0 与商业 API 后端依赖"
updated: 2026-12-20
summary: "公开量化信源按一手证据、代码与可证伪失效边界分层：只取机制与排雷线索，巡航守白名单、拒收收益截图与未核实热度，社区热帖默认带幸存者偏差。"
---

# 公开量化信息源、交流社区与 2025–2026 热门流派地图

> **核心判断**：信噪比不由热度决定，而由“是否靠近一手证据、可执行代码与可证伪的失效边界”决定。公开信息源按来源性质分为一手/学术与聚合雷达、实践/平台社区、开源框架社区、高噪传播与避坑定位，另以 P0/P1 单列巡航优先级（两套标尺，均不等于策略有效）；配套制度化白名单与拒收规则，否则社区注意力会把幸存者偏差和营销噪声直接灌进研究流水线。

---

## 1. 信噪比分层信息源地图

| 来源性质 / 信噪比 | 来源 | 核心价值与适用场景 | 避坑警示 |
| :--- | :--- | :--- | :--- |
| 一手/学术 · A | arXiv `q-fin.TR` | 稳定列表源，直接读标题、摘要与原文；交易与统计类新方法的一手入口 | 预印本未经同行评审；摘要里的收益数字不等于可复现结果 |
| 一手/学术 · A（自动抓取受限） | SSRN | 作为一级来源名称供人工按需检索 | 自动抓取返回 403 与反爬拦截，只能人工检索；不写未核实论文内容 |
| 学术转化 · A-/B+ | Quantpedia | 把学术论文处理成可筛选策略数据库；官方自述约 70 个免费、900+ Premium、1200+ 策略库，不同页面口径略有差异 | 非同行评审，存在发表后衰减与毛收益口径；官方自述计数不可当独立事实 |
| 聚合雷达 · B+ | Quantocracy | 聚合外部量化博客摘要，提供 RSS 与 Email summaries；适合做选题雷达与每日扫标题 | 聚合摘要非同行评审，来源选择有偏差；只用来找线索，不给结论背书 |
| 独立研究博客/会员社区 · B+ | RobotWealth / Robot Wealth | 独立研究博客与共享基础设施定位；公开长文（含 stat arb 系列）偏机制与工程视角 | RW Pro 会员区属商业内容；不写价格、收益、课程或会员效果；博客观点为 practitioner 经验，非同行评审 |
| 实践社区 · B-/C | Reddit `r/algotrading` | 偏独立与业余算法交易者的公开讨论区；仅作实践线索与提问对照入口 | 社区经验按 practitioner 个人口径处置；不写订阅数与热帖统计 |
| 实践社区 · B-/C | Reddit `r/quant` | 偏从业者与量化岗位的公开讨论区；仅作对照与提问入口 | 不写订阅数；岗位与行业讨论不构成策略证据 |
| 平台社区 · B | QuantConnect Community Forum | Research / Announcements / Lean / Data Issues 栏目与社区投票评审；LEAN 开源可回源码 | 社区投票与高票不等于策略有效；不写统一用户数（流传的单一用户数字因口径冲突未采信） |
| 传播圈（高噪 · 经验规则） · C | X/Twitter 加密量化圈 | 仅作为 practitioner 经验中的高噪传播线索提示（未做账号级核验），不纳入自动巡航 | 不把社媒帖子当证据；不写传播速度或营销比例等未核实判断 |
| 中文实践社区 · B | FMZ 发明者量化 | SINCE 2012；支持 JavaScript/Python/Rust/Pine；Docker 独立部署；AI 助手与 MCP；免费回测、实盘按小时计费；Digest 栏目 | 社区策略帖需二次核验；不补未核实的商城分成与交易所覆盖细节 |
| 中文平台 · B/C（仅可达性核验） | 聚宽 JoinQuant / 米筐 RiceQuant / 掘金 MyQuant | 仅记录平台名称与官网可达性（JoinQuant 与 RiceQuant 已读首页标题；MyQuant 首页返回 403） | 不补未实测的产品功能、数据覆盖、额度或计费；不据此推断社区讨论质量 |
| 开源框架社区 · A-/B | Hummingbot / Passivbot / Freqtrade / NautilusTrader / HftBacktest | 逐仓核实许可与社区入口；以 GitHub Issues/Releases 追踪工程问题，Discord 作排障交流 | 不是“均使用 GitHub Discussions & Discord”；Discord 社区仅作排障交流，Telegram 若为控制/告警接口仅作运维工具；Issues 结论须回源码与官方文档核实 |
| 避坑定位 · C/D | TradingView | 仅图表可视化与 Pine 指标灵感 | 公开策略重绘、柱内成交与过拟合普遍，不采信回测曲线；见 [Pine Script 回测真实度陷阱](../03-backtesting-validation/tradingview-pinescript-backtest-and-repaint-pitfalls.md) |

### 读源三问

任何线索入库前先回答三个问题：

- 能否回到一手原文、可执行代码或原始数据？
- 是否交代成本、撮合假设与样本外区间？
- 是否给出可证伪的失效边界，而不是只展示净值曲线？

### 五仓逐仓核实口径

- **Hummingbot**：Apache-2.0，未开启 GitHub Discussions，README 有 Discord；Telegram 仅指 Condor 机器人控制，不是社区频道。
- **Passivbot**：Unlicense，未开启 GitHub Discussions，README 有 Discord 与 Telegram 社区（`t.me/passivbot_futures`）。
- **Freqtrade**：GPL-3.0，未开启 GitHub Discussions，README 有 Discord；Telegram 是机器人 RPC 控制接口，不是社区频道。
- **NautilusTrader**：LGPL-3.0，开启 GitHub Discussions，README 有 Discord。
- **HftBacktest**：MIT，开启 GitHub Discussions，README 未见 Discord 或 Telegram。

五仓以 GitHub Issues/Releases 追踪工程问题；Discord 社区用于排障交流；Telegram 若为机器人 RPC 或告警控制接口只作运维工具，均不作为策略有效证据。

### 工具与 Skills 雷达（2026-12 补充）

| 类型 | 项目/来源 | 已核验事实 | 适用边界与警示 |
| :--- | :--- | :--- | :--- |
| 工具雷达 | `loris.tools` | 搜索摘要自述实时永续 screener 与资金费率套利扫描，覆盖 40+ CEX/DEX；将 1h/4h/8h 结算周期归一化为统一 8h 资金费率（bps）做跨所比较，并提供历史资金费图表/热图、套利扫描、资金费计算器与回测器（按双腿历史结算对齐、计入仓位与滑点）；公开页另提及 Perps Data API 与 60s 更新。 | 直连命中 Vercel Security Checkpoint HTTP 429，未绕过，仅搜索摘要核验；未核实交易所清单、历史覆盖起止、API 价格/限频与回测实现，不得写成已审计或已实测站内数据。 |
| 工具雷达 | Zuudot（逐点交易系统） | 闭源商业跨所套利平台：文档公开多所 L1 行情/成交/资金费机会发现、双腿开/关仓指令、账户预检与杠杆上限、连续拒单/异常滑点自动暂停、只减仓自动平衡与近爆仓自动减仓；价差按实际买入边卖价与卖出边买价计算可执行开/关仓价差；支持平台托管与自托管远程执行器（Docker 0.1.0 支持 OKX/Binance/Bybit，密钥本地、只出站 WSS）；免费方案无月费、Premium 19 USDT/月。 | 开发者 API 暂未开放；`zuudot/order-executor` 仅文档/配置/安装脚本，源码未公开（Proprietary License）；文档明确同名资产可能因产品类型/面值/结算币种不同产生敞口，且两腿非原子，单腿或部分成交会产生方向性敞口；未审计执行延迟、成交率与滑点。 |
| Skills 雷达 | `quantskills` | 组织 `public_repos=323`（2026-12-20 快照）；导航仓 `quantskills/quantskills` 2,924 stars/352 forks/`license=null`，README 自述 PandaAI 发起，资产目录快照 228 资产/10 分类/1 端点（2026-12-15），并明示目录快照不代表质量背书或生产可用性；`org:quantskills skill- in:name` 共 286 仓，244 个返回许可字段（GPL-3.0=213、NOASSERTION=22、MIT=8、Apache-2.0=1），其余 **42 个无许可（保留所有权利）**；`skill-factor-mine` 强调单点假设、先读项目评分宪法、`ITER_NOTE` 四字段与 `abs(ρ)≥0.85` 相关性门控，`skill-backtest-overfit` 提供 DSR/PBO/Haircut/MinTRL 脚本。 | 323 仓中大量为社区提交、状态多为 listed/待审核，质量参差；分发（convey）含 GPL-3.0 内容的衍生作品须以 GPL-3.0 开源，纯后端不分发不触发（区别于 **AGPL-3.0**）；不可无脑全量塞入 Agent 上下文；star 数不代表质量或收益。 |
| Skills 雷达 | `VernonOY/alpha-skills` | Apache-2.0，132 stars/23 forks（2026-12-20 快照），HEAD 2026-04-14；含 9 个 `alpha-*` SKILL.md（discover/evaluate/mine/library/backtest/monitor/report/signal/autopilot）与 **6 篇** knowledge 方法论文档；README 自述定位 AI 量化研究，默认 A 股 Tushare Pro、港股/美股 Yahoo Finance，内置涨跌停/T+1/成本与 CSI300/HSI/SP500 基准。 | 仅核验元数据、目录与 README，未逐 skill 审代码；README 营销式 IC/Sharpe 示例不可当业绩证据；Apache-2.0 只覆盖许可，不背书质量或生产可用性。 |
| Skills 雷达 | `JerryLiu369/awesome-quant-skills` | MIT（仅整理层），18 stars/14 forks（2026-12-20 快照），HEAD 2026-12-19；README 与 `catalog.json` 自述 363 条目、45 个本地镜像 SKILL.md，分 6 大区并支持 7 种 harness；含 `llms.txt`/`catalog.json`/`scripts/{validate,check_repos}.py` 与 `install_skill.sh`，定位为 agent skills/MCP 目录。 | `NOTICE.md` 明示 `skills/` 镜像保留上游许可、不由 MIT 重新许可，含 GPL-3.0/GPL-3.0-only 文件与需商业 API 后端的 `quant-buddy`；镜像多为 SKILL.md 摘录，脚本/参考文档多在上游；未逐条验证 363 条外链质量或安全性，收录不等于质量或收益背书。 |

---

## 2. 2025–2026 热门讨论方向：社区注意力与机制地图

> 以下为公开社区与 practitioner 的注意力观察，**不是**收益、资金流或流行度实证统计，仅用于把讨论热点映射到本库已有深挖卡。该清单由实践观察与本库既有卡片覆盖反推整理，未做社区热度抽样统计；某方向未列入不代表社区不热，也不代表策略收益排序；每条方向均需回一手帖子/论文/源码核验后才构成证据。

| 方向 | 社区关注焦点 | 主要失效 / 痛点 | 本库深挖入口 |
| :--- | :--- | :--- | :--- |
| 跨所与 CEX vs 链上永续套利 | 资金费差与基差、跨所保证金隔离、HIP-3 / Builder 部署永续 | 单边强平、ADL、跨链桥与预言机风险 | [跨所资金费率套利](../02-strategies/crypto/crypto-cross-exchange-funding-arb.md)、[永续无套利定价与 RMA](../02-strategies/crypto/perpetual-futures-no-arbitrage-pricing-and-rma.md)、[Builder 部署 Perp DEX 风险](../04-execution-microstructure/builder-deployed-perp-dex-hip3-oracle-and-liquidity-risks.md) |
| 预测市场套利与做市（Polymarket 等） | NegRisk 多结局账本、原子支付 vs 多腿执行、UMA 预言机与结算争议、三资产库存 | 多腿执行失败与库存失衡、结算争议与预言机风险 | [Polymarket 套利、NegRisk 与预言机风险](../04-execution-microstructure/polymarket-arbitrage-negrisk-and-oracle-risk.md)、[组合预测市场套利](../04-execution-microstructure/combinatorial-prediction-market-arbitrage.md)、[预测市场 CLOB 做市](../02-strategies/market-microstructure/prediction-market-clob-market-making.md) |
| 多币种统计套利与横截面中性因子 | 收益分散、因子组合与 IC 衰减、小资金可行性 | 拥挤、幸存者偏差、换手与资金费侵蚀、最小名义额、小资金容量与信号衰减 | [加密横截面因子](../02-strategies/crypto/crypto-cross-sectional-factors.md)、[加密统计套利特征与 IC 衰减](../02-strategies/crypto/crypto-stat-arb-features-ic-decay-and-combination.md)、[策略容量上限与平方根冲击衰减](strategy-capacity-ceiling-and-sqrt-impact-decay.md) |
| 期权 VRP 与 0DTE 卖波 / 尾部对冲 | 卖波收租、事件日与到期日管理、尾部保护配置 | 负偏左尾、强平与断腿、半价差量纲、尾部保护成本吞噬收益 | [波动率风险溢价](../02-strategies/options-volatility/volatility-risk-premium.md)、[0DTE 卖波摩擦与尾部风险](../02-strategies/options-volatility/0dte-short-vol-strategies-frictions-and-tail-risks.md)、[期权仓位、尾部对冲与对冲成本](../02-strategies/options-volatility/option-sizing-tail-hedge-and-hedging-cost.md) |
| 链上 MEV、Uniswap v3 LVR 与盘口微结构做市 | MEV / PBS 订单流、集中流动性 LVR、队列位置与延迟仿真 | 抢跑与订单流泄漏、LVR 再平衡损失、延迟与队列位置仿真失真 | [MEV 供应链与 OFA](../04-execution-microstructure/mev-supply-chain-ofa-and-scaling-limits.md)、[Uniswap v3 LVR 与 JIT](../04-execution-microstructure/uniswap-v3-lvr-and-jit.md)、[HftBacktest 架构评析](hftbacktest-architecture.md)、[LOB 队列优先与 microprice](../04-execution-microstructure/lob-queue-priority-and-microprice.md) |
| 散户关注度高、翻车复盘常见：网格、Passivbot 类动态 DCA / 马丁、LLM 预测方向 | 参数友好、回测曲线漂亮、AI 直接给方向 | K 线乐观成交、同根先止盈后入场、敞口与摊低阶段止损缺口、LLM 时序污染与基础模型证据边界 | [加密网格交易](../02-strategies/crypto/crypto-grid-trading.md)、[Passivbot 架构审计](passivbot-architecture.md)、[LLM 回测时间污染与 PIT 评估](../03-backtesting-validation/llm-backtest-temporal-contamination-and-pit-evaluation.md)、[时序基础模型](time-series-foundation-models-chronos-timesfm-in-quant.md) |

---

## 3. 周期性 kb-scan 巡航白名单与过滤规则

把信息源巡检固化为周期性白名单，按“能否给出可核验的一手锚点”分档。P0/P1 是巡航优先级，与来源性质/信噪比不是同一标尺；P0 仅表示优先回一手锚点，不代表策略已被证实。

- **P0 高优先·可回溯一手/工程锚点**：arXiv `q-fin.TR` recent 列表（`q-fin.ST` 为同族入口；遵守站点 robots/访问频率要求，仅人工或低频抽取，禁止批量下载）；Quantpedia 公开的新论文与策略条目（按其官方口径差异核验）；开源框架 GitHub Releases、Issues、Security advisories 与关键源码 diff；QuantConnect Forum 的 `Research` 与 `Data Issues` 栏目。
- **P1 实践雷达（RSS/人工抽样）**：Quantocracy RSS 抽样（Email 为订阅制，不作自动抓取）；RobotWealth 公开博客长文（仅公开页，不含 RW Pro 付费内容）；FMZ Digest 中的高信号篇目（逐篇回一手协议与源码核验）；`loris.tools`（直连 429 未绕过，仅搜索摘要核验）与上述 Skills 仓（人工按许可与质量抽样）。分发（convey）含 GPL-3.0 内容的衍生作品须以 GPL-3.0 开源；纯后端不分发不触发（区别于 **AGPL-3.0**）；社区 skill 质量参差，不可无脑全量塞入 Agent 上下文；`zuudot` 为闭源商业平台、开发者 API 未开放，不纳入自动巡航或源码审计。
- **人工观察（不自动抓取）**：Reddit `r/algotrading` / `r/quant` 仅人工浏览，遇 403 或旧缓存页不采信；X 加密量化仅人工按已核实身份的白名单账号观察线索；两者均不纳入自动巡航或证据链。
- **仅通知**：各框架 Discord 社区、Telegram 控制/告警接口与社区公告只当版本发布或故障线索，信息不得直接入卡。
- **明确拒收与反模式**：无数据、无代码、无失效边界的收益截图与所谓“稳赚参数”；未核实的订阅数、粉丝量与热度排名；返回 403 或 ToS 禁止自动抓取的页面不得绕过抓取；同一平台的营销、带单与会员引流帖；把社区注意力当作收益或流行度实证。

每次巡航只产出结构化条目：来源、链接、抓取时间与页面新鲜度、一句话机制、待核验点、是否触发入库。未过门禁的条目留在观察清单，不进入卡片正文。

入库前统一走本库门禁：**去重 → 一手锚点 → 源码 / 数据核验 → 六层反过拟合框架适用性 → 双轨盲审**，流程细节见 [平台无关的量化策略 7 步研究流水线](../08-agent-workflows/quant-research-pipeline.md) 与 [六层反过拟合审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)。

---

## 4. 失效方式与反面证据

1. **热度不等于 Alpha**：社区热帖默认带有幸存者偏差、样本内过拟合、拥挤与发表后衰减。策略帖一旦被广泛复制，同一参数被越多资金交易，收益通常趋于被拥挤压缩；任何帖子只提取机制与排雷线索，默认按 [六层反过拟合审计](../03-backtesting-validation/overfitting-six-layer-audit.md) 处置，对照 [Nefedov 虚假夏普案例](../07-postmortems-cases/case-nefedov-2026-illusory-sharpe.md) 与 [2007 量化地震](../07-postmortems-cases/case-quant-quake-2007.md) 的拥挤失效机制。
2. **聚合站与会员社区的商业激励**：Quantocracy 摘要不是同行评审，来源选择存在偏差；Quantpedia 把论文转成策略库时可能抹平成本与样本口径，且不同页面策略计数口径不同；RobotWealth 公开长文属 practitioner 经验、RW Pro 会员区与课程属商业产品。官方自述计数、价格与效果不得当独立事实，同一作者观点需与独立文献/数据交叉核验。
3. **社区入口口口相传易失真**：社区入口常见误述是“五个开源仓库均使用 GitHub Discussions 与 Discord”。逐仓实测：Hummingbot / Passivbot / Freqtrade 未开启 Discussions 而以 Issues/Releases 为主，NautilusTrader 与 HftBacktest 开启 Discussions；README 有 Discord 的为 Hummingbot / Passivbot / Freqtrade / NautilusTrader，HftBacktest 未见；Telegram 仅 Passivbot 为社区群，Hummingbot 的为 Condor 控制、Freqtrade 的为 RPC 控制接口。Discord 社区存在、Star 数与活跃度都不证明策略有效。
4. **自动化边界**：SSRN、Reddit 与部分国内站点会返回 403 或反爬拦截，不能以绕过方式批量抓取；只保留一级来源入口并人工按需核验，宁可少写也不写入未核实页面内容。
5. **工具与框架版本漂移**：Issue 与社区帖里的 API 参数、限频、默认值随版本变化，必须回当期官方文档与源码；涉及交易所限频与优先级时对照 [交易所限频治理、令牌桶与优先级排队](exchange-rate-limit-governance-token-buckets-and-priority-queuing.md)。

---

## 关联卡片

- [国内外量化研究与策略平台情报图谱](global-and-china-quant-research-portals-landscape.md)
- [GitHub 量化交易高含金量开源生态全景与选型指南](open-source-quant-projects-landscape.md)
- [TradingView Pine Script 回测真实度陷阱](../03-backtesting-validation/tradingview-pinescript-backtest-and-repaint-pitfalls.md)
- [加密开源执行框架对比：Freqtrade vs Hummingbot](hummingbot-and-freqtrade-comparison.md)
- [Passivbot 架构审计](passivbot-architecture.md)
- [NautilusTrader 架构评析](nautilus-trader-architecture.md)
- [HftBacktest 架构评析](hftbacktest-architecture.md)
- [LEAN 引擎架构评析](lean-engine-architecture.md)
- [平台无关的量化策略 7 步研究流水线](../08-agent-workflows/quant-research-pipeline.md)
- [波动率风险溢价](../02-strategies/options-volatility/volatility-risk-premium.md)
- [加密横截面因子](../02-strategies/crypto/crypto-cross-sectional-factors.md)
- [加密网格交易](../02-strategies/crypto/crypto-grid-trading.md)
