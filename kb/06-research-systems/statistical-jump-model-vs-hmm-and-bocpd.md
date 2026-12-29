---
id: sys-statistical-jump-model-vs-hmm-and-bocpd
title: "统计跳跃模型（Statistical Jump Model）vs HMM 与 BOCPD 在线体制识别实证"
domain: 06-research-systems
subdomain: regime-detection
kind: architecture
markets: [equities, multi-asset, futures, crypto-perp]
tags: [jump-model, sparse-jump-model, hmm, bocpd, regime-switching, lambda-penalty, turnover, downside-risk]
evidence: empirical
sources:
  - "Bemporad, A., Breschi, V., Piga, D. & Boyd, S. (2018), Fitting jump models, Automatica 96:11–21, DOI: 10.1016/j.automatica.2018.06.022 / arXiv:1711.09220v2"
  - "Nystrup, P., Lindström, E. & Madsen, H. (2020), Learning hidden Markov models with persistent states by penalizing jumps, ESWA 150:113307, DOI: 10.1016/j.eswa.2020.113307"
  - "Nystrup, P., Kolm, P. N. & Lindström, E. (2021), Feature selection in jump models, ESWA 184:115558, DOI: 10.1016/j.eswa.2021.115558"
  - "Hallac, D., Nystrup, P. & Boyd, S. (2019), Greedy Gaussian segmentation of multivariate time series, ADAC 13(3):727–751, DOI: 10.1007/s11634-018-0335-0"
  - "Shu, Y., Yu, C. & Mulvey, J. M. (2024), Downside risk reduction using regime-switching signals: a statistical jump model approach, Journal of Asset Management 25(5):493–507, DOI: 10.1057/s41260-024-00376-x / arXiv:2402.05272v3 (full text)"
  - "Shu, Y., Yu, C. & Mulvey, J. M. (2025), Dynamic asset allocation with asset-specific regime forecasts, Annals of Operations Research 346(1):285–318, DOI: 10.1007/s10479-024-06266-0 / arXiv:2406.09578v2 (full text)"
  - "Adams, R. P. & MacKay, D. J. C. (2007), Bayesian Online Changepoint Detection, arXiv:0710.3742 (full text)"
updated: 2026-12-29
summary: "厘清 Jump Model 核心文献署名，汇总 Shu–Yu–Mulvey 2024 JAM（扣 10bp 降换手赢 HMM）与 2025 AOR（纯 JM 跑输 4 资产），对比 BOCPD 并标明 Hedge 权重锁死空白。"
---

# 统计跳跃模型（Statistical Jump Model）vs HMM 与 BOCPD 在线体制识别实证

> **核心判断**：传统高斯 HMM 在金融厚尾噪声下容易频繁误切换，拖垮扣费净值；**统计跳跃模型（Statistical Jump Model, JM）** 通过显式惩罚状态跳变 $\lambda \cdot \mathbf{1}\{s_t \ne s_{t-1}\}$（$\lambda=0$ 退化为 k-means）显著压缩年均切换与换手。但实盘样本外亦证明**纯 JM 并非万灵药**：在部分债券、小盘与黄金上，纯 JM 夏普反而不如买入持有。

---

## 1. 核心文献血缘厘清（严禁张冠李戴）

| 文献 | 刊名 / DOI | 真正内容（不要混淆） |
| :--- | :--- | :--- |
| **Bemporad, Breschi, Piga & Boyd (2018)** | *Automatica* 96:11–21（`10.1016/j.automatica.2018.06.022`） | 控制/系统辨识通用跳跃模型框架（交替优化连续损失与离散模态） |
| **Nystrup, Lindström & Madsen (2020)** | *ESWA* 150:113307（`10.1016/j.eswa.2020.113307`） | 金融统计跳跃模型（通过惩罚跳变学习持久状态） |
| **Nystrup, Kolm & Lindström (2021)** | *ESWA* 184:115558（`10.1016/j.eswa.2021.115558`） | **稀疏跳跃模型（Sparse JM）**：坐标下降 + $L_1$ 特征选择（不是 Shu） |
| **Hallac, Nystrup & Boyd (2019)** | *ADAC* 13(3):727–751（`10.1007/s11634-018-0335-0`） | 贪心高斯分段（GGS），非 2020 *ESWA* |
| **Adams & MacKay (2007)** | `arXiv:0710.3742`（预印本） | **BOCPD**：在线 run-length 贝叶斯后验（测井/道琼斯 1972–75 方差/煤矿泊松） |

*(相邻延伸：`Cortese, Kolm & Lindström 2023 Digital Finance 5:483–518` 研究加密收益稀疏跳跃模型；`Aydınhan, Kolm, Mulvey & Shu 2024 AOR` 扩展至连续概率向量跳跃模型。)*

