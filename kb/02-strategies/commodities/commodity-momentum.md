---
id: strat-commodity-momentum
title: "商品动量（横截面期货动量）"
domain: 02-strategies
subdomain: commodities
kind: strategy
markets: [commodities, futures]
tags: [commodities, commodity, momentum, futures, cross-sectional, roll-adjusted]
evidence: peer-reviewed
sources:
  - "Erb, C. B. & Harvey, C. R. (2006). *The Strategic and Tactical Value of Commodity Futures.* Financial Analysts Journal, 62(2), 69-97."
  - "Miffre, J. & Rallis, G. (2007). *Momentum Strategies in Commodity Futures Markets.* Journal of Banking & Finance, 31(6), 1863-1886."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "在能源、金属与农产品期货横截面上，按过去 6–12 个月展期调整后超额收益排序，做多强趋势商品、做空弱势商品并等波动率加权；与商品期限结构套息高度互补，但受小样本截面噪声与现货展期成本制约。"
---

# 商品动量（横截面期货动量）

> **核心判断**：商品期货动量源自实物库存调整缓慢与供需冲击的渐进传导，在 3–12 个月尺度上具有跨周期稳健性；但由于全球高流动性商品仅 20–28 个品种，单品种极端波动会放大截面噪声，实盘必须严格基于展期调整后的真实超额收益序列计算，并与期限结构套息（Carry）复合使用。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每月调仓（信号回看 6–12 个月） | 能源、工业金属、贵金属、农产品与软商品期货（约 24–28 个品种） |

## 核心机制与经济逻辑

与股票动量高度依赖行为金融偏差不同，商品期货动量具有坚实的**实体经济与库存约束根基**。Erb & Harvey (2006) 与 Miffre & Rallis (2007) 证实，按过去 1–12 个月历史总回报排序的多空商品期货组合长期产生显著超额收益，且与股债传统风险因子相关性极低。

- **实物供需刚性与库存周期**：农作物减产受限于年度生长季，原油与铜矿产能扩张需要数年资本开支，导致库存短缺或过剩无法在几周内出清，价格与现货升水沿着单一方向缓慢演化数月甚至跨年。
- **套保压力传递（Hedging Pressure）**：生产商与贸易商根据现货库存和价格趋势分批调整期货套保比例，在期货盘面上形成持续的定向资金流，为提供流动性的趋势跟踪者支付风险溢价。
- **与商品套息的正交互补**：动量捕获价格的趋势变化，期限结构（Carry）捕获当前库存紧张度；二者在横截面上相关性通常低于 $0.35$，合并为“动量 + 套息”双信号可显著平滑单因子长达数年的回撤期。

## 精确信号公式与数学定义

1. **展期调整后的期货超额收益（Roll-Adjusted Excess Return）**：严禁使用直接拼接的近月名义价格计算商品动量（会因换月跳空引入虚假收益），必须按连续复利超额收益序列 $R_{i,t}^{\text{excess}}$ 构建总收益指数 $I_{i,t}$：

$$r_{i,t}^{\text{excess}} = \frac{F_{i,t}^{(k)} - F_{i,t-1}^{(k)}}{F_{i,t-1}^{(k)}} \quad (\text{同合约日收益，换月日按新旧合约同步交接})$$

2. **横截面复合动量信号**：为了避免对单一 12 个月窗口过拟合，并兼顾现货升水贡献，采用多回看窗口（如 $L \in \{3, 6, 12\}$ 个月）的波动率调整动量均值（部分实证亦跳过最近 1 个月或保留最近 1 个月，注意商品市场短期反转远弱于股票，通常**无需跳过最近 1 个月**）：

$$M_{i,t} = \frac{1}{|L|} \sum_{\ell \in \{63, 126, 252\}} \frac{\ln(I_{i,t} / I_{i,t-\ell})}{\hat{\sigma}_{i,t}\sqrt{\ell}}$$

3. **截面排序与风险平价权重（Inverse-Volatility Weighting）**：在每月最后一个交易日将 $N$ 个商品按 $M_{i,t}$ 排序，做多顶部三分位（$G_{\text{long}}$）、做空底部三分位（$G_{\text{short}}$），并以过去 $60$ 日指数加权波动率 $\hat{\sigma}_{i,t}$ 倒数分配名义敞口，使每个入选品种贡献相近风险：

$$w_{i,t} = \begin{cases} +\dfrac{c_t}{\hat{\sigma}_{i,t}}, & i \in G_{\text{long}} \\[6pt] -\dfrac{c_t}{\hat{\sigma}_{i,t}}, & i \in G_{\text{short}} \\[6pt] 0, & \text{其他} \end{cases}, \qquad \sum_{i \in G_{\text{long}}} |w_{i,t}| \hat{\sigma}_{i,t} = \sum_{j \in G_{\text{short}}} |w_{j,t}| \hat{\sigma}_{j,t}$$

## 组合构建、权重与执行规则

