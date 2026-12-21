---
id: found-sample-weights-and-uniqueness
title: "重叠标签并发度、样本唯一性与序列自助抽样"
domain: 01-foundations
subdomain: afml
kind: concept
markets: [multi-asset]
tags: [afml, sample-weights, uniqueness, concurrency, sequential-bootstrap]
evidence: peer-reviewed
sources:
  - "López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley (Ch. 4)."
  - "stefan-jansen/machine-learning-for-trading (MIT)"
  - "RobotWealth, A Simple Trick for Dealing with Overlapping Data, https://robotwealth.com/a-simple-trick-for-dealing-with-overlapping-data/"
updated: 2026-12-20
summary: "金融标签跨越多个连续时间步且彼此重叠，违反了经典 ML 的 IID 假设；通过并发度加权与序列自助抽样（Sequential Bootstrap）可防止高度冗余样本主导模型训练。"
---

# 重叠标签并发度、样本唯一性与序列自助抽样

> **核心判断**：在三重栏位或远期收益预测中，相邻样本的持有期高度重叠——1000 个每日滚动的 20 天标签，实际包含的独立信息量远不到 1000 条。不做并发度降权与序列自助抽样，随机森林和树模型会严重过拟合重叠区间内的单一行情。

## 核心公式与直觉

### 1. 标签并发度（Concurrency）与平均唯一性（Average Uniqueness）

设第 $i$ 个样本的标签覆盖时间区间为 $[t_{i,0}, t_{i,1}]$（用二元指示矩阵 $1_{t, i} \in \{0, 1\}$ 表示样本 $i$ 在时刻 $t$ 是否处于活跃持仓期）。

- **时刻 $t$ 的并发度 $c_t$**：该时刻同时活跃的标签总数
  $$c_t = \sum_{i=1}^{I} 1_{t, i}$$
- **样本 $i$ 在时刻 $t$ 的瞬时唯一性**：$u_{t, i} = \frac{1_{t, i}}{c_t}$。
- **样本 $i$ 的平均唯一性 $\bar{u}_i$**：整个持有期内的平均独享信息比例
  $$\bar{u}_i = \frac{\sum_{t=t_{i,0}}^{t_{i,1}} u_{t,i}}{\sum_{t=t_{i,0}}^{t_{i,1}} 1_{t,i}} \in (0, 1]$$

当 10 个样本完全重叠在同一段行情上时，每个样本的唯一性只有 $0.1$，直接等权训练等于把这段行情复制了 10 遍喂给模型。

### 2. 收益归因权重与时间衰减

为对齐样本的经济重要性与信息独立性，将样本 $i$ 的基础权重设为区间内绝对对数收益按并发度均摊的总和：

$$\tilde{w}_i = \left|\sum_{t=t_{i,0}}^{t_{i,1}} \frac{r_{t-1, t}}{c_t}\right|, \qquad w_i = I \cdot \frac{\tilde{w}_i}{\sum_{j=1}^I \tilde{w}_j}$$

同时可根据需要乘以单调时间衰减因子（Time Decay），赋予近期市场结构更高权重。

### 3. 序列自助抽样（Sequential Bootstrap）

标准 Bagging / Random Forest 的等概率有放回抽样会不断重复抽到高重叠簇。**Sequential Bootstrap** 逐个抽取样本，每抽入一个样本后，动态重新计算剩余候选样本加入当前已抽集合 $\Phi$ 后的**边际平均唯一性** $\bar{u}_i^{(\Phi)}$，并按正比于 $\bar{u}_i^{(\Phi)}$ 的概率抽取下一个样本：

$$\mathbb{P}(\text{抽取 } i) = \frac{\bar{u}_i^{(\Phi)}}{\sum_{j=1}^I \bar{u}_j^{(\Phi)}}$$

越与已抽样本重叠的候选者，被抽中的概率越低，从而迫使每棵决策树看到尽可能正交的独立历史片段。

## 实战应用

