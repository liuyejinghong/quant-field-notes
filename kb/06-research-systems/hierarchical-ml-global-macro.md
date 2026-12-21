---
id: sys-hierarchical-ml-global-macro
title: "分层机器学习全球宏观：国家/国家组/全球三层收缩"
domain: 06-research-systems
subdomain: modeling
kind: architecture
markets: [equities, futures, fx, multi-asset]
tags: [hierarchical-modeling, global-macro, ridge, lightgbm, panel, shrinkage, clustering, jpmaqs]
evidence: empirical
sources:
  - "Sueppel & Swandel (2026-12-12), Hierarchical machine learning for global macro trading strategies, Macrosynergy Research, https://macrosynergy.com/research/hierarchical-machine-learning-for-global-macro-trading-strategies/（primary 研究文章，非同行评审）"
updated: 2026-12-21
summary: "在 18 个货币区、12 个宏观因子面板上把国家系数向国家组与全球锚收缩，三种线性模型长期 Sharpe 0.7–0.8（分层 Ridge 在上端）、较单国/面板平均高约 0.6%/年；但依赖 JPMaQS 订阅，naive PnL 未扣成本，且 PIT/标准化默认值需逐项审计。"
---

# 分层机器学习全球宏观：国家/国家组/全球三层收缩

> **核心判断**：跨国宏观面板的每个国家只有二十余年、两三个完整周期，单国模型方差极大，全球池化又抹掉国别差异。Sueppel 与 Swandel (2026-12-12) 的做法是把国家系数先向“国家组”收缩、再向“全球”收缩：在 18 个本币股指期货、12 个宏观概念因子的月度面板上，三种线性模型的长期 naive Sharpe 整体为 0.7–0.8（分层 Ridge 位于区间上端），分层 Ridge 较单国与面板模型平均高约 0.6%/年。但这是一篇商业数据平台上的研究文章，**naive PnL 未扣交易成本与风控，且 PIT 标准化与滚动验证的默认设置需要逐项审计**。

| 维度 | 设定 |
|---|---|
| 资产池 | 18 个本币股指期货：8 个 DM（AUD/CAD/CHF/EUR/GBP/JPY/SEK/USD）与 10 个 EM（BRL/KRW/MXN/MYR/PLN/SGD/THB/TWD/TRY/ZAR） |
| 因子 | 12 个宏观概念因子得分（conceptual macro factor scores） |
| 频率与样本 | 月频；数据自 2000 年起，PnL 2004–2026-11；每 3 个月重估 |
| 结构 | 国家 / 国家组 / 全球三层；国家组按相对收益归一化相关距离做 average-linkage 聚类，取 3/5/7 组 |
| 管线 | Panel Ridge、Country Ridge、Hierarchical Ridge、Hierarchical RF、Hierarchical LightGBM |

## 1. 面板设定与预处理

- **聚类分组**：用相对收益（相对收益定义为各货币区收益减去当期截面均值）的归一化相关距离（Mantegna 1999 相关距离）做 average-linkage 聚类，比较 3、5、7 个国家组设定；每次重估都用训练样本重建分组；国家组的含义是让经济结构或市场联动更近的国家共享收缩目标。
- **因子缺失填补**：把货币区固定分成 3 个同伴组（DM、EM Asia、其他 EM），用同组同日可得因子的均值填补；若同日无同伴值则填 0。缺失收益不填补。
- **滚动交叉验证**：使用 `RollingKFoldPanelSplit`，把时间切成 $k$ 个连续时间块，每块依次作为测试集、其余时间块作为训练集，以符号策略的平均 Sharpe 作为选择准则。**原文与已查范围均未披露 $k$ 值**，且原文称 CV 训练块包含测试块之后的时段（模型选择层需留意逆时序特征）；作者另附带 Jupyter notebook，正文未见 $k$ 值，本卡不虚构 notebook 中未核内容，复现时不能假设某个固定折数。
- **模型管线**：用 `SignalOptimizer` 与 `ModelAveragingRegressor` 组织信号方向与模型平均；五条对照管线覆盖线性面板、单国线性、分层线性与两种分层树模型。

