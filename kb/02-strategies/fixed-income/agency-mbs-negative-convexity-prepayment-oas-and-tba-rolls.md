---
id: strat-agency-mbs-negative-convexity-prepayment-oas-tba
title: "Agency MBS 量化：负凸性、提前偿付 OAS、UMBS TBA 与 Dollar Roll 融资"
domain: 02-strategies
subdomain: fixed-income
kind: strategy
markets: [agency-mbs, rates]
tags: [agency-mbs, negative-convexity, prepayment, oas, tba, dollar-roll, convexity-hedging, fixed-income]
evidence: peer-reviewed
sources:
  - "Song, Z. & Zhu, H. (2019). Mortgage Dollar Roll. Review of Financial Studies, 32(8), 2955-2996."
  - "FHFA / Freddie Mac / Fannie Mae UMBS Single Security Initiative (effective 2019-06-03) & FICC MBSD / SIFMA TBA Good Delivery Guidelines."
  - "Hanson, S. G. (2014). Mortgage Convexity. Journal of Financial Economics, 113(2), 270-299."
  - "Malkhozov, A., Mueller, P., Vedolin, A. & Venter, G. (2016). Mortgage Risk and the Yield Curve. Review of Financial Studies, 29(5), 1220-1253."
  - "Board of Governors of the Federal Reserve System (2023-04-28). Review of the Federal Reserve's Supervision and Regulation of Silicon Valley Bank."
  - "Direct GitHub API source audit (2026-12-12). glennmschultz/BondLab, GPL-3, dormant since 2021-05, R mortgage files."
updated: 2026-12-12
summary: "把提前偿付路径、OAS、TBA 交付选择和 Dollar Roll 隐含融资放进同一现金流账本，才能将 MBS 的票息收入与负凸性、CTD 和流动性风险分开。"
---

# Agency MBS 量化：负凸性、提前偿付 OAS、UMBS TBA 与 Dollar Roll 融资

> **核心判断**：Agency MBS 的收益来源与风险来源同时由借款人期权决定。静态 spread 或 TBA 远期价差只有在提前偿付路径、交付池选择和融资续作都可兑现时，才构成可交易的净 carry。

## 核心机制与负凸性

固定利率无罚金按揭允许借款人在利率下降时再融资或搬家。对投资人，Agency MBS 可抽象为

$$
\mathrm{MBS}=\mathrm{option\!\!-free\ amortizing\ bond}-\mathrm{borrower\ American\ call}.
$$

投资人持有摊销债并卖出借款人的提前偿付权。利率下降时，债券价格上行被提前偿付和现金回收压制，产生 **Compression Risk**。利率上升时，再融资变得不划算，偿付速度下降，现金流向远期延伸，产生 **Extension Risk**。

给定收益率冲击，长期固定利率 MBS 的有效久期会随利率状态变化。利率下降后的久期收缩会让投资者失去原本的久期，利率上升后的久期拉长又迫使其在最差时点补久期。有效久期和凸性定义见关联卡片，这里只讨论期权现金流如何让符号反转。

Hanson（2014）与 Malkhozov、Mueller、Vedolin、Venter（2016）把这种负凸性连接到宏观期限溢价。MBS 持有人在收益率上升时卖出国债或 Pay Fixed 互换以对冲久期拉长。对冲订单会增加利率上行压力和波动率，形成顺周期反馈。美联储巨量持仓或深度虚值的借款人期权会使反馈钝化，不能把机制强度视为常数。

## 提前偿付度量与路径动力学

令月初未偿本金为 $B_{m-1}$，当月计划摊还为 $S_m$，非计划提前偿还为 $P_m$。在剔除计划摊还后，单月死亡率（SMM）为

$$
\mathrm{SMM}_m=\frac{P_m}{B_{m-1}-S_m}.
$$

将稳定的月度 SMM 换算为年化 CPR，或由 CPR 反推 SMM，必须使用复合关系

$$
\mathrm{CPR}=1-(1-\mathrm{SMM})^{12},
\qquad
\mathrm{SMM}=1-(1-\mathrm{CPR})^{1/12}.
$$

例子是 SMM 为 1%，则 CPR 约为 $1-0.99^{12}=11.36\%$，不能写成 12%。CPR 是比例，不能直接与本金相乘而跳过计划摊还、当月剩余本金和服务费。

100% PSA 是一个基准速度曲线。前 30 月每月 CPR 增加 0.2 个百分点，第 30 月达到 6.0% CPR。第 30 月以后维持 6.0%。如果模型把第 31 月继续增加 0.2 个百分点，就已不再是 100% PSA。

