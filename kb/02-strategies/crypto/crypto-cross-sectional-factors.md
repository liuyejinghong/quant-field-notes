---
id: strat-crypto-cross-sectional-factors
title: "加密因子（规模、动量）"
domain: 02-strategies
subdomain: crypto
kind: strategy
markets: [crypto-spot, crypto-perp]
tags: [crypto, cross-sectional, factor, size, momentum, survivorship-bias]
evidence: peer-reviewed
sources:
  - "Liu, Y., Tsyvinski, A. & Wu, X. (2022). *Common Risk Factors in Cryptocurrency.* Journal of Finance, 77(2), 1133-1177."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "在加密币种横截面上构建市场、规模与周度动量三因子多空组合；学术纸面溢价显著，但实盘高度受制于幸存者偏差、微盘币不可成交滑点、永续高费率与山寨季风格剧烈反转。"
---

# 加密因子（规模、动量）

> **核心判断**：Liu-Tsyvinski-Wu (2022) 证明了加密横截面存在类似 Fama-French 的三因子结构（市场、规模、动量），但学术收益几乎全部集中在流动性最差的小市值尾部；一旦施加真实成交额门槛、永续合约可做空约束与滑点，纯小币规模溢价往往消失，能实盘落地的只剩高流动性币池的动量/波动率修正变体。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 每周（7 天）或每 3–7 天动态调仓 | 主流 CEX 可做空永续合约前 50–100 流动性币种 |

## 核心机制与经济逻辑

加密货币横截面收益分化极大，在同一周内领涨叙事板块与弱势旧币的收益差可达 $30\%\text{–}80\%$。Liu, Tsyvinski & Wu (2022) 检验了 20 余个加密横截面异象，发现绝大多数异象可由**加密市场（CMKT）**、**规模（CSMB）** 和**动量（CMOM）** 三个共同风险因子解释：

- **注意力轮动与动量惯性**：加密生态缺乏财报周期，资金按赛道叙事（Layer1、AI、DeFi、Meme）接力轮动，过去 1–4 周领涨币种持续吸引媒体曝光与散户追捧，形成跨币种相对强弱延续。
- **流动性溢价与套利受限（规模因子）**：小市值币种做市商覆盖少、做空渠道稀缺、信息不对称严重，持有者要求更高的流动性风险补偿——但这恰恰意味着其纸面高收益对应极高的真实交易摩擦。

## 精确信号公式与数学定义

设 $t$ 时刻满足流动性门槛的可交易币池为 $\mathcal{U}_t$（排除稳定币与封装资产），第 $i$ 个币种流通市值为 $\text{MCap}_{i,t}$，过去 $L$ 天（标准取 $L = 21$ 天或 $7\text{–}28$ 天等权复合）对数收益率为 $r_{i,t-L:t}$：

1. **横截面规模因子（Size）与波动率调整动量因子（Risk-Adjusted Momentum）**：

$$S_{i,t}^{\text{size}} = -\ln(\text{MCap}_{i,t}), \qquad S_{i,t}^{\text{mom}} = \frac{\sum_{\tau=t-L+1}^{t} r_{i,\tau}}{\hat{\sigma}_{i,t} \cdot \sqrt{L}}$$

对截面上所有币种做中位数去极值（Winsorize at 5%/95%）与横截面 Z-score 标准化后合成复合得分：

$$Z_{i,t} = \alpha \cdot z\!\left(S_{i,t}^{\text{mom}}\right) + (1 - \alpha) \cdot z\!\left(S_{i,t}^{\text{size}}\right)$$

2. **Dollar-Neutral / Beta-Neutral 组合权重**：做多得分最高的顶部五分位 $Q_5$、做空底部五分位 $Q_1$，并用滚动 30 日对 BTC 的贝塔 $\hat{\beta}_{i,t}$ 约束净市场敞口为零：

$$\sum_{i \in Q_5} w_i = +0.5, \quad \sum_{j \in Q_1} w_j = -0.5, \quad \left|\sum_{i \in \mathcal{U}_t} w_i \hat{\beta}_{i,t}\right| \le 0.10$$

## 组合构建、权重与执行规则

| 关键环节 | 实盘可落地规范 | 学术回测常见陷阱 |
|---|---|---|
| 币池过滤（Point-in-Time） | 过去 30 日日均成交额 `≥ $20M` 且在主交易所有 USDT 永续合约 | 纳入日成交不足 `$100k` 的死币，回测虚增 $3\times$ 夏普 |
| 权重方式 | 波动率倒数加权（$w_i \propto 1/\hat{\sigma}_{i,t}$）并设单币上限 $5\%$ | 等权导致个别高波小币主导全部组合方差 |
| 调仓节奏 | 每周按固定时间分批调仓，或采用 7 日滚动子组合（Tranching）平滑换手 | 每周单点全仓切换，冲击成本与时间运气噪声极大 |
| 资金费率扣减 | 做空腿剔除年化负资金费率极端（如 $< -50\%$）的逼空高危币 | 忽略永续空头在空头拥挤时倒贴的高额负资金费率 |

