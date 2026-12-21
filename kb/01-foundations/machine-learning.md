---
id: found-machine-learning
title: "交易者的机器学习（不自欺版）"
domain: 01-foundations
subdomain: machine-learning
kind: concept
markets: [multi-asset]
tags: [foundations, math, machine-learning, validation, regularization, purged-cv, overfitting]
evidence: peer-reviewed
sources:
  - "López de Prado, M. (2018). Advances in Financial Machine Learning. Wiley."
  - "Jansen, S. (2020). Machine Learning for Algorithmic Trading (2nd ed.). Packt."
  - "Gu, S., Kelly, B., & Xiu, D. (2020). Empirical Asset Pricing via Machine Learning. Review of Financial Studies."
updated: 2026-12-10
summary: "金融机器学习的核心瓶颈不是模型表达能力，而是极低信噪比、非平稳性与标签重叠泄露；胜负取决于正则化、Purged/Embargoed 验证与扣费后净夏普，而非训练准确率。"
---

# 交易者的机器学习（不自欺版）

> **核心判断**：在图像或自然语言中，高容量模型靠海量稳态样本取胜；而在金融市场，真实可预测 $R^2$ 常低于 $1\%$、数据高度自相关且体制持续漂移，**防泄露验证、强正则化与成本感知目标函数**比更换时髦架构重要一个数量级。

## 金融 ML 的第一性原理约束

### 1. 信噪比（SNR）与偏差–方差权衡

预测误差可分解为不可约噪声、偏差平方与方差之和：

$$\mathbb{E}\!\left[(y - \hat{f}(x))^2\right] = \sigma_\varepsilon^2 + \underbrace{\big(\mathbb{E}[\hat{f}(x)] - f(x)\big)^2}_{\text{Bias}^2} + \underbrace{\text{Var}(\hat{f}(x))}_{\text{Variance}}$$

在日频或小时频收益预测中，$\sigma_\varepsilon^2$ 占比常达 $98\%\text{--}99.8\%$，可解释方差（样本外 $R^2_{\text{OOS}}$）能稳定在 $0.3\%\text{--}1.5\%$（横截面 Rank IC 在 $0.03\text{--}0.06$）已属机构级优势。当信号如此微弱时，降低方差的边际收益远高于降低偏差，因此金融建模天然偏好**强约束、浅层、带惩罚项的模型**。

### 2. 正则化与降维（Ridge / Lasso / ElasticNet / PCA）

带 ElasticNet 惩罚的线性回归目标函数为：

$$\min_{\boldsymbol{\beta}} \frac{1}{2n}\|\mathbf{y} - \mathbf{X}\boldsymbol{\beta}\|_2^2 + \lambda\left(\alpha\|\boldsymbol{\beta}\|_1 + \frac{1-\alpha}{2}\|\boldsymbol{\beta}\|_2^2\right)$$

- **Ridge ($\alpha=0$)**: 对高度共线的量价/基本面因子做平稳收缩，防止协方差矩阵病态求逆；
- **Lasso ($\alpha=1$)**: 产生稀疏解做自动特征筛选，但在强相关因子群中会随机只挑一个导致系数不稳定；
- **PCA / 因子压缩**：当协方差阵特征值满足 Marchenko-Pastur 随机矩阵噪声边界 $\lambda_+ = \sigma^2(1 + \sqrt{p/n})^2$ 时，低于 $\lambda_+$ 的主成分本质是采样噪声，应截断而非送入下游模型。

### 3. 金融验证铁律：为什么标准 K-Fold 必然作弊

若每个样本 $i$ 的标签覆盖时间区间 $[t_{i,0}, t_{i,1}]$（如未来 24 小时或三重屏障平仓点），随机打乱的 K-Fold 会让训练集包含与测试集在时间上重叠的样本，模型只需记住当日宏观波动即可拿到虚假高分。必须执行 **Purged & Embargoed CV** 或严格时间前推（Walk-Forward）：

