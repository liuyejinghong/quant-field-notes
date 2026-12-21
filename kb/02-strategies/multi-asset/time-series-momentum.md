---
id: strat-time-series-momentum
title: "时间序列动量（TSMOM / 跨资产趋势跟踪）"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset]
tags: [multi-asset, time-series, momentum, tsmom, cta, trend-following]
evidence: peer-reviewed
sources:
  - "Moskowitz, T. J., Ooi, Y. H. & Pedersen, L. H. (2012). *Time Series Momentum.* Journal of Financial Economics, 104(2), 228-250."
  - "Hurst, B., Ooi, Y. H. & Pedersen, L. H. (2017). *A Century of Evidence on Trend-Following Investing.* Journal of Portfolio Management, 44(1), 15-29."
  - "Lempérière, Y., Deremble, C., Seager, P., Potters, M. & Bouchaud, J.-P. (2014). *Two Centuries of Trend Following.* Journal of Investment Strategies, 3(3), 41-61 (arXiv:1404.3274)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-20
summary: "对股指、债券、外汇与商品数十个独立期货市场按自身过去 1–12 个月超额收益符号做多或做空，并以近期波动率倒数缩放单品种风险；提供极具价值的“危机 Alpha”微笑曲线，但无趋势震荡期可连续多年跑输。"
---

# 时间序列动量（TSMOM / 跨资产趋势跟踪）

> **核心判断**：时间序列动量（TSMOM）是管理期货（CTA）行业跨越百年的核心基石——它不同于横截面相对强弱排序，只看每个市场**自身的绝对趋势**，通过数十个低相关期货市场的风险平价分散，构造出近似“合成跨式期权”的微笑收益结构（Crisis Alpha）；但它的单市场胜率往往不足 $45\%$，没有跨资产高度分散与严格换手缓冲的趋势系统会在震荡年被磨穿心理底线。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每月或每周动态调仓（趋势延续时可持有数月） | 跨 4 大类资产（股指、国债利率、外汇、商品）共 30–60 个流动性期货 |

## 核心机制与经济逻辑

Moskowitz, Ooi & Pedersen (2012) 在全球 58 个流动性期货（股指、主权债、外汇、商品）上系统确立了时间序列动量异象：过去 1 至 12 个月收益为正的市场在未来 1 个月继续产生显著正收益，为负的继续产生负收益；且 TSMOM 表现显著强于纯横截面动量，因为当整个资产类别同时进入熊市（如 2008 年股市或 2022 年全球债市）时，TSMOM 可以**同时全面做空**而非被迫做多“跌得较少的输家”。

- **反应不足与延迟扩散**：基本面冲击（通胀抬头、央行加息周期、经济衰退、能源供给短缺）最初受到投资者锚定心理与机构季度配置流程阻滞而反应不足；随后随着趋势显性化，动量追随、止损盘与强平盘引发反应过度，形成中长期趋势延续。
- **商业套保压力与危机 Alpha（Crisis Alpha）**：系统性危机爆发往往伴随持续数月的跨资产单边行情（股市跌、债市涨或通胀期债市单边大跌、美元强），趋势跟踪者能够及时翻空受损资产、翻多避险资产，因此其收益与股市大跌呈现显著正凸性（“微笑曲线”）。

## 精确信号公式与数学定义

1. **Moskowitz-Ooi-Pedersen 经典 TSMOM 组合收益**：对第 $s$ 个期货市场，在 $t-1$ 月末取过去 $k$ 个月（标准取 $k = 12$ 个月，或 $k \in \{1, 3, 12\}$ 等权复合）展期调整后的累积超额收益 $r_{t-k:t-1}^{s}$，以其符号 $\text{sign}(\cdot) \in \{-1, +1\}$ 决定方向，并按事前波动率 $\sigma_{t-1}^{s}$ 倒数缩放至统一目标年化波动（如 $\sigma_{\text{target}} = 40\%$ 单个市场毛敞口，再跨 $S_t$ 个市场求均值）：

