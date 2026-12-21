---
id: strat-trend-following-vs-options-gamma-convexity
title: "趋势跟踪 vs 期权 Gamma 凸性：Delta 复制、理论基石与测量周期"
domain: 02-strategies
subdomain: options-volatility
kind: concept
markets: [options, futures, multi-asset]
tags: [trend-following, gamma, convexity, delta-hedging, options, straddle, lookback-straddle, measurement-horizon]
evidence: practitioner
sources:
  - "Bhansali, V. & Holdom, J. (2024-11-06), Relationship Between Trend-Following and Options, LongTail Alpha, https://www.longtailalpha.com/wp-content/uploads/2024/11/Relationship-Between-Trend-Following-And-Options-2024.11.06.pdf"
  - "Merton, R. C. (1981), On Market Timing and Investment Performance. I. An Equilibrium Theory of Value for Market Forecasts, Journal of Business 54(3), 363-406, DOI 10.1086/296137 (content via Fung & Hsieh 2001 and Bhansali & Holdom 2024; original not read in full)."
  - "Fung, W. & Hsieh, D. A. (2001), The Risk in Hedge Fund Strategies: Theory and Evidence from Trend Followers, Review of Financial Studies 14(2), 313-341."
  - "Newfound Research / Corey Hoffstein (2019-02-11), Trend: Convexity & Premium, https://blog.thinknewfound.com/2019/02/trend-convexity-premium/"
  - "Bruder, B. & Gaussel, N. (2011), Risk-Return Analysis of Dynamic Investment Strategies, SSRN 2465623 (SSRN abstract via Newfound summary)."
  - "Jusselin, P. et al. (2017), Understanding the Momentum Risk Premium, SSRN 3042173 (SSRN abstract via Newfound summary)."
  - "van Dooijeweert, P. / Man Institute (2022-11), Creating Portfolio Convexity: Trend Versus Options, https://www.man.com/documents/download/d722a-1c8cf-67657-7edb5/Man_Perspective_Creating_Portfolio_Convexity%3A_Trend_Versus_Options_English_17-11-2022.pdf ; HTML: https://www.man.com/insights/creating-portfolio-convexity"
updated: 2026-12-19
summary: "用 Delta 复制看，趋势跟踪与期权凸性共享同一套 Greek 映射；但凸性不等于收益来源，测量周期（1 个月 vs 滚动 3 个月）与付费方式决定胜负。"
---

# 趋势跟踪 vs 期权 Gamma 凸性：Delta 复制、理论基石与测量周期

> **核心判断**：把趋势跟踪翻译成期权语言，买涨卖跌就是 Delta 复制，跨式行权价类似多空切换阈值，Gamma 类似调仓速度，Theta 类似 whipsaw 与交易成本。但“策略有凸性”不等于“凸性就是收益来源”：历史溢价很大程度取决于复制误差、交易冲击与测量周期，1 个月维度与滚动 3 个月维度的结论甚至会反转。

## 1. Delta 复制视角：趋势与期权的 Greek 映射

Bhansali & Holdom（2024-11-06，LongTail Alpha）从 Delta 复制出发，把趋势跟踪与期权结构逐项对应：

| 期权概念 | 趋势跟踪对应物 | 含义与边界 |
| :--- | :--- | :--- |
| Call / Put 的 Delta 复制 | 买涨卖跌的趋势规则 | 动态复制看涨或看跌期权，天然在上涨时加多、下跌时减多/做空 |
| 跨式行权价 $K$ | 多空切换阈值 | 类似移动平均线或趋势过滤器：价格在阈值上方做多、下方做空 |
| Delta | 敞口大小 | 信号强度或仓位规模决定方向敞口 |
| Gamma | 调仓快慢 | 越短周期、越接近平值的期权，Delta 随价格变化越快，趋势规则换仓越频繁 |
| Theta | Whipsaw 与交易成本 | 震荡市反复调仓的损耗，类比期权时间价值衰减 |
| 隐含波动率预期 | 期权立即定价 | 期权买方一开始就支付 IV 预期；趋势策略要等行情逐步展开才兑现 |
| 已实现波动率 | 趋势逐步兑现 | 趋势盈亏随实际路径累积，依赖波动是否持续 |

