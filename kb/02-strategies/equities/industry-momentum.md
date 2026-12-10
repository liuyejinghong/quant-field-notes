---
id: strat-industry-momentum
title: "行业 / 板块动量"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, industry, momentum, sector-rotation, factor-investing, etf]
evidence: peer-reviewed
sources:
  - "Moskowitz, T. J. & Grinblatt, M. (1999). *Do Industries Explain Momentum?* Journal of Finance, 54(4), 1249–1290."
  - "Grundy, B. D. & Martin, J. S. (2001). *Understanding the Nature of the Risks and the Source of the Rewards to Momentum Investing.* Review of Financial Studies, 14(1), 29–78."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "在行业或细分板块横截面上买强卖弱，可用低成本 ETF 直接捕捉宏观盈利周期轮动；其统计显著性高度依赖最近 1 个月的行业续涨而非 12-1，且窄池集中度与样本外回撤不可低估。"
---

# 行业 / 板块动量

> **核心判断**：行业动量（Industry Momentum）在短期（1–6 个月）呈现比个股更强的正自相关——与个股必须跳过最近 1 个月不同，行业指数在近 1 个月反而表现为续涨而非反转；但仅用 10–11 只大类行业 ETF 做轮动时横截面广度极窄，超额收益高度依赖细分行业颗粒度与风险预算控制。

| 维度 | 机构实务画像 |
|---|---|
| 难度与定位 | 🟢 ETF 轮动入门 / 🟡 细分行业（48–60 行业）机构多空配置 |
| 调仓频率 | 月度调仓为主（纯多头前 3 板块年化单边换手约 2.5–3.5 倍） |
| 标的池颗粒度 | 粗粒度：11 只 GICS 一级行业 ETF（XLK/XLF/XLE 等）；细粒度：FF48 / GICS 四级子行业组合 |
| 核心差异 | **不跳过最近 1 个月**（1-0 或 6-0 动量在行业层往往优于 12-1，与个股完全相反） |

## 核心机制与经济逻辑

Moskowitz & Grinblatt (1999) 首次提出行业成分解释了个股动量收益的相当大一部分，后续 Grundy & Martin (2001) 澄清：**个股动量与行业动量是两个独立并存的效应**，但二者的时间结构截然不同：

1. **为什么行业在近 1 个月不反转反而续涨**：个股的短期 1 个月反转主要源于单只股票的流动性冲击与做市商存货再平衡；当把同行业数十只股票聚合成行业指数时，特质流动性噪声在横截面上相互抵消，留下的是**宏观政策、商品价格、利率周期与产业链上下游盈利修正**（Lead-Lag Across Supply Chains）驱动的共同基本面漂移，因此 1 个月期行业动量本身就具有强正自相关。
2. **机构资金配置滞后**：公募基金、养老金与主题 ETF 的行业超配/低配调整受投委会审批与基准偏离限制，跨季度缓慢流入强势赛道（如能源周期、AI 算力、防御消费），进一步延长行业趋势持续期。

## 精确信号与数学定义

设行业集合为 $g \in \{1, \dots, G\}$（例如 $G=11$ 个 GICS 一级板块或 $G=49$ 个 Fama-French 行业）。行业 $g$ 在月末 $t$ 的市值加权总回报指数为 $P_g(t)$，过去 $L$ 个月（常见 $L \in \{1, 3, 6, 12\}$，**不强制跳过第 $t$ 月**）的原始收益与波动率调整动量分别为：

$$R_g(t, L) = \frac{P_g(t)}{P_g(t-L)} - 1, \qquad S_g(t) = \frac{1}{|\mathcal{L}|} \sum_{L \in \mathcal{L}} \frac{R_g(t, L)}{\hat{\sigma}_g(t) \sqrt{L / 12}}$$

其中 $\hat{\sigma}_g(t)$ 为行业 $g$ 过去 63 个交易日的年化实现波动率。波动率标准化至关重要：能源（XLE）、科技（XLK）的年化波动率常是公用事业（XLU）、必需消费（XLP）的 1.8–2.5 倍，若按原始收益排序，策略会在牛熊交替时自动变成“高波动行业赌博”。

### 组合构建、纯多头 vs 多空与执行规则

| 方案类型 | 信号与持仓规则 | 风险控制与中性化 | 典型换手与特征 |
|---|---|---|---|
| **纯多头 ETF 轮动** | 11 只 GICS 行业 ETF，按 3/6/12M 复合波动率调整得分等权持有前 3 名 | 叠加绝对动量门槛（得分对应收益 $< R_{\text{RF}}$ 的仓位切入短债 BIL） | 年化双边换手 250%–350%，对标 SPY 年化追踪误差 6%–10% |
| **细粒度多空行业中性** | 48–60 个二级/三级子行业组合，做多前 20%、做空后 20% | 事前 Beta 中性（按 60 日滚动 $\hat{\beta}_g$ 调整多空腿名义敞口使 $\sum w_g \hat{\beta}_g = 0$） | 广度显著扩大（$N \approx 50$），需底层一篮子个股或行业互换执行 |
| **个股多因子耦合** | 在个股多因子模型中拆分行业动量与行业内个股动量 | 行业动量给予低权重与波动率封顶，避免与个股动量双重叠加同一赛道 | 防止全组合在单一热门板块（如科技/生物医药）敞口失控 |

