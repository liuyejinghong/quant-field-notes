---
id: bt-llm-alpha-mining-process-audit-and-single-holdout
title: "LLM Alpha 挖掘过程审计与单次 Holdout 纪律：QBX 与 Hard to Fool 协议"
domain: 03-backtesting-validation
subdomain: validation
kind: checklist
markets: [equities, options]
tags: [process-audit, single-holdout, qbx, hard-to-fool, llm-alpha-mining, replay, hash-chained-ledger, absolute-gates, multiple-testing, research-only]
evidence: empirical
sources:
  - "Bai et al. (2026), Beyond the Final IC: Recording and Benchmarking the Process of LLM Alpha Mining with QBX, arXiv:2612.10760v1 (cs.CE, 07 Dec 2026; AAAI 2027 FinFM workshop accepted; CC BY 4.0)"
  - "Henry Zhang (2026), Hard to Fool: A Bounded LLM Research Loop for Quantitative Finance, and What Two Dozen Campaigns Found, arXiv:2611.06607v1 (q-fin.CP, 04 Nov 2026; CC BY 4.0)"
  - "henryzhangpku/autonomous-quant-researcher (GitHub, MIT) — 源码审计：research/v3/{hypothesis,stage_store,campaign}.py、research/evidence/store.py、research/autoresearch.py、research/control/gate.yaml（实测 11 stars）"
  - "Martin Luk, Tarek Abou Zeid & Otto van Hemert (2026-02-11), A Trend Following Deep Dive: AlphaTrend and Agentic Research Workflows, Man Group Insights, https://www.man.com/insights/alphatrend-agentic-research-workflows（2015-12-31 截断示意，非实盘、非同行评审）"
updated: 2026-12-21
summary: "LLM Alpha 挖掘不能只交最终 IC：QBX 把过程/完整性/结果分为 11 项指标并做 staged referee，Hard to Fool 用物理隔离三段切分、绝对 gate 合取、消费即毁的单次 holdout 与 hash-chained ledger；两者均属作者自报、未独立复现。"
---

# LLM Alpha 挖掘过程审计与单次 Holdout 纪律：QBX 与 Hard to Fool 协议

> **核心判断**：LLM Alpha 挖掘的最大风险不是公式不好看，而是**过程不可审计**：候选数、无效提交、跨行依赖、重放失败、预算与基线都没登记，最终只交一个样本外 IC 或 Sharpe，挑选偏差就隐身了。QBX 与 Hard to Fool 给出两套互补闸门：前者把 process / integrity / outcome 拆成 11 项指标并做 staged referee 与 typed specification 重放；后者把 discovery / validation / holdout 物理隔离，用绝对 gate 合取、消费即毁的单次 holdout 与 append-only hash-chained ledger 约束研究循环。两者所有数字均为**作者自报、未独立复现**，只能作为可操作审计协议，不是可交易 Alpha。

---

## 1. 两项工作的证据与关键数字

### 1.1 QBX：过程记录、typed specification 与 staged referee

Bai et al. (2026, `arXiv:2612.10760v1`) 将任务设为**中国 A 股 L2 行情 10 秒 bar** 上的短周期预测：标签为 $t+10\text{ s}$ 至 $t+40\text{ s}$ 的对数 mid 收益（bps），每 40 秒决策一次且不重叠；103 个数值特征，行不含股票 / 时间标识。数据切分为训练 2023-10–2024-04（7 个月）、开发 2024-05–06（2 个月）、确认 2024-07–09（3 个月）、测试 2024-10–12（3 个月）；股票池为 8 只研究股 + 确认 2 新 + 测试 4 新。

| 设计维度 | Free 臂 | QBX 臂 |
| :--- | :--- | :--- |
| 模型与预算 | 同用 `DeepSeek V4 Pro`（temp 0.6, reasoning off），180,000 weighted tokens/run（`input + 3 * output`） | 同左 |
| 提交物 | 写 Python `fit` 代码 | 只交 typed specification（无用户代码、内容寻址存储） |
| 完整性 | 916 提交 / 795 valid（86.79%）；37 个候选因预测依赖其他行被拒；3/19 nominations 重放失败 | 1170 提交 / 1105 valid（94.44%）；0/17 nominations 重放失败 |
| 效率 | 基线 | 省 62% CPU、每 distinct prediction 少 37% tokens |

