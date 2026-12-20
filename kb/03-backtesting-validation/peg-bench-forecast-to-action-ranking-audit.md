---
id: bt-peg-bench-forecast-to-action-ranking-audit
title: "PEG-Bench 审计：预测排名、扣费后行动映射与代理分数边界"
domain: 03-backtesting-validation
subdomain: benchmark-audit
kind: pitfall
markets: [crypto-spot]
tags: [peg-bench, ranking-audit, transaction-costs, forecast-to-action, proxy-score, turnover, crypto-lob, backtesting]
evidence: empirical
sources:
  - "Ke Wang & Yangyang Liang (2026), PEG-Bench: Auditing Predictive Rankings Against Post-Cost Performance, arXiv:2612.23048v1 [q-fin.TR], submitted 2026-10-13, https://arxiv.org/abs/2612.23048"
  - "computational-decision-lab/peg-bench (MIT, Copyright (c) 2026 Anonymous Authors), HEAD 6777ee6f, pushed_at 2026-12-17T11:18:50Z, https://github.com/computational-decision-lab/peg-bench"
updated: 2026-12-20
summary: "预测指标领先不等于扣费后行动绩效领先：PEG-Bench 六面板中 LightGBM 预测全胜，但 3 bps 下 4/6 面板榜首翻转，正领先估计的日级 95% CI 全部跨零，且样本数缩放代理分不是年化夏普。"
---

# PEG-Bench 审计：预测排名、扣费后行动映射与代理分数边界

> **核心判断**：PEG-Bench 把“预测排行榜”推进到“扣费后的动作映射”，但它的核心产出不是某个模型能赚钱，而是**预测领先与扣费后领先并不稳定一致**：LightGBM 在六个预测面板全胜，3 bps 费率下活跃榜首在 4/6 面板翻转；所有 3 个正领先估计的日级 95% 置信区间均跨零，且论文使用的是一个受样本数缩放的代理分数，而非年化夏普或可成交组合收益。

## 1. 研究设定与版本边界

- **论文版本**：Ke Wang & Yangyang Liang (2026), *PEG-Bench: Auditing Predictive Rankings Against Post-Cost Performance*, `arXiv:2612.23048v1` [q-fin.TR]，2026-10-13 提交、2026-12 公告。
- **数据与切分**：90 天加密 LOB 数据，BTCUSDT / ETHUSDT × Binance / OKX；按时间顺序 60/15/15 切分；3 个预测期限（$h=5/20/50$）；2 个视图（1 秒主视图 + 盘口耗竭探索视图）。
- **仓库与许可**：`computational-decision-lab/peg-bench` 根 `LICENSE` 为 MIT（Copyright (c) 2026 Anonymous Authors）；元数据 `pushed_at=2026-12-17T11:18:50Z`，浅克隆 HEAD `6777ee6f`。
- **版本不可混引**：仓库 HEAD 的 `paper/main.tex` 是匿名、集成 2026-11 扩展的多研究版本（含 2010/2011 retail、cloud、minimal mechanism、dependence calibration 等新研究），**不能当作 arXiv v1 内容引用**。arXiv v1 与仓库 HEAD 的精确差异未建立。
- **可复现性缺口**：README 明示历史 `window_index` / `panel_builder` 模块缺失、根测试套件存在 import errors；原始行情、历史预测/动作数组与 Volume 视图最终构造阈值未随仓发布，因此不能重算缺失历史预测数组。

## 2. 单窗代理记账：Eq.1–3

论文用单窗逐期记账把预测转为代理损益，而不是构建一条可成交的组合净值曲线：

$$
y_t^{(h)} = \log m_{t+h} - \log m_t \tag{Eq.1}
$$

$$
p_i = q_i y_i^{(h)} - \frac{f + I_i}{10^4}\,\lvert d_i\rvert \tag{Eq.2}
$$

$$
S = \sqrt{\min(P,N)}\,\frac{\bar{p}}{s_0(p)} \tag{Eq.3}
$$

