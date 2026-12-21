---
id: case-anomaly-replication-in-china-a-shares
title: "案例拆解：A 股异象复现——469 个异象在市值加权下 83%–87% 不显著与 CH-3 / CH-4 定价"
domain: 07-postmortems-cases
subdomain: academic-audit
kind: case-study
markets: [equities, china-a]
tags: [anomalies, replication, china-a-shares, ch-3, ch-4, q-factor, size, value, breakpoints, multiple-testing]
evidence: peer-reviewed
sources:
  - "Li, Z., Liu, L. X., Liu, X. & Wei, K. C. J. (2024). Replicating and Digesting Anomalies in the Chinese A-Share Market. Management Science, 70(8), 5066–5090. DOI: 10.1287/mnsc.2023.4904（实证数字取自 SSRN 4365416 版摘要）"
  - "Liu, J., Stambaugh, R. F. & Yuan, Y. (2019). Size and Value in China. Journal of Financial Economics, 134(1), 48–69. DOI: 10.1016/j.jfineco.2019.03.008"
  - "Hou, Xue & Zhang q-factor 模型（书目经 Li et al. 2024 转引，未独立核验卷期）"
updated: 2026-12-11
summary: "Li et al. (2024) 在主板断点 + 市值加权下复现 469 个 A 股异象，83%–87% 不显著；等权加全 A 断点的显著性来自被过度加权的微盘股；CH-3、CH-4 与 q-factor 定价最优。"
---

# 案例拆解：A 股异象复现——469 个异象在市值加权下 83%–87% 不显著与 CH-3 / CH-4 定价

> **核心判断**：把美股文献里的异象搬到 A 股，结论高度依赖两个看似技术性的选择——**分组断点用主板还是全 A 股**、**组合用市值加权还是等权**。Li et al. (2024) 在主板断点 + 市值加权口径下复现 469 个异象，原始价差 83.37%、CAPM 84.22%、Fama-French 三因子 86.99% 不显著；换成全 A 断点 + 等权，显著性靠的是过度加权微盘股，容量有限。A 股的"规模"与"价值"要按 CH-3 的构造理解：剔除最小 30% 的壳股，价值用 E/P 而不是 B/M。

---

## 1. 两篇论文与关键数据

| 研究 | 出处 | 设计 | 关键结果 |
| :--- | :--- | :--- | :--- |
| Li, Liu, Liu & Wei (2024) | *Management Science* 70(8): 5066–5090 | 在中国 A 股市场复现并消化 469 个异象 | 主板断点 + 市值加权：原始价差 83.37%、CAPM 84.22%、FF3 86.99% 不显著；全 A 断点 + 等权过度加权微盘、容量有限；CH-3 / CH-4 / q-factor 定价最优，q-factor 在 2007 年后最优 |
| Liu, Stambaugh & Yuan (2019) | *Journal of Financial Economics* 134(1): 48–69 | 构造中国版规模与价值因子 | 规模因子剔除最小 30% 的股票（壳价值污染）；价值因子用 E/P，优于 B/M |

两篇论文的关系是"基准"与"复核"：LSY (2019) 给出 A 股的规模与价值该怎么定义，Li et al. (2024) 用这套定义去检验几百个已发表异象在 A 股是否还成立。

---

## 2. 为什么断点与加权方式决定结论

多空组合的构造要先把股票按因子值分组，分组要用分位数断点：

- **断点样本**：用全部 A 股的分位数做断点时，数量庞大的微盘股把低分位组填满；用主板股票做断点（CH-3 的做法），壳价值最浓的微盘股被排除在分组之外。
- **加权方式**：等权让每只微盘股权重相同，微盘组收益被最小市值的股票主导；市值加权后，微盘股对组合收益的贡献按市值缩放。
- **结果**：等权 + 全 A 断点下"显著"的异象，很多在主板断点 + 市值加权下消失——显著性的来源不是可交易的 Alpha，而是微盘股的壳价值与投机性溢价；这类组合的容量受微盘股成交额限制。

直观理解容量差异：同样一笔资金，在主板大盘股里微不足道，在微盘组里却可能超过单日成交额的可观比例。回测里的参与率上限写法见[A 股回测撮合真实度卡](../03-backtesting-validation/ashare-backtest-fill-realism-and-frictions.md)。

---

## 3. CH-3、CH-4 与 q-factor：用哪个模型判断"是不是 Alpha"

| 模型 | 因子构成 | 在 A 股的使用要点 |
| :--- | :--- | :--- |
| CAPM / FF3 | 市场；市场 + SMB + HML（B/M） | 照搬到 A 股会把壳价值溢价与 E/P 价值效应留在残差里，被误读为 Alpha |
| CH-3 | 市场 + 规模（剔除最小 30%）+ 价值（E/P） | A 股因子研究的基础基准；规模因子不包含壳价值最浓的微盘股 |
| CH-4 | CH-3 的四因子扩展（第四个因子的构造以 Li et al. 2024 所用设定与原文献为准） | 与 CH-3 同属定价表现最好的一组模型 |
| q-factor | 市场 + 规模 + 投资 + 盈利（ROE） | 2007 年后子样本定价最优；检验 2007 年后的 A 股异象应同时报告 q-factor 调整后的结果 |