**staged referee**：开发阶段检查三时间块稳定性；在 45k / 90k / 180k 预算处冻结 nominations；确认阶段要求配对 IC 增益不低于 0.002、两个股票组与三个时间块均为正、5 日块单侧（one-sided）circular block bootstrap（5000 次）在 $0.05/3 \approx 0.01667$ 阈值下下界大于 0、且 ICIR 不下降；测试阶段只评分一次，并单列 later dates 与 unseen stocks。

**11 项指标分三组**（process 5 项：cost / validity / novelty / search profile / budget response；integrity 3 项：replay / dependability / selection gap；outcome 3 项：time transfer / stock transfer / value over non-adaptive references），并对照 12 个固定 ridge references（含 11 个扩展 / 因子设计）。

**主终点结果**：unseen-stock rank IC 的 QBX−Free 对比为 $+0.0035$，95% 区间 $[-0.0023, +0.0102]$（包含 0，故既不宣称差异已证成，也不宣称等价）；绝对水平上 best fixed reference 在新股票为 0.0886，高于 QBX 0.0877 与 Free 0.0843。此前相对固定 ridge 的增益只在 later research stocks 出现（$+0.012$ / $+0.013$），**不迁移到 unseen stocks**；boosted-tree 占 QBX 候选的 15%，却占 180k 预算 8 个 nominations 中的 7 个（87.5%）。作者明确表示不声称找到可交易 Alpha。论文口径为扣费前 rank IC（'We report rank IC before costs and make no claim of tradable alpha'）。QBX §4.4 的 gate 与预算反证：gate 前 45k / 90k / 180k weighted tokens 下新股票 IC 为 Free 0.0878 / 0.0874 / 0.0849、QBX 0.0879 / 0.0869 / 0.0876（加预算不带来 stock transfer）；仅保留 7 个双方最终模型均可 replay 的 run 对时，new stocks +0.0038、research stocks −0.0007（post hoc）。

### 1.2 Hard to Fool：单次 holdout、绝对 gate 与 hash-chained ledger

Henry Zhang (2026, `arXiv:2611.06607v1`) 研究一个受限 LLM 研究循环。摘要明示「Two results survive their own pre-registered bars」——两项结果通过各自预注册门槛，但均仅 `research_only`，不代表可交易 Alpha。模型只提**声明式 JSON**（schema v3 仅 `hypothesis` + `rationale`，含 bounded boolean signal 与单一 defined-risk options structure），没有可执行 Python 字段；早期可执行候选设计保留在仓库中。

流程纪律：

- **物理分离三段**：discovery / validation / holdout 物理隔离；holdout 只有写入 durable receipt 后才开放一次，**即使崩溃也已消耗**；campaign contract 冻结并哈希；
- **计数纪律**：formulation 与 trial 分开计数，重复 / 近重复在消耗 trial 前拒绝，family quota 不超过 2；
- **绝对 gate 合取**：每阶段必须同时通过全部绝对 gate——扣基础成本后绝对 edge 大于 0、net P&L 大于 0、weekly ISO-week cluster bootstrap（2000 次，单侧）下界大于 0、elevated cost P&L 大于 0、per-year stability（逐年稳定性）、有限指标与 priced rows、样本下限；score 只用于对合格者排序，不能放行；导出 authority stamp 为 `research_only` 且 `execution_authorized=false`。

**QQQ 0DTE LLM survivor 案例**（作者自报，单案例，最终被拒、holdout 永久标记 spent）：

| 阶段 | net per trade（% width） | Sharpe | trades |
| :--- | :---: | :---: | :---: |
| discovery | +5.69 | 2.94 | 221 |
| validation | +4.82 | 3.34 | 43 |
| holdout | +0.52 | 0.26 | 72 |

