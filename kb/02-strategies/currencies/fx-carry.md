---
id: strat-fx-carry
title: "外汇套息与美元套息（FX Carry & Dollar Carry）"
domain: 02-strategies
subdomain: currencies
kind: strategy
markets: [fx]
tags: [currencies, fx, carry, dollar-carry, uip, crash-risk]
evidence: peer-reviewed
sources:
  - "Lustig, H., Roussanov, N. & Verdelhan, A. (2011). *Common Risk Factors in Currency Markets.* Review of Financial Studies, 24(11), 3731-3777."
  - "Lustig, H., Roussanov, N. & Verdelhan, A. (2014). *Countercyclical Currency Risk Premia.* Journal of Financial Economics, 111(3), 527-553."
  - "Brunnermeier, M. K., Nagel, S. & Pedersen, L. H. (2008). *Carry Trades and Currency Crashes.* NBER Macroeconomics Annual, 23(1)."
  - "Du, W., Tepper, A. & Verdelhan, A. (2018). *Deviations from Covered Interest Rate Parity.* Journal of Finance, 73(3), 915-957."
  - "Fan, M. & Liu, J. (2026). *Forward-Liquidity Commonality and Currency Risk Premia.* Working Paper, SSRN 7747438 (2026-12-04; 摘要级核验，SSRN 全文 403 未打开)"
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-22
summary: "利用无抛补利率平价（UIP）系统性违背，横截面做多高息货币、做空低息融资货币，并结合 Lustig-Roussanov-Verdelhan 美元套息动态择时美元净敞口；长期稳健但存在日元/瑞郎套息踩踏式负偏崩盘尾部。"
---

# 外汇套息与美元套息（FX Carry & Dollar Carry）

> **核心判断**：外汇套息不是“白捡利差”，而是对全球流动性崩盘风险的系统性承保——横截面 FX Carry（做多高息篮子、做空低息篮子）剥离了美元方向风险，而美元套息（Dollar Carry）专门交易美元相对一篮子外币的平均利差周期；两者均呈现显著负偏度，缺乏波动率过滤或止损机制的套息组合会在危机月（2008、2020、2024 年 8 月）一次性回吐数年利差。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每月调仓（使用 1 个月外汇远期或 IMM 期货） | G10 货币远期 / 期货（可选扩展至流动性新兴市场货币） |

## 核心机制与经济逻辑

经典国际金融理论中的**无抛补利率平价（UIP，Uncovered Interest Parity）** 断言：高利率货币的预期贬值幅度应恰好抵消其利差，令跨境借贷套利预期超额收益为零。但自 Fama (1984) 以来的数十年实证表明，UIP 在短期至中期尺度上被系统性违背（Forward Premium Puzzle）：高利率货币不仅未按利差贬值，往往还因资本流入而继续升值。

Lustig, Roussanov & Verdelhan (2011, 2014) 将外汇横截面超额收益分解为两个核心正交因子：

1. **横截面外汇套息（HML-FX / Cross-Sectional Carry）**：美元中性，借入低息融资货币（如 JPY、CHF、EUR），投资于高息货币（如 AUD、NZD、MXN、BRL），赚取利差并承担全球金融危机与避险资金回流时的系统性崩盘风险（Brunnermeier et al., 2008）。
2. **美元套息（Dollar Carry，Lustig et al., 2014）**：时间序列宏观择时因子，比较**一篮子外币平均利率与美元利率之差（AFD，Average Forward Discount）**。当外国平均利率高于美国利率（通常对应美国经济衰退、美联储降息宽松期）时，做空美元并等权做多一篮子外币；反之当美国利率高于外国平均利率时做多美元。美元套息独立于横截面套息，捕获了美元作为全球避险储备货币的反周期风险溢价。

## 精确信号公式与数学定义

按惯例记 $S_{i,t}$ 与 $F_{i,t}$ 为以**外币/美元**（每 1 美元兑换多少外币 $i$）标价的即期与 1 个月远期汇率（取对数 $s_{i,t} = \ln S_{i,t},\ f_{i,t} = \ln F_{i,t}$）。由抛补利率平价（CIP），远期贴水直接等价于外币与美元的利率差：

$$\text{fd}_{i,t} = f_{i,t} - s_{i,t} \approx r_{i,t} - r_{\text{USD},t}$$

1. **外币 $i$ 的 1 个月套息超额收益**：

