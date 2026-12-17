---
id: strat-commodity-term-structure
title: "商品套息（期限结构 / Carry）"
domain: 02-strategies
subdomain: commodities
kind: strategy
markets: [commodities, futures]
tags: [commodities, commodity, term, structure, carry, backwardation, contango]
evidence: peer-reviewed
sources:
  - "Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. & Vrugt, E. B. (2018). *Carry.* Journal of Financial Economics, 127(2), 197-225."
  - "Erb, C. B. & Harvey, C. R. (2006). *The Strategic and Tactical Value of Commodity Futures.* Financial Analysts Journal, 62(2), 69-97."
  - "Gorton, G., Hayashi, F. & Rouwenhorst, K. G. (2013). *The Fundamentals of Commodity Futures Returns.* Review of Finance, 17(1)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-17
summary: "根据商品期货期限曲线斜率做多现货升水（Backwardation）品种、做空期货升水（Contango）品种，收割库存短缺驱动的便利收益率与套保压力溢价；需严防季节性曲线失真与深度升水突然反转逼空。"
---

# 商品套息（期限结构 / Carry）

> **核心判断**：商品期限结构套息（Term Structure Carry）是商品期货领域经济学逻辑最硬、跨世纪实证最稳健的单一因子，本质是用期货曲线斜率直接观测实体库存的松紧程度；但实盘绝不能盲目拿天然气、农产品的近次月跨季价差直接排序，必须消除季节性扭曲并规避极端仓储/交割逼空风险。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 每月调仓（按合约到期日同步展期） | 跨板块商品期货（能源、金属、农产品、软商品、畜牧） |

## 核心机制与经济逻辑

商品期货的持有成本定价模型（Cost-of-Carry）将远期价格 $F_{t,T}$ 与现货价格 $S_t$ 联系起来：$F_{t,T} = S_t e^{(r + u - y)(T-t)}$，其中 $r$ 为无风险利率，$u$ 为仓储与保险成本，$y$ 为持有实物的**便利收益率（Convenience Yield）**。

- **库存理论（Theory of Storage，Kaldor & Working）**：当实体库存处于低位、面临断供风险时，现货的便利收益率 $y$ 飙升并超过 $r + u$，使近月合约价格高于远月合约，形成**现货升水（Backwardation）**；反之库存充裕时 $y \approx 0$，远月价格包含仓储与资金成本而高于近月，形成**期货升水（Contango）**。
- **正常现货升水与套保压力（Keynes Normal Backwardation）**：实体生产商为锁定未来产出价格而在期货市场持续净做空套保，投机者作为对手方承担价格波动风险，因此要求期货价格相对未来预期现货存在折价；随着到期日临近，期货价格向上收敛，产生正展期收益（Roll Yield）。
- **无模型统一套息定义**：Koijen et al. (2018) 指出，套息（Carry）是在现货价格不变假设下的预期收益，可跨股票、债券、外汇与商品统一比较，而在商品市场中其表现尤为突出。

## 精确信号公式与数学定义

1. **年化近次月展期套息（Annualized Roll Yield）**：设近月活跃合约价格与剩余到期年数分别为 $(F_1, T_1)$，次月（或远端基准）合约为 $(F_2, T_2)$，标准对数年化套息定义为：

$$\text{Carry}_{i,t} = \frac{\ln(F_{i,t}^{(1)}) - \ln(F_{i,t}^{(2)})}{T_{i,t}^{(2)} - T_{i,t}^{(1)}}$$

当 $\text{Carry}_{i,t} > 0$ 时处于现货升水（Backwardation），$\text{Carry}_{i,t} < 0$ 时处于期货升水（Contango）。

2. **去季节性跨年套息（Seasonal-Adjusted Carry）**：对于天然气（冬季取暖溢价）、玉米/大豆（新旧作交割月切换）等强季节性商品，近次月斜率反映的只是固定季节差而非真实库存松紧。机构常用**12 个月跨年同名合约斜率**（$T_2 - T_1 \approx 1\text{ 年}$）或整条曲线回归斜率替代近次月斜率：

$$\text{Carry}_{i,t}^{\text{1Y}} = \ln\!\left(\frac{F_{i,t}^{(m)}}{F_{i,t}^{(m+12)}}\right)$$

3. **横截面风险平价多空权重**：在每月调仓日按 $\text{Carry}_{i,t}$ 对全池商品排序，做多顶部三分位（升水最深）、做空底部三分位（贴水/Contango 最深），并按 $60$ 日波动率倒数加权以平衡高波能源与低波金属的风险贡献。

## 组合构建、权重与执行规则

| 关键设计项 | 机构标准参数 | 工程防坑说明 |
|---|---|---|
| 曲线采样点 | 非季节性品种取主力近月与次主力合约；季节性品种取 12 个月跨年合约 | 消除天然气冬夏月切换造成的虚假“极端 Contango/Backwardation”信号 |
| 交易合约落点 | 多头腿可交易近月或次月；空头腿避开临近第一通知日（FND）的近月合约 | 避免空头腿遭遇交割月低库存挤仓（Delivery Squeeze） |
| 调仓与展期 | 月频调整截面头寸，在 FND 前 $5\text{–}10$ 个交易日提前展期至次主力合约 | 彻底杜绝实物交割违约风险并避开指数基金集中展期日 |
| 与动量复合 | 与 [商品动量](commodity-momentum.md) 等风险预算合成（50/50） | 套息偏向价值/库存均值，动量偏向趋势，复合后历史夏普可从 $0.55$ 升至 $0.85+$ |