holdout 在绝对 gate 合取下 8/9 未全过即被拒（论文未指明失败项）；同期 expectancy 相对 discovery 跌约 90%（按表内数值计约 90.86%）、Sharpe 跌约一个量级（−91.16%），该 holdout 永久标记 spent。其他记录：SPY 0DTE put-credit 在基础成本 0.5% width 下通过 discovery / validation，但 drift-neutral 残差 bootstrap 下界略负未晋升，其盈亏平衡成本在 0.5%–1.0% width；232-cell daily-rule 网格中 4 个 discovery 通过者（全部来自同一特征的两个方向）与 3 个 shortlisted cells 在 validation 全部失败；技术分析 campaign 中 1 个 premise（regression channel）通过全部 9 个 discovery gates，validation 每 session 亏 22 bps；off-exchange share 与 crash-day reversion 仅作为研究发现而非策略。作者自述 15 年构建研究平台与生产交易系统的经验（含 8 年 BlackRock、2 年 PIMCO），同时承认词表小、部分 campaign 样本短（46 天 Kalshi 数据 / 60 个周末 ETF flow）、2024 后期权未覆盖 2022 式熊市、部分成本为假设、campaign records 需向作者索取；作者身份未独立核实。

### 1.3 开源脚手架：`henryzhangpku/autonomous-quant-researcher`

`henryzhangpku/autonomous-quant-researcher`（GitHub, MIT；实测 11 stars、2 forks、默认 `main`、最后推送 2026-11-28）提供了协议的可读工程骨架：

- `research/v3/hypothesis.py` 校验 v3 合约字段 `schema_version` / `entry_minute` / `signal` / `structure`；
- `research/v3/campaign.py` 实现 discovery / validation / holdout 状态机与 `holdout_consumed`，事件链包含 `holdout_receipt` / `holdout_result` / `holdout_failed`；`research/v3/stage_store.py` 提供 `StageManifest` / `StageAccess` 等三段不可变 store；仓库另有 `research/v4/hypothesis.py`（`SCHEMA_VERSION = 4`，字段 `schema_version` / `clock` / `signal` / `position`），论文正文对应的是 v3 口径；
- `research/evidence/store.py` 为 append-only hash-chained ledger，记录 source / observation / computation / claim，并拒绝 claim 的 `as_of` 早于 `knowable_at`（Look-ahead）；
- `research/control/gate.yaml` 禁用 broker / socket / account / order_mutation 等能力，`research/autoresearch.py` 拦截 broker 命令与环境变量。

小 star 数不是质量背书；已读文件也不等于全部历史 campaign 可复现或数据可得。

### 1.4 Man Group AHL AlphaTrend：提案质量三类自检校准（2015 截断示意）

Martin Luk, Tarek Abou Zeid & Otto van Hemert (2026-02-11, Man Group Insights) 介绍 AlphaTrend 的固定步骤图与自检实验。作者取一个简化突破信号并移除一个已知改进，用三类提示词让系统提案，得到以下**示意性** Sharpe 分布（图表截断于 `2015-12-31`，非实盘、非同行评审，不能外推为当前表现）：

| 提示类别 | 相对基准 SR `~0.95` 的提案分布 | 含义 |
| :--- | :---: | :--- |
| 好想法（描述被移除的响应机制） | 集中在 `~1.05`（多数提案改善） | 具体机制可被系统重新发现 |
| 坏想法（pivot points） | 集中在 `~0.80`（几乎全部跑输） | 失败校准说明系统能报告坏结果 |
| 宽泛模糊提示 | `0.70–1.00`，中位 `~0.85` | 跨体制不稳定（2012–2016 对 2000–2008），抬高过拟合风险 |

同主题提案相关性观察：`Claude 4.0 Sonnet` 提案两两相关多 `>0.85`、聚成紧簇；`GPT-5` 提案相关 `0.75–1.0`、出现多个簇。**据此不得推断哪个模型更好**；开放程度越高的问题越易抬高过拟合风险。

---

## 2. 可操作协议：LLM Alpha / 策略研究过程审计清单

