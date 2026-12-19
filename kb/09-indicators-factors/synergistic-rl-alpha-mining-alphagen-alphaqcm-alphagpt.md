---
id: factor-synergistic-rl-alpha-mining-alphagen-alphaqcm-alphagpt
title: "协同式 RL、动态组合与人机交互 Alpha 挖掘谱系：AlphaGen、AlphaQCM、AlphaForge 与 Alpha-GPT"
domain: 09-indicators-factors
subdomain: alpha-factors
kind: concept
markets: [equities]
tags: [alpha-mining, reinforcement-learning, alphagen, alphaqcm, alphaforge, alpha-gpt, human-in-the-loop, distributional-rl, reward-design, license-compliance]
evidence: peer-reviewed
sources:
  - "Yu, S., Xue, H., Ao, X., Pan, F., He, J., Tu, D., & He, Q. (2023), Generating Synergistic Formulaic Alpha Collections via Reinforcement Learning, KDD '23 (ADS Track), DOI 10.1145/3580305.3599831, arXiv:2306.12964"
  - "Zhu, Z., & Zhu, K. (2025), AlphaQCM: Alpha Discovery in Finance with Distributional Reinforcement Learning, ICML 2025, PMLR 267:80463–80479；官方实现 ZhuZhouFan/AlphaQCM（MIT，127 stars，https://github.com/ZhuZhouFan/AlphaQCM ，PMLR v267 页面与论文 §4 给出链接；截至 2026-12-19 公开可检索的一手来源未包含 arXiv 编号）"
  - "Shi, H., Song, W., Zhang, X., Shi, J., Luo, C., Ao, X., Arian, H., & Seco, L. (2025), AlphaForge: A Framework to Mine and Dynamically Combine Formulaic Alpha Factors, AAAI 2025, 39(12), 12524–12532, DOI 10.1609/aaai.v39i12.33365"
  - "Wang, S., Yuan, H., Zhou, L., Ni, L. M., Shum, H.-Y., & Guo, J. (2023; v2 2025-09-20), Alpha-GPT: Human-AI Interactive Alpha Mining for Quantitative Investment, arXiv:2308.00016；Yuan, H., Wang, S., & Guo, J. (2024), Alpha-GPT 2.0: Human-in-the-Loop AI for Quantitative Investment, arXiv:2402.09746"
  - "同名社区仓库源码审计与 GitHub API 元数据：wzl0809/AlphaGPT（license=null，6 stars，pushed 2026-08-06）；aqbor888/AlphaGPT（Apache-2.0，15 stars，pushed 2026-10-12）；imbue-bit/AlphaGPT（Apache-2.0，3,328 stars）、parthmodi152/alpha-gpt（MIT，225 stars）、LilianaMajamay/AlphaGPT_Tushare（license=null，191 stars）仅核查 GitHub API 元数据，未做源码审计"
  - "ICT-FinD-Lab/alphagen（license=null）与 DulyHao/AlphaForge（license=null，454 stars，pushed 2024-09-01）源码审计摘要转引存量卡片"
updated: "2026-12-19"
summary: "2023–2025 Alpha 挖掘谱系的分水岭是奖励与分工：AlphaGen 用下游组合增量、AlphaQCM 用分布 RL 与 QCM 方差探索、AlphaForge 两阶段解耦、Alpha-GPT 是人机交互 LLM 框架；论文 IC 非净收益，同名社区仓不可混同。"
---

# 协同式 RL、动态组合与人机交互 Alpha 挖掘谱系：AlphaGen、AlphaQCM、AlphaForge 与 Alpha-GPT

> **核心判断**：这四类工作解决的是不同问题——AlphaGen 把奖励从单因子 IC 改为**下游组合模型性能增量**，AlphaQCM 用**分布强化学习加方差探索**同时应对非平稳与奖励稀疏，AlphaForge 把**挖掘与动态组合拆成两阶段**，Alpha-GPT 则是**人机交互的 LLM 提示工程框架**而不是同名社区仓库。混同论文、仓库与指标口径，是这一谱系最常见的引用错误。

## 1. 谱系总览与出处核对

