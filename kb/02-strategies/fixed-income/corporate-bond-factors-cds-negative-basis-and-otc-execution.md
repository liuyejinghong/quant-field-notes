---
id: strat-corporate-bond-factors-cds-negative-basis-otc
title: "公司债横截面因子、CDS 负基差套利与 TRACE 场外执行微结构"
domain: 02-strategies
subdomain: fixed-income
kind: strategy
markets: [fixed-income, credit]
tags: [corporate-bond, credit-spread, factor-investing, ipca, cds, negative-basis, fallen-angels, transaction-cost]
evidence: peer-reviewed
sources:
  - "Israel, R., Palhares, D. & Richardson, S. (2018). Common Factors in Corporate Bond Returns. Journal of Investment Management, 16(2), 17-46."
  - "Kelly, B., Palhares, D. & Pruitt, S. (2023). Modeling Corporate Bond Returns. Journal of Finance, 78(4), 1967-2008."
  - "Bai, J. & Collin-Dufresne, P. (2019). The CDS-Bond Basis. Financial Management, 48(2), 417-439."
  - "Ellul, A., Jotikasthira, C. & Lundblad, C. T. (2011). Regulatory Pressure and Fire Sales in the Corporate Bond Market. Journal of Financial Economics, 101(3), 596-620."
  - "Edwards, A. K., Harris, L. E. & Piwowar, M. S. (2007). Corporate Bond Market Transaction Costs and Transparency. Journal of Finance, 62(3), 1421-1451."
  - "O'Hara, M. & Zhou, X. (2021). Anatomy of a Liquidity Crisis: Corporate Bonds in the COVID-19 Crisis. Journal of Financial Economics, 142(1), 46-68."
  - "FINRA Rule 6730 / SEC Approval Order SR-FINRA-2025-008 (September 2025)."
  - "Direct GitHub API source audit (2026-12-12). lballabio/QuantLib, ql/instruments/creditdefaultswap.hpp, QuantLib modified BSD."
updated: 2026-12-12
summary: "公司债因子先用 DTS 中性化和 IPCA 找横截面补偿，再用可借券、CDS 条款、回购和 TRACE 成交成本判断毛优势能否变成净收益。"
---

# 公司债横截面因子、CDS 负基差套利与 TRACE 场外执行微结构

> **核心判断**：公司债横截面信号的主要风险在兑现路径。纸面 spread、CDS 报价和因子回报必须经过流动性、监管火售、融资 haircuts 与执行时序，才能成为可交易的净收益。

## 核心机制与因子组合

公司债的横截面比较首先按风险尺度归一化。令债券 $i$ 的 spread duration 为 $D^{s}_i$，信用利差为 $s_i$，则 DTS 定义为

$$
\mathrm{DTS}_i=D^{s}_i s_i.
$$

$D^{s}_i$ 以年计，$s_i$ 为小数，DTS 是无量纲的一阶信用风险尺度。若利差上升 $\Delta s_i$，近似价格回报为 $-D^{s}_i\Delta s_i$。把目标组合的 DTS 预算写成零，才能比较债券特征而不只是买到高 spread、高风险组合。DV01、KRD 和二阶利率风险见关联卡片。

Israel、Palhares 与 Richardson（2018）把公司债因子分为 Carry、Defensive、Momentum、Value，并用 DTS 进行风险中性化。其等风险多因子多空组合的**毛夏普**达到 2.19。该数未扣成本，不能直接当成投资者可得净夏普。低换手纯多头在加入成本后显著回落，说明每单位波动率对应的交易摩擦是结构瓶颈。

定义组合 $w$ 的持有期毛超额收益 $R^{\rm gross}_{t+1}$，执行和持仓成本 $C_{t+1}$，则

$$
R^{\rm net}_{t+1}=R^{\rm gross}_{t+1}-C_{t+1},
\qquad
\mathrm{Sharpe}=\frac{\mathbb E[R]}{\sqrt{\mathrm{Var}(R)}}\sqrt{A}.
$$

其中 $R$ 为超额收益（相对无风险利率或基准融资成本），$A$ 是年化期数。把所有收益乘以常数会同比例改变分子和分母，Sharpe 不变。交易成本不应只从均值扣除后仍用未扣费波动率而不说明口径，危机成本还会改变尾部和分母。

### IPCA 的条件暴露

Kelly、Palhares 与 Pruitt（2023）的工具变量主成分分析（IPCA）让公司特征决定时间变化的因子暴露。抽象写为

$$
r_{i,t+1}=\mu_{i,t}+z_{i,t}^{\top}\Gamma f_{t+1}+\varepsilon_{i,t+1},
$$

