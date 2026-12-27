---
id: ind-adaptive-moving-averages
title: "EMA/HMA/KAMA/VWMA/SuperTrend 等自适应均线"
domain: 09-indicators-factors
subdomain: trend
kind: indicator
markets: [equities, futures, crypto-perp, fx]
tags: [moving-average, ema, hma, kama, supertrend, lag-smoothness]
evidence: empirical
sources:
  - "Kaufman, P. J. (1995), Smarter Trading: Improving Performance in Changing Markets, McGraw-Hill (KAMA & AMA Filter)"
  - "Technical Analysis of Stocks & Commodities (March 1998), Traders' Tips: EasyLanguage AMA & AMAF functions (from March 1995 Perry Kaufman interview)"
  - "OxfordStrat (2012-07-10), Kaufman Adaptive Moving Average | Trading Strategy (Filter), https://oxfordstrat.com/trading-strategies/adaptive-moving-average-1/ (42 US futures, 1980–2011, specification & sensitivity grid)"
  - "Khan, B. (2026), A Systematic Evaluation of Turtle Trend Following: Robustness, Regime Filters, Volatility Conditioning, and Cross-asset Transfer, SSRN 7573918 (abstract-level & excerpt verification)"
  - "Quant Arena (2026-12), Commodities 2010–2026 Backtest Comparison: Donchian Breakout / Supertrend vs KAMA (pre-cost benchmark), https://quantarenas.com/versus/commodities/trend-02-donchian-breakout-vs-trend-11-kaufman-adaptive-moving-average/"
  - "yapily77/trend (GitHub), Walk-forward Donchian(20) vs KAMA(10,2,30) cross-asset research (2005–2026, 2 pip slippage + 0.002% commission)"
  - "Hull, A. (2005), Hull Moving Average (HMA)"
  - "Seban, O. — SuperTrend ATR-based trend-following envelope"
updated: 2026-12-25
summary: "均线设计本质是在滞后性（Lag）与平滑度（Smoothness）之间做帕累托权衡；KAMA 用效率比动态调速，HMA 用加权差值消滞，SuperTrend 用棘轮机制锁定趋势线。"
---

# EMA/HMA/KAMA/VWMA/SuperTrend 等自适应均线

> **核心判断**：不存在“既零滞后又零假信号”的神奇均线。任何降低滞后的数学技巧（如 HMA 的二次差值）都会同步放大对高频毛刺的过冲（Overshoot），因此必须按策略持仓周期匹配自适应机制。

---

## 1. 主流均线与自适应趋势线对比

| 指标 | 核心公式 / 机制 | 滞后特征 | 适用场景 |
|---|---|---|---|
| **EMA(n)** | $\alpha C_t + (1-\alpha)\text{EMA}_{t-1}$，$\alpha=\frac{2}{n+1}$ | 指数衰减记忆，对近期敏感 | 通用基准、快慢双均线交叉 |
| **VWMA(n)** | $\frac{\sum_{i=1}^n C_i V_i}{\sum_{i=1}^n V_i}$ | 放量时刻权重自动放大 | 量价共振确认，过滤无量假突破 |
| **HMA(n)** | $\text{WMA}\big(2\cdot\text{WMA}(C, n/2) - \text{WMA}(C, n),\ \sqrt{n}\big)$ | **极低滞后**，但存在反冲过冲 | 短线拐点捕捉，不宜单独做长线过滤 |
| **KAMA** | $\text{KAMA}_t = \text{KAMA}_{t-1} + sc_t (C_t - \text{KAMA}_{t-1})$，$sc_t = [\text{ER}_t (f-s) + s]^2$ | 趋势时自动加速，盘整时近乎走平 | 抑制横盘反复交叉磨损 |
| **SuperTrend** | 中轨 `HL2 ± m × ATR(n)` 叠加只进不退棘轮（Ratchet） | 阶梯式硬支撑/阻力，不随小回调回撤 | 趋势持仓跟踪与分段止盈出场 |