```python
# 横截面波动率调整动量多空打分（仅在流动性合规永续币池内运行）
def build_cs_weights(panel_df, lookback=21, top_q=0.2, cap=0.05):
    eligible = panel_df[(panel_df["adv_30d_usd"] >= 2e7) & (panel_df["has_perp"])].copy()
    eligible["mom_score"] = eligible[f"ret_{lookback}d"] / eligible["vol_30d"].clip(lower=0.02)
    z = (eligible["mom_score"] - eligible["mom_score"].mean()) / eligible["mom_score"].std()
    longs = eligible.loc[z >= z.quantile(1 - top_q)]
    shorts = eligible.loc[z <= z.quantile(top_q)]
    w_long = (1.0 / longs["vol_30d"]).pipe(lambda s: (s / s.sum() * 0.5).clip(upper=cap))
    w_short = -(1.0 / shorts["vol_30d"]).pipe(lambda s: (s / s.sum() * 0.5).clip(upper=cap))
    return w_long.combine_first(w_short).fillna(0.0)
```

## 市场摩擦与数据需求

- **高换手摩擦吞噬 Alpha**：周度横截面动量单边周换手常达 $40\%\text{–}70\%$（年化双边换手 $40\times\text{–}70\times$）；在山寨永续盘口单边 $10\text{–}25\text{ bps}$ 的综合费用与滑点下，年化交易成本即达 $6\%\text{–}15\%$。
- **借币与做空不对称**：现货端几乎无法稳定融币做空小币，实际只能通过永续合约做空；而最弱势币种在暴跌中常出现高负资金费率与交易所调低杠杆上限/下架合约。
- **数据需求**：必须使用**含已退市币种的 Point-in-Time 历史数据**（每日流通市值、成交额、永续合约上线与下架时间戳、含真实结算时间戳与 `funding_interval_hours` 的资金费率历史，不写死 8h 周期）；切忌直接用当前交易所存活列表回溯历史。

## 学术与实证表现边界

Liu, Tsyvinski & Wu (2022) 在 2014–2020 年覆盖 1,800+ 币种的样本中测得：规模因子（CSMB）周均收益约 $3.4\%$，动量因子（CMOM，3 周回看）周均收益约 $2.4\%$，三因子模型将绝大多数加密异象的 Alpha 吸收至不显著。然而后续实盘复现（如 Cong et al., 2023 及主流加密对冲基金 2021–2025 样本外检验）指出：**规模因子收益超过 80% 来自市值低于 `$10M` 且不可做空的微盘币**；在排名前 100 的永续流动性币池内，规模溢价近乎消失（甚至呈负值，因大币抗跌且山寨长期通胀解锁），动量因子在扣除成本后年化夏普缩水至 $0.6\text{–}1.2$，且容量上限高度受限。

## 失效方式与反面证据

1. **极端幸存者偏差（Survivorship Bias）与代币解锁陷阱**：数以千计的 2017/2021 年中小市值币种已归零或下架，仅用当前榜单回测会严重高估规模因子；同时 2023–2025 年高 FDV 低流通新币的持续线性解锁，导致小市值山寨长期单边跑输 BTC（规模因子彻底反转）。
2. **弱势空头腿突发妖币逼空（Short Squeeze）**：被排在底部五分位做空的低流动性山寨币，极易遭主力资金控盘在 24 小时内暴力拉升 $100\%\text{–}300\%$（如 2023 年 TRB、YGG、CYBER 事件），单只空头币即可击穿整个横截面多空组合月度收益。
3. **跨币种动量崩盘与均值回归切换**：在熊市尾部转牛市初期（或重大利好引发全市场普涨时），前期跌幅最深的弱势高 Beta 垃圾币反弹幅度远超稳健强势币，导致“做多强势、做空弱势”的横截面动量组合在几天内发生剧烈回撤。
4. **短期周度反转污染**：在极短窗口（1–5 天）内，流动性好的主流币常呈现做市库存回归驱动的短期反转，若动量信号未剔除最近 1–2 天噪声或未做波动率归一化，胜率会显著下滑。

## 原始研究与文献

- Liu, Y., Tsyvinski, A. & Wu, X. (2022). *Common Risk Factors in Cryptocurrency.* Journal of Finance, 77(2), 1133-1177.
- Liu, Y. & Tsyvinski, A. (2021). *Risks and Returns of Cryptocurrency.* Review of Financial Studies, 34(6), 2689-2727.

## 关联卡片

[加密货币趋势跟踪](crypto-trend-following.md) · [加密因子研究层架构](../../06-research-systems/crypto-factor-layer.md) · [资金费率套息 / 期现基差](funding-rate-basis.md) · [新币上线高估值衰减与做空风险](crypto-new-listing-momentum-and-short.md) · [加密永续统计套利：特征、IC 衰减与信号合成](crypto-stat-arb-features-ic-decay-and-combination.md)：补充特征 IC 衰减、横截面/时序合成与 momo 量纲 bug 重算边界。
