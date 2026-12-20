---
id: strat-cross-underlying-option-vol-premia-and-equity-option-factors
title: "跨标的与横截面期权波动率溢价：行业/油金 VRP 与个股期权因子"
domain: 02-strategies
subdomain: options-volatility
kind: strategy
markets: [options, equities, commodities]
tags: [implied-volatility, realized-volatility, vrp, cross-section, sector-etf, option-factors, oil, gold]
evidence: practitioner
sources:
  - "RobotWealth, Options Trading with Cross-Sectional Volatility Factors, https://robotwealth.com/options-trading-with-cross-sectional-volatility-factors/"
  - "RobotWealth, Beyond Stocks: The Surprising Volatility Returns of Oil and Gold, https://robotwealth.com/beyond-stocks-the-surprising-volatility-returns-of-oil-and-gold/"
  - "Ammann, Skovmand & Verhofen (2009). Implied and Realized Volatility in the Cross-Section of Equity Options. International Journal of Theoretical and Applied Finance, 12(6), 745–765, DOI 10.1142/S0219024909005440（SSRN 10.2139/ssrn.1324605）."
  - "Cao & Han (2013). Cross section of option returns and idiosyncratic stock volatility. Journal of Financial Economics, 108(1), 231–249, DOI 10.1016/j.jfineco.2012.11.010."
  - "Vasquez (2017). Equity Volatility Term Structures and the Cross Section of Option Returns. Journal of Financial and Quantitative Analysis, 52(6), 2727–2754, DOI 10.1017/S002210901700076X."
  - "Goyal & Saretto (2009). Cross-section of option returns and volatility. Journal of Financial Economics, 94(2), 310–326, DOI 10.1016/j.jfineco.2009.01.001（SSRN 工作论文 10.2139/ssrn.889947，题名 Option Returns and Volatility Mispricing）."
updated: 2026-12-20
summary: "VRP 不是常数：30 日历日 IV 与 20 交易日 RV 的对齐可能影响结论；商品 ETF 代理 VRP 较高且分布更窄，个股期权因子受保证金与中点成交明显高估。"
---

# 跨标的与横截面期权波动率溢价：行业/油金 VRP 与个股期权因子

> **核心判断**：波动率风险溢价（VRP）不是单一常数。用 ORATS 数据手工构造的相对代理显示，30 个日历日隐含波动率（IV）与 20 个交易日已实现波动率（RV）的对齐方式可能影响结论；商品 ETF（GLD/USO）的代理 VRP 均值高于多数股票行业且分布更窄，而能源与公用事业为负。个股期权横截面还可按价值、规模、特质波动、Beta 凸性、IV 期限、IV 溢价与动量波动排序，但做空保证金、点差与中点成交假设会系统性高估纸面收益。

## 测量与对齐：ORATS 例

样本取自 ORATS Core Research 数据。原文用 `iv30d` 作为隐含波动率：30 个日历日插值隐含波动率（由多个到期日插值得到）；用 `orHv20d` 作为已实现波动率：20 个交易日历史日内波动率。问题在于 IV 按日历日计，RV 按交易日计，二者必须先对齐才能比较。

原文采用的做法是：

1. 冻结 IV 与 RV 两列后去掉缺失值；补齐从起始日到结束日的完整日历日期序列，非交易日（周末/节假日）行保留为 NA；
2. 把 `Implied` 滞后 30 个日历日，再删除残留 NA。IV 是前瞻量，RV 是后顾量：20 日 RV 窗口在疫情冲击后仍会维持高位，即使 IV 已快速回落，因为高波动日需要时间滑出窗口；
3. 画散点前按每 20 行取 1 行（`row_number() %% 20 == 0`）去重叠，避免重叠窗口把同一天的波动率重复计入。

原文强调，任何 VRP 估计都取决于 IV 与 RV 的估计口径，且 VRP 无法直接观测。30 个日历日约对应 21 个交易日（原文以 $5/7 \times 30$ 近似、未考虑节假日），所以取 30 日历日 IV 对 20 交易日 RV 只是“足够接近”的近似，而非严格对齐。

## VRP 代理与行业/商品 ETF 表