## 2. 三层结构与收缩目标函数

### 2.1 语义还原的目标函数

> **公式口径说明**：原文公式以图片展示，以下表达式是根据正文语义还原，**不是对图片的逐字符 OCR 复核**；具体权重符号与归一化以原文为准。

设国家 $c$ 属于国家组 $g(c)$，国家系数为 $\beta_c$，组系数为 $\gamma_g$，全球系数为 $\delta$，目标变量 $y_{c,t+1}$ 为下一期收益（next-period return）。目标函数可语义还原为：

$$\mathcal{L} = \text{SSR} + \lambda_c\,\text{SSD}_c + \lambda_g\,\text{SSD}_g + \lambda\,\text{SSD}$$

系数另受非负约束。其中：

- $\text{SSR}$ 是国家层回归残差平方和；
- $\text{SSD}_c$ 度量国家系数与所属国家组系数的差异（国家向组均值收缩）；
- $\text{SSD}_g$ 度量国家组系数与全球系数的差异（组向全球锚收缩）；
- $\text{SSD}$ 是全球非截距系数向零收缩的正则项（不含截距）；
- 系数施加非负约束，使宏观因子的方向解释保持一致。

### 2.2 极端情形的数学含义

把目标写成参数化形式便于检查极限：

$$\mathcal{L}=\sum_{c,t}\left(y_{c,t+1}-x_{c,t}\beta_c\right)^2+\lambda_c\sum_c\sum_i\left(\beta_{c,i}-\gamma_{g(c),i}\right)^2+\lambda_g\sum_g\sum_i\left(\gamma_{g,i}-\delta_i\right)^2+\lambda\sum_i\delta_i^2$$

- **$\lambda_c,\lambda_g,\lambda\to 0$**：所有惩罚消失，$\beta_c$ 退化为每个国家各自的 OLS（带非负约束时为单国 NNLS）；
- **$\lambda_c\to\infty$**：同组内国家系数被强制相等 $\beta_c=\gamma_{g(c)}$；仅在 $\lambda_g=0$ 时 $\gamma_g$ 退化为组池化 OLS，否则仍向 $\delta$ 收缩；
- **$\lambda_c,\lambda_g\to\infty$ 且 $\lambda=0$**：所有国家共享同一全球系数 $\delta$，即收缩到全球池化锚；
- **$\lambda_c,\lambda_g,\lambda\to\infty$**：所有系数进一步收缩到全球先验锚（若锚为零则趋于 0）。

作者实际网格搜索中**固定全局惩罚 $\lambda$**，只调整 $\lambda_c$、$\lambda_g$ 与组数。这意味着分层模型不是“把国家、组、全球三个模型简单平均”，而是在同一个损失函数里让数据决定每一层偏离惩罚目标的代价。

## 3. 实证结果：分层 Ridge 的收益与稳健性

### 3.1 线性模型对照

- **Hierarchical Ridge**：前向相关最高、系统性概率接近 100%；三种线性模型的长期 naive Sharpe 整体为 0.7–0.8、Sortino 为 1.0–1.1，分层 Ridge 位于区间上端；
- **相对改善**：较单国与面板模型平均高约 0.6%/年；
- **外部相关性**：线性模型与 S&P 500 的相关性约 18%–30%（分层 Ridge 约 18%）；
- **Sharpe 概率**：Sharpe $>0.5$ 的概率从国家模型的 86% 提升到分层模型的 91%；
- **国别系数**：单国特异性在面板检验中普遍吃力，但美国时间序列显著。

### 3.2 非线性模型对照

| 模型 | 长期 Sharpe | Sortino | 其他 |
|---|---|---|---|
| Hierarchical Ridge | 0.7–0.8（上端） | 1.0–1.1（上端） | 前向相关最高、系统性概率近 100% |
| Hierarchical RF | 0.7 | 1.0 | 与分层 Ridge 接近或略优 |
| Hierarchical LightGBM | 0.8 | 1.2 | 前向相关最强、系统性概率 100%；66% 正信号、55% 简单准确率 |