```python
# 去季节性商品期限结构套息计算与等波动率排序权重
def term_structure_carry_weights(front_px, far_px, dt_years, vol_ann, top_frac=1/3):
    # front_px / far_px 均为按品种对齐的 pd.Series（季节性品种传入跨年合约）
    carry = np.log(front_px / far_px) / dt_years
    ranked = carry.dropna().sort_values()
    k = max(3, int(len(ranked) * top_frac))
    w = pd.Series(0.0, index=ranked.index)
    w.loc[ranked.index[-k:]] = +1.0 / vol_ann.loc[ranked.index[-k:]]
    w.loc[ranked.index[:k]] = -1.0 / vol_ann.loc[ranked.index[:k:]]
    return w / w.abs().sum()
```

## 市场摩擦与数据需求

- **近月与远月流动性剪刀差**：虽然跨年斜率（$F_m / F_{m+12}$）是更干净的信号，但 12 个月远月合约盘口极薄、买卖价差比近月宽 $3\text{–}10\times$；因此必须**用跨年曲线算信号，用主力/次主力高流动性合约做执行**。
- **动态展期摩擦**：当多空仓位跨越合约交割月时，必须使用交易所内置跨期价差指令（Calendar Spread Order）一键换月，以降低单边腿成交的滑点暴露。
- **数据需求**：每日全期限结构曲线数据（至少前 6–12 个连续交割月份的结算价、成交量、持仓量）及精确品种交割日历（First Notice Day 与 Last Trading Day）。

## 学术与实证表现边界

Erb & Harvey (2006) 测得 1982–2004 年商品期限结构多空组合年化收益超 $10\%$；Gorton, Hayashi & Rouwenhorst (2013) 在 1971–2010 年长样本中确认高基差（强现货升水）组合显著跑赢低基差组合，且直接受实物库存水平预测；Koijen et al. (2018) 报告 1980–2012 年商品套息多空策略年化超额收益约 $11.5\%$、夏普比率约 $0.63$。近十年随着商品风险溢价 ETF 与投行 QIS 产品普及，纯近次月期限结构因子的夏普有所回落（约 $0.40\text{–}0.55$），但叠加动量与跨曲线优化（Dynamic Roll）后仍保持稳健正收益。

## 失效方式与反面证据

1. **极端仓储危机与负油价冲击（2020 年 4 月 WTI）**：2020 年新冠封锁导致库欣储油罐见顶，WTI 原油呈现史无前例的深度 Contango 并最终在交割前夜跌至 `-$37.63/桶`；机械多空组合若在次月反向押注或未设置波动率封顶，面临保证金穿仓与结算机制失效风险。
2. **季节性曲率误判与天然气寡妇制造机（Amaranth 2006）**：天然气冬夏月价差常达 $30\%\text{–}80\%$，若未做去季节性处理，系统会在秋季持续做空冬季合约、在冬季做多夏季合约，一旦遭遇暖冬或极寒天气（如 2006 年 Amaranth 基金巨亏 \$65 亿），曲线结构瞬间倒塌造成毁灭性亏损。
3. **深度 Contango 空头腿遭遇宏观逆转逼空**：经济衰退底部（如 2009 Q2、2020 Q3）往往伴随商品库存高企与深度 Contango，系统满仓做空工业金属与能源；一旦央行大放水刺激需求预期，现货价格暴涨速度远超正展期收益，导致空头腿剧烈回撤。

## 原始研究与文献

- Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. & Vrugt, E. B. (2018). *Carry.* Journal of Financial Economics, 127(2), 197-225.
- Erb, C. B. & Harvey, C. R. (2006). *The Strategic and Tactical Value of Commodity Futures.* Financial Analysts Journal, 62(2), 69-97.
- Gorton, G., Hayashi, F. & Rouwenhorst, K. G. (2013). *The Fundamentals of Commodity Futures Returns.* Review of Finance, 17(1), 35-105.

## 关联卡片

[商品基本面量化：仓储理论、显性仓单与 EIA/WASDE PIT 预期差](quantamental-inventories-eia-wasde-lme-and-pit-surprises.md) · [硬商品物理季节性、Full Carry 跨期/蝶式价差与美股商品传导边界](commodity-seasonality-calendar-butterfly-and-equity-transmission.md) · [跨资产套息与全球套息因子](../multi-asset/cross-asset-carry-and-global-carry-factor.md) · [商品动量](commodity-momentum.md) · [商品基差动量](commodity-basis-momentum.md) · [期货展期与连续合约构建](futures-roll-and-continuous-contracts.md) · [Amaranth 2006 天然气价差崩盘复盘](../../07-postmortems-cases/case-amaranth-2006.md)
