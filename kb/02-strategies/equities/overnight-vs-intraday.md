---
id: strat-overnight-vs-intraday
title: "隔夜收益、隔夜漂移消失实证与日内突破时段互补"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities, futures]
tags: [equities, futures, overnight, overnight-drift, intraday, microstructure, auction, clienteles, post-publication-decay]
evidence: peer-reviewed
sources:
  - "Lou, D., Polk, C. & Skouras, S. (2019). *A Tug of War: Overnight Versus Intraday Expected Returns.* Journal of Financial Economics, 134(1), 192–213."
  - "Kelly, M. A. & Clark, S. P. (2011). *Returns in Trading Versus Non-Trading Hours: The Difference Is Day and Night.* Journal of Asset Management, 12(2), 132–145."
  - "Boyarchenko, N., Larsen, L. C. & Whelan, P. (2023). *The Overnight Drift.* The Review of Financial Studies, 36(9), 3502–3547. DOI: 10.1093/rfs/hhad020."
  - "Boyarchenko, N., Larsen, L. C. & Whelan, P. (2026-07-01). *The Disappearing Overnight Drift.* Federal Reserve Bank of New York, Liberty Street Economics. DOI: 10.59576/lse.20260701."
  - "Qiao, K. & Dam, L. (2020). *The Overnight Return Puzzle and the 'T+1' Trading Rule in Chinese Stock Markets.* Journal of Financial Markets, 50, 100534."
  - "Based on awesome-claude-trading by @RitOnchain (CC BY 4.0, adapted and restructured); 反例源码审计：chungderson/PUBLIC-overnight-drift"
  - "RobotWealth, Kris Longmore (2024-05-31), Revisiting Overnight vs Intraday Equity Returns, https://robotwealth.com/revisiting-overnight-vs-intraday-equity-returns/"
updated: 2026-12-20
summary: "将日收益率拆解为隔夜与日内两段，区分全隔夜（Close-to-Open）、美东 2–3 a.m. 欧盘漂移与横截面拔河因子；NY Fed 2026 追踪证实 2–3 a.m. 漂移已在 2021–2025 接近归零，并与日内突破组合面临宏观跳空双边连杀风险。"
---

# 隔夜收益、隔夜漂移消失实证与日内突破时段互补

> **核心判断**：历史样本中美股指数长期超额收益高度集中于隔夜休市时段，但**2021–2025 年的新证据彻底改写了“隔夜稳赚”叙事**——纽约联储原作者于 **2026 年 7 月**证实，历史上贡献标普期货超 60% 收益的 **美东 2:00–3:00 a.m. 欧盘开盘隔夜漂移已基本消失（均值接近 0）**，同时主打全隔夜持有的商业 ETF（NightShares NSPY / NIWM）也在上市 14 个月后清盘。该现象当前更适合作为**横截面因子拆解视角（Tug-of-War）** 与**降低调仓滑点的执行择时参考**，而非盲目与日内突破（ORB / Concretum Bands）拼凑的“无脑稳赚组合”。

| 维度 | 机构实务画像 |
| :--- | :--- |
| 难度与定位 | 🟡 实证结构研究 / 🔴 纯多头变现已显著衰减（高价值在横截面因子归因与执行时点优化） |
| 三种易混口径 | ① 狭义 **2:00–3:00 a.m. ET 期货欧盘漂移**；② 广义 **Close-to-Open 全隔夜持有**；③ 个股 **横截面隔夜–日内拔河因子** |
| 2026 最新反转 | Boyarchenko et al. (2026-07-01)：2:00–3:00 a.m. 窗口由 `3.7%/年` 跌至 **接近 0**，尾盘订单失衡离散度压缩过半 |
| 实盘瓶颈 | 每日 2 次进出（年化 504 次单边换手）、休市不可止损跳空尾部、宏观冲击夜与日内突破的双边连杀 |

---

## 1. 三类容易混淆的“隔夜现象”与经济机制

实务与社交媒体经常把三种完全不同的机制混为一谈，回测与落地前必须严格拆分：

