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
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-11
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

## 失效方式与反面证据

1. **流动性危机与避险货币踩踏崩盘（2008 年 10 月、2024 年 8 月日元套息大平仓）**：Brunnermeier et al. (2008) 证实套息组合高度暴露于资金流动性紧缩；2008 年秋 AUD/JPY 在两个月内暴跌超 $40\%$，抹平此前 5 年全部利差；2024 年 7–8 月日本央行意外加息叠加美国衰退恐慌，USD/JPY 在三周内从 $161$ 暴跌至 $142$，触发全球跨资产去杠杆连锁踩踏。
2. **央行汇率干预与政策突袭（2015 年瑞郎脱钩黑天鹅）**：低息融资货币（CHF、JPY）往往面临本国央行直接入市干预或货币政策框架突变；2015 年 1 月瑞士央行突然取消欧元兑瑞郎 $1.20$ 下限，瑞郎数分钟内暴涨近 $30\%$，导致大量做空瑞郎的杠杆套息账户瞬间穿仓倒欠券商资金。
3. **高息新兴货币恶性通胀与主权违约**：将高名义利率（如土耳其里拉 TRY、阿根廷比索 ARS）机械纳入套息多头腿是典型“假高息陷阱”——其高名义利率对应的是恶性通胀而非真实正利率，汇率长期单边贬值幅度远超票面利差。

## 原始研究与文献

- Lustig, H., Roussanov, N. & Verdelhan, A. (2011). *Common Risk Factors in Currency Markets.* Review of Financial Studies, 24(11), 3731-3777.
- Lustig, H., Roussanov, N. & Verdelhan, A. (2014). *Countercyclical Currency Risk Premia.* Journal of Financial Economics, 111(3), 527-553.
- Brunnermeier, M. K., Nagel, S. & Pedersen, L. H. (2008). *Carry Trades and Currency Crashes.* NBER Macroeconomics Annual, 23(1), 313-348.

## 关联卡片

[跨资产套息与全球套息因子](../multi-asset/cross-asset-carry-and-global-carry-factor.md) · [系统宏观与宏观动量](../multi-asset/systematic-global-macro-and-macro-momentum.md) · [FX 基准定盘微结构：东京 Nakane、ECB 与伦敦 WMR 16:00](fx-benchmark-fixings-gotobi-and-wmr.md) · [2024 日元套息交易踩踏复盘](../../07-postmortems-cases/case-carry-trade-unwind-yen-2024.md) · [货币动量](currency-momentum.md) · [货币价值（PPP）](currency-value.md) · [外汇实盘与回测复盘案例](../../07-postmortems-cases/case-forex-postmortem.md)
