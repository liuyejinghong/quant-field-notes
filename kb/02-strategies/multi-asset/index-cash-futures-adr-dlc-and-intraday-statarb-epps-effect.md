---
id: strat-index-cash-futures-adr-dlc-and-intraday-statarb-epps-effect
title: "指数期现无套利带、ADR/DLC 跨时区偏离与高频 StatArb 的 Epps 失真"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [equities, futures, crypto-perp]
tags: [index-arbitrage, cash-futures-basis, adr, dual-listed, epps-effect, hayashi-yoshida, stat-arb, microstructure]
evidence: peer-reviewed
sources:
  - "MacKinlay, A. C. & Ramaswamy, K. (1988), Index-Futures Arbitrage and the Behavior of Stock Index Futures Prices, The Review of Financial Studies, 1(2), 137-158, https://academic.oup.com/rfs/article-abstract/1/2/137/1618108"
  - "Froot, K. A. & Dabora, E. M. (1999), How are stock prices affected by the location of trade?, Journal of Financial Economics, 53(2), 189-216, https://ideas.repec.org/a/eee/jfinec/v53y1999i2p189-216.html"
  - "Gagnon, L. & Karolyi, G. A. (2010), Multi-market trading and arbitrage, Journal of Financial Economics, 97(1), 53-80, https://calchasquant.com/library/papers/gagnon-karolyi-multi-market-trading-arbitrage-2010/"
  - "Hayashi, T. & Yoshida, N. (2005), On covariance estimation of non-synchronously observed diffusion processes, Bernoulli, 11(2), 359-379, https://doi.org/10.3150/bj/1116340299"
  - "Epps, T. W. (1979), Comovements in Stock Prices in the Very Short Run, Journal of the American Statistical Association, 74(366), 291-298"
  - "Aït-Sahalia, Y., Fan, J. & Xiu, D. (2010), High-Frequency Covariance Estimates With Noisy and Asynchronous Financial Data, Journal of the American Statistical Association, 105(492), 1504-1517, https://doi.org/10.1198/jasa.2010.tm10163"
  - "Roll, R. (1984), A Simple Implicit Measure of the Effective Bid-Ask Spread in an Efficient Market, Journal of Finance, 39(4), 1127-1139"
  - "Databento Docs (2026). *Implied SPX index from ES futures curve.* https://databento.com/docs/examples/indices/implied-spx-index（GLBX.MDP3 ES.v.0/ES.v.1 bbo-1s 与 DBIX.CORE SPX bbo-1m，2026-01-05 样本；2026-12-22 读原文核验）"
updated: 2026-12-22
summary: "指数期现公允价须把股息复利至交割日并叠加抽样跟踪误差与成本带；ADR/DLC 受转换与不可互转约束；分钟级 StatArb 受 Epps 效应、异步协方差与价差反弹失真，必须使用中点/微价格并扣足双边摩擦。"
---

# 指数期现无套利带、ADR/DLC 跨时区偏离与高频 StatArb 的 Epps 失真

> **核心判断**：期现、ADR/DLC 与分钟级统计套利这三条“无风险/低风险”叙事，真正的边界不在信号而在**定价恒等式与摩擦口径**：指数期货公允价必须把区间股息逐笔复利至到期日，ADR/DLC 的偏离受转换成本与不可互转性支配，而把日频配对/PCA 压缩到秒级时会被 Epps 效应与买卖价差反弹制造出虚假可套利润。

## 1. 指数期现公允价与无套利带

对指数现货 $S_t$、无风险利率 $r$ 与剩余期限 $T-t$，到期前 $t < t_k \le T$ 的离散股息 $D_k$ 在派发后到 $T$ 仍产生利息，因此必须复利至交割日：

$$F_{\text{fair}}(t,T) = S_t e^{r(T-t)} - \sum_{t < t_k \le T} D_k e^{r(T-t_k)}$$

注意指数为 $+r(T-t_k)$（$t_k$ 派发后至 $T$ 的复利），不是 $-r(t_k-t)$ 的折现方向。

数值算例：$S_t = 5000$，$r = 0.04$，$T-t = 0.25$，$D = 5$ 发生在 $t_k - t = 0.15$（故 $T - t_k = 0.10$）：

$$F_{\text{fair}} = 5000 e^{0.01} - 5 e^{0.004} \approx 5050.2508 - 5.0200 = 5045.2308$$

若误用 $-r(t_k-t)$ 会把股息项算成 $4.9701$，公允价虚高到 $5045.2807$（约 0.05 点误差）；期限更长或股息更高时方向性错误会直接扭曲期现触发线。

