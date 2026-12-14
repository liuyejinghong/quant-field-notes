---
id: sys-time-series-foundation-models-chronos-timesfm
title: "时间序列基础模型（TSFM）在量化中的实证边界：Chronos、TimesFM 源码机制与收益/波动率分化"
domain: 06-research-systems
subdomain: modeling
kind: concept
markets: [equities, futures, fx, crypto-spot, multi-asset]
tags: [tsfm, chronos, timesfm, foundation-model, realized-volatility, zero-shot, lookahead-bias, time-series]
evidence: empirical
sources:
  - "Ansari, A. F., Stella, L., Turkmen, C., Zhang, X., Mercado, P., Shen, H., et al. (2024). Chronos: Learning the Language of Time Series. TMLR, arXiv:2403.07815."
  - "Ansari, A. F., Shchur, O., Küken, J., Auer, A., Han, B., Mercado, P., et al. (2025). Chronos-2: From Univariate to Universal Forecasting. arXiv:2510.15821."
  - "Das, A., Kong, W., Sen, R., & Zhou, Y. (2024). A decoder-only foundation model for time-series forecasting. ICML 2024, arXiv:2310.10688."
  - "Rahimikia, E., Ni, H., & Wang, W. (2025). Re(Visiting) Time Series Foundation Models in Finance. Working Paper, arXiv:2511.18578."
  - "Brini, A. (2026). Forecasting Realized Volatility with Time Series Foundation Models: A Comparison with Econometric Benchmarks. Working Paper, arXiv:2607.05291."
  - "Goel, A., Pasricha, P., Magris, M., & Kanniainen, J. (2025). Foundation Time-Series AI Model for Realized Volatility Forecasting. Working Paper, arXiv:2505.11163."
  - "amazon-science/chronos-forecasting (Apache-2.0, 6,533★ as of 2026-12-14) 源码审计：src/chronos/chronos.py::MeanScaleUniformBins、src/chronos/chronos2/config.py"
  - "google-research/timesfm (Apache-2.0, 36,316★ as of 2026-12-14) 源码审计：src/timesfm/configs.py::ForecastConfig、src/timesfm/timesfm_2p5/{timesfm_2p5_base.py,timesfm_2p5_torch.py}"
updated: 2026-12-14
summary: "零样本时间序列基础模型（Chronos/TimesFM）在低信噪比金融超额收益上普遍不敌强基线；在已实现波动率这类正值长记忆序列上，作为一类仍难整体战胜 Log-HAR，须靠增量微调或与计量模型等权融合，并严控缩放截断、对称漂移与预训练时间污染。"
---

# 时间序列基础模型（TSFM）在量化中的实证边界：Chronos、TimesFM 源码机制与收益/波动率分化

> **核心判断**：预训练时间序列基础模型（Time Series Foundation Models, TSFMs）把“能源/零售/交通”的零样本泛化范式带入量化工具链，但**金融收益预测与金融波动率预测是两道信噪比完全不同的考题**。在近白噪声的日频超额收益上，开箱即用的零样本 TSFM 普遍表现不佳；即便在长记忆、强聚集的已实现波动率上，零样本 TSFM 作为一个类别也未能整体击败轻量级的 Log-HAR，真正可用的路径只有两条——**把 TSFM 放入波动率/风险代理的增量微调或与计量模型做组合平均**，绝不能把零样本价格预测直接接进实盘信号。

---

## 1. 两大代表架构与一手源码机制对照

量化生态图谱中曝光度最高的两大开源 TSFM 均采用 Apache-2.0 许可，但数值编码与推理护栏差异极大：