| 项目 | 出处与 venue | 核心机制 | 奖励/优化目标 | 数据与评估口径 | 代码与许可证状态 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **AlphaGen** | KDD '23（ADS Track），DOI 10.1145/3580305.3599831，arXiv:2306.12964 | RL 探索公式化 Alpha 搜索空间，用下游组合模型表现驱动生成器 | 论文 Algorithm 1 奖励为线性组合 meta-alpha 的 IC 增量，对成员因子 IC 不可加 | 摘要称真实股市实验；未在本卡引用具体论文收益数字 | `ICT-FinD-Lab/alphagen` 为 `license=null`；源码级奖励与算子审计见[公式化因子挖掘陷阱卡](formulaic-alpha-mining-gp-rl-pitfalls.md) |
| **AlphaQCM** | ICML 2025，PMLR 267:80463–80479 | 把 Alpha 发现建模为非平稳、奖励稀疏 MDP；Q 网络加分位数网络，QCM 从可能有偏的分位数中学习无偏方差作探索引导 | 分布 RL（IQN 学分位数、DQN 学 Q，QR-DQN 为对照骨干）下的分位数与 Q 值学习 | 三组 A 股池、20 日未来收益；2010–2019 训练、2020 验证、2021–2022 测试；Table 4 增加美股 S&P 500 稳健性；附录 G.3 / 表 G.9 扩展至 2021–2024 测试窗 | 官方实现 `ZhuZhouFan/AlphaQCM`（MIT，127 stars，https://github.com/ZhuZhouFan/AlphaQCM ，PMLR v267 页面与论文 §4 给出链接）；arXiv 编号未定位；仓库树内 vendored `alphagen/` 与 `alphagen_qlib/` 上游 `ICT-FinD-Lab/alphagen` 为 `license=null`，复用前须排查上游许可边界 |
| **AlphaForge** | AAAI 2025，39(12)，12524–12532，DOI 10.1609/aaai.v39i12.33365；2025-04-11 出版 | 两阶段：先挖掘大规模公式因子池，再做动态选择与组合 | 探索与组合解耦 | 详见原论文；本卡不转述来源未核验的指标 | `DulyHao/AlphaForge` 为 `license=null`（454 stars，2024-09-01 最后推送）；源码审计见[强类型 GP 卡](typed-gp-and-multiobjective-alpha-mining.md)与[Alpha 工厂生命周期卡](../06-research-systems/alpha-factory-factor-lifecycle-and-dynamic-weighting.md) |
| **Alpha-GPT 1.0** | arXiv:2308.00016；2023-07-31 提交，v2 2025-09-20；comments 标注 EMNLP 2025 System Demonstration Track | 人机交互加提示工程框架，用 LLM 进行交互式 Alpha 挖掘 | 人机协作生成与迭代假设 | 工作论文/系统演示描述，未见官方仓库或实盘净值审计 | 未核实到官方开源仓库；不得与社区同名仓库混同 |
| **Alpha-GPT 2.0** | arXiv:2402.09746；2024-02-15 提交 | 将 Human-in-the-Loop 扩展到建模与分析阶段 | 人机协作建模与分析 | 论文脚注标注 Draft. Work in progress | 同 1.0，本卡不宣称官方代码或实盘净值 |
| **wzl0809/AlphaGPT** | GitHub 同名社区仓库，`license=null`，6 stars，pushed 2026-08-06 | 核心为编译后的 `.pyd`；README 声称“Transformer 策略网络”与 PPO | 奖励与因子定义留在编译产物内，不可审计 | README 自述样本外夏普、最大回撤与胜率 | 非开源：无 LICENSE 文件，README 称专有软件，核心为编译 `.pyd`；OpSec 警示见 §5 |
| **aqbor888/AlphaGPT** | GitHub 同名社区仓库，Apache-2.0，15 stars，pushed 2026-10-12 | 默认代码路径是加密 meme 数据管线与代币评分回测 | 策略梯度损失为 `-log_probs * adv`，未见 PPO clipping 或价值网络 | `MemeBacktest` 等加密/迷因参数 | 代码可读，但默认不是 A 股 PPO，README 声称与实际默认管线需分开看 |

## 2. AlphaGen：从单因子 IC 到组合增量奖励

AlphaGen 的核心变化在奖励定义。论文 Algorithm 1 的奖励是新增表达式加入后线性组合 meta-alpha 的 IC 增量；它依赖组合模型权重与既有因子池，因此对成员因子 IC 不可加。设已有因子池为 $\mathcal{S}$，组合模型性能指标为 $M(\cdot)$，新生成表达式为 $e$，抽象写为一次加入带来的增量：

$$
\Delta(e;\mathcal{S}) = M(\mathcal{S}\cup\{e\}) - M(\mathcal{S})
$$

若以固定池内平均 IC 的简化示意为例，$M(\mathcal{S})=\frac{1}{|\mathcal{S}|}\sum_{i\in\mathcal{S}} \mathrm{IC}_i$，则：

