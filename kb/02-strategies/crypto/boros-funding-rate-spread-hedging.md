---
id: strat-boros-funding-rate-spread-hedging
title: "Boros 资金费率利率空间：三腿/四腿到期净额、计费起点与保证金错配"
domain: 02-strategies
subdomain: crypto
kind: strategy
markets: [crypto-perp]
tags: [boros, funding-rate, interest-rate-swap, cross-exchange, funding-basis, margin]
evidence: practitioner
sources:
  - "Pendle Documentation, Rate Settlement (Boros), https://docs.pendle.finance/boros-docs/about-boros/rate-settlement"
  - "Pendle Documentation, Arbitrage with CrossEx — Overview (Boros), https://docs.pendle.finance/boros-docs/arbitrage-with-crossex/overview"
  - "FMZ Digest 11102, 资金费率差能不能赚到钱？用 Boros 把三腿、四腿算清楚 (2026-12-01), 发明者量化-小小梦, https://www.fmz.com/digest-topic/11102（作者自述，未经独立审计）"
updated: 2026-12-19
summary: "Boros 把浮动资金费率换成固定 APR 或两所费率差；四腿锁定跨所费率差，三腿用 Spread 市场表达同一差额，须按同一到期、名义与计费起点逐期算净额并显式扣除全部成本。"
---

# Boros 资金费率利率空间：三腿/四腿到期净额、计费起点与保证金错配

> **核心判断**：Boros 把浮动资金费率换成固定 APR 或两所费率差；四腿锁定跨所费率差，三腿用 Spread 市场以一条 Boros 腿表达同一差额，但两条路径的腿数、保证金、报价与费用不同，必须按同一到期、名义与计费起点逐期算净额。文中的费率与净额均为示例假设或作者自述，未经独立审计，不可外推为普适 Alpha。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 进阶 | 数小时至到期（固定利率互换） | CEX/DEX 永续与 Boros 利率市场 |

## 核心机制与方向

Boros 是建立在永续资金费率上的利率互换市场：**Long** 支付固定 APR、收取浮动资金费率；**Short** 收取固定 APR、支付浮动资金费率。负资金费率仍带符号代入，不能取绝对值。官方结算公式为：

- Long 现金流：$\text{Size} \times (\text{Floating} - \text{Fixed}) \times \text{Settlement Period}$
- Short 现金流：$\text{Size} \times (\text{Fixed} - \text{Floating}) \times \text{Settlement Period}$

Boros 的成交 APR 是成交订单隐含 APR 的平均值；浮动端由链下机器人抓取 CEX/DEX 资金费率，经 FundingRateVerifier 用 Chainlink Data Streams、ChaosLabs Risk Oracle 或 Pendle oracle 三选一验证后写入 FIndex Oracle 累计指数；结算不跳过，异常时有追赶宽限期，之后由管理员合并处理（Pendle 官方文档）。

## 四腿与三腿的到期净额

### 1. 四腿路径

四腿结构为：在 A 所永续做空、B 所永续做多，同时用两条 Boros 腿固定两所资金费率差（做空 A 所 Boros 资金费率市场（收固定、付浮动）、做多 B 的 Boros 固定利率）。Pendle CrossEx 示例为 10 YU BTC Hyperliquid 资金费率按 8% 隐含 APR 做空、10 YU BTC Binance 资金费率按 4% 隐含 APR 做多，再加两所 10 BTC 反向永续，理论上锁定 4% 年化价差直至 Boros 到期（未计费用、保证金、基差、强平与执行成本）。

四腿到期净额按每条 Boros 腿各自的剩余期限计算：

$$\text{Net}_{4\text{-leg}} = N \times (\text{APR}_{\text{recv}} \times T_{\text{recv}} - \text{APR}_{\text{pay}} \times T_{\text{pay}}) - \text{Cost}$$

其中 $T_{\text{recv}}$ 与 $T_{\text{pay}}$ 分别从各市场最近一次结算时刻算到到期、以年计（计费天数/365），不能共用同一剩余天数；两端永续腿抵消价格敞口与浮动资金费率，但不抵消保证金与费用，Cost 为全部成本。

### 2. 三腿路径

三腿结构为：A 所永续做空、B 所永续做多、在 Spread 市场做空 A−B 固定利差（具体方向以接收固定利差/支付浮动利差为准）。其净额为：

$$\text{Net}_{3\text{-leg}} = N \times \text{Spread}_{\text{APR}} \times T - \text{Cost}$$

Spread 市场按较慢结算腿的周期结算，较频繁腿取期间均值（官方规则：Binance 每 8 小时、Hyperliquid 每 1 小时，Spread 用较慢腿周期并平均较频腿），因此 $T$（以年计，计费天数/365）与四腿的逐腿计费起点可能不同。

### 3. 算例：10 万美元名义、6 美元/期

作者示例（FMZ 11102，作者自述）设每腿名义 10 万美元，收 A 固定 0.010%/期、付 B 固定 0.004%/期，固定差为 0.006%/期，即每期 6 美元：

- 当 A/B 浮动分别为 0.020%/0.006% 时，两条永续腿与 Boros 收付合并后仍为 6 美元/期；
- 当 A/B 浮动反转为 0.002%/0.008% 时，固定差仍为 6 美元/期；
- 三腿用 Spread 市场固定 0.006%/期表达同一差额，两种浮动情景下同样约为 6 美元/期。

可见固定的是合约利差，不是价格或收益保证；浮动费率反转只影响永续腿与 Boros 腿的内部收支，不改变已锁定的固定差。

## 成本覆盖与计费起点