| 维度 | Chronos / Chronos-2（`amazon-science/chronos-forecasting`） | TimesFM / TimesFM 2.5（`google-research/timesfm`） | 量化建模含义 |
| :--- | :--- | :--- | :--- |
| **核心范式** | Chronos v1：T5 编解码器（20M–710M），均绝对值缩放 + 均匀分箱离散化，交叉熵训练（Ansari et al., 2024, *TMLR*）；Chronos-2：引入 Group Attention 在组内序列/变量/协变量间做上下文学习（Ansari et al., 2025） | 连续空间补丁化 Decoder-Only Transformer（ICML 2024 预训练于千亿级时序点，Das et al., 2024）；TimesFM 2.5 源码默认 20 层、`model_dims=1280`、16 头、`input_patch_len=32`、`output_patch_len=128`、`context_limit=16384` | Chronos v1 离散分箱对输入尺度极敏感；TimesFM 2.5 在连续空间直接输出点预测与 9 个分位数 `(0.1..0.9)` |
| **多变量与协变量** | Chronos v1 仅单变量；Chronos-2 通过合成多变量数据训练 Group Attention 支持多变量与协变量（`Chronos2CoreConfig` 默认 `d_model=512`、`num_layers=6`、`num_heads=8`、RoPE） | 核心解码器单变量；`forecast_with_covariates` 通过外挂线性 Ridge 回归（`xreg_mode` 支持 `xreg + timesfm` 或 `timesfm + xreg`，须开 `return_backcast=True`）拟合残差 | 两者均非天然的横截面资产定价模型，无法替代行业/市值中性化与风险因子协方差约束 |
| **尺度与符号预处理（源码实读）** | `MeanScaleUniformBins._input_transform` 按非缺失值均绝对值缩放后用 `torch.bucketize(..., right=True)` 分箱并截断至 `[0, n_tokens - 1]` | `ForecastConfig` 默认 `force_flip_invariance=True`、`infer_is_positive=True`、`fix_quantile_crossing=False`、`normalize_inputs=False`；`forecast()` 先 `strip_leading_nans` 再用 `np.interp` 线性插值内部 `NaN` 后左侧补零 | **源码默认开关直接改变金融序列分布特性**（见第 2 节数学拆解） |

---

## 2. 源码级数值机理：为什么“喂什么序列”决定成败

### 2.1 Chronos 的均绝对值缩放与分箱坍缩

实读 `src/chronos/chronos.py::MeanScaleUniformBins._input_transform`，其对每条上下文序列 $x_t$（非 `NaN` 索引集合 $\mathcal{V}$）执行：

$$
s = \frac{1}{|\mathcal{V}|}\sum_{t \in \mathcal{V}} |x_t|, \qquad \tilde{x}_t = \frac{x_t}{s}
$$

当不满足 $s > 0$（全零或全 `NaN` 序列，`~(scale > 0)`）时回退 $s = 1.0$，随后把 $\tilde{x}_t$ 映射进区间 $[a, b]$ 的均匀分箱并 `clamp` 截断到首尾边界箱。设输入序列在窗口内的归一化跨度为 $\Delta \tilde{x} = \max_t \tilde{x}_t - \min_t \tilde{x}_t$，则实际被激活的离散词表占比近似为 $\Delta \tilde{x} / (b - a)$：

- **直接喂入非平稳价格的精度坍缩**：若某指数 ETF 在窗口内从 $500$ 波动至 $520$，则 $s \approx 510$，$\tilde{x}_t \in [0.980, 1.020]$，跨度仅 $\Delta \tilde{x} \approx 0.04$，整段行情被压扁进极少数相邻分箱，微弱的价格变化在量化阶段即被擦除。
- **重尾收益的边界截断**：若改喂对数收益率，平静期 $|r_t|$ 很小导致 $s$ 偏小，一旦窗口内或未来出现 $10\sigma$ 级别闪崩，极值 $\tilde{x}_t$ 超出 $[a, b]$ 即被硬截断至边界箱，低估尾部冲击幅度。

### 2.2 TimesFM 2.5 的符号翻转对称化与非负/分位数开关

实读 `src/timesfm/timesfm_2p5/timesfm_2p5_torch.py` 与 `src/timesfm/configs.py::ForecastConfig`：

1. **符号翻转不变性（`force_flip_invariance=True`）**：为了强制满足 $\mathrm{TimesFM}(aX + b) = a \cdot \mathrm{TimesFM}(X) + b$ 对 $a < 0$ 也成立，解码器分别对正向输入 $X$ 与取反输入 $-X$ 各跑一次前向传播，经 `flip_quantile_fn` 将 9 个分位数索引 $(0.1, \dots, 0.9)$ 倒序翻转后做反对称平均：

$$
\hat{y}_{\mathrm{sym}}(X) = \frac{\hat{y}(X) - \hat{y}(-X)}{2}, \qquad \hat{Q}^{\mathrm{sym}}_{q}(X) = \frac{\hat{Q}_{q}(X) - \hat{Q}_{1-q}(-X)}{2}
$$

