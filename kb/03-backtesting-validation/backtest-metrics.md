---
id: bt-backtest-metrics
title: "回测核心评估指标体系与解读陷阱"
domain: 03-backtesting-validation
subdomain: metrics
kind: concept
markets: [multi-asset, equities, futures, crypto-perp]
tags: [backtesting, validation, sharpe-ratio, calmar, drawdown, t-statistic, turnover]
evidence: practitioner
sources:
  - "Bailey, D. H. & López de Prado, M. (2014), The Deflated Sharpe Ratio"
  - "Harvey, C. R., Liu, Y., & Zhu, H. (2016), ... and the Cross-Section of Expected Returns (t-stat >= 3.0)"
  - "Based on awesome-claude-trading by @RitOnchain (CC BY 4.0, heavily restructured)"
  - "Ke Wang & Yangyang Liang (2026), PEG-Bench: Auditing Predictive Rankings Against Post-Cost Performance, arXiv:2612.23048v1"
updated: 2026-12-20
summary: "单看年化收益或毛夏普毫无意义；严谨的回测评审必须联合检验净收益/毛收益衰减、样本外留存、t 统计量、水下时间、换手摩擦与尾部偏度。"
---

# 回测核心评估指标体系与解读陷阱

> **核心判断**：没有任何单一指标能证明策略有效。高年化收益可能来自满仓杠杆，高夏普可能来自负偏态卖权或短窗口幸存，高胜率可能配着毁灭性盈亏比；回测评估必须是**风险调整收益 × 统计显著性 × 尾部痛感 × 换手容量**的四维联审。

---

## 1. 四维核心指标速查表

| 维度 | 指标 | 数学口径 | 实战判读与警戒线 |
|---|---|---|---|
| **收益与风险调整** | **CAGR（年化复利）** | $(V_T / V_0)^{1/Y} - 1$ | 忽略波动与杠杆，严禁单独拿来比较策略 |
| **收益与风险调整** | **Sharpe Ratio（夏普）** | $\frac{\mu - r_f}{\sigma} \sqrt{N_{\text{ann}}}$ | 日频/低频净值 `0.5–1.0` 属扎实，**`> 2.5` 必须优先排查前视泄露或扣费遗漏** |
| **收益与风险调整** | **Sortino Ratio（索提诺）** | $(\mu - r_f) / \sigma_{\text{down}}$ | 仅惩罚下行波动，适合右尾肥厚的趋势策略（避免惩罚暴涨波动） |
| **统计显著性** | **t-statistic** | $\approx \text{SR} \cdot \sqrt{Y}$（自相关时需 Newey-West HAC 调整） | 单策略 `< 2.0` 难拒零假设；经多轮参数搜索后门槛应升至 **`>= 3.0`**（Harvey-Liu-Zhu） |
| **统计显著性** | **DSR / PBO** | 经多重检验与偏度/峰度校正的夏普概率 | 试验池大时必须用 DSR 与 CSCV-PBO 取代原始夏普 |
| **尾部与痛感** | **Max Drawdown / 水下时间** | $\min_t (V_t / \max_{s \le t} V_s - 1)$ 与最长未创新高时长 | 实盘杀伤力往往是**水下时长 > 回撤深度**；需同时算 1 分钟盯市回撤而非仅收盘回撤 |
| **尾部与痛感** | **Calmar / ES (CVaR)** | $\text{CAGR} / \lvert\text{MDD}\rvert$；尾部 95%/99% 条件均值损失 | 偏态策略（卖波动率、套息）必须用 CVaR/偏度替代 VaR |
| **执行与容量** | **年化换手率 & 单笔净期望** | $\sum_t \lvert w_t - w_{t-1}\rvert / Y$；扣费后单笔均值（bps） | 单笔毛收益 `< 15 bps` 的策略在双倍滑点压测下极易翻负 |
| **归因拆解** | **Alpha / Beta & 集中度** | 对基准回归截距；剔除前 K 笔大单（exTopK）与 LOPO | 若剔除前 3 笔盈利单或单一年份后收益翻负，说明是孤例彩票而非可复现边际 |

---

## 2. 回测结果对照审读流程

任何策略评审表至少应并排输出 **毛收益（Gross）vs 净收益（Net）vs 2× 摩擦压测**、**发现期 vs 留出期（OOS）** 与 **等风险基准（Buy & Hold / Cash-adjusted Benchmark）**：