定义 $\mathrm{VRP} = \mathrm{Implied} - \mathrm{Realised}$（本卡按卖方口径 VRP = IV − RV；与 VRP 卡 Carr–Wu 买方口径 RV² − IV² 符号相反）。波动率本身不是收益，原文用 VRP 占隐含波动率的比例做手工代理：

$$
\mathrm{VRP\_return\_pct} = \frac{\mathrm{VRP}}{\mathrm{Implied}}
$$

原代码再把该比例除以 100 后取日均值并按复利年化（`(1 + 0.0001583122)^252 - 1 = 4.069787%`）。这里必须标记源文单位缺陷：`VRP/Implied` 本身已是分数（比例），再 `/100` 是多余的第二次换算，使 SPY 的均值 `0.000158` 相对 4.07% 年化整体缩小了 100 倍；且每个观测覆盖约 21 个交易日的重叠窗口，`^252` 复利年化并无实际意义。因此这些数字只能用于相对排序（序数比较），不是实际可实现收益，也不是回测；原文明确提醒不要按字面当作策略收益。

行业表使用行业 ETF 与商品 ETF 作为 IV、RV 与 VRP 的代理；原文代理代码为：energy=XLE、financials=XLF、utilities=XLU、industrials=XLI、technology=XLK、gold=GLD、oil=USO。GLD 是黄金信托、USO 是 WTI 期货池，二者均非行业 ETF，应归为商品 ETF：

| 行业 | VRP/Implied 均值（重叠观测） | 标准差 | 样本数 |
|---|---:|---:|---:|
| energy | -0.0000716802 | 0.003403557 | 2448 |
| financials | 0.0001970334 | 0.004401029 | 2448 |
| gold | 0.0014517739 | 0.002410457 | 2241 |
| industrials | 0.0003155756 | 0.003566499 | 2448 |
| oil | 0.0010984379 | 0.002522938 | 2396 |
| technology | 0.0001237187 | 0.004133202 | 2448 |
| utilities | -0.0008380556 | 0.004336949 | 2448 |

从表可见，油与金的均值最高、标准差低于科技和金融；能源与公用事业均值为负。按表计算，gold 均值约为 financials 的 7.4 倍、oil 约为 5.6 倍；原文口语称“一个数量级”，那只是对低均值行业（gold ≈ technology 的 11.7 倍、oil ≈ 8.9 倍）成立，对 financials 应约 7.4 / 5.6 倍。原文对油/金结果表示意外：商品本身波动高，期权卖方会要求更高溢价，但没料到高溢价足以补偿更高的标的波动，且作者原本预期油/金 VRP 会有更强负偏度，实际结果与其直觉不同；这也可能来自代理近似与假设。

分布形态上，SPY 的 VRP 大多数时候是小的正值，偶尔出现大幅负值（RV 可超过 IV 的 5 倍），对应卖波“捡钢镚 vs 压路机”的收益结构；原文还观察到深度负 VRP 之后常出现较高的正 VRP，但未给出可交易择时结论。

## 个股期权横截面因子

另一篇文章列出 7 类个股期权横截面因子及其方向（原文只给方向，没有给收益或 Sharpe 数字）：

| 因子 | 方向描述 |
|---|---|
| 价值（Value） | 价值股期权相对成长股偏贵；做空价值股期权有独立于价值效应的正收益 |
| 规模（Size） | 小盘股期权波动率偏贵 |
| 特质波动（Idiosyncratic Vol） | 高特质波动股票的期权偏贵，低特质波动股票的期权偏便宜 |
| Beta 凸性（Beta Convexity） | 对指数 Beta 呈凸性的股票（高下行 Beta、低上行 Beta）期权偏便宜 |
| IV 期限结构（IV Term Structure） | 短端 IV 高于长端时期权偏便宜；短端 IV 低于长端时偏贵 |
| IV 溢价（IV Premium） | 历史 RV 与 IV 差值最小的期权偏便宜，差值大的偏贵；作者称该因子曾极有效，但已有一段时间不再有效 |
| 动量波动（Momentum Volatility） | 高绝对动量股票的期权偏便宜，低绝对动量股票的期权偏贵 |