$$r_{t}^{\text{TSMOM}} = \frac{1}{S_t} \sum_{s=1}^{S_t} \text{sign}\!\left(r_{t-12:t-1}^{s}\right) \cdot \frac{\sigma_{\text{target}}}{\hat{\sigma}_{t-1}^{s}} \cdot r_{t}^{s}$$

2. **事前波动率估计量（中心衰减 EWMA）**：Moskowitz et al. (2012) 使用日频指数加权方差（衰减中心约 60 日，即 $\delta = 60/61$）年化得到 $\hat{\sigma}_{t-1}^{s}$：

$$\left(\hat{\sigma}_{t}^{s}\right)^2 = 261 \sum_{i=0}^{\infty} (1 - \delta)\delta^i \left(r_{t-1-i}^{s} - \bar{r}_{t}^{s}\right)^2$$

3. **实务连续信号改进（平滑翻仓，消除符号阶跃）**：纯 $\text{sign}(\cdot)$ 函数在收益穿过零轴时会触发 $+1 \to -1$ 的 $200\%$ 剧烈翻仓。现代 CTA（如 Carver EWMAC 框架）将信号平滑为多周期波动率调整预测并截断至 $[-1, +1]$，同时乘以**工具分散化乘数（IDM）** 使跨资产组合实际波动率重新对齐目标水平（如 $10\%\text{–}12\%$）：

$$w_{s,t} = \text{IDM} \cdot w_s^{\text{risk}} \cdot \frac{\sigma_{\text{target,port}}}{\hat{\sigma}_{s,t}} \cdot \text{clip}\!\left(\frac{1}{K}\sum_{k=1}^{K} c_k \frac{r_{s,t-L_k:t}}{\hat{\sigma}_{s,t}\sqrt{L_k}},\ -1,\ +1\right)$$

## 组合构建、权重与执行规则

| 关键设计项 | 机构 CTA 标准配置 | 核心原因与边界 |
|---|---|---|
| 资产大类风险配比 | 股指 $25\%$、利率/国债 $25\%$、外汇 $25\%$、商品 $25\%$（四大板块等风险预算） | 防止仅靠数量占比（如 25 个商品 vs 6 个股指）导致风险严重向商品倾斜 |
| 速度混合（Speed Blending） | 快（1M）、中（3M）、慢（12M）三档速度混合（如 $20\% / 30\% / 50\%$） | 快信号及时捕获危机拐点、慢信号压低震荡磨损与换手成本 |
| 换手缓冲（Buffering） | 目标持仓手数相对当前手数偏离超过 $\pm 10\%$ 缓冲区才交易 | 将周频/日频更新的交易成本压低 $40\%\text{–}60\%$ 而不损信号质量 |
| 组合波动率封顶 | 单市场风险上限 + 跨资产组合事后波动率二次目标化（如目标 $12\%$） | 防止全球宏观共振（所有板块同向相关性飙升）导致组合实际波动冲破 $25\%$ |

```python
# 跨资产多周期连续 TSMOM 权重构建（板块等风险预算 + 连续信号截断）
def tsmom_portfolio_weights(cum_excess_df, asset_class_map, target_vol=0.12, idm=2.0):
    rets = cum_excess_df.pct_change()
    vol_ann = rets.ewm(span=60).std().iloc[-1] * (252 ** 0.5)
    # 1M / 3M / 12M 复合波动率调整趋势得分并连续截断至 [-1, +1]
    raw_sig = sum(
        np.log(cum_excess_df.iloc[-1] / cum_excess_df.iloc[-1 - lb]) / (vol_ann * (lb / 252) ** 0.5)
        for lb in (21, 63, 252)
    ) / 3.0
    forecast = (raw_sig / 1.5).clip(-1.0, 1.0)
    # 四大资产类别等风险预算，类内均分
    cls_counts = pd.Series(asset_class_map).value_counts()
    n_cls = len(cls_counts)
    risk_w = pd.Series({a: (1.0 / n_cls) / cls_counts[c] for a, c in asset_class_map.items()})
    return (idm * risk_w * forecast * (target_vol / vol_ann.clip(lower=0.02))).dropna()
```

## 市场摩擦与数据需求

