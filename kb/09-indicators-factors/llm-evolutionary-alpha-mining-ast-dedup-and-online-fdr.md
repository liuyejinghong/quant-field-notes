---
id: ind-llm-evolutionary-alpha-mining-ast-dedup-and-online-fdr
title: "LLM 演化因子挖掘的 AST 去重与序贯在线 FDR：AlphaAgent、R&D-Agent-Quant 与 LORD / SAFFRON"
domain: 09-indicators-factors
subdomain: alpha-mining
kind: concept
markets: [equities, multi-asset, crypto-perp]
tags: [llm-alpha-mining, ast-regularization, alphaagent, rd-agent-quant, online-fdr, lord, saffron, multiple-testing]
evidence: peer-reviewed
sources:
  - "Tang et al. (KDD 2025), AlphaAgent: LLM-Driven Alpha Mining with Regularized Exploration to Counteract Alpha Decay, arXiv:2502.16789, DOI 10.1145/3711896.3736838"
  - "RndmVariableQ/AlphaAgent (license=null) — 仅登记许可证状态，零代码摘录"
  - "Li et al. (NeurIPS 2025), R&D-Agent-Quant: A Multi-Agent Framework for Data-Centric Factors and Model Joint Optimization, arXiv:2505.15155"
  - "microsoft/RD-Agent (MIT) — rdagent 源码审计：app/qlib_rd_loop/conf.py、scenarios/qlib/developer/factor_runner.py、components/coder/factor_coder/evolving_strategy.py、components/coder/CoSTEER/evolving_strategy.py"
  - "Wu et al. (2026), CoCo-Alpha, arXiv:2612.23219v1 (cs.LG, 14 Dec 2026) — arXiv HTML/abs（未见代码仓库链接）"
  - "Han et al. (2026), QuantaAlpha: An Evolutionary Framework for LLM-Driven Alpha Mining, arXiv:2602.07085v1–v4 (q-fin.ST)"
  - "Javanmard & Montanari (2018), Online Rules for Control of False Discovery Rate and False Discovery Exceedance, Annals of Statistics 46(2), 526–554"
  - "Ramdas, Zrnic, Wainwright & Jordan (2018), SAFFRON: an Adaptive Algorithm for Online Control of the False Discovery Rate, ICML 2018, PMLR 80, 4286–4294"
updated: 2026-12-20
summary: "LLM 演化挖因子要么同构换皮、要么在数百次自主试验中忘记多重检验；AST 相似度与复杂度正则只能防重复，必须再叠加序贯在线 FDR（LORD / SAFFRON）预算闸门才算统计闭环。"
---

# LLM 演化因子挖掘的 AST 去重与序贯在线 FDR：AlphaAgent、R&D-Agent-Quant 与 LORD / SAFFRON

> **核心判断**：让 LLM 自主演化因子，最常见的结果不是发现新 Alpha，而是**同构换皮**与**多重检验失忆**：模型换个变量名、做等价代数变形，反复产出高度拥挤的旧因子；或者在连续几百上千次提议中不断挑“看起来 IC 最高”的表达式，却从不登记试验次数、也不做序贯错误发现率预算管理。结构正则化（AST 去重、复杂度约束、假设一致性）能压低重复与爆炸，但它不能替代统计学校正；真正给自主 Agent 套上闸门的，是**在线 FDR 控制**。

---

## 1. LLM 演化挖因子的两类核心失效

| 失效模式 | 具体表现 | 后果 |
| :--- | :--- | :--- |
| 同构换皮 | 改变量名、交换等价代数形式、套一层不改变排序的单调变换，反复产出高度相似因子 | 因子池看似丰富，实际暴露高度重叠；组合分散化与容量评估全部失真 |
| 多重检验失忆 | 自主 Agent 连续生成数百上千个候选公式并挑最优，却不维护试验池计数与序贯错误率预算 | 选中的“冠军”是噪声极值；样本外 IC 与回测收益系统性衰减 |

传统 GP/RL 因子挖掘的风险类似，但 LLM 的速度与语言改写能力让**重复披着“新假设”的外衣**更容易通过人工审阅。因此评估 LLM 挖因子系统，必须同时检查：**结构层有没有去重与复杂度约束，统计层有没有把每一次看过的候选计入多重检验预算**。

---

## 2. 结构正则化与因子-模型联合演化

### 2.1 AlphaAgent：AST 原创性、假设一致性与复杂度三道约束

Tang et al. (KDD 2025, `arXiv:2502.16789`) 的 AlphaAgent 在收益目标上加入结构正则化：

$$\max\ L(f(X), y) - \lambda R_g(f, h)$$

