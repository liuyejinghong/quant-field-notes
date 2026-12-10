---
id: strat-currency-momentum
title: "货币动量（横截面外汇动量）"
domain: 02-strategies
subdomain: currencies
kind: strategy
markets: [fx]
tags: [currencies, currency, momentum, fx, forward-excess-return, emerging-markets]
evidence: peer-reviewed
sources:
  - "Menkhoff, L., Sarno, L., Schmeling, M. & Schrimpf, A. (2012). *Currency Momentum Strategies.* Journal of Financial Economics, 106(3), 660-684."
  - "Asness, C. S., Moskowitz, T. J. & Pedersen, L. H. (2013). *Value and Momentum Everywhere.* Journal of Finance, 68(3)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "基于包含利差的外汇远期超额总收益对货币横截面排序，做多近期强势货币、做空弱势货币；与 FX Carry 相关性低且在避险危机期提供对冲保护，但实证利润高度集中于高摩擦新兴货币且短周期换手昂贵。"
---

# 货币动量（横截面外汇动量）

> **核心判断**：货币动量并非纯粹的即期汇率追涨杀跌，必须基于包含利率差在内的**远期超额总收益**排序；它与外汇套息（FX Carry）天然低相关并在危机崩盘中提供宝贵的保护，但 Menkhoff et al. (2012) 的经典发现隐藏着致命现实约束——高额纸面收益的大部分来自点差高昂、容量狭小的新兴市场小币种，纯 G10 货币动量的扣费后独立夏普相当平庸。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每月调仓（信号回看 1、3、6、12 个月） | G10 及高流动性新兴市场外汇远期 / 期货（约 15–25 种货币） |

## 核心机制与经济逻辑

外汇市场由央行货币政策周期、跨国资本流与企业贸易结汇共同驱动，对宏观基本面变化的定价存在显著渐进性。Menkhoff, Sarno, Schmeling & Schrimpf (2012) 系统验证了 48 种货币 35 年样本，证实横截面货币动量不能被传统套息因子、全球波动率风险或商业周期风险完全解释。

- **央行加息/降息周期的强惯性**：主要央行调整政策利率往往持续 6–18 个月（而非一步到位），利差预期与跨境债券资金流随之缓慢重估，驱动汇率在数月尺度上延续既有趋势。
- **机构套保与延迟反应**：大型跨国企业与主权基金调整外汇敞口与外汇储备配置具有季度审批滞后，造成持续性的非价格敏感资金流（Slow-Moving Capital）。
- **套息的危机保险伴侣**：当全球危机爆发导致 FX Carry 崩盘时，低息避险货币（USD、JPY、CHF）率先走强、高息商品货币走弱，中短周期货币动量会迅速翻多避险货币、翻空高息货币，从而对冲掉组合中套息腿的部分左尾回撤。

## 精确信号公式与数学定义

1. **包含利差的货币总超额收益（Forward-Implied Excess Return）**：回测与信号构建绝不能只用即期汇率变化 $\Delta s$（否则会严重低估高息货币的真实持仓收益）。设 $s_{i,t} = \ln S_{i,t}$、$f_{i,t} = \ln F_{i,t}$（外币/美元标价），单月做多外币 $i$ 兑美元的真实对数超额收益为：

$$rx_{i,t} = f_{i,t-1} - s_{i,t} = (f_{i,t-1} - s_{i,t-1}) - (s_{i,t} - s_{i,t-1})$$

2. **多周期复合横截面动量信号**：Menkhoff et al. (2012) 发现外汇动量在较短回看期（1–3 个月）衰减最快但毛收益最高，而 3–12 个月换手更低更适合机构实盘。生产上常采用多周期波动率标准化合成信号（与美股不同，外汇横截面**无需跳过最近 1 个月**，因最近 1 个月在外汇上呈动量延续而非反转）：

$$M_{i,t} = \frac{1}{|L|} \sum_{\ell \in \{1, 3, 6, 12\}} \frac{\sum_{k=0}^{\ell-1} rx_{i,t-k}}{\hat{\sigma}_{i,t}\sqrt{\ell}}$$

3. **截面排序与风险平价多空权重**：在每月末将货币按 $M_{i,t}$ 排序，做多前三分位（或前五分位）赢家货币、做空后三分位输家货币，并按过去 60 日波动率倒数加权以平衡低波欧元/英镑与高波商品/新兴货币的风险贡献：

$$w_{i,t} = \begin{cases} +\dfrac{c_t}{\hat{\sigma}_{i,t}}, & i \in \text{Top } 1/3 \\[6pt] -\dfrac{c_t}{\hat{\sigma}_{i,t}}, & i \in \text{Bottom } 1/3 \\[6pt] 0, & \text{其他} \end{cases}, \qquad \sum_i w_{i,t} \approx 0 \text{（近似美元中性）}$$

## 组合构建、权重与执行规则