现实执行不可能同时买卖全部成分股，通常用优化抽样篮子（如 50–100 只权重股），于是抽样跟踪误差 $\varepsilon_{\text{track}}$ 叠加双边冲击与融券成本，把点估计扩展成无套利带：

$$F \in \left[F_{\text{fair}} - c_{\text{low}},\; F_{\text{fair}} + c_{\text{high}}\right]$$

只有报价跌出下沿（做多期货/卖出现货篮子）或冲出上沿（做空期货/买入篮子）才构成可执行信号；带内的偏离属于成本与股息不确定性，MacKinlay & Ramaswamy (1988) 将其刻画为由交易成本、股息不确定性与卖空限制界定的无套利带，并指出偏离持续性与剩余到期时间正相关。

### 1.1 双 ES 合约反推 SPX 隐含现货（Databento 2026 示例）

当利率 $R$ 与股息率 $D$ 难以实时获取时，可用前两个到期月的 ES 期货价格比消去未知现货，反推净持有成本 $R-D$ 与隐含现货 $S$。假设连续复利净持有成本在两个近月合约间近似相同：

$$F_i = S e^{(R-D)T_i} \quad\Rightarrow\quad R-D = \frac{\ln(F_2/F_1)}{T_2-T_1}, \qquad S = \frac{F_1}{\exp\bigl((R-D)T_1\bigr)}$$

Databento 文档给出可复核的完整实现：用 `GLBX.MDP3` 的 `bbo-1s` 取 `ES.v.0` / `ES.v.1` 连续合约的 BBO 中点，用 `definition` schema 取到期日换算 $T_i$，再与 `DBIX.CORE` 的 SPX `bbo-1m` 对照（2026-01-05 00:00–21:00 UTC 样本）：

- 首行示例：ES 近月 6907.125、次月 6958.375，隐含现货 6864.96；
- 误差：RMSE **0.6386** 点、平均偏高（bias）**0.517** 点、扣除偏差后标准差 **0.375** 点（$\text{RMSE}^2=\text{Bias}^2+\sigma^2$）；
- 边界：文档明确说明该假设简化了真实持有成本——股息按离散日期发放且季度分布不均、利率按期限分段，常数净持有成本可能引入结构性偏差；该代理适合盘外现货、ATM 行权价定位与逐笔已实现波动率计算，不能当作无偏的指数报价。

## 2. ADR 平价、转换摩擦与不可互转 DLC

对转换比率 $k$（每份 ADR 可转换的母国正股股数）、实时汇率 $E_t$ 与母国正股价格 $P_t^{\text{home}}$，ADR 理论平价为：

$$P_t^{\text{ADR}} = k E_t P_t^{\text{home}}$$

数值算例：$k = 2$、$E_t = 50$、$P_t^{\text{home}} = 100$，则平价 $P_t^{\text{ADR}} = 10000$；若 ADR 报价 $10100$，毛偏离为 $100$（100 bps，即 1%）。这 100 bps **不是净套利收益**：必须先扣除 ADR 签发/注销转换费、跨时区汇率对冲与融资成本、借券/卖空限制及冲击滑点，净残差必须为正才可执行。Gagnon & Karolyi (2010) 对 1993–2004 年 35 国 506 对交叉上市股票（ADR 及其他交叉上市股票）的同步日内报价实证显示，汇率调整后的平均平价偏离仅 4.9 bps，极端偏离显著更大且与持有成本/转换摩擦正相关——4.9 bps 是样本平均偏离，不是当下可赚利润。

对不可物理互转的双重上市公司（DLC，如昔日 Royal Dutch/Shell、Unilever NV/PLC），Froot & Dabora (1999) 证明即便现金流完全同权，价格仍受各自上市地点大盘流（Location of Trade）牵引而长期大幅背离；因没有刚性到期收敛锚，做多折价做空溢价属于**高风险统计收敛**，不能按无风险套利加高杠杆。

## 3. 高频 StatArb：Epps 效应、Hayashi-Yoshida 与价差反弹

将日频配对/PCA 压缩到 1 秒–1 分钟会先撞上 Epps (1979) 效应：抽样间隔越短，异步成交与跨标的响应时滞使样本相关性系统性衰减，高频最小二乘对冲比率 $\hat{\beta}$ 向 0 偏置。Hayashi & Yoshida (2005) 放弃固定时间切片补齐，只对时间区间重叠的异步观测对累加乘积：