```python
# 波动率调整复合行业动量 + 现金过滤骨架
def industry_momentum_weights(prices_daily, rf_prices, top_k=3, lookbacks=(21, 63, 126, 252)):
    vol = prices_daily.pct_change().iloc[-63:].std() * (252 ** 0.5)
    scores = sum((prices_daily.iloc[-1] / prices_daily.iloc[-1 - L] - 1.0) / (vol * (L / 252) ** 0.5)
                 for L in lookbacks) / len(lookbacks)
    top_sectors = scores.nlargest(top_k).index
    r_12m = prices_daily.iloc[-1] / prices_daily.iloc[-253] - 1.0
    rf_12m = rf_prices.iloc[-1] / rf_prices.iloc[-253] - 1.0
    w = {s: (1.0 / top_k if r_12m[s] > rf_12m else 0.0) for s in top_sectors}
    w["CASH"] = 1.0 - sum(w.values())
    return w
```

## 摩擦与容量现实

- **一级行业 ETF 极低摩擦**：美股 11 只 Select Sector SPDR（XLK、XLF、XLE 等）日均成交额均在数亿至数十亿美元，买卖价差 1–3 bps，借券费率普遍处于普通券水平（GC，约 0.3%–0.6%/年），纯多头与多空 ETF 方案均具备十亿至百亿美元级容量，交易成本几乎不构成障碍。
- **细分行业与个股篮子的隐性成本**：实证文献中行业动量最强的超额收益来自 **FF48 / 细分主题行业**（而非仅 11 个大类板块），但细分行业 ETF 存在较高管理费（35–75 bps/年）、宽价差（10–25 bps）与空头借券昂贵（生物医药、新能源、区域银行 ETF 融券费率常飙升至 2%–8%）。
- **行业分类变更与回测前视偏差**：GICS 分类历经多次重大调整（如 2016 年拆分房地产 XLRE、2018 年将 Meta/Alphabet/Netflix 移入通信服务 XLC），使用现行成分股回溯构造历史行业指数会引入严重的前视偏差与分类重构失真。

## 失效方式与反面证据

1. **横截面广度不足与高追踪误差（Low Breadth Penalty）**：在仅 11 只一级行业 ETF 上选前 3 名，根据 Grinold 基本定律 $IR \approx IC \sqrt{BR}$，独立赌注极少，业绩高度依赖极少数宏观事件（如 2022 年及时切入能源 XLE、2023 年抱紧科技 XLK）；一旦主线判断滞后一个季度，相对标普 500 的年化跑输可达 8%–15%。
2. **宏观风格剧烈切换引发行业动量急刹（Sector Rotation Whipsaw）**：当利率预期、地缘冲突或美联储口径发生突变（例如 2020 年 11 月疫苗消息引发科技/消费瞬间切向能源/金融，或 2023 年 3 月硅谷银行事件引发金融板块跳空暴跌），月度行业动量组合恰好满仓上一轮强势板块、做空反转板块，在 3–5 个交易日内即可回吐全年收益。
3. **Moskowitz & Grinblatt 原结论的后续反证（1 个月效应主导）**：Grundy & Martin (2001) 与 Nijman 等后续研究指出，若在行业动量中同样跳过最近 1 个月或剔除 1 月份日历效应，大类行业动量的统计显著性大幅缩水；也就是说，行业动量的大部分超额收益来源于**短期 1–3 个月的极快换手轮动**，而这正是换手率最高、对滑点与税负最敏感的区间。
4. **市值权重极端集中导致的“伪行业、真个股”风险**：在现代美股板块 ETF 中，XLK 前两大成分股（Apple、Microsoft/Nvidia）权重合计超 40%，XLC 前两大成分股权重近 45%，XLE 前两大石油巨头权重超 40%；所谓“行业动量”在实盘中很大程度上退化为少数超级权重股的集中动量赌博。

## 原始研究与文献

- Moskowitz, T. J. & Grinblatt, M. (1999). *Do Industries Explain Momentum?* Journal of Finance, 54(4), 1249–1290.
- Grundy, B. D. & Martin, J. S. (2001). *Understanding the Nature of the Risks and the Source of the Rewards to Momentum Investing.* Review of Financial Studies, 14(1), 29–78.
- Scowcroft, A. & Sefton, J. (2005). *Understanding Momentum.* Financial Analysts Journal, 61(2), 64–82.

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [残差动量](residual-momentum.md) · [52 周新高动量](52-week-high.md) · [双动量](../multi-asset/dual-momentum.md) · [波动率管理组合](../multi-asset/volatility-targeting.md) · [2009 年动量崩盘复盘](../../07-postmortems-cases/case-momentum-crash-2009.md) · [时点数据与公司行为复权](../../03-backtesting-validation/point-in-time-and-corporate-actions.md)
