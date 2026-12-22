---
id: case-falsification-log
title: "假设证伪日志与量化失败案例库：从 10 类失败机制到可执行回归测试"
domain: 07-postmortems-cases
subdomain: postmortem
kind: case-study
markets: [crypto-spot, crypto-perp, equities, futures, prediction-markets]
tags: [falsification, kill-filter, failure-library, failure-taxonomy, execution-realism, postmortem, microstructure]
evidence: empirical
sources:
  - "Neo, H. M. (2026-10-12). *Does Whale Activity Predict Bitcoin? A Pre-Registered Machine Learning Test.* QuantInsti EPAT Project, https://blog.quantinsti.com/does-whale-activity-predict-bitcoin-a-pre-registered-machine-learning-test-epat-project/（2026-12-22 读全文核验）"
  - "raphaelbgr/falsification-log (https://github.com/raphaelbgr/falsification-log)"
  - "Practitioner methodology on structured Quant Failure Libraries (10-class failure taxonomy & executable regression gate patterns)"
  - "Practitioner case notes on FX/CFD broker client-agreement restrictions (profit revocation, account freeze, withdrawal disputes) — 未核实自述层，仅作反模式登记"
  - "vilkovgr/0dte-strategies (MIT, https://github.com/vilkovgr/0dte-strategies — KNOWN-ISSUES.md & code/analysis/cost_units.py)"
updated: 2026-12-22
summary: "以“主动证伪而非寻找证据”为核心的量化研究纪律：结合 8 步否决清单、12 项杀伤测试与 10 类失败机制分类表，将历史亏损转化为 Markdown + JSONL + Python 可执行回归资产，杜绝高算力下重复犯错。"
---

# 假设证伪日志与量化失败案例库：从 10 类失败机制到可执行回归测试

> **核心判断**：量化研究的核心产出往往不是“发现 1 个有效策略”，而是**低成本、不可逆地证伪 99 个看似诱人的假信号**，并把证伪边界沉淀成可检索、可执行的回归测试资产；在 AI 能批量生成策略的时代，缺乏结构化失败案例库意味着研究效率越高、重复踩旧坑的效率也越高。

---

## 1. 事前筛查：假设杀伤滤网（`raphaelbgr/falsification-log`）

面对任何新交易想法（来自论文、社区帖子或盘感），在编写完整回测之前先过两道硬筛：

1. **8 步快速否决清单（Discard Checklist）**：核查是否存在清晰的对手方与经济机制、是否依赖未复权或幸存者数据、成本翻倍后是否必然归零、市场容量是否远低于目标资金、是否依赖无法落地的盘口撮合假设。
2. **12 项证伪测试（Kill Tests）**：为每项测试事前锁死 `FAIL` 硬阈值（执行现实主义、样本外坍塌、单笔离群依赖、费用敏感度、时间错位等），触发任意核心硬否决项立即归档为 `DEAD`，停止继续投入算力。

### 经典反面教训：K 线定价 vs 轮询执行的模型崩塌

该案例库记录了一个高频剥头皮策略在实盘 66 笔真实成交后出现账本级亏损，根因属于**事前本可测量的执行模型失败**：回测按 1 分钟 K 线价格假设成交，实盘却每 30 秒轮询一次，高波动资产在单根 1 分钟 K 线内部即发生剧烈闪崩，导致真实成交价远劣于 K 线采样价。当策略持仓周期或止损宽度接近 K 线颗粒度时，OHLCV 回测完全不可信，必须下沉到逐笔成交（tick / aggTrades）或盘口微结构回放。

---

## 2. 10 类失败机制分类法与知识库映射

把零散踩坑记录升级为可检索的 **量化失败案例库（Quant Failure Library）**，应按根本失效机制而非策略名称建档，每类直接挂载对应验真工具与反面案例：

| 失败机制类别 | 典型症状 | 对应的本库验真 / 排雷入口 |
| :--- | :--- | :--- |
| **1. 虚假 Alpha** | 收益来自市场 Beta、波动杠杆或纯随机性，而非信号预测力 | [反过拟合六层审计](../03-backtesting-validation/overfitting-six-layer-audit.md) |
| **2. Alpha 衰减** | 因子发表或拥挤后样本外归零（如隔夜漂移、Noise Area） | [隔夜收益与漂移消失实证](../02-strategies/equities/overnight-vs-intraday.md) |
| **3. 统计过拟合** | 网格搜参挑出幸存曲线、未做多重检验校正 | [Nefedov 2026 虚幻夏普案例](case-nefedov-2026-illusory-sharpe.md) |
| **4. 数据错误** | 未来函数、幸存者偏差、未复权除息、UTC/夏令时错位 | [时点数据与公司行为复权](../03-backtesting-validation/point-in-time-and-corporate-actions.md) |
| **5. 交易成本失控** | 点差、滑点、借券费、资金费率吞噬毛收益 | [滑点拆解与交易成本分析](../04-execution-microstructure/slippage-decomposition-tca.md) |
| **6. 执行失败** | 延迟导致的 Taker 成交选择性逆向偏差、单腿残仓、拒单 | [概率队列与双边延迟建模](../04-execution-microstructure/queue-position-and-latency-modeling.md) |
| **7. 程序故障** | 重复下单、并发状态竞态、平仓拆单失控、重连丢单 | [实盘 OMS 对账与崩溃恢复](../06-research-systems/live-oms-reconciliation-and-recovery.md) |
| **8. 风险模型失效** | 危机相关性趋 1、极端跳空穿止损、杠杆复利拖累 | [相关性崩溃与尾部分散失灵](../05-risk-portfolio/correlation-breakdown-and-diversification.md) |
| **9. 交易对手风险** | 平台破产、账户冻结、UMA 预言机争议、出金限制、客户协议利润撤销 | [FTX 2022 交易对手风险复盘](case-ftx-2022-counterparty-risk.md)；下节 2.1 |
| **10. 人为干预** | 盘中情绪化扛单、临时修改参数、手动绕过风控上限 | [交易前纪律检查闸门](../08-agent-workflows/pre-trade-discipline-gate.md) |