### 影响提前偿付的状态变量

- **再融资 S 曲线**：当前按揭票面相对可得再融资率的 incentive 先提高再融资概率，利差过小时还受申请、房产和服务商容量限制。
- **住房周转**：搬家和出售带来与利率无关的提前偿付季节性，春季高、秋冬低的模式会改变 TBA carry 的月度比较。
- **LTV 约束**：房价下跌或高 LTV 使借款人无法以足够低成本再融资，利率 incentive 不等于可实现的 prepaid loan 数量。
- **Burnout**：已经在较低利率窗口中提前偿付的借款人离开池子，留下对再融资不敏感的借款人。相同的 incentive 在老池和新池的响应不同。

池级模型至少保留贷款年龄、票息、地理和服务商分组的状态。把当月实际 CPR 直接作为下一月常数，会丢失利率路径和池内选择。

## OAS 定价与有效风险

在无套利利率树或风险中性路径上生成利率路径 $k$。给定路径上的动态提前偿付模型，现金流为 $CF_{k,t}(\text{Path}_k)$。以基准曲线短率 $r_{k,t}$ 和年化 OAS $o$ 折现，模型价格为

$$
P(o)=\frac{1}{K}\sum_{k=1}^{K}\sum_t CF_{k,t}(\mathrm{Path}_k)
\exp\left[-\sum_{u\le t}(r_{k,u}+o)\Delta u\right].
$$

用市场价解 $P(o)=P_{\rm mkt}$。OAS 的单位是年化利率，$\Delta u$ 以年计。若模型用预付概率的历史测度而折现路径是风险中性测度，所得 OAS 会混合模型误差与风险溢价。

同一现金流框架下，Z-spread 是把单一 spread 加在静态零息曲线上的结果。按此约定

$$
\mathrm{Option\ Cost}=\mathrm{Z\!\!-Spread}-\mathrm{OAS}.
$$

提前偿付期权价值为正时，Z-spread 通常高于 OAS。若结果为负，先检查报价是 clean 还是 dirty、路径是否含 servicing 与 guarantee fee、Z-spread 和 OAS 是否采用同一曲线，再解释成经济信号。

### 有效久期与有效凸性

以基准曲线平行平移 $\pm\Delta y$，并每次重新生成路径现金流。令 $P_0=P(y)$，则

$$
D_{\rm eff}=-\frac{P(y+\Delta y)-P(y-\Delta y)}{2P_0\Delta y},
$$

$$
C_{\rm eff}=\frac{P(y+\Delta y)+P(y-\Delta y)-2P_0}{P_0(\Delta y)^2}.
$$

收益率用小数，例如 50 bp 是 $\Delta y=0.005$。若利率上升使提前偿付变慢，$P(y+\Delta y)$ 会比固定现金流债的价格更低，且 $C_{\rm eff}$ 可以为负。若只对折现因子平移、固定所有 prepayment，就会测到债券凸性而非 MBS 有效凸性。

## UMBS TBA 与 Dollar Roll

2019-06-03 起，Fannie Mae 与 Freddie Mac 统一为 UMBS 单一证券，并采用 55 天支付延迟。TBA 合约在成交时通常只确定发行人、期限、票息、价格、面值和结算月 6 项约定，卖方在规则允许的池中选择交割品。

FICC MBSD / SIFMA Good Delivery 规则把池选择权变成可定价的 CTD 期权。结算前 2 个营业日为 48-Hour Day，卖方在 15:00 ET 前通知池号。每 \$1M 面值最多交付 3 个池，面值容差为 ±0.01%。买方收到的是满足规则的池组合，不能把成交时误认为已经知道最终借款人构成。

一个 TBA 多头的持有回报要拆成票息、预计本金回收、远期价格变化、结算延迟与融资。若远期月间价差允许卖近月、买远月，Dollar Roll 的隐含融资率（IFR）是用近远月 TBA 价格和支付时点反推出的融资回报。它不等于无担保资金利率，也不等于实际 repo 报价。

Song & Zhu（2019）定义 Dollar Roll Specialness 为

$$
\mathrm{Specialness}=R_{\rm repo}-\mathrm{IFR}.
$$

因此实际 repo 为 4%，IFR 为 5% 时，Specialness 为 $-1\%$。在 2.5% 票息组，实证区间从低谷 $-4.81\%$ 到峰值 $+5.13\%$。这些是隐含融资特殊性的 Gross 区间，不是扣除 bid-ask、保证金、滚动失败和资金成本的净收益。

