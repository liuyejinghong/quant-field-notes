---
id: ind-llm-agent-alpha-mining-coco-alpha-and-quantalpha
title: "LLM Agent 自主 Alpha 挖掘：CoCo-Alpha 的 POMDP/OPSD 与 QuantaAlpha v4 的演化修订"
domain: 09-indicators-factors
subdomain: alpha-mining
kind: concept
markets: [equities]
tags: [llm-alpha-mining, coco-alpha, quantalpha, agentic-alpha-mining, pomdp, grpo, opsd, evolutionary-search, ast-regularization, multiple-testing]
evidence: empirical
sources:
  - "Wu et al. (2026), CoCo-Alpha, arXiv:2612.23219v1 (cs.LG, 14 Dec 2026) — arXiv HTML/abs（未见代码仓库链接）"
  - "Han et al. (2026), QuantaAlpha: An Evolutionary Framework for LLM-Driven Alpha Mining, arXiv:2602.07085v1–v4 (q-fin.ST)"
  - "QuantaAlpha/QuantaAlpha (GitHub, license=null) — 仓库与配置审计：README.md、configs/backtest.yaml、configs/experiment.yaml（仅作行为审计，零代码摘录）"
updated: 2026-12-20
summary: "CoCo-Alpha 把 Alpha 挖掘建为 POMDP，用 alpha-skill 自蒸馏联合 GRPO；QuantaAlpha v4 用轨迹级变异/交叉与 AST 冗余过滤，但头条 IC/ARR/超额较 v1/v2 大幅修订，均属作者自报、未独立复现。"
---

# LLM Agent 自主 Alpha 挖掘：CoCo-Alpha 的 POMDP/OPSD 与 QuantaAlpha v4 的演化修订

> **核心判断**：这两项工作把 LLM 从“一次性写公式”推进到**长程 Agent 决策或轨迹级演化搜索**：CoCo-Alpha 用 POMDP 与 alpha-skill 自蒸馏把奖励、探索和技能对齐到单个 4B Agent；QuantaAlpha v4 用轨迹级变异/交叉、语义一致性与复杂度/冗余约束替代朴素生成。但它们都是**作者自报的 A 股回测口径、未独立复现**，且 QuantaAlpha 的 v1/v2 与 v3/v4 头条数字出现数倍下修——引用旧数字等同于引用过期结论，任何数字都不能当实盘收益。

---

## 1. CoCo-Alpha：POMDP 长程 Agent 与 alpha-skill 自蒸馏

CoCo-Alpha（Wu et al., 2026, `arXiv:2612.23219v1`）将 Alpha 挖掘建模为**部分可观测马尔可夫决策过程**（POMDP）的长程 agentic 任务。其主体是单一 LLM Agent `CoCo-Alpha-4B`，由 `Qwen3-4B-Thinking` 初始化，而不是多 Agent 分工。

### 1.1 训练与奖励机制

- **alpha-skill SFT + OPSD token 级自蒸馏**：同一策略在带 alpha-skill 的上下文下作为 teacher，在原上下文下作为 student；两者之间的 stop-gradient gap 经 $\sigma(\beta \Delta)$ 门控（sigmoid 门控），并与 GRPO 联合优化；actor 与 researcher 共享参数。
- **奖励构成**：含 syntax / degenerate 的几何惩罚、valid skeleton 覆盖 $K = 3$、以及 IR 质量加权的探索 / 一致性 / 表现项；其中 IR 是**含交易成本回测口径**，不是扣费前预测相关。
- **定位**：技能蒸馏与 GRPO 共同作用，把“先验技能 + 在线探索 + 表现反馈”压进同一个 4B 参数模型；这是单 Agent 路线的核心工程差异。

### 1.2 作者自报结果与数据窗口

数据期为 CSI300 / CSI500 的 2023-01 至 2025-12；**训练仅使用 2023 年**，论文口径下窗口内为 2023-01-01 至 2024-01-01，窗口外为 2024-02 至 2025-12，按 5 日调仓做多 Top10%。主表 Table 1 为 CSI500 窗口内（2023-01-01 至 2024-01-01）Alpha158 test seeds，Table 2 为窗口外（2024-02 至 2025-12）Alpha158 test seeds；所有方法进化同一批 seed alphas，对每个方法按 **in-window IR** 排名取 top-10 alphas，z-score 后等权合成。

