---
id: strat-ewmac-trend-forecast
title: "Rob Carver EWMAC 多速度均线差趋势预测"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset, futures]
tags: [trend-following, ewmac, forecast, volatility-targeting, cta, continuous-signal]
evidence: practitioner
sources:
  - "Carver, R. (2015). *Systematic Trading: A unique new method for designing trading and investing systems.* Harriman House."
  - "pst-group/pysystemtrade: systems/provided/rules/ewmac.py (GPL-3.0)"
  - "DimaQuant (2026-12-08), Trading Carver's EWMAC in Crypto, DimaQuant Substack, https://dimaquant.substack.com/p/trading-rob-carvers-ewmac-in-crypto（Practitioner 自述，未公开代码/逐笔数据，非同行评审实证）"
  - "DimaQuant (2026-08-11), Trading Breakouts in Crypto, DimaQuant Substack, https://dimaquant.substack.com/p/do-breakouts-work-in-crypto-research（Practitioner 自述，未公开代码/逐笔数据，非同行评审实证）"
updated: 2026-12-20
summary: "用多组快慢指数均线差除以价格波动率生成连续预测值，经标准乘数缩放到绝对值均值 10、封顶 ±20 后加权合成仓位。"
---

# Rob Carver EWMAC 多速度均线差趋势预测

> **核心判断**：EWMAC 抛弃二元买卖开关，把快慢均线差转换为“预期夏普尺度”的连续预测值（Forecast），并通过封顶 $\pm 20$ 与缓冲带（Buffer）解决趋势策略换手率过高与仓位跳变问题。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 进阶 | 数日至数月（多速度叠加） | 跨资产期货、流动性 ETF、宏观外汇 |

## 核心机制与经济逻辑

传统双均线策略只有 $+1$ / $-1$ 两个状态，导致微小的均线交叉就会触发 $200\%$ 名义换手，且无法区分“强趋势”与“微弱趋势”。Rob Carver 在 *Systematic Trading* 及开源框架 `pysystemtrade` 中将趋势信号改造为标准化的连续预测体系：

- **连续信号与波动率无量纲化**：将快慢指数移动平均（EWMA）之差除以标的价格日度波动率 $\sigma_t$，使得不同品种、不同价格量级的信号具备可比性。
- **Forecast 标准化（均值 10，封顶 20）**：任意交易规则的原始输出乘以经验缩放系数（Forecast Scalar），使其历史绝对值均值恰好为 $10$（代表正常满仓基准），并硬截断在 $[-20, +20]$ 区间，防止极端行情下过度杠杆化。
- **多速度组合分散（FDM）**：同时叠加短、中、长多组速度的 EWMAC，兼顾快速捕捉转折与长周期低换手稳态收益，再乘以预测分散乘数（Forecast Diversification Multiplier）补偿信号不完全相关带来的波动率衰减。

## 精确规则与数据需求

### 1. 原始均线差与波动率归一化

对于速度对 $(L_{\text{fast}}, L_{\text{slow}})$（经典配置 $L_{\text{slow}} = 4 \times L_{\text{fast}}$，如 `2/8`, `4/16`, `8/32`, `16/64`, `32/128`, `64/256`）：

$$RawForecast_t = \frac{\text{EWMA}(P, L_{\text{fast}}) - \text{EWMA}(P, L_{\text{slow}})}{\sigma_{P,t}}$$

其中 $\sigma_{P,t}$ 通常为日度价格变动 $\Delta P_t$ 的 32 日指数加权标准差（也可结合长期地板波动率平滑）。

### 2. 预测值缩放与截断

$$Forecast_t = \text{clip}\left(RawForecast_t \times \text{Scalar}_{(L_{\text{fast}}, L_{\text{slow}})},\; -20,\; +20\right)$$

在 `pysystemtrade` 中，常见经验 `Forecast Scalar` 约为：`EWMAC(16,64)` $\approx 4.10$，`EWMAC(32,128)` $\approx 2.79$，`EWMAC(64,256)` $\approx 1.91$（原则上跨资产共享同一套固定参数，避免单品种过拟合）。

### 3. 组合预测与惯性缓冲带（Buffering）

多速度加权并乘以分散乘数 $FDM \in [1.0, 2.5]$ 后得到组合预测 $F_{\text{comb}} \in [-20, +20]$，目标持仓手数为：