| 口径分类 | 交易窗口与标的 | 核心经济学机制 | 2021–2026 样本外现状 |
| :--- | :--- | :--- | :--- |
| **1. 狭义隔夜漂移（Overnight Drift）** | 美股股指期货（ES / NQ / YM）**美东 `2:00–3:00 a.m.`**（欧盘开盘窗口） | 做市商承接美股尾盘失衡库存并要求折扣，待欧洲流动性入场消化库存后价格回弹：$E[R_{\text{ON}}] \propto \text{美元订单失衡} \times \text{收益方差} \times \text{风险承受力}^{-1}$ | **已基本消失**（NY Fed 2026 实证：均值近 0） |
| **2. 广义全隔夜持有（Close-to-Open）** | 指数现货 / ETF（SPY / IWM）尾盘 MOC 买、次日开盘 MOO 卖 | 消化盘后财报、欧亚盘宏观消息与开盘散户情绪单溢价，叠加全时段风险补偿 | 2022–2023 高通胀 CPI 盘前冲击叠加 504 次/年摩擦，**NightShares NSPY / NIWM 上市 14 个月清盘** |
| **3. 横截面拔河因子（Clientele Tug of War）** | 美股个股多空组合（Lou, Polk & Skouras, 2019） | 散户集中于盘后读新闻发开盘市价单推高开盘价，机构集中于盘中/尾盘派发纠偏：动量偏向隔夜、价值/反转/盈利偏向日内 | 仍具横截面结构解释力，需按周/月调仓并行业中性化 |

---

## 2. 精确数学定义与复权防坑

对交易日 $t$，记含分红与拆股复权后的开盘价为 $O_t$、收盘价为 $C_t$。将收盘到收盘总收益 $r_t^{\text{cc}}$ 精确分解为**隔夜收益** $r_t^{\text{on}}$ 与**日内收益** $r_t^{\text{id}}$：

$$r_t^{\text{on}} = \frac{O_t}{C_{t-1}} - 1, \qquad r_t^{\text{id}} = \frac{C_t}{O_t} - 1, \qquad 1 + r_t^{\text{cc}} = \left(1 + r_t^{\text{on}}\right)\left(1 + r_t^{\text{id}}\right)$$

横截面拔河强度（Tug-of-War Persistence）通常以过去 20–60 日个股隔夜与日内平均收益之差衡量：$S_i = \bar{r}_i^{\text{on}} - \bar{r}_i^{\text{id}}$。个股层面“过去持续隔夜涨、日内跌”反映散户持续开盘追价与机构盘中持续派发的长期分歧，应在收盘 MOC 按周/月调仓、做美元中性与行业中性，并剔除财报公告夜。

```python
def overnight_intraday_split(raw_open, raw_close, adj_close):
    """用复权比例还原复权开盘价，避免除息日把分红错算成隔夜跳空亏损。"""
    adj_factor = adj_close / raw_close
    adj_open = raw_open * adj_factor
    r_overnight = adj_open / adj_close.shift(1) - 1.0
    r_intraday = adj_close / adj_open - 1.0
    tug_of_war_21d = r_overnight.rolling(21).mean() - r_intraday.rolling(21).mean()
    return r_overnight, r_intraday, tug_of_war_21d
```

---

## 3. 2026 纽约联储重磅追踪：*The Disappearing Overnight Drift*

Boyarchenko, Larsen & Whelan 在 2023 年 *Review of Financial Studies* 论文发表后，于 **2026 年 7 月 1 日**在纽约联储 *Liberty Street Economics* 发布了 5 年样本外追踪，直接量化了狭义隔夜漂移的结构性消退：

| 指标（E-mini S&P 500 期货 ES） | 原样本（1998–2020，5,691 日） | 样本外追踪（2021-01 至 2025-12，1,245 日） |
| :--- | :--- | :--- |
| 美东 `2:00–3:00 a.m.` 年化收益 | **约 `3.7%`**（占合约 `5.9%` 年化 close-to-close 收益 **>60%**） | **均值接近 `0`**（NQ、YM 期货同步消退） |
| 末小时（`15:15–16:15` ET）相对成交量失衡（RSV）252 日滚动标准差 | **`6.5%`** | **`2.9%`**（**离散度压缩过半**） |