1. **正确设置随机森林 `max_samples`**：
   - 在 `sklearn` 的 `RandomForestClassifier` 中，即使无法立刻替换底层抽样器，也应将 `max_samples` 设为数据集的**平均唯一性均值**（$\bar{u} = \frac{1}{I}\sum \bar{u}_i$，例如 0.15），而不是默认的 1.0，否则每棵树的样本集几乎完全相同，丧失 Bagging 降方差效果。
2. **传入 `sample_weight` 抑制高频扎堆事件**：
   - 将归一化后的并发度+收益归因权重传入 GBDT/RF 的 `fit(..., sample_weight=w)`，避免模型只迎合高波动扎堆期的大量重叠样本。
3. **协同 Purged K-Fold**：
   - 计算平均唯一性本身即可直观诊断数据集的「有效样本量」（$N_{\text{eff}} = \sum \bar{u}_i$），避免被几万行伪样本量的表象欺骗。
4. **并发度与有效样本量诊断数值示例**：
   - 假设某日内策略在 1,000 根 15 分钟 K 线上共触发 400 次交易，平均每笔持有 12 根 K 线（共 $400 \times 12 = 4{,}800$ 个人-时活跃度）。
   - 若这些信号高度集中于行情剧烈波动的几个时段，平均并发度 $\bar{c}_t \approx 8$，则样本平均唯一性 $\bar{u} \approx 0.125$，**实际有效独立样本量仅有 $400 \times 0.125 = 50$ 条**！
   - 此时若不加约束地用 5 层深度树模型去拟合，过拟合几乎是必然的。

## 滚动特征持续性检验中的重叠数据偏差（practitioner）

30 日滚动波动率等窗口特征，今日估计与昨日估计共享 29/30 个观测数据。若直接把“今日特征 vs 昨日特征”做朴素散点图或滞后回归来检验持续性，会得到“设计出来的持续性”：点看上去高度相关，甚至呈现点沿弧线或小圈追逐的图形症状（这是相邻观测高度共享数据导致的伪迹）。

**修正方法**：先计算特征，再做非重叠抽样，最后才滞后：

- 每个窗口长度 $W$ 只保留每第 $W$ 个观测，例如 `dplyr::filter(row_number() %% 30 == 0)`，然后再计算滞后特征；
- 或从偏移起点取另一组非重叠样本，例如 `row_number() >= 15` 后再按每 30 个筛选；可重复多个不同 offset 以评估稳健性。

**代价与边界**：非重叠抽样会使有效样本量骤减；这只能消除测试中由共享窗口带来的伪持续性，不能声称消除所有序列相关。本节的非重叠抽样针对特征工程时的滚动窗口共享，而本卡前述的标签并发度加权与序列自助抽样针对训练标签重叠导致的样本权重与抽样偏差，二者应区分使用。

## 失效方式与常见误区

- **把固定时间衰减当成唯一性修正**：只按日期加权无法解决同一周内密集触发的 50 个重叠信号权重过高的问题。
- **使用未来收益幅度做 `sample_weight` 却忘记在交叉验证测试集保持无偏**：样本权重 $\tilde{w}_i$ 仅用于**训练集**加权拟合，评估测试集性能（如 F1/LogLoss）时若用依赖未来行情波动的权重会扭曲评估基准，测试集应按等权或实盘资金流评估。
- **在超大数据集上盲跑纯 Python 版 Sequential Bootstrap**：标准序列自助抽样每步重算全量并发矩阵复杂度为 $O(I^2 T)$，上万条样本时需向量化或按区间桶（Time-bar buckets）近似加速。

## 关联卡片

- [三栏位标签与元标签](triple-barrier-and-meta-labeling.md) · [特征重要性 MDI/MDA/SFI](feature-importance-mdi-mda-sfi.md) · [机器学习基础](machine-learning.md)
- [重叠标签 IC 序列自相关、VIF 推导与 HAC 检验](overlapping-horizon-ic-hac-and-hansen-hodrick.md)