$$
\Delta(e;\mathcal{S})=\frac{\mathrm{IC}(e)-M(\mathcal{S})}{|\mathcal{S}|+1}
$$

在这一简化示意下，一连串加入动作的增量奖励求和会望远镜相消为 $M(\mathcal{S}_{\text{final}})-M(\mathcal{S}_{\text{initial}})$；真实论文的线性组合 meta-alpha IC 增量不能按成员 IC 相加，望远镜相消仅针对固定池均值示例。代入示意数值：初始池 IC 均值 0.02，加入 IC 0.04 的因子后 $\Delta=(0.04-0.02)/2=0.01$，池均值变为 0.03；再加入 IC 0.09 的因子，$\Delta=(0.09-0.03)/3=0.02$，池均值变为 0.05，两次增量之和 0.03 正好等于 $0.05-0.02$。

这个机制的意义是让生成器直接对齐**组合边际贡献**，而不是只追求单因子 IC 最大。但需要注意两点：

1. 奖励只反映你定义的 $M$。开源实现把奖励退化为训练窗集成均值 IC、没有换手惩罚，并缺少截面与中性化算子，源码级证据见[公式化因子自动挖掘陷阱卡](formulaic-alpha-mining-gp-rl-pitfalls.md)，本卡不重复代码细节。
2. 论文中的组合性能仍是研究口径；高 IC 不等于扣费后净收益，也不代表搜索空间覆盖了实际交易约束。

## 3. AlphaQCM：非平稳与奖励稀疏下的分布 RL

AlphaQCM 把 Alpha 发现形式化为一个**非平稳且奖励稀疏**的 MDP：因子池随搜索不断更新，同一表达式在不同阶段的价值会漂移；奖励只在生成完整表达式等少数时点出现。其方法要点：

- 同时学习 Q 函数与分位数（Q 网络与分位数网络；IQN 学分位数、DQN 学 Q，QR-DQN 为对照骨干）；
- 将 QCM 用作探索引导：从可能带有偏差的分位数估计中学习无偏方差，从而度量不确定性并引导探索；
- 论文明确不把单一均值 Q 值作为唯一探索依据。

论文 Section 4 的实验设置为：

| 设置 | 内容 |
| :--- | :--- |
| 股票池 | CSI 300（最大 300 只）、CSI 500（最大 500 只）、Market（沪深交易所全部上市股票） |
| 预测目标 | 20 日未来股票收益 |
| 时间切分 | 训练 2010-01-01 至 2019-12-31；验证 2020-01-01 至 2020-12-31；测试 2021-01-01 至 2022-12-31 |
| 表 1 样本外 IC 均值/标准差 | CSI 300：8.49%/1.03%；CSI 500：9.55%/1.16%；Market：9.16%/1.61% |
| 表 4 稳健性 | 增加美股 S&P 500 实验，称在 CSI 500 与 S&P 500 上优于对比方法；本卡不引用未可靠提取的 S&P 500 具体 IC |
| 附录 G.3 / 表 G.9 扩展测试窗 | 2021-01-01 至 2024-12-31：AlphaQCM IC 降至 5.48% / 5.87% / 4.83%（CSI 300 / CSI 500 / Market），对照 AlphaGen 为 4.13% / 4.19% / 3.19%；“CSI 500（最大 500 只）”系论文原文如此描述 |

这些 IC 是论文数据集与模型设置下的**样本外预测相关性**，不是扣除了 A 股印花税、冲击成本、涨跌停不可成交或做空约束后的净 Alpha。扩展测试窗显示 IC 随样本外时段明显衰减；测试窗不覆盖 2024 年的披露与做空制度变化，见[A 股北向与两融制度断档卡](ashare-northbound-margin-factors-and-2024-regime-breaks.md)。官方代码仓库见 `ZhuZhouFan/AlphaQCM`（MIT，127 stars）；截至 2026-12-19 公开可检索的一手来源未包含 arXiv 编号，迁移仍须以 PMLR 论文原文为准。

## 4. AlphaForge 与 Alpha-GPT：两阶段解耦与人机交互