其中 $m_t$ 为中间价，$q_i$ 为动作方向或仓位，$d_i$ 为动作变化（换手），$f$ 为费率（bps），$I_i$ 为冲击成本（bps），$s_0(p)$ 为代理损益的总体标准差（`np.std` 默认 `ddof=0`）。

**关键口径陷阱**：Eq.3 中的 $P$ 在论文公式里是 $365\times24\times60\times60=31{,}536{,}000$，而仓库独立 `src/eval/metrics.py` 的默认 `sharpe_ratio` 使用 $252\times24\times60\times60=21{,}772{,}800$。但 PEG-Bench 90 天 1 秒数据中，单段（日期×资产-场所）$N \le 86{,}400$，映射实验拼接 15 天×4 条流每秒 1 窗上界 $N \le 5{,}184{,}000$，**均远小于** $252\times86400=21{,}772{,}800$ 与 $365\times86400=31{,}536{,}000$，因此 $\min(P,N) \equiv N$，切换 $P$ 默认值对该基准所有已发表数字零影响。只有在 $N>P$ 的超长样本中 $P$ 才会影响缩放；即便那时，$S=\sqrt{N}\,\bar{p}/s_0(p)$ 本质仍是逐窗代理损益的 $t$ 统计量，在两种时钟下都不等于年化夏普，不能拿来做跨面板收益比较或实盘盈利能力证明。

## 3. 事后前瞻波动与 25 bps 冲击上限：Eq.4–5

论文附录 Eq.4–5 与 `scripts/slice_and_bootstrap_tables.py` 的 `fast_r4_replay` 一致：

$$
\sigma_i = s_0\!\left(y_{\max(1,i-19):i}^{(h)}\right) \tag{Eq.4}
$$

$$
I_i = \operatorname{clip}\!\left(10^4 \gamma \sqrt{\frac{\lvert d_i\rvert}{\max(D_i,10^{-6})}}\,\max(\sigma_i,10^{-6}),\;0,\;25\right) \tag{Eq.5}
$$

这里有两个必须点破的边界：

1. **$\sigma_i$ 窗口包含当前前向标签 $y_i^{(h)}$**：Eq.4 的窗口右端是 $i$，而 $y_i^{(h)}$ 本身依赖 $t+h$ 的价格，因此这个波动估计带有事后前瞻信息，不是纯历史波动。
2. **25 bps 上限与代码默认**：代码侧 `src/simulation/cost_model.py` 给出 `impact_coef=0.1`、`min_depth=1e-6`、`max_slippage_bps=25`；冲击成本被截断在 $[0,25]$ bps。模拟路径还设置回撤 0.10 仓位重置、0.20 清算后补零的规则。该成本模型仍不包含排队位置、延迟与逐笔部分成交。

## 4. 四类 Forecast-to-Action 映射与 $\lambda$ 选参目标

论文比较四类把预测分数变成动作的映射：

| 映射 | 规则 | 备注 |
| :--- | :--- | :--- |
| **Raw sign** | 直接按预测符号决定动作 | 不做成本阈值过滤 |
| **Cost threshold** | 阈值取 `cost_bps/1e4 + delta`，$\lvert\text{pred}\rvert \le$ 阈值时动作归零 | 阈值候选包含 $0.1\times q_{90}$ |
| **Smoothing** | 对符号动作做平滑，$\rho$ 网格为 $0/0.5/0.75/0.9$ | 主要改变换手 |
| **Combined** | 在验证集最大化 $S_{\text{val}} - \lambda\,T_{\text{val}}/N_{\text{val}}$ | compact $\lambda$ 网格 $[0.1,0.25]$，dense 网格含 0 |

`src/simulation/execution.py` 默认 $P=365\times24\times60\times60$，而 `metrics.py` 默认 $252\times24\times60\times60$；但本基准的样本长度使 $\min(P,N)\equiv N$，切换 $P$ 默认值对已发表数字零影响。此外**排名与映射使用不同聚合口径**，因此同一模型的排名变化与映射后的代理分不能直接当作同一统计检验的两面。