- **数值检验**：若底层模型受增长型预训练语料影响带有常数向上漂移 $c > 0$（即 $\hat{y}(X) = c + g(X)$ 且 $g(-X) = -g(X)$），则 $\hat{y}_{\mathrm{sym}}(X) = \frac{(c + g(X)) - (c - g(X))}{2} = g(X)$，常数方向漂移被严格抵消；分位数同样满足 $\hat{Q}^{\mathrm{sym}}_{0.1}(-X) = -\hat{Q}^{\mathrm{sym}}_{0.9}(X)$。代价是每次推理须执行 **2 次完整解码前向传播**，推理延迟翻倍。
2. **非负截断（`infer_is_positive=True`）**：源码按单条序列沿时间轴判定 `is_positive = torch.all(inputs >= 0, dim=-1, keepdim=True)`，并在翻转平均**之后**执行 `torch.maximum(full_forecast, torch.zeros_like(full_forecast))`。这对已实现波动率（$RV_t \ge 0$）有利，但对带符号的收益率、价差或基差却暗藏陷阱——一旦某条序列在回望窗口内恰巧全程非负，模型会静默把未来点预测与低分位数（如 $q=0.1$）一并截断为 $\ge 0$，既抹去下尾风险又破坏 `force_flip_invariance` 对称性（$X \ge 0$ 被截断而 $-X \le 0$ 不会）；输入带符号金融序列时必须显式设 `infer_is_positive=False`。
3. **分位数交叉默认不修复（`fix_quantile_crossing=False`）**：若直接取 $0.1 / 0.9$ 分位数作为风控带宽或止损区间，必须显式开启 `fix_quantile_crossing=True`（源码以中位数下标 `5` 为锚，对下标 `4..1` 向下取 `min`、对 `6..9` 向上取 `max` 单调化），否则尾部区间可能倒挂。

---

## 3. 金融实证双轨证据：收益预测 vs 已实现波动率

学术界 2025–2026 年的独立评测清晰揭示了 TSFM 在两类金融目标上的巨大分化：

### 3.1 全球日频超额收益：零样本普遍失效，领域预训练亦难稳赢强基线

Rahimikia, Ni & Wang (2025, `arXiv:2511.18578`) 在大规模全球日频超额收益数据集上系统对比了 TSFM 的零样本推理、微调与从零金融预训练，并与强基线对照，核心结论为：

- **开箱即用的零样本 TSFM 普遍表现不佳**：近白噪声的日频超额收益与能源/交通等高周期性预训练语料结构迥异；
- **金融原生预训练仅在特定长窗口毛组合表现上有所改善**：扩大预训练语料与合成数据增强在较长输入窗口的特定配置下有效，但不同超参配置在预测误差与组合指标间呈现混合效应（mixed effects）；
- **总体未能稳定超越强基线**：与 [Transformer 不敌树模型](transformer-vs-tabular-in-quant.md) 的横截面规律一致，在低信噪比收益预测中盲目引入 TSFM 极易在验证不足时酿成实盘亏损。

### 3.2 已实现波动率（RV）：长记忆更匹配，但零样本仍未整体战胜 Log-HAR

相比收益率，已实现波动率严格非负、强均值回归且具备跨尺度长记忆（日/周/月），是 TSFM 最具潜力的金融落点，但现有两项独立评测同样划清了上限：

1. **多模型零样本横评（Brini, 2026, `arXiv:2607.05291`）**：在 VOLARE 数据集覆盖的 50 个全球资产（股票、外汇、期货）上，对比 **9 个零样本 TSFM** 与 **8 个计量经济模型**（含 HAR 族）在 1 日、5 日、22 日步长上的已实现波动率预测：
   - **TSFM 作为一类并未击败计量基准**：只有体量最小的 Tiny Time Mixers（TTM）在全部测试步长上录得低于 Log-HAR 的平均 QLIKE 损失，且优势幅度极窄；
   - **统计上难分高下**：在多数资产上，模型置信集（Model Confidence Set, MCS）同时包含 TTM、Log-HAR 及其他多个模型；
   - **选模型比“是否用 TSFM”更关键**：9 个基础模型之间的精度分化，远大于最优 TSFM 与 Log-HAR 之间的差距；
   - **经济价值极薄但组合互补**：对恒定目标波动率投资者而言，TTM 相对 Log-HAR 的优势在扣除交易成本前仅值**每年几个基点**；但因 TTM 与 Log-HAR 的预测误差结构不同，两者的**等权平均**即可追平最佳单模型，并进入几乎全部资产的 MCS。