---

## 2. 下行风险管理实证（Shu, Yu & Mulvey, 2024, *JAM* 25(5):493–507 全文）

设定：SPX、DAX、NKY 日数据（1970 起，样本外 **`1990–2023`**），训练 12 年 / 验证 8 年，单边成本 **`10 bp`**，**交易延迟 1 天**（所选 $\lambda$ 亦延迟 1 天生效），$K=2$。

- **切换频率压缩（表 3，1982–2023 固定参数）**：HMM 年均切换 `8.5`（$k=0$）→ `2.0`（$k=20$）；**JM 随 $\lambda = 0 / 5 / 15 / 35 / 70 / 150$ 从 `9.7` 骤降至 `2.7 / 1.7 / 0.8 / 0.5 / 0.4` 次/年**。
- **样本外 `1990–2023` 核心对照（表 4，含无风险利率 CAGR）**：

| 指标 | SPX B&H | SPX HMM | **SPX JM** | DAX B&H | DAX HMM | **DAX JM** | NKY B&H | NKY HMM | **NKY JM** |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **CAGR** | `10.2%` | `8.5%` | **`11.2%`** | `6.8%` | `6.4%` | **`8.6%`** | `0.8%` | `2.5%` | **`4.7%`** |
| **夏普** | `0.48` | `0.54` | **`0.68`** | `0.30` | `0.35` | **`0.44`** | `0.12` | `0.19` | **`0.31`** |
| **最大回撤** | `-55.2%` | `-28.9%` | **`-26.6%`** | `-72.7%` | `-40.5%` | **`-39.4%`** | `-79.1%` | `-48.6%` | **`-45.3%`** |
| **换手率** | `0%` | `141%` | **`44%`** | `0%` | `246%` | **`170%`** | `0%` | `290%` | **`72%`** |

JM 相对 HMM 显著降换手并提高风险调整收益，但仍须注意其换手高于买入持有 `0%`。

---

## 3. 多资产配置与纯 JM 失效边界（Shu, Yu & Mulvey, 2025, *AOR* 346(1):285–318 全文）

12 个风险资产（1991–2023，样本外 **`2007–2023`**，单边 **`5 bp`**，每 6 个月按前 5 年验证窗重选对数网格 $\lambda \in [0, 100]$）。**JM-XGB** 是在 JM 标签上叠加宏观特征 + XGBoost 预测（非纯跳跃模型）。

- **纯 JM 跑输买入持有的资产（表 4，单资产 `0/1` 夏普）**：`SmallCap`（`0.28` vs B&H `0.36`）、`AggBond`（`0.43` vs `0.46`）、`Treasury`（`0.21` vs `0.26`）与 **`Gold`（`0.12` vs `0.43`）**；而 `HighYield`（`1.49` vs `0.67`）与 `EM`（`0.65` vs `0.20`）显著占优。
- **组合层（表 6，换手为倍数而非百分号）**：`MinVar JM-XGB` 超额年化 `3.9%` / 夏普 **`1.12`** / 最大回撤 **`-7.1%`** / 换手 **`2.06`**（对比纯 `MinVar` 夏普 `0.70` / 回撤 `-19.3%` / 换手 `0.49`）；**消融去掉交易成本项后，`MinVar JM-XGB` 换手从 `2.06` 飙至 `11.80`，夏普反降至 `1.02`**——说明体制叠加**并不天然降换手**，必须把成本惩罚写进目标。

---

## 4. 失效方式与公开空白

1. **验证期 $\lambda$ 选择偏差与延迟滞后**：$\lambda$ 过大虽压缩误切换，但在突发性 V 型崩盘或暴涨反转中必然滞后错过首段行情。
2. **Hedge / Discounted Thompson Sampling “权重锁死”空白声明**：目前公开文献中**尚无针对金融低信噪比下 `Hedge` 与 `Discounted Thompson Sampling` 联合“权重锁死”的同行评审实证**（`Adams & MacKay 2007` BOCPD 亦未研究在线专家权重；`DOI:10.1007/s10462-025-11312-9` 与 `arXiv:2609.29887` 研究场景亦不同），不可把三者拼装宣称为同一实证结论。

---

## 关联卡片

- [技术指标工程化装配法：连续标准化、去共线性、平滑状态门控与跨市场体制开关](../09-indicators-factors/indicator-signal-engineering-and-regime-blending.md)
- [在线学习、概念漂移与专家聚合（RLS / FTRL / Hedge / ADWIN）](../01-foundations/online-learning-concept-drift-and-expert-aggregation.md)
- [调仓缓冲区 No-Trade Band 与交易成本“限速规则”](../05-risk-portfolio/buffering-and-turnover-speed-limit.md)
