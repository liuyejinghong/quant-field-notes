---
id: ind-formulaic-alpha-mining-gp-rl-pitfalls
title: "公式化因子自动挖掘（GP / RL / LLM）：搜索空间、奖励设计与多重检验陷阱"
domain: 09-indicators-factors
subdomain: alpha-factors
kind: pitfall
markets: [equities, crypto-perp, futures]
tags: [alpha-mining, genetic-programming, reinforcement-learning, alphagen, gplearn, reward-design, multiple-testing, turnover]
evidence: practitioner
sources:
  - "ICT-FinD-Lab/alphagen (master, license=null — 仅作读码参考、不可再分发) — 源码审计：config.py::OPERATORS、data/expression.py、rl/env/core.py::AlphaEnvCore.step、models/linear_alpha_pool.py::try_new_expr、utils/correlation.py、backtest.py::QlibBacktest、alphagen_qlib/{stock_data,strategy}.py"
  - "trevorstephens/gplearn — 遗传规划符号回归通用基线（仅作方法学参照，本卡不引用其代码细节）"
  - "Kakushadze, Z. (2016), 101 Formulaic Alphas — 算子全集与公式语法的对照基准"
  - "QuantaAlpha/QuantaAlpha（GitHub, license=null，仓库无 LICENSE 文件）行为审计：README、configs/experiment.yaml、configs/backtest.yaml、quantaalpha/pipeline/evolution/{trajectory,controller,factor_mining}.py、quantaalpha/factors/{feedback.py,coder/evaluators.py}（仅作行为审计，零代码摘录；实测 1,732 stars / 325 forks，pushed 2026-06-29）"
  - "Han et al. (2026), QuantaAlpha: An Evolutionary Framework for LLM-Driven Alpha Mining, arXiv:2602.07085v1–v4 (q-fin.ST)"
  - "Zhu, Z. & Zhu, K. (2025), AlphaQCM: Alpha Discovery in Finance with Distributional Reinforcement Learning, ICML 2025, PMLR 267:80463–80479；Shi, H. et al. (2025), AlphaForge, AAAI 2025, 39(12), 12524–12532, DOI 10.1609/aaai.v39i12.33365（谱系指针，机制与来源核验见 synergistic-rl-alpha-mining-alphagen-alphaqcm-alphagpt.md）"
updated: "2026-12-20"
summary: "公式化因子挖掘器只会最大化你写下的奖励函数：alphagen 源码显示搜索空间无截面 rank 与行业中性化、奖励只有训练窗 IC 且零换手惩罚、eval_cnt 不设门禁，万级公式树必须计入 DSR / PBO。"
---

# 公式化因子自动挖掘（GP / RL / LLM）：搜索空间、奖励设计与多重检验陷阱

> **核心判断**：公式化因子挖掘器不是“发现 Alpha”的机器，而是**最大化你写下的奖励函数的搜索器**——奖励里没有换手项就挖出高换手，搜索空间里没有截面 rank 与行业中性化就挖出隐蔽的行业 / 规模暴露，评估计数不进门禁就挖出多重检验的噪声冠军。动手调超参之前，先审计搜索空间与奖励。

---

## 1. 三种自动挖掘范式与各自的首要失真

| 范式 | 代表实现 | 搜索机制 | 首要失真来源 |
| :--- | :--- | :--- | :--- |
| **遗传规划（GP）** | `trevorstephens/gplearn`（★1,902，通用符号回归） | 对表达式树做选择、子树交叉与变异，按训练集适应度择优 | 评估树数 = 种群 × 代数，全部计入试验池；适应度只在训练窗计算；树膨胀（Bloat）偏爱复杂而脆弱的公式 |
| **RL 协同挖掘** | `ICT-FinD-Lab/alphagen`（★1,313，**未声明许可证**，只可读码参考、不可再分发） | 策略网络逐 token 生成公式，环境以“加入因子池后的集成 IC”作奖励 | 奖励只看训练窗 IC、无换手项；搜索空间缺截面算子；被淘汰与持平同奖励 |
| **LLM 表达式闭环** | RD-Agent 类研究 Agent，见[RD-Agent 卡](../06-research-systems/rd-agent-and-research-automation.md) | LLM 提假设 → 写表达式 → 回测反馈 → 迭代 | 反馈指标诱导作弊（钻回测口径漏洞）、试验计数无人登记 |