原文列出四篇来源论文：Ammann、Skovmand 与 Verhofen（2009）的 *Implied and Realized Volatility in the Cross-Section of Equity Options*（International Journal of Theoretical and Applied Finance, 12(6), 745–765）；Cao 与 Han（2013）的 *Cross section of option returns and idiosyncratic stock volatility*（Journal of Financial Economics, 108(1), 231–249）；Vasquez（2017）的 *Equity Volatility Term Structures and the Cross Section of Option Returns*（Journal of Financial and Quantitative Analysis, 52(6), 2727–2754）；以及 Goyal 与 Saretto（2009）的 *Cross-section of option returns and volatility*（Journal of Financial Economics, 94(2), 310–326；SSRN 工作论文题名为 *Option Returns and Volatility Mispricing*）。原文并未给出逐因子与论文一一对应的映射，故不强行对号，也不补写论文或因子收益数字。

## 实操与执行边界

- **做空期权需计保证金**：文献通常不建模做空头寸所需保证金，实盘保证金会占用资本并放大资金曲线波动；按因子做空还需要处理借券、保证金追加与尾部风控。
- **流动性与中点成交偏差**：学术文献常假设按买卖价差中点成交，对流动性较差的个股期权过于乐观；实盘需按最坏可成交价评估，点差与冲击可能吞掉因子收益。
- **跨标的比较的代理问题**：行业 ETF 存在跟踪误差、分红（指数为价格回报而 ETF 付息）、授权参与者申赎与成分差异；这些都会污染 IV/RV 与代理收益。
- **执行经验**：权益期权的下单与耐心算法可参见 [期权相对价值交易台闭环：跨截面 VRP 漏斗、非线性定仓与机构流拥挤边界](relative-value-vol-trading-desk-workflow-and-sizing.md)。

## 失效边界与风险

1. **代理不是实际收益**：`VRP_return_pct` 只是 VRP 占 IV 的比例，原文明确说它不是实际回报、也不是回测，不能据此计算可实现年化或 Sharpe。
2. **日历日与交易日错配**：30 日历日 IV 与 20 交易日 RV 只是近似对齐，节假日与收盘时点差异会带来误差；缺乏精确对齐可能影响均值与排序结论。
3. **样本计数与去重叠口径**：表中 `num_obs`（约 2,448，oil 2396、gold 2241）是 `na.omit()` 后的重叠逐日观测数；`%% 20` 去重叠仅用于 SPY 散点图，未用于行业汇总表与 SPY 均值，因此均值/标准差基于高度自相关样本，不能按 n ≈ 2,448 独立样本做推断，结论对样本期与重叠结构敏感。
4. **ETF 代理的摩擦**：跟踪误差、股息处理、AP 申赎与成分差异会让行业 ETF 的 IV、RV 与 VRP 偏离指数本身。
5. **油/金高 VRP 可能是风险补偿**：原文自己也提出，商品高波动可能要求更高期权溢价，但历史高均值未必延续到当前或所有商品，不能外推。
6. **多重检验与因子衰减**：7 个横截面因子本身存在多重检验问题；IV 溢价因子作者已称已有一段时间不再有效；论文发表后拥挤可能进一步削弱效应。
7. **论文与实现缺口**：文献未计空头保证金、假设中点成交；原文没有给任何因子收益或 Sharpe 数字，也不能从图表反推。

## 关联卡片

- [波动率风险溢价（卖出看跌期权 / VRP）](volatility-risk-premium.md)
- [期权相对价值交易台闭环：跨截面 VRP 漏斗、非线性定仓与机构流拥挤边界](relative-value-vol-trading-desk-workflow-and-sizing.md)
- [期权到现货的信息扩散：平价偏离（IV Spread）、波动率偏斜（Smirk）与 O/S 成交量比](option-to-stock-information-diffusion.md)
- [离散度交易（相关性风险溢价）](dispersion-trading.md)
- [波动率偏度 Skew 交易与尾部保护策略](options-skew-and-tail-hedging.md)
- [备兑看涨（Covered Call）、现金担保看跌（CSP）、车轮策略与领口保护：平价等价性与收益归因](covered-call-csp-wheel-and-collar-mechanics.md)