其中 $z_{i,t}$ 是已知特征，$\Gamma$ 是时不变的特征到因子暴露映射矩阵（使载荷 $z_{i,t}^{\top}\Gamma$ 随特征时变），$f_{t+1}$ 是潜在因子回报。排序时要把特征、价格、TRACE 成交和估计窗口截到信号时点，不能让后来的降级或成交信息回写过去。

该研究样本外五分位多空组合的**毛夏普**为 3.5，扣除 Choi-Huh 交易成本后的**净夏普**为 1.4，缩水约 60%。这组数字对应研究定义的样本外排序与成本模型，不能外推成单名债券、实时 RFQ 或今日市场的净收益保证。

## CDS 负基差套利

定义现金债信用利差为 $S_{\rm cash}$，同一参考实体、期限和回收约定的 CDS par spread 为 $S_{\rm CDS}$。本文采用

$$
\mathrm{Basis}=S_{\rm CDS}-S_{\rm cash}.
$$

Basis 为负时，CDS 保护较便宜或现金债信用利差较宽。典型方向是买现金债、买 CDS 保护、融资持有现金债，等待现金债 spread 收窄或两个合同现金流收敛。这个方向的名义、久期、回收率、票息和违约支付必须逐笔配平。

简化的融资后持有收益可以记为

$$
\Pi_{\rm net}\approx (S_{\rm cash}-S_{\rm CDS})-c_{\rm repo}-c_{\rm haircut}-c_{\rm capital}-c_{\rm counterparty}-c_{\rm execution}-c_{\rm event}.
$$

第一项是负基差的**毛利差**。其余项目是年化小数成本，若总成本超过毛利差，扣费净收益为负。价格折价和 par recovery 不是同一个单位，不能把现券面值赔付直接套进 CDS 的拍卖回收。

### 四条非对称死线

Bai & Collin-Dufresne（2019）把负基差的横截面和危机行为归结为多种摩擦共同作用。

1. **回购与 haircut**。现金债需要融资。haircut 从 5% 升到 20% 时，同样的本金需要更多现金，融资利差也可能上升。若资金方在最差时点收缩，负基差不会等持有者准备好才平仓。
2. **Par 与 price 错配**。等面值负基差（买面值 100、市价 $P$ 的现券并买 100 名义 CDS 保护）在回收率 $R$ 下违约的瞬时跳空损益为 $(R-P)+(100-R)=100-P$：**溢价债**（$P>100$）违约直接产生 $-(P-100)$ 亏损（即便按市值放大 CDS 名义仍残留负向回收敞口 $R(1-P/100)<0$）；**折价债**（$P<100$）等面值配平虽有 $+(100-P)$ 跳空正收益，但需按面值 100 付保费而仅按 $P$ 融资（按市值缩减 CDS 名义则残留 $+R(1-P/100)$ 回收敞口），两者均叠加 CTD 交割回收差。
3. **信用事件和 CTD**。ISDA 信用事件拍卖、重组条款以及 Mod-R、Mod-Mod-R 影响哪些债能交割。保护买方获得的是条款定义下的支付，不是任意现券的即时 par 赔付。
4. **对手方信用风险**。保护卖方、融资方或清算链的失效会在最需要对冲时削弱保险。保证金变动还可能迫使双腿不同步退出。

开仓前把信用事件日历、可交割券、报价有效期、回购到期日和保证金现金写进状态机。只有当事件发生顺序仍然可融资，才把 Basis 归入套利而不是便宜的信用风险。

## Fallen Angels 与监管火售

Ellul、Jotikasthira 与 Lundblad（2011）研究了 BBB 降到 BB 的 fallen angels。他们使用 1,179 次降级事件与 NAIC 险资持仓，发现监管资本压力会触发机构强制卖出，价格出现暂时性错位并随后逐步反转。

交易规则应拆成两段。降级进入监控名单时，不先假设回归。先估计保险人、指数与 mandate 的被迫卖出量，再检查发行人现金流、再融资与违约概率是否同时恶化。系统性违约周期中，低价可能是价值陷阱，均值回归因子需要信用质量过滤。

降级事件的信号收益按两种口径记录。持仓中价变化加票息是**毛收益**。扣除买入卖出价差、冲击、融资、仓位限额与事件期间无法成交的损失后，才是**净收益**。反转平均值不提供净收益保证。

## TRACE 执行与危机成本反转

Edwards、Harris 与 Piwowar（2007）的常态 TRACE 证据显示，交易成本随交易规模增加而明显下降，零售 odd-lot 的单位成本高于机构 block，透明度提高后成本下降。这个常态排序不能机械搬到压力市场。

O'Hara & Zhou（2021）记录了 2020 年 3 月的逆转。交易商削减库存，大单折扣方向反转，电子化全对全 customer-to-customer（C-to-C）RFQ 的单边成本峰值达到 165 bp，超过 customer-to-dealer（C-to-D），直至 Fed 宣布 PDCF/SMCCF。165 bp 是交易成本峰值，不是策略毛收益或策略净收益。