**消失的根本原因**：按作者的库存风险定价框架，当美股尾盘最后 1 小时的订单失衡离散度腰斩（市场流动性吸收效率提升、尾盘对冲机制演变与策略拥挤共同作用），做市商隔夜被迫承接的极端单边库存风险大幅降低，因此不再要求高额的欧盘开盘风险溢价。

### RobotWealth 2024 复核：隔夜主导仍在（SPY 2000-01-01 至 2024-05-30 全历史累计图）

作者于 2020 年 5 月疫情期首次观察美股隔夜与日内收益，并于 2024 年用 SPY 数据复核：样本为 SPY 2000-01-01 至 2024-05-30 全历史累计图（未单独统计 2020 年后区间；05-22 至 05-30 仅为 `tail()` 打印）。多数累计收益仍来自隔夜，最大的负收益也仍落在隔夜，支持“承担休市风险获得溢价”的解释。该结果仅作定性确认，原文未给长期年化或 Sharpe。

复权口径下效应更明显；原文以 `Open`、`Close`、`Adj.Close` 命名，其 `Adj.Open = Open * (Adj.Close / Close)` 与第 2 节的 `adj_open` 同义，`r_intraday`/`r_overnight` 亦与第 2 节公式一致，此处交叉引用不重复列式。

**口径边界**：该方法度量的是全隔夜 Close-to-Open 收益，不能与本卡第 1 节定义的美东 `2:00–3:00 a.m.` 期货欧盘窗口混淆；原文仅为图表复核，不能从中反读长期年化数字。

---

## 4. 与日内突破（ORB / Concretum Bands）的时段互补与双边连杀陷阱

交易社区常主张将“隔夜漂移（Overnight Drift）”与“日内突破（ORB / Concretum Noise Area）”打包成互补组合。这种组合在直觉上确实有两点结构优势，但在实盘中存在四重容易被忽视的致命伤：

### 4.1 表面上的互补机制
- **交易时段零重叠**：隔夜腿持有非常规时段（`16:00 → 次日 09:30` 或欧盘窗口），日内腿持有常规时段（`09:30 → 16:00`），两腿不会在同一分钟同时暴露相同头寸。
- **震荡 vs 趋势的体制对冲预期**：在低波动正 Gamma 的美股震荡日，日内突破容易双边打脸止损，组合寄希望于隔夜端平滑权益曲线；而在单边趋势日，日内 Noise Area 捕捉大幅日内动量。

### 4.2 实盘中必须穿透的四重现实检验
1. **双腿样本外同步衰减风险**：狭义 `2–3 a.m.` 隔夜漂移已在 2021–2025 年均值归零（NY Fed 2026），而 Concretum Noise Area 在 2024-05 发表后的独立复现中也出现显著衰减（2025–2026 年负收益或 Sharpe 跌至 `0.39`，见 [Concretum Noise Area 与指数日内动量](concretum-noise-area-intraday-momentum.md)）。把两段均处于历史高光样本内曲线拼在一起，极易造出虚假的“低相关高夏普组合”。
2. **宏观黑天鹅夜的“双边连杀”（Left-Tail Double Whammy）**：时间轴不重叠不等于风险独立（见 [相关性崩溃与尾部分散失灵](../../05-risk-portfolio/correlation-breakdown-and-diversification.md)）。在 2020 年 3 月熔断、2022 年 9 月 CPI 爆表或 2024 年 8 月日元套息平仓等重大宏观冲击日，**隔夜多头先在盘前不可止损地硬吃 `-3%` 至 `-8%` 跳空亏损，次日开盘后极端宽幅震荡再把日内突破多空双杀**，单日两腿叠加放大净值回撤。
3. **杠杆共享净值回撤**：若日内腿叠加最高 `4x` 动态波动率目标杠杆，即便隔夜与日内分时持仓，只要由同一账户净值承载，隔夜大亏会直接压低次日开盘 AUM 与保证金缓冲，引发强制降仓或复利拖累。
4. **执行摩擦与数据口径陷阱（反面源码案例 `chungderson/PUBLIC-overnight-drift`）**：源码审计显示，该 19★ 公开复现脚本犯了三类极具代表性的工程错误：① 在 `helperMethods.py::getDriftDataFrames` 中把 UTC 时间戳硬编码按夏令时 EDT 换算（`13:30 UTC = 09:30`、`19:30 UTC = 15:30`），导致冬令时 EST 月份实际抓成 `08:30` 盘前与 `14:30` K 线，甚至静默跳过整日数据；② 请求 Alpaca 行情使用 `adjustment="raw"` 未复权价格，把除息日分红错误算成隔夜负收益；③ 名义上研究“Overnight Drift”，实际测的是 Close-to-Open，根本没有测 Boyarchenko 等人定义的 `2:00–3:00 a.m.` 期货窗口。