| 指标 | 窗口内（2023-01 至 2024-01） | 窗口外（2024-02 至 2025-12） | 变化 |
| :--- | :---: | :---: | :---: |
| AER | $0.582$ | $0.407$ | $-0.175$（$-30.07\%$） |
| IR | $5.433$ | $3.657$ | $-1.776$（$-32.69\%$） |
| MDD | $-0.021$ | $-0.040$ | 回撤幅度 $+90.48\%$ |

上表头条来自训练变体 v8p2。窗口外（2024-02 至 2025-12，Alpha158 test seeds）同批其它变体给出反证：v6 AER $0.123$ / IR $1.033$，v7 $0.075$ / $0.838$，v8p1 **$-0.042$ / $-0.550$**（论文自述 “not all training variants generalize: v8p1 obtains a negative AER of $-0.042$”）。因此存在**训练变体选择偏差**：不能把 v8p2 头条当作先验稳健结果，也不得忽略窗口内排序带来的选择效应。

论文给出的对照：`Qwen3-4B-Thinking` 窗口外 AER 为 $-0.207$、IR 为 $-2.537$；全部基线窗口外 AER 与 IR 为负，且多数 IC 近零或为负。需要注意两点：其一，训练仅 2023 年而窗口内也是 2023，**不能把窗口内结果当独立样本外**；其二，作者自承实验仅覆盖 A 股且对奖励设计敏感，论文未见公开代码仓库链接，数字未独立复现。

---

## 2. QuantaAlpha v4：轨迹级演化与版本修订

QuantaAlpha（Han et al., 2026, `arXiv:2602.07085v1–v4`）是另一条 LLM 演化因子挖掘路线，核心不是单 Agent 的 POMDP 策略梯度，而是对演化轨迹做**局部改写与片段重组**。

### 2.1 方法要点

- **轨迹级 mutation**：定位导致次优结果的步骤，冻结其前缀后做局部 `Refine`；
- **轨迹级 crossover**：把不同轨迹中的高奖励片段重新组合；
- **语义一致性校验**：校验 hypothesis–description–expression–code 链路的一致性；
- **复杂度与冗余约束**：复杂度定义为 $\mathcal{C}(f) = \alpha_1 \cdot SL(f) + \alpha_2 \cdot PC(f) + \alpha_3 \cdot \log(1 + |F_f|)$，其中 $SL$ 为 symbolic length（符号长度）、$PC$ 为 free parameters（自由参数数）；并用 AST 最大公共子树做冗余过滤，同时对验证集做高相关过滤。
- **验证设置**：CSI300 切分为训练 2016-01-01 至 2020-12-31、验证 2021 年、测试 2022-01-01 至 2025-12-26；约 150 个验证因子经同一 LightGBM 评估。

### 2.2 头条数字的两套版本（必须区分）

| 指标 | v1/v2 摘要 | v3/v4 摘要 | 修订幅度（算术核算） |
| :--- | :---: | :---: | :---: |
| IC | 0.1501 | 0.0472 | $-0.1029$（$-68.55\%$） |
| ARR | 27.75% | 4.68% | $-23.07$ 个百分点（$-83.14\%$） |
| MDD | 7.98% | 11.8% | $+3.82$ 个百分点 |
| 迁移累计超额（CSI500） | 160% | 40.28% | $-119.72$ 个百分点（$-74.83\%$） |
| 迁移累计超额（S&P 500） | 137% | 19.1% | $-117.90$ 个百分点（$-86.06\%$） |

两套数字均出自同一论文不同版本的作者摘要，且均在 `GPT-5.2` 模型口径下报告。**若引用 IC 0.1501 / ARR 27.75% / MDD 7.98% 或 160% / 137%，引用的是 v1/v2 旧口径，不得当作 v4 结果**；v3/v4 的新数字仍属作者自报、未独立复现。