执行时序是：客户发起 RFQ，交易商先评估库存与资本，C-to-D 报价收缩或拒绝，C-to-C 才承担双边搜索，最后成交价反映库存和流动性期权。把危机中已完成成交的成本平均到平静期，不能描述未成交订单的拒单风险。

监管报告时钟也会影响可见信息。SEC 在 2025 年 9 月批准 `SR-FINRA-2025-008`，永久维持 FINRA Rule 6730 的 15 分钟外限，撤回 2024 年的一分钟新规，并新增 Rule 6730.08 的资管账户分配聚合申报。回测 TRACE 时按成交时间模拟可见延迟，不能把未来聚合分配反向写入下单时点。

## 精确规则与数据流程

1. 在每个信号时点筛选可交易债券，保存评级、剩余期限、票息、发行规模、TRACE 最新成交及其时间戳。对陈旧报价设最大年龄，不用回测结束后清洗。
2. 先以 DTS 或预设信用风险预算缩放腿，再按利率 DV01、行业、发行人和现金占用约束求解。权重单位是面值或市场价值，DTS 与 DV01 不能直接相加。
3. 对因子组合分开保存中价毛收益、成交价实现收益、显性费用、融资、借券、资本和未成交订单的机会成本。
4. 对 basis 交易逐日盯住 CDS upfront、running spread、现券 clean/dirty price、应计、回购 haircut、保证金与合同条款。违约事件按当时可见交割篮子重放。
5. 报告 Gross、Net、净夏普和最大资金缺口。若使用异步交易，给出 cash leg、CDS leg 和保护卖方暴露的各自成交时间。
6. 把 RFQ 的报价、拒单、成交和分配逐事件存档。成交后的 TRACE 时间戳用于验证报告延迟，不用于提前生成信号。
7. 把发行人、行业和评级约束与资金方可借额度分开求解，任何一项约束触发时记录未成交的机会成本。

## 失效边界与实盘反例

- **融资断裂**：2008 年式的压力环境中，负基差可能从宽到更宽。若 haircut 上升触发现金追加，卖出现券会扩大现券 spread，保护腿未必同步成交。
- **危机滑点非线性**：平静期大单成本较低，不能用线性规模曲线外推 2020 年 3 月。对仓位做成交冲击压力，至少单独加入 C-to-C 成本跃升和拒单状态。
- **裸卖空不可行**：公司债卖空需要借券，很多券不稳定可借。若无法锁定券源，不要用“卖现券 + 卖 CDS 保护”模拟无摩擦的正基差套利（注意：“卖现券 + 买 CDS 保护”两腿同为做空信用，并非基差对冲）。CDX 或国债期货可作为部分风险替代，但会引入指数成分、基差和利率风险。
- **事件风险**：Mod-R、Mod-Mod-R、CTD 和对手方风险会在信用事件时集中兑现。把保护合同当成现金债的完全保险会低估跳跃损失。
- **报告延迟**：15 分钟外限和 Rule 6730.08 聚合账户申报改变了数据可见时序。用发布后的 TRACE 记录估计即时可得报价，会夸大执行质量。

## 开源实现与检查清单

- [ ] 审计 `lballabio/QuantLib` 的 `ql/instruments/creditdefaultswap.hpp`，核对标准 CDS 现金流、保护腿、风险积分和日计数接口。源码许可证为 QuantLib modified BSD。
- [ ] 每次因子排序固定信号截点，保留评级迁移、NAIC 持仓、TRACE 时间戳和交易成本估计版本。
- [ ] 用具体的正负 basis 例子重算方向。若 $S_{\rm CDS}=150$ bp、$S_{\rm cash}=200$ bp，Basis 为 $-50$ bp，扣费成本为 60 bp 时净 carry 为 $-10$ bp。
- [ ] 以 165 bp 单边成本压力测试 C-to-C 执行。将该成本作为危机观测，不把它当作正常期固定费用。
- [ ] 复核所有夏普使用相同年化频率与 Gross/Net 口径，另报未成交订单和资金峰值。

## 关联卡片

- [跨资产信用到股票信息扩散](../multi-asset/credit-to-equity-and-cross-asset-spillovers.md)
- [可转债套利与慢速资本](../multi-asset/convertible-bond-arbitrage-and-slow-moving-capital.md)
- [DV01、KRD 与凸性残差](../../05-risk-portfolio/fixed-income-risk-units-dv01-krd-convexity.md)
- [Fallen Angels 强制卖出与 ETF 实现](fallen-angels-hy-forced-selling-and-etf-implementation.md)
