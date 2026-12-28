---
id: risk-carver-handcrafting-portfolio-weights
title: "Rob Carver 手工分层配权法（Handcrafting Portfolio Weights）与聚类查表"
domain: 05-risk-portfolio
subdomain: portfolio-construction
kind: strategy
markets: [multi-asset, futures, equities, crypto-perp]
tags: [carver, handcrafting, smart-portfolios, hierarchical-clustering, hrp, mvo, estimation-error]
evidence: practitioner
sources:
  - "Carver, R. (2017), Smart Portfolios: A Practical Guide to Building and Maintaining Intelligent Investment Portfolios (Harriman House)"
  - "robcarver17/pysystemtrade@bbf5cf8: sysquant/optimisation/optimisers/handcraft.py, sysquant/optimisation/full_handcrafting.py, sysquant/estimators/clustering_correlations.py"
updated: 2026-12-28
summary: "解析《Smart Portfolios》与 pysystemtrade 手工分层配权法：层次聚类切 2–3 元小簇、免全局协方差求逆，对比完整版（不确定性网格平均）与生产精简版（二分等波+IDM 上卷），并给出与 1/N/HRP/MVO 对照。"
---

# Rob Carver 手工分层配权法（Handcrafting Portfolio Weights）与聚类查表

> **核心判断**：传统均值-方差优化（MVO）需要**对带大量噪声的协方差矩阵求逆**，并放大小样本预期收益误差，在实盘样本外常常退化为“把全部资金砸进两个历史噪音最优品种”。Rob Carver 的 **Handcrafting（手工分层配权法）** 放弃全局求逆，改用**层次聚类切小簇 + 簇内等权/不确定性平均 + 按分散乘数（IDM）逐层上卷**，在稳健性与可解释性之间取得极简平衡。

---

## 1. 两版官方源码架构对照（`pysystemtrade@bbf5cf8`）

| 维度 | 完整版 `full_handcrafting.py`（《Smart Portfolios》原典） | 生产精简版 `handcraft.py`（`pysystemtrade` 实际运行） |
| :--- | :--- | :--- |
| **最大簇规模** | `MAX_CLUSTER_SIZE = 3`（L24） | `FIXED_CLUSTER_SIZE = 2`（L51，二分树） |
| **2 元簇内配权** | `[0.5, 0.5]`（L60–61，等波动率风险） | `[0.5, 0.5]`（`one_over_n_weights_given_asset_names`，L114–118） |
| **3 元簇内配权** | 在相关系数不确定性分布（`PSTEP = 0.25` 网格）上反复优化后取平均并施加最小权重 `APPROX_MIN_WEIGHT = 0.1`（L28–31, L56–80） | 不出现 3 元簇（递归二分切到底） |
| **聚类与切分** | SciPy 层次聚类 | `clustering_correlations.py` L48–72：对相关矩阵做 `sch.distance.pdist` + `complete` linkage 切为 2 簇；遇平庸/异常相关矩阵则退回奇偶交替 `arbitrary_split`（L17–22, L75–88） |
| **跨簇上卷** | 按子组合风险权重逐层上卷 | `aggregate_risk_weights_over_sub_portfolios`（L194–229）：两子簇各分 `0.5`，乘以各自 `div_mult`（分散乘数）后合并上卷 |
| **夏普调整** | 可选 | **仅在最终合并层**统一调用 `adjust_weights_for_SR`（L105–112, L199），子簇内部不调 SR（降低小样本过拟合） |

```python
# pysystemtrade handcraft.py 核心递归二分上卷逻辑（等波动率前提）
if len(sub_portfolios) == 2:
    # 各子簇内部等波配权（equalise_SR=True），外层各 0.5 × div_mult 上卷
    w_child = [sp.risk_weights(equalise_SR=True) for sp in sub_portfolios]
    dm = [sp.div_mult(w) for sp, w in zip(sub_portfolios, w_child)]
    combined = merge([0.5 * d * w for w, d in zip(w_child, dm)])
```

---

## 2. 与等权（1/N）、HRP 及收缩 MVO 的实证机制对照

| 方法 | 是否求逆 $\Sigma^{-1}$ | 依赖预期收益 $\mu$ | 相关性簇冗余防御 | 主要短板 |
| :--- | :---: | :---: | :--- | :--- |
| **1/N 等波/等权** | 否 | 否 | **弱**（5 只同涨同跌美股指数会拿走 5 倍权重） | 重复押注同一宏观因子 |
| **MVO（含收缩）** | 是 | 是（或 GMVP 仅依赖 $\Sigma$） | 强（理论最优） | 样本外易产生极端正负权重、高换手与估计误差放大 |
| **HRP（层次风险平价）** | 否 | 否 | 强（树状二分 + 簇方差反比配置） | 对聚类 linkage 选择与相关性噪声仍具敏感性 |
| **Carver Handcrafting** | **否** | **默认是**（`equalise_SR=False` 末端做 SR 调整；显式传 `equalise_SR=True` 才关闭） | 强（先按相关性归簇，再簇内等分并上卷） | 若使用 `FIXED_CLUSTER_SIZE=2` 切出不均衡二分树，底层单资产与大簇间的风险分配依赖树结构稳定性 |

---

## 3. 失效方式与反面证据

1. **相关矩阵失真或“平庸矩阵”回退风险**：当历史数据过短或所有标的处于危机同步态（`corr_matrix.is_boring` 为真）时，`clustering_correlations.py`（L17–22, L40–43）直接回退到按列表下标奇偶切分的 `arbitrary_split`——权重结果会随输入列表排序变化，失去了经济学分组意义。
2. **输入波动率假设偏差**：`handcraft.py`（L44–48）硬性要求 `equalise_vols=True`（否则抛异常）；若下游未先做稳健波动率标准化（如高波加密资产与低波国债直混），名义权重会严重倾斜。
3. **末端 SR 调整的过拟合诱惑**：虽然代码刻意仅在顶层调用 `adjust_weights_for_SR`，但若直接把历史短期高夏普品种的样本内 SR 喂入（而非先验收缩或统一等夏普假设），仍会重新引入追高偏差；中小资金或短历史窗口下建议默认 `equalise_SR=True`。
4. **不等于真实风险平价的尾部保护**：相关性聚类基于正常市场线性相关系数，危机中资产相关性骤升趋近 `1` 时，预先分好的“低相关簇”仍可能同步回撤。

---

## 关联卡片

- [层次风险平价 HRP](hierarchical-risk-parity-hrp.md)
- [Rob Carver 信号标准化、封顶与分散乘数 FDM/IDM 框架](carver-forecast-scaling-and-idm.md)
- [Carver 动态整数仓位优化（Dynamic Optimisation）与跟踪误差缓冲](carver-dynamic-integer-optimisation-and-te-buffering.md)
- [PySystemTrade 架构评析：Rob Carver 模块化期货 CTA 研究到生产全链路](../06-research-systems/pysystemtrade-architecture.md)
- [危机中的相关性趋 1 陷阱与真正低相关多策略组合构建](correlation-breakdown-and-diversification.md)
