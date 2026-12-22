---
id: strat-ivol-size-decomposition-and-borrow-costs
title: "特质波动率异象的市值分层与借券成本：溢价集中在微盘空头，成本与借券费吃光净收益"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, ivol, idiosyncratic-volatility, microcap, borrow-cost, transaction-cost, liquidity, size]
evidence: empirical
sources:
  - "Noax Capital (2026-12-04). *The idiosyncratic volatility puzzle lives in small stocks.* https://www.noaxcapital.com/research/ivol-across-size（2026-12-22 读原文核验；JKP Global Factor Data 美国 CRSP/Compustat 1966–2025）"
  - "Ang, A., Hodrick, R. J., Xing, Y. & Zhang, X. (2006). *The Cross-Section of Volatility and Expected Returns.* Journal of Finance, 61(1), 259–299."
  - "Stambaugh, R. F., Yu, Y. & Yuan, Y. (2015). *Arbitrage Asymmetry and the Idiosyncratic Volatility Puzzle.* Journal of Finance, 70(5), 1903–1948.（经 Noax 原文参考文献转引）"
  - "Corwin, S. A. & Schultz, P. (2012). *A Simple Way to Estimate Bid-Ask Spreads from Daily High and Low Prices.* Journal of Finance, 67(2), 719–760."
  - "Muravyev, D., Pearson, N. D. & Pollet, J. M. (2025). *Anomalies and Their Short-Sale Costs.* Journal of Finance, 80, 3639–3694."
  - "D'Avolio, G. (2002). *The Market for Borrowing Stock.* Journal of Financial Economics, 66, 271–306."
  - "Novy-Marx, R. & Velikov, M. (2016). *A Taxonomy of Anomalies and Their Trading Costs.* Review of Financial Studies, 29(1), 104–147."
updated: 2026-12-22
summary: "IVOL 异象按 NYSE 市值四组拆开后集中在微盘：微盘低减高年化 19.6%、SR 0.92，small 9.8% 亦显著，mega 仅 1.3%；18.3pp 差距中 13.8pp 来自高波股跑输本组；半价差成本使四组转负，慢信号微盘扣费剩 7.8% 再被 7.8% 借券费归零。"
---

# 特质波动率异象的市值分层与借券成本：溢价集中在微盘空头，成本与借券费吃光净收益

> **核心判断**：Ang–Hodrick–Xing–Zhang（2006）的特质波动率异象不是全市场可交易溢价。按 NYSE 市值断点拆成四组后，mega cap 组几乎为零（年化 1.3%、SR 0.08），小盘与微盘才是主战场（9.8% / 19.6%，微盘 SR 0.92）；而这部分收益主要来自高波动股票跑输本组、且集中在最难做空、借券费最贵、价差最宽的微盘空头腿——半价差成本与借券费足以把慢信号微盘净收益打到零。

## 1. 核心机制：为什么溢价集中在微盘空头

- **原始发现**：Ang et al. (2006) 用过去 1 个月日收益对 Fama–French 三因子回归的残差波动（IVOL）排序，1963–2000 年高 IVOL 组比低 IVOL 组每月少赚 1.06%。
- **套利不对称**：Stambaugh, Yu & Yuan (2015) 指出高估比低估更难被套利——买入被低估的股票容易，做空被高估的股票难；高波动股被高估后，错误定价在空头约束最强的微盘持续更久，平均表现为高波动股跑输。
- **分层后的结构**：Noax 研究短文（博文，非同行评审）复现发现，全市场混合排序掩盖了市值异质性；把股票按 NYSE 断点分成 mega / large / small / micro 四组并在组内做“最平静五分位 − 最高波动五分位”，收益差距主要集中在微盘的高波动腿（small 组也显著）。

## 2. 数据与方法

- **数据**：JKP Global Factor Data（美国 CRSP + Compustat），1966–2025，月度再平衡。
- **IVOL**：过去 1 个月日收益对 Fama–French 三因子回归的残差波动；慢信号版本使用过去 252 个交易日市场模型残差。
- **市值分组（NYSE 断点）**：mega 为 NYSE 市值 80 分位以上，large 为 50–80，small 为 20–50，micro 为 1–20；剔除 1 分位以下与股价低于 \$1 的股票。
- **组合**：组内按 IVOL 分五分位，做多最平静五分位、做空最高波动五分位，价值加权；同时把每条腿与所属市值组的价值加权收益比较。
- **交易成本**：用 Corwin–Schultz (2012) 日高-低估计价差，每月按权重变化 × 半价差计费；借券费不计入净收益数字。

## 3. 实证结果

**全市场复现**：

| 样本期 | 高减低月收益差 | t 值 |
| :--- | :--- | :--- |
| 1966–2000 | −1.13%/月（原文 −1.06%） | −3.5 |
| 2001–2025 | −0.48%/月 | −1.1（不显著） |

**按市值组拆解（1966–2025，年化）**：

