---
id: sys-transformer-vs-tabular-in-quant
title: "为什么 Transformer 在股票/低信噪比金融预测中常不敌树模型"
domain: 06-research-systems
subdomain: modeling
kind: concept
markets: [equities, crypto-spot, crypto-perp, multi-asset]
tags: [transformer, lightgbm, xgboost, machine-learning, tabular, non-stationary, overfitting]
evidence: empirical
sources:
  - "Grinsztajn, L., Oyallon, E., & Varoquaux, G. (2022). Why do tree-based models still outperform deep learning on typical tabular data? NeurIPS."
  - "Zeng, A., et al. (2023). Are Transformers Effective for Time Series Forecasting? AAAI."
  - "Gu, S., Kelly, B., & Xiu, D. (2020). Empirical Asset Pricing via Machine Learning. Review of Financial Studies."
  - "Google Research (2026). TabFM: Tabular Foundation Model (arXiv:2609.37959; https://github.com/google-research/tabfm, Apache-2.0 源码 / tabfm-non-commercial-v1.0 权重)"
  - "FMZ Digest 10981, 如果你学得够慢，那么你什么也不用学——TabFM 预测框架应用于量化领域的实践 (2026-07-10), ianzeng123, https://www.fmz.com/digest-topic/10981（作者工程初试，无完整样本外对比）"
updated: 2026-12-19
summary: "低信噪比、非平稳且高度表格化的横截面因子预测，归纳偏置天然偏向强正则 GBDT 与轻量时序模型；重型 Transformer 在样本不足与体制漂移下极易拟合过期噪声，不能盲目迷信大模型。"
---

# 为什么 Transformer 在股票/低信噪比金融预测中常不敌树模型

> **核心判断**：不是 Transformer 架构不够强，而是中低频金融收益预测本质上是**极低信噪比的表格学习 + 横截面排序 + 持续体制漂移**问题，而非 NLP 式的稳态长序列建模；在此类任务上，LightGBM / CatBoost / 轻量 GRU 击败重型 Transformer 是常态而非反常。

## 数学本质：有效样本量、信噪比与过拟合边界

### 1. 有效样本量坍缩与参数容量过载

假设横截面包含 $M$ 个资产、$T$ 个时间截面，名义样本行数高达 $M \times T$。但同一截面内资产受共同市场/风格因子驱动（平均横截面相关性 $\bar{\rho} \approx 0.3\text{--}0.6$），且多期标签存在时间重叠，真实独立**有效样本量**远低于名义行数：

$$n_{\text{eff}} \approx \frac{M \cdot T}{\big(1 + (M - 1)\bar{\rho}\big)\cdot \tau_{\text{autocorr}}}$$

例如 $M = 100$ 个加密币种、$T = 1{,}000$ 天看似有 $100{,}000$ 行数据，若 $\bar{\rho} = 0.5$、标签持仓 3 天，有效独立样本仅约 $n_{\text{eff}} \approx 660$。当真实预测信噪比 $\text{SNR} = R^2_{\text{true}} \in [0.003, 0.015]$ 时，样本外预期解释度受参数自由度 $p$ 惩罚：

$$\mathbb{E}[R^2_{\text{OOS}}] \approx R^2_{\text{true}} - c \cdot \frac{p}{n_{\text{eff}}}$$

拥有数十万至数百万参数的多层自注意力网络，只要 $p / n_{\text{eff}}$ 失控，样本外误差立刻碾压微弱的 $R^2_{\text{true}}$。

### 2. 训练损失与净夏普目标错位

按带成本修正的基本定律，策略扣费净夏普近似为：

$$\text{SR}_{\text{net}} \approx \text{IC} \cdot \sqrt{\text{BR}} - \frac{2 \cdot \text{TO}_{\text{ann}} \cdot c_{\text{eff}}}{\sigma_{\text{ann}}}$$

深度网络若用逐日 MSE 或无换手惩罚的 Rank Loss 训练，容易输出高频剧烈抖动的预测值——表面 Rank IC 提升 $0.005$，却把换手率 $\text{TO}_{\text{ann}}$ 拉高 $2\text{--}3$ 倍，扣费后净夏普反而大幅落后于输出更平滑、稀疏的浅层树模型或岭回归。

## 六大结构性原因

