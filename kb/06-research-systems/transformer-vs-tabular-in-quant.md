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
  - "Empirical benchmark observations across Qlib Alpha158/Alpha360 and tabular financial ML literature"
updated: 2026-12-10
summary: "低信噪比、非平稳且高度表格化的因子排序任务，归纳偏置天然偏向 GBDT（LightGBM/XGBoost）与轻量时序模型；Transformer 参数过重且易拟合过期噪声，不能盲目迷信大模型。"
---

# 为什么 Transformer 在股票/低信噪比金融预测中常不敌树模型

> **核心判断**：不是 Transformer 不够强，而是金融收益预测本质上是**高噪声表格学习 + 横截面排序 + 体制持续漂移**问题，而不是 NLP 式的稳态长序列建模。在此类场景下，LightGBM / XGBoost / 轻量 GRU/LSTM 击败重型 Transformer 是常态而非反常。

---

## 1. 六大结构性原因

1. **信噪比极低，高容量模型优先记住噪声**：真实可预测信号极弱，Transformer 庞大的注意力参数极易拟合样本期偶然波动、短期风格偏移或标签瑕疵，导致样本内惊艳、样本外坍塌。
2. **因子预测本质是表格任务（Tabular ML）**：在 Alpha158/Alpha360 这类按日/按小时横截面因子排序任务中，树模型天然擅长处理异质特征、阈值切分、缺失值与中小样本非线性交互。
3. **非平稳性与体制切换**：自然语言语法千年不变，但金融市场的风格、拥挤度与流动性结构每隔几个季度就会切换，全局注意力学到的复杂长程依赖极易过期。
4. **有效样本量远小于表面行数**：同日横截面资产共享宏观因子、相邻 K 线高度自相关，表面百万行数据对应的独立有效样本量其实非常有限，喂不饱吃数据的深层 Transformer。
5. **训练损失与实盘目标错位**：模型最小化 MSE 或最大化 Rank IC，但实盘赚的是扣完换手费、滑点与回撤后的净复利。高频抖动的高 IC 预测常常在扣费后翻负。
6. **金融局部结构偏置**：多数有效量价特征是局部、短周期、稀疏的；TCN/GRU 捕捉短中期局部时序、LightGBM 做表格因子集成，往往比全连接全局注意力更贴合问题结构。

---

## 2. 实战模型选型建议

- **第一基线永远从简单开始**：线性岭回归 / ElasticNet → LightGBM / CatBoost → 轻量时序（GRU/TCN）；
- **仅在具备真实长序列高频/多模态结构数据时尝试 Transformer**：例如超高频盘口微结构序列、跨资产多源事件流，并强制配合 Purged/Embargoed CV、严格成本评估与滚动重训；
- **把主要精力花在特征、标签与执行真实度上**，而不是无休止堆模型复杂度。

---

## 关联卡片

- [量化机器学习基础与防泄露](../01-foundations/machine-learning.md)
- [Qlib 方法论深度评析与加密市场迁移](qlib-methodology-and-crypto-migration.md)
- [6 层反过拟合统计审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
