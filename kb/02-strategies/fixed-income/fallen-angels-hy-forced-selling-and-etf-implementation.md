---
id: strat-fallen-angels-forced-selling-and-etf-implementation
title: "Fallen Angels：评级迁移强制卖出与 ETF 实现"
domain: 02-strategies
subdomain: fixed-income
kind: strategy
markets: [fixed-income, credit]
tags: [fallen-angels, high-yield, corporate-bond, forced-selling, rating-migration, etf, faln, hyg]
evidence: practitioner
sources:
  - "RobotWealth, Kris Longmore (2025-02-21), The Hidden Gems of High Yield Bonds: Fallen Angels, https://robotwealth.com/the-hidden-gems-of-high-yield-bonds-fallen-angels/"
  - "Ellul, A., Jotikasthira, C. & Lundblad, C. T. (2011). Regulatory Pressure and Fire Sales in the Corporate Bond Market. Journal of Financial Economics, 101(3), 596–620, DOI 10.1016/j.jfineco.2011.03.020."
  - "iShares Fallen Angels USD Bond ETF (FALN) 官方页面：成立 2016-06-14、费率 0.25%、跟踪 Bloomberg US High Yield Fallen Angel 3% Capped Index、NASDAQ 上市、有效久期快照 4.76 年（as of 2026-06-24），ishares.com/us/products/283855/ishares-fallen-angels-usd-bond-etf"
  - "iShares iBoxx $ High Yield Corporate Bond ETF (HYG) 官方页面：成立 2007-04-04、费率 0.49%、跟踪 iBoxx USD Liquid High Yield Index、NYSE Arca 上市、有效久期快照 3.13 年（as of 2026-12-09），ishares.com/us/products/239565/ishares-iboxx-high-yield-corporate-bond-etf"
updated: 2026-12-20
summary: "被降级出投资级的 Fallen Angels 因评级委托被迫卖出而折价，可赚回归与信用溢价；FALN 适合长多表达，但须先扣久期错配与信用左尾。"
---

# Fallen Angels：评级迁移强制卖出与 ETF 实现

> **核心判断**：Fallen Angels 的收益来源是评级迁移引发的价格不敏感强制卖出：机构委托在降级时被迫抛售，把本来已经降值的债券进一步压低，向强制卖盘提供流动性可赚取折价回归，同时仍承担高收益债的信用风险。它**不是无风险套利**；散户可经 FALN 长多表达，但必须扣除久期错配与信用左尾，不能把 FALN 与 HYG 的价差直接当作纯 Alpha。

## 核心机制：降级触发的强制卖出

Fallen Angel 指原本属于投资级、后被评级机构下调至高收益（垃圾）级的债券。企业加杠杆、行业景气转弱等事件都可能触发降级。关键不是降级本身，而是**委托约束下的被动抛售**：养老金、共同基金、保险资金等机构的投资指引要求在债券失去投资级评级后卖出，这类抛售对价格不敏感，会把债券价格压到低于降级后合理价值的位置。

卖出压力结束后，如果发行人的信用基本面没有继续恶化，折价会随时间收敛。作者认为该效应主要由上述 mandated selling 驱动，并把向强制卖盘提供流动性视为获取折价的方式。Ellul、Jotikasthira 与 Lundblad（2011）对监管压力与公司债火售的研究提供了制度背景：监管资本约束会放大机构在降级事件中的卖出压力。该文献只用于解释机制，不能据此推断 FALN 当前收益或所有降级都会反转。

文章称作者团队早在 2023 年初（early 2023）即向订阅群提示该效应，并一直交易利用该效应（have harnessed it ever since），但原文以图表展示 FALN 相对 HYG 的走势，没有给出净值表、回测明细或交易成本。文章还转述了 **Diego Alvarez** 的研究：通过买入 Fallen Angels、做空高收益债指数构建多空策略，样本外、成本前（pre-cost，未扣交易成本）Sharpe 为 1.3。原文仅给出作者名，未给出论文标题、期刊、样本区间与具体多空构建细节，且 Sharpe 为样本外成本前口径、未计交易成本，无法复现，也不得从图表反推收益；只能作为“文章转述”记录。

## 可交易载体：FALN 与 HYG

| 项目 | FALN | HYG |
|---|---|---|
| 全称 | iShares Fallen Angels USD Bond ETF | iShares iBoxx \$ High Yield Corporate Bond ETF |
| 成立日 | 2016-06-14 | 2007-04-04 |
| 费率 | 0.25% | 0.49% |
| 跟踪指数 | Bloomberg US High Yield Fallen Angel 3% Capped Index | iBoxx USD Liquid High Yield Index |
| 交易所 | NASDAQ | NYSE Arca |
| 发行人页面快照有效久期 | 4.76 年（as of 2026-06-24） | 3.13 年（as of 2026-12-09） |