$$rx_{i,t+1} = f_{i,t} - s_{i,t+1} = \underbrace{(f_{i,t} - s_{i,t})}_{\text{确定利差 Carry}} - \underbrace{(s_{i,t+1} - s_{i,t})}_{\text{外币兑美元贬值率}}$$

2. **横截面 FX Carry 信号与美元套息（Dollar Carry）信号**：设标的池包含 $N$ 种货币（如 G10 除美元外共 9 种外币）：

- **横截面套息（美元中性）**：按 $\text{fd}_{i,t}$ 排序，做多前 3 名高息货币、做空后 3 名低息货币，净美元权重为 $0$。
- **美元套息（时间序列择时）**：计算全篮子平均远期贴水 $\overline{\text{fd}}_t = \frac{1}{N}\sum_{i=1}^{N} (f_{i,t} - s_{i,t})$：

$$w_{\text{basket},t}^{\text{DollarCarry}} = \begin{cases} +1/N \text{（做多外币篮子、做空美元）}, & \overline{\text{fd}}_t > 0 \\ -1/N \text{（做空外币篮子、做多美元）}, & \overline{\text{fd}}_t < 0 \end{cases}$$

实盘常将横截面套息（占 $60\%\text{–}70\%$ 风险预算）与美元套息（占 $30\%\text{–}40\%$）合并，并按 20–60 日波动率倒数缩放单币仓位。

## CIP 偏离：交叉货币基差与 SLR 季末楔子

上一节的 $\text{fd}_{i,t} \approx r_{i,t} - r_{\text{USD},t}$ 是抛补利率平价成立时的等式。把它改写成可观测的恒等式，就得到一条既可交易、也可当作融资约束读数的偏离项。沿用卡内同一套**外币/美元**（每 1 美元兑多少外币）标价，同期限零息美元与外币利率记 $y^{\text{USD}}$、$y^{f}$，年化交叉货币基差为

$$x_{t,t+n} \equiv y^{\text{USD}}_{t,t+n} - \left(y^{f}_{t,t+n} - \frac{1}{n}(f_{t,t+n} - s_t)\right) = y^{\text{USD}}_{t,t+n} - y^{f}_{t,t+n} + \frac{1}{n}(f_{t,t+n} - s_t)$$

其中 $s_t = \ln S_t$、$f_{t,t+n} = \ln F_{t,t+n}$，$n$ 为期限（年；3 个月取 $n = 0.25$）。当 $x = 0$ 时 $\frac{1}{n}(f - s) = y^{f} - y^{\text{USD}}$，与卡内 1 个月未年化远期贴水 $\text{fd}_{i,t} = f_{i,t} - s_{i,t} = n\,(y^{f} - y^{\text{USD}} + x)$ 同号，仅相差年化因子 $1/n$——本节沿用同一标价约定，并将抛补利率平价残差显式记为 $x$。

**符号读法**：$x < 0$ 表示合成美元融资成本 $y^{f} - \frac{1}{n}(f - s) = y^{\text{USD}} - x$ 高于直接借美元，即美元稀缺溢价；$x > 0$ 表示美元相对充裕、外币稀缺。

**数值自检**（$S = 150$、$y^{\text{USD}} = 5\%$、$y^{\text{JPY}} = 0\%$、$x = -30$bp）：$n = 1$ 时 $\frac{1}{n}(f - s) = x - y^{\text{USD}} + y^{f} = -5.3\%$，故 $F = 150 e^{-0.053} = 142.2570$，合成美元成本为 $0 + 5.3\% = 5.30\% = y^{\text{USD}} - x$；$n = 0.25$ 时 $F = 150 e^{-0.053 \times 0.25} = 148.0256$。年化基差不变，但按期限 $n$ 折算后的远期贴水幅度缩小为原来的 $n$ 倍；换算成年化基差时必须乘以 $1/n$，否则会把 30bp 的年化基差误读成 7.5bp。

**与卡内信号的方向联动**：当 $x < 0$ 时，$\frac{1}{n}(f - s) = (y^{f} - y^{\text{USD}}) + x < y^{f} - y^{\text{USD}}$，即通过远期做多外币/做空美元获得的隐含套息被压低——参与者承担了 $-x > 0$ 的美元稀缺成本；反过来，向 FX 互换出借美元（做多美元、做空外币）则额外获得 $-x > 0$ 的基差收益。因此，在实盘构建套息信号时必须直接用可交易的远期贴水 $\text{fd}_{i,t} = f_{i,t} - s_{i,t}$ 而非现金名义利差 $r_i - r_{\text{USD}}$：后者忽略了负基差楔子 $x < 0$，会系统性高估做空美元的套息收益；而直接取远期报价的 $\overline{\text{fd}}_t$ 已自动将融资约束计入美元套息权重 $w^{\text{DollarCarry}}$ 的方向判断。