```python
# KAMA 自适应平滑系数核心迭代（s=2/31, f=2/3）
sc = (er * (2.0 / 3.0 - 2.0 / 31.0) + 2.0 / 31.0) ** 2
for i in range(start, len(close)):
    kama[i] = kama[i - 1] + sc[i] * (close[i] - kama[i - 1])
```

---

## 2. 实战用法与参数边界

- **KAMA 噪声免疫**：默认慢速平滑常数 $s = 2/(30+1)$、快速 $f = 2/(2+1)$。当效率比 $\text{ER} \to 0$ 时，$sc \to s^2 \approx 0.004$，均线在横盘期几乎冻结成水平线，显著减少普通 EMA 的“锯齿交叉”。
- **SuperTrend 参数区间**：常用 `(period=10, multiplier=3.0)`；在日内高波加密合约中若将倍数缩至 `1.5–2.0`，极易被单根插针翻转方向，导致频繁多空双杀。
- **双均线组合原则**：长周期基准过滤器（如 `SMA(200)`）应保留慢速稳健特性，不宜用 HMA 替代，否则会在急跌反弹中过早翻多。
- **VWMA 量价共振过滤**：在突破策略中要求 `Close > VWMA(20)` 且 `VWMA(20) > EMA(20)`，可筛除无成交量支撑的诱多假突破。

---

## 3. 失效方式与反面证据

- **HMA 的非单调过冲（Gibbs-like Overshoot）**：因为公式包含 $2 \cdot \text{WMA}_{n/2} - \text{WMA}_n$ 的负权重外推，当价格经历急涨后突然走平，HMA 曲线会冲出价格上方随后向下拐头，产生虚假反转信号。
- **SuperTrend 在宽幅震荡市的连续翻面**：在既无趋势、波幅又恰好超过 `3 × ATR` 的宽幅拉锯市中，SuperTrend 会形成“高位翻多、低位翻空”的典型逆向亏损循环。
- **过度优化均线周期**：把 `(EMA 12, 26)` 网格搜索成 `(HMA 17, 43)` 往往只是拟合了样本内特定的几轮周期波动。
- **KAMA 死水期钝化延迟**：在极低效率比横盘持续数周后，KAMA 若突然遭遇跳空或放量长阳，首根 K 线的 `sc` 仍受前窗限制，信号确认往往晚于唐奇安通道突破。

### 参数选型速查
- **短线波段跟踪**：`KAMA(10, 2, 30)` 或 `SuperTrend(10, 3.0)`，兼顾抗噪声与跟踪紧密度；
- **中长线牛熊过滤**：`EMA(50)` / `SMA(200)`，严禁使用负权重 HMA 做慢速基准。
- **动态止盈切换**：持仓盈利扩大后可收紧 SuperTrend 倍数至 `2.0` 或切换至 Chandelier Exit。

---

## 4. KAMA 原典死区过滤（AMA Filter）与多资产对照实证

1. **原典一阶变化标准差死区过滤（Kaufman 1995；*TASC* 1998-03 `AMAF` EasyLanguage）**：仅靠效率比 $ER_t$ 缩放平滑系数，仍会在低波横盘期因 KAMA 极小幅抖动反复翻向产生锯齿磨损（Whipsaw）。Perry Kaufman 在原典中配套定义 **自适应均线死区过滤器（AMA Filter）**：

$$\text{Filter}_t = k \cdot \operatorname{StdDev}\!\left(\Delta \text{KAMA}_t,\, N\right), \qquad \Delta \text{KAMA}_t = \text{KAMA}_t - \text{KAMA}_{t-1}$$

   - **滞回触发规则**（对照 `OxfordStrat 2012` 规范）：KAMA 由降转升时记录局部谷值 $\text{MinAMA}$，仅当 $\text{KAMA}_t > \text{KAMA}_{t-1}$ 且 $\text{KAMA}_t - \text{MinAMA} > \text{Filter}_t$ 才触发做多；做空对称记录局部峰值 $\text{MaxAMA}$。常用参考窗口 $N = 20$（`TASC` 1998 实现中与 `ER` 共用 `Period`），死区系数 $k \in [0, 1.0]$（经典扫描步长 `0.02`；低噪资产常见小系数，高噪市场需较大系数）。
   - **量化权衡**：增大 $k$ 会通过“滞回缓冲区”压缩换手率、削减横盘锯齿亏损，但必然推迟突破后的首段入场并吃掉急拉行情初期利润；而当市场经历长周期极低波横盘后，$\operatorname{StdDev}(\Delta \text{KAMA})$ 本身已极度收缩，若只依赖内生标准差死区仍可能被首根假突破刺穿。

