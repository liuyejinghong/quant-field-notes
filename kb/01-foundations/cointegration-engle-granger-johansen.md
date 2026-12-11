---
id: found-cointegration-engle-granger-johansen
title: "协整检验：ADF、Engle-Granger 两步法与 Johansen 检验"
domain: 01-foundations
subdomain: time-series
kind: concept
markets: [multi-asset]
tags: [cointegration, adf, engle-granger, johansen, pairs-trading, stat-arb]
evidence: peer-reviewed
sources:
  - "stefan-jansen/machine-learning-for-trading (MIT)"
  - "SoYuCry/awesome-quant-interview (MIT)"
  - "Engle, R. F. & Granger, C. W. J. (1987). Co-integration and Error Correction."
  - "Johansen, S. (1988). Statistical Analysis of Cointegration Vectors."
updated: 2026-12-11
summary: "相关性只度量短期收益同步，而协整检验寻找非平稳价格序列的平稳线性组合；Engle-Granger 适用于双资产，Johansen 解决多资产协整秩与对称性问题。"
---

# 协整检验：ADF、Engle-Granger 两步法与 Johansen 检验

> **核心判断**：高相关性的两个资产可能长期背离（醉汉与狗的散步比喻）；统计套利的数学基础不是收益率相关性（Correlation），而是非平稳价格序列之间存在平稳线性组合的**协整（Cointegration）**。

## 核心公式与直觉

### 1. ADF 平稳性检验（Augmented Dickey-Fuller）

单整阶数 $I(1)$ 表示价格序列非平稳、一阶差分（收益率）平稳。对序列 $y_t$ 检验单位根原假设 $H_0: \gamma = 0$（非平稳）：

$$\Delta y_t = \alpha + \delta t + \gamma y_{t-1} + \sum_{i=1}^{p} \phi_i \Delta y_{t-i} + \varepsilon_t$$

由于在非平稳原假设下 $t$-统计量不服从标准 $t$ 分布，必须使用非对称的 Dickey-Fuller 临界值表。

### 2. Engle-Granger（EG）两步法

适用于两只资产 $(Y_t, X_t)$ 均为 $I(1)$：
1. **协整回归**：用 OLS 估计长期均衡关系 $Y_t = \alpha + \beta X_t + u_t$，得到残差（价差）$\hat{u}_t = Y_t - \hat{\alpha} - \hat{\beta} X_t$。
2. **残差检验**：对 $\hat{u}_t$ 做无截距项的 ADF 检验（注意：**必须使用更严格的 Engle-Granger 临界值表**，因为 OLS 拟合残差天然使序列看起来更平稳）。若拒绝单位根假设，则两资产协整，$\beta$ 为对冲比率。

### 3. Johansen 检验（多资产与无方向偏差）

针对 $N$ 维向量自回归 $\text{VAR}(p)$ 构造向量误差修正模型（VECM）：

$$\Delta \mathbf{Y}_t = \mathbf{\Pi}\mathbf{Y}_{t-1} + \sum_{i=1}^{p-1}\mathbf{\Gamma}_i\Delta \mathbf{Y}_{t-i} + \boldsymbol{\varepsilon}_t, \qquad \mathbf{\Pi} = \boldsymbol{\alpha}\boldsymbol{\beta}^\top$$

其中矩阵 $\mathbf{\Pi}$ 的秩 $r = \text{rank}(\mathbf{\Pi})$ 即为独立协整关系的个数（$0 \le r < N$），$\boldsymbol{\beta}$ 的各列即为协整向量（多资产篮子对冲权重）。通过**迹统计量（Trace Test）** 与**最大特征值统计量（Max-Eigenvalue Test）** 逐级检验 $H_0: r \le r_0$。

## 实战应用

1. **为什么 Johansen 优于 Engle-Granger**：
   - EG 两步法**不对称**：把 $Y$ 对 $X$ 回归与把 $X$ 对 $Y$ 回归得到的对冲比率和 $p$-value 可能不同，甚至出现一个方向显著而另一个方向不显著的矛盾。
   - Johansen 将所有变量平等对待，支持 $N \ge 3$ 的多资产统计套利组合（如跨品种裂解价差、同行业 ETF 篮子），且能直接输出最平稳的组合权重（对应最大特征值的特征向量）。
2. **协整后联动半衰期与动态权重**：
   - 通过协整筛选出合格配对后，用 [OU 半衰期](ornstein-uhlenbeck-half-life.md) 评估回归速度，并在样本外结合 [卡尔曼滤波](kalman-filter-state-space.md) 动态跟踪时变对冲比率 $\beta_t$。
3. **两类协整检验选型对照**：

| 检验方法 | 适用资产数量 | 对称性 | 对冲比率输出 | 常见陷阱 |
|---|---|---|---|---|
| **Engle-Granger** | 2 个资产 | 不对称（依赖回归方向） | OLS 斜率 $\hat{\beta}$ | 误用标准 ADF 临界值 |
| **Johansen (Trace / Max-Eig)** | $2 \sim N$ 个资产 | 完全对称 | $\mathbf{\Pi} = \boldsymbol{\alpha}\boldsymbol{\beta}^\top$ 特征向量 | 滞后阶数 $p$ 选择敏感 |

4. **实盘配对筛选漏斗**：先做基本面/行业同源预筛（将候选对从 $N^2$ 降至同板块内）→ 滚动样本内 Johansen 检验（$p < 0.01$）→ 样本外前推检验（Out-of-Sample）半衰期与交易成本覆盖率。

## 失效方式与常见误区

- **全市场暴力两两扫描的多重检验假阳性**：在 500 只股票的 $C_{500}^2 = 124,750$ 对组合中按 $p < 0.05$ 筛选，即使全都是独立随机游走，也会产生超过 6,000 个「伪协整配对」。必须做样本外前推验证、基本面同源性约束（如同行业/同链上生态）及多重检验校正。
- **直接用标准 ADF 临界值检验 OLS 残差**：会导致第一类错误（把非协整当成协整）概率大幅上升。
- **忽视结构断点（Structural Break）**：并购、分红除权未复权、主连合约换月跳空或基本面 regime shift 都会瞬间破坏历史协整关系；协整必须在**复权且连续**的序列上检验，并持续监控样本外残差方差是否发散。

## 关联卡片

- [OU 均值回归与半衰期](ornstein-uhlenbeck-half-life.md) · [卡尔曼滤波与状态空间](kalman-filter-state-space.md) · [赫斯特指数与方差比检验](hurst-exponent-and-variance-ratio.md) · [时间序列基础](time-series.md) · [VAR / BVAR 与 Granger 因果](vector-autoregression-granger-and-bvar.md)