**基线对比上的反面口径**：v4 Table 1（CSI300）中 QuantaAlpha (GPT-5.2) 的 ARR 为 $4.68\%$，低于 TRA 的 $6.81\%$、LSTM 的 $6.01\%$ 与 Transformer 的 $5.21\%$；MDD $11.80\%$ 差于 TRA 的 $8.51\%$、但好于 LSTM 的 $14.81\%$ 与 Transformer 的 $13.81\%$。QuantaAlpha 的领先项是 IC / ICIR 等因子预测指标，而不是策略层 ARR，不能写成 ARR / MDD 全面优于全部基线。

### 2.3 开源仓库与配置审计

`QuantaAlpha/QuantaAlpha`（GitHub）实测 stars 1,732、forks 325、默认分支 `main`、最后推送 2026-06-29、`license=null`；根目录无 `LICENSE` 文件，但 README 展示 MIT 徽标，形成**许可证声明冲突**，不能据此认定已获 MIT 授权，也不摘录或再分发代码。配置审计结果：

- `configs/backtest.yaml`：Qlib `region cn`、`market csi300`；训练 2016-01-01–2020-12-31、验证 2021、测试 2022-01-01–2025-12-26；特征/标签用 `CSRankNorm`；`TopkDropoutStrategy` 的 `topk=50`、`n_drop=5`（即每期最多替换 $5/50 = 10\%$ 持仓）；`open_cost=0.0005`、`close_cost=0.0015`（买卖双边往返合计 0.20%：买 0.05% + 卖 0.15%）、`min_cost=5`、`limit_threshold=0.095`；
- `configs/experiment.yaml`：`consistency_enabled=false`、`complexity_enabled=true`、`redundancy_enabled=true`、`max_rounds=3`、`num_directions=2`。论文叙述了语义一致性机制，而仓库默认配置关闭该开关，复现时须核对实际运行配置；按默认配置运行不等于复现论文搜索预算（`factors_per_hypothesis: 1` vs 论文 3；默认 `max_rounds=3` / `num_directions=2` vs 论文 10 方向 5 轮）；
- v4 附录给出交易成本 0.05% 买 + 0.15% 卖，与仓库 `open_cost=0.0005` / `close_cost=0.0015` 口径一致；报告 1.8M tokens/run、约 20 小时/次运行（hosted LLM API + CPU 因子评估/回测，无需本地 GPU）、10 方向 5 轮；作者在 v4 承认现实部署仍需更多交易成本建模、风控与实盘验证。

---

## 3. 两条路线的对比与共同缺口

| 维度 | CoCo-Alpha | QuantaAlpha v4 |
| :--- | :--- | :--- |
| 搜索主体 | 单一 4B LLM Agent（`Qwen3-4B-Thinking` 初始化） | LLM 演化框架，轨迹级 mutation / crossover |
| 学习信号 | alpha-skill SFT + OPSD 自蒸馏 + GRPO；IR 含成本回测 | 高奖励轨迹改写与片段重组；语义一致、复杂度与冗余约束 |
| 市场与窗口 | A 股 CSI300/CSI500，2023-01 至 2025-12 | CSI300（2016–2025，测试 2022–2025），另有迁移摘要 |
| 公开代码 | 论文未见代码仓库链接 | 仓库存在但 `license=null`，README MIT 徽标冲突 |
| 复现状态 | 作者自报、未独立复现 | 作者自报、未独立复现；版本间数字大幅修订 |

两者共同的口径与审计缺口是：**两者指标均已扣固定交易费率——QuantaAlpha 附录 A.1 为买 0.05% / 卖 0.15%，CoCo-Alpha 的 IR 口径含交易成本但未披露费率——但均未计市场冲击、容量、借券与多重检验校正**；论文未给出完整试验池 $N$ 与 DSR / PBO 口径，也没有独立第三方复现。相关统计审计框架见[6 层反过拟合与跨标的零重调审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)。

---

## 4. 失效边界与反面证据

