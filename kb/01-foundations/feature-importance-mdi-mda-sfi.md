---
id: found-feature-importance-mdi-mda-sfi
title: "金融特征重要性与替代效应：MDI / MDA / SFI 与聚类特征重要性"
domain: 01-foundations
subdomain: afml
kind: concept
markets: [multi-asset]
tags: [afml, feature-importance, mdi, mda, sfi, substitution-effect]
evidence: peer-reviewed
sources:
  - "López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley (Ch. 8)."
  - "López de Prado, M. (2020). *Machine Learning for Asset Managers*. Cambridge University Press (Ch. 6)."
updated: 2026-12-10
summary: "金融特征高度共线会导致严重替代效应，稀释单个特征的树分裂权重；MDA 必须在样本外计算，而聚类特征重要性通过先分组再打乱解决共线性稀释问题。"
---

# 金融特征重要性与替代效应：MDI / MDA / SFI 与聚类特征重要性

> **核心判断**：金融机器学习的第一死因不是模型不够深，而是把包含大量冗余共线特征和噪音的矩阵直接丢进树模型；理解 MDI（样本内）、MDA（样本外打乱）与 SFI（单特征独立）的差异及替代效应（Substitution Effect），是做科学特征筛选的前提。

## 核心公式与直觉

### 1. 三种经典特征重要性对比

| 方法 | 计算位置 | 核心机制 | 优点 | 致命缺陷 |
|---|---|---|---|---|
| **MDI** (Mean Decrease Impurity) | **样本内**（树分裂节点） | 统计各特征在所有树中带来的不纯度（Gini/熵）下降均值 | 计算极快、无需额外验证集 | **严重偏向高基数连续特征**，且样本内过拟合噪音也会得高分 |
| **MDA** (Mean Decrease Accuracy) | **样本外**（Purged K-Fold） | 打乱（Permute）验证集中某一特征列，看预测分数（如 LogLoss）恶化多少 | 直接衡量**样本外泛化贡献**，能识别负贡献噪音特征 | 存在**替代效应**：两个强共线特征打乱其一，另一个会顶替它，导致两者重要性均被低估 |
| **SFI** (Single Feature Importance) | **样本外**（单特征重训） | 每次**只用单个特征**训练并做 Purged CV 评估 | **完全免疫替代效应**，没有共线稀释 | 无法捕捉特征之间的高阶非线性交互作用 |

### 2. 替代效应与聚类特征重要性（Clustered Feature Importance, CFI）

当特征库中有 5 个高度相关的动量指标（如 10/14/20/25/30 日 RSI）时，单列 MDA 会把它们的重要性稀释到接近 0，甚至误删整个动量因子族。**CFI 的标准解法**：
1. 计算特征间的相依性矩阵（如 Spearman 相关或互信息距离 $d_{ij} = \sqrt{\frac{1}{2}(1 - \rho_{ij})}$）。
2. 利用层次聚类（如 ONC / Ward 聚类）将高度共线的特征聚为 $K$ 个簇（Cluster）。
3. 计算 **Clustered MDA**：每次**同时打乱同一簇内的所有特征列**，观测样本外性能下降幅度。这直接回答「这一类经济机制（如动量簇、波动率簇）到底有没有贡献」。

## 实战应用

1. **标准特征筛选流水线**：
   - 第一步：先剔除信息缺失或极低唯一性的特征，并用正交化或聚类合并冗余技术指标。
   - 第二步：在 **Purged K-Fold** 样本外用 **Clustered MDA** 评估特征簇，优先以负对数似然（LogLoss / Brier Score）而非 Accuracy 作为打分指标——Accuracy 对概率校准不敏感，金融分类中容易失真。
   - 第三步：对高分簇内部结合 SFI 与经济逻辑保留 1–2 个代表特征，剔除样本外 MDA $\le 0$ 的噪音特征。
2. **先做特征重要性，再调策略规则（AFML 法则）**：
   - 在完全不看回测 PnL 曲线的前提下，通过特征重要性确认模型学到的是真实经济信号（如盘口不平衡、跨期价差），而不是偶然的日期或噪声特征。
3. **特征筛选决策矩阵（落地实践）**：
   - **步骤 1（去冗）**：计算特征相关性矩阵，对 $|r| > 0.85$ 的特征组先做正交化或保留经济含义最直观的代表特征。
   - **步骤 2（簇级 MDA）**：在 Purged K-Fold 上计算各特征簇的 MDA（以 LogLoss 恶化量度量），直接淘汰 MDA $\le 0$ 的整簇噪音特征。
   - **步骤 3（单特征 SFI 复核）**：对胜出的特征簇内部跑 SFI，确认至少存在具备独立样本外区分度的核心特征，防止全靠随机交互凑数。
   - **步骤 4（合成噪音对照）**：在特征矩阵中人为注入 1–2 列标准正态随机数 `noise_feat`；任何排名低于 `noise_feat` 的真实特征必须无条件剔除。

## 失效方式与常见误区

- **直接用 `sklearn` 默认的 `feature_importances_`（即 MDI）做选特征**：树模型可以完美记忆训练集噪音，MDI 会给纯粹的随机均匀分布特征分配非零甚至很高的权重。
- **在未做 Purged 的普通 K-Fold 上算 MDA**：由于训练集与验证集存在重叠时间标签泄露，打乱特征时依然会有泄露路径掩盖真实退化。
- **把高相关特征全部保留并相信树模型「自己会挑」**：虽然树模型不怕共线性影响预测精度，但共线性会彻底摧毁单列 MDI/MDA 的可解释性与稳定性，导致每次重训特征排名剧烈跳变。
- **用 Accuracy 替代概率损失（LogLoss）评估 MDA**：在类别不平衡或高噪音金融数据中，特征微弱但真实的概率校准提升往往不改变 0.5 截断下的 Accuracy，却能显著改善 LogLoss 与实盘仓位映射。
- **忽略特征重要性随时间的非平稳漂移**：建议按年份或滚动窗口分别跑一次 MDA，剔除仅在某一年极端行情有效、其余年份稳定为负的伪特征。

4. **Clustered MDA 简化实现逻辑**：
   ```python
   # clusters: dict[cluster_id, list[feature_name]]
   for cid, cols in clusters.items():
       X_perm = X_val.copy()
       # 同簇内所有共线特征按同一随机排列同步打乱，阻断替代效应
       perm_idx = rng.permutation(len(X_val))
       X_perm[cols] = X_val[cols].iloc[perm_idx].values
       score_perm = -log_loss(y_val, model.predict_proba(X_perm))
       importance[cid] = (score_base - score_perm) / abs(score_base)
   ```

## 关联卡片

- [分数阶差分](fractional-differentiation.md)
- [样本唯一性与序列自助抽样](sample-weights-and-uniqueness.md)
- [三栏位标签与元标签](triple-barrier-and-meta-labeling.md)
- [机器学习基础](machine-learning.md)
- [信息驱动 K 线](information-driven-bars.md)
- [因果因子投资与去偏机器学习：DAG、DML 与不变预测](causal-factor-investing-and-debiased-ml.md)（特征重要性不等于因果效应，混淆与碰撞会令重要性排序失真）
