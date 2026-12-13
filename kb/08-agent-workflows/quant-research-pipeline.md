---
id: wf-quant-research-pipeline
title: "平台无关的量化策略 7 步研究流水线"
domain: 08-agent-workflows
subdomain: research-process
kind: checklist
markets: [multi-asset, crypto-perp, equities, futures]
tags: [workflow, pipeline, spec, backtest, walk-forward, paper-trading, graduation]
evidence: practitioner
sources:
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
  - "Practitioner / empirical research-hygiene synthesis (orthogonal diagnostic axes, fail-closed MTM reconciliation, data-touch accounting, and hash-bound blind review)"
  - "Kris Longmore / RobotWealth (2025-02-11), Assessing Market Effects: Monte Carlo Tests in Excel（以无参数蒙特卡洛置换检验剥离偶然性，并提示 i.i.d. 假设受自相关破坏）, https://robotwealth.com/whats-the-chance-that-a-market-effect-is-real-monte-carlo-permutation-tests-in-excel/"
  - "Kris Longmore / RobotWealth (2024-04), RW Pro Weekly Update: Crypto Carry Strategy Review（会员区内容未核验实盘净值；仅采纳公开摘要中“统计显著”与“扣费可执行”两道独立筛查原则）, https://robotwealth.com/rw-pro-weekly-update-5-april-2024-crypto-carry-strategy-review/"
updated: 2026-12-13
summary: "从松散交易想法到小资金实盘的 7 步闭环流程：假设规格化 → 文献转规则 → 诚实回测 → 滚动前推 → 独立挑刺评审 → 模拟盘带护栏验证 → 实盘复盘日志。"
---

# 平台无关的量化策略 7 步研究流水线

> **核心判断**：决定策略能不能活过实盘的，不是想法有多惊艳，而是每一步都有书面契约、可证伪门槛和独立复核，绝不跳过模拟盘或靠感觉上线。

---

## 7 步标准闭环

```mermaid
flowchart LR
    A[1 · 想法→书面规格] --> C[3 · 诚实回测]
    B[2 · 论文/帖子→规则] --> C
    C --> D[4 · 滚动前推与稳健性]
    D --> E[5 · 独立挑刺评审]
    E -->|修补| C
    E -->|通过| F[6 · 模拟盘 + 护栏]
    F --> G[7 · 复盘与交易日志]
    G -->|达毕业门槛| H[小资金实盘]
```

### 第 0 步：选题含金量分级（立项前排雷标尺）

写规格书之前，先用“是否存在真实定价无效率或微结构摩擦”给研究方向分档，避免把几周算力耗在教科书玩具上：

| 含金量档位 | 典型方向 | 核心判据 |
| :--- | :--- | :--- |
| **高价值区（优先投入）** | **信息扩散 / 跨资产动量溢出**（供应链、共享分析师、期权→现货、股→债）、**结构化微结构错价**（预测市场跨所/FLB、收盘集合竞价失衡、零费率做市队列博弈）、**低拥挤事件摩擦**（10-K 文本变动 *Lazy Prices*、解锁/分拆强制抛售） | 存在清晰的**制度摩擦、注意力分割或非知情强制资金流**，且能写出谁在对手盘稳定亏钱 |
| **工程基建区（按需复用，不当策略）** | 行情采集与清洗管道（Crypto/Equities Data Pipeline）、回测封装器、看板工具 | 解决工程可靠性，本身不产生 Alpha；应优先复用开源轮子，绝不把造管道当成策略研发 |
| **低含金量陷阱（切忌当实战主线）** | **直接用 LSTM/Transformer 预测次日收盘价**（易退化为 $\hat{P}_t \approx P_{t-1}$ 的伪高 $R^2$ 复读机）、**纯无摩擦 BSM / 蒙特卡洛期权教科书脚本**、无样本外检验的网红多指标堆叠打分 | 缺失真实市场摩擦、无套利曲面校准与对手盘经济学，纸面指标极好看但实盘零边际 |

### 第 1 步：想法 → 一页纸书面规格（Spec First）
在写任何回测代码前，先落盘写清 9 项：交易标的池、信号精确数学公式、入场与出场规则、仓位与杠杆算法、调仓频率、交易成本假设（含滑点与资金费）、对照基准、**以及什么结果会直接否决这个想法**（Pre-Registered Kill Gate）。

### 第 2 步：论文 / 社区帖子 → 可复现规则
提取原文献的精确规则、数据范围与样本区间，**逐条标出复现时必须补做的隐含假设**（例如调仓时间点、退市处理、借券/资金费），先排查数据挖掘嫌疑，再列样本外复现计划。

### 第 3 步：诚实回测（Honest Backtest）
- 信号严格仅用当期可得信息，下一根 K 线成交（`lag >= 1`）；
- 先在纯随机噪声/合成数据上跑通（好策略在随机噪声上绝不应表现出色，若出色立刻查未来函数）；
- 同时输出毛收益与净收益、全样本与留出样本、$t$ 统计量、最大回撤、换手率与 2× 成本压测。

