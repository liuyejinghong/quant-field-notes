---
id: risk-hierarchical-risk-parity-hrp
title: "层次风险平价 HRP 与嵌套聚类优化 NCO"
domain: 05-risk-portfolio
subdomain: portfolio-construction
kind: concept
markets: [multi-asset, equities, futures, crypto-perp]
tags: [hrp, nco, risk-parity, clustering, covariance, portfolio]
evidence: peer-reviewed
sources:
  - "Marcos López de Prado (2016), Building Diversified Portfolios that Outperform Out of Sample (HRP)"
  - "Marcos López de Prado (2020), Machine Learning for Asset Managers (NCO)"
  - "stefan-jansen/machine-learning-for-trading (MIT)"
updated: 2026-12-20
summary: "HRP 通过相关性聚类与二分递归平价绕开协方差矩阵求逆，NCO 则在簇内优化后再做簇间配置，显著降低样本外权重方差。"
---

# 层次风险平价 HRP 与嵌套聚类优化 NCO

> **核心判断**：传统马科维茨均值方差优化（MVO）的最大病灶不在均值估计，而在**高维协方差矩阵求逆会指数级放大估计噪声**；HRP 与 NCO 用图论聚类取代全局求逆，把“全连接矩阵”拆成局部树结构，从而在样本外获得更稳健的风险分散效果。

---

## 1. 为什么需要 HRP：马科维茨矩阵病态的根源

当资产数量 $N$ 接近或超过样本窗口长度 $T$ 时，样本协方差矩阵 $\Sigma$ 的条件数（Condition Number $\lambda_{\max}/\lambda_{\min}$）急剧膨胀：

1. **微小噪声放大**：$\Sigma^{-1}$ 会把微小的相关性估计误差放大成极端的做多/做空对冲权重（Markowitz Curse）。
2. **相关性越多越脆弱**：资产间高度共线性（如同一板块股票或高相关币种）反而使全局优化器给出最不稳定的权重。

---

## 2. HRP 的三步算法流程

1. **层次聚类（Tree Clustering）**：
   - 将相关系数 $\rho_{ij}$ 转化为满足三角不等式的距离度量：
     $$d_{ij} = \sqrt{\frac{1}{2}(1 - \rho_{ij})}$$
   - 基于距离矩阵做单连接/沃德（Single/Ward）层次聚类，生成树状图（Dendrogram）。
2. **准对角化（Quasi-Diagonalization）**：
   - 按聚类树叶节点顺序重排协方差矩阵的行列，使高相关资产相邻、低相关资产远离对角线，形成近似块对角结构。
3. **递归二分（Recursive Bisection）**：
   - 自顶向下将资产列表对半切分左右两簇 $L, R$，每簇的组合方差由簇内反方差加权（Inverse-Variance Allocation）计算：
     $$w_{\text{IVP}} = \frac{\text{diag}(\Sigma)^{-1}}{\text{tr}(\text{diag}(\Sigma)^{-1})}, \quad V_L = w_L^\top \Sigma_L w_L$$
   - 按簇方差倒数分配权重因子：$\alpha = 1 - \frac{V_L}{V_L + V_R}$，左簇乘 $\alpha$、右簇乘 $1-\alpha$，递归至单资产。

---

## 3. NCO（Nested Clustered Optimization）：HRP 与 MVO 的折中

HRP 完全放弃了簇内优化与收益信息。NCO（嵌套聚类优化）在保留聚类降噪的同时恢复了最优化求解：

1. 先按相关性聚类为 $K$ 个最优簇（通常用 Silhouette Score 或 ONC 算法自动定 $K$）。
2. **簇内优化（Intra-cluster）**：在每个高相关子簇内部独立运行 MVO 或最小方差优化（此时矩阵维度小、条件数可控）。
3. **簇间优化（Inter-cluster）**：将每个子簇视为一个“复合资产”，计算降维后的 $K \times K$ 簇间协方差矩阵，再做一次顶层最优配置。

| 维度 | 传统 MVO | HRP | NCO |
| :--- | :--- | :--- | :--- |
| **是否求逆 $\Sigma^{-1}$** | 全局直接求逆 | 完全不求逆 | 仅在簇内与降维后求逆 |
| **预期收益输入** | 必须输入 $\mu$ | 不使用 $\mu$（纯风险平价） | 可选纳入 $\mu$（支持夏普最大化） |
| **权重稳定性（样本外）** | 极差（高换手、极端权重） | 极高（仅依赖局部方差与排序） | 高（显著低于 MVO 的方差） |
| **数学最优性** | 样本内全局最优 | 启发式近似最优 | 分层条件最优 |

---

## 4. 工程取舍与适用场景

- **多策略/多资产底层权重（如 20–200 个期货品种或策略子账户）**：优先用 **HRP**，不依赖难以估计的期望收益 $\mu$，换手率极低。
- **有强 Alpha 预期收益 $\mu$ 且存在板块聚类的股票/多因子组合**：优先用 **NCO**，既能表达收益观点，又避免板块内共线性导致极端多空对冲。
- **实现细节**：聚类距离矩阵若遇到负相关资产（如股债对冲），$d_{ij} = \sqrt{0.5(1-\rho_{ij})}$ 会把强负相关归为最远端；若希望把对冲资产也纳入结构考量，可对 $|\rho_{ij}|$ 建模或先做方向归一化。

---

## 5. 失效方式与局限边界

1. **树结构跳跃（Tree Instability）**：当两对资产相关性接近时，滚动窗口更新可能导致聚类树拓扑结构突然翻转，引发权重跳变（需配合调仓缓冲区使用）。
2. **忽视尾部非对称与流动性约束**：标准 HRP 基于线性皮尔逊相关系数与高斯方差，无法捕捉危机时的尾部相关性趋 1，也未内嵌单品种流动性/保证金上限。
3. **纯等风险假设局限**：HRP 默认所有资产/策略具有相近的风险调整后收益；若把明显负期望的噪音资产放入 HRP，算法仍会给它分配可观权重。

---

## 关联卡片

- [均值方差优化脆弱性、Ledoit-Wolf 协方差收缩与 Black-Litterman 模型](mvo-shrinkage-and-black-litterman.md)
- [Rob Carver 信号标准化、封顶与分散乘数 FDM/IDM 框架](carver-forecast-scaling-and-idm.md)
- [危机中的相关性趋 1 陷阱与真正低相关多策略组合构建](correlation-breakdown-and-diversification.md)
- [调仓缓冲区 No-Trade Band 与交易成本“限速规则”](buffering-and-turnover-speed-limit.md)
- [拓扑数据分析（TDA）Mapper 聚类组合构建：PCA/UMAP 投影、DBSCAN 与层级配权](tda-mapper-clustering-portfolio-construction.md)
- [高波动杠杆 ETF 路径非对称、跨资产聚类风险平价与联合保证金并发安全缓冲](cluster-risk-parity-letf-reversion-and-shared-margin-concurrency.md)