---

## 5. 摩擦与容量现实

- **每日双边换手是现货与 ETF 的坟墓**：每日收盘买 SPY、次日开盘卖 SPY 每年产生 **504 次单边交易**。哪怕单边隐性摩擦（开盘/收盘集合竞价价差与冲击）仅 **3 bps**，全年摩擦成本即高达 `15.1%`，直接吞没全部隔夜毛收益。2022 年 6 月上市的 NightShares 隔夜主题 ETF（**NSPY** 与 **NIWM**）受执行摩擦、管理费与隔夜跑输三重夹击，成立仅 **14 个月**即清盘退市。
- **零新增换手的正确用法**：对长期多头组合，若想保留隔夜结构敞口而不交双边过路费，更稳妥的方式是**优化既有调仓的日内执行时点**（例如将常规减仓放在开盘后、加仓放在尾盘 MOC），或使用极窄价差的 E-mini 期货（ES/NQ，滑点可压至 `0.5–1 bp/单边`）严格做扣除滑点后的样本外检验。

---

## 失效方式与反面证据

1. **狭义漂移发表后消失（NY Fed 2026）**：`2:00–3:00 a.m.` ET 期货隔夜漂移在 2021–2025 年（1,245 日）已均值归零，证明依赖单一微观结构失衡的时段异象会随流动性结构演进与资金拥挤而失效。
2. **休市期间止损完全失灵（Unhedgable Gap Risk）**：隔夜持有在盘前突发地缘政治、通胀数据或央行决议时完全无法触发常规止损，杠杆账户面临跳空穿仓风险。
3. **跨市场制度反转（中国 A 股 T+1）**：Qiao & Dam (2020) 实证表明，A 股因 T+1 制度锁住当日卖出权限，呈现与美股完全相反的**隔夜负收益、日内正收益**特征；盲目跨市场搬运美股隔夜策略必然亏损。
4. **夏令时/冬令时错位与未复权除息偏差**：如 `chungderson` 反例所示，未做 IANA 时区转换（`America/New_York`）或未对开盘价同步除息复权，足以让隔夜回测结论完全失真。

## 关联卡片

- [Concretum Noise Area 与指数日内动量（IMOM）](concretum-noise-area-intraday-momentum.md)
- [开盘区间突破（ORB）：经典 Crabel 形态与美股个股 RVOL 筛选](opening-range-breakout.md)
- [相关性崩溃与尾部分散失灵](../../05-risk-portfolio/correlation-breakdown-and-diversification.md)
- [短期反转](short-term-reversal.md)
- [横截面动量](cross-sectional-momentum.md)
- [财报公告溢价](earnings-announcement-premium.md)
- [月末效应](turn-of-the-month.md)
- [宏观事件日历（FOMC/CPI/OpEx）](../multi-asset/macro-calendar-fomc-cpi-opex.md)
- [时点数据与公司行为复权](../../03-backtesting-validation/point-in-time-and-corporate-actions.md)
- [滑点拆解与交易成本分析（TCA）](../../04-execution-microstructure/slippage-decomposition-tca.md)
- [市场日内动量：首尾半小时谱系、跨市场分化与纯 OHLCV 前推证伪](../multi-asset/market-intraday-momentum-first-to-last-half-hour.md) · [Prop 交易台日内风控：DLL、追踪回撤规则陷阱与 Flat Overnight 会话门控](../../05-risk-portfolio/intraday-prop-risk-dll-flat-overnight-and-session-gating.md)