### 上引擎前的两道独立闸门：置换检验与扣费可执行性（RobotWealth 实践）

中小资金最常见的浪费，是先花两个月搭回测引擎，再用它去证伪一个本可以在一个下午用几十行脚本筛掉的效应。RobotWealth 的公开做法是把筛选拆成**两道必须分开评估的闸门**：

- **闸门一，统计显著**：对简单市场效应（如日历/周内效应、永续资金费率套息）做无参数蒙特卡洛置换检验——把信号标签在时间轴上随机重排若干次，得到“纯运气”的收益分布，再看真实序列落在哪个分位。它不依赖正态假设与夏普标准误，也不需要完整引擎；但原文明确警示，基础随机重排假设收益近似 i.i.d.，存在显著自相关时须改用块自助法（Block Bootstrap）而非逐点洗牌，参见[蒙特卡洛路径重排、块自助法与 White 现实检验](../03-backtesting-validation/monte-carlo-and-permutation-tests.md)。
- **闸门二，扣费可执行**：显著性通过后，单独施加真实手续费、资金费、价差与最小下单量，检查扣费后是否仍有正期望、以及效应是否随公开与拥挤而衰减。

两道闸门不能合并成“净收益显著”一个问题：闸门一失败意味着想法本身没有信息量，应换假设；闸门二失败意味着市场已把效应套利掉或摩擦吃光，应换标的、换频率或换执行方式。混在一起评估，会让两类完全不同的病因互相掩盖，最后只剩“这个策略不行”这种无法行动的结论。

### 第 4 步：滚动前推与多维稳健性（Walk-Forward & Robustness）
只用历史窗口选参数、严格应用到下一段未见窗口并拼接样本外曲线；同步做参数邻域高原检验、分年度切片、离群剔除与未触碰跨标的盲测。

### 第 5 步：独立挑刺评审（Skeptic Review）
切换**全新干净上下文**（或由独立审查者）扮演挑剔的量化基金经理，按 [独立挑刺审查清单](hostile-quant-review-checklist.md) 逐项审计，输出明确裁定：`PASS` / `FIX` / `REJECT`。写代码的同一上下文严禁自我审批。

### 第 6 步：带护栏的模拟盘（Paper Trading）
接入真实行情但只走模拟账户，强制具备：幂等下单、日内最大亏损熔断开关、每笔下单与成交的只追加日志、以及每日收盘对账报告。先阅读 [AI 交易安全护栏原则](agent-trading-safety-guardrails.md)。

### 第 7 步：交易日志与实盘对账（Review & Journal）
每日/每周对比“计划入场 vs 实际成交”，量化滑点（bps）、规则遵守率、漏单原因与最昂贵的错误类型，持续回灌到知识库。

---

## 打破“优化到极限”幻觉：五维换维诊断清单（practitioner/empirical）

当策略在现有参数空间里反复微调阈值、叠加硬过滤仍无样本外增量时，研究员常误以为“策略已触及理论天花板”。实战中这往往不是 Alpha 耗尽，而是**困在单一优化轴的局部最优**。宣布策略饱和前，必须沿以下 5 条正交维度换维诊断：

| 诊断维度 | 核心诊断动作 | 典型破局机会 |
| :--- | :--- | :--- |
| **1. 1× 裸仓剥离** | 先去掉杠杆与复利放大，在 `1×` 裸仓（含真实手续费与资金费）上拆解原生信号期望、胜率、盈亏比与波动率拖累 | 区分“原生信号已枯竭”与“过杠杆放大 $\frac{1}{2}L^2\sigma^2$ 拖累”（见[波动率拖累与杠杆衰减](../05-risk-portfolio/volatility-drag-and-leverage-decay.md)） |
| **2. 执行摩擦轴** | 将全部成交成本（Taker 费率、价差、滑点、资金费）从净收益中单独剥离，在同订单意图样本上评估受控被动执行 | 用低过拟合自由度的执行降摩擦替代高自由度调参（见[Maker-First 被动限价执行](../04-execution-microstructure/maker-first-and-adverse-selection.md)） |
| **3. 零路径偏移条件缩仓** | 当单仓状态机中二元硬过滤因路径分叉失效时，改测仅调仓位不改路径的条件缩仓或最小名义占位单 | 精准截断低参与度/负期望子桶敞口而不破坏主状态机路径（见[零路径偏移条件缩仓](../05-risk-portfolio/path-preserving-conditional-sizing.md)） |
| **4. 跨标的与组合宽度轴** | 停止在单标的上死抠小数位参数，评估同机制跨低相关标的或异构策略家族组合带来的有效宽度提升 | 通过降低组合方差直接抬高凯利安全杠杆与风险调整收益 |
| **5. 亏损病因分桶归因** | 按行情体制、持仓时长、成交量分位、跳空与资金费分桶定位亏损来源，禁止黑箱全样本网格搜参 | 先用 [交易亏损病因体检](../03-backtesting-validation/trade-loss-forensics.md) 分清可修工程漏点与不可消除的策略风格税 |