| 关键设计项 | 学术高收益版（1M 回看） | 机构可交易实战版（多周期融合） |
|---|---|---|
| 货币池 | 48 国货币（含大量低流动性新兴与前沿货币） | G10 + 前 10 高流动性可交割新兴货币（MXN、ZAR、PLN、CZK、SGD、KRW 等） |
| 回看窗口 | 单一 1 个月或 3 个月超额收益 | 1M / 3M / 6M / 12M 等权复合，大幅压降月度换手率 |
| 调仓频率 | 每月全仓重置 | 月频调仓 + 排名缓冲带（Buffer），或每周滚动 1/4 仓位分批调仓（Tranching） |
| 组合协同 | 独立运行易陷入多年平盘 | 与 [外汇套息](fx-carry.md) 及 [货币价值](currency-value.md) 按 $35\% / 40\% / 25\%$ 风险预算复合 |

```python
# 跨周期外汇横截面动量（基于含利差的对数超额收益序列）
def fx_momentum_weights(monthly_rx_df, daily_vol_ann, lookbacks=(1, 3, 6, 12), top_frac=1/3):
    scores = sum(
        monthly_rx_df.iloc[-lb:].sum() / (daily_vol_ann * (lb / 12.0) ** 0.5)
        for lb in lookbacks
    ) / len(lookbacks)
    ranked = scores.dropna().sort_values()
    k = max(3, int(len(ranked) * top_frac))
    w = pd.Series(0.0, index=ranked.index)
    w.loc[ranked.index[-k:]] = +1.0 / daily_vol_ann.loc[ranked.index[-k:]]
    w.loc[ranked.index[:k]] = -1.0 / daily_vol_ann.loc[ranked.index[:k:]]
    return w / w.abs().sum()
```

## 市场摩擦与数据需求

- **换手率与买卖价差对 1M 动量的致命侵蚀**：1 个月回看期的横截面货币动量单边月换手高达 $80\%\text{–}120\%$；Menkhoff et al. (2012) 明确测算，计入真实历史 Bid-Ask 价差后，新兴市场短周期动量的净收益直接腰斩超过 $40\%\text{–}60\%$。
- **盯住汇率与资本管制失真**：部分挂钩美元或实行爬行盯住的货币（如 HKD、SAR 或历史上的特定新兴货币）几乎无波动却存在稳定利差，若按波动率倒数加权会分配极大杠杆头寸，必须通过波动率下限裁剪或预先剔除盯住货币来规避。
- **数据需求**：每日/每月末同步定盘的即期汇率、1 个月远期汇率（含真实 Bid/Ask 报价）以及可交割/NDF 市场状态标记；严禁在回测中将不可自由交割的前沿货币按 G10 零滑点成交。

## 学术与实证表现边界

Menkhoff et al. (2012) 在 1976–2010 年 48 国样本中测得：1 个月回看/1 个月持有策略的毛年化超额收益高达 $10\%$（夏普约 $0.90\text{–}1.0$），但同时揭示了两条关键边界——第一，**收益高度集中在高特异波动、高国家风险的次级与新兴货币**，仅在流动性最好的前 10–15 种发达国家货币（G10）中，年化毛收益骤降至 $3\%\text{–}4\%$、夏普仅约 $0.35\text{–}0.45$；第二，2010 年后各国央行进入长期同步量化宽松与低波动压制周期，G10 横截面货币动量连续多年表现低迷，直至 2022–2024 年欧美日货币政策剧烈分化才重新恢复正超额收益。

## 失效方式与反面证据

1. **央行同步宽松与汇率区间震荡期失血（2015–2019 年）**：当美联储、欧央行与日央行同时陷入零利率/负利率泥潭，主要货币缺乏持续利率分化驱动，汇率在窄幅箱体内反复均值回归，横截面动量陷入长达数年的持续磨损。
2. **央行突发转向与政策反转鞭打（Policy Pivot Whipsaw）**：外汇趋势高度依赖货币政策预期；一旦核心通胀意外回落或央行口头干预/直接下场抛售外汇（如 2022 年秋与 2024 年夏日本财务省多次突袭干预汇市），前期单边领涨或领跌货币会在数日内暴力反向波动 $5\%\text{–}10\%$，动量多空两端同时挨打。
3. **小币种流动性幻觉与高换手摩擦**：在样本内回测贡献最多收益的高波动新兴货币，实盘中常在极端波动月面临远期点差飙升与做市商撤单，导致策略“纸面夏普 $1.0$、实盘扣费归零”。

## 原始研究与文献

- Menkhoff, L., Sarno, L., Schmeling, M. & Schrimpf, A. (2012). *Currency Momentum Strategies.* Journal of Financial Economics, 106(3), 660-684.
- Asness, C. S., Moskowitz, T. J. & Pedersen, L. H. (2013). *Value and Momentum Everywhere.* Journal of Finance, 68(3), 929-985.

## 关联卡片

[外汇套息与美元套息](fx-carry.md) · [货币价值（PPP）](currency-value.md) · [时间序列动量（趋势跟踪）](../multi-asset/time-series-momentum.md) · [外汇实盘与回测复盘案例](../../07-postmortems-cases/case-forex-postmortem.md)