1. **成本敏感度**：对比 `Gross` 与 `Net` 衰减；若 `2×` 手续费/滑点下夏普掉超 50%，策略极难扛过实盘滑点漂移。
2. **样本外留存**：留出期（如最后 30% 时间或跨品种零重调）夏普与全样本差异过大时，直接触发过拟合警报。
3. **收益集中度**：检查按年拆解胜率（如 6 年中几年跑赢基准）与 `exTop3`（剔除 Top 3 交易后是否仍为正）。
4. **盈亏比与胜率联看**：盈亏平衡胜率为 $p^* = \frac{1}{1 + R}$（$R$ 为平均盈利/平均亏损）；70% 胜率配 0.3 盈亏比仍是负期望。
5. **路径共变信息**：以上四步都先把整条资金曲线压成标量再比较，丢掉了相对基准的优势在窗口内**何时出现、何时反转、对基准回撤多敏感**；需要回答这类问题时，把样本外净值切成非重叠窗口的参考相对曲线做 FoSR / SoFR 函数回归并读系数曲线的均值与 rms，见 [回测路径的函数型数据分析（FoSR / SoFR）](functional-data-analysis-backtest-paths.md)。

---

## 3. 失效方式与常见误读

- **错误年化口径虚增夏普**：对 24/7 加密货币用 $\sqrt{365}$ 还是 $\sqrt{252}$、对 1h 策略直接乘 $\sqrt{8760}$ 却忽略自相关与零仓位时段，都会严重扭曲夏普与 t-stat；推荐按**日频盯市净值**统一口径计算，并做 Newey-West HAC 修正。
- **样本数缩放代理分不是年化夏普**：PEG-Bench 的 $S=\sqrt{\min(P,N)}\,\bar{p}/s_0(p)$ 中，模拟器传入 $P=365\times86400=31{,}536{,}000$，独立 `metrics.py` 默认 $P=252\times86400=21{,}772{,}800$；但 90 天 1 秒数据的单段（日期×资产-场所）$N \le 86{,}400$、映射实验 15 天×4 条流每秒 1 窗上界 $N \le 5{,}184{,}000$，均远小于两个 $P$，因此 $\min(P,N)\equiv N$，切换 $P$ 默认值对所有已发表数字零影响。只有在 $N>P$ 的超长样本中 $P$ 才会影响分数，且此时 $S=\sqrt{N}\,\bar{p}/s_0(p)$ 本质是逐窗代理损益的 $t$ 统计量，在两种时钟下都不等于年化夏普，不能把该代理分当年化夏普或跨面板收益指标。详见 [PEG-Bench 审计](peg-bench-forecast-to-action-ranking-audit.md)。
- **把高杠杆复利总收益率当成优势**：同一策略加 5× 杠杆总收益率看似暴涨十倍，但对数风险调整收益与回撤比可能恶化；对比改进方案必须使用**等波动率或等 1m 最大回撤基准**。
- **忽略基准 Beta**：牛市多头策略夏普 1.5 若 Beta = 1.2，剥离大盘后可能 Alpha 为负。

---

## 关联卡片

- [12 个回测陷阱](twelve-backtest-pitfalls.md)
- [六层反过拟合审计框架](overfitting-six-layer-audit.md)
- [风险调整收益指标深度解析](risk-adjusted-metrics-deep-dive.md)
- [交易亏损病因体检（Trade Autopsy）](trade-loss-forensics.md)
- [PEG-Bench 审计：预测排名、扣费后行动映射与代理分数边界](peg-bench-forecast-to-action-ranking-audit.md)
- [重叠标签 IC 序列自相关、VIF 推导与 HAC 检验](../01-foundations/overlapping-horizon-ic-hac-and-hansen-hodrick.md)
- [多策略资金池复利分叉与非复利回撤口径](../05-risk-portfolio/capital-pool-compounding-and-noncompounding-drawdown.md)
- [横截面因子检验：分层组合排序、Fama-MacBeth 两步回归与 Shanken 修正](../01-foundations/cross-sectional-factor-testing-quantile-sort-and-fama-macbeth.md)
- [面板标准误：Petersen 误差结构、双向聚类与 Driscoll-Kraay 时空 HAC](../01-foundations/panel-standard-errors-clustering-and-driscoll-kraay.md)
