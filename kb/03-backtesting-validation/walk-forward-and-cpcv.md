---
id: bt-walk-forward-and-cpcv
title: "滚动前推 WFO 与组合清除交叉验证 CPCV"
domain: 03-backtesting-validation
subdomain: validation
kind: concept
markets: [equities, futures, crypto-perp, multi-asset]
tags: [walk-forward, cpcv, cross-validation, purging, embargo, overfitting, pbo]
evidence: peer-reviewed
sources:
  - "Marcos López de Prado (2018), Advances in Financial Machine Learning (Ch. 7 & Ch. 12)"
  - "stefan-jansen/machine-learning-for-trading (MIT)"
  - "rolling-panda-san/notebooks (MIT)"
  - "Carver, R. (2026-11), Introducing True Backtesting, qoppac, https://qoppac.blogspot.com/2026/11/introducing-true-backtesting.html"
  - "公开社交媒体截图与公开搜索片段（2026-12-12；image-derived/unverified，无稳定原文 URL/代码/数据），路径依赖策略分段回测再拼接偏差（仅讨论现象与机制边界，不评价作者实绩或动机）"
  - "Vertox (@Vertox_DF) (2026-12-12), X post 2131766855534580119 (practitioner self-report; 纯噪声合成实验，无数据集/种子/代码)"
updated: 2026-12-21
summary: "普通 K 折交叉验证在金融序列上必遭信息泄漏；滚动前推 WFO 检验时间外推稳定性，CPCV 通过清除与禁运期在多条合成路径上直接测算过拟合概率 PBO。"
---

# 滚动前推 WFO 与组合清除交叉验证 CPCV

> **核心判断**：金融时间序列具有强自相关与标签跨期重叠特性，直接套用标准 K-Fold 会把未来信息泄进训练集。**WFO（Walk-Forward Optimization）** 模拟真实时间推进，而 **CPCV（Combinatorial Purged Cross-Validation）** 通过清除重叠样本、加设禁运期并穷举训练/测试组合，直接生成样本外净值分布以计算过拟合概率（PBO）。

---

## 1. 为什么标准 K-Fold 在金融回测中失效

1. **序列相关性（Serial Correlation）**：相邻 K 线的收益率、波动率与因子值高度相关，随机打乱切分会让测试集样本的“近邻”留在训练集里。
2. **标签跨期重叠（Overlapping Labels）**：例如 Triple-Barrier 或未来 $H$ 根 K 线收益率作为标签时，第 $t$ 笔交易的持仓区间 $[t, t+H]$ 与邻近训练样本直接重叠，导致严重前视泄漏。
3. **单路径运气偏差**：传统单次 Train/Test 切分只给出 1 条样本外路径，无法区分策略是真有效还是恰好撞上某一段顺风体制。

**纯噪声反例**（practitioner 自述）：作者称用随机森林从纯噪声预测 24 小时收益，打乱切分的交叉验证给出 $R^2 = 57.7\%$，同一数据改用滚动前推却为 $-27.7\%$（原文未注明 $-27.7\%$ 对应的具体评估指标，并列句式易被误读为 $R^2$），原因是重叠标签在洗牌时泄漏。该实验未披露数据集、随机种子与代码，只能作为机制示意，不能当作可复现基准。

---

## 2. 滚动前推（WFO）的两种模式与适用边界

| 模式 | 窗口结构 | 核心优势 | 主要局限 |
| :--- | :--- | :--- | :--- |
| **Anchored（锚定扩展）** | 起点固定，训练窗随时间拉长 | 样本量持续增加，参数估计方差更小 | 早期陈旧体制权重过大，难适应结构突变 |
| **Rolling（滑动固定窗）** | 训练窗长度固定 $W_{\text{train}}$ 向前滑动 | 始终贴合近期市场体制，抗体制漂移 | 训练样本偏少，高频重优易追逐近期噪声 |

- **实操底线**：每次前推窗口只选**参数平台（Plateau）中心**而非单点最高夏普；若相邻窗口的最优参数剧烈跳变（如均线周期从 10 跳到 200），说明策略在拟合随机噪声而非稳定规律。

---

## 3. CPCV 的三大核心机制（Purging + Embargo + Combinatorial）

