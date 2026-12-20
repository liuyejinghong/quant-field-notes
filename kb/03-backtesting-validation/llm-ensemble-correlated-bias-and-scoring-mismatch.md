---
id: bt-llm-ensemble-correlated-bias-scoring-mismatch
title: "相关陪审团与打分撕裂：Unanimously Bullish 的 LLM 交易信号审计"
domain: 03-backtesting-validation
subdomain: llm-validation
kind: pitfall
markets: [equities]
tags: [llm-ensemble, correlated-bias, effective-votes, per-call-scoring, dollar-portfolio, deflated-sharpe, survivorship-bias, price-alignment]
evidence: empirical
sources:
  - "Qiyu Zhang (2026), Unanimously Bullish: Correlated Bias Among Independent LLM Trading Signals, and Why Per-Call and Portfolio Scoring Disagree, arXiv:2611.38503v1, submitted 2026-11-28, https://arxiv.org/html/2611.38503v1"
  - "Bailey, D. H., & López de Prado, M. (2014), The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting, and Non-Normality, Journal of Portfolio Management 40(5), 94-107"
updated: 2026-12-20
summary: "多家 LLM 独立调用不等于独立陪审团：错误相关 rho=0.96 时三票有效票数仅 1.03；同一份信号在逐次打分与美元组合打分下 Beta、Alpha 与显著性可以完全撕裂。"
---

# 相关陪审团与打分撕裂：Unanimously Bullish 的 LLM 交易信号审计

> **核心判断**：让多个 LLM 零通信独立投票，并不会自动得到独立陪审团。Unanimously Bullish 的实盘账本显示三家 LLM 的错误相关高达 $\rho=0.96$，三票的有效独立票数只有 $n_{\text{eff}}=3/(1+2\rho)\approx1.03$；更关键的是，同一批信号在 **Per-Call Scoring** 与 **Dollar-Portfolio Scoring** 下给出方向相反的画像（Beta 0.69 vs 1.63），前者受“Sell 记负 Beta”的打分口径伪影污染，后者则被两只股票贡献超过净利 100% 的集中度主导。

## 1. 数据、来源与样本内边界

- **论文**：Qiyu Zhang (2026), *Unanimously Bullish: Correlated Bias Among Independent LLM Trading Signals, and Why Per-Call and Portfolio Scoring Disagree*, `arXiv:2611.38503v1`，2026-11-28 提交。
- **样本**：24 只美股大盘股的实盘账本，2026-02-17 至 2026-11-24，共 194 个交易日，基准为 NDX。
- **六个信号源**：Claude / Gemini / DeepSeek / Me / GT-2 / Me2；其中 Me2 在 184/194 个交易日持有仓位。
- **样本内规则**：规则本身是在同一段数据上开发的，因此**所有结果都是样本内**，不能当样本外 Alpha。
- **未披露与偏差**：Claude / Gemini / DeepSeek 的具体模型快照版本、温度与 Prompt 未披露；股票池不是无幸存者偏差的；样本只覆盖单一美股科技股市场与单一 2026 下跌周期。
- **价格对齐约定**：论文账本约定入场价取调用时已知的上一交易日收盘，因此日期为 $d$ 的账本价格等于**前一交易日收盘价**；把账本价格整体后移 1 个交易日后 NVDA 有 86% 的交易日精确匹配，且回归两侧使用同一滞后（详见第 4 节）。

## 2. 相关陪审团：$n_{\text{eff}}$、Prop.1 与 Prop.2

三家 LLM 在零通信下对同一股票同时给出判断时（平静/跌后定义为 NDX 过去 20 行收益非负/为负）：

- **全部三票事件（三家同时调用）**：平静期 All-Buy 占 97.0%（All-Sell 1.0%），跌后 All-Buy 占 95.6%（All-Sell 2.9%）；
- **条件在三家一致事件上**：All-Buy 占比分别为 99.0%（97.0/98.0）与 97.1%（95.6/98.5）；
- **两两错误相关**：整体 $\rho=0.96$（平静期 0.97、跌后 0.98 为正文取值；按 Table IV 三对均值约 0.973）。

### 2.1 有效独立票数

若把三票的等权相关近似为 $\rho$，论文 Eq.(1) 的 design-effect 计数给出有效票数：

$$n_{\text{eff}} = \frac{3}{1 + 2\rho}$$

代入 $\rho=0.96$：

$$n_{\text{eff}} = \frac{3}{1 + 2\times0.96} = \frac{3}{2.92} \approx 1.03$$

也就是说，三家异构 LLM 的“多数投票”在统计上几乎等价于 **1 票**，而不是 3 票。

### 2.2 Proposition 1：Beta 混合多数投票 $M(\rho)$

设单票正确率为 $p$，三票错误相关为 $\rho$，论文 Proposition 1 给出多数投票正确率闭式：