### 2.1 Class #9 的双变量审计：策略边际 ≠ 履约能力

FTX 型风险（交易平台破产、挪用客户资产）只覆盖了 Class #9 的一半。另一半在**零售外汇/CFD 经纪商**身上更常见也更隐蔽：不是“平台跑路”，而是**客户协议中对特定套利行为的限制条款**。常见风险类型包括：

| 限制类别 | 常见实务后果 |
| :--- | :--- |
| **延迟报价 / 错价套利限制** | 盈利单被判无效、利润撤销（仅退本金） |
| **奖励金滥用（bonus abuse）限制** | 追回赠金或返佣收益、冻结账户 |
| **出金审核与限制** | 出金争议、账户冻结或提现延迟 |

关键结论是双变量而非单变量：**即使策略的统计边际完全真实，经纪商的履约能力仍是独立变量**。实盘前应完成三步核查：

1. **协议尽调前置到回测阶段**：上线前逐条核查客户协议中的延迟/错价套利、奖励金及出金限制条款；
2. **小资金盈利后全额出金闭环测试**：用小额测试资金跑通“建仓 → 获利 → 全额出金”全流程并记录耗时，直接验证履约能力；
3. **分散交易对手**：**市场对冲消除不了对手方风险**——多空仓位能中和价格敏感度，但冲不掉“盈利是否会被撤销或拒绝出金”。

### 2.2 六环节失败分类 → 验证工具映射

把失败定位到“哪一个研究环节”，比汇总“最终亏了多少”更有操作价值。实务中常用以下六环节映射本库验真工具（与 [6 层反过拟合统计审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md) 互为补充）：

| 环节 | 该环节失败的表现 | 对应验真工具 |
| :--- | :--- | :--- |
| **1. Alpha 发现** | 信号无经济机制、收益实为 Beta 或波动敏感 | [反过拟合六层审计](../03-backtesting-validation/overfitting-six-layer-audit.md)第 1 层 + 本文 §1 的 8 步否决 |
| **2. 策略验证** | 样本外坍塌、参数尖峰、多重检验未校正 | [12 个回测陷阱](../03-backtesting-validation/twelve-backtest-pitfalls.md)、[前推与 CPCV](../03-backtesting-validation/walk-forward-and-cpcv.md)、[蒙特卡洛与置换](../03-backtesting-validation/monte-carlo-and-permutation-tests.md) |
| **3. 交易经济性** | 毛利被点差/滑点/资金费吃光，成本翻倍即归零 | [滑点拆解与 TCA](../04-execution-microstructure/slippage-decomposition-tca.md)、[回测引擎真实度](../03-backtesting-validation/backtest-engine-realism-pitfalls.md) |
| **4. 执行工程** | 延迟造成逆向选择、单腿残仓、拒单与重连丢单 | [概率队列与双边延迟](../04-execution-microstructure/queue-position-and-latency-modeling.md)、[OMS 对账与恢复](../06-research-systems/live-oms-reconciliation-and-recovery.md) |
| **5. 风险资金管理** | 危机相关性趋 1、穿仓、回撤超预算 | [相关性崩溃](../05-risk-portfolio/correlation-breakdown-and-diversification.md)、[回撤熔断](../05-risk-portfolio/drawdown-circuit-breakers-and-exit.md) |
| **6. 交易对手** | 盈利无法提取、利润撤销、账户冻结 | [FTX 2022 复盘](case-ftx-2022-counterparty-risk.md)、本文 §2.1 |

使用方式：**六环节逐项否决，不求和**。任一环节硬否决即应归档为 `DEAD`，而不是用其他环节的好结果去“平均”。报告失败时亦应标注具体归因环节（如“第 3 环节：交易经济性”），而不是只报一条净值曲线。

---

### 2.3 Class #5 交易成本量纲失控：只扣了 1/100 的半价差

