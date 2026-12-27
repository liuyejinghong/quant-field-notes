---
id: strat-commodity-basis-momentum
title: "商品基差动量与期限曲线内展期套利 Intra-Curve"
domain: 02-strategies
subdomain: commodities
kind: strategy
markets: [commodities, futures]
tags: [commodities, basis-momentum, term-structure, carry, intra-curve, roll-yield]
evidence: peer-reviewed
sources:
  - "Boons, M. & Prado, M. P. (2019). *Basis-Momentum.* The Journal of Finance, 74(1), 239–279."
  - "Szymanowska, M., De Roon, F., Nijman, T. & Van Den Goorbergh, R. (2014). *An Anatomy of Commodity Futures Risk Premia.* The Journal of Finance."
updated: 2026-12-10
summary: "用近月合约与次近月/远月合约过去 12 个月累积动量之差（基差动量）度量期限结构斜率变化，捕捉跨期展期收益与曲线失衡。"
---

# 商品基差动量与期限曲线内展期套利 Intra-Curve

> **核心判断**：传统商品 Carry 只看当下“静态近远月贴水”，容易在曲线即将反转时接盘；基差动量（Basis-Momentum）捕捉近月相对远月动量的变化率，既能做多品种截面轮动，也能直接做同一品种曲线内部的跨期套利。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 进阶 | 每月调仓 | 能源、基本金属、贵金属、农产品与软商品期货 |

## 核心机制与经济逻辑

Boons 与 Prado（2019）在 *Journal of Finance* 提出“基差动量”（Basis-Momentum），揭示了商品期货截面与跨期收益中独立于传统动量（Momentum）和静态期限结构（Carry）的强力溢价来源：

- **近远月动量差即期限斜率变化**：若某商品近月合约过去一年涨幅显著超越远月合约，意味着现货/近端供需正持续收紧（现货溢价 Backwardation 加深），库存缓冲正在快速消耗。
- **曲线失衡与套保者清算压力**：当基本面供需失衡加剧或指数基金展期（Index Roll）集中发生时，近月与远月合约因流动性及参与者结构不同而出现定价错位；做多高基差动量品种（或做多近月、做空远月曲线组合）可同时赚取投机者风险溢价与流动性补偿。

## 精确规则与数据需求

### 1. 基差动量信号计算

对于每个商品 $i$，定义近月合约（Front）与次近月/远月合约（Second/Back）过去 $J=12$ 个月的累积超额收益率差：

$$BM_{i,t} = \prod_{s=t-11}^{t} (1 + R_{i,s}^{\text{front}}) - \prod_{s=t-11}^{t} (1 + R_{i,s}^{\text{back}})$$

其中 $R_{i,s}^{\text{front}}$ 与 $R_{i,s}^{\text{back}}$ 分别为剔除换月跳空后的月度期货合约真实收益率。

### 2. 两种标准交易建构模式

| 模式 | 交易标的 | 多空组合规则 | 风险特征 |
|---|---|---|---|
| **截面单腿组合（Cross-Sectional）** | 20+ 种大宗商品近月合约 | 每月底按 $BM_{i,t}$ 排序，做多前 $20\%\text{–}30\%$、做空后 $20\%\text{–}30\%$（等权或波动率倒数加权） | 承担商品单边价格波动，需净敞口中性化 |
| **曲线内跨期套利（Intra-Curve Spreading）** | 同一商品的近月 vs 远月合约 | 做多近月、做空远月（当 $BM_{i,t}$ 预示曲线将继续陡峭化或高展期收益持续时），按波动率或 Beta 对冲 | 剥离绝大部分整体通胀/宏观贝塔，聚焦曲线形变 |

### 3. 实盘组合与风险控制

- **与传统动量及静态 Carry 的正交性**：Boons & Prado (2019) 实证表明，基差动量在控制了传统 12 个月时间序列动量与静态基差因子后仍保持显著的 Alpha（年化夏普较单一因子组合有明显提升）。
- **曲线波动率平价**：在 Intra-Curve 跨期套利中，近月合约波动率通常显著高于远月合约；不可简单 `1:1` 等手数对冲，应基于近远月价差 $\Delta P = P_{\text{front}} - P_{\text{back}}$ 的历史波动率或 Beta 调整两腿手数比例。
- **提前展期窗口**：绝对不在近月合约进入第一通知日（First Notice Day, FND）或交割月前 5 个交易日内持仓，避开实物交割强制平仓与极端流动性干涸。

### 4. 数据需求

- 至少涵盖 15–25 个大宗商品品种的完整期限曲线月度/日度合约数据（至少包含第 1 近月、第 2 近月与第 3 远月合约的真实交易价格及持仓量/成交量）。

## 失效方式与反面证据

- **曲线“逼仓”极端尾部风险（Curve Squeeze）**：在跨期套利（做空近月、做多远月）方向上，一旦遇上可交割库存见底（如 2022 年 LME 镍或部分交割月原油负油价事件），近月相对远月可脱离仓储成本无限飙升，跨期对冲完全失效。
- **远月合约流动性枯竭与冲击成本**：部分农产品与小金属的第 2、第 3 合约盘口极浅、买卖价差大，理论上的“高夏普跨期收益”在计入真实冲击成本后大幅缩水。
- **指数展期拥挤效应消退**：部分基差动量收益来源于历史上被动商品指数（如 S&P GSCI）固定在每月第 5–9 个工作日机械展期造成的近远月错价；随着前置交易（Front-running）算法普及，该部分微结构红利已明显衰减。

## 关联卡片

[商品期限结构套利](commodity-term-structure.md) · [黄金跨市期现基差：COMEX–LBMA EFP 与 SGE 溢价](gold-efp-sge-basis-and-arbitrage-boundaries.md) · [商品动量](commodity-momentum.md) · [商品偏度因子](commodity-skewness.md) · [裂解与压榨价差统计套利](commodity-crack-and-crush-spreads.md) · [期货换月与连续合约复权](futures-roll-and-continuous-contracts.md)

> [!CAUTION]
> 仅供学习与研究参考，不构成投资建议。跨期套利在临近交割月时存在物理交割与逼仓风险，实盘需提前数周完成展期。