- **单市场与模型依赖**：CoCo-Alpha 明确仅覆盖 A 股且对奖励设计敏感；QuantaAlpha 结果依赖 `GPT-5.2` 及特定演化/提示配置。不能把 A 股 CSI300/CSI500 的论文指标外推到其他市场、其他基础模型或更长窗口。
- **版本引用错误**：QuantaAlpha v1/v2 与 v3/v4 的 IC、ARR、MDD 与迁移累计超额差异巨大（IC 下修 68.55%、ARR 下修 83.14%、S&P 500 迁移累计超额下修 86.06%）；继续把旧头条当最新结果属于过期引用。
- **变体选择与窗口内排序**：CoCo-Alpha 头条取自训练变体 v8p2，但窗口外同批其它变体表现分化——v6 AER 0.123 / IR 1.033、v7 0.075 / 0.838、v8p1 **$-0.042$ / $-0.550$**（论文自述 v8p1 得到负 AER）；且所有方法按 in-window IR 取 top-10 alphas 合成，存在训练变体选择偏差与窗口内排序选择，不能把 v8p2 头条当作先验稳健结果。
- **回测口径不是实盘收益**：CoCo-Alpha 的 AER 0.407 只是作者窗口外回测指标，不得简写为可交易年化超额；QuantaAlpha 的迁移累计超额不能当可实盘复利。两者均未给出容量、冲击、借券或极端行情下的执行可行性证明。
- **多重检验与搜索偏差未闭环**：演化/GRPO 搜索会评估大量候选，但论文未见全量试验计数、DSR/PBO 或在线 FDR 校正；在没有独立过程审计前，幸存公式可能只是搜索噪声冠军。参见[LLM 演化因子挖掘的 AST 去重与序贯在线 FDR](llm-evolutionary-alpha-mining-ast-dedup-and-online-fdr.md)与[公式化因子自动挖掘（GP / RL / LLM）](formulaic-alpha-mining-gp-rl-pitfalls.md)。
- **代码与许可边界**：CoCo-Alpha 论文未见代码仓库链接，不能猜补仓库或宣称开源；QuantaAlpha 仓库无 `LICENSE` 文件且 GitHub `license=null`，README 的 MIT 徽标不构成授权，零代码摘录、不可再分发或商用。
- **窗口重叠风险**：CoCo-Alpha 训练仅 2023 年且窗口内也为 2023，QuantaAlpha 测试窗 2022–2025 与模型训练语料/参数记忆的关系未被本卡所引证据验证；LLM 回测须另做时间污染审计，参见[LLM 回测的时间污染](../03-backtesting-validation/llm-backtest-temporal-contamination-and-pit-evaluation.md)。
- **未核实项**：CoCo-Alpha 的完整实现、作者名单与独立复现结果未核实；QuantaAlpha 仓库全仓是否含多重检验门禁未穷尽；上述内容不在本卡补写。

## 关联卡片

- [协同式 RL、动态组合与人机交互 Alpha 挖掘谱系：AlphaGen、AlphaQCM、AlphaForge 与 Alpha-GPT](synergistic-rl-alpha-mining-alphagen-alphaqcm-alphagpt.md)
- [公式化因子自动挖掘（GP / RL / LLM）：搜索空间、奖励设计与多重检验陷阱](formulaic-alpha-mining-gp-rl-pitfalls.md)
- [LLM 演化因子挖掘的 AST 去重与序贯在线 FDR](llm-evolutionary-alpha-mining-ast-dedup-and-online-fdr.md)
- [Multi-Agent LLM 交易框架：TradingAgents 与 FinRobot 的架构边界与回测口径](../06-research-systems/multi-agent-llm-trading-frameworks-tradingagents-finrobot.md)
- [LLM Alpha 挖掘过程审计与单次 Holdout 纪律](../03-backtesting-validation/llm-alpha-mining-process-audit-and-single-holdout.md)
- [6 层反过拟合与跨标的零重调审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
- [RD-Agent 与量化研究自动化层的定位边界](../06-research-systems/rd-agent-and-research-automation.md)
- [AI Agent 加密量化技术栈与确定性边界](../06-research-systems/ai-agent-quant-boundaries.md)
