---
id: strat-options-parity-conversion-jelly-roll-dividend-play-and-box-financing
title: "期权无套利平价深水区：Conversion/Reversal、Jelly Roll、Dividend Play 与 Box 融资"
domain: 02-strategies
subdomain: options-volatility
kind: strategy
markets: [options, equities]
tags: [put-call-parity, conversion-reversal, jelly-roll, dividend-play, early-exercise, box-spread, stock-borrow]
evidence: peer-reviewed
sources:
  - "Pool, V. K., Stoll, H. R. & Whaley, R. E. (2008), Failure to exercise call options: An anomaly and a trading game, Journal of Financial Markets, 11(1), 1-35"
  - "Jensen, M. V. & Pedersen, L. H. (2016), Early option exercise: Never say never, Journal of Financial Economics, 121(2), 278-299"
  - "van Binsbergen, J. H., Diamond, W. F. & Grotteria, M. (2022), Risk-free interest rates, Journal of Financial Economics, 143(1), 1-29"
  - "Shin, U. (2026), The Year-End Toll: Frictions Embedded in Option-Implied Rates, arXiv:2609.20224"
  - "QuantConnect Research, Dynamic Conversion Arbitrage on the Magnificent 7, https://www.quantconnect.com/research/20937/dynamic-conversion-arbitrage-on-the-magnificent-7/"
  - "Stoll, H. R. (1969), The relationship between put and call option prices, Journal of Finance, 24(5), 801–824"
updated: 2026-12-20
summary: "期权平价套利由借券成本、股息现值与提前行权边界决定：Conversion/Reversal 与 Jelly Roll 赚摩擦项价差，美式 Call 除息 Dividend Play 博未行权残值，Box 融资严格限于欧式现金结算指数期权。"
---

# 期权无套利平价深水区：Conversion/Reversal、Jelly Roll、Dividend Play 与 Box 融资

> **核心判断**：期权平价不是无风险印钞公式，而是把**股息现值、借券成本、提前行权与费率**逐项定价的资产负债表。Conversion/Reversal 与 Jelly Roll 的利润来自这些摩擦项的相对定价；美式看涨除息 Dividend Play 赚的是未行权残值的博弈；Box Spread 融资只在**欧式现金结算指数期权**上成立，美式个股 Short Box 会被提前指派直接穿仓。

## 1. 欧式平价与摩擦项

同到期日 $T$、同行权价 $K$ 的欧式买卖权平价（含股息现值与借券现值）：
$$C-P=S_0-\text{PV}(D)-Ke^{-rT}-\text{PV}(\text{borrow})$$
其中 $\text{PV}(D)$ 为期权存续期内预期股息现值，$\text{PV}(\text{borrow})\ge0$ 为标的借券成本现值，$r$ 为无风险利率；难借券标的表现为 Put 贵、Call 贱（即 $C-P$ 更低），与仓内[美股融券与 Reg SHO 返还、买断机制](../../04-execution-microstructure/us-stock-loan-reg-sho-rebate-and-buy-in-mechanics.md)一致。美式期权存在提前行权，平价等式变为带边界关系；Jensen & Pedersen (2016) 纳入交易与融资摩擦后可解释约 98% 的做市商提前行权与约 67% 的客户提前行权（样本为美股期权，不可外推到无提前行权的欧式现金结算指数期权）。

数值校验：取 $S_0=100$、$K=100$、$r=0.05$、$T=1$、无股息无借券成本，得
$$C-P=100-100e^{-0.05}\approx4.8771$$
若预期股息现值 $\text{PV}(D)=2$，则 $C-P$ 降至 $2.8771$；若再计入借券现值 $\text{PV}(\text{borrow})=0.5$，则降至 $2.3771$（借券项为负号，不再回升）。

## 2. Conversion 与 Reversal

- **Conversion**：买入标的现货 $S_0$、买入看跌 $P(K,T)$、卖出看涨 $C(K,T)$，合成一张到期支付 $K$ 的零息债券；利润来自平价偏离与股息、借券成本之间的差额。
- **Reversal**：卖空标的现货、买入看涨 $C(K,T)$、卖出看跌 $P(K,T)$，方向与 Conversion 相反。
高借券费（Hard-to-Borrow）时，平价偏离不是免费套利，而是借券成本的定价；对 Reversal 而言还必须承担借券召回与强制平仓风险，高费率与召回会让看似正的毛价差变成负 Carry。借券与强平机制见[美股融券与 Reg SHO 卡](../../04-execution-microstructure/us-stock-loan-reg-sho-rebate-and-buy-in-mechanics.md)。

### 2.1 动态 Conversion 套利与年化收益曲面（QC Mag 7 实现）