其中 $f$ 是候选因子表达式，$h$ 是 LLM 提出的假设，$R_g$ 聚合三类约束：

1. **AST 原创性相似度正则**：比较候选因子与已有因子在抽象语法树（AST）上的最大公共子树，抑制高相似度的同构换皮；
2. **假设-因子语义一致性**：由 LLM 评估候选因子是否真的实现了所提出的经济假设，而不是输出与假设无关的统计巧合；
3. **AST 复杂度与参数数量约束**：限制表达式树规模与参数个数，抑制无意义的复杂嵌套。

作者自报实验覆盖 CSI 500 与 S&P 500，区间为 **2021-01-01 至 2024-12-31**：

- 有效因子命中率 **0.29** 对比无约束 **0.16**（提升 **+81%**），同时少用 **30%** token；
- CSI 500 录得 IC **0.0212**、ICIR **0.1938**；
- S&P 500 录得 IC **0.0056**、ICIR **0.0552**。

以上均为**作者自报基准，未经独立复现**；`RndmVariableQ/AlphaAgent` 为 `license=null`，本卡只登记其许可证状态，零代码摘录，不可再分发或商用。

### 2.2 R&D-Agent-Quant：多 Agent 联合优化因子与模型

Li et al. (NeurIPS 2025, `arXiv:2505.15155`) 的 R&D-Agent-Quant 以及 `microsoft/RD-Agent`（MIT）源码体现了另一种结构：用 `Co-STEER` 代码生成 Agent、知识森林与上下文双臂老虎机（contextual two-armed bandit，采用 linear Thompson sampling）在**因子路径**与**模型路径**之间协同分配探索预算。源码审计中的关键落点：

- `rdagent/app/qlib_rd_loop/conf.py` 定义 CSI 300 数据划分：训练 **2008-01-01 至 2014-12-31**、验证 **2015-01-01 至 2016-12-31**、测试 **2017-01-01 至 2020-08-01**；
- `components/coder/factor_coder/evolving_strategy.py` 实现 `FactorMultiProcessEvolvingStrategy`，`components/coder/CoSTEER/evolving_strategy.py` 提供多进程演化循环，查询 Co-STEER 历史成功/失败知识并生成反馈；
- 作者自报约 **2×** ARR、少用 **70%** 因子、成本低于 \$10（Table 1 最佳 IC **0.0532**、ARR **14.21%**、IR **1.74**；`RD-Factor` 从 Alpha20 起步，用 **22%** 因子逼近 Alpha158/360 的 IC）。这些均为作者自报口径，不是独立复现的实盘保证。

### 2.3 源码级去重闸门只解决相似度，不解决多重检验

`scenarios/qlib/developer/factor_runner.py` 对候选新特征与 SOTA 特征计算 IC，并仅保留 `IC_max < 0.99` 的候选（即 `IC_max >= 0.99` 被过滤）。这能拦住近乎重复的表达式，但**高相关性过滤不等同于统计学多重检验校正**：

- `IC_max < 0.99` 只约束新因子与当前 SOTA 的线性相关/IC 重合，不约束“看过多少个候选才挑出这个”；
- 一个因子只要和 SOTA 的 IC 相关低于 0.99 就能进入候选池，Agent 仍可在数百个低相关但无效的因子中选出偶然最优；
- 去重不扣换手、不检查微盘暴露，也不修正重叠时间窗口带来的相关性。

### 2.4 邻近路线：CoCo-Alpha 与 QuantaAlpha v4

两条更近的 LLM / Agent 演化路线可以作为本卡结构正则化的对照，但机制与数字不在此重复，详见[LLM Agent 自主 Alpha 挖掘卡](llm-agent-alpha-mining-coco-alpha-and-quantalpha.md)：

- **CoCo-Alpha**（Wu et al., 2026, `arXiv:2612.23219v1`）：把 Alpha 挖掘建为 POMDP 长程 agentic 任务，用单一 4B LLM Agent 结合 alpha-skill SFT、OPSD token 级自蒸馏与 GRPO；论文未见公开代码仓库链接，结果属作者自报、未独立复现；
- **QuantaAlpha v4**（Han et al., 2026, `arXiv:2602.07085v1–v4`）：以轨迹级 mutation / crossover、hypothesis–description–expression–code 语义一致性、复杂度与 AST 冗余过滤约束演化；其 v1/v2→v3/v4 头条数字大幅修订，且仓库 `license=null`，均不能当作已独立复现结论。

它们补强了“结构去重 + 轨迹级演化”，但没有替代本卡的在线 FDR 预算闸门：两者在论文中均未给出全量试验计数与序贯错误率校正口径，不能据此宣称已解决自主 Agent 的多重检验问题。