---

## 研究防呆工程门禁：Fail-Closed 对账、触达域记账与三段命名盲审（practitioner/empirical）

上述 7 步流程在高频迭代中容易被工具口径漂移和隐性样本污染击穿，需配齐三道硬性工程纪律：

1. **Fail-Closed 统一逐分钟盯市（MTM）+ 资金费对账门禁**：
   - 凡跨脚本、跨引擎（如主回测引擎 vs 独立验真脚本）评估或排序候选方案，必须统一到同一逐分钟（或同最细粒度）盯市净值口径，并全额计入交易手续费、滑点与资金费/融资成本。
   - 门禁必须自动交叉核对逐笔已实现盈亏总和、资金费累计项与 MTM 曲线终点及最大回撤；一旦偏差超出预设数值容差，**硬失败阻断（Fail-Closed）**，严禁静默跳过或拿未对齐的近似指标继续选优。
2. **触达域记账（Data-Touch Accounting）**：
   - 维护显式的数据触达台账，严格区分**已触达发现域**（Discovery）、**内部验证域**（Validation）与**零触达盲测域**（Sealed Holdout / Untouched Assets）。
   - 任何被探查画图、筛选失败思路或做过消融对照的时间窗与标的，必须立即登记为“已触达”并计入多重检验试验总数 $N_{\text{total}}$（见[6 层反过拟合审计](../03-backtesting-validation/overfitting-six-layer-audit.md)），严禁事后回填冒充未触碰样本外验证。
3. **三段候选命名 + 哈希绑定异构盲审**：
   - 候选方案按生命周期采用三段显式命名与状态隔离：**探索草案（Draft / Hypothesis）** → **冻结候选（Frozen Candidate，锁定规则代码与参数快照进入盲测）** → **准入版本（Promoted / Production）**，杜绝把仍在调参的草案直接当作准入候选评审。
   - 进入第 5 步独立审查时，将规则规格、核心源码/配置与评估产物的**确定性内容哈希**（如 SHA-256 指纹）写入审稿输入清单，并交由**零写码上下文的独立审查者或异构模型**盲审，彻底阻断“审旧交新”与同一上下文确认偏差。

---

## 模拟盘准出参考门禁与失效边界（工程操作纪律，非统计毕业定理）

> 上线前需结合策略频率、持仓相关性与目标置信度事前写死准出契约；以下为低频/中频起步阶段常见的**工程底线参考**（不可误当统计显著性证明）：
> 1. **运维与执行稳定性底线**：至少跑满一个完整实盘运维周期（例如数周至两个月或数十笔闭环单，具体取决于策略频率与样本独立性），且最近 2 周零规则违背、零未解释状态异常；
> 2. **执行摩擦对齐**：模拟/影子盘实测平均滑点与成交率不劣于回测成本假设（若明显偏离，优先用 [交易亏损病因体检](../03-backtesting-validation/trade-loss-forensics.md) 查执行落差）；
> 3. **尾部资金隔离**：初始小资金仓位足够小，确保触发日内熔断时的最坏亏损严格控制在可承受净资产上限内（如 1%–2% 工程红线）。
>
> **失效边界**：
> - **小样本伪毕业**：30 笔交易或 2 个月在统计上远不足以验证夏普（夏普抽样标准误与 $1/\sqrt{T}$ 成反比），只能验证**工程通路与执行摩擦**，不可替代 [6 层反过拟合审计](../03-backtesting-validation/overfitting-six-layer-audit.md)；
> - **同一上下文自审**：跳过独立上下文第 5 步会让确认偏差穿透全流程。

---

## 关联卡片

- [独立挑刺审查清单](hostile-quant-review-checklist.md)
- [AI 交易安全护栏原则](agent-trading-safety-guardrails.md)
- [回测发车前检查清单](../03-backtesting-validation/preflight-checklist.md)
- [6 层反过拟合统计审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
- [单仓位状态机的零路径偏移条件缩仓与最小名义占位单](../05-risk-portfolio/path-preserving-conditional-sizing.md)
- [波动率拖累 Volatility Drag、杠杆 ETF 复利损耗与再平衡溢价 / 波动率收割](../05-risk-portfolio/volatility-drag-and-leverage-decay.md)
- [Maker-First 被动限价执行与逆向选择控制](../04-execution-microstructure/maker-first-and-adverse-selection.md)
- [RAG 与 LLM 在量化投研中的合规使用边界与反模式](rag-and-llm-in-quant-research.md)
- [信息扩散与动量溢出：供应链、复杂集团、地理与共享分析师传导](../02-strategies/equities/information-diffusion-and-lead-lag-spillovers.md)