注：Sharpe 0.7–0.8 / Sortino 1.0–1.1 为三种线性模型的整体区间，分层 Ridge 位于上端。

- 所有模型准确率与平衡准确率均高于 50%，分层模型在平衡准确率上优于池化与国家模型；
- 分层树模型整体匹配或超过分层 Ridge；
- 与 S&P 500 的 PnL 相关性：RF 约 $7\%$、LightGBM 约 $13\%$、Hierarchical Ridge 约 $18\%$（非线性模型与美股 Beta 更低）；原文并指出各模型在主要拐点上大致一致，不能据此推出模型间分散化价值。

## 4. 前视与工程审计清单

这篇文章最容易误导复现者的地方，是**数据与验证默认值**，而不是模型结构本身：

1. **标准化前视未声明**：原文未提是否调用 `make_zn_scores`；但**复现者若用开源包重建分数会踩默认 `iis=True`（首 261 窗 `bfill`）坑**——已在 `macrosynergy/panel/make_zn_scores.py` 源码核实，该默认会用初始窗口的样本内估计回填预热期；该风险与 [宏观时点状态变量](pit-macro-quantamental-state-variables-jpmaqs.md) 记录的默认坑完全一致，复现时必须逐项核查。
2. **滚动 K 折可能泄漏**：`RollingKFoldPanelSplit` 若只按连续时间块切分而不做 purge/embargo，在重叠标签或慢变宏观因子下，训练块尾部的信息仍可能渗入测试块；且 $k$ 值未披露，无法判断块长是否足以隔离宏观周期。
3. **缺失填补依赖无前视截面可得性**：用 3 个固定同伴组的同日均值填补，前提是同日所有同伴国家的因子都已发布；若某国数据发布滞后，同日均值可能包含未来才可得的信息。
4. **商业数据依赖**：因子面板来自 JPMaQS 商业订阅，开源库只提供方法外壳；没有订阅数据无法独立复现。
5. **naive PnL 的边界**：月频、1 日滞后、3σ 缩尾的 PnL **未扣交易成本、未加风控**，且 PnL 缩放至 10% 年化波动（故 0.6%/年 ≈ 0.06 Sharpe）；0.7–0.8 的 Sharpe 是三种线性模型的研究口径区间，不是可交付净业绩。

## 5. 失效边界与局限

- **样本周期短**：数据自 2000 年起、PnL 2004–2026-11，只覆盖约两三个完整宏观周期；18 个国家 × 12 个因子看似观测很多，独立体制样本仍然很少。
- **非同行评审**：这是 Macrosynergy 研究文章，不是期刊论文；结果未经独立复现。
- **分组与折数自由度**：3/5/7 组、未披露的 $k$ 折、每 3 个月重估等选择都构成规格自由度；没有样本外冻结协议时，不能把最佳分组当作先验。
- **未扣成本与容量**：18 个本币股指期货包含多个 EM 市场，实际交易成本、流动性、保证金与换月摩擦都未进入 PnL。
- **与美股相关性而非模型间相关性**：$7\%$–$18\%$ 是各模型 PnL 与 S&P 500 的相关性（RF 7%、LightGBM 13%、Ridge 18%），说明非线性模型对美股 Beta 更低；原文指出各模型在主要拐点上大致一致，不能把该数字解读为模型间分散化。

## 关联卡片

- [宏观时点状态变量：双时态 Vintage 矩阵、顺序标准化与 JPMaQS 工程边界](pit-macro-quantamental-state-variables-jpmaqs.md)
- [系统宏观与宏观动量（Systematic Global Macro / Macro Momentum）](../02-strategies/multi-asset/systematic-global-macro-and-macro-momentum.md)
- [ML4T 机器学习交易全链路架构：从数据宇宙、特征工程、因果推断到实盘治理](ml4t-end-to-end-pipeline.md)