上表字段来自 iShares 官方页面核验。两只 ETF 的久期快照分别为 4.76 年（2026-06-24）与 3.13 年（2026-12-09），两快照日期不一致、非同期，不能据此推算精确对冲比率；期限结构并不匹配：用 FALN 对 HYG 做多空对冲时，价差里同时混入利率久期暴露，不能当成纯信用价差基准。快照久期也不是历史常数，不能回填到过去任意时点。

## 组合构建与执行

- **长多 FALN**：零售账户难以承受高收益债做空的融券与借券成本，作者因此选择纯多头 FALN。持有 Fallen Angels 仍是在收信用风险溢价；即使强制卖出效应随时间衰减，只要不过度暴露，它仍可作为分散组合中的收益流。作者建议可把部分股票风险溢价仓位替换为 Fallen Angels 暴露，而不是把它叠加在原有风险之上。
- **多空对冲**：买入 Fallen Angels、做空高收益债指数可降低方向性 Beta，对追求市场中性的对冲基金更有吸引力，但须支付空头借券与融券成本，并承担基差、利差与再融资摩擦。
- **监控清单**：信用利差（OAS）、有效久期与利率敞口、发行人与行业集中度、ETF 折溢价、底层债券流动性与申赎状态。指数名称中的 3% 上限会约束单发行人权重，但评级迁移与指数调仓仍会改变持仓集中度与换手。
- **执行节奏**：强制卖出可能持续一段时间，分批建仓并把交易成本、买卖价差与冲击计入净收益；不要把图表上的累计相对走势当成可实现净值。

## 失效边界与反例

1. **信用违约与再融资螺旋**：降级可能只是信用恶化的起点，而非一次性技术冲击。若发行人违约或再融资成本失控，折价不会回归，低估值是价值陷阱。必须检查现金流、到期结构与违约概率，避免只买“降级”标签。
2. **利率久期错配**：FALN 快照有效久期 4.76 年高于 HYG 的 3.13 年；利率上行时，长多 FALN 的久期损失可能吞噬信用溢价，FALN/HYG 相对表现也会被久期差污染。
3. **空头成本与融券风险**：高收益债卖空需要借券，券源不稳定或成本高企，市场中性多空未必能按回测成本实现。
4. **效应拥挤与衰减**：当更多资金提前布局 Fallen Angels，强制卖出造成的折价会收窄；文章所引 Diego Alvarez 研究的 1.3 Sharpe 仅为样本外成本前（pre-cost，未扣交易成本）口径，不能外推为当前可得收益。
5. **评级口径与指数规则变化**：不同评级机构的评级口径与生效时点存在差异，降级时点与指数纳入/剔除时点也不一致；3% 上限规则虽限制单券集中，但会带来再平衡换手与追踪误差。
6. **ETF 折溢价与 OAS 流动性**：高收益债 OAS 与 ETF 二级市场价格可能偏离净值，折溢价与买卖价差可能扩大；用 ETF 价格代替 OAS 或净值会高估可交易收益。
7. **证据强度有限**：原文只有走势图、无净值表与回测数字；所引研究仅有作者名（Diego Alvarez），无标题、样本区间与期刊，不能补写具体业绩，也不能从图表读数。

## 数据需求

- 历史与在期评级迁移记录（Point-in-Time）、降级公告日与生效日，避免前视；
- 信用利差（OAS）、有效久期、票息与到期结构；
- ETF 每日净值、二级市场收盘价与折溢价、申购赎回与成分持仓；
- 底层债券成交与报价的流动性指标，以及融券可得性与费率（若做空）。

## 关联卡片

- [公司债横截面因子、CDS 负基差套利与 TRACE 场外执行微结构](corporate-bond-factors-cds-negative-basis-and-otc-execution.md)
- [跨资产信息扩散：股债动量溢出、CDS 领先股票与资本结构传导](../multi-asset/credit-to-equity-and-cross-asset-spillovers.md)
- [固收与利率组合风险单位：DV01、关键利率久期（KRD）与凸性残差](../../05-risk-portfolio/fixed-income-risk-units-dv01-krd-convexity.md)
- [可转债套利与慢速资本（TF 分解、Delta 中性 Carry 与套利崩溃）](../multi-asset/convertible-bond-arbitrage-and-slow-moving-capital.md)