三者的共同点：**挖掘器负责搜索，验证必须由独立门禁完成**。gplearn 是面向表格特征的通用符号回归工具，没有时序 / 截面算子与成本模型，只能作为 GP 挖掘的方法学起点；本卡所有代码级结论均来自对 alphagen master 分支的读码审计（该分支已含 `dso/`、`alphagen_llm/`，超出论文版范围，本卡未审）。

**2023–2025 谱系指针**：后续工作分别修补上述三类失真，论文机制、venue、数据集与同名仓库辨析见[协同式 RL、动态组合与人机交互 Alpha 挖掘谱系卡](synergistic-rl-alpha-mining-alphagen-alphaqcm-alphagpt.md)，本卡不重复 alphagen 源码细节：

- **AlphaQCM（ICML 2025）**：用分布强化学习建模非平稳与奖励稀疏的 Alpha 发现 MDP，以 QCM 从可能有偏的分位数估计学习方差作为探索引导；
- **AlphaForge（AAAI 2025）**：把大规模因子挖掘与动态选择 / 组合拆成两阶段，避免单一标量奖励同时承担探索与组合优化。

**QuantaAlpha/QuantaAlpha 源码行为审计**（`license=null`，仅作行为审计、零代码摘录）：该仓采用 propose / construct / calculate / backtest / feedback 演化循环，默认配置基于 Qlib `csi300`，区间 2016–2025，训练 2016–2020 / 验证 2021 / 测试 2022–2025，特征与标签做 `CSRankNorm`；以 `RankIC` 作主排序指标与父代选择依据，默认 `consistency_enabled: false`。在已读的核心演化与评估文件中未见换手惩罚、DSR/PBO 或全量试验计数门禁（未穷尽全仓，不能声称全仓绝无多重检验代码）；仓库无 LICENSE 文件，不可再分发或商用。实测 1,732 stars、325 forks、默认 `main`、最后推送 2026-06-29，GitHub `license=null` 但 README 展示 MIT 徽标，许可证声明存在冲突，不构成 MIT 授权。

### QuantaAlpha v4 论文口径与 v1/v2→v3/v4 头条修订

论文 v4 的轨迹级演化机制、复杂度/冗余约束与 v1/v2→v3/v4 头条数字修订详见 [LLM Agent 自主 Alpha 挖掘：CoCo-Alpha 的 POMDP/OPSD 与 QuantaAlpha v4 的演化修订](llm-agent-alpha-mining-coco-alpha-and-quantalpha.md)；本卡不重复。

## 2. 搜索空间审计：缺失的算子会变成隐藏暴露

`alphagen/config.py::OPERATORS` 实际激活的算子集为 `Abs, Log, Add, Sub, Mul, Div, Greater, Less, Ref, Mean, Sum, Std, Var, Max, Min, Med, Mad, Delta, WMA, EMA, Cov, Corr`；`Sign / Pow / Skew / Kurt / Rank(ts_rank)` 被注释掉，`CSRank` 不在列；`DELTA_TIMES = [1, 5, 10, 20, 40]`，`MAX_EXPR_LENGTH = 15`。`alphagen_qlib/stock_data.py::FeatureType` 只有 `OPEN / CLOSE / HIGH / LOW / VOLUME / VWAP` 六个特征，没有行业或市值字段。

| 缺失项 | 在 Alpha101 语法中的角色 | 对挖出因子的隐性后果 |
| :--- | :--- | :--- |
| 截面 `CSRank` | `rank(x)` 出现在绝大多数公式，剥离量纲并压缩极端值 | 价格水平、成交额等原始量纲直接进入线性池，IC 被高价股 / 大盘股主导 |
| 时序 `ts_rank` | 时序分位，取值 $[0, 1]$ | 只剩 `Delta / Ref` 差分，表达式对绝对价位敏感 |
| `IndNeutralize` | 行业内去均值 | 挖出的“Alpha”可能是行业动量或小盘暴露（见 [Barra 卡](barra-style-factors.md)） |
| `DecayLinear` | 线性衰减平滑，是论文控制换手的主要手段 | 只剩 `WMA / EMA`，且 `WMA` 语义有偏（见下） |
| 行业 / 市值数据 | 中性化与风格归因的输入 | 既无法在表达式中、也无法在奖励中做中性化 |

### 已启用算子的语义偏差

