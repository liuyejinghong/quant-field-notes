---
id: ind-bollinger-and-keltner-squeeze
title: "布林带带宽、肯特纳通道与波动率挤压 Squeeze"
domain: 09-indicators-factors
subdomain: volatility
kind: indicator
markets: [equities, futures, crypto-perp, fx]
tags: [bollinger-bands, keltner-channel, squeeze, volatility-breakout, bandwidth, percent-b]
evidence: practitioner
sources:
  - "Bollinger, J. (2001), Bollinger on Bollinger Bands"
  - "Carter, J. (2005), Mastering the Trade (TTM Squeeze)"
  - "je-suis-tm/quant-trading (Apache-2.0) — Bollinger Bands & volatility breakout patterns"
updated: 2026-12-10
summary: "利用标准差布林带与 ATR 肯特纳通道对极端振幅的不同敏感度，识别波动率极度压缩（Squeeze）后的能量释放窗口，但无法单独预测突破方向。"
---

# 布林带带宽、肯特纳通道与波动率挤压 Squeeze

> **核心判断**：波动率具有强烈的均值回归与聚类特征——极度平静之后必有剧烈扩张；TTM Squeeze 的核心价值是过滤掉“无波动磨损期”，只在布林带缩进肯特纳通道内部时准备迎接大行情。

---

## 1. 数学定义与挤压判定

标准参数（20 周期）下两条通道对比：

| 通道 | 中轨 | 带宽度量 | 常用倍数 |
|---|---|---|---|
| **布林带（Bollinger Bands）** | $\text{SMA}(C, 20)$ | 收盘价标准差 $\sigma_{20}(C)$ | $\pm 2.0\sigma$ |
| **肯特纳通道（Keltner Channel）** | $\text{EMA}(C, 20)$ | 平均真实波幅 $\text{ATR}(20)$ | $\pm 1.5 \times \text{ATR}$ |

派生量化指标：
- **Bandwidth（带宽）**：$(BB_{\text{upper}} - BB_{\text{lower}}) / BB_{\text{mid}} = 4\sigma_{20} / \text{SMA}_{20}$，用于跨资产/跨时期衡量相对波动率分位。
- **%B（相对位置）**：$(C - BB_{\text{lower}}) / (BB_{\text{upper}} - BB_{\text{lower}})$，等于 `1.0` 时触及上轨，大于 `1.0` 为穿出上轨。
- **TTM Squeeze 条件**：当 $BB_{\text{upper}} < KC_{\text{upper}}$ **且** $BB_{\text{lower}} > KC_{\text{lower}}$ 时，触发**挤压状态（Squeeze On）**——由于标准差对连续小阳/小阴收盘收敛更快，而 ATR 仍保留部分影线记忆，布林带会缩进肯特纳通道内。

```python
# TTM Squeeze 状态与挤压释放（Squeeze Fire）判定
squeeze_on = (bb_upper < kc_upper) & (bb_lower > kc_lower)
squeeze_fire = (~squeeze_on) & squeeze_on.shift(1, fill_value=False)
# 配合线性回归动量方向确定突破多空
mom_dir = np.sign(linreg_slope(close - 0.5 * (donchian_mid + ema_20), 20))
```

---

## 2. 实战用法与参数边界

- **挤压释放（Squeeze Fire）**：当通道从 `Squeeze On` 切换回 `Squeeze Off`（布林带重新撑出肯特纳通道）时，配合动量柱（如 Linear Regression 值或 MACD 柱方向）顺势入场，而非在挤压尚未解除前提前猜方向。
- **“Walk the Band” 忌逆势**：布林带 `%B > 1` 在震荡市是超买回归信号，但在强趋势启动初期价格会连续沿着上轨行走（Walking the Band）；机械在触及上轨时做空是布林带策略最常见的爆仓来源。
- **带宽历史分位门控**：绝对 Bandwidth 因品种波动率而异（BTC 与外汇不可比），实盘应计算 `Bandwidth` 在过去 120–250 期内的滚动分位（如 `< 15%`）来统一定义低波压缩状态。

---

## 3. 失效方式与反面证据

- **假释放（Head Fake）**：挤压结束后的第一波突破往往先向反方向扫掉盘整区另一侧的止损单，随后迅速反转走出真趋势；单靠 Squeeze Off 首根 K 线无确认追单胜率偏低。
- **长周期低波阴跌/阴涨**：在机构慢牛或流动性枯竭品种中，Bandwidth 可以连续数月停留在历史 10% 分位以下，频繁触发“即将爆发”预警但迟迟不兑现方向，消耗时间成本与资金费率。
- **参数过拟合**：将倍数从 `2.0σ / 1.5 ATR` 微调至特定数字（如 `1.83σ / 1.42 ATR`）在单品种回测中极易过拟合特定盘整次数。
- **单根巨幅跳空污染通道宽度**：财报或政策突发跳空后，标准差与 ATR 瞬间暴涨导致通道大幅扩张，挤压状态在未来 20 根 K 线内无法再次触发，容易错过紧随其后的二次整理突破。

### 参数选型速查
- **标准 TTM Squeeze**：`BB(20, 2.0σ)` 嵌套 `KC(20, 1.5×ATR)`，挤压持续 `>= 6` 根 K 线后再释放的突破胜率更高；
- **高波加密合约适配**：可将肯特纳倍数微调至 `1.6–1.8×ATR`，减少插针对挤压状态的频繁打断。

---

## 关联卡片

- [ATR 与五种 OHLC 波动率估计量](atr-and-volatility-estimators.md)
- [一目均衡表与唐奇安通道突破机制](ichimoku-and-donchian-channels.md)
- [趋势强度度量 ADX/DMI 与效率比](adx-dmi-and-trend-efficiency.md)
- [加密货币趋势跟踪](../02-strategies/crypto/crypto-trend-following.md)