`vilkovgr/0dte-strategies` 的 `bas` 是全价差占标的的比例小数，`reth_und` 却以百分数记账。直接减 `bas / 2` 只扣约 0.022 bp，正确值约 2.2 bp。把错误成本翻倍做压力测试也抓不到这个量纲错误。

**回归门禁**：以 `bas = 0.00044` 为测试输入，在加手续费前单独调用 `assert_percent_of_spot_scale()`，半价差守卫区间为 `[0.2 bp, 50 bp]`。

- **应通过**：`bas / 2 * 100` 得到百分数值 `0.022`，即 2.2 bp。
- **应拒绝**：漏乘 100 得到 `0.00022`，即 0.022 bp，须触发 `CostScaleError`。若先加量纲正确的 0.5 bp 手续费，错误合计 0.522 bp 反而落入区间。

---

## 3. 失败资产化架构：从“事后叹气”到可执行回归测试

单靠散文复盘无法阻断团队或 Agent 半年后重犯同样错误，生产级失败案例库应按三层资产维护：

1. **三层存储格式**：
   - **Markdown（人类审阅）**：记录原始来源与证据、策略类型与市场环境、原始盈利假设、实际失败结果、根因剖析与适用边界；
   - **JSONL（Agent / 程序检索）**：每条失败案例按固定 Schema 落行（`case_id`, `mechanism_class`, `evidence_tier`, `markets`, `kill_rule`, `regression_test_id`），在 AI 生成新策略或因子前强制做事前撞库检索；
   - **Python（可执行验证代码）**：把高频失败机制固化为不可绕过的自动回归测试。
2. **四类高杠杆可执行证伪测试**：
   - **反向信号测试（Signal Inversion）**：将入场方向整体取反；若正反方向扣除摩擦前都接近随机或同时亏损，说明盈亏由仓位/止损结构而非方向 Alpha 驱动。
   - **随机入场对照（Random Entry Benchmark）**：固定出场与仓位管理规则，用蒙特卡洛随机入场生成 1,000 条基准分布，检验原信号的真实统计增量。
   - **成本翻倍与条件延迟压力测试**：将费率/滑点翻倍并叠加 Taker 盈利单失败折扣，检验毛收益向净收益的塌缩斜率。
   - **订单状态机并发与幂等回归测试**：针对“重复触发平仓被拆成多次执行”或“撤单晚到引发重复开仓”等真实事故，直接写成确定性状态机单元测试，永久锁死防回归。
3. **四级证据污染隔离红线**：
   - 案例库必须显式区分 **`live`（实盘账本）**、**`backtest`（可复现回测）**、**`paper`（模拟盘）** 与 **`unverified_claim`（未经核实的社区自述）**，严禁把未核实的社交媒体盈亏宣称与实盘证据混排训练或检索。

---

## 失效方式与反面证据

1. **把失败案例库写成“情绪日记”而非可检索约束**：若记录只停留在“当时没忍住扛单了”而未提炼触发条件与自动化回归测试，半年后换个品种或由 Agent 重新研究时依然会 100% 复现同类亏损。
2. **用单一环境证伪过度推广到全市场**：某策略在 A 股 T+1 或高费率小盘加密币上证伪，不等于在零费率期货或美股机构盘口必然无效；每条封箱记录必须锁定标的、费率口径与时间窗，市场结构发生实质变化时才允许解封复测。
3. **混淆“未验证有效”与“已证伪无效”**：小样本（如几十笔交易）亏损可能是正常方差波动；在将方向标记为 `DEAD` 前须确认统计功效足以排除偶然噪声。

## 2026 增量：BTC 巨鲸预注册 ML 证伪（QuantInsti 2026-10-12）

QuantInsti 预注册 30 组配置（3 模型 × 5 特征组 × 2 阈值）、2020-11-15–2026-05-07 共 1,747 个交易日、20 折扩展前推、15 bps/边：开发期 15 组常规阈值全负；胜出组合逐折中位净 Sharpe +0.125 远低于 $N=30$ 的 DSR 门槛 +0.836；锁定留出期（197 天）净 Sharpe −1.37，仅约 3% 时间在场造成 −6.1% 低回撤幻觉。作为「预注册 + DSR 门禁 + 单次留出」的正面证伪样本，详见 [链上数据与 PIT 实证边界](../04-execution-microstructure/onchain-data.md)。

## 关联卡片

- [0DTE 卖波策略的半价差量纲与尾部风险](../02-strategies/options-volatility/0dte-short-vol-strategies-frictions-and-tail-risks.md)
- [回测引擎真实度 6 大失真陷阱](../03-backtesting-validation/backtest-engine-realism-pitfalls.md)
- [6 层反过拟合统计审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
- [案例拆解：clee12111/polymarket-autopsy](case-polymarket-autopsy.md)
- [实盘 OMS 对账与崩溃恢复](../06-research-systems/live-oms-reconciliation-and-recovery.md)
- [12 个回测陷阱](../03-backtesting-validation/twelve-backtest-pitfalls.md)
- [独立挑刺审查清单](../08-agent-workflows/hostile-quant-review-checklist.md)