- **连续合约展期与空仓利率**：期货回测必须使用无前视偏差的**比例复权/累计超额收益序列**，严禁把未做展期处理的拼接价格当真实收益（在深度贴水或升水商品中会导致信号方向彻底算反）；实际总收益等于期货超额收益加上闲置保证金的短期国债利息。
- **小资金离散手数难题**：CME 标准期货合约名义价值动辄 `$100k–$300k`，资金低于 `$1M` 时无法在 40 个市场上同时实现精细的波动率缩放；中小账户需改用微型期货（MES、MNQ、MGC、MCL 等）或精简至 12–16 个核心跨资产高流动性 ETF（接受做空融券限制或降级为多头+空仓趋势过滤）。
- **数据需求**：4 大资产类 30–60 个期货品种的逐合约日度 OHLCV、精确展期日历与合约乘数表，以及对应的无风险现金利率序列。

## 学术与实证表现边界

Hurst, Ooi & Pedersen (2017) 将 TSMOM 回溯检验延伸至 **1880–2016 年（137 年跨世纪样本）**，结果令人震撼：在横跨金本位、大萧条、滞胀、互联网泡沫与 2008 金融危机的每一个十年中，跨资产趋势跟踪均录得正超额收益，扣除模拟机构费用后百年净夏普比率约 $0.75\text{–}0.85$，且在美股历史最差的 10 次深熊中绝大多数实现大幅正收益（例如 2008 年与 2022 年股债双杀期，主流 CTA 指数大涨 $+20\%$ 至 $+35\%$）。但样本外现实（SG CTA 指数 2010–2025 年）表明，扣费后公开 CTA 实盘长期夏普更接近 $0.40\text{–}0.60$，且盈利高度集中在少数宏大趋势年份，其余时间以横盘微亏为主。

**第二组独立证据（1800–2013 年）**：Lempérière et al. (2014) 用一条更朴素的信号——$s_n(t)=\left[p(t-1)-\mathrm{EMA}_n\{p\}(t-1)\right]/\sigma_n(t-1)$，$\sigma_n$ 为月度绝对价格变化的指数移动平均（EMA），基准 $n=5$ 月，PnL 按 $\mathrm{sign}(s_n)/\sigma_n$ 下注——在 1960–2013 年的 27 个期货合约（7 商品 + 7 十年期国债 + 7 股指 + 6 外汇）上得到夏普 0.78、$t=5.7$、去漂移 $t^*=5.0$（Table 1；原文 Fig. 1 报 0.8 / $t=5.9$、去漂移 $t^*=5.0$，与 long-only 仅 $+15\%$ 相关）；把同一信号接到 1800–2013 年的现货序列上，夏普 0.72、$t^*=9.8$，四个 50 年分块（1800–1850 / 1850–1900 / 1900–1950 / 1950 后）夏普 0.60 / 0.57 / 0.81 / 0.99 全为正，说明这条收益不是股票 beta 的伪装。

**为什么必须截断信号**：同一篇论文把下月价格变化对 $s_n$ 做回归，线性拟合斜率 $b=0.038\pm0.002$，但三次拟合的 $s_n^3$ 系数显著为负；改用 $\Delta(t)=a+b\,s^*\tanh(s_n/s^*)+\xi(t)$ 拟合后同时优于线性与三次（小信号斜率 $b\approx0.075$、$s^*\approx0.89$，饱和平台 $\approx b s^*\approx 0.067$），且 $n$ 从 2.5 月变到 10 月时参数几乎不动。含义是：**价格偏离均线超过约 $0.89$ 倍 $\sigma_n$（即 $|s_n|>0.89$）后，边际预测力趋于平台饱和**，把 $|s_n|=3$ 当 $|s_n|=1$ 的三倍去下注，是在为一个不存在的线性外推付风险预算。这是上文第 3 条“截断至 $[-1,+1]$”与 [Carver Forecast 封顶](../../05-risk-portfolio/carver-forecast-scaling-and-idm.md) 的实证理由（两套标度不可直接换算，见该卡）。信号饱和与凸性的完整机制推导见 [趋势凸性卡](trend-following-convexity-variance-and-signal-saturation.md)。