- **`CSRank._apply` 是序数秩**：`argsort().argsort() / n`（`n` 为非 NaN 样本数）后再置回 NaN——并列值按股票索引顺序打破，而不是 pandas 的 `average` 并列秩，对 `Greater / Less` 这类低基数输出会产生系统性排序偏置。
- **`WMA._apply` 把最旧一期权重置零**：`weights = arange(n) / sum`，等价于 `decay_linear(x, n - 1)`，与论文 $d, d-1, \ldots, 1$ 的全非零权重不同。
- **`EMA._apply` 是截断归一化 EMA**：`alpha = 1 - 2 / (1 + n)`，再做 `alpha^k` 归一化，不是 Wilder 递归口径，窗口之外的历史被硬截断。
- **`Mean / Std / Var._apply` 非 NaN-aware**：裸 `mean / std / var(dim = -1)`，窗内任一 NaN 即输出 NaN。A 股停牌与新股上市初期高发，大量样本被静默变成零奖励。
- **`Corr._apply` 用绝对阈值**：`stdmul[(nlvar < 1e-6) | (nrvar < 1e-6)] = 1`——阈值量纲依赖，价格量级大时近常数窗口不被识别。
- **被禁用的 `Rank._apply`（时序 rank）分母含 NaN**：`(right + left + (right > left)) / (2n)`，`n` 取窗口长，窗内 NaN 不剔除，秩被系统性压低——重启它之前必须先修分母。

## 3. 奖励函数审计：只有 IC 的奖励必然挖出高换手

`rl/env/core.py::AlphaEnvCore.step` 只在生成 `SEP` 或达到 `MAX_EXPR_LENGTH` 时才评估表达式；`isnan(reward) → 0`，`OutOfDataRangeError → 0`，超长且无效才给 `-1`。`models/linear_alpha_pool.py::try_new_expr` 的流程为：`_calc_ics(ic_mut_threshold = 0.99)` 用掩码 Pearson 计算训练窗 IC 并屏蔽与已有因子互相关过高的候选 → `_add_factor` → `optimize(lr = 5e-4, max_steps = 10000)` → 淘汰 `argmin(|w|)`；互相关拒绝直接 `return 0.`，新因子权重最小被淘汰则写入 `_failure_cache` 并 `return best_obj`。由于 `_calc_main_objective` 返回 `None`，主目标退化为 `obj = ic`，即**奖励 = 训练窗上因子池的集成均值 IC**。

| 问题 | 代码事实 | 后果 |
| :--- | :--- | :--- |
| 零换手 / 成本项 | 奖励只含 IC；`alphagen_qlib/strategy.py::TopKSwapNStrategy` 的 `min_hold_days`、`n_swap` 换手控制只在回测阶段 | 挖掘器对“IC 相同但换手翻倍”的表达式无偏好，默认偏向噪声更大的短窗口公式 |
| 被淘汰与持平同奖励 | 两者都返回当前 `best_obj` | 策略梯度无法区分“无效”与“重复”，探索停滞 |
| 失败表达式奖励为 0 | NaN、越界、互相关拒绝都返回 `0` | 与“IC 恰为 0”的平庸表达式不可区分，策略在无效区域随机游走 |
| 近常数截面 | `utils/correlation.py::_batch_pearsonr_given_mask` 对 `x_std < 1e-3` 或 `y_std < 1e-3` 把分母置 1 | 近常数截面 IC 直接为 0，阈值同样量纲依赖 |

一棵候选表达式在 `try_new_expr` 里只有四种结局，其中三种无法被策略梯度区分：

| 结局 | 触发条件 | 返回奖励 | 策略梯度能否区分 |
| :--- | :--- | :--- | :--- |
| 表达式无效 | NaN / `OutOfDataRangeError` / 超长 | `0`（超长且无效为 `-1`） | 与“IC 恰为 0”不可区分 |
| 互相关被拒 | 与池内因子相关超过 `ic_mut_threshold` | `0.` | 同上 |
| 入池后被淘汰 | `optimize` 后 `argmin(\|w\|)` 落在新因子 | `best_obj`（与上一步相同） | 与“持平”不可区分 |
| 留存 | 新因子权重不是最小 | 新的集成均值 IC | 可区分 |

### 回测口径与奖励脱节

`backtest.py::QlibBacktest` 的默认值为 `open_cost = close_cost = 0.0015`、`min_cost = 5`、`limit_threshold = 0.095`、`forbid_all_trade_at_limit = True`、`instrument = csi300`、`top_k = 50`、`n_drop = 5`：