| 市值组 | 低减高年化 | t 值 | Sharpe | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| mega | 1.3% | 0.6 | 0.08 | 复利后约等于起点 |
| large | 4.5% | 1.7 | — | 不显著 |
| small | 9.8% | 3.6 | — | 显著 |
| micro | 19.6% | 7.2 | 0.92 | 复利 18.7%/年 |

- 2001–2025 年模式不变但更弱：micro 仍 13.6%/年（t=2.9），其余三组与零无显著差异。
- **哪条腿在工作**：最平静组相对本组仅高 0.5%（mega）到 5.0%（micro）；最高波动组跑输本组 0.8%（mega）、4.0%（large）、7.4%（small）、14.6%（micro）。微盘与 mega 的 18.3pp 差距中，13.8pp（约四分之三）来自高波动股票。

**成本与借券**：

| 项目 | 数值 |
| :--- | :--- |
| 1 个月信号：单腿月换手 | 50%–65% |
| 半价差成本（年化） | 7.8%（mega）–23.2%（micro） |
| 扣交易成本后四组 Sharpe | −0.41 到 −0.17（全部亏钱） |
| 慢信号（252 日）：单腿月换手 | 8%–19% |
| 慢信号毛收益（年化） | 0.2%（mega）–14.8%（micro） |
| 慢信号扣费后 micro | 7.8%/年，Sharpe 0.31（t=2.4）；small 3.7%；large/mega 接近零 |
| 慢信号微盘空头腿低价占比 | 56% 低于 \$5（均值） |
| D'Avolio (2002)：低于 \$5 的股票 | 约 1/3 从未被借出或做空；稀缺券平均借券费 4.7%/年 |
| 借券费压力测试 | 微盘空头腿 7.8%/年借券费即可把慢信号净收益打到零（空头名义 = 100% 资金口径） |

## 4. 数值算例（Check 0）

```python
# 1) 微盘 vs mega 的收益差拆解
micro, mega = 19.6, 1.3
gap = micro - mega                     # 18.3 pp
vol_leg = 14.6 - 0.8                   # 高波动腿相对本组的超额差
print(round(gap, 1), round(vol_leg, 1), round(vol_leg / gap, 3))  # 18.3 13.8 0.754
# 2) 慢信号微盘：毛收益 14.8% - 交易成本 ≈ 7.8%（隐含成本 7.0%），再扣 7.8% 借券费
print(round(14.8 - 7.0, 1), round(14.8 - 7.0 - 7.8, 1))            # 7.8 0.0
# 3) 全市场复现：月收益差年化粗算
print(round(1.13 * 12, 2), round(0.48 * 12, 2))                    # 13.56 5.76
```

微盘与 mega 的 18.3pp 差距中 13.8pp（75.4%）来自高波动腿；慢信号微盘扣 7.0% 交易成本后剩 7.8%，再扣 7.8% 借券费归零。

## 5. 失效边界与风险

1. **价差估计粗糙**：Corwin–Schultz 的日高-低价差估计对最大市值股票可能偏高，mega 组的净收益数字可能偏低；但它不改变微盘成本吞噬收益的结论。
2. **未计入借券费与做空限制**：文中所有净收益数字都没有借券费，也没有可借券数量约束；微盘空头腿 56% 的股票低于 \$5，正是最难借券的群体。7.8%/年借券费压力测试按“空头名义 = 100% 资金”口径计算。
3. **多空实现依赖空头端**：收益主要来自做空高波动微盘股；在禁止裸卖空、券源稀缺或召回风险高的市场/账户，该策略无法落地。
4. **样本与定义边界**：仅美国股票、1966–2025；只讨论 IVOL，不涉及总波动率或 Beta 的低波策略；慢信号（252 日残差）是对原始 1 个月信号的改造，换手下降但预测力也减弱。
5. **与其他文献的一致性**：Novy-Marx & Velikov (2016) 对标准版本给出 0.63%/月毛收益、0.11%/月扣费后；Muravyev, Pearson & Pollet (2025) 发现 162 个已发表异象的平均多空收益在扣除借券费后消失，与 Noax 短文结论一致。
6. **来源性质**：核心复现来自 Noax Capital（2026-12-04）研究博文（非同行评审），未附可复现代码；数字与 Ang et al. (2006)、D'Avolio (2002) 等原始文献一致，但扣费后结论需独立复现。

## 关联卡片

- [低波动异象](low-volatility.md)
- [财报输入波动率（Fundamental Volatility）](fundamental-volatility.md)
- [股票市场中性（EMN）：因子中性化与特质波动率定仓](market-neutral-factor-neutralization-and-idiosyncratic-sizing.md)
- [规模（小盘股溢价）](size-small-caps.md)
- [横截面因子检验：分层组合排序、Fama-MacBeth 与 Shanken 修正](../../01-foundations/cross-sectional-factor-testing-quantile-sort-and-fama-macbeth.md)