进一步对应：10 日、50 日、200 日均线可类比短、中、长期限期权；短周期趋势规则像高 Gamma 短久期期权，调仓更快，长周期规则像低 Gamma 长久期期权，调仓更慢。Bhansali & Holdom 还给出 Delta 复制盈亏的近似结构：复制收益约等于终端收益区间减去 $\frac12\sum\Gamma(\Delta S)^2$ 的二次变差成本，并把 Bachelier 式收益区间设为在 ±10% 价格变动处具有相同 Delta 敞口作示意。该文属于从业者研究，包含假设与示意性结果，不是同行评审论文，也不能把趋势策略与期权策略视为一一等价（隐含波动率付费时点、到期日与路径依赖仍不同）。

## 2. 理论基石：择时收益与回望跨式

### 2.1 Merton (1981)：择时收益等价于票据加期权

Merton（1981，*Journal of Business* 54(3)，363–406）从市场择时能力定价出发，给出两个经典等价关系（本卡内容经 Fung & Hsieh 2001 与 Bhansali & Holdom 2024 转述，未直接通读原文）：

- 有卖空约束时，完美择时者的收益为 $R(t)+\max(0,Z(t)-R(t))$，等价于**票据加 Call**；
- 无卖空约束时，总支付为 $R(t)+\max(0,Z(t)-R(t))+\max(0,R(t)-Z(t))$（保留票据 $R(t)$，另加跨式 $|Z(t)-R(t)|$），等价于**票据加跨式**，其中跨式到期支付为 $|S_T-S|$。

这里必须保留卖空约束的区别：有无卖空约束对应 Call 与跨式两种不同复制结构，不能把 Merton 的择时模型直接等同于趋势跟踪模型；均衡管理费与跨式价格之间的关系也是在该理论设定下成立。

### 2.2 Fung & Hsieh (2001)：PMTS 与 PTFS

Fung & Hsieh（2001，*Review of Financial Studies* 14(2)，313–341）把择时与趋势跟踪的基准支付写成两类：

- **PMTS**（Primitive Market-Timing Strategy）：标准跨式支付 $|S_T-S|$；
- **PTFS**（Primitive Trend-Following Strategy）：回望跨式支付 $S_{\max}-S_{\min}$。

其中回望跨式可拆为回望 Call 支付 $S_T-S_{\min}$ 与回望 Put 支付 $S_{\max}-S_T$；趋势跟踪者向上突破买入、向下突破卖出，理论上更接近回望跨式。论文用 26 个市场的 3 个月滚动期权实现进行检验，发现回望跨式对趋势跟踪收益的解释优于标准资产指数，标准跨式也给出相似结果，但回望跨式在理论上更贴近；回望跨式 $S_{\max}-S_{\min}$ 在路径上恒 $\ge |S_T-S|$，Fung & Hsieh (2001) 仅说明当 $S_{\max}$ 与 $S_{\min}$ 恰好落在期初和期末时两者相等（零漂移布朗运动下短期期望区间约为 $|S_T-S|$ 的 2 倍）。需保留的实现边界是 3 个月期权的滚动复制与真实基金交易并不相同；本卡不引用未提取的回归系数、Alpha 或 t 值。

## 3. 凸性 ≠ 收益来源：Newfound 与动态策略分解

Newfound Research（2019-02-11）把趋势策略视为跨式支付的朴素复制，并强调凸性是价格驱动策略的固有结构，而不是独立的市场异象。其玩具模型给出几个量化锚点：

- 12 个月二元趋势策略与月频再平衡跨式复制的月对数收益相关系数达 **95.8%**；
- 二元信号与跨式 Delta 在超过 0.6 个标准差（SD）后几乎一致，季度再平衡则要到 1.2 个标准差才吻合；
- 当再平衡间隔相对剩余期限足够小时，离散复制的 Delta 变化量收敛并保留凸性。

Bruder & Gaussel（2011，SSRN 2465623，SSRN abstract，经 Newfound 转述）把单资产价格驱动策略分解为**期权终端收益轮廓**与**交易冲击**（由已实现波动率驱动）两部分；Jusselin 等（2017，SSRN 3042173，SSRN abstract，经 Newfound 转述）把类似思路推广到多变量情形。Newfound 的结论是：大部分历史溢价更多与交易冲击和 Sharpe 比率相关，而不是单纯来自凸性本身。该结论建立在 $r=0$、无股息、无跳跃、无摩擦的玩具假设上，且 95.8% 是特定模型与月度口径的结果，不能当作普适定理。

