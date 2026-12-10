---
id: strat-commodity-skewness
title: "商品偏度因子（负偏度溢价）"
domain: 02-strategies
subdomain: commodities
kind: strategy
markets: [commodities, futures]
tags: [commodities, commodity, skewness, lottery-demand, futures, cross-sectional]
evidence: peer-reviewed
sources:
  - "Fernandez-Perez, A., Frijns, B., Fuertes, A.-M. & Miffre, J. (2018). *The Skewness of Commodity Futures Returns.* Journal of Banking & Finance, 86, 143-158."
  - "Brunnermeier, M. K., Gollier, C. & Parker, J. A. (2007). *Optimal Beliefs, Asset Prices, and the Preference for Skewed Returns.* American Economic Review, 97(2)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "在商品期货横截面上按过去 12 个月日收益偏度排序，做多最负偏度商品、做空最正偏度（彩票型）商品；作为与动量和套息低相关的分散化卫星因子有效，但单因子估计噪声极高且易受供给暴涨逼空反噬。"
---

# 商品偏度因子（负偏度溢价）

> **核心判断**：商品偏度因子赚取的是投机者“偏爱彩票式暴涨、厌恶左尾崩跌”的行为溢价，与传统商品动量、期限结构套息的相关性接近于零；但三阶矩（偏度）在 252 个日度样本上的估计噪声极大，单次极端天气或战争脉冲就会彻底翻转排序，实盘中应作为多因子商品组合的**低权卫星因子（15%–25%）** 而非独立主力策略。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🔴 高级 | 每月调仓（使用 12 个月滚动日度收益估计偏度） | 流动性商品期货截面（能源、金属、农产品、软商品约 24–27 品种） |

## 核心机制与经济逻辑

资产定价理论（累积前景理论 Tversky & Kahneman, 1992；最优信念模型 Brunnermeier et al., 2007）指出，投资者系统性高估小概率极端正收益（彩票偏好，Lottery-Like Payoffs），导致具有强烈正偏度的资产被买贵、未来预期收益偏低；而具有负偏度（偶发急跌风险）的资产被折价抛售，反而提供更高的未来风险溢价。

- **选择性套保与投机失衡**：Fernandez-Perez et al. (2018) 发现，当某类商品（如天然气、可可、咖啡）近期频繁出现供给短缺引发的向上尖峰（正偏度）时，散户与多头投机盘涌入押注“下一次逼空暴涨”，同时商业生产商趁高价加大空头套保，推高合约估值并压低后续远期回报。
- **独立于动量与套息的风险源**：商品偏度多空组合与商品动量、期限结构（Carry）及股债市场因子的相关性极低（普遍在 $-0.15$ 至 $+0.15$ 之间），且在库存周期拐点上能为纯动量/套息组合提供显著分散化收益。

## 精确信号公式与数学定义

1. **标准样本偏度（Pearson Moment Skewness）**：对第 $i$ 个商品，基于展期调整后的过去 $D = 252$ 个交易日超额对数收益率 $\{r_{i,t-D+1}, \dots, r_{i,t}\}$，计算三阶中心矩标准化偏度：

$$\text{Skew}_{i,t} = \frac{\frac{1}{D}\sum_{d=0}^{D-1}\left(r_{i,t-d} - \bar{r}_{i,t}\right)^3}{\left(\frac{1}{D}\sum_{d=0}^{D-1}\left(r_{i,t-d} - \bar{r}_{i,t}\right)^2\right)^{3/2}}$$

2. **抗极值稳健分位数偏度（Bowley / Kelly Quantile Skewness）**：由于经典三阶矩受单个 $5\sigma$ 异常日（如涨跌停跳空）主导，机构实盘常同时计算基于 $90\% / 50\% / 10\%$ 分位数的稳健偏度，或将二者等权融合以大幅压低换手噪声：

$$\text{QSkew}_{i,t} = \frac{\left(Q_{0.90}(r_i) - Q_{0.50}(r_i)\right) - \left(Q_{0.50}(r_i) - Q_{0.10}(r_i)\right)}{Q_{0.90}(r_i) - Q_{0.10}(r_i)} \in [-1, +1]$$

3. **横截面多空信号与波动率倒数加权**：取信号 $S_{i,t} = -\text{Skew}_{i,t}$（或负的合成偏度），每月月底做多最负偏度的前五分位（Quintile 1，约 5 个品种）、做空最正偏度的后五分位（Quintile 5，约 5 个品种）：

$$w_{i,t} = \begin{cases} +\dfrac{c_t}{\hat{\sigma}_{i,t}}, & \text{Rank}(\text{Skew}_{i,t}) \le K \\[6pt] -\dfrac{c_t}{\hat{\sigma}_{i,t}}, & \text{Rank}(\text{Skew}_{i,t}) > N - K \\[6pt] 0, & \text{其他} \end{cases}$$

## 组合构建、权重与执行规则