- [ ] **1. 冻结实验合约与切分**：在任何候选生成前固化数据版本、PIT 对齐、标签定义、成本模型、时间切分（discovery / validation / holdout 物理隔离）与评估指标，并对合约做哈希冻结；不要把同一段数据既用于调参又用于最终宣称。
- [ ] **2. 单次 holdout 契约**：holdout 必须先写 durable receipt 才可打开，只开放一次，崩溃也消耗；打开后永久标记 spent，禁止复用或事后更改评估口径；需要多次评估时改用独立新数据或前瞻纸盘，而不是回看旧 holdout。
- [ ] **3. 全量候选与试验登记**：formulation 与 trial 分开计数，重复 / 近重复在消耗 trial 前拒绝，按 family 设配额（不超过 2）；每一次候选提交、无效、被拒、重放失败都登记，不能只报幸存公式。
- [ ] **4. 分离过程 / 完整性 / 结果指标**：按 QBX 口径同时报告 cost（CPU / token / 调用）、validity（提交有效率与拒因）、novelty、search profile（预算响应与搜索分布）、replay、dependability、selection gap，以及 time transfer / stock transfer / value over non-adaptive references；任何单项都不能替代整体。
- [ ] **5. 结构化提交与可重放性**：优先要求 typed specification 或声明式 JSON，把可执行代码面压到最小并做内容寻址存储；对每个 nomination 做独立 replay，并拒绝预测依赖评估批内其他行的候选（QBX 中 37 个 Free 候选因此被拒）；未通过 replay 的 nomination 按预注册规则记为基线分（Free 3/19 失败，QBX 0/17）。
- [ ] **6. 绝对 gate 合取**：每个阶段以绝对阈值合取判定，而不是用综合分数放行——基础成本后 edge 大于 0、net P&L 大于 0、块自助法下界大于 0、抬升成本后 P&L 大于 0、per-year stability（逐年稳定性）、有限指标与 priced rows、样本下限；score 只对已合格者排序。
- [ ] **7. 统计下界与预先指定检查点**：块自助法重采样次数、块长与显著性阈值应事前写明（如 5 日块 5000 次、0.05/3 下界大于 0；weekly ISO-week 2000 次）；对 budget 处冻结的 nominations 逐级确认，禁止看到结果后再加检验。
- [ ] **8. 预算、模型与固定基线对照**：显式记录模型名、温度、reasoning 开关、加权 token 口径（如 `input + 3 * output`）、每次 run 预算与 CPU 时间；与固定 ridge references（含扩展 / 因子设计）及非自适应基线比较，报告增益是否只在研究股票上而**不迁移到 unseen stocks**。
- [ ] **9. 证据化账本与权限隔离**：用 append-only hash-chained ledger 记录 source / observation / computation / claim，拒绝 `as_of` 早于 `knowable_at` 的 claim；研究循环默认禁止 broker / socket / account / order_mutation，导出 `research_only` 且 `execution_authorized=false`；实盘下单权只归确定性主控制面，研究循环不得持有。
- [ ] **10. 结果表达纪律**：报告点估计、区间与固定基线绝对水平；区间包含 0 时只能写“未证成差异”，不能写成“等价”，更不能从 +0.0035 对比外推为可交易 Alpha；把失败案例、被拒 holdout 与成本假设一并写入报告。

---

## 3. 反例与红队问题

| 红旗 | 具体表现 | 协议对应闸门 |
| :--- | :--- | :--- |
| 只报最终指标 | 只给样本外 IC / Sharpe，无候选数、无效提交与预算 | 过程 5 指标 + 全量候选登记 |
| 反复偷看 holdout | 把 holdout 当验证集，反复调参后再报分 | 物理隔离 + durable receipt + 消费即毁 |
| 可执行代码藏状态 | Python 提交的预测依赖评估批内其他行（跨行状态），或提名模型未能 replay | typed specification + 内容寻址 + 行独立性检查 / replay（未过者按规则记基线分） |
| 综合分放行 | 8/9 gate 通过但 relative score 高就晋级 | 绝对 gate 合取；score 仅排序 |
| 小词表换皮 | 重复 / 近重复假设反复消耗预算 | formulation/trial 分计 + family quota |
| 把不显著当等价 | 区间含 0 却称两臂无差异或有效 | 报告区间与固定基线绝对水平 |
| 结果迁移幻觉 | 只在 later research stocks 增益就宣称 unseen-stock 能力 | time/stock transfer 单列 + 不声称可交易 |

---

## 4. 失效边界、样本限制与反面证据

