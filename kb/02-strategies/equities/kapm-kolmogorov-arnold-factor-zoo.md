---
id: strat-kapm-kolmogorov-arnold-factor-zoo
title: "Kolmogorov–Arnold 资产定价模型（KAPM）：因子动物园的两层非线性压缩与三因子结构"
domain: 02-strategies
subdomain: equities
kind: concept
markets: [equities]
tags: [equities, asset-pricing, factor-zoo, kolmogorov-arnold, kan, machine-learning, cross-section, dimensionality]
evidence: empirical
sources:
  - "Liu, P., Wang, M., Xu, Y. & Zhang, H. (2026). *The Hidden Structure of the Factor Zoo: When Asset Pricing Meets Kolmogorov–Arnold.* Working Paper, arXiv:2611.41373 (2026-11-30); SMU working paper Nov 16, 2026 PDF（2026-12-22 读原文核验）"
  - "Jensen, T. I., Kelly, B. & Pedersen, L. H. (2023). *Is There a Replication Crisis in Finance?* Journal of Finance, 78(5), 2465–2518."
  - "Gu, S., Kelly, B. & Xiu, D. (2020). *Empirical Asset Pricing via Machine Learning.* Review of Financial Studies, 33(5), 2223–2273."
  - "Barillas, F. & Shanken, J. (2018). *Comparing Asset Pricing Models.* Journal of Finance, 73(2), 715–754.（经论文转引）"
  - "Kolmogorov, A. N. (1957); Arnold, V. I. (1957) — Kolmogorov–Arnold representation theorem（经论文转引）"
updated: 2026-12-22
summary: "用两层 Kolmogorov–Arnold 模型压缩因子动物园：内层把 152 个异象特征聚合为合成因子，外层映射预期收益；1987–2023 样本外 VW 年化 20.2%、FF6 alpha 1.74%/月，贝叶斯筛选后三因子即够，未计交易成本。"
---

# Kolmogorov–Arnold 资产定价模型（KAPM）：因子动物园的两层非线性压缩与三因子结构

> **核心判断**：因子动物园里真正独立的定价风险维度可能远少于异象数量。KAPM 用 Kolmogorov–Arnold 表示定理把“特征 → 预期收益”拆成两层——内层把大量公司特征非线性聚合成少数合成因子，外层再把合成因子映射为预期收益；用 KAN 估计后，8 个合成因子样本外 VW 年化 20.19%（Sharpe 1.38）、FF6 alpha 1.74%/月，贝叶斯筛选出的 3 因子版本表现更好且能消除传统因子解释不了的截距，但论文未计交易成本、仍属工作论文。

## 1. 模型结构：两层 Kolmogorov–Arnold 表示

Kolmogorov–Arnold 表示定理指出，任意连续多元函数都可写成两层一元函数的复合：

$$f(x_1,\dots,x_n) = \sum_{q=1}^{2n+1} \Phi_q\!\left(\sum_{p=1}^{n} \phi_{q,p}(x_p)\right)$$

KAPM 把条件预期收益 $\mathcal{F}(\mathbf{Z}_{i,t}, \boldsymbol{\lambda}_t, R_{f,t})$ 套进这个结构：

- **内层**：对每只股票 $i$ 的每个特征 $Z_{i,p,t}$ 施加一元非线性变换 $\phi_{q,p}(\cdot)$ 后加总，得到合成因子 $s_{i,q,t} = \sum_p \phi_{q,p}(Z_{i,p,t}) + \delta_{q,t}$；共同成分 $\delta_{q,t}$ 吸收因子风险溢价与无风险利率；
- **外层**：再用一组一元函数 $\Phi_q(\cdot)$ 把合成因子映射为条件预期收益：$E_t[r_{i,t+1}] = \sum_q \Phi_q(s_{i,q,t})$；
- **估计**：用 Kolmogorov–Arnold Network（KAN）实现，每层一元函数用 B 样条基展开、最小化平方预测误差并加 L1 惩罚；合成因子数 $Q$、样条阶数与网络深度在 1957–1986 初始训练样本上选择，样条网格与正则强度在每个估计样本内按 80/20 验证集选择。

两层都线性时，KAPM 退化为传统线性因子模型；内层非线性对应“非线性特征聚合模型”，外层非线性对应“非线性定价核 / SDF 模型”。

## 2. 数据与样本外设计

| 项目 | 设定 |
| :--- | :--- |
| 样本 | CRSP–Compustat 美国普通股，1957–2023 |
| 特征 | JKP（Jensen–Kelly–Pedersen 2023）153 个异象特征，剔除缺失过多的 R&D capital-to-book assets 后为 152 个；每月横截面 rank-normalize 到 $[-1,1]$，缺失用中位数填充 |
| 宏观交互 | 与 4 个宏观状态变量（期限利差、市场波动率、国库券利率、违约利差）交互，共 152 × 5 = 760 个输入 |
| 股票池 | 剔除 JKP 中的 micro 与 nano 股票（NYSE 20 分位以下），缓解小盘偏差 |
| 样本外 | 初始训练 1957–1986，1987–2023 逐年扩展窗口重估，年内参数固定、月度更新特征与宏观变量 |
| 选定架构 | KAPM8：8 个合成因子、1 层隐藏层、三次样条 |

## 3. 样本外结果

| 指标（1987–2023 样本外，月度十分位多空） | KAPM8 | 152 异象多空组合等权平均 |
| :--- | :--- | :--- |
| VW 年化收益 / Sharpe | 20.19% / 1.38 | 2.39% / 0.56 |
| EW 年化收益 / Sharpe | 22.13% / 1.68 | 3.03% / 0.83 |
| VW / EW 月度 FF6 alpha | 1.74% / 1.78% | — |