- 单边 15 bp 是**纯佣金口径**，没有卖出印花税、没有冲击与滑点——高换手公式在回测里被系统性高估；
- 统一 `0.095` 的涨跌停阈值只对应主板 ±10% 一档，对创业板 / 科创板 ±20% 的标的会错误判定“已到涨跌停、禁止成交”；
- 这些偏差不进入奖励，却在最终报告里决定生还者，形成“按无摩擦口径选、按有摩擦口径死”的错配。

## 4. 多重检验：万级公式树必须计入 DSR / PBO

`try_new_expr` 只累加 `eval_cnt`，没有任何门禁。按[6 层反过拟合审计](../03-backtesting-validation/overfitting-six-layer-audit.md) L4 层的要求，应对完整试验池 $N$ 计算 Deflated Sharpe（Bailey & López de Prado）：

$$
\text{DSR} = \Phi\!\left(\frac{(\widehat{\text{SR}} - \text{SR}_0)\,\sqrt{T - 1}}{\sqrt{1 - \hat{\gamma}_3\,\widehat{\text{SR}} + \dfrac{\hat{\gamma}_4 - 1}{4}\,\widehat{\text{SR}}^2}}\right), \qquad \text{SR}_0 = \mathbb{E}\Big[\max_{n \le N} \widehat{\text{SR}}_n\Big] \approx \sqrt{V[N]}\,\big[(1 - \gamma)\,\Phi^{-1}(1 - \tfrac{1}{N}) + \gamma\,\Phi^{-1}(1 - \tfrac{1}{N e})\big]
$$

其中 $\hat{\gamma}_3$、$\hat{\gamma}_4$ 为收益偏度与峰度，$V[N]$ 为 $N$ 次试验的 Sharpe 方差，$\gamma$ 为 Euler–Mascheroni 常数。三种范式登记 $N$ 的口径不同，但原则一致——凡是算过并看过结果的都算：

| 范式 | $N$ 的计数口径 | 典型量级（算术推导，非实测） |
| :--- | :--- | :--- |
| GP | 种群 × 代数，含每代被淘汰的个体 | 1,000 个体 × 100 代即 $10^5$ |
| RL | `eval_cnt`，含 NaN / 越界 / 被拒 / 被淘汰的表达式 | 每个 step 评估一棵树，一次训练即 $10^4$ 以上 |
| LLM 闭环 | 每轮提议数 × 轮数，含报错与被拒的表达式 | 取决于 Agent 预算，无人登记时最危险 |

落到挖掘器上的三条纪律：

1. **`eval_cnt` 全量入 $N$**：被淘汰、被拒绝、NaN 的表达式与幸存者一样都是“看过结果”的试验，只算幸存者会让 $\text{SR}_0$ 失真。
2. **在验证窗的策略 Sharpe 上算 DSR，不在训练窗 IC 上算**：挖掘奖励是训练窗 IC，而多重检验惩罚的对象是“挑出来的那一个”的样本外表现。
3. **用 CSCV-PBO 复核**：把挖出的 Top-K 表达式在时间块上做组合对称交叉验证，观察样本内最优是否在样本外垫底；`PBO > 50%` 即视为本轮挖掘失败。

### 把换手直接写进奖励

$$
r(e) = \overline{IC}_{\text{pool}}(e) - \lambda \cdot \overline{TO}(e) - \mu \cdot \max\!\big(0,\ \rho_{\max}(e) - \rho_0\big)
$$

- $\overline{TO}(e)$：表达式 $e$ 的因子值在训练窗的日均截面换手，可用 Top-K 组合换手或 $1 - \bar{\rho}_t$（相邻两期因子值的截面相关）度量；
- $\rho_{\max}(e)$：与因子池中已有因子的最大相关，$\rho_0$ 为容忍上限；
- $\lambda$ 应按真实成本口径（印花税、分板涨跌停、冲击）反推，而不是随手取 0.1。

## 5. 上线前检查清单