| 环节 | 常见错误做法（会导致回测失真） | 机构级正确做法 |
|---|---|---|
| **数据集切分** | 随机 K-Fold 或按资产切分但共享同一时间段 | 滚动前推（Walk-Forward）或 CPCV + **Purge（清除重叠）** + **Embargo（禁运缓冲，如 1%–5% 样本）** |
| **特征标准化** | 全样本算均值/方差做 Z-Score 或全样本 PCA | 严格在每个训练折内 `fit`，测试折仅 `transform` |
| **样本权重** | 所有重叠标签等权训练（高估有效样本） | 按标签时间唯一度（Average Uniqueness）与收益幅度加权 |
| **评估指标** | 只看分类准确率、AUC 或未扣费 Rank IC | 报告**扣手续费/滑点/冲击成本后**的净夏普、换手率、最大回撤与特征稳定性 |
| **基线对照** | 直接上深度网络并宣称「夏普 2.0」 | 必须跑赢零 ML 简单基线（动量/等权/Ridge）且成本翻倍后仍为正 |

## 防泄露 Purged 切分最小实现

```python
import numpy as np

def purged_train_indices(t0, t1, test_start, test_end, embargo_bars=24):
    """清除与测试标签区间 [test_start, test_end] 重叠的训练样本，并在测试后施加禁运期。"""
    embargo_end = test_end + embargo_bars
    keep = (t1 < test_start) | (t0 > embargo_end)
    return np.where(keep)[0]
```

## 机构级 ML 迭代闭环

1. **冻结零 ML 基线**：先跑通经济逻辑清晰的规则模型（如时间序列动量或横截面 Ridge），记录其扣费净夏普与换手率；
2. **先做标签与样本权重，再做特征**：优先采用 [三重屏障与元标签](triple-barrier-and-meta-labeling.md) 控制盈亏比与持仓期，并用唯一度权重避免重叠样本主导梯度；
3. **复杂度阶梯递增**：Ridge/ElasticNet → 浅层 GBDT（`max_depth=3..5`, 强 `min_child_samples` 与 L2 正则）→ 仅在有明确高维时序结构时测试轻量 GRU/TCN；
4. **单次锁定测试集**：验证集用于选特征和超参；最终留出至少 20%–30% 最新历史作为只看一次的终检窗口（Holdout）。

## 失效方式与反面证据

1. **特征泄露与未来统计量渗透**：用全样本分位数做离群值截断、全样本行业中性化或使用事后修订的财报/标签数据，测试集 IC 虚高 $3\text{--}10$ 倍，实盘第一周即失效。
2. **用测试集反复迭代（「伪样本外」）**：嘴上说保留了 2024–2025 年作样本外，但每次模型不好就回去调特征、换损失函数再重跑 30 遍，样本外早已退化为隐式训练集（过拟合概率 PBO 飙升）。
3. **高 IC 低净值陷阱**：树模型极易捕捉极短周期的微结构均值回归，拿到 $0.08$ 的高 Rank IC，但日换手率高达 $150\%$，扣除双边 $10\text{--}20\text{ bps}$ 滑点与手续费后净收益深度为负。
4. **过深树与高维特征共线导致体制崩塌**：放入 200 个未经筛选的技术指标并用 `max_depth=10` 拟合，模型把某次单边牛市的巧合当成普适规律；市场风格切换时不仅失去 Alpha，还会产生强负相关反向信号。

## 关联卡片

- [为什么 Transformer 在低信噪比金融预测中常不敌树模型](../06-research-systems/transformer-vs-tabular-in-quant.md)
- [三重屏障标签与元标签](triple-barrier-and-meta-labeling.md)
- [样本权重与标签唯一度](sample-weights-and-uniqueness.md)
- [特征重要性：MDI、MDA 与 SFI](feature-importance-mdi-mda-sfi.md)
- [滚动前推与组合清除交叉验证 CPCV](../03-backtesting-validation/walk-forward-and-cpcv.md)
- [ML4T 端到端机器学习管线](../06-research-systems/ml4t-end-to-end-pipeline.md)
- [横截面机器学习的资产定价：零基准样本外 R²、IPCA 与无套利 SDF](../02-strategies/equities/ml-empirical-asset-pricing-and-cross-sectional-models.md)
- [因果因子投资与去偏机器学习：DAG、DML 与不变预测](causal-factor-investing-and-debiased-ml.md)