## 失效方式与反面证据

1. **长达数年的无趋势政策干预震荡期（2011–2013 年、2015–2019 年）**：央行强力托底压平波动、宏观缺乏持续单边方向时，价格反复假突破并迅速回归区间，趋势跟踪者不断“追涨杀跌”，曾令全球 CTA 行业经历长达 4–5 年的净值停滞与投资者大规模赎回。
2. **极速 V 型危机反转与政策突发转向（2020 年 3–4 月、2023 年 3 月硅谷银行事件）**：TSMOM 擅长应对耗时数月展开的慢速危机（2008、2022），但面对短短 2–3 周急跌后立刻被央行暴力拉回的 V 型冲击，慢速信号在底部才翻空并在暴力反弹中遭遇双重打脸；2023 年 3 月美债 2 年期收益率单日暴跌超 $60\text{ bps}$，令全行业重仓做空国债的 CTA 基金单周暴跌 $8\%\text{–}15\%$。
3. **跨资产宏观共振导致的假分散**：当通胀或央行利率政策成为驱动全球一切资产的唯一主因子时，股指、国债、外汇、商品四大板块的趋势信号全部指向同一个底层押注（如全部等价于“押注美联储继续加息”），表面上分散在 50 个品种，实质上变成单一宏观方向的高倍杠杆赌注，一旦 CPI 数据意外降温，全盘 50 个品种在同一分钟内同步暴亏。

## 原始研究与文献

- Moskowitz, T. J., Ooi, Y. H. & Pedersen, L. H. (2012). *Time Series Momentum.* Journal of Financial Economics, 104(2), 228-250.
- Hurst, B., Ooi, Y. H. & Pedersen, L. H. (2017). *A Century of Evidence on Trend-Following Investing.* Journal of Portfolio Management, 44(1), 15-29.
- Lempérière, Y., Deremble, C., Seager, P., Potters, M. & Bouchaud, J.-P. (2014). *Two Centuries of Trend Following.* Journal of Investment Strategies, 3(3), 41-61 (arXiv:1404.3274).
- Carver, R. (2015). *Systematic Trading: A Unique New Method for Designing Trading and Investing Systems.* Harriman House.

## 关联卡片

[CTA 机构图谱、权威基准指数、COT 拥挤度与数据库偏差治理](cta-industry-landscape-benchmarks-cot-and-database-biases.md) · [CTA 资金与产品机制：Notional Funding、Collateral Yield 与复制 ETF](cta-notional-funding-collateral-yield-and-replication-etfs.md) · [EWMAC 趋势预测](ewmac-trend-forecast.md) · [趋势凸性与方差差恒等式](trend-following-convexity-variance-and-signal-saturation.md) · [CTA 流派分岔](cta-schools-pure-trend-vs-diversified-and-alternative-markets.md) · [系统宏观与宏观动量](systematic-global-macro-and-macro-momentum.md) · [跨资产套息与全球套息因子](cross-asset-carry-and-global-carry-factor.md) · [海龟与唐奇安通道突破](turtle-donchian-breakout.md) · [波动率管理组合](volatility-targeting.md) · [换手缓冲与调仓限速](../../05-risk-portfolio/buffering-and-turnover-speed-limit.md) · [Carver 预测缩放与分散乘数（IDM）](../../05-risk-portfolio/carver-forecast-scaling-and-idm.md) · [管理期货 CTA 基金层架构（基金层视角）](managed-futures-cta-architecture.md) · [国内期货 CTA 引擎工程（vnpy_ctastrategy）](../../06-research-systems/china-futures-cta-engineering-vnpy.md) · [中国商品期货趋势实证与合约选择](china-commodity-futures-trend-empirical.md) · [趋势信号等价性与特征曲线](trend-signal-equivalence-and-signature-plots.md) · [深度动量网络、拐点检测与跨资产网络动量](deep-momentum-changepoint-and-network-momentum.md) · [MACD、PPO 与动量震荡指标 Awesome Oscillator](../../09-indicators-factors/macd-and-awesome-oscillator.md)