全部成本包括：Boros 开仓费、整期结算费、两所永续开平仓费、往返盘口成本，以及首次入场、Gas 与兑换预留。均摊覆盖天数定义为：

$$\text{CoverDays} = \frac{\text{UpfrontCost}}{(\text{Gross} - \text{SettleFee}) / \text{Days}}$$

其中分子 `UpfrontCost` 为一次性费用（开仓费 + 永续费 + 盘口 + 预留，不含结算费），以区别于全成本 `Cost`。若均摊日收入不超过 0，则无论名义多大都无法覆盖成本。作者算例（作者自述）按永续 0.04%/次成交计：两条永续腿各开、平一次，共 4 次成交，10 万美元名义永续费用合计 160 美元；以 6 美元/期计算，仅覆盖永续开平仓费用就需要约 27 期（$\frac{160}{6} \approx 26.67$，向上取整为 27 期）。在作者 30 天示例（每腿名义 1 万美元、A 收 8% / B 付 4% 年化、计费起点分别在 0.5h / 2.5h 前、示例假定开仓费 0.05% 与结算费 0.10% 年化）下：四腿净额约 +10.3373 美元、成本覆盖约 20.05 天；三腿约 +11.7537 美元、覆盖约 19.04 天（均为作者自述，未经独立审计）。

> **费率口径**：FMZ 11102 中出现的 0.05% 年化开仓费与 0.10% 年化结算费是**示例假设，非 Pendle 官方费率表**，不得当作 Boros 默认费率；实际费率以协议与所在市场为准。

计费起点差异：Boros 的计费周期为到期时间减去各市场最近一次结算时间。作者例中 A 腿最近结算在 0.5 小时前、B 腿在 2.5 小时前（即 B 的计费期比 A 多 2 小时），意味着同样到期日的两条腿在首期与末期覆盖的小时数不同；用统一剩余天数会把首期计费时长算错（多出 0.5 / 2.5 小时）。作者 2026-12-01 仪表盘快照（三腿 2027-01-29 约 +16.59 美元；三腿 2026-12-25 约 −3.04 美元；四腿 2026-12-25 约 −7.45 与 −38.26 美元）也说明正固定利差仍可能因剩余期限和成本导致净额为负，快照仅为作者自述历史报价，不可外推。

## 三腿 vs 四腿决策表

| 维度 | 四腿（两所永续 + 两条 Boros） | 三腿（两所永续 + 一条 Spread Boros） |
|---|---|---|
| 期限匹配 | 两条 Boros 腿可各有到期与计费起点 | 单一 Spread 腿，写死一种利差组合 |
| 报价与流动性 | 依赖两条单所资金费率腿的报价深度 | 依赖 A−B Spread 市场报价与深度 |
| 保证金 | 两所永续保证金独立；CrossEx 可统一保证金但仍是实验性开源工具 | 同样有两所永续腿的保证金错配 |
| 费用 | 两条 Boros 腿开仓/结算费 + 四处永续费用 | 一条 Boros 腿费用 + 永续费用，通常腿数更少 |
| 结算频率 | 两腿各自周期，需分别累计指数 | 按较慢腿周期结算并平均较频腿 |
| 腿数与操作风险 | 四腿，任一腿失败或延迟都破坏中性 | 三腿，少一条 Boros 腿但仍有执行与对账复杂度 |
| 适用性 | 需要对两所资金费率分别定价、可承受多腿运维 | 需要直接交易交易所间利差且接受 Spread 报价约束 |

## 失效方式、风险与边界

- **不是无风险固定收益**：价格、汇率、两所基差、保证金与提前平仓估值都会改变实现收益；提前平仓依赖利率仓估值，可能无法按理论价退出。
- **保证金独立与单腿强平**：两所保证金不实时互抵时，单边剧烈波动会先强平亏损腿；即使使用 CrossEx 统一保证金，也只是把单边价格风险换成两所价差风险，且工具为实验性开源、会用真实资金下真实订单，不保证对所有账户开放。
- **结算侵蚀与标记价无关的强平**：Boros 保证金要求随到期临近而下降，但持续支付价外结算会侵蚀抵押品，可能在标记价未动时触发强平。
- **币本位与稳定币错配**：币本位结算、USDC/USDT 换算与两所计价币差异会引入额外敞口，不能按 1:1 记账。
- **首尾结算与频率错位**：Binance 8 小时、Hyperliquid 1 小时、Spread 取较慢腿并平均较频腿；忽略最近结算时间会把计费天数算错。
- **示例与作者自述边界**：0.05%/0.10% 只是示例假设；文中的算例、仪表盘快照与净额均为作者自述或官方规则引用，未经独立复现，不构成官方费率表或收益承诺。

## 关联卡片

- [跨交易所资金费率套利与跨所保证金/强平错配](crypto-cross-exchange-funding-arb.md)：对照浮动永续对永续套利与 Boros 固定利率互换在保证金和强平机制上的差异。
- [期现资金费率基差套利](funding-rate-basis.md)：补充单所现货与永续腿的基差和资金费口径，作为三腿/四腿之外的基准。
- [永续合约资金费率、标记价格算法与 ADL](../../04-execution-microstructure/perp-funding-mark-algorithm-design-and-adl.md)：提供资金费率结算频率、标记价格与 ADL 机制背景。
- [永续合约无套利定价与 RMA 收敛收益](perpetual-futures-no-arbitrage-pricing-and-rma.md)：解释永续定价锚与资金费率长期均衡。
- [Perp DEX 做市微结构与费率/延迟权衡](../../04-execution-microstructure/perp-dex-market-making-microstructure-and-fee-latency-tradeoff.md)：补充 DEX 费率与延迟环境，便于评估不同结算周期的执行成本。