- **作者自报、未独立复现**：QBX 与 Hard to Fool 的全部数字均为作者口径；Hard to Fool 的完整 campaign records 需向作者索取，作者身份未独立核实；不得把 2.94→0.26 泛化为“所有 LLM 策略都会崩坏”，也不得把该循环说成已找到真 Alpha。
- **单案例与样本限制**：QQQ 0DTE 仅是单一案例且已被 reject；Hard to Fool 自述词表小、部分 campaign 样本短（46 天 Kalshi 数据 / 60 个周末 ETF flow）、2024 后期权未覆盖 2022 式熊市、部分成本为假设；SPY 案例盈亏平衡成本区间为 0.5%–1.0% width，基础成本 0.5% 在区间下沿（余量 0 至 0.5% width，最坏情形零余量）。
- **统计效力与外部效度**：QBX 仅 16 runs / 2,086 候选、单一 A 股 L2 10 秒 bar 设定、单一模型与预算口径；主终点区间 $[-0.0023, +0.0102]$ 含 0，固定 ridge reference 在新股票上仍更高（0.0886 高于 QBX 0.0877 与 Free 0.0843），且 boosted-tree 在 nominations 中高度集中（15% 候选占 7/8）。不能外推到其他市场、频率、模型或更长样本。
- **重放与可复现边界**：论文未见 QBX 的公开代码仓库链接，市场数据受许可约束，部分子实验仅有摘要级信息；论文称 Hard to Fool 的早期可执行设计保留在仓库中；`autonomous-quant-researcher` 仓库仅 11 stars，已读文件不等于全体 campaign 可获取或已审计。
- **协议不是泄漏免疫**：单次 holdout 与 hash-chained ledger 只能防止 holdout 复用与账本篡改，无法自动消除特征前视、训练语料参数记忆或标签泄漏；必须先过[LLM 回测时间污染与双时态 PIT 评估](llm-backtest-temporal-contamination-and-pit-evaluation.md)、[自动化前视截断与性质/差分测试](automated-leakage-property-and-paper-live-testing.md)与[6 层反过拟合审计](overfitting-six-layer-audit.md)。
- **gate 阈值是设计选择**：绝对 edge 大于 0、块自助法下界大于 0、family quota 等均为作者协议参数，不是普适统计定理；不同成本口径、块长、样本长度会改变通过率，引用时必须连同口径一起报告。
- **QBX §4.5 的 gate 效力自述**：多数 confirmation 拒绝来自 pooled daily ICIR 不下降规则；三个预声明 single-family references 全部未过 gate（含后来新股票得分最高的 order-flow 模型）；63 个 confirmation days 分辨不了千分之几的 IC 差异（'at this effect size it protects against little while using about a fifth of the available days'）。因此 gate 阈值是设计选择、并非已验证有效的迁移增益机制。
- **执行边界**：`research_only` 与 `execution_authorized=false` 是硬边界；授权标记不能替代确定性风控与下单网关，参见[AI Agent 确定性边界](../06-research-systems/ai-agent-quant-boundaries.md)。
- **产业博客自检示意不是实盘业绩**：Man Group 的 `1.05 / 0.80 / 0.85` 是 2015-12-31 截断的示意校准，非实盘、非同行评审；只可说明“固定流程 + 好/坏/宽提示对照 + 公开失败率”的评估协议，不得外推为跨资产收益或模型能力排名（Claude 与 GPT 的相关性只是同主题提案多样性观察）。

## 关联卡片

- [6 层反过拟合与跨标的零重调审计框架](overfitting-six-layer-audit.md)
- [LLM 回测的时间污染：参数记忆、匿名化失真与双时态知识图谱 PIT 评估](llm-backtest-temporal-contamination-and-pit-evaluation.md)
- [量化代码自动化验证矩阵：前缀截断防前视单测、性质/差分测试与纸盘-实盘统计等价验收](automated-leakage-property-and-paper-live-testing.md)
- [LLM Agent 自主 Alpha 挖掘：CoCo-Alpha 的 POMDP/OPSD 与 QuantaAlpha v4 的演化修订](../09-indicators-factors/llm-agent-alpha-mining-coco-alpha-and-quantalpha.md)
- [Multi-Agent LLM 交易框架：TradingAgents 与 FinRobot 的架构边界与回测口径](../06-research-systems/multi-agent-llm-trading-frameworks-tradingagents-finrobot.md)
- [AI Agent 加密量化技术栈与确定性边界](../06-research-systems/ai-agent-quant-boundaries.md)
- [RD-Agent 与量化研究自动化层的定位边界](../06-research-systems/rd-agent-and-research-automation.md)
- [策略搜索目标函数套利、投研第二大脑与标的池变更账本](../08-agent-workflows/strategy-search-objective-gaming-and-audit-trail.md)
