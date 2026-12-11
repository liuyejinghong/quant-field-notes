---
id: strat-size-small-caps
title: "规模（小盘股溢价）"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, size, small, caps, smb, microcap, liquidity, quality-junk]
evidence: peer-reviewed
sources:
  - "Banz, R. W. (1981). *The Relationship Between Return and Market Value of Common Stocks.* Journal of Financial Economics, 9(1)."
  - "Asness, C., Frazzini, A., Israel, R., Moskowitz, T. J. & Pedersen, L. H. (2018). *Size Matters, If You Control Your Junk.* Journal of Financial Economics, 129(3)."
  - "Alquist, R., Israel, R. & Moskowitz, T. J. (2018). *Fact, Fiction, and the Size Effect.* Journal of Portfolio Management, 45(1)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "纯市值排序的小盘股溢价在 1981 年公开后已基本消失且高度集中于高成本微盘股与一月效应，唯有剔除垃圾股（控制质量）或叠加流动性筛选，规模因子才重新显现稳健溢价。"
---

# 规模（小盘股溢价）

> **核心判断**：无条件小盘股溢价（裸 SMB）是量化史上最具代表性的“发表后衰减”案例——1981 年之后其独立收益接近于零且受微盘股流动性幻觉主导；只有通过质量因子剥离高破产风险的“小盘垃圾股”（Size Matters, If You Control Your Junk），规模效应才具备统计显著性与机构配置价值。

| 难度 | 持有周期 | 市场 | 典型换手与容量 |
|---|---|---|---|
| 🟡 中级（流动性与质量过滤决定成败） | 季度至年度再平衡 | 全球股票（美股/发达/新兴） | 中低换手，但有效容量受小盘流动性强约束 |

## 核心机制与经济逻辑

规模效应最早由 Banz（1981）在美股 1936–1975 样本中发现，并被 Fama–French（1993）纳入三因子模型（SMB）。其背后的经济学争议与修正路径极为清晰：

- **流动性与经营风险补偿**：小市值公司融资渠道狭窄、信用利差敏感度高、买卖价差与价格冲击（Amihud 非流动性）显著高于大盘股，投资者要求额外流动性溢价。
- **信息不对称与卖方覆盖缺口**：微盘与小盘股分析师覆盖极少，基本面因子（如价值、动量、PEAD）在小盘端的信息套利摩擦更大，因此小盘股是其他 Alpha 因子的“放大器”。
- **“小盘垃圾股”污染机制**：Asness et al.（2018）揭示了裸规模因子失效的根本原因——小盘股天然负向暴露于盈利质量（Junk 占比极高），在未控制质量时，小盘股的规模溢价与垃圾股的负 Alpha 相互抵消；一旦对质量做条件控制，规模溢价在美股、全球 24 个市场及各历史分段全面复活，且不再依赖一月效应。

## 精确财务定义与公式

规模暴露以公司普通股总流通市值（Market Equity, $ME$）的对数度量，Fama–French（1993）经典 SMB 基于 6 组（$2\times 3$：大/小盘 $\times$ 高/中/低 B/M）市值加权组合构建：

$$ME_{i,t} = P_{i,t} \times \text{SharesOut}_{i,t}, \qquad \text{Size}_{i,t} = -\ln(ME_{i,t})$$

$$\text{SMB}_t = \frac{1}{3}\bigl(R_{S/V,t} + R_{S/N,t} + R_{S/G,t}\bigr) - \frac{1}{3}\bigl(R_{B/V,t} + R_{B/N,t} + R_{B/G,t}\bigr)$$

在条件规模（Quality-Controlled Size）框架下，需将规模收益对质量因子 $\text{QMJ}_t$（或毛利率/ROE 因子）及市场因子正交化，检验其条件截距 $\alpha_{\text{SMB}|\text{QMJ}}$：

$$\text{SMB}_t = \alpha + \beta_M \text{MKT}_t + \beta_V \text{HML}_t + \beta_Q \text{QMJ}_t + \varepsilon_t$$

实证表明，美股 1957–2012 年间未控制质量时 $\text{SMB}$ 月均收益约 $0.20\%$（$t \approx 1.7$，不显著），引入 $\text{QMJ}$ 后其条件 Alpha 升至约 $0.50\%\text{–}0.60\%$/月（$t > 4.0$），因 $\beta_Q \approx -0.6$ 强烈拖累了裸小盘组合。

| 规模定义 / 变体 | 构造方式 | 1981 年后表现与稳定性 | 核心缺陷 / 注意事项 |
|---|---|---|---|
| **裸流通市值（经典 SMB）** | 按 NYSE 中位数分大小盘，市值加权 | 统计不显著（$t < 1.5$），高度依赖 1 月 | 被低质量亏损小盘股严重拖累 |
| **等权小盘 / 微盘组合** | 全市场等权做多后 20% | 账面毛收益极高，扣费后常为负 | 严重受退市偏差、买卖价差跳动与微盘噪声污染 |
| **非价格规模（资产/营收/员工）** | 按总资产或营业收入排序 | 避免价格噪声与价值因子混淆 | 剔除市值波动引起的机械反转，更纯净反映企业体量 |
| **质量过滤小盘（控制 QMJ）** | 先剔除质量后 20%–30%，再取小盘 | 跨区域、跨时期均稳定显著 | 需高质量 PIT 财务数据，且小盘段仍受换手与冲击约束 |

