---
id: strat-overnight-vs-intraday
title: "隔夜收益与日内收益"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, overnight, vs, intraday, microstructure, auction, clienteles]
evidence: peer-reviewed
sources:
  - "Lou, D., Polk, C. & Skouras, S. (2019). *A Tug of War: Overnight Versus Intraday Expected Returns.* Journal of Financial Economics, 134(1), 192–213."
  - "Kelly, B. & Clark, S. P. (2011). *Returns in Trading Versus Non-Trading Hours: The Difference Is Day and Night.* Journal of Asset Management, 12(2), 132–145."
  - "Boyarchenko, N., Larsen, L. C. & Whelan, P. (2023). *The Overnight Drift.* Federal Reserve Bank of New York Staff Report / Journal of Financial Economics."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "将日收益率拆解为隔夜（收盘至次日开盘）与日内（开盘至收盘）两段，揭示了标普指数长期超额收益几乎全由隔夜贡献与“投资者群体拔河”机制；更适合作为因子诊断与执行择时工具，直接日频往返交易极易被双边集合竞价摩擦击穿。"
---

# 隔夜收益与日内收益

> **核心判断**：美股及多数发达股市近三十年来超过 80%–100% 的累计股指超额收益产生于**隔夜休市时段**（前收盘至次日开盘），而日内交易时段长期近似零收益甚至微负；但在每日两次往返交易的高换手下，该现象的核心价值不是机械“买隔夜卖日内”，而是**横截面因子时段归因（Tug-of-War）** 与**降低执行滑点的择时滤网**。

| 维度 | 机构实务画像 |
|---|---|
| 难度与定位 | 🟡 实证结构研究 / 🔴 实盘变现高门槛（更常作为多因子拆解特征与执行优化视角） |
| 核心观察 | 大盘指数隔夜收益显著为正且波动低于日内；高散户关注度个股呈“隔夜涨、日内跌”强烈负相关 |
| 理论机制 | 投资者群体交易时段分离（散户开盘情绪单 vs 机构收盘调仓与做市商隔夜库存风险补偿） |
| 实盘瓶颈 | 每日 2 次进出（年化单边换手约 500 倍），开盘集合竞价宽价差与 ETF 实盘追踪失败 |

## 核心机制与经济逻辑

Lou, Polk & Skouras (2019) 与 Boyarchenko et al. (2023) 的实证揭示了传统“收盘到收盘（Close-to-Close）”日频研究长期掩盖的微观结构断层：

1. **投资者群体拔河（Clientele Tug of War）**：不同类型的市场参与者集中在一天中的不同时间窗口交易。个人投资者在盘后阅读新闻并集中提交开盘市价单（MOO），推高热门股开盘价；而机构投资者（公募、量化、做市商）主要在盘中尤其是尾盘集合竞价（MOC）提供流动性并修正错误定价。结果是：**动量等因子收益几乎全部发生在隔夜，而反转、价值、盈利等基本面因子收益高度集中在日内**，两股力量在隔夜与日内持续反向拉锯。
2. **做市商隔夜库存与不可交易跳空补偿（Overnight Inventory Risk）**：美股休市期间（包含欧亚盘宏观数据、盘后财报与央行讲话），股票现货流动性急剧下降，流动性提供者与期货做市商在欧洲开盘前后（美东凌晨 2:00–4:00）消化隔夜风险，要求显著正的风险溢价。
3. **日内噪声与卖压结构**：日内时段承载了绝大部分日内波动率（约占总方差的 65%–75%），却往往未获得相应风险补偿，使得日内夏普远低于隔夜夏普。

## 精确信号与数学定义

对交易日 $t$，记含分红与拆股调整后的开盘价为 $O_t$、收盘价为 $C_t$（严禁使用未正确调整除息日的粗糙免费数据）。将日度总收益 $r_t^{\text{cc}}$ 精确分解为**隔夜收益** $r_t^{\text{on}}$ 与**日内收益** $r_t^{\text{id}}$：

$$r_t^{\text{on}} = \frac{O_t}{C_{t-1}} - 1, \qquad r_t^{\text{id}} = \frac{C_t}{O_t} - 1, \qquad 1 + r_t^{\text{cc}} = \left(1 + r_t^{\text{on}}\right)\left(1 + r_t^{\text{id}}\right)$$

### 两种机构级用法：时间序列 vs 横截面拔河因子

| 策略维度 | 纯指数隔夜持有（SPY / ES） | 横截面隔夜-日内动量/情绪因子（Lou et al. / Akbas et al.） | 实务要点 |
|---|---|---|---|
| 核心信号 | 每日 MOC 买入、次日 MOO 卖出（仅暴露隔夜风险） | 统计过去 20–60 日个股隔夜收益与日内收益的**持久化差异**（Tug-of-War 强度）：$S_i = \bar{r}_i^{\text{on}} - \bar{r}_i^{\text{id}}$ | 个股上“过去隔夜持续强、日内持续弱”代表散户持续拉升、机构盘中持续派发 |
| 预期收益方向 | 指数层面长期做多隔夜溢价 | 短期（1 月内）隔夜高溢价股往往**日内继续下跌**（机构持续套利），跨月维度呈现强持续性 | **按周或按月调仓**，避免每日双边 500 倍换手 |
| 中性化与风控 | 无行业中性，直接暴露隔夜宏观跳空尾部 | 美元中性 + 行业中性 + 剔除财报公告夜（财报夜由事件波动主导） | 剥离标普指数整体隔夜 Beta，专注横截面群体错配 |
| 适用执行工具 | E-mini S&P 500 期货（ES，23 小时交易、极窄价差） | 流动性大盘股组合，在收盘 MOC 调仓降低开盘滑点 | 个股直接做日频“隔夜买/日内卖”几乎必被成本消灭 |

