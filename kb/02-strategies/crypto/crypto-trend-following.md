---
id: strat-crypto-trend-following
title: "加密货币趋势跟踪"
domain: 02-strategies
subdomain: crypto
kind: strategy
markets: [crypto-spot, crypto-perp]
tags: [crypto, trend-following, tsmom, volatility-targeting, perpetuals]
evidence: peer-reviewed
sources:
  - "Liu, Y. & Tsyvinski, A. (2021). *Risks and Returns of Cryptocurrency.* Review of Financial Studies, 34(6), 2689-2727."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-20
summary: "利用加密货币 7×24 交易下的强正自相关与投资者注意力扩散效应，通过多周期均线/突破信号叠加 365 天波动率目标化仓位，捕获右尾主升浪并截断 70% 以上熊市深撤。"
---

# 加密货币趋势跟踪

> **核心判断**：加密货币的趋势跟踪不是为了战胜买入持有（Buy-and-Hold）的牛市最高收益，而是用有限的震荡期磨损作为保费，换取避开 $70\%\text{–}85\%$ 熊市腰斩的凸性保护；单参数均线极易在换手与假突破中失效，必须采用多周期连续信号叠加波动率缩放。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 数日至数周（趋势延续期可达数月） | BTC、ETH 及高流动性主流币现货 / 永续合约 |

## 核心机制与经济逻辑

与传统股票短期均值回归、长期慢牛的特征不同，加密货币在周度至月度尺度上表现出极强的时间序列动量（Time-Series Momentum）。Liu & Tsyvinski (2021) 系统检验了加密资产收益的预测因子，发现传统宏观变量与股票因子几乎无法解释加密回报，但**历史时间序列动量**与**投资者注意力指标**具有高度统计显著性。

- **无基本面锚与注意力瀑布**：加密资产缺乏稳定现金流折现锚，估值高度依赖叙事共识与增量资金流入；社交媒体传播、ETF 申购和散户 FOMO 情绪以波浪式扩散，推动价格在数周至数月内持续偏离均值。
- **杠杆强平助推单边惯性**：永续合约高杠杆多空仓位在突破关键价位后触发连环止损与强平（Liquidation Cascade），进一步放大突破方向的短期动量。
- **非对称截断价值**：在 $60\%\text{–}100\%$ 年化波动环境下，复利几何增长率受波动率拖累（$\approx -\frac{1}{2}\sigma^2$）严重侵蚀，及时空仓避开熊市主跌段能大幅提升长期复利净值与 Calmar 比率。

## 精确信号公式与数学定义

1. **多周期指数均线趋势预测（Continuous EWMAC Forecast）**：为避免单一 50 日均线的边界悬崖效应，采用快慢 EMA 组合并按近期日波动率 $\sigma_{d,t}$ 标准化（全年按 $365$ 天计）：

$$F_{i,t}^{(k)} = \frac{\text{EMA}_{S_k}(P_{i,t}) - \text{EMA}_{L_k}(P_{i,t})}{P_{i,t} \cdot \sigma_{d,t}}, \quad (S_k, L_k) \in \{(8, 32),\ (16, 64),\ (32, 128)\}$$

将各周期预测缩放至均值绝对值相近后等权合并，并对极端值截断（如 $F_{i,t} \in [0, 2]$ 表示仅做多，或 $[-2, +2]$ 表示多空双向）：

$$F_{i,t} = \text{clip}\!\left(\frac{1}{K}\sum_{k=1}^{K} c_k F_{i,t}^{(k)},\ F_{\min},\ F_{\max}\right)$$

2. **365 天波动率目标化仓位（Volatility-Scaled Sizing）**：使用 $30$ 日指数加权移动标准差 $\sigma_{d,t}$ 折算年化波动 $\hat{\sigma}_{i,t} = \sigma_{d,t}\sqrt{365}$，目标年化波动率 $\sigma_{\text{target}}$（现货组合常用 $30\%\text{–}40\%$）：

$$w_{i,t} = \min\!\left(\frac{\sigma_{\text{target}}}{\hat{\sigma}_{i,t}} \cdot \frac{F_{i,t}}{N_{\text{eff}}},\ w_{\max}\right)$$

其中 $N_{\text{eff}}$ 为考虑币种高相关性后的有效分散资产数，单币最大权重 $w_{\max}$ 防止低波动安静期过度加杠杆。

## 组合构建、权重与执行规则

| 模块 | 推荐参数 | 设计说明 |
|---|---|---|
| 标的池 | BTC、ETH 为核心（占 $60\%\text{–}70\%$ 风险预算），辅以 3–6 个高成交额主流币 | 山寨币与 BTC 相关性 $> 0.75$，过多标的只增加滑点不增加分散 |
| 方向模式 | 现货/长期账户优先 **Long-Only（多头+空仓）**；专业 CTA 可开多空 | 加密做空面临正资金费率反向支付与逼空暴涨风险 |
| 调仓缓冲（Buffer） | 目标权重变化 $\lvert\Delta w_{i,t}\rvert < 0.10 \cdot w_{\text{target}}$ 时不交易 | 过滤均线粘合期的高频来回打脸（Whipsaw），降低 $30\%\text{–}50\%$ 换手 |
| 执行与止损 | 每日 UTC 00:00 收盘信号计算，次日 15–30 分钟 TWAP 执行；极端波动熔断 | 避免在整点资金费率结算瞬间或插针影线中市价追单 |