## PIT 滞后处理、中性化与组合构造

1. **PIT 股本、退市收益与幸存者偏差控制**：
   - 市值计算必须使用历史时点实际流通股本（含增发、拆股与并股调整前精确股数），绝不可用最新股本回推；同时必须接入 CRSP 退市收益（Delisting Return）——Shumway（1997）证明，缺失退市暴跌数据会系统性高估小盘股年化收益 $1\%\text{–}2\%$ 以上。
   - 若引入质量过滤（ROA、毛利率、盈利稳定性、杠杆），所有财报指标必须严格执行 PIT 公告日滞后（`filing_date + 2` 交易日），杜绝财报重述泄露。
2. **微盘截断与流动性门槛**：
   - 严格剔除微盘股（如市值低于 NYSE 第 10 或第 20 分位、股价 `< $5` 或 60 日日均成交额 `< $2M` 的标的），并采用 **市值加权** 或 **流动性上限加权**（单股仓位不超过 20 日 ADV 的 $2\%\text{–}5\%$），避免策略名义收益完全由无法执行的仙股贡献。
3. **行业与因子协同中性化**：
   - 小盘股天然超配区域银行、生物医药与工业制造，低配超大盘科技与必需消费；若作为多空因子配置，须在行业内部做规模标准化并控制对 [低波动异象](low-volatility.md) 与 [押注低贝塔（BAB）](betting-against-beta.md) 的负暴露。
4. **调仓缓冲（Migration Buffering）**：
   - Russell 2000 等刚性指数在 6 月末重组时会因“跨界股票”遭遇指数基金集中抢跑（Index Reconstitution Effect），损失大量隐性成本；实盘应使用宽缓冲区（如第 50 分位进入、第 35 分位退出）或分散月度渐进换仓，并尽量在 S&P 600 等带盈利门槛的池子内运作。

## 衰减、拥挤度与交易摩擦现实

- **发表后显著衰减**：McLean & Pontiff（2016）及 Alquist et al.（2018）证实，1981 年 Banz 论文发表及小盘指数基金普及后，裸美股规模溢价大幅衰减，2010–2024 年间超大盘科技股持续跑赢更是令 Russell 2000 相对 S&P 500 深度回撤。
- **交易成本与实施缺口**：Novy-Marx & Velikov（2016）测算显示，小盘与微盘组合单边有效价差与价格冲击可达 $50\text{–}150\text{ bps}$，远超大盘股的 $5\text{–}15\text{ bps}$；高频换仓的小盘策略净收益几乎全被执行摩擦吞噬。
- **指数重组与空头摩擦**：做多小盘（尤其是高波动、高融资需求企业）还面临极高的借券与期权对冲成本；相比之下，用“高质量小盘（如 S&P 600 逻辑）+ 价值/动量叠加”在纯多头或温和多空框架下实施更具费后性价比。

## 失效方式与反面证据

1. **微盘与一月效应幻觉（Microcap & January Concentration）**：Hou, Xue & Zhang（2020）指出，未剔除微盘股的规模异象严重夸大可投资收益；历史裸 SMB 收益的绝大部分集中在一月份（年末税务亏损抛售后的反弹），其余 11 个月几乎无统计显著性。
2. **垃圾股尾部拖累与退市毁灭**：未叠加盈利质量筛选时，小盘股池充斥高烧钱生物科技、未盈利次新股与高杠杆困境企业，在紧缩周期与利率上行期遭遇集中违约和退市。
3. **退市数据缺失与报价反弹偏差（Bid-Ask Bounce）**：使用收盘价等权月度再平衡且忽略买卖价差微观结构噪声时，小盘股的负自相关会人为制造虚假的高算术均值收益（Blume & Stambaugh, 1983）。
4. **大盘赢家通吃的结构性体制变化**：平台经济、AI 算力资本壁垒与被动指数资金（ETF）的持续流入，使超大盘龙头享有更低的融资成本与更高的盈利护城河，长期压制传统中小盘估值扩张空间。

## 原始研究与文献

- Banz, R. W. (1981). *The Relationship Between Return and Market Value of Common Stocks.* Journal of Financial Economics, 9(1), 3–18.
- Asness, C., Frazzini, A., Israel, R., Moskowitz, T. J. & Pedersen, L. H. (2018). *Size Matters, If You Control Your Junk.* Journal of Financial Economics, 129(3), 479–509.
- Alquist, R., Israel, R. & Moskowitz, T. J. (2018). *Fact, Fiction, and the Size Effect.* Journal of Portfolio Management, 45(1), 34–61.

## 关联卡片

[质量 / 毛利率](quality-profitability.md) · [横截面机器学习的资产定价](ml-empirical-asset-pricing-and-cross-sectional-models.md) · [价值（账面市值比）](value-book-to-market.md) · [低波动异象](low-volatility.md) · [Piotroski F 分数](piotroski-f-score.md) · [市场冲击：Kyle、Amihud 与平方根法则](../../04-execution-microstructure/market-impact-kyle-amihud-sqrt.md) · [PIT 数据与公司行动](../../03-backtesting-validation/point-in-time-and-corporate-actions.md) · [十二大回测陷阱](../../03-backtesting-validation/twelve-backtest-pitfalls.md)