- **横截面定价**：把平均实现超额收益对 KAPM8 隐含预期收益回归，斜率 1.136（t=4.47）；加入 FF6 因子暴露后斜率仍接近 1；FF6 单独的截面调整 $R^2$ 仅 0.5%，加入 KAPM8 后升到 8.3%。但 FF6 调整后截距仍显著为负（−0.273%/月，t=−2.32），KAPM8 与 FF6 都未能完全解释横截面。
- **三因子更优**：EW 多空 Sharpe 在加入前三个合成因子后达到峰值（KAPM3 1.78 vs KAPM8 1.68）；Barillas–Shanken 贝叶斯模型选择支持三因子 KAPM3：FF6 alpha 1.75%（VW）/1.82%（EW），Sharpe 1.43/1.78；KAPM3 因子联合进入后截距变小且不显著（FF6 调整截距 0.141%，t=0.22；用 KAPM3 聚合预测则 0.048%，t=0.19），并且加入 KAPM3 后 q-factor、流动性、QMJ、BAB、错误定价、PCA、RP-PCA、K-PCA、IPCA 等基准的截距都不再显著。

## 4. 非线性来自哪里：内层加性变换已足够

论文用逐层消融比较嵌套在 KAPM 内的模型类别（L/L 为线性基准，NL/L 为内层非线性、外层线性，NL/NL 为全非线性）：

- 以 PCA 为线性基准（VW Sharpe 0.52、EW 0.69），NL/L 把 VW Sharpe 提到 1.19（KAPM8）/1.26（KAPM3），EW 提到 1.47/1.54；
- NL/L 捕获了全非线性相对 PCA 改进的约 78%（VW）/79%（EW），KAPM3 为 81%/78%；NL/L 的 FF6 月 alpha 为 1.36%/1.52%（KAPM8）与 1.45%/1.58%（KAPM3），已接近全非线性；
- 也就是说，**单个特征的非线性变换（不含特征间交互）** 就足以拿到大部分样本外组合表现与横截面定价力；
- 三个合成因子分别偏重动量+短期反转、动量+低风险、低风险+短期反转，但没有单一主题主导；作者据此认为低维结构来自“分散在大量异象中的信息被非线性聚合”，而非只有少数异象重要。

## 5. 数值算例（Check 0）

```python
# 两层结构的玩具实现：内层对 3 个特征各做一次非线性变换并加总，外层线性映射
import numpy as np
Z = np.array([[0.5, -0.2, 0.8], [0.1, 0.3, -0.4]])
phi = lambda x: x**2 - 0.5 * x          # 每个特征的一元变换
s = phi(Z).sum(axis=1)                  # 内层合成因子
w = 0.7
pred = w * s                            # 外层映射
print(np.round(s, 3), np.round(pred, 3))
# 月度 alpha 与年化收益的量级核对
print(round(1.74 * 12, 2), round(20.19, 2))   # 20.88 vs 20.19
# Sharpe 与收益/波动的关系：给定年化 20.19% 与 1.38，隐含年化波动
print(round(20.19 / 1.38, 1))                  # 14.6%
```

KAPM8 的月度 FF6 alpha 1.74% 简单年化约 20.88%，与 VW 年化收益 20.19% 量级一致（alpha 与原始收益口径不同，不可直接换算）；Sharpe 1.38 对应约 14.6% 的年化波动。

## 6. 失效边界与风险

1. **工作论文，未经同行评审**：arXiv:2611.41373 / SMU 2026-11 工作论文；样本外 1987–2023 为美国股票、已剔除 micro/nano 股票，结论不能直接外推到小盘或非美市场。
2. **未计交易成本，换手偏高**：所有收益与 alpha 都是毛收益，未扣交易成本；arXiv PDF Table 5 报告月度换手 KAPM8 69.93%（VW）/60.65%（EW）、KAPM3 65.32%/57.49%，约为异象基准（约 26%）的 2.2–2.7 倍，最大回撤 −30.35%（VW）/−27.07%（EW）；扣费后的净表现与冲击、借券成本仍需另行评估。
3. **超参数与特征选择风险**：152 个异象来自 JKP 库，虽然采用扩展窗口样本外评估并在 1957–1986 初始样本上选架构，仍存在“异象库本身经过发表筛选”的偏差。
4. **KAPM8 截距仍显著**：FF6 调整后 −0.273%/月（t=−2.32），说明模型并未完全解释横截面；KAPM3 的截距不显著但基于全样本贝叶斯分析，需警惕样本内选择。
5. **可解释性的边界**：KAN 的两层样条仍可能过拟合局部非线性；论文显示内层加性非线性已足够，但这不等于外层的交互项没有价值，只是在本样本上增量有限。

## 关联卡片

- [横截面机器学习的资产定价：零基准样本外 R²、IPCA 与无套利 SDF](ml-empirical-asset-pricing-and-cross-sectional-models.md)
- [公式化 Alpha 工厂机构架构与开源因子基准全景](../../06-research-systems/alpha-factory-institutions-and-open-source-benchmarks.md)
- [因子动物园的复制危机与因子动量](factor-momentum-and-timing-rulers.md)
- [6 层反过拟合与跨标的零重调审计框架](../../03-backtesting-validation/overfitting-six-layer-audit.md)
- [横截面因子检验：分层组合排序、Fama-MacBeth 与 Shanken 修正](../../01-foundations/cross-sectional-factor-testing-quantile-sort-and-fama-macbeth.md)