论文附录 C 声明：参考记账版本为 commit `02c119b`，数据期为 `2025-09-28` 至 `2025-12-26`；重置/清算未扣完整平仓费且无终端平仓；六个面板共享同一组 15 个测试日；LightGBM 单独使用 Smoothing 时被验证集选为 $\rho=0$；Combined 改变的是选择准则而不是因子化消融；费率阶梯是映射与成本的联合敏感性结果。

## 5. 关键实证数字：预测领先、扣费翻转与置信区间

六面板（Time / Volume × $h=5/20/50$）的预测比较中 LightGBM 全部领先；Table 2 中 Time 三面板具体数值如下（3 bps、按“日期×资产-场所”分段评分后再对 15 天求日均，含日级 95% CI）：

| 视图 | 期限 $h$ | RankIC | DA | 3 bps 下 LightGBM 代理分 |
| :--- | :---: | :---: | :---: | :---: |
| Time | 5 | 0.145 | 54.7% | -0.432 |
| Time | 20 | 0.079 | 54.0% | -0.373 |
| Time | 50 | 0.047 | 52.2% | -0.865 |

- **3 bps 榜首翻转**：在 3 bps 费率下，活跃榜首在 **4/6 面板**发生改变（两个视图各 2 个）；剩下 2 个未翻转面板的代理分本身为负。
- **置信区间跨零**：全部 3 个正领先估计的**日级 95% 置信区间都跨零**（例如 Time $h=20$ 的 Kairos-64 为 0.205，CI $[-0.137, 0.613]$）。
- **无配对推断**：论文没有发布配对差分数组，排名差异只能作描述性比较，**不是统计显著证明**。
- **LightGBM 降换手仍全负**：Combined 映射把换手压低约 5×–98×（$h=50$ 为 994→197.457，仅 5.03×），但扣费后代理分仍全部为负：

Table 3 为 3 bps、跨日期跨资产整段拼接聚合，且没有对应置信区间；它与 Table 2 的分段后日均口径不同，两表不可直接横向比绝对值：

| LightGBM Combined | 换手（前→后） | 代理分（前→后） | 换手降幅 |
| :--- | :---: | :---: | :---: |
| $h=5$ | 1022 → 10.425 | -19.337 → -3.148 | 98.98% |
| $h=20$ | 1018 → 34.078 | -16.357 → -3.664 | 96.65% |
| $h=50$ | 994 → 197.457 | -11.646 → -5.638 | 80.14% |

- **Kairos-64 $h=20$ 的平滑翻转**：Table 3 中 Sign 映射为 -1.331（换手 1136），Smoothing 映射变为 **+0.927**（换手 122.002），Combined 为 0.871；LightGBM Time $h=5$ 也从 Table 2 的 -0.432 变为 Table 3 的 -19.337。这是“同一预测换个动作映射/聚合口径就从负变正”的直接例证，也说明映射选择对结论影响极大。
- **费率阶梯**：在 0/1/3/5/10 bps 下，领先者变化的面板数为 **0/5/4/4/4**，正领先面板数为 **6/6/3/2/0**：1 bps 下仍为 6/6 正领先，3 bps 收缩至 3/6，10 bps 归零。
- **零换手 RR@1=1.000 陷阱**：论文的补充排名一致性检查（Table 5）口径下，零换手不交易若被纳入总排名，所有面板的 RR@1 都是 **1.000**；不能把“不交易、零换手”当作榜首胜出。

## 6. 审计流程

```mermaid
flowchart TD
    A["预测输出 pred 与前向标签 y^(h)"] --> B{"Forecast-to-Action 映射"}
    B -->|Raw sign| C["动作 q_i 与换手 d_i"]
    B -->|Cost threshold| C
    B -->|Smoothing rho 网格| C
    B -->|Combined 验证集 max S_val - lambda*T/N| C
    C --> D["Eq.2 单窗代理记账 p_i"]
    D --> E["Eq.3 样本数缩放 S = sqrt(min(P,N))*mean/s0"]
    E --> F{"审计判定"}
    F -->|代理分为正| G["检查日级 95% CI 是否跨零、是否有配对差分"]
    F -->|零换手| H["RR@1=1.000 基准隔离，不判胜出"]
    G --> I["仍不等于可成交组合收益"]
    H --> I
```