2. **增量微调路径（Goel, Pasricha, Magris & Kanniainen, 2025, `arXiv:2505.11163`）**：专门评测 TimesFM 用于已实现波动率预测时发现，零样本 TimesFM 仅构成合理基线，必须引入**面向时变金融数据的增量微调（incremental fine-tuning）**，才能在 Diebold-Mariano 与 Giacomini-White 检验下统计显著优于传统波动率模型。

---

## 4. 量化落地边界与实操清单

- **明确禁止用作零样本方向性 Alpha 生成器**：在日频/周频股票或期货超额收益预测中，先过 Ridge / LightGBM + 严格截面中性化基线；未在扣费净夏普与滚动样本外显著击败强基线前，不部署 TSFM 方向信号。
- **优先落点是风险与波动率代理的融合分量**：在波动率目标化、期权隐波/实现波对照或动态仓位缩放中，用轻量 TSFM（或增量微调后的模型）与 Log-HAR / GJR-GARCH 做等权或受约束组合，验证成本后的换手增量是否吞噬微薄的年化基点增益。
- **强制执行三项接入前体检**：
  1. **符号翻转零检验（Flip Null Test）**：对测试输入构造镜像序列 $-X$ 或零漂移合成随机游走，验证模型输出不存在隐性单边向上漂移（若使用 TimesFM 2.5，保持 `force_flip_invariance=True` 并计入 2 倍推理延迟）；
  2. **NaN 与停牌显式治理**：调用 TimesFM 前禁止将含长期停牌/退市缺口的序列直接交给内置 `linear_interpolation`（`np.interp` 会用缺口两侧观测线性插出虚构成交价），须先按交易日历对齐并区分停牌与数据缺失；
  3. **开启单调分位数与尺度校准**：将分位数输出用于风控带宽时，显式开启 `fix_quantile_crossing=True`，并对 Chronos 类离散模型输入平稳化变换（如对数波动率 $\log RV_t$ 或标准化残差）而非裸价格水平。

---

## 5. 失效方式与反面证据

1. **预训练语料时间污染（Temporal Contamination）**：通用 TSFM 预训练语料囊括大量公开历史时间序列，若回测区间早于或重叠于模型权重预训练截止日，表面样本外（zero-shot）实际混入历史体制记忆，必须参照 [LLM 与 RAG 投研去污染协议](../08-agent-workflows/rag-and-llm-in-quant-research.md) 登记权重发布日并仅以发布日之后的纯后截断窗口作为可交易证据。
2. **用单变量预测误差替代横截面组合评估**：绝大多数 TSFM 论文以单序列 MASE / CRPS 评优，但多空组合收益取决于同一截面上资产的相对排序、相关性结构与换手成本；单序列点误差略降完全可能伴随截面 Rank IC 归零或换手暴增。
3. **把“通用开源库下载量高”误当量化实盘有效**：基础模型仓库因跨能源、零售、IoT 与自动化 CI 拉取而拥有极高星标与包下载量，与金融市场扣费净收益毫无因果关系。
4. **忽略推理延迟与重训成本**：数千万至数亿参数模型开启 `force_flip_invariance=True` 或滚动增量微调后，全市场数千只标的日终/盘中推理与运维成本远高于仅需数个 OLS 参数的 Log-HAR；当成本前优势仅几个 bps/年时，工程维护与算力开销极易直接构成负 ROI。

---

## 关联卡片

- [为什么 Transformer 在股票/低信噪比金融预测中常不敌树模型](transformer-vs-tabular-in-quant.md)
- [GARCH 族模型、EWMA 与 HAR-RV 已实现波动率预测](../01-foundations/garch-and-har-rv-volatility.md)
- [LLM 与检索增强（RAG）在投研中的正确定位与幻觉陷阱](../08-agent-workflows/rag-and-llm-in-quant-research.md)
- [波动率目标化策略](../02-strategies/multi-asset/volatility-targeting.md)
- [6 层反过拟合与跨标的零重调审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
- [GitHub 量化交易高含金量开源生态全景与选型指南](open-source-quant-projects-landscape.md)