- **标的**：AAPL、MSFT、NVDA、AMZN、META、GOOGL、TSLA 七只股票及期权；缓存闲置现金进 SHV ETF。
- **年化收益公式（可成交价口径）**：$AR=\frac{(C-P)+(K-S)}{S\cdot t}\times100$，其中 $C$=call bid、$P$=put ask、$S$=stock ask、$K$=strike、$t$=到期年数；只取正净权利金、strike 在标的价 10% 内、到期 7–36 天、有可交易 call/put 的同行权价同到期对；按 AR 曲面全局最大选一个 conversion。
- **扫描与换仓**：开盘后第 1 分钟起、前 30 分钟内每 5 分钟扫描（共 7 次）；开仓门槛最低 AR **5%**；已持仓时仅在候选 $AR_{\text{market}}>AR_{\text{hand}}+AR_{\text{exit}}+3\%$ 时换仓；到期日或股票腿因提前指派丢失则平仓；用单笔 combo 市价单同时买股/买 put/卖 call，约用可用保证金 **95%** 下单。
- **回测（2023-01 至 2026-06）**：年化 **7.5%**、最大回撤 **1.1%**、年化波动 **2.7%**、beta **0.017**；参数网格（最低 AR 3–8% × 扫描次数 4–10）=42 组全部盈利，但 **0/42** Sharpe 超过 SPY 基准 **0.902**（最低 AR 5% 峰值）；原文明确称策略 Sharpe 为负，原因是 7.5% 年化未超过 QC 的无风险利率口径，这才是 0/42 的原因（不是绝对收益不足，而是无风险利率拖累）。

## 3. Jelly Roll：跨期利率与股息曲线

同时做一组近月与远月合成头寸（卖近月合成多头、买远月合成多头），消除标的 Delta，锁定 $T_1\to T_2$ 的利率与期间股息差：
$$\big(C_{T_2}-P_{T_2}\big)-\big(C_{T_1}-P_{T_1}\big)=K\big(e^{-r_1T_1}-e^{-r_2T_2}\big)-\text{PV}(D_{T_1,T_2})-\text{PV}(\text{borrow}_{T_1,T_2})$$
数值校验（无股息、无借券费基准）：取 $K=100$、$r=0.05$、$T_1=0.5$、$T_2=1$，得 $100(e^{-0.025}-e^{-0.05})\approx2.4080$；若期间存在正股息现值 $\text{PV}(D_{T_1,T_2})>0$ 或正借券费现值 $\text{PV}(\text{borrow}_{T_1,T_2})>0$，该结构价值严格减小。实盘约束来自期间预期股息、借券费、提前行权与两组合约的买卖价差，漏算期间股息或难借券成本会把套利符号判反。

## 4. 美式 Call 除息提前行权 Dividend Play

美股个股期权为美式且常规现金分红不调整行权价。在除息日前最后一个可提前行权日，若现金股息严格大于对应看跌期权价值与利率节约之和，理性持有人应立即行权：
$$D>P_{\text{Am}}(K,T)+K\big(1-e^{-r(T-t_{\text{ex}})}\big)$$
其中 $t_{\text{ex}}$ 为除息日，$T-t_{\text{ex}}$ 为除息日至到期的剩余时间。数值校验：取 $D=1.5$、$P_{\text{Am}}=0.4$、$K=100$、$r=0.05$。当 $T-t_{\text{ex}}=1$ 年时 $K(1-e^{-0.05})\approx4.8771$，右端约 $5.2771>1.5$，不触发提前行权；若缩短为 $T-t_{\text{ex}}=0.01$ 年，则 $K(1-e^{-0.0005})\approx0.0500$，右端约 $0.4500<1.5$，触发提前行权。该策略对剩余期限高度敏感：越临近到期，利率节约越小，越容易触发行权。

即便现金股息为零（$D=0$），Jensen & Pedersen (2016) 指出高借券费仍可触发美式看涨提前行权：当标的借券年化成本 $q_{\text{borrow}}$ 满足 $S_t q_{\text{borrow}} > K r_f$（$r_f$ 即前文无风险利率 $r$）时，提前行权买入股票并归还借券比继续持有期权更划算；这正是无股息美式个股 Short Box 仍可能因提前指派而断腿的机制。

Pool, Stoll & Whaley (2008) 发现美股大量非专业持有人遗忘在最优边界提前行权；做市商因此在除息前夕大举买卖同一深度实值 Call 刷大未平仓量，行权自己的多头并博弈 OCC 随机指派不会 100% 落到自己的空头，从而赚取未行权散户放弃的股息残值。**硬边界**：该样本来自早期美股，现代券商自动行权提醒普及与交易所费率结构变化已压缩散户残值；现行交易所针对该类策略的费率封顶金额必须以最新官方费率表为准，不可凭空写死具体美元额。

## 5. Box Spread 融资：严格限定欧式现金结算指数期权