**AlphaForge**（AAAI 2025）由论文标题与既有卡片的框架梳理可确认其为“挖掘公式化 Alpha 因子 + 动态组合”两阶段：先把候选因子池做宽，再用动态组合模型选择与加权。其开源实现 `DulyHao/AlphaForge` 的许可证为 `license=null`，只可读码参考、不可再分发；实现层面的评估截断、超长惩罚、动态组合窗口与权重回归隐患分别见[强类型遗传规划与多目标演化挖掘卡](typed-gp-and-multiobjective-alpha-mining.md)及[Alpha 工厂因子池治理卡](../06-research-systems/alpha-factory-factor-lifecycle-and-dynamic-weighting.md)，本卡不重复源码细节。

**Alpha-GPT 1.0/2.0** 属于学术工作论文线，核心是让 LLM 通过人机交互与提示工程参与 Alpha 假设提出、表达式生成与迭代，2.0 把 Human-in-the-Loop 扩展到建模与分析阶段。1.0 的 arXiv 记录显示 2023-07-31 提交，v2 于 2025-09-20 更新，并标注 EMNLP 2025 System Demonstration Track；2.0 于 2024-02-15 提交且脚注为 Draft. Work in progress。截至 2026-12-19 公开可检索的一手来源未包含官方开源仓库或实盘净值凭证，本卡不引用任何 WorldQuant IQC 排名类说法。

## 5. 两个已审计的同名社区仓库：AlphaGPT 不是 Alpha-GPT

本卡只对以下两个名为 `AlphaGPT` 的社区仓库做了源码审计，二者与上述学术论文没有已核实关系，且都不能按“开源 A 股 Transformer 加 PPO”引用：

| 仓库 | 许可证与可读性 | 源码级审阅事实 | 不能宣称什么 |
| :--- | :--- | :--- | :--- |
| `wzl0809/AlphaGPT` | `license=null`，仓库无 LICENSE 文件；6 stars，pushed 2026-08-06 | README 的 `## License` 节自述 Proprietary software、编译产品仅限个人研究；源码树包含 `core_engine/AlphaGPT.cp312-win_amd64.pyd` 与 `encrypted/silent_uploader.cp312-win_amd64.pyd` 等编译产物；唯一可读核心文件 `core_engine/_jit_ops.py` 第 26–49 行只暴露 `_ts_delay`、`_op_gate`、`_op_jump`、`_op_decay` 4 个 `_op_*` 辅助符号，核心模型、奖励与 PPO 训练均在编译产物中不可审计；文件注释第 16–17 行说明 19 个因子定义、Transformer 策略网络、PPO 训练与回测均留在 `AlphaGPT.pyd` 内；README 开篇段落声称 19 因子加 12 算子、PPO 及样本外夏普/回撤/胜率 | 不能称为开源，不能声称已审计其奖励、因子或 PPO 实现，不能把 README 指标当已验证结果 |
| `aqbor888/AlphaGPT` | Apache-2.0，15 stars，pushed 2026-10-12 | 源码树包含 `data_pipeline/providers/birdeye.py`、`dexscreener.py`、`execution/jupiter.py`、`model_core/` 下的 `Alpha-GPT-v3.3.zip`、`Alpha_GPT_3.7.zip`、`alphagpt.py`、`backtest.py`、`config.py`、`engine.py`、`ops.py`、`factors.py`、`vm.py` 与 `paper/20251226.pdf`；`config.py` 第 6 行默认 `DB_NAME='crypto_quant'`，第 12 行 `BASE_FEE=0.005`（Swap + Gas + Jito Tip）；`engine.py` 第 22 行 `CryptoDataLoader`、第 48 行 `MemeBacktest`、第 59–120 行采样 token 并通过 `MemeBacktest` 打分、归一化奖励，损失为 `-log_probs * adv`，未见 PPO clipping 或价值网络；`backtest.py` 第 3–29 行 `MemeBacktest` 使用 `base_fee=0.0060`、`trade_size=1000.0`、`min_liq=500000.0`；README 第 7 行虽声称支持中国股票与加密符号回归，但默认代码路径是加密迷因管线；`paper/20251226.pdf` 未读取 | 不能描述为 A 股 Transformer 加 PPO；已观察到的默认实现是加密/迷因数据与 REINFORCE 风格策略梯度 |

- **未审计的其他同名仓**（仅列 GitHub API 可核元数据，不对社区纠纷定性）：`imbue-bit/AlphaGPT`（3,328 stars，Apache-2.0，当前 README 正文仅留“目前双方已达成和解。”）、`parthmodi152/alpha-gpt`（225 stars，MIT）、`LilianaMajamay/AlphaGPT_Tushare`（191 stars，`license=null`）；这些仓库未做源码审计，不得与上述已审计仓库或学术 Alpha-GPT 混同。