1. **信噪比极低，高容量模型优先记住噪声**：金融预测噪声占比超 $98\%$，全局自注意力极易记住样本期内偶然的极端行情或标签毛刺，形成样本内惊艳、样本外坍塌。
2. **因子预测本质是表格任务（Tabular ML）**：在 Alpha158/Alpha360 等横截面因子排序任务中，树模型通过轴对齐切分天然处理异质特征尺度、非单调阈值、缺失值与重尾异常值，无需繁琐归一化。
3. **非平稳性与体制切换**：自然语言语法千年稳态，金融市场的风格拥挤度与流动性结构每隔 2–4 个季度就发生漂移；Transformer 在长窗口（如 256–512 步）上学到的复杂长程注意力权重极易过期。
4. **有效样本量严重不足**：表面百万行面板数据在横截面共线性与时间自相关下，实际独立自由度往往不足千级，喂不饱高参数深层注意力架构。
5. **训练目标与实盘复利脱节**：纯预测精度（MSE/IC）忽视换手摩擦、流动性冲击与组合风控约束。
6. **金融局部结构归纳偏置**：绝大多数有效量价结构集中在局部短中期（近 3–20 根 K 线）与稀疏交互，局部卷积（TCN）、轻量循环网络（GRU）与浅层 GBDT 更贴合问题先验。

## 量化模型选型对照表

| 模型家族 | 核心归纳偏置 | 最低有效样本需求 | 抗体制漂移与可解释性 | 典型实盘最佳适用场景 |
|---|---|---|---|---|
| **Ridge / ElasticNet** | 全局线性 + 强收缩 | 低（数百独立截面） | **极高**；系数稳定、极难过拟合 | 低频宏观/多资产配置、弱信号因子合成基线 |
| **LightGBM / CatBoost** | 轴对齐非线性切分 | 中（数千有效样本） | **高**（控深 `max_depth=3..5`） | 日/小时频横截面多因子排序（如股票/加密面板） |
| **轻量 GRU / TCN** | 局部递推/卷积时序 | 中高 | 中；需配合滚动重训与 Dropout | 原始量价 K 线端到端短期趋势与波动特征提取 |
| **Transformer / PatchTST** | 全局成对自注意力 | **极高**（百万级高频/多模态） | 低（需强正则与低秩/通道独立约束） | **高频 L2/L3 盘口序列、跨资产多源新闻/财报多模态融合** |

## 实战模型迭代纪律

- **基线顺序不可跳过**：先跑通零 ML 规则或 Ridge 线性基线 → 浅层强正则 GBDT（LightGBM/CatBoost）→ 轻量 GRU/TCN；每升一档复杂度，必须在严格 Purged/Embargoed CV 与**扣费净夏普**上显著超越前档；
- **把 $80\%$ 算力花在特征、标签与执行真实度上**：改进样本权重、标签周期、行业/波动中性化与 Maker-First 成本控制，回报远高于替换骨干神经网络。

## 表格基础模型（TabFM）在金融时序中的零样本初试与边界（FMZ 10981）

与“为每个数据集重训一个大模型”不同，Google Research 的 TabFM 把表格监督学习重构成上下文学习（ICL）：推理时不更新任务参数，而是把带标签的历史样本作为上下文，一次性前向输出新样本的类别概率或回归值。

### 一手仓库与技术报告口径（`google-research/tabfm` / `arXiv:2609.37959`）

- **模型规模与预训练数据**：按 Google Research 技术报告与官方博客口径，TabFM 是 **400M 参数**的表格基础模型，训练数据全部来自结构因果模型（SCM）动态生成的合成表格，而非真实业务表；源码以 Apache-2.0 发布，但默认预训练权重另受 `tabfm-non-commercial-v1.0`（**non-commercial, non-production**，非商业且非生产用途）许可约束。
- **接口与后端**：提供 scikit-learn 风格的 `TabFMClassifier` / `TabFMRegressor`；同时支持 JAX（`flax.nnx`）与 PyTorch 后端，要求 **Python ≥ 3.11**。`fit()` 主要完成编码、尺度处理与上下文准备，并不在当前数据集上重训预训练参数；按 Hugging Face 权重目录与 FMZ 作者实测，JAX 分类检查点约 6 GB 量级。
- **零样本不等于免验证**：官方定位是 zero-shot 表格预测，适合混合数值/类别列的通用表格任务；其归纳偏置并不天然包含时间顺序。

### FMZ 10981 的工程实践