## 4. 测量周期决定胜负：Man Institute 的 1M vs 3M 对照

Man Institute（van Dooijeweert，2022-11）对照趋势与期权凸性，结论对测量窗口高度敏感；不同腿的数据性质必须拆分：

- **1960–2015 股指五分位图**：模拟/假设数据、未扣费；
- **2007-05 至 2022-09 趋势腿**：`SG Trend Index`（实盘指数，费后净值）；
- **2007-05 至 2022-09 跨式与 95% Put 腿**：基于 Bloomberg 数据的假设性测算（费用口径原文未明说）。

对照结果：

- **滚动 1 个月维度**：ATM S&P 500 跨式月均收益为 **-17bp**，滚动 95% Put 月均 **-0.18%**；在该维度上跨式凸性强于 SG Trend Index，但跨式是负 carry。
- **滚动 3 个月维度反转**：趋势在极端下跌与极端上涨两端都更优，且 3 个月平均收益为 **+0.51%**（每 3 个月口径）；Man AHL 1960–2015 模拟结果也显示趋势收益在股票最差与最好五分位中最佳。

口径纪律：1 个月跨式的 -17bp 是月度均值，严禁年化为年化收益；3 个月趋势的 +0.51% 是每 3 个月均值，两者期限不同，不能直接混在一起比较或互相替代。除 SG Trend Index 趋势腿为实盘指数（费后净值）外，跨式与 95% Put 腿为假设性测算、1960–2015 为模拟结果，均不是可交易实盘业绩记录。

## 5. 失效边界与反面证据

1. **隐含波动率与已实现波动率付费时点不同**：期权买方立即支付 IV 预期，若随后 IV Crush 或行情横盘，即使路径终值尚可也先亏 Vega/Theta；趋势策略没有 upfront 权利金，但需要行情逐步展开并支付反复调仓的 whipsaw 与冲击成本。
2. **趋势与期权并非一一等价**：期权有固定到期、行权价与路径依赖，趋势规则没有到期日，但受信号滞后、换手成本、跳空与仓位约束影响；把两者直接画等号会忽略这些摩擦。
3. **Merton (1981) 的转述边界**：本卡关于 Merton 的表述来自 Fung & Hsieh（2001）与 Bhansali & Holdom（2024）的二手转述，未直接核对原文定理细节；且 Merton 讨论的是完美择时支付，不是趋势跟踪基金收益，不能省略卖空约束差异。
4. **Newfound 分解的模型依赖**：95.8% 相关、0.6/1.2 SD 阈值与 Delta 变化量收敛极限都依赖玩具假设（$r=0$、无股息/跳跃/摩擦）；Bruder-Gaussel 与 Jusselin 仅依据 SSRN abstract 与 Newfound 摘要转述，不能外推为所有资产与周期的普遍分解。
5. **测量周期与样本区间敏感**：Man Institute 的 1M 与 3M 结论相反，说明“凸性更强”与“收益更高”不是同一件事；其中 2007-05 至 2022-09 趋势腿为 SG Trend Index（实盘指数，费后净值），同期跨式与 95% Put 腿为基于 Bloomberg 数据的假设性测算，1960–2015 五分位图为模拟/假设且未扣费，均不能当作统一口径的可交易业绩记录。
6. **从业者材料的证据等级**：Bhansali & Holdom（2024）是 LongTail Alpha 的从业者报告，包含示意性与假设性结果，不作为同行评审证据或审计过的业绩。

## 关联卡片

- [Gamma 入门：从期权希腊字母到做市商正负 Gamma 的三层语义](../../01-foundations/gamma-positive-negative-primer.md)
- [趋势跟踪的凸性引擎：方差差恒等式、单日跳空盲区与信号饱和](../multi-asset/trend-following-convexity-variance-and-signal-saturation.md)
- [Delta 中性 Gamma Scalping：已实现波动率 vs 隐含波动率套利](gamma-scalping.md)
- [交易者的期权数学](../../01-foundations/options-math.md)