| 配置项 | 论文原版口径 | 机构稳健改进版 |
|---|---|---|
| 估计窗口 | 12 个月（约 252 日）日度超额收益 | 12 个月标准偏度与分位数偏度 50/50 混合，并对单日收益做 $\pm 4\sigma$ 截尾 |
| 组合分组 | 做多最低 20% 偏度、做空最高 20% 偏度，等权 | 波动率倒数加权（防止天然气/咖啡等高波品种主导全盘）+ 单品种上限 $15\%$ |
| 调仓频率 | 每月月末全额调仓 | 每月调仓并引入排名缓冲带（原持仓跌出前 30% 才剔除），压降 $35\%$ 以上换手 |
| 组合定位 | 独立多空因子测试 | 与 [商品动量](commodity-momentum.md)、[商品套息](commodity-term-structure.md) 按 $20\% / 40\% / 40\%$ 风险预算合成 |

```python
# 稳健商品偏度信号（三阶矩截尾 + 分位数偏度复合，等波动率多空权重）
import numpy as np
import pandas as pd

def commodity_skew_weights(excess_rets: pd.DataFrame, window=252, k=5):
    tail = excess_rets.iloc[-window:]
    # 单日 ±4σ 截尾防止单一涨跌停污染全年排序
    clipped = tail.clip(lower=tail.mean() - 4 * tail.std(), upper=tail.mean() + 4 * tail.std(), axis=1)
    m_skew = clipped.skew()
    q90, q50, q10 = tail.quantile(0.90), tail.quantile(0.50), tail.quantile(0.10)
    q_skew = ((q90 - q50) - (q50 - q10)) / (q90 - q10).replace(0, np.nan)
    score = -(m_skew.rank(pct=True) + q_skew.rank(pct=True)) / 2.0  # 越负偏度得分越高
    vol = tail.iloc[-60:].std() * np.sqrt(252)
    ranked = score.dropna().sort_values()
    w = pd.Series(0.0, index=ranked.index)
    w.loc[ranked.index[-k:]] = +1.0 / vol.loc[ranked.index[-k:]]
    w.loc[ranked.index[:k]] = -1.0 / vol.loc[ranked.index[:k:]]
    return w / w.abs().sum()
```

## 市场摩擦与数据需求

- **高换手与展期拼接污染**：若连续合约未正确剥离换月跳空，每次换月日产生的虚假单日大涨/大跌会被三阶矩按三次方剧烈放大，直接制造完全错误的偏度信号。
- **低流动性软商品点差**：处于正偏度极值端（空头腿）的往往是橙汁、木材、可可、咖啡等容量较小品种，大资金进出滑点与逼空保证金成本远超原油与黄金。
- **数据需求**：无换月跳空的日度期货超额收益序列（按同合约日度价格比构建），覆盖至少 20–27 个跨板块期货品种；进阶研究可补充期权隐含偏度（25-Delta Risk Reversal）作为前瞻替代指标。

## 学术与实证表现边界

Fernandez-Perez et al. (2018) 基于 1987–2014 年 27 种商品期货的实证报告：做多最负偏度五分位、做空最正偏度五分位的多空组合录得年化均值收益约 $8.01\%$、年化波动率约 $13.2\%$、夏普比率约 $0.61$（显著高于单因子检验门槛），且在控制了商品市场、期限结构（Basis）、动量与套保压力后仍保留显著正 Alpha（年化约 $6\%\text{–}7\%$）。但在 2015 年后的样本外期中，该因子呈现明显的波动加剧与夏普收窄（实盘扣费后夏普约 $0.25\text{–}0.45$），作为独立策略难以维持高胜率，其真正价值在于降低商品多因子组合的整体方差。

## 失效方式与反面证据

1. **三阶矩估计方差巨大与单日异常翻转**：252 个日收益样本估算三阶矩的标准误差极大；只要某品种出现 1–2 天极端涨跌停，其偏度排名就会瞬间从前五跌至后五，而 12 个月后该异常日滚出窗口时排名又会无端跳回，造成大量毫无经济意义的无效换手。
2. **空头腿遭遇真实供给危机逼空（如 2022 欧洲天然气/镍、2024 可可暴涨）**：具备正偏度特征的商品往往正是容易因极端气候或库存见底引发暴力挤仓的品种；做空正偏度腿在 2022 年镍期货逼空与 2024 年可可翻三倍行情中承受致命右尾亏损，堪称“在逼空火药桶上做空”。
3. **小截面与因子拥挤衰减**：在仅 25 个品种的池子里取前 5 后 5，组合高度集中于 10 个标的；策略论文发表（2018 年）后被纳入多家投行系统化商品风险溢价指数（QIS），进一步压缩了原本就不算宽裕的净收益空间。

## 原始研究与文献

- Fernandez-Perez, A., Frijns, B., Fuertes, A.-M. & Miffre, J. (2018). *The Skewness of Commodity Futures Returns.* Journal of Banking & Finance, 86, 143-158.
- Boyer, B., Mitton, T. & Vorkink, K. (2010). *Expected Idiosyncratic Skewness.* Review of Financial Studies, 23(1), 169-202.

## 关联卡片

[商品套息（期限结构）](commodity-term-structure.md) · [商品动量](commodity-momentum.md) · [商品基差动量](commodity-basis-momentum.md) · [期货展期与连续合约构建](futures-roll-and-continuous-contracts.md)