- **把 OHLCV 窗口展平成 lag 列**：每个窗口取最近 `window` 根已完成 K 线，每根保留 Open/High/Low/Close/Volume 五字段，生成 `lag_1_close`、`lag_1_volume` 等列；`window=15` 时一行 75 字段，`window=24` 时一行 120 字段。样本按从新到旧排列，预测目标严格对齐到窗口之后的一根 K 线，并先剔除尚未收盘的当前 K 线。
- **锚定最新收盘价与窗口均量缩放**：为消除 BTC 从 30,000 涨到 100,000 的绝对价位漂移，每行以预测目标前一根收盘价作为锚点，OHLC 转为相对锚点的变化比例，成交量除以当前窗口平均成交量；不计算 RSI、MACD、均线等人工指标。
- **三分类标签**：以目标 K 线收盘价相对前一根收盘价的收益率与阈值 `threshold` 比较，划分为 `up` / `flat` / `down`；阈值决定 flat 占比，过低会把噪声标成涨跌，过高则几乎全落入 flat。
- **时间结构靠列位置人工表达**：`lag_1` 永远代表最近一根 K 线，时间关系完全由列位置定义，并非原生时序架构（如 TimesFM 直接读取连续时间序列）；本质是先人工把时序转成表格分类，再交给表格基础模型。
- **只适合低频**：JAX 初始化、权重读取与编译使首次推理明显慢于 LightGBM/XGBoost/线性模型；原文示例仅在策略启动时跑一次、之后每个自然小时更新一次，不适用于逐 tick、秒级或盘口级预测。

### 实证边界

原文明确说明：该实验**尚未做完整样本外检验**，也没有与传统技术指标、LightGBM、XGBoost 或专用时间序列模型系统对比，因此**不能证明 TabFM 能稳定预测市场或优于树模型**。它展示的只是“减少人工特征工程、把窗口内完整量价结构交给基础模型”的流程可行性；窗口长度、K 线周期、标签阈值、上下文样本数与扣除手续费滑点后的净收益，仍需独立滚动验证。把零样本表格基础模型直接当作时序预测优势，或据此跳过树模型基线，都是过度外推。

## 失效方式与反面证据

1. **走向另一极端——在真正的高频盘口与多模态数据上教条排斥神经网络**：在 L2/L3 逐笔订单簿（每秒数百事件、样本量达千万级、信噪比显著高于日线）以及新闻/财报文本情绪融合任务中，专门设计的通道独立 PatchTST、DeepLOB 或预训练语言模型能够提取树模型无法手工构造的时空微结构特征，实证确实可击败纯表格 GBDT。
2. **迷信「树模型不会过拟合」**：给 LightGBM 喂入 500 个高度共线的技术指标且不限制 `max_depth`、`num_leaves`、`min_child_samples` 与特征采样率，GBDT 照样可以在 200 棵树内把训练集背下来，样本外照样归零。
3. **只做单一静态训练而不做滚动更新**：无论 GBDT 还是 Transformer，用 2018–2021 年训练好的静态权重去跑 2024–2026 年都会因结构漂移衰减；忽略重训频率（如按月/季滚动扩展或指数衰减样本权重）会让所有模型对比失去公平性。
4. **用公开学术基准的未扣费 Rank IC 当实盘选型依据**：许多论文宣称新型 Transformer 在 Alpha360 上把 Rank IC 从 $0.045$ 提到 $0.052$，但未披露换手率暴增与极端小盘股流动性约束，按真实冲击成本回测后排名往往完全反转。

## 关联卡片

- [交易者的机器学习（不自欺版）](../01-foundations/machine-learning.md)
- [Qlib 方法论深度评析与加密市场迁移](qlib-methodology-and-crypto-migration.md)
- [ML4T 端到端机器学习管线](ml4t-end-to-end-pipeline.md)
- [6 层反过拟合统计审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
- [特征重要性：MDI、MDA 与 SFI](../01-foundations/feature-importance-mdi-mda-sfi.md)
- [滚动前推与组合清除交叉验证 CPCV](../03-backtesting-validation/walk-forward-and-cpcv.md)
- [“复杂性的美德”争议：过参数化岭回归与样本外崩塌实证](../07-postmortems-cases/case-virtue-of-complexity-debate.md)
- [横截面机器学习的资产定价：零基准样本外 R²、IPCA 与无套利 SDF](../02-strategies/equities/ml-empirical-asset-pricing-and-cross-sectional-models.md)
- [时间序列基础模型（TSFM）在量化中的实证边界：Chronos、TimesFM 源码机制与收益/波动率分化](time-series-foundation-models-chronos-timesfm-in-quant.md)
- [深度学习限价订单簿预测（DeepLOB / TLOB）与实盘落地边界](deep-lob-and-transformer-microstructure.md)