**为何偏离能持续**：Du, Tepper & Verdelhan (2018) 的证据表明，全球金融危机之后 CIP 偏离成为持续性现象，日元与欧元对美元的基差长期为负；在跨季末的短期限合约（如 1 周、1 个月、3 个月）上，全球系统重要性银行（G-SIB，Global Systemically Important Bank）受监管报表日杠杆率约束（如补充杠杆率 SLR）收缩美元融出以压缩表内敞口，使季末年化基差放大到几十至上百 bp，而中长期限亦存在持续的结构性偏离。读法与国债现券-期货基差一致：约束不在价格上，而在谁的资产负债表还装得下承接这笔敞口。

## 组合构建、权重与执行规则

| 配置维度 | G10 核心基准 | 机构风控增强版 |
|---|---|---|
| 标的与工具 | G10 货币 1M 无本金/全额交割远期或 CME IMM 期货 | 排除存在资本管制或不可自由兑换的脆性新兴货币，防止隔夜贬值断流 |
| 权重方式 | 做多前 3 高息、做空后 3 低息，按 $1/\hat{\sigma}_{i,t}$ 分配风险 | 叠加目标年化波动率 $8\%\text{–}10\%$ 与单币权重上限 $25\%$ |
| 危机降仓过滤器 | 无（纯静态月频持有） | 当 FX 隐含波动率指数（如 JPM VXY）或 20 日实现波动率突破 1 年 $85\%$ 分位时减半仓位 |
| 复合因子防御 | 单因子易受崩盘打击 | 与 [货币动量](currency-momentum.md) 及 [货币价值（PPP）](currency-value.md) 三因子等风险合成 |

```python
# 横截面 FX Carry + Dollar Carry 双层组合权重构建（输入为 1M 远期贴水 fd = ln(F/S)）
def fx_and_dollar_carry_weights(fd_series, vol_series, k=3, cs_share=0.65):
    ranked = fd_series.dropna().sort_values()
    # 1) 横截面 FX Carry（美元中性）
    w_cs = pd.Series(0.0, index=ranked.index)
    w_cs.loc[ranked.index[-k:]] = +1.0 / vol_series.loc[ranked.index[-k:]]
    w_cs.loc[ranked.index[:k]] = -1.0 / vol_series.loc[ranked.index[:k:]]
    w_cs = w_cs / w_cs.abs().sum()
    # 2) Dollar Carry（美元方向择时，相对 USD 净敞口）
    avg_fd = ranked.mean()
    sign_dc = 1.0 if avg_fd > 0 else -1.0
    w_dc = (sign_dc / vol_series.loc[ranked.index])
    w_dc = w_dc / w_dc.abs().sum()
    return cs_share * w_cs + (1.0 - cs_share) * w_dc
```

## 市场摩擦与数据需求

- **即期点差与远期点数（Forward Points）**：G10 主要货币对即期点差仅 $0.5\text{–}2\text{ bps}$，1M 远期展期滑点极低；但新兴市场（TRY、ZAR、BRL）在动荡期远期隐含利率与即期点差会扩大 $10\times$，甚至出现 NDF 流动性冻结。
- **零售外汇隔夜掉期（Rollover Swap）加价**：严禁在零售 CFD 经纪商处执行套息策略——零售商通常对双边隔夜掉期利息加收极高点差，足以吃掉 $50\%\text{–}100\%$ 的 G10 利差收益；必须使用银行间远期（FX Forward）或 CME 标准化外汇期货。
- **数据需求**：每日同步 16:00 伦敦定盘价（WM/Refinitiv）的即期汇率、1M 远期汇率（含 Bid/Ask，用于精确估算跨期换仓成本）以及全球外汇隐含波动率指标。

## 学术与实证表现边界

