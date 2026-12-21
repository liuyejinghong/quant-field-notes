---
id: strat-connors-rsi2-mean-reversion
title: "2 周期 RSI 与趋势过滤超短线均值回归"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [mean-reversion, rsi2, short-term-reversal, trend-filter, equities]
evidence: empirical
sources:
  - "Connors, L. & Alvarez, C. (2009). *Short Term Trading Strategies That Work.* TradingMarkets Publishing."
  - "Connors, L. & Alvarez, C. (2012). *How Markets Really Work: A Quantitative Guide to Stock Market Behavior.* Bloomberg Press."
  - "Peter - Cracking Markets (@SystematicPeter) (2026-12-15), X post 2132859734948737085 (practitioner self-report; QQQ z-score 变体)"
  - "Peter - Cracking Markets (@SystematicPeter) (2026-11-19), X post 2123438701711962557 (practitioner self-report; IV 择时变体)"
updated: 2026-12-21
summary: "在 200 日均线确认长期多头趋势的前提下，利用极短周期 RSI(2) 极度超卖（<10）捕捉短期流动性踩踏后的快速反弹。"
---

# 2 周期 RSI 与趋势过滤超短线均值回归

> **核心判断**：短期均值回归在熊市中是接飞刀；Connors RSI(2) 之所以有效，在于用 200 日均线锁死宏观顺风，只在牛市中的短期恐慌抛压下做流动性提供者。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 2–5 个交易日 | 美股大盘指数 ETF（SPY/QQQ/IWM）、流动性大盘股 |

## 核心机制与经济逻辑

传统 14 周期 RSI 对短线波动反应过于迟钝，往往在反弹结束后才发出信号。Larry Connors 将周期压缩至 $2$，专职捕捉“短线过度抛售”后的微结构反弹：

- **短期流动性冲击与机构被动减仓**：连续 2–4 日急跌触发零售止损盘与风险平价/波动率目标基金的机械减仓，导致价格短期偏离基本面价值；一旦抛压耗尽，做市商回补推动价格在 2–5 日内迅速向 5 日均线回归。
- **200 日均线的结构保护**：只有当资产处于长期上升趋势（$C_t > \text{SMA}_{200}$）时，急跌才大概率是“短期流动性错杀”而非“基本面恶化”，从而避开漫长熊市的连续阴跌。

## 精确规则与数据需求

### 1. 基础入场条件（纯多头版）

1. **长期趋势过滤**：收盘价 $C_t > \text{SMA}_{200}(C_t)$。
2. **极度超卖信号**：2 周期相对强弱指标 $\text{RSI}(2)_t < 10$（激进版 $< 5$；部分版本要求连续两日下跌或叠加 $C_t < \text{SMA}_5$）。
3. **执行时点**：在当日收盘集合竞价（MOC）或次日开盘价买入（回测需明确区分，避免偷价）。

### 2. 分批加仓与出场规则

- **可选金字塔补仓（Scaling In）**：若入场后次日收盘 $\text{RSI}(2)$ 进一步跌破 $5$ 或收盘价低于初次买入价，可追加第二笔头寸（常见权重 1:2 或 1:1）。
- **均值回归出场**：一旦收盘价站上 5 日简单移动平均线（$C_t > \text{SMA}_5$），即于当日收盘/次日开盘平仓。
- **硬时间止损/灾害止损**：虽然原版不设常规硬止损（因止损反而降低均值回归夏普），但实盘组合必须配置组合级回撤止损或最大持有天数（如 10 个交易日）防止黑天鹅深套。

### 3. 常见参数变体与实盘细节

- **累计 RSI（Cumulative RSI）**：将连续 2 天或 3 天的 $\text{RSI}(2)$ 求和（如 2 日累加 $< 10$ 或 3 日累加 $< 30$），可过滤单日偶发毛刺并提升单笔期望收益。
- **波动率过滤（ATR% Filter）**：避免在波动率极度枯竭（赚不够滑点）或系统性崩盘（VIX 飙升至 $> 40$ 初期）时机械介入。
- **双边成交价对齐**：回测若在收盘价 $C_t$ 触发并成交，实盘必须在收盘前 `15:58–15:59` 实时计算近似 $\text{RSI}(2)$ 并以限价/MOC 单执行。

### 4. 数据需求

- 后复权日线 OHLC（处理分红与拆股），若交易个股需使用无幸存者偏差的历史成分股池（如历史 S&P 500 成分股）。
- 若回测美股 ETF 组合，建议同时验证过去 20 年不同利率环境（低利率牛市 vs 高利率震荡市）下的分样本夏普稳定性。
- 实盘中若使用多个相关性高的股指 ETF（如 SPY、QQQ、DIA），需合并统计总风险敞口，避免同日触发共振信号导致隐性满仓。

## 相邻均值回归变体（practitioner 自述，非 RSI(2) 规则）

- **QQQ z-score 分批**：仅做多，z-score 低于 $-1$ 入场，最多分 3 批、每批价格低于上一批加仓，收盘价站上 5 日均线离场；作者称 2003 年以来回测平均资金敞口仅 21%。未披露 z-score 回看窗口、收益、夏普与回撤，不应与本卡 Connors RSI(2) 规则等同。
- **IV 择时与隔夜敞口**：作者称主多头均值回归策略用隐含波动率择时入场，2020 年以来大致跟上标普 500，平均隔夜敞口仅 5.11%，从不使用杠杆；目前正用 Databento 期权价格计算 IV 测试日内版本，早期结果被描述为有希望。未给出精确规则、夏普或回撤，属作者自报，不能据此认定 IV 本身是因果 Alpha。

## 失效方式与反面证据

- **跌破 200 日均线瞬间的“结构性接飞刀”**：当市场从牛转熊初期（如 2008 年初、2022 年初），价格首次回踩 $\text{SMA}_{200}$ 上方触发 $\text{RSI}(2) < 10$ 买入，随后跌破均线引发加速暴跌，不设止损的单笔亏损可能吞噬全年收益。
- **多空不对称陷阱**：在美股指数上反过来做空（$C_t < \text{SMA}_{200}$ 且 $\text{RSI}(2) > 90$）的长期收益显著弱于多头端，因股市长期风险溢价向上且熊市反弹（Bear Market Rally）极其猛烈。
- **信号高度同质化与隔夜风险**：该策略自 2009 年出版后被大量零售与半自动脚本采用，在 SPY 等大盘 ETF 上部分超额收益已被压缩，且持仓全程暴露于隔夜跳空风险。

## 原始研究与文献（参考）

Connors, L. & Alvarez, C. (2009). *Short Term Trading Strategies That Work.* TradingMarkets Publishing.

## 关联卡片

[短期反转](short-term-reversal.md) · [IBS 日内相对收盘位置均值回归](internal-bar-strength.md) · [趋势过滤资产配置（10 个月均线）](../multi-asset/trend-filter-asset-allocation.md) · [隔夜收益 vs 日内收益](overnight-vs-intraday.md)

> [!CAUTION]
> 仅供学习与研究参考，不构成投资建议。不设止损的均值回归在极端危机中存在巨大左尾风险，实盘务必控制单笔风险预算。