池间提前偿付速度离散度增加一个标准差，会使 Specialness 上升 41 bp。机制是卖方可以把较差的池留给买方、把更有价值的池留在手中，远期重新交割包含 CTD 逆向选择溢价。用单一池级 CPR 替代速度分布会漏掉这项交付选择。

### 交付、融资与会计边界

Dollar Roll 的交易账本应同时记近月交割、远月收货、预期本金、TBA pool composition 和实际 repo。Dollar Roll 的表外出售与担保融资会计边界不能自动转化成私募或债基的杠杆豁免，需按实体、控制权、回购承诺和会计意见另行审计。

Gross carry 是远期价格、票息和预期本金的未扣费合计。Net carry 还要扣除 repo、haircut 对现金的机会成本、保证金、交易费、结算失败、池选择损失与对冲成本。若使用 IFR 已经隐含某项资金假设，不要再重复扣一遍同一项 repo。

## 凸性对冲与 SVB 反例

当收益率上升时，负凸性持仓的久期延长。被动对冲往往是卖出国债、卖出期货或 Pay Fixed 互换。市场若同时有大量 MBS、保险和银行资产在做同一件事，个体风险控制会汇聚成期限供给冲击。

2023 年 3 月 SVB 是资产负债表风险的反例。美联储 2023-04-28 的监管复盘记录，SVB 年底 HTM 证券摊余成本为 \$91.3B，约占投资组合 78%，且以长久期 Agency MBS 为主。2022 年底 HTM 未实现亏损为 \$15.1B，市值为 \$76.2B。SVB 在 2022 年解除利率对冲，2023-03-09 单日出现 \$42B 提现请求，随后迅速倒闭。

这些数字是监管复盘中的资产与流动性事实，不是 MBS 策略的毛收益或净收益。分析 MBS 组合时应同时压力测试市场价值、HTM 会计分类、未对冲久期、抵押品和单日现金缺口。

## 失效边界与实盘陷阱

- **模型错配**：OAS 依赖利率路径、预付函数、费用和服务商状态。用一个平行利率冲击、固定 CPR 计算的 spread 不能代表路径依赖的净收益。
- **Extension 流动性**：利率上升导致久期拉长时，对冲规模在最差的市场深度下增加。若 repo haircuts 和 TBA margin 同时上升，正的静态 carry 可能支付不了现金保证金。
- **CTD 逆向选择**：TBA 买方得到规则合格池而非指定池。速度离散度上升会提高重新交割的选择价值，不能用平均 CPR 回测 Dollar Roll。
- **融资假设**：IFR 高于 repo 时 Specialness 为负。若把 Specialness 符号写反，会把融资劣势误判成收益。若远期价格没有足够流动性，IFR 只是不可成交的模型数字。
- **策略证据边界**：华尔街借款人级 FICO、服务商和再融资模型属于商业黑盒。公开池级模型的实盘净夏普仍是 Unverified，不能从 BondLab 教学源码推导。

## 开源实现与检查清单

- [ ] 审计 `glennmschultz/BondLab`（GPL-3，2021 年 5 月后停更，仅 8 星，适合 R 教学参考）的 `R/PrepaymentModel.R`、`R/MortgageOAS.R`、`R/MortgageEffectiveMeasures.R` 与 `R/DollarRoll.R`。
- [ ] 逐路径记录短率、提前偿付、计划摊还、担保费、服务费、OAS 和现金流，检查 $P(y+\Delta y)$ 与 $P(y-\Delta y)$ 是否使用同一随机种子和路径数。
- [ ] 用 SMM 为 1% 的例子确认 CPR 约 11.36%，用 2.5% 票息组确认 Specialness 的定义是 $R_{\rm repo}-\mathrm{IFR}$。
- [ ] 对 4% repo、5% IFR 的情景记录 $-1\%$ Specialness，并把它列为 Gross 融资差而非 Net 策略回报。
- [ ] 复核 48-Hour Day、15:00 ET 通知、每 \$1M 三池上限和 ±0.01% 面值容差，按当时规则重放 CTD 交割。
- [ ] 对照 SVB 压力情景计算保证金、对冲和一日现金缺口，避免用 HTM 账面分类掩盖经济损失。

## 关联卡片

- [DV01、KRD 与凸性残差](../../05-risk-portfolio/fixed-income-risk-units-dv01-krd-convexity.md)
- [国债现券与期货基差及融资约束](../multi-asset/treasury-cash-futures-basis-and-fi-arbitrage.md)
- [风险平价](../multi-asset/risk-parity.md)
- [随机波动率、Heston、SABR 与 QuantLib](../../01-foundations/stochastic-volatility-heston-sabr-and-quantlib.md)