"定价最优"的含义是：被检验的异象在该模型的定价误差下最不显著。同一个多空组合，用 CAPM 判断是"显著 Alpha"，用 CH-3 判断可能只是规模与价值的组合暴露。

---

## 4. 对 A 股因子研究的硬约束

1. **默认口径**：A 股截面研究的默认设置应是主板断点 + 市值加权；等权 + 全 A 断点的结果只能作为"微盘效应"的对照，不能直接当策略结论。
2. **规模与价值的定义**：规模因子剔除最小 30%，价值用 E/P；用 B/M 构造的 A 股价值组合会把盈利质量差异混进来。
3. **多重检验**：469 个异象在 5% 水平下纯凭运气就有约 23 个显著；判断一个"新因子"是否成立，先看它在 CH-3 / CH-4 / q-factor 下是否仍显著，再按试验次数校正（见[交易者的统计学](../01-foundations/statistics.md)）。
4. **显著性与可交易分开**：学术口径是月度、市值加权、多空组合；实际交易受 T+1、涨跌停、融券约束与成本影响，净收益要另行验证。
5. **动量类信号不预设结论**：A 股价格动量是否失效取决于断点与加权口径；按上述口径复核之前，既不要假设美股结论可以直接迁移，也不要假设它一定失效。

---

## 失效方式与反面证据

- **不显著不等于没有结构性收益**：主板断点 + 市值加权回答的是"大中盘、可容量化的多空组合有没有溢价"；小资金在微盘股中的收益与此不矛盾，但受成交额、退出流动性与壳价值政策变化约束（微盘流动性的极端情形见[中国量化策略图谱卡](../02-strategies/equities/china-quant-strategy-landscape-and-industry-evolution.md)）。
- **壳价值随制度变化**：剔除最小 30% 的理由是壳价值，而壳价值取决于 IPO 与借壳制度；制度变化后这个处理可能过严或过松。
- **2007 年前后的机制差异**：q-factor 在 2007 年后定价最优，说明子样本结论不能简单外推到全样本或更早年代。
- **单一异象卡不能直接迁移**：本库其他异象卡的结论迁移到 A 股之前，先按本卡口径复核，例如[押注低贝塔（BAB）](../02-strategies/equities/betting-against-beta.md)。
- **本卡边界**：CH-4 第四因子的构造细节、q-factor 原始书目（经 Li et al. 转引）未独立核验；单个异象在 A 股的逐项复现结果未取得，不写入。

---

## 关联卡片

- [横截面动量](../02-strategies/equities/cross-sectional-momentum.md)
- [价值（账面市值比）](../02-strategies/equities/value-book-to-market.md)
- [残差动量](../02-strategies/equities/residual-momentum.md)
- [Barra/Toraniko 多因子风险模型：风格因子与中性化](../09-indicators-factors/barra-style-factors.md)
- [因子预处理、再标准化与中性化流水线](../09-indicators-factors/factor-preprocessing-neutralization-and-composite-pipeline.md)
- [交易者的统计学](../01-foundations/statistics.md)
- [6 层反过拟合与跨标的零重调审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
- [A 股回测撮合真实度：T+1、分板涨跌停、集合竞价不可撤、填充 K 线与法定费率](../03-backtesting-validation/ashare-backtest-fill-realism-and-frictions.md)
- [中国量化策略图谱：指增、中性、CTA、执行算法与 2024 年一季度微盘 / DMA 流动性危机](../02-strategies/equities/china-quant-strategy-landscape-and-industry-evolution.md)
- [案例尸检：2007 年 8 月量化地震（拥挤多因子策略的连环去杠杆踩踏）](case-quant-quake-2007.md)
- [A 股涨停磁吸、封板排队逆向选择与龙虎榜披露](../04-execution-microstructure/ashare-limit-up-magnet-effect-queue-and-dragon-tiger.md)
- [A 股北向资金与两融因子的 2024 披露断档、做空约束八步收紧与因子退役](../09-indicators-factors/ashare-northbound-margin-factors-and-2024-regime-breaks.md)
- [A 股 PIT 慢变量与股票池状态表：申万 2021 切换、法定披露期限、指数调样与 PE 负值](../03-backtesting-validation/ashare-pit-slow-variables-industry-and-universe-pitfalls.md)
- [横截面因子检验：分层组合排序、Fama-MacBeth 两步回归与 Shanken 修正](../01-foundations/cross-sectional-factor-testing-quantile-sort-and-fama-macbeth.md)
- [面板标准误：Petersen 误差结构、双向聚类与 Driscoll-Kraay 时空 HAC](../01-foundations/panel-standard-errors-clustering-and-driscoll-kraay.md)
