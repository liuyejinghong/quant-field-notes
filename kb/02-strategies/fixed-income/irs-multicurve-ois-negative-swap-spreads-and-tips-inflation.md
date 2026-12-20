---
id: strat-irs-multicurve-ois-negative-swap-spreads-tips
title: "利率互换多曲线、负互换利差、TIPS 通胀错价与 Swaption 波动率立方体"
domain: 02-strategies
subdomain: fixed-income
kind: strategy
markets: [fixed-income, rates]
tags: [interest-rate-swap, sofr, ois, multi-curve, negative-swap-spread, tips, swaption, fixed-income]
evidence: peer-reviewed
sources:
  - "Federal Reserve Bank of New York (2024-11-25). SOFR Methodology Modifications."
  - "ISDA / ARRC (2021-03-05). IBOR Fallbacks Spread Adjustment Fixing."
  - "ECB EUR Short-Term Rate (EURSTR / ESTR) & Ametrano, F. M. & Bianchetti, M. (2013), Everything You Always Wanted to Know About Multiple Interest Rate Curve Bootstrapping, SSRN 2219548."
  - "Boyarchenko, N., Gupta, P., Steele, N. & Yen, J. (2018). Negative Swap Spreads. FRBNY Economic Policy Review, 24(2), 1-14."
  - "Klingler, S. & Sundaresan, S. (2019). An Explanation of Negative Swap Spreads: Demand for Duration from Underfunded Pension Plans. Journal of Finance, 74(2), 675-710."
  - "Fleckenstein, M., Longstaff, F. A. & Lustig, H. (2014). The TIPS-Treasury Bond Puzzle. Journal of Finance, 69(5), 2151-2197."
  - "Pinter, G. (2023). An Anatomy of the 2022 Gilt Market Crisis. Bank of England Staff Working Paper No. 1,019."
  - "Hagan, P. S., Kumar, D., Lesniewski, A. S. & Woodward, D. E. (2002). Managing Smile Risk. Wilmott Magazine, Sep 2002, 84-108."
  - "Direct GitHub API source audit (2026-12-12). QuantLib, tradingtechnologies/Strata, and attack68/rateslib source paths and licenses."
updated: 2026-12-20
summary: "把 OIS 折现、期限投影、通胀指数与波动率报价拆成可对账现金流，才能判断负利差或 BEI 错价是否覆盖保证金与资本约束。"
---

# 利率互换多曲线、负互换利差、TIPS 通胀错价与 Swaption 波动率立方体

> **核心判断**：后 LIBOR 市场的套利单位是抵押品、投影曲线和保证金共同定义的现金流。单看互换率减国债收益率会漏掉折现曲线、交易商资产负债表与尾部流动性。

## 核心机制与多曲线自举

LIBOR 时代把一个远期曲线和一条折现曲线混在一起。多曲线框架把 CSA 约定的抵押品折现因子 $P_d(0,T)$ 与每个浮动期限 $j$ 的远期投影 $F_j(0;T_{i-1},T_i)$ 分开。$P_d$ 是无量纲，远期和固定互换率是年化小数，年计息因子 $\alpha_i$ 是无量纲。

对支付日在 $T_i$ 的固定对浮动互换，简化的平价固定率为

$$
K=\frac{\sum_{i=1}^{n}P_d(0,T_i)\alpha_iF_j(0;T_{i-1},T_i)}{\sum_{i=1}^{n}P_d(0,T_i)\alpha_i}.
$$

分子是折现后的浮动腿金额，分母是折现年金。若把投影曲线误当折现曲线，平价率会在基差显著时系统偏移。自举时先用 OIS 现金流约束 $P_d$，再用各期限的 basis swap 或 IRS 约束 $F_j$，每个节点保留输入报价、解、残差和单调性检查。

### SOFR 与 €STR 的数据边界

NY Fed SOFR 是以美国国债抵押的回购活动为基础的隔夜参考。2024-11-25 修订后，OFR 数据中的中央清算 DVP 回购剔除关联机构交易，并从最低利率 DVP 成交量固定截除 20%，边界成交按比例截断以去除特殊券影响。TGCR 与 BGCR 不受该修订影响。历史回放必须在修订日前后保留版本标识。

€STR 来自货币市场统计（MMSR）的无担保欧元批发隔夜交易。它与 SOFR 的抵押品结构不同，不能只把币种符号换掉就复用流动性、基差和压力参数。

ISDA/ARRC 于 2021-03-05 锁定美元 LIBOR 回退利差，单位为 bp。隔夜、1 周、1 月、3 月、6 月、12 月分别为 0.644、3.839、11.448、26.161、42.826、71.513。迁移现金流时保存原始 tenor、回退触发状态和利差加法位置，不把这些数误当成新的 SOFR 远期。

### 后置复利的现金流

一个观察期由日计数分数 $\delta_k$ 与已确认的日 SOFR $r_k$ 组成。无隔夜缺口时，观察期复合利率为