$$M(\rho) = \frac{p\bigl(p+\rho(1-p)\bigr)\bigl(3-2p+\rho(2p-1)\bigr)}{1+\rho}$$

其边界行为：

- $\rho=0$（独立）：$M(0)=3p^2-2p^3$；
- $\rho=1$（完全同质）：$M(1)=p$；
- 对 $\rho$ 严格递减（仅在 $1/2 < p < 1$ 时成立；$p < 1/2$ 时递增）。

代入 $p=0.601$：

- 独立理论 $M(0)=3\times0.601^2-2\times0.601^3\approx64.94\%$；
- 实测多数投票正确率为 **59.9%**；
- $\rho=0.96$ 时闭式给出 $M(0.96)\approx60.10\%$，与实测 59.9% 基本吻合，而远低于独立假设的 64.9%。

### 2.3 Proposition 2：共同看多偏置 $b\to\infty$ 极限

Proposition 2 为说明性极限命题：论文给出共同看多偏置 $b$ 的极限，当 $b\to\infty$ 时，三票 **All-Buy 的概率趋近 1**，而**条件正确率趋近基准率**。换言之，看似一致的“全票看多”可能只是共同偏置把所有信号推成同一方向，并没有带来选股能力。论文报告 All-Buy 相对基准率有 +8.6 / +7.0 个百分点的表观超额（未做暴露调整），不能直接当作可交易 Alpha。

### 2.4 三家 LLM 的 Sell 占比

| 模型 | Sell 次数 / 总调用 | 占比 |
| :--- | :---: | :---: |
| Claude | 20 / 1109 | 1.8% |
| Gemini | 58 / 685 | 8.5% |
| DeepSeek | 205 / 746 | 27.5% |

DeepSeek 的 Sell 占比明显更高，但这是描述性统计；后续“简化 DeepSeek 退出规则”虽给出较高 DSR，却属于在至少 8 个变体中尝试后的结果，**不能把 Sell 占比本身当作已证实的择时信号**。

## 3. 核心对比：Per-Call Scoring vs Dollar-Portfolio Scoring

同一批信号换一个打分口径，结论可以完全相反：

| 维度 | Per-Call Scoring | Dollar-Portfolio Scoring |
| :--- | :--- | :--- |
| **Beta** | 0.69 | 1.63 |
| **Beta 解释** | Sell 调用按负 Beta 计入，是**打分口径伪影**，不是防御性暴露 | 美元组合的真实市场暴露更高 |
| **Alpha** | 逐次 Alpha 区间依赖方法：block bootstrap 含 0，Newey-West 不含 0 | +51%/年（$t=+2.00$，未做 DSR 折减） |
| **退出信号** | 与同日随机退出不可区分（$p=0.16$） | 同一退出规则在组合层面同样受质疑 |
| **盈利集中度** | 不体现资金权重 | 持有期盈亏 +4.99M 美元（买入额 36.0M）；MU +2.74M、AMD +2.50M，其余标的合计 -0.24M |
| **剔除 MU+AMD** | — | 组合 Alpha 变为 -8%/年（$t=-0.48$） |
| **风险因子** | — | FF5+Mom Alpha -0.67%/20 日，95% CI $[-4.44,+3.09]$（因子数据止于 2026-09-30，不含 10–11 月下跌） |
| **20 bps 往返成本** | — | Me2 平均带符号收益 +5.76%→+5.56%；GT-2 +8.06%→+7.86%，均不改符号 |
| **多重检验** | — | 简化 DeepSeek 退出规则每手 Sharpe 0.42（86 手）；DSR 在 $N=8/20/50$ 变体下为 1.000 / 0.994 / 0.951（至少尝试过 8 个变体） |
| **Table XVI 信号日收盘入场** | Me2 逐次 Beta 0.84；Alpha +4.51% $[-0.17,+6.10]$（原 0.69 / +4.90% $[-0.84,+6.13]$） | — |

DSR 的三条前提/限制：$\sigma_{\text{SR}}$ 仅由 7 个退出变体近似；各手在时间与标的上重叠，故有效独立样本 $<86$；结果依赖正偏。placebo 入场检验全样本 $p=0.010$、holdout $p=0.28$。

关键算术对照：MU +2.74M 与 AMD +2.50M 合计 **5.24M**，其余所有标的合计 **-0.24M**，$5.24 + (-0.24) = 5.00M$；与论文报告持有期总盈亏 +4.99M 差 0.01M，来自分项四舍五入。也就是说，两只股票的盈利贡献超过净利的 100%；剔除 MU 与 AMD 后，组合 Alpha 直接从 +51%/年翻成 -8%/年（$t=-0.48$）。

另外注意：