```python
# 多周期 EWMAC + 波动率缩放 + 换手缓冲（每日 UTC 00:00 触发）
def target_weight(prices, prev_w, target_vol=0.35, max_w=1.0, buffer=0.08):
    rets = prices.pct_change().dropna()
    ann_vol = rets.ewm(span=30).std().iloc[-1] * (365 ** 0.5)
    raw = sum(
        (prices.ewm(span=s).mean().iloc[-1] - prices.ewm(span=l).mean().iloc[-1])
        / (prices.iloc[-1] * (ann_vol / (365 ** 0.5)))
        for s, l in [(8, 32), (16, 64), (32, 128)]
    ) / 3.0
    signal = max(0.0, min(1.0, raw / 1.5))  # Long-Only 连续缩放至 [0, 1]
    w_new = min(max_w, signal * (target_vol / max(ann_vol, 0.25)))
    return prev_w if abs(w_new - prev_w) < buffer else w_new
```

## 市场摩擦与数据需求

- **永续资金费率隐性成本**：若用永续合约替代现货执行趋势多头，牛市主升浪期间年化资金费率常高达 $15\%\text{–}50\%$，会大幅吞噬趋势超额收益；现货能拿到流动性时，Long-Only 趋势策略应优先持有现货而非永续多单。
- **滑点与波动率滞后**：趋势突破往往伴随瞬时放量与盘口变薄，日度回测至少应计入单边 $8\text{–}15\text{ bps}$ 综合手续费与冲击成本。
- **数据需求**：无断档 365 天日线（UTC 00:00 对齐）与小时线 OHLCV、永续资金费率历史；若做空则需对应交易所永续合约实际可交易上线日期，严禁把未开合约前的币价纳入做空回测。

## 学术与实证表现边界

Liu & Tsyvinski (2021) 在 2011–2018 年样本中报告，加密市场 1 周至 4 周时间序列动量产生高度显著正收益（周度多空超额收益约 $2\%\text{–}4\%$），且不受传统股市和宏观风险因子解释。样本外（2019–2025 年）在 BTC/ETH 上实证显示，多周期趋势跟踪（Long-Only + 波动率目标）虽在单边牛市略微跑输买入持有，但将最大回撤从 $75\%\text{–}85\%$ 压缩至 $25\%\text{–}40\%$，风险调整后夏普比率提升约 $0.2\text{–}0.4$。随着机构化程度提高，极端短周期（1–3 日）动量显著衰减，中周期（2–12 周）趋势仍保持韧性。

## 失效方式与反面证据

1. **长周期宽幅震荡市磨损（2023 Q2–Q3、2024 Q2–Q3）**：BTC 在区间内反复假突破上沿与下沿时，趋势系统持续“高位追多、回撤止损”，在标的横盘零收益的半年内可能录得 $15\%\text{–}25\%$ 的净值阴跌。
2. **平静低波期突发黑天鹅闪崩（2020 年 312、2021 年 519）**：波动率目标化在低波盘整末期自动放大仓位至上限，若突遇单日 $-30\%\text{–}-50\%$ 流动性崩塌，日度波动率估计严重滞后，导致远超目标波动的瞬时巨亏。
3. **V 型急跌急反踏空**：加密市场在流动性清算瀑布完成后常在数日内暴力 V 型反转，趋势信号因均线滞后被迫在底部附近砍仓并在反弹 $20\%\text{–}30\%$ 后才重新追入，形成显著“双重踏空”。
4. **过拟合与短样本幻觉**：主流币完整机构化交易史不足十年，仅覆盖 2–3 轮完整牛熊周期；对单一均线周期、固定止损百分比进行网格寻优极易拟合特定历史拐点，样本外迅速失效。

## 原始研究与文献

- Liu, Y. & Tsyvinski, A. (2021). *Risks and Returns of Cryptocurrency.* Review of Financial Studies, 34(6), 2689-2727.
- Moskowitz, T. J., Ooi, Y. H. & Pedersen, L. H. (2012). *Time Series Momentum.* Journal of Financial Economics, 104(2), 228-250.

## 关联卡片

[短周期 CTA、STTI 与反趋势策略谱系](../multi-asset/short-term-cta-stti-and-counter-trend.md) · [CTA 组合层动态相关性、有效独立押注数（ENB）与趋势速度配置边界](../../05-risk-portfolio/cta-dynamic-correlation-enb-and-speed-allocation.md) · [时间序列动量（趋势跟踪）](../multi-asset/time-series-momentum.md) · [EWMAC 趋势预测](../multi-asset/ewmac-trend-forecast.md) · [加密因子（规模、动量）](crypto-cross-sectional-factors.md) · [312 与 519 加密连环强平复盘](../../07-postmortems-cases/case-crypto-312-and-519-cascades.md) · [趋势策略的非价格正交条件化：资金费率拥挤度、跨资产龙头约束与多空非对称风控](trend-conditioning-funding-crowding-and-asymmetric-risk.md)
