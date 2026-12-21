---
id: risk-tda-mapper-clustering-portfolio
title: "拓扑数据分析（TDA）Mapper 聚类组合构建：PCA/UMAP 投影、DBSCAN 与层级配权"
domain: 05-risk-portfolio
subdomain: portfolio-construction
kind: concept
markets: [equities]
tags: [tda, mapper, topological-data-analysis, kepler-mapper, dbscan, umap, pca, clustering, portfolio-construction, diversification]
evidence: empirical
sources:
  - "QuantConnect Research, Portfolio Construction Using Topological Data Analysis, https://www.quantconnect.com/research/18987/portfolio-construction-using-topological-data-analysis/"
  - "Carlsson, G. (2009), Topology and data, Bulletin of the American Mathematical Society, 46(2), 255–308"
  - "McInnes, L., Healy, J. & Melville, J. (2018), UMAP: Uniform Manifold Approximation and Projection for Dimension Reduction, arXiv:1802.03426, https://arxiv.org/abs/1802.03426"
  - "Ester, M., Kriegel, H.-P., Sander, J. & Xu, X. (1996), A density-based algorithm for discovering clusters in large spatial databases with noise (DBSCAN), KDD 1996, 226–231"
  - "scikit-tda/kepler-mapper (KeplerMapper), https://github.com/scikit-tda/kepler-mapper"
updated: 2026-12-20
summary: "TDA Mapper 将 SPY 前 200 股收益经 PCA(0.8)+UMAP(1D) 投影与 DBSCAN 聚类，按叶节点层级衰减配权；2020-2025 Sharpe 0.837 略胜 SPY 0.807、回撤 17.2% vs 26.3%，但 70 组参数仅 8 组胜基准。"
---

# 拓扑数据分析（TDA）Mapper 聚类组合构建：PCA/UMAP 投影、DBSCAN 与层级配权

> **核心判断**：TDA Mapper 提供的是替代相关性矩阵聚类的非线性拓扑分簇，但“聚类分散风险”不等于稳定 Alpha；QC 回测的主要收益来自降低 Beta 与回撤，Sharpe 增益极窄且 HPO 命中率低。

---

## 1. 方法链路：从高维收益到拓扑簇

- **股票池**：SPY 前 200 大权重成分股（按 ETF 成分权重排序）；输入为日频对数收益，目标是识别非线性相关结构以分散非系统性风险。
- **降维与投影**：用 `KeplerMapper` 的 `fit_transform` 串联投影：
  - PCA：`n_components=0.8`，保留约 80% 方差并降噪；
  - UMAP：`n_components=1`，进一步做非线性降维到低维。
- **聚类**：Mapper 先以 PCA+UMAP 得到 1 维投影并划分 1-D cover 区间，再在每个区间内对**原始对数收益向量**执行 `DBSCAN(metric='correlation')`（`mapper.map(projected_data, log_returns, ...)`），而不是对 UMAP 输出聚类；按收益相关距离聚类。
- **拓扑图**：Mapper 把高度相关的投影点形成小簇（图节点），相邻连通节点形成巨型簇/连通分支（simplicial complex）；巨型簇与小簇共同构成层级结构。

---

## 2. 层级配权规则

策略不对所有股票等权，而是按巨型簇、子簇、个股三级层级分配：

- 代码实际规则：`weight_distribution` 递归遍历嵌套簇，对当前列表（大小 $k$）中的每个元素贡献 $1/k$；若元素是更深一层的列表则 `level + 1` 继续递归，若为叶节点（个股）则把每次出现的贡献按自身深度衰减为 $1/(k\cdot 2^{(\text{level}-1)})$ 累加；最后只对全部叶节点权重做一次归一化（无逐层再归一化）。
- 因此代码不保证“簇间/子簇间/个股间等权”：作者设计意图是三级等权分配，但实际权重取决于叶节点出现次数与深度；例如 10 个单股子簇合计权重 2.5，而一个单股簇仅 0.5，巨型簇总权重约为其子簇数除以 $2^{(\text{depth}-1)}$。
- 该递归逻辑由组合构建模型的 `weight_distribution` 实现。

**回测与默认参数**：历史回看 150 周、simplicial complex 重建周期 125 天（由参数优化选中，见下节）。

---

## 3. 实证结果（2020-03 至 2025-03）

| 组合 | Sharpe | Beta | 年化方差 | 最大回撤 |
|---|---:|---:|---:|---:|
| TDA 组合（提议版） | 0.837 | 0.895 | 0.020 | 17.2% |
| 归一化 SPY 前 200 权重成分股 | 0.817 | 0.926 | 0.018 | 24.5% |
| 买入持有 SPY | 0.807 | 1（参考） | 0.021 | 26.3% |

- 报告 Alpha 为 **0.018**；相对 SPY，Beta 更低、最大回撤更低。
- **参数优化**：回看窗口 50–350 周（步长 50）× 重建周期 25–250 天（步长 25）= **70 组**；其中仅 **8/70（11.4%）** Sharpe 高于基准，**65/70（92.9%）** Beta 低于基准，**70/70（100%）** 最大回撤小于基准。默认 150 周 / 125 天位于“风险调整收益最好且低回撤、低相关”的折中。

---

## 4. 失效方式与边界

1. **统计命中率低**：70 组参数中只有 11.4% Sharpe 胜基准，默认点也不是 Sharpe 显著领先；正确解读是“降 Beta、降回撤与略优 Sharpe”，不是稳定超额 alpha。
2. **样本期单一**：仅 2020-03 至 2025-03（5 年、单一疫情后周期），未覆盖多轮牛熊与利率周期；回测未计交易成本、换手率、冲击成本与容量。
3. **参数与表示敏感**：UMAP/DBSCAN/Mapper 对随机种子、邻域、投影维度、距离度量与重建周期敏感；PCA 0.8 方差 + UMAP 1D 会压缩非线性尾部关系。
4. **相关性结构切换**：DBSCAN 相关距离在危机时相关性趋 1 可能把资产并簇，导致风险分散失效；拓扑簇只反映历史收益共动，不代表基本面独立或因果关系。
5. **不可替代风控层**：拓扑簇不能代替风险模型、因子中性化与容量约束；原文未讨论交易成本与实时实现约束，方法能否跨市场与体制成立仍未验证。

---

## 关联卡片

- [层次风险平价 HRP 与嵌套聚类优化 NCO](hierarchical-risk-parity-hrp.md)
- [危机中的相关性趋 1 陷阱与真正低相关多策略组合构建](correlation-breakdown-and-diversification.md)