## 7. 为何代理分 ≠ 真实可成交组合收益：六条自剖边界

1. **单窗逐期记账不是组合收益序列**：Eq.2 只做逐期方向收益减成本，不做资金复利、仓位规模、保证金/融资约束、借贷与资金费率，也没有把代理损益串成可投资的净值曲线。
2. **样本数缩放不是年化夏普**：Eq.3 用 $\sqrt{\min(P,N)}$，$P$ 在论文与 `metrics.py` 分别是 365 天与 252 天口径；但 PEG-Bench 的样本中 $\min(P,N)\equiv N$，$P$ 默认值不影响已发表数字，$S=\sqrt{N}\,\bar{p}/s_0(p)$ 本质是逐窗代理损益的 $t$ 统计量，没有年化夏普的收益序列与无风险利率语义，不能直接和常规 Sharpe 比较。
3. **成本模型仍是近似**：Eq.4 的 $\sigma_i$ 使用包含当前前向标签的窗口，Eq.5 冲击成本被截断在 25 bps；没有排队位置、延迟、部分成交、撤单失败与多笔拆分撮合的逐笔仿真。
4. **映射选参与排名聚合不同**：Combined 在验证集最大化 $S_{\text{val}} - \lambda T_{\text{val}}/N_{\text{val}}$，排名与映射使用不同聚合；排名差异没有配对推断数组，正领先估计的日级 95% CI 跨零。
5. **数据与代码缺口**：历史原始行情、预测/动作数组、Volume 视图最终构造阈值未发布；README 自述模块缺失与测试 import errors；仓库 HEAD 匿名多研究版 `paper/main.tex` 与 arXiv v1 不能混引，无法重算缺失数组。
6. **退化策略与显著性**：零换手 RR@1=1.000 若纳入总排名会制造“零换手胜出”假象；正代理分既没有统计显著证据，也没有实盘可成交组合验证，不能写成盈利能力。

## 8. 失效方式与反面证据

- **把正代理分写成实盘盈利能力**：最高正领先估计的日级 95% CI 跨零，且代理分不是组合收益；论文本身只做预测到动作的审计。
- **把 4/6 榜单翻转当成统计显著证明**：缺少配对差分数组，排名变化只是描述性；未翻转的 2 个面板代理分还是负的。
- **把 Eq.3 当年化夏普**：在 PEG-Bench 样本中 $\min(P,N)\equiv N$，$P=365\times86400$ 与 $P=252\times86400$ 的默认值差异对已发表数字零影响；但 $S=\sqrt{N}\,\bar{p}/s_0(p)$ 本质是逐窗代理损益的 $t$ 统计量，不是年化夏普。
- **把仓库 HEAD 当 arXiv v1**：HEAD 是匿名多研究版本，含 2026-11 扩展的新研究；不能把其中的新结论回填成 arXiv v1 的内容。
- **未核实的基线元数据**：不把 DeepLOB 写成有 Volume 面板结果；Prata / Kolm / DeepLOB 的期刊卷期页码在论文中未核实，本卡不补填。
- **缺失的历史数组**：原始行情、历史预测/动作数组与 Volume 最终阈值未发布，无法重算缺失历史数组。
- **把零换手当胜出**：所有面板零换手 RR@1=1.000 只是基准陷阱，必须隔离而不是纳入榜首比较。

## 关联卡片

- [回测核心评估指标体系与解读陷阱](backtest-metrics.md)
- [6 层反过拟合与跨标的零重调审计框架](overfitting-six-layer-audit.md)
- [LLM 回测的时间污染：参数记忆、匿名化失真与双时态知识图谱 PIT 评估](llm-backtest-temporal-contamination-and-pit-evaluation.md)
- [实盘与回测偏差的系统排查手册](live-backtest-discrepancy-debugging.md)
- [深度学习限价订单簿预测（DeepLOB / TLOB）：架构演进与实盘落地边界](../06-research-systems/deep-lob-and-transformer-microstructure.md)
- [交易者的统计学](../01-foundations/statistics.md)