$$N_{\text{target}} = \frac{\text{Equity} \times \tau_{\text{vol}} \times w_{\text{inst}} \times \text{IDM}}{\text{ContractPrice} \times \text{Multiplier} \times \sigma_{\%,t}} \times \frac{F_{\text{comb}}}{10}$$

当实际持仓与 $N_{\text{target}}$ 偏差小于缓冲带阈值（例如目标仓位的 $\pm 10\%$）时不调仓，显著削减日常噪声交易成本。

### 4. 数据需求

- 复权连续期货日收盘价（推荐前复权（回溯调整历史）/Panama 价差法保留价格变动 $\Delta P_t$ 准确性）、各品种长期波动率与成本估计（SR Cost）。

## 加密迁移边界（DimaQuant 2026，Practitioner 自述）

> 口径：以下均为 DimaQuant（2026）作者自述回测（未公开代码/逐笔数据，非同行评审实证），不是 Carver 官方规则，也不能当作实盘收益预期。

- **BTC 现货可行，但收益被资金费削薄**：Binance BTC 现货 2018–2026 小时线 + Bitstamp 2013–2017 日线；连续 EWMAC Medium 3（4/16、8/32、16/64）SR 1.32、年化 +43.5%、平均敞口 32.6%、日/周偏度 +1.14/+2.80，等风险 MDD -20.4%（买入持有 -40.6%）；Bitstamp 2013–2017 子样本 SR 2.59（对比 1.81）。若改用永续多头，资金费拖累约 4.7%/年，使 SR 0.85（现货口径）降至 0.71（永续扣费）。
- **期货速度网格不可直搬加密永续**：短周期如 1/4 与 2/8 被换手与成本吞噬（Top50 的 1/4 换手 57.4x、多空 119.3x，净 SR -0.21/-0.49）；32/128 与 64/256 在扣费前已亏（仅多 -0.01/-0.25，多空 -0.25/-0.35）；Top50 时序 EWMAC Canonical6 仅多 0.24（2026 0.02）、Medium3 仅多 0.40（2026 -0.12）、多空 -0.11/+0.03，44 个变体 DSR 0.42。
- **与突破高度共线**：EWMAC 与突破日相关 BTC 现货 0.969（2026 0.928）、Top50 仅多 0.978、多空 0.958、横截面 0.922；50/50 混合仅多 +0.15 bps/日（95% 区间 -0.19～+0.48），不应把 EWMAC 与突破双计为独立分散化来源。

## 失效方式与反面证据

- **快速度规则被交易成本吞噬**：`EWMAC(2,8)` 与 `EWMAC(4,16)` 在高频震荡市中换手率极高，在商品与小众期货上扣除滑点后常呈负期望收益，实盘中往往需剔除过快速度或引入高惯性缓冲。
- **均线滞后与 V 型反转回撤**：无论多速度如何搭配，本质仍属于滞后线性滤波器；在市场遭遇政策黑天鹅或流动性危机发生 V 型反转时，慢速 EWMAC 仍维持高多头仓位直至均线死叉。
- **趋势拥挤与信号同质化**：机构 CTA 普遍使用类似周期的均线/动量滤波器，在趋势反转瞬间易引发“踩踏式平仓”，导致滑点远高于历史均线回测假设。

## 关联卡片

[趋势跟踪的凸性引擎与信号饱和](trend-following-convexity-variance-and-signal-saturation.md) · [Carver 非趋势正交策略谱系与成本淘汰线](carver-afts-orthogonal-rules-and-cost-gating.md) · [CTA 流派分岔](cta-schools-pure-trend-vs-diversified-and-alternative-markets.md) · [时间序列动量（趋势跟踪）](time-series-momentum.md) · [海龟交易法则：唐奇安通道突破与 ATR 风险单位](turtle-donchian-breakout.md) · [波动率管理组合](volatility-targeting.md) · [风险平价](risk-parity.md) · [期货换月与连续合约复权](../commodities/futures-roll-and-continuous-contracts.md) · [加密货币趋势跟踪](../crypto/crypto-trend-following.md) · [加密回测捷径消融与 5 项破坏性自检](../../03-backtesting-validation/crypto-backtest-shortcut-ablations-and-smell-tests.md)

> [!CAUTION]
> 仅供学习与研究参考，不构成投资建议。多速度参数与分散乘数应使用跨市场先验固定值，切勿针对单品种优化。
