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
  - "DimaQuant (2026-12-08), Trading Carver's EWMAC in Crypto, DimaQuant Substack, https://dimaquant.substack.com/p/trading-rob-carvers-ewmac-in-crypto（Practitioner 自述，未公开代码/逐笔数据，非同行评审实证）"
  - "DimaQuant (2026-08-11), Trading Breakouts in Crypto, DimaQuant Substack, https://dimaquant.substack.com/p/do-breakouts-work-in-crypto-research（Practitioner 自述，未公开代码/逐笔数据，非同行评审实证）"
  - "DimaQuant (2026-12-15), How easy is it to fake a 1.5 Sharpe crypto backtest?, DimaQuant Substack, https://dimaquant.substack.com/p/how-easy-is-it-to-fake-a-15-sharpe（Practitioner 自述，未公开代码/逐笔数据，非同行评审实证）"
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

## 加密趋势与突破的近期实证边界（Practitioner 自述）

> 口径：以下均为 DimaQuant（2026）作者自述回测（未公开代码/逐笔数据，非同行评审实证），不能当作独立复现或未来收益预期。

- **BTC 现货 EWMAC 与波动率目标**：Binance BTC 现货 2018–2026 小时线 + Bitstamp 2013–2017 日线；连续 EWMAC Medium 3（4/16、8/32、16/64）SR 1.32、年化 +43.5%、平均敞口 32.6%、等风险 MDD -20.4%（买入持有 -40.6%），仅波动率目标 SR 0.84、MDD -42.9%；2026 年 BTC -32.3% 时策略 +2.4%/SR +0.22；Bitstamp 2013–2017 子样本 SR 2.59（对比 1.81）。
- **永续资金费拖累**：BTC 永续多头资金费拖累约 4.7%/年，使现货口径 SR 0.85 降至永续扣费后 0.71。同一作者 2026-12-15 的消融还显示，多头资金费按排名口径会翻号：时点 Volume Top50 +12.98%/年，而市值 Top40 -4.25%/年、今日 Top50 -4.73%/年。
- **山寨永续横截面与多空失败边界**：Top50 EWMAC Q5-Q1 日均 +28.6 bps（2026 +50.2；费前且不含资金费），Bottom50 -10.6 bps/日，但反做 Bottom50 扣 15/30 bps 后 SR 仅 +0.34/-0.21（2026 -0.65/-1.18）；Top50 时序 EWMAC 的 1/4 换手 57.4x（多空 119.3x）净 SR -0.21/-0.49，32/128 与 64/256 扣费前已亏（-0.01/-0.25 仅多，-0.25/-0.35 多空）；Canonical6 仅多 0.24、Medium3 仅多 0.40、多空 -0.11/+0.03，44 个变体 DSR 0.42。
- **美元中性横截面 EWMAC 的资金费代理陷阱**：2021–2025 SR 0.93/MDD -21.2%（延迟 1 日 0.82、30 bps 0.54、2026 含资金费 +0.87），但资金费贡献 +6.2%/年（2026 +14.9%/年），长腿费率 -8.68%/年、短腿费率 +3.66%/年，两腿均为资金费收入（负费率时长腿收、正费率时短腿收）；删除利润前五名（`MYX/AXS/SUI/FTM/SAND`，占总利润 37.5%）后样本内 SR 0.93→0.47、MDD -21.2%→-29.2%；五个逼空币（`TRB/PIPPIN/BLZ/BEAT/MYX`）贡献资金费 P&L 39.8%。2026 价格净 SR 仅 +0.24，换市值 Top40 后样本内 0.56、样本外 +0.02，54 变体 DSR 0.60。
- **突破实证**：2021–2025 Binance USDT 永续按月重建 Top40、保留退市、10 bps/单边换手（不计资金费）；上破次日相对均值 +15.4 bps、下破 -11.7 bps（绝对走平）；20 日突破仅多、5 日持有净 SR 1.28（毛 1.36），空腿 -0.23、多空 0.57；10/20/40/80 集合仅多净 1.33（\$10k→\$50,275、MDD -35.8%）vs 多空 0.63；2 日持有 1.58 属明显样本内选参。
- **趋势与突破高度共线**：EWMAC 与突破日相关 BTC 现货 0.969（2026 0.928）、Top50 仅多 0.978、多空 0.958、横截面 0.922；50/50 混合仅多 +0.15 bps/日（95% 区间 -0.19～+0.48），不应把两者双计为独立分散化来源。

## 失效方式与反面证据

1. **长周期宽幅震荡市磨损（2023 Q2–Q3、2024 Q2–Q3）**：BTC 在区间内反复假突破上沿与下沿时，趋势系统持续“高位追多、回撤止损”，在标的横盘零收益的半年内可能录得 $15\%\text{–}25\%$ 的净值阴跌。
2. **平静低波期突发黑天鹅闪崩（2020 年 312、2021 年 519）**：波动率目标化在低波盘整末期自动放大仓位至上限，若突遇单日 $-30\%\text{–}-50\%$ 流动性崩塌，日度波动率估计严重滞后，导致远超目标波动的瞬时巨亏。
3. **V 型急跌急反踏空**：加密市场在流动性清算瀑布完成后常在数日内暴力 V 型反转，趋势信号因均线滞后被迫在底部附近砍仓并在反弹 $20\%\text{–}30\%$ 后才重新追入，形成显著“双重踏空”。
4. **过拟合与短样本幻觉**：主流币完整机构化交易史不足十年，仅覆盖 2–3 轮完整牛熊周期；对单一均线周期、固定止损百分比进行网格寻优极易拟合特定历史拐点，样本外迅速失效。

## 原始研究与文献

- Liu, Y. & Tsyvinski, A. (2021). *Risks and Returns of Cryptocurrency.* Review of Financial Studies, 34(6), 2689-2727.
- Moskowitz, T. J., Ooi, Y. H. & Pedersen, L. H. (2012). *Time Series Momentum.* Journal of Financial Economics, 104(2), 228-250.

## 关联卡片

[短周期 CTA、STTI 与反趋势策略谱系](../multi-asset/short-term-cta-stti-and-counter-trend.md) · [CTA 组合层动态相关性、有效独立押注数（ENB）与趋势速度配置边界](../../05-risk-portfolio/cta-dynamic-correlation-enb-and-speed-allocation.md) · [时间序列动量（趋势跟踪）](../multi-asset/time-series-momentum.md) · [EWMAC 趋势预测](../multi-asset/ewmac-trend-forecast.md) · [加密因子（规模、动量）](crypto-cross-sectional-factors.md) · [312 与 519 加密连环强平复盘](../../07-postmortems-cases/case-crypto-312-and-519-cascades.md) · [趋势策略的非价格正交条件化：资金费率拥挤度、跨资产龙头约束与多空非对称风控](trend-conditioning-funding-crowding-and-asymmetric-risk.md) · [加密回测捷径消融与 5 项破坏性自检](../../03-backtesting-validation/crypto-backtest-shortcut-ablations-and-smell-tests.md) · [Upbit KRW 上币公告后的 Binance 永续首阴做空](upbit-krw-listing-pump-fade-short.md)