$$
R_{\rm comp}=\frac{\prod_{k=1}^{m}(1+r_k\delta_k)-1}{\sum_{k=1}^{m}\delta_k}.
$$

若利率为 4% 且 30 日均按 $1/360$ 计息，复合因子约为 $(1+0.04/360)^{30}$，其年化复利率为 $[(1+0.04/360)^{30}-1]/(30/360)\approx 4.0065\%$，略高于 4%（正利率下日度复利严格高于单利）。负利率时因子仍可正，只要每一日 $1+r_k\delta_k>0$。付款日、观察日、lookback、lockout 和小数舍入必须进入现金流对象，不能只在最终年化率上修正。

## 负互换利差与资产负债表价格

定义 10 年负互换利差为

$$
S_{\rm swap}=K_{10Y}-Y_{10Y}^{\rm Treasury}.
$$

例如互换率 3.95%、国债收益率 4.01%，$S_{\rm swap}=-6$ bp。负号说明固定互换腿报价低于国债收益率，但即便采取“买入国债 + 支付固定互换（Pay Fixed）”的套利方向，也不表示自然赚钱。

Boyarchenko、Gupta、Steele 与 Yen（2018）把 Basel III 补充杠杆率约束纳入现金国债加互换套利。主要美国银行的 SLR 例示为 5%–6%。现金资产占用表内总敞口，互换名义与保证金又受资本、融资和压力限额约束。其模型口径下，交易商达到约 15% ROE 需要约 $-54$ bp 的深负 10 年利差。这是资本门槛情景，不是策略实现的毛收益或扣费净收益。

把交易商的单位本金资本成本写作 $c_{\rm cap}$，融资和保证金成本写作 $c_{\rm fund}$，预期交易损失写作 $c_{\rm tail}$，负利差套利的净 carry 可抽象为

$$
\mathrm{NetCarry}\approx -S_{\rm swap}-c_{\rm fund}-c_{\rm cap}-c_{\rm tail}-c_{\rm fees}.
$$

这里利差用小数年化。若 $S_{\rm swap}=-0.0054$，套利毛价差为 54 bp。若资本、融资、尾部和费用合计 60 bp，净 carry 为 $-6$ bp。正的毛价差不是扣费后的净收益。

Klingler & Sundaresan（2019）给出另一侧的需求机制。欠资的 DB 养老金用 30 年收固定互换覆盖负债久期，现金占用小于直接购买长债。交易商承接这一期限需求时会要求资产负债表补偿，长端互换率可以低于国债收益率。用仓位方向解释负利差前，先区分养老金的对冲需求与交易商的套利供给。

## TIPS Breakeven 与通胀错价

### 指数滞后与面值保底

令 $CPI(m)$ 为第 $m$ 个公历月的 NSA CPI-U，$d$ 是参考月内从 1 开始的日序，$D_m$ 是该月天数。按三个月滞后线性插值，参考 CPI 可写为

$$
\mathrm{RefCPI}(m,d)=CPI(m-3)+\frac{d-1}{D_m}[CPI(m-2)-CPI(m-3)].
$$

若 $d=1$，取滞后月初值。若 $d=D_m$，接近下一个参考月值但仍受日序和舍入规则约束。指数比为

$$
\mathrm{IndexRatio}_T=\frac{\mathrm{RefCPI}_T}{\mathrm{RefCPI}_{\rm base}},
\qquad
\mathrm{Redemption}_T=100\max(1,\mathrm{IndexRatio}_T).
$$

指数比为 0.95 时偿还 100，指数比为 1.10 时偿还 110。这个面值保底是嵌入的看跌期权，不能把 TIPS 实际现金流当成单纯的实际收益率债券。

通胀保本债券的 breakeven inflation 先近似为名义国债收益率减 TIPS 实际收益率，再按期限、季节性、指数滞后和期权价值调整。春季 CPI 贡献较高、秋冬贡献较低时，单纯比较到期日收益率会把季节性 carry 当成预期通胀。

Fleckenstein、Longstaff 与 Lustig（2014）用现金流匹配的 TIPS 与零息通胀互换复制名义国债，发现复制组合长期较便宜。报告的总错价超过 \$56B，约为 TIPS 存量的 8%，2008 年峰值单券超过每 \$100 面值 \$20。这里是复制错价估计，不是毛收益，也不是扣费净收益。便利收益、面值保底、融资与慢速资本决定价差能否收敛。

## Swaption 波动率立方体与 SABR

波动率报价至少按到期日（Expiry）、标的互换期限（Tenor）和执行价偏移（Strike Offset）组织。每个格点还要保存 payer/receiver、正常或对数波动率、年化时间单位、曲线版本和报价时间。把所有报价压成一个 ATM 数会抹掉 smile 风险。

### Bachelier 闭式价格

设 $F$ 为远期互换率，$K$ 为执行率，$T$ 为到期年数，$\sigma_N$ 为以利率小数每平方根年计的 normal vol，$A$ 为折现年金，$N$ 为名义本金，且

$$
d=\frac{F-K}{\sigma_N\sqrt T}.
$$

付款人 swaption 的价格为