---

## 3. 序贯在线 FDR：给自主 Agent 套上统计学预算闸门

### 3.1 为什么离线 BH / DSR 不够

离线 BH 或 DSR 假设研究者一次性提交固定 $N$ 组试验，然后统一做多重检验校正。但 LLM 演化 Agent 是**逐轮、流式地提出新假设**：每一步看到反馈后决定下一步生成什么，试验总数事先未知，且看过的每个候选都影响后续搜索方向。此时离线方法要么无法事前确定 $N$，要么在连续监控下失去错误率保证；需要的是**在线 FDR（Online FDR）**，用 $\alpha$-wealth 预算机制约束无限序列上的错误发现比例。

### 3.2 广义 $\alpha$-investing 与 `LORD1`

Javanmard & Montanari (2018, *Annals of Statistics* 46(2), 526–554) 给出广义 $\alpha$-investing 财富更新：

$$W(0) = w_0, \qquad W(j) = W(j-1) - \phi_j(R_1^{j-1}) + R_j \psi_j(R_1^{j-1}), \qquad R_j = \mathbf{1}\{p_j \le \alpha_j\}$$

其中 $R_1^{j-1}$ 表示前 $j-1$ 步的拒绝历史，$R_j = 1$ 表示第 $j$ 个原假设在显著性阈值 $\alpha_j$ 下被拒绝（即发现因子）。$W(j)$ 是可用于后续检验的显著性财富预算：每次检验均扣除预算 $\phi_j$，仅在拒绝（$R_j = 1$）时获得财富回报 $\psi_j$。

`LORD1` 取非增权重序列 $\{\gamma_i\}$ 且 $\sum_{i=1}^{\infty} \gamma_i = 1$：

- **首次发现之前**：$\alpha_i = \gamma_i w_0$；
- **首次发现之后**：$\alpha_i = \gamma_{i - \tau_i} b_0$，其中 $\tau_i$ 是第 $i$ 步之前最近一次发现发生的时刻。

直观理解：如果 Agent 一直提出无效因子、始终没有拒绝发生，权重索引随时间差增大而沿非增序列下滑，显著性门槛 $\alpha_i$ 单调收紧，迫使后续候选付出越来越高的统计门槛；一旦出现一次真实拒绝，就重置到 $\gamma_1 b_0$ 附近的较高预算，再继续衰减。该保证依赖真零假设下的独立性与合适的 $p$ 值分布条件。

**数值特例自检**：取目标 FDR $\alpha = 0.10$，设 $w_0 = 0.05$、$b_0 = 0.05$（满足 $w_0 + b_0 \le \alpha$），并取 $\gamma_i = 1/[i(i+1)]$。该序列非增且 $\sum_{i=1}^{\infty} \gamma_i = 1$，$\gamma_1 = 0.5$、$\gamma_2 = 1/6$、$\gamma_3 = 1/12$。

- 若首步之前无发现：$\alpha_1 = 0.5 \times 0.05 = 0.025$；若 $p_1 = 0.90$ 未拒绝，则 $\alpha_2 = \gamma_2 w_0 \approx 0.00833$，$\alpha_3 = \gamma_3 w_0 \approx 0.00417$，门槛随时间差收紧。
- 若第 1 步 $p_1 = 0.02 \le \alpha_1$ 触发拒绝（$\tau = 1$）：第 2 步 $\alpha_2 = \gamma_{1} b_0 = 0.025$；若 $p_2 = 0.20$ 未拒绝，则第 3 步 $\alpha_3 = \gamma_{2} b_0 \approx 0.00833$，第 4 步 $\alpha_4 = \gamma_{3} b_0 \approx 0.00417$。符号方向检查：$p_1 = 0.02$ 被 $0.025$ 拒绝，$p_2 = 0.20$ 未被 $0.025$ 拒绝，逻辑一致。

### 3.3 自适应在线 FDR：`SAFFRON`

Ramdas, Zrnic, Wainwright & Jordan (2018, *ICML* PMLR 80, 4286–4294) 提出 SAFFRON，在在线 FDR 控制中利用“候选 $p$ 值”信息提高检验功效：