- **Per-Call 的 Beta 0.69 不是防御性暴露**：Sell 调用以负 Beta 计入，机械地拉低了平均 Beta；把它解读为“低 Beta 防御策略”是打分口径伪影。改用 Table XVI 的信号日收盘入场后，Me2 逐次 Beta 为 0.84、Alpha 为 +4.51% $[-0.17,+6.10]$（原 0.69 / +4.90% $[-0.84,+6.13]$），仍非防御暴露。
- **$+51\%$/年 $t=+2.00$ 未做多重检验折减**：论文明确说该数字未做 DSR 折减；简化 DeepSeek 退出规则的高 DSR 也只对应“每手 Sharpe 0.42”与 86 手样本，且是在至少 8 个变体中挑选出来的。
- **20 bps 成本不改符号**不等于策略稳健：成本只是把 +5.76% 降到 +5.56%，但盈利集中度、样本内规则、价格滞后与幸存者偏差都还在。

## 4. 独立价格对齐审计

论文用独立行情核对账本价格，发现账本中日期为 $d$ 的价格实际是**上一交易日收盘价**：

- 将账本价格整体后移 1 个交易日后，NVDA 有 **86%** 的交易日精确匹配；
- 2026-10-07 至 2026-11-20 期间，NVDA 实际跌幅 **-47.1%**，账本同一日期窗口记录 **-39.0%**；这是窗口两端错开 1 个交易日的端点效应，属于同日期区间跌幅口径差异，而非稳定的低估比例；
- 同期 NDX 实际 **-19.7%**，账本记录 **-15.1%**，同样受两端错位 1 天的端点效应影响；
- 股票池本身不是无幸存者偏差的，退市/弱势股票可能缺席。

账本价格滞后 1 交易日是论文账本约定（入场价取调用时已知的上一交易日收盘），回归两侧使用同一滞后；同日期区间的跌幅口径差异（`-47.1%` vs `-39.0%`）来自端点错位，需统一价格对齐约定后再比较收益、Beta 与回撤。

## 5. 失效方式与边界

1. **把 Me2 写成可盈利策略**：全部结果样本内，规则在同一段数据上开发；只有 24 只美股大盘股、单一 2026 下跌周期；股票池有幸存者偏差；模型快照与 Prompt 未披露。+51%/年 $t=+2.00$ 未折减且高度依赖 MU/AMD 两只股票，这些结果不足以支持实盘可持续 Alpha 的结论。
2. **把 Beta 0.69 当防御暴露**：Per-Call 口径把 Sell 记为负 Beta，是打分口径伪影；同一策略按美元组合计 Beta 为 1.63，且集中在高波动科技股。
3. **把 DeepSeek Sell 占比当已证实择时信号**：Sell 占比只是描述性统计；退出信号与同日随机退出不可区分（$p=0.16$）；简化退出规则虽给出 1.000/0.994/0.951 的 DSR，但属于至少 8 个变体中的事后选择。
4. **忽略打分口径撕裂**：Per-Call Alpha 的 block bootstrap 区间含 0 而 Newey-West 不含 0；美元组合 Alpha 的 $t=+2.00$ 未折减；FF5+Mom Alpha 为 -0.67%/20 日且 CI $[-4.44,+3.09]$。换口径就换结论，不能只挑有利口径。
5. **忽略盈利集中度**：MU + AMD 合计 5.24M 超过净利 100%，剔除后 Alpha 转 -8%/年；不检查集中度的组合收益没有统计意义。
6. **忽略价格滞后与幸存者偏差**：账本价格滞后 1 交易日（论文账本约定，入场价取调用时已知的上一交易日收盘，回归两侧同滞后），同日期区间 `-47.1%` vs `-39.0%` 是端点错位导致的口径差异，需统一价格对齐约定；股票池非无幸存者偏差，不能把结果外推到全市场。
7. **把 $\rho=0.96$ 泛化到其他资产**：相关陪审团结论建立在单一市场、单一模型组合与未披露 Prompt/快照上；换模型版本、资产或时期未必保持同样相关结构。
8. **把 20 bps 成本测试当护身符**：成本只把 +5.76% 变 +5.56%、+8.06% 变 +7.86%，不解决样本内、集中度、显著性折减与价格对齐问题。

## 关联卡片

- [6 层反过拟合与跨标的零重调审计框架](overfitting-six-layer-audit.md)
- [LLM 回测的时间污染：参数记忆、匿名化失真与双时态知识图谱 PIT 评估](llm-backtest-temporal-contamination-and-pit-evaluation.md)
- [回测核心评估指标体系与解读陷阱](backtest-metrics.md)
- [Multi-Agent LLM 交易框架：TradingAgents 与 FinRobot 的架构边界与回测口径](../06-research-systems/multi-agent-llm-trading-frameworks-tradingagents-finrobot.md)
- [PEG-Bench 审计：预测排名、扣费后行动映射与代理分数边界](peg-bench-forecast-to-action-ranking-audit.md)
- [交易者的统计学](../01-foundations/statistics.md)