$$
V_{\rm payer}=NA[(F-K)\Phi(d)+\sigma_N\sqrt T\,\phi(d)].
$$

收款人 swaption 的价格为

$$
V_{\rm receiver}=NA[(K-F)\Phi(-d)+\sigma_N\sqrt T\,\phi(d)].
$$

当 $F=K$ 且 $\sigma_N=0.006$、$T=1$，每单位名义、每单位年金的 ATM payer 价格为 $0.006/\sqrt{2\pi}$，约 24 bp 的利率金额。若 $F=-1\%$、$K=0$，$d$ 仍有定义，Bachelier 价格可直接计算。若改用 Black 公式，负远期的对数不可用。

在波动不大、远期为正时，normal 与 lognormal ATM vol 近似满足

$$
\sigma_N\approx F\sigma_{\rm Black}.
$$

$F$ 是小数而非百分数。$F=3\%$、Black vol 为 20% 时，normal vol 约为 $0.006$，即 60 bp/平方根年。报价若写成 bp vol，定价前必须除以 $10^4$，Gamma 与 vega 再乘回名义和年金。

Hagan 等（2002）的 SABR 通过 $\beta$ 改变 backbone。$\beta=1$ 更接近 Black 对数尺度，$\beta=0$ 更接近 Bachelier 正常尺度。换 backbone 后，ATM shift、Delta、strike 对齐和对冲分解都会变化。用旧 Delta 对冲新报价会把 smile 变化错记成曲线 P&L。

## 失效边界与危机链条

- **曲线失配**：把 SOFR 复利现金流投影到 €STR、把 OIS 折现曲线用于期限浮动腿，都会制造方向性残差。每笔交易须以独立的固定腿、浮动腿和折现现金流重算 PV。
- **保证金与流动性**：2022 年 9–10 月英国 LDI 危机中，Pinter（2023）的交易审计显示，杠杆 LDI-PI 机构在 9 月 23 日至 10 月 14 日净抛售超过 £36B 英债。金边债收益率上升先触发 OIS 现金 VM 追保，机构卖债补抵押品，收益率再上升，最后由英格兰银行紧急介入。静态负利差无法覆盖日内 VM 缺口时，禁止以持有至到期为退出假设。
- **通胀滞后**：指数发布滞后、插值边界和季节性会把滚动 BEI 拆成不同现金流。把 nominal yield minus real yield 的结果直接标为预期通胀会高估交易信号。
- **波动率切换**：normal vol 的 bp 单位和 Black vol 的比例单位不可混用。若 $F$ 接近零，$\sigma_N\approx F\sigma_{\rm Black}$ 会趋近零，不能用它维持相同的报价分辨率。

## 数据需求与开源实现检查

- [ ] 保存每条曲线的报价日、CSA 折现币种、付款日、日计数、节假日和 fixing 可见时间，重放自举残差与 PV。
- [ ] 对每个 basis trade 分开记录毛价差、融资、初始保证金、变动保证金、资本占用、费用与压力平仓损失，报告 Gross 和 Net 两列。
- [ ] 复算 TIPS 每日 RefCPI、指数比、面值保底与季节性 carry，检查复制错价是价格差还是策略回报。
- [ ] 审计 `lballabio/QuantLib`（QuantLib modified BSD）的 `ql/termstructures/yield/piecewiseyieldcurve.hpp`、`ql/termstructures/inflation/piecewisezeroinflationcurve.hpp` 和 `ql/pricingengines/swaption/blackswaptionengine.hpp`，确认 `BachelierSwaptionEngine` 与 Black 引擎输入单位不同。
- [ ] 审计 `tradingtechnologies/Strata`（Apache-2.0）的 `RatesCurveCalibrator.java`、`NormalSwaptionPhysicalProductPricer.java` 与 `NormalSabrSwaptionVolatilities.java`。
- [ ] 审计 `attack68/rateslib` 的 `python/rateslib/curves/` 与 `python/rateslib/dual/`。该项目是非商业源码可用加商业订阅的双协议，非 OSI 开源，未获授权不得商用。

## 关联卡片

- [DV01、KRD 与凸性残差](../../05-risk-portfolio/fixed-income-risk-units-dv01-krd-convexity.md)
- [随机波动率、Heston、SABR 与 QuantLib](../../01-foundations/stochastic-volatility-heston-sabr-and-quantlib.md)
- [风险平价](../multi-asset/risk-parity.md)
- [跨资产套息与全球套息因子](../multi-asset/cross-asset-carry-and-global-carry-factor.md)
- [国债现券-期货基差与资金套利（CTD、IRR 与杠杆基差交易）](../multi-asset/treasury-cash-futures-basis-and-fi-arbitrage.md)
- [可转债套利与慢速资本](../multi-asset/convertible-bond-arbitrage-and-slow-moving-capital.md)
- [案例尸检：2022 英国 LDI 与金边债危机（久期杠杆、保证金螺旋与临时购债）](../../07-postmortems-cases/case-ldi-gilt-crisis-2022.md)