Lustig, Roussanov & Verdelhan (2011) 对 1983–2009 年 35 种货币检验显示：横截面 FX Carry（做多最高息五分位、做空最低息五分位）年化超额收益约 $8.5\%$、夏普比率约 $0.85$（仅 G10 池子夏普约 $0.55\text{–}0.70$），但月度收益偏度高达 $-0.7$ 至 $-1.2$。Lustig et al. (2014) 进一步验证 **Dollar Carry** 在 1983–2010 年录得约 $5.3\%$ 年化收益与 $0.65$ 夏普比率，且与横截面套息相关性接近于零。2010–2021 年全球零利率时代（ZIRP）大幅压缩了 G10 利差空间，套息夏普显著下滑；2022–2025 年美日/美瑞利差重回 $4\%\text{–}5\%$ 后收益重启，但伴随剧烈的干预与踩踏波动。

## 远期流动性共同性 beta（Fan & Liu 2026）

Fan 与 Liu（2026，SSRN 7747438）提出**远期流动性共同性 beta**（forward-liquidity commonality beta，FLB）：某货币的相对远期买卖价差对总体远期非流动性的敏感度。

- **溢价来源**：高 FLB 货币获得更高的超额收益；买入高 FLB、卖出低 FLB 的横截面货币组合有显著溢价，且在控制标准货币因子后仍持续存在（摘要级结论）。
- **与套息的区别**：这里的溢价来自“远期盘口随全市场流动性一起变差”的流动性 beta，而不是利差或现货动量；它可与套息、动量、价值并列作为一条独立的货币风险维度。
- **边界**：仅读到摘要级信息，样本货币、样本期与溢价点数均未核实；SSRN 全文返回 403 未打开。不要据此直接构造实盘组合，须先核对原始论文与交易成本。

## 失效方式与反面证据

1. **流动性危机与避险货币踩踏崩盘（2008 年 10 月、2024 年 8 月日元套息大平仓）**：Brunnermeier et al. (2008) 证实套息组合高度暴露于资金流动性紧缩；2008 年秋 AUD/JPY 在两个月内暴跌超 $40\%$，抹平此前 5 年全部利差；2024 年 7–8 月日本央行意外加息叠加美国衰退恐慌，USD/JPY 在三周内从 $161$ 暴跌至 $142$，触发全球跨资产去杠杆连锁踩踏。
2. **央行汇率干预与政策突袭（2015 年瑞郎脱钩黑天鹅）**：低息融资货币（CHF、JPY）往往面临本国央行直接入市干预或货币政策框架突变；2015 年 1 月瑞士央行突然取消欧元兑瑞郎 $1.20$ 下限，瑞郎数分钟内暴涨近 $30\%$，导致大量做空瑞郎的杠杆套息账户瞬间穿仓倒欠券商资金。
3. **高息新兴货币恶性通胀与主权违约**：将高名义利率（如土耳其里拉 TRY、阿根廷比索 ARS）机械纳入套息多头腿是典型“假高息陷阱”——其高名义利率对应的是恶性通胀而非真实正利率，汇率长期单边贬值幅度远超票面利差。

## 原始研究与文献

- Lustig, H., Roussanov, N. & Verdelhan, A. (2011). *Common Risk Factors in Currency Markets.* Review of Financial Studies, 24(11), 3731-3777.
- Lustig, H., Roussanov, N. & Verdelhan, A. (2014). *Countercyclical Currency Risk Premia.* Journal of Financial Economics, 111(3), 527-553.
- Brunnermeier, M. K., Nagel, S. & Pedersen, L. H. (2008). *Carry Trades and Currency Crashes.* NBER Macroeconomics Annual, 23(1), 313-348.
- Du, W., Tepper, A. & Verdelhan, A. (2018). *Deviations from Covered Interest Rate Parity.* Journal of Finance, 73(3), 915-957.

## 关联卡片

[跨资产套息与全球套息因子](../multi-asset/cross-asset-carry-and-global-carry-factor.md) · [系统宏观与宏观动量](../multi-asset/systematic-global-macro-and-macro-momentum.md) · [国债现券-期货基差与资金套利](../multi-asset/treasury-cash-futures-basis-and-fi-arbitrage.md) · [FX 基准定盘微结构：东京 Nakane、ECB 与伦敦 WMR 16:00](fx-benchmark-fixings-gotobi-and-wmr.md) · [2024 日元套息交易踩踏复盘](../../07-postmortems-cases/case-carry-trade-unwind-yen-2024.md) · [货币动量](currency-momentum.md) · [货币价值（PPP）](currency-value.md) · [外汇实盘与回测复盘案例](../../07-postmortems-cases/case-forex-postmortem.md)

- [钉住汇率防御、Carry-to-Peg 与 SNB 2015-01-15 脱离下限](fx-pegs-carry-to-peg-and-snb-2015-break.md)