```python
# 精确处理除息日的隔夜/日内拆分与横截面 Tug-of-War 特征计算
def overnight_intraday_split(raw_open, raw_close, adj_close):
    # 使用调整因子比例还原复权开盘价，避免除息日把分红错算进隔夜跳空下跌
    adj_factor = adj_close / raw_close
    adj_open = raw_open * adj_factor
    r_overnight = adj_open / adj_close.shift(1) - 1.0
    r_intraday = adj_close / adj_open - 1.0
    # 过去 21 日隔夜均值减日内均值（衡量散户开盘追价 vs 机构盘中派发分歧）
    tug_of_war_21d = r_overnight.rolling(21).mean() - r_intraday.rolling(21).mean()
    return r_overnight, r_intraday, tug_of_war_21d
```

## 摩擦与容量现实

- **每日双边换手是散户与 ETF 产品的坟墓**：如果每天收盘买 SPY、次日开盘卖 SPY，一年 252 个交易日即产生 **504 次单边交易**。哪怕单边隐性摩擦（开盘/收盘集合竞价滑点、价差与冲击）仅为 **3 bps**，全年成本即高达 $504 \times 0.03\% \approx 15.1\%$，瞬间吞噬全部约 8%–10% 的隔夜毛年化收益！2022–2023 年在美股上市的隔夜主题 ETF（如 NSPY、NQQQ）正是因为执行滑点、管理费（55 bps）与 2022–2023 年隔夜表现转弱，在成立不到两年内即宣布清盘退市。
- **数据复权误差导致伪隔夜负收益**：许多免费行情源仅对 `Adj Close` 做分红后复权而未同步调整 `Open`。在除息日（Ex-Dividend Date），股价开盘自然向下除息，未复权 `Open` 相对前一日 `Close` 会被系统性错算为一次虚假的隔夜亏损；必须用当日 `Adj Close / Raw Close` 反算复权开盘价。
- **期货 vs 现货执行差异**：机构若确实需要捕捉指数级隔夜漂移，通常使用 E-mini 股指期货（ES/NQ，滑点可压至 0.5–1 bp/单边且享 60/40 税收优惠），或通过调整常规多头组合的再平衡时点（例如将减仓安排在开盘、加仓安排在尾盘）来**零新增换手**地顺带收割隔夜溢价。

## 失效方式与反面证据

1. **隔夜 ETF 实盘折戟与样本外失效（2022–2024 实证）**：随着“隔夜收益占标普 100%”在 2019–2022 年成为网红策略并引发多只主题 ETF（NightShares NSPY/NIWM）入场，2022–2023 年美股出现显著的**隔夜跑输日内**反转（高通胀 CPI 数据、欧亚盘地缘冲击与债市抛售频发于盘前，导致隔夜连续跳空低开而日内逢低买盘拉升），直接击垮单纯押注隔夜多头的商业化产品。
2. **极端尾部跳空风险与止损完全失灵（Unhedgable Gap Risk）**：隔夜持有最大隐患是在休市期间完全无法止损。诸如 2020 年 3 月熔断前夜、2022 年 9 月 CPI 爆表、2024 年 8 月日元套息平仓冲击等重大宏观黑天鹅，价格直接在盘前跳空 $-4\%$ 至 $-10\%$，隔夜多头全额承接跳空缺口，杠杆账户甚至直接穿仓。
3. **跨市场结构反向（中国 A 股与部分新兴市场）**：A 股由于实行 **T+1 制度**（当日买入无法当日卖出），机构与游资为规避不可卖出的日内锁仓风险，在开盘与隔夜呈现显著的**隔夜负收益、日内正收益**特征（Qiao & Dam, 2020），与美股完全相反；盲目把美股隔夜结论套用到 T+1 市场会得到完全反向的亏损结果。
4. **开盘集合竞价流动性薄与成交价偏差**：个股开盘第一分钟买卖价差通常是午盘的 3–5 倍；回测若默认以官方开盘竞价价（Official Open）无冲击全额成交，在中大资金规模下会严重低估真实市场冲击。

## 原始研究与文献

- Lou, D., Polk, C. & Skouras, S. (2019). *A Tug of War: Overnight Versus Intraday Expected Returns.* Journal of Financial Economics, 134(1), 192–213.
- Kelly, B. & Clark, S. P. (2011). *Returns in Trading Versus Non-Trading Hours: The Difference Is Day and Night.* Journal of Asset Management, 12(2), 132–145.
- Boyarchenko, N., Larsen, L. C. & Whelan, P. (2023). *The Overnight Drift.* Federal Reserve Bank of New York Staff Report No. 917.
- Qiao, K. & Dam, L. (2020). *The Overnight Return Puzzle and the "T+1" Trading Rule in Chinese Stock Markets.* Journal of Financial Markets, 50, 100534.

## 关联卡片

[开盘区间突破（ORB）](opening-range-breakout.md) · [短期反转](short-term-reversal.md) · [横截面动量](cross-sectional-momentum.md) · [财报公告溢价](earnings-announcement-premium.md) · [月末效应](turn-of-the-month.md) · [宏观事件日历（FOMC/CPI/OpEx）](../multi-asset/macro-calendar-fomc-cpi-opex.md) · [时点数据与公司行为复权](../../03-backtesting-validation/point-in-time-and-corporate-actions.md) · [滑点拆解与交易成本分析（TCA）](../../04-execution-microstructure/slippage-decomposition-tca.md)