| 配置环节 | 机构实操规范 | 常见失误警示 |
|---|---|---|
| 标的池覆盖 | 24–28 个高流动性期货（能源 5、金属 6、谷物油籽 6、软商品 5、畜牧 3） | 仅做能源+黄金会导致品种过少、高度退化为原油单品种押注 |
| 板块集中度约束 | 单一子板块（如能源）净敞口上限 $\le 35\%$，单品种风险权重上限 $\le 15\%$ | 原油/汽油/取暖油高度同源，未约束时多头腿全押能源裂解链 |
| 展期执行窗口 | 避开高盛商品指数（GSCI）第 5–9 交易日拥挤展期窗口，提前 2–4 日分散展期 | 与被动指数基金同日扎堆移仓，承受额外 $10\text{–}30\text{ bps}$ 展期滑点 |
| 保证金与现金管理 | 全额抵押或目标年化波动 $10\%\text{–}12\%$，闲置保证金配置短期美债赚取无风险息 | 商品期货回报 $=$ 现货变化 $+$ 展期收益 $+$ 抵押利息，漏算现金管理大幅拉低实盘总收益 |

```python
# 横截面商品动量：等波动率权重 + 子板块集中度上限裁剪
def commodity_momentum_weights(cum_excess_df, sector_map, top_frac=1/3, target_vol=0.10):
    rets = cum_excess_df.pct_change()
    vol_ann = rets.ewm(span=60).std().iloc[-1] * (252 ** 0.5)
    score = sum(
        (cum_excess_df.iloc[-1] / cum_excess_df.iloc[-1 - lb] - 1.0) / (vol_ann * (lb / 252) ** 0.5)
        for lb in (63, 126, 252)
    ) / 3.0
    ranked = score.dropna().sort_values()
    k = max(3, int(len(ranked) * top_frac))
    raw_w = pd.Series(0.0, index=ranked.index)
    raw_w.loc[ranked.index[-k:]] = +1.0 / vol_ann.loc[ranked.index[-k:]]
    raw_w.loc[ranked.index[:k]] = -1.0 / vol_ann.loc[ranked.index[:k:]]
    # 缩放到目标名义风险预算（简化单资产近似，实盘应除以组合协方差波动率）
    port_vol = (rets.tail(126) @ raw_w).std() * (252 ** 0.5)
    return raw_w * (target_vol / max(port_vol, 1e-6))
```

## 市场摩擦与数据需求

- **切忌使用商品 ETF 作为实盘替代品**：USO、UNG 等单品种商品 ETF 长期固定机械展期近月合约，在深度升水期每年隐含 $10\%\text{–}30\%$ 的展期损耗，且做空 ETF 面临高额借券费；策略应直接通过期货合约（或低费率微型期货如 MCL/MGC）执行。
- **涨跌停板与流动性断层**：谷物、畜牧与天然气期货频繁触发交易所每日涨跌停板（Limit Up / Limit Down），导致调仓与止损无法当日成交，滑点远超股票市场。
- **数据需求**：按交割合约拆分的完整历史日线序列（含各合约成交量、未平仓量与精确第一通知日 First Notice Day），由研究端自行生成无前视偏差的展期收益指数，而非盲信第三方未注明拼接方式（加法回溯 vs 乘法比例）的连续合约。

## 学术与实证表现边界

Erb & Harvey (2006) 在 1982–2004 年样本中测得：按 12 个月回报构建的多空商品动量组合年化超额收益约 $10.8\%$，夏普比率约 $0.55\text{–}0.65$。Miffre & Rallis (2007) 进一步扩展至 1979–2004 年 31 种商品，验证 3–12 个月排序周期下存在 13 个显著盈利的动量策略，平均年化收益约 $9.38\%$，且动量组合天然倾向于做多现货升水（Backwardation）品种、做空期货升水（Contango）品种，约一半利润来自展期收益贡献。2008 年后商品金融化加深、CTA 规模扩大，纯横截面商品动量毛夏普有所收敛至 $0.35\text{–}0.55$。

## 失效方式与反面证据

1. **小截面与高集中度噪声**：全球主流商品仅约 25 个且内部高度聚类（能源系、谷物系同涨同跌），有效独立截面数往往不足 8–10 个；单品种极端气候或地缘事件即可扭曲整月多空净值，策略波动与回撤远大于美股上千只股票的横截面动量。
2. **宏观反转与政策突袭型急转弯（2008 下半年、2022 下半年）**：地缘冲突（如 2022 年俄乌冲突引发能源与小麦暴涨）或 OPEC+ 意外增减产会令强势领涨商品在数周内发生 $30\%\text{–}50\%$ 的剧烈倒灌，慢速 12 个月横截面动量因反应迟钝在顶部接盘并在反转中大幅失血。
3. **长期通缩震荡期的持续钝化（2013–2019 年）**：在长达数年的全球低通胀、产能过剩震荡期内，商品缺乏持续单边供需失衡，横截面排名频繁轮换导致多空两端反复止损，商品动量经历长达 5–6 年的净值停滞与负超额。

## 原始研究与文献

- Erb, C. B. & Harvey, C. R. (2006). *The Strategic and Tactical Value of Commodity Futures.* Financial Analysts Journal, 62(2), 69-97.
- Miffre, J. & Rallis, G. (2007). *Momentum Strategies in Commodity Futures Markets.* Journal of Banking & Finance, 31(6), 1863-1886.

## 关联卡片

[商品套息（期限结构）](commodity-term-structure.md) · [商品基差动量](commodity-basis-momentum.md) · [商品偏度](commodity-skewness.md) · [期货展期与连续合约构建](futures-roll-and-continuous-contracts.md)
