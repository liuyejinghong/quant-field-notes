---
id: strat-r-breaker
title: "R-Breaker 日内突破与反转策略"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [futures, crypto-perp, equities]
tags: [r-breaker, intraday, breakout, reversal, pivot, multi-asset]
evidence: practitioner
sources:
  - "Richard Saidenberg (1994), R-Breaker intraday trading system"
  - "Practitioner field notes on 24/7 crypto adaptation"
updated: 2026-12-10
summary: "基于前一周期高低收计算 6 条关键价格线，将趋势突破（空仓入场）与两步确认反转（持仓遇极端区回落）结合的经典日内策略，但高换手极度依赖低手续费执行。"
---

# R-Breaker 日内突破与反转策略

> **核心判断**：R-Breaker 是期货与加密市场最经典的混合型日内系统之一；其精髓在于“先触观察线、再穿反转线”的两步防假反转确认，但实盘生死高度取决于手续费与滑点控制。

---

## 1. 六条关键价格线公式

基于上一周期的最高价 $H$、最低价 $L$、收盘价 $C$：

```text
Pivot          = (H + L + C) / 3
突破买入 (BBuy) = H + 2 × (Pivot - L)
观察卖出 (SSet) = Pivot + (H - L)
反转卖出 (SEnt) = 2 × Pivot - L
反转买入 (BEnt) = 2 × Pivot - H
观察买入 (BSet) = Pivot - (H - L)
突破卖出 (BSell)= L - 2 × (H - Pivot)
```

六条线严格从高到低排列：`BBuy > SSet > SEnt > BEnt > BSet > BSell`，将日内价格划为 7 个功能区间。

---

## 2. 精确交易规则

1. **趋势突破（空仓时）**：
   - 价格上破 `BBuy` → 开多；
   - 价格下破 `BSell` → 开空。
2. **两步确认反转（持仓时）**：
   - 持多期间，若当日最高价先触及 `SSet`（确认进入超买极端区），随后回落跌破 `SEnt` → 平多（可选反手做空）；
   - 持空期间，若当日最低价先触及 `BSet`（确认进入超卖极端区），随后反弹突破 `BEnt` → 平空（可选反手做多）。

---

## 3. 24/7 加密市场适配

传统期货有明确“昨日收盘”，而加密货币 24/7 连续交易，有两种常见分割口径：
- **UTC 00:00 日线分割**：规则清晰、线位全天稳定，但分割点带有一定任意性；
- **滚动窗口（如过去 96 根 15m K 线）**：更贴近当前波动状态，但 6 条价格线随每根 K 线动态漂移，需平衡适应性与信号抖动。

---

## 4. 失效方式与反面证据

- **高换手摩擦吞噬**：日内频繁突破与反转在普通 Taker 费率下，手续费可吃掉超过 60%–70% 的毛利润；必须配合低费率交易对与受控限价执行，详见 [交易所费率优化与交易对选择](../../04-execution-microstructure/cex-fees-and-symbol-selection.md)。
- **宽幅无趋势震荡市**：连续假突破打穿 `BBuy`/`BSell` 后迅速折返，造成反复止损磨损。

---

## 关联卡片

- [交易所费率优化与交易对选择](../../04-execution-microstructure/cex-fees-and-symbol-selection.md)
- [Maker-First 被动限价执行与逆向选择](../../04-execution-microstructure/maker-first-and-adverse-selection.md)
- [加密货币趋势跟踪](../crypto/crypto-trend-following.md)