欧式 Box 由牛市看涨价差 $+C(K_1)-C(K_2)$ 与熊市看跌价差 $+P(K_2)-P(K_1)$ 构成（$K_1<K_2$），到期无论标的价格如何现金流恒等于 $K_2-K_1$。其隐含利率为
$$r_{\text{box}}=\frac{1}{T}\ln\left(\frac{K_2-K_1}{\text{Price}_{\text{box}}}\right)$$
数值校验：取 $K_2-K_1=100$、$\text{Price}_{\text{box}}=95.12$、$T=1$，得 $r_{\text{box}}=\ln(100/95.12)\approx5.00\%$；若价格高于面值如 $100.5$，则 $r_{\text{box}}=\ln(100/100.5)\approx-0.4988\%$。定义域要求 $K_2-K_1>0$、$\text{Price}_{\text{box}}>0$ 且 $T>0$，并满足 $\partial r_{\text{box}}/\partial \text{Price}_{\text{box}}=-1/(T\cdot\text{Price}_{\text{box}})<0$。做多 Box 等价于按 $r_{\text{box}}$ 借出资金，做空 Box 等价于按 $r_{\text{box}}$ 借入资金；van Binsbergen, Diamond & Grotteria (2022) 用 SPX Box 提取的期权隐含无风险利率作为中介融资利率基准；Shin (2026，预印本，arXiv:2609.20224) 利用 2012–2025 年 SPX/RUT 数据报告年末期权隐含利率约 2–3 bp（未年化）的效应，措辞为与资产负债表监管摩擦一致，不把年末效应外推为全年利差。

> **生死红线**：Box 融资**严格限定于欧式现金结算指数期权（如 SPX / NDX）**。美式个股或 ETF 期权的 Short Box 存在致命提前指派风险：任意一条短腿被提前指派都会瞬间击穿保证金并留下巨额单边敞口；即便无股息，高借券费满足 $S_t q_{\text{borrow}} > K r_f$ 时美式 Call 仍会提前行权。相关清算与指派机制见[期权清算与指派防坑卡](../../04-execution-microstructure/options-exercise-assignment-pin-risk-and-settlement.md)。

## 6. 失效边界与陷阱

- **忽略高借券费与 Recall**：Reversal 看似捕获平价偏离，实际可能是在补贴借券方；高费率与召回会把正毛差变成负 Carry。
- **把美式个股期权当欧式做 Short Box**：提前指派可造成数倍于本金的穿仓；Box 融资只能使用欧式现金结算指数期权。
- **拿早期美股 Dividend Play 当今日无风险收益**：Pool, Stoll & Whaley (2008) 样本为早期美股，现代自动行权提醒与交易所费率封顶改变残值分布；现行交易所费率封顶具体金额未经核实，禁止编造。
- **Jelly Roll 忽略期间股息、借券费与提前行权**：期间股息现值与借券费现值直接进入公式并扣减结构价值，漏算会把套利符号判反；美式近月与远月腿还须监控提前行权。
- **用已实现股息代替预期股息**：平价使用期权存续期预期股息现值，公告日与除息日之间的不确定性带来基差风险。
- **模型与样本边界**：van Binsbergen et al. (2022) 的 Box 隐含利率结论限于欧式现金结算指数期权；Shin (2026) 为预印本，样本限于 SPX/RUT 2012–2025 且仅报告 2–3 bp 未年化年末效应，不可外推为全年或个股期权利差。
- **动态 Conversion 的短天期与流动性幻觉**：短天期近月合约使年化回报表面天然偏高（$1/t$），流动性与买卖价差可吞掉小额权利金；提前指派会打断股票腿（需按[清算防坑卡](../../04-execution-microstructure/options-exercise-assignment-pin-risk-and-settlement.md)处理）；策略仅覆盖 Mag 7 高流动性名字，参数网格风险调整后为负（7.5% 年化未超过无风险利率），不能把低回撤当作无风险套利。

## 关联卡片

- [期权实盘清算与爆仓防坑：OCC 自动行权、除息提前指派、Pin Risk、AM/PM 结算与 Box Spread](../../04-execution-microstructure/options-exercise-assignment-pin-risk-and-settlement.md)
- [美股融券与 Reg SHO 返还、买断机制](../../04-execution-microstructure/us-stock-loan-reg-sho-rebate-and-buy-in-mechanics.md)
- [备兑看涨（Covered Call）、现金担保看跌（CSP）、车轮策略与领口保护](covered-call-csp-wheel-and-collar-mechanics.md)
- [交易者的期权数学](../../01-foundations/options-math.md)
- [指数期现无套利带、ADR/DLC 跨时区偏离与高频 StatArb 的 Epps 失真](../multi-asset/index-cash-futures-adr-dlc-and-intraday-statarb-epps-effect.md)