```python
# KAMA 原典死区过滤（AMA Filter）无前视滞回触发
delta_kama = kama - kama.shift(1)
ama_filter = k * delta_kama.rolling(n_filter).std()
# 做多确认：拐头后累计抬升幅度超过滞回死区
long_trigger = (delta_kama > 0) & ((kama - min_kama_pivot) > ama_filter)
short_trigger = (delta_kama < 0) & ((max_kama_pivot - kama) > ama_filter)
```

2. **多资产趋势对照实证与失效边界（区分成本口径）**：
   - **零成本商品趋势对比（Quant Arena, 2026-12，2010-01 至 2026-12 共 17 年）**：扣费前商品组合上，KAMA 取得 `+5.1%` CAGR / Sharpe `0.51` / 最大回撤 `-28.0%`（在市天数 `45%`），均高于 Donchian Breakout（`+3.6%` / `0.40` / `-29.4%`，在市 `34%`）与 SuperTrend（`+4.1%` / `0.40` / `-29.1%`，在市 `49%`）；但 KAMA 与 SuperTrend 日收益相关性高达 **`0.84`**（与 Donchian 相关性 `0.62`），`50/50` 混配 Donchian 可把最大回撤压至 `-21.2%`。**局限**：该基准未扣手续费与滑点。
   - **含成本换手拖拽（`yapily77/trend` 2005–2026 Walk-Forward 开源研究）**：计入 `2 pip` 滑点 + `0.002%` 佣金后，无死区 `KAMA(10, 2, 30)` 在测试资产上交易频率显著过高（如 `USDJPY` 产生 **`771` 笔交易** vs `Donchian(20)` 仅 **`95` 笔**），高频锯齿换手吞噬毛利，**在全部样本资产上跑输 Donchian(20)**（印证不加死区或斜率滞回时 KAMA 的成本脆弱性）。
   - **ER 门控与均线门控对照（Khan, 2026, SSRN 7573918，16 市场 2004–2026）**：在系统化海龟突破框架下对比预设体制门控，**Kaufman 效率比（ER）与 ADX 阈值门控均恶化或未能改善绩效**，而简单慢速均线过滤（`MA200`）显著占优（期货多头在 `MA200` 上方年化 `23.2%` vs 下方 `0.4%`）。
   - **核心启示**：若使用 KAMA 必须配死区过滤与真实成本校验，切勿在未扣费零滑点回测里拿裸 KAMA 对标低换手通道策略；若仅作牛熊趋势门控，慢速 `SMA/EMA` 往往比复杂自适应门控更稳健。

---

## 关联卡片

- [CTA 流派分岔：纯价格趋势 vs 多策略另类市场](../02-strategies/multi-asset/cta-schools-pure-trend-vs-diversified-and-alternative-markets.md)
- [ADX/DMI、考夫曼效率比 ER 与趋势强度度量](adx-dmi-and-trend-efficiency.md)
- [抛物线转向 SAR、吊灯止损与动态追踪出场](parabolic-sar-and-chandelier-exit.md)
- [一目均衡表与唐奇安通道突破机制](ichimoku-and-donchian-channels.md)
- [指标计算的 6 大工程坑](technical-indicator-computation-pitfalls.md)
- [Ehlers 数字信号处理（DSP）滤波与周期指标](ehlers-dsp-filters-and-cycles.md)
- [MACD、PPO 与动量震荡指标 Awesome Oscillator](macd-and-awesome-oscillator.md)