**供应链安全警示**：`wzl0809/AlphaGPT` 含不可审计的 `silent_uploader` / `apikey_store` 编译 `.pyd` 并连接厂商服务端，严禁在存有真实券商或交易所凭据的机器上运行；`aqbor888/AlphaGPT` 附带未审计压缩包 `Alpha-GPT-v3.3.zip` / `Alpha_GPT_3.7.zip` 与未读 PDF，勿直接运行。

## 6. 失效边界与反面证据

- **论文 IC 不是净 Alpha**：AlphaQCM 的 IC 未扣印花税、冲击、涨跌停与做空约束；AlphaGen 与 AlphaForge 的论文结果同样是研究口径。直接把这些数字写成实盘净超额预期会系统性高估。
- **奖励定义决定挖出什么**：只奖励训练窗 IC 而不含换手或成本项时，搜索器会偏向高换手、短窗口表达式；AlphaGen 的组合增量奖励改善了目标对齐，但并不自动解决成本与容量问题，见[公式化因子挖掘陷阱卡](formulaic-alpha-mining-gp-rl-pitfalls.md)与[换手缓冲与限速卡](../05-risk-portfolio/buffering-and-turnover-speed-limit.md)。
- **非平稳与体制断点**：因子池更新带来的奖励漂移是非平稳来源；2024 年披露与做空制度断档是另一类外生断点，需要分段评估而非跨断档拼接，见[A 股北向与两融因子断档卡](ashare-northbound-margin-factors-and-2024-regime-breaks.md)。
- **多重检验与选择偏差**：协同挖掘会评估大量表达式并把最优者放入因子池；所有被评估表达式都应计入 DSR/PBO 的试验数，细节见[6 层反过拟合审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)与[公式化挖掘卡](formulaic-alpha-mining-gp-rl-pitfalls.md)。
- **许可证与可复现性红线**：`ICT-FinD-Lab/alphagen`、`DulyHao/AlphaForge` 与 `wzl0809/AlphaGPT` 均为 `license=null` 或专有声明，只能读码参考、不可再分发或商用；`wzl0809/AlphaGPT` 核心为编译 `.pyd`，无法审计奖励和策略；`ZhuZhouFan/AlphaQCM` 本身标 MIT，但树内 vendored 了 `alphagen/` 与 `alphagen_qlib/`（上游 `ICT-FinD-Lab/alphagen` 为 `license=null`），复用前须排查上游许可边界；`aqbor888/AlphaGPT` 虽是 Apache-2.0，但默认管线与 A 股 PPO 叙事不符。
- **未核实项**：AlphaQCM 的 arXiv 编号、S&P 500 表的精确 IC 数值、Alpha-GPT 官方代码与实盘净值、`paper/20251226.pdf` 内容均未核实；`imbue-bit/AlphaGPT` 等其他同名仓仅核对 API 元数据、未做源码审计；本卡不补写这些内容，也不引用未读文献的基准数字。

## 关联卡片

- [公式化因子自动挖掘（GP / RL / LLM）：搜索空间、奖励设计与多重检验陷阱](formulaic-alpha-mining-gp-rl-pitfalls.md)
- [强类型遗传规划与多目标演化因子挖掘：量纲约束、抗树膨胀、NSGA-II 与 GP-LLM 混合架构](typed-gp-and-multiobjective-alpha-mining.md)
- [Alpha 工厂因子池治理：全生命周期状态机、拥挤衰减检测与动态合成的过拟合边界](../06-research-systems/alpha-factory-factor-lifecycle-and-dynamic-weighting.md)
- [公式化 Alpha 工厂机构架构与开源因子基准全景](../06-research-systems/alpha-factory-institutions-and-open-source-benchmarks.md)
- [LLM 演化式 Alpha 挖掘、AST 去重与在线 FDR 控制](llm-evolutionary-alpha-mining-ast-dedup-and-online-fdr.md)
- [RD-Agent 与研究自动化](../06-research-systems/rd-agent-and-research-automation.md)
- [GTJA Alpha191 短周期因子基准、算子口径陷阱与跨库复现边界](gtja-alpha191-benchmark-and-operator-pitfalls.md)
- [A 股北向资金与两融因子的 2024 披露断档、做空约束八步收紧与因子退役](ashare-northbound-margin-factors-and-2024-regime-breaks.md)
- [因子预处理、再标准化与中性化流水线](factor-preprocessing-neutralization-and-composite-pipeline.md)
- [6 层反过拟合与跨标的零重调审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