1. **Purging（清除重叠）**：若训练集某样本的标签决定区间 $[t_{i,0}, t_{i,1}]$ 与测试集区间 $[t_{\text{test},0}, t_{\text{test},1}]$ 存在任何交集，必须将该训练样本剔除。
2. **Embargo（禁运期）**：在测试集结束时间 $t_{\text{test},1}$ 之后紧接着划出一段禁运隔离区（如总样本的 $1\%–5\%$ 或 $\ge 2 \times \text{Max Holding Period}$），防止测试期尾部的自相关特征泄漏进紧随其后的训练窗。
3. **Combinatorial Paths（组合路径生成）**：将时间轴均分为 $N$ 组，每次选 $k$ 组作测试集、其余 $N-k$ 组经 Purging/Embargo 后作训练集，共产生 $\binom{N}{k}$ 次分割；每个测试块被覆盖 $\phi = \frac{k}{N}\binom{N}{k}$ 次，从而拼接出 $\phi$ 条完整的样本外历史净值曲线。

---

## 4. 实战落地建议

- **小样本 / 强规则策略**：优先用 **Rolling WFO** + 参数高原热力图，直观检查策略在各历史年份的稳健性。
- **ML 因子 / 多参数策略**：必须采用 **Purged K-Fold** 或 **CPCV**（如 `N=10, k=2` 生成 45 次分割、9 条完整 OOS 路径），计算 **PBO（Probability of Backtest Overfitting）** 与样本外夏普中位数。
- **代码实现要点**：绝不跨分割边界做全局标准化（Z-Score / MinMax / PCA 必须在每个训练折内独立 `fit`，再 `transform` 测试折）。
- **分段拼接不得清零状态**：对网格、移动止损、挂单队列等路径依赖策略，若每折重置持仓、挂单、权益与峰值，会**系统性截断跨折回撤；收益方向取决于路径与策略类型**（下跌段重置网格起点可能抬高收益，而趋势策略在边界强平反而可能降低收益），成交笔数通常也会增加；必须热启动结转状态，或明确声明重置口径并同时报告成交笔数与全路径 MDD。详见[回测引擎真实度 6 大通用失真陷阱与网格 / DCA 专属幻觉修复准则](backtest-engine-realism-pitfalls.md)。

---

## 5. True Backtesting：对称化 + 只写协议（practitioner）

Carver 把过拟合来源拆成显式、隐性与默会三层（定义见 [True Backtesting 与组合估计](true-backtesting-and-portfolio-estimation.md)），并给出 WFO/CPCV 之外的一套从业者协议（作者自述口径，非同行评审）：

- **对称回测**：在每个滚动窗口内，若某规则变体扣成本前 P&L 为负，就翻转其预测方向；再做非负权重 MVO，最后把被翻转过的权重乘回 $-1$。这样“只往有利方向挑规则”的**默会拟合（tacit）** 被压掉，但会引入大量亏损变体、拖长学习期。
- **只写不删（write-only）**：回测里只新增规则、不因业绩差而删除规则，好坏只通过权重表达，避免“看到结果再杀规则”。
- **SP500 示例**：EWMAC 取 $X,Y\in\{2,4,8,16,32,64,128,256\}$ 且 $Y>X$ 共 28 组配对，最终有 8 组权重为负；Carry 最终权重约 6%，按协议保留而非剔除。
- **用途边界**：True Backtest 只给“过去真实可实现业绩”和“当前最终权重下的期望最优策略”；最优杠杆、可支付交易成本的 P&L 与预期回撤必须取自 True Backtest，绝不得取自样本内回测；换手率、收益偏度等行为特征需另跑固定最终权重的样本内回测，但那次回测不能当作业绩评价。

## 失效方式与常见陷阱

- **忽略持仓周期设 Embargo**：只按 1 根 K 线做 purge，但策略持仓长达 20 根 K 线，标签尾部依然泄漏。
- **在 WFO 中“事后选最佳窗口长度”**：反复调整 `W_train / W_test` 直到样本外曲线好看，实质上把 WFO 本身变成了更高一层的过拟合。
- **特征工程提前泄露**：在切分前对全序列计算分数阶差分截断阈值或去极值分位数，破坏了样本外独立性。

---

## 关联卡片

- [6 层反过拟合统计审计框架](overfitting-six-layer-audit.md)
- [12 个回测陷阱](twelve-backtest-pitfalls.md)
- [蒙特卡洛路径重排与白氏现实检验](monte-carlo-and-permutation-tests.md)
- [回测发车前检查清单](preflight-checklist.md)
- [True Backtesting 与组合估计：对称、只写、输入收缩、池化与成本](true-backtesting-and-portfolio-estimation.md)
- [回测引擎真实度 6 大通用失真陷阱与网格 / DCA 专属幻觉修复准则](backtest-engine-realism-pitfalls.md)