- 设定目标 FDR $\alpha$、候选阈值 $\lambda_c \in (0, 1)$（原文记作 $\lambda$，此处加下标区分第 2.1 节正则权重）、初始财富 $W_0 < (1 - \lambda_c)\alpha$，以及非增权重序列 $\sum_{j=1}^{\infty} \gamma_j = 1$；
- 定义候选指示 $C_t = \mathbf{1}\{P_t \le \lambda_c\}$；
- 首个检验阈值 $\alpha_1 = \min\{\gamma_1 W_0, \lambda_c\}$；
- 后续阈值 $\alpha_t = \min\{\lambda_c, \tilde{\alpha}_t\}$，其中 $\tilde{\alpha}_t$ 沿索引 $\gamma_{t - \tau_k - C_{k+}}$ 分配财富（$\tau_k$ 为第 $k$ 次拒绝时刻，$C_{k+} = \sum_{i=\tau_k+1}^{t-1} C_i$ 为 $\tau_k$ 之后的候选个数）：首次拒绝前使用 $W_0$，其后每次拒绝按 ICML 2018 PMLR 80 口径赚取 $(1 - \lambda_c)\alpha$ 财富（注：arXiv v2 修订版将初始条件与首次回报改写为 $W_0 < \alpha$、首拒补足 $\alpha - W_0$，自适应索引机制不变）。

与 `LORD1` 的关键差异在于财富消耗与衰减索引推进的方向：**候选（$P_t \le \lambda_c$）计入 $C_{k+}$，不消耗财富且冻结衰减索引 $t - \tau_k - C_{k+}$；只有非候选（$P_t > \lambda_c$）才消耗财富并推进衰减索引**。因此当候选密集出现时，SAFFRON 的检验水平不衰减（相对 `LORD1` 按总步数 $t - \tau_k$ 衰减更激进），从而在保持在线 FDR 控制的同时获得更高检验功效。

---

## 4. 失效方式与边界

- **独立性 / 超均匀 $p$ 值假设会被因子池破坏**：在线 FDR 的保证依赖真零假设下的独立性或特定依赖条件；但重叠时间窗口、同源行情与高度相关因子池会让 $p$ 值相关，直接套用理论阈值可能低估 FDR。实证中应做分块、去相关或保守校准。
- **结构去重拦不住换手与微盘暴露**：`IC_max < 0.99` 的相似度过滤或 AST 子树约束，只能拦截“表达式长得像”，无法拦截“因子表达式不同但都暴露于高换手、不可成交微盘”。奖励函数仍必须显式扣除换手成本与冲击成本，并检查容量与成交假设。
- **测试窗落在 LLM 训练语料内**：`R&D-Agent-Quant` 默认测试窗截止于 **2020-08-01**，落在当下旗舰 LLM 的训练语料范围内，存在参数记忆污染风险；历史测试区间的高 IC 不能直接当作真样本外能力，详见[LLM 回测时间污染卡](../03-backtesting-validation/llm-backtest-temporal-contamination-and-pit-evaluation.md)。
- **作者自报基准不是实盘结论**：AlphaAgent 与 R&D-Agent-Quant 的命中率、IC、ARR、成本数字均为作者自报口径，未经独立复现；不同市场、成本模型与执行约束下结论可能显著变化。
- **许可证边界**：`RndmVariableQ/AlphaAgent` 为 `license=null`，零代码摘录；无许可证学术仓不可再分发或商用，也不能把论文指标当作可直接部署的产品承诺。
- **在线 FDR 不解决搜索偏差之外的泄漏**：如果候选生成阶段偷看了测试期、或奖励函数本身用了未来数据，再严格的多重检验也只是对虚假 $p$ 值做校正；必须先把 PIT 数据与奖励管线审计干净。

---

## 关联卡片

- [公式化因子自动挖掘（GP / RL / LLM）：搜索空间、奖励设计与多重检验陷阱](formulaic-alpha-mining-gp-rl-pitfalls.md)
- [强类型遗传规划与多目标演化因子挖掘：量纲约束、抗树膨胀、NSGA-II 与 GP-LLM 混合架构](typed-gp-and-multiobjective-alpha-mining.md)
- [6 层反过拟合审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
- [LLM 回测的时间污染：参数记忆、匿名化失真与双时态知识图谱 PIT 评估](../03-backtesting-validation/llm-backtest-temporal-contamination-and-pit-evaluation.md)
- [RD-Agent 与量化研究自动化层的定位边界](../06-research-systems/rd-agent-and-research-automation.md)
- [2023–2025 协同式 RL、动态组合与人机交互 Alpha 挖掘谱系：AlphaGen、AlphaQCM、AlphaForge 与 Alpha-GPT](synergistic-rl-alpha-mining-alphagen-alphaqcm-alphagpt.md)
- [LLM Agent 自主 Alpha 挖掘：CoCo-Alpha 的 POMDP/OPSD 与 QuantaAlpha v4 的演化修订](llm-agent-alpha-mining-coco-alpha-and-quantalpha.md)