$$\widehat{\text{Cov}}_{\text{HY}}(X,Y) = \sum_{i,j} \Delta X_i \Delta Y_j \, \mathbf{1}\!\left(I_i^X \cap I_j^Y \ne \varnothing\right)$$

算例：$X$ 有 $I_1 = [0,1]$（$\Delta X_1 = 2$）与 $I_2 = [1,2]$（$\Delta X_2 = -1$）；$Y$ 有 $J_1 = [0.5,1.5]$（$\Delta Y_1 = 3$）与 $J_2 = [2.5,3]$（$\Delta Y_2 = 4$）。$J_1$ 同时与 $I_1$、$I_2$ 重叠，各计一次得 $(2)(3) + (-1)(3) = 3$；$J_2$ 与任何 $I_i$ 均不重叠，乘积贡献 0，协方差估计为 3（符号随 $\Delta X \Delta Y$ 变化）。

第二重失真是买卖价差反弹（Bid-Ask Bounce，Roll 1984）：成交价在买一/卖一之间随机跳动天然产生强一阶负自相关，用成交价跑 ADF 协整或 OU 半衰期拟合会得到表观“秒级均值回归”，实盘一吃点差即亏。硬防线是：

- 残差构建与信号拟合使用**中点报价（Midquote）或微价格**，而非 Last Trade；
- 预期残差必须同时覆盖两腿的单边成本与往返逆向选择：定义两腿合计单边成本 $c_{\text{pair}} = (\text{HalfSpread}_1 + \text{Fee}_1) + (\text{HalfSpread}_2 + \text{Fee}_2)$，完整进出往返门槛为 $\lvert \mathbb{E}[\text{residual}] \rvert > 2 c_{\text{pair}} + \text{AS}_{\text{roundtrip}}$。算例：每腿半价差 0.5 bps + 费率 2 bps，则两腿单边 $c_{\text{pair}} = (0.5+2)+(0.5+2) = 5$ bps，往返 $2 c_{\text{pair}} = 10$ bps，再加往返逆向选择 2 bps，总门槛为 $12$ bps；5 bps 残差不触发；
- 异步且含噪声的超高频数据还需 Aït-Sahalia, Fan & Xiu (2010) 一类的 QMLE/降噪修正，不能把仅修正异步性的 Hayashi-Yoshida 估计量直接用于秒级以下噪声主导尺度。

## 4. 失效方式与反面证据

1. **用成交价而非中点/微价格做秒级 ADF/OU**：买卖价差反弹直接伪造均值回归与协整，回测夏普虚高，实盘按盘口成交即持续亏损。
2. **Epps 衰减下的因子载荷失效**：高频相关性塌缩使 $\hat{\beta}$ 向 0 偏置，名义对冲组合残留巨额单边 Beta；Hayashi-Yoshida 只修正异步，不修正微结构噪声，须配合降噪或多尺度估计。
3. **把 4.9 bps 历史平均偏离当成当下利润**：Gagnon & Karolyi 样本为 1993–2004 年，当前 ADR 转换费、跨时区隔夜、税费与新兴市场卖空限制均可吞掉全部偏离。
4. **把不可互转 DLC 当硬套利**：无到期收敛锚，价差可在指数纳入/剔除或流动性危机中持续扩大，高杠杆会在回归前被强平。
5. **忽略 ADR 转换与 FX 未对冲**：毛偏离未扣签发/注销费、融券成本与汇率敞口，净残差可能为负；跨时区持仓还承担隔夜跳空。
6. **股息复利用错方向**：指数期货公允价中股息项须复利至交割日（$+r(T-t_k)$），把折现方向写反会在长剩余期限与高股息季系统性偏移触发线。

## 关联卡片

- [PCA 统计套利](../equities/pca-statistical-arbitrage.md)
- [ETF 套利：AP 申赎与折溢价约束](../market-microstructure/etf-arbitrage-ap-creation-redemption.md)
- [国债现券-期货基差与资金套利（CTD、IRR 与杠杆基差交易）](treasury-cash-futures-basis-and-fi-arbitrage.md)
- [中金所股指期货（IH/IF/IC/IM）贴水结构：分红回落剥离、对冲压力与滚贴水指增核算](cffex-index-futures-discount-dividend-and-roll-enhancement.md)
- [期权无套利平价：Conversion/Reversal、Jelly Roll、Dividend Play 与 Box 融资](../options-volatility/options-parity-conversion-jelly-roll-dividend-play-and-box-financing.md)