- [ ] **搜索空间对照**：逐项确认 `rank / ts_rank / indneutralize / decay_linear` 已启用，或明确接受缺失并记录后果；
- [ ] **算子对拍**：每个算子用 pandas 参考实现在随机面板（含 NaN、并列值、预热期）上对拍，序数秩与平均秩的差异要写进文档；
- [ ] **奖励含显式换手项**，且成本口径与最终回测一致（印花税、分板涨跌停、冲击与滑点）；
- [ ] **`eval_cnt` 全量登记进 DSR / PBO**，在验证窗而非训练窗上评估，被淘汰表达式不得删除；
- [ ] **随机性登记**：固定并记录随机种子，每个种子都是一次独立试验，换种子重跑也要累加 $N$；
- [ ] **执行一致性**：挖出的表达式在 Batch 与 Stream 模式（如 [KunQuant](alpha158-and-expression-engines.md)）下对拍，误差阈值 `< 1e-5`；
- [ ] **暴露归因**：对每个幸存 Alpha 做行业 / 市值回归残差检验，确认不是行业动量或小盘暴露；
- [ ] **许可证**：alphagen 仓库未声明许可证，只可读码参考，不可拷贝代码再分发或商用。

## 6. 失效方式与反面证据

- **奖励黑客**：奖励只含训练窗 IC 时，挖掘器会优先找到样本内特定几天的极端相关性（停牌复牌、涨跌停打开、指数调仓日），这些片段在样本外不可复现；只算幸存者的 DSR 会把这类噪声冠军放行。
- **搜索空间盲区被误读为“无效”**：alphagen 禁用截面 rank 后，论文中依赖 `rank()` 的反转类公式在它的搜索空间里根本不可表达，用其挖掘结果否定 Alpha101 语法是错误归因。
- **算子语义漂移**：`WMA` 等价 `decay_linear(x, n - 1)`、开源复现的 `ts_rank` 返回 `[1, window]`（见 [Alpha101 卡](worldquant-101-alphas.md)）这类差异单看不大，但在 `MAX_EXPR_LENGTH = 15` 的复合公式里被逐层放大，Batch 与 Stream 实现稍有不一致就会实盘漂移。
- **零成本回测幻觉**：15 bp 单边、无印花税、统一 `0.095` 涨跌停阈值的回测口径会让高换手公式活到最后；换到真实口径后净收益转负，这是“按无摩擦口径选、按有摩擦口径死”的典型路径。
- **反面证据与未核验项**：Alpha101 论文公开后原始公式的样本外衰减（见 [Alpha101 卡](worldquant-101-alphas.md)）说明即便语法正确，公开后的拥挤也会吃掉边际；GP / RL 挖掘在 A 股与加密上的实证 IC 衰减数字本卡未核验，不引用。LLM 期挖掘仓库（`zl3311/alpha-mining`、`BiQiBaoWinner/AlphaPareto`、`wuyihong994/EvoAlpha`）星数低且未读码，不作为证据。

## 关联卡片

- [WorldQuant 101 公式化 Alpha 体系与衰减规律](worldquant-101-alphas.md)
- [Qlib Alpha158/360 与 KunQuant 表达式因子体系](alpha158-and-expression-engines.md)
- [RD-Agent 与量化研究自动化层的定位边界](../06-research-systems/rd-agent-and-research-automation.md)
- [6 层反过拟合与跨标的零重调审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
- [GitHub 量化交易高含金量开源生态全景](../06-research-systems/open-source-quant-projects-landscape.md)
- [Barra/Toraniko 多因子风险模型](barra-style-factors.md)
- [12 个回测陷阱](../03-backtesting-validation/twelve-backtest-pitfalls.md)
- [强化学习用于拆单执行、做市报价与深度对冲：MDP 建模、离线防外推与三类结构性死穴](../06-research-systems/rl-for-execution-market-making-and-portfolio-control.md)
- [强类型遗传规划与多目标演化因子挖掘：量纲约束、抗树膨胀、NSGA-II 与 GP-LLM 混合架构](typed-gp-and-multiobjective-alpha-mining.md)
- [公式化 Alpha 工厂机构架构与开源因子基准全景：WorldQuant、多经理因子中台与全球复现代码库](../06-research-systems/alpha-factory-institutions-and-open-source-benchmarks.md)
- [LLM 演化因子挖掘的 AST 去重与序贯在线 FDR：AlphaAgent、R&D-Agent-Quant 与 LORD / SAFFRON](llm-evolutionary-alpha-mining-ast-dedup-and-online-fdr.md)
- [LLM Agent 自主 Alpha 挖掘：CoCo-Alpha 的 POMDP/OPSD 与 QuantaAlpha v4 的演化修订](llm-agent-alpha-mining-coco-alpha-and-quantalpha.md)
