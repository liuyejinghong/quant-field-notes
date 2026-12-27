---
id: ind-tradingview-top-scripts-source-audit
title: "TradingView 头部开源指标源码级审计：Lorentzian / SMC / Squeeze / UT Bot / WaveTrend 与 PineCoders 无重绘原语"
domain: 09-indicators-factors
subdomain: pitfalls
kind: pitfall
markets: [equities, futures, crypto-perp, crypto-spot, fx]
tags: [tradingview, pine-script, source-audit, repainting, lorentzian, smc, squeeze-momentum, ut-bot, wavetrend, pinecoders]
evidence: empirical
sources:
  - "jdehorty, Machine Learning: Lorentzian Classification v2 (artificial-intelligence-edge/lorentzian-classification@fe3cb42, ports/pinescript/lorentzian-classification-v2.pine [Pine v6] & ports/pinescript/libraries/KernelFunctions.pine [Pine v5])"
  - "LuxAlgo, Smart Money Concepts (RouZuoMong2003/SmartMoneyConcepts-LuxAlgo/SmartMoneyConcepts_LuxAlgo.pine)"
  - "LazyBear, Squeeze Momentum Indicator [SQZMOM_LB] (TradingView 2014-07-04 & Pastebin UCpcX8d7 2014-09-29 fix) & WaveTrend Oscillator [WT_LB] (TradingView 2KE8wTuF, 2014-05-27)"
  - "Lambert, D. R. (1980), Commodity Channel Index: Tool for Trading Cyclic Trends, Commodities Magazine (0.015 scaling constant origin)"
  - "QuantNomad / HPotter, UT Bot Alerts (TradingView 2020-02-08, Pine v4 original; third-party v5 mirror turnupdigital/riskmanager adds barstate.isconfirmed; geraked/tradingview strategies/LRCUTB.pine MIT)"
  - "VuManChu Cipher B + Divergences (TradingView Msm4SjwI; fmzquant/strategies mirror)"
  - "AlgoAlpha, Smart Money Fakeout Detector & Liquidation Exploits (TradingView Rt19FSDQ / cAkHfnXI, description-level audit)"
  - "PineCoders, FAQ & Code / Non-Repainting request.security Pattern (pinecoders.com/faq_and_code) & Digital Signal Processing in Pine Script by Alex Grover (pinecoders/pinecoders.github.io techniques/dsp)"
updated: 2026-12-25
summary: "逐行审计 7 类 TradingView 头部开源指标的真实 Pine Script 源码（重绘/前视/删失效块/隐藏 Bug/数学本质与风控缺失），澄清 Lorentzian 伪 k-NN 与因果核误传，并沉淀 PineCoders 无重绘多周期对齐与 FIR/IIR 数字滤波工程原语。"
---

# TradingView 头部开源指标源码级审计：Lorentzian / SMC / Squeeze / UT Bot / WaveTrend 与 PineCoders 无重绘原语

> **核心判断**：社区高赞指标之所以看起来“神准”，往往不是算法领先，而是**幸存者擦除（删失效块）**、**多周期 `lookahead_on` 混写**、**Heikin-Ashi 合成 K 线幻觉**或**名称与源码不符的经典指标换皮**。本卡以公开可核验 Pine Script 源码为准，逐项记录精确行号级缺陷与真正值得保留的工程原语（不重复 `ind-kernel-regression-and-knn-indicators` 与 `sys-pine-script-v6` 已详述的原理）。

---

## 1. 头部开源脚本源码级 4 维审计总表

| 脚本（作者 / 核验口径） | ① 前视 / 重绘 / 删失效块 | ② 真实数学骨架（是否换皮） | ③ 风控闭环 | ④ 源码级实锤缺陷与实证边界 |
| :--- | :--- | :--- | :--- | :--- |
| **Lorentzian Classification v2**（jdehorty，**源码 `@fe3cb42` L299–407 & `ports/pinescript/libraries/KernelFunctions.pine` L14–41**） | 核函数为**单侧因果**（`y = _src[i]`），收盘后不重绘；但历史集合受 `last_bar_index` 漂移影响 | 近似近邻启发式 + 有理二次/高斯核加权均线 | 仅“Early Signal Flip”，无仓位/资金管理 | ① **伪 k-NN**：L402 用 `if d >= lastDistance and i % 4 != 0` 贪心留更“远”点，L407 取 `distances[round(k*3/4)]`（注释 L385 却写 lower 25%，且未排序）；② **L299/L397 静默停摆**：默认 `includeFullHistory=false` 且 `last_bar_index >= 4000` 时 `startIndex >= 2000 > sizeLoop = 1999`，循环 0 次执行；③ **L335 标签反向**：`src[4] < src[0]` 记 `short`（实为均值回归标签）；④ `KernelFunctions`（Pine v5）里 `array.size(array.from(_src))` 恒为 1，滑窗固定为 `startAtBar + 2`（默认 `27` 根） |
| **Smart Money Concepts**（LuxAlgo，**源码 L481–667**） | **严重**：L635 在 `request.security(..., lookahead = barmerge.lookahead_on)` 内混入当根未收盘 **`[high[0], low[0], time[0]]`**；L481/L625 删除失效 OB/FVG | `ta.pivothigh/low` 滞后结构 + 3 根 K 线缺口 + 高低点水平线 | **无**（纯画图/警报，无止损与仓位） | ① L500 `orderBlocks.remove(index)` 与 L630 `fairValueGaps.remove(index)` 擦除被击穿区块，制造严重历史视觉幸存者偏差（且正向 `for` 循环中 `remove` 存在索引跳删风险）；② L637 `barDeltaPercent = (lastClose - lastOpen) / (lastOpen * 100)` 误把 `100` 放分母（因 L639 阈值同式缩放才勉强自洽） |
| **Squeeze Momentum**（LazyBear，`SQZMOM_LB`，**2014 源码**） | 严格因果、无重绘 | `BB ⊂ KC` 波动压缩开关 + `linreg(close - avg(DonchianMid, SMA), n, 0)` | **无**（原版仅柱状图与十字灯） | **经典历史 Bug**：2014-07 原帖错写 `dev = multKC * stdev(source, length)`（布林带乘数被锁死为 **`1.5σ`** 而非 `2.0σ`），作者 2014-09-29 才在 Pastebin 修复并在说明区提示，但**原贴内嵌源码未同步**；高度依赖波动体制切换，震荡末期假释放多 |
| **UT Bot Alerts**（QuantNomad / HPotter，**Pine v4 原版**） | v4 原版缺 `barstate.isconfirmed` 盘中反复闪烁（第三方 v5 改版才补加）；HA 开关易误用合成价 | 单变量 **ATR 棘轮追踪止损翻向**（`src ± a × ATR(c)`，默认 `a=1, c=10`） | 仅反手线，无仓位/滑点/资金风控 | 与 SuperTrend / Chandelier 同源；低倍数 `a=1` 在震荡市高频锯齿磨损。开源策略 `geraked/LRCUTB.pine` 头注释自述 *`"the inversion of the strategy works better! :D"`*（反做更佳） |
| **WaveTrend `[WT_LB]`**（LazyBear，**2014-05-27 源码**） | 严格因果、无重绘 | **EMA 版双平滑 CCI**：`esa=ema(hlc3,n1)`，`ci=(hlc3-esa)/(0.015*d)`，`ema(ci,n2)` + `sma(wt1,4)` | **无**（超买超卖交叉提示） | 常数 `0.015` 照搬 Lambert (1980) CCI 缩放；与 RSI/CCI/Stoch 高度共线，单边强趋势中长期钝化超买/超卖导致逆势连亏 |
| **VuManChu Cipher B**（Market Cipher B 仿品，**Pine v4 源码**） | 严格因果，但多周期调用未统一 `lookahead`/确认态 | 拼装 `WaveTrend` + 改名 `f_rsimfi` + `RSI` | **无**（自带默认回测器无止损且全仓） | **名不副实实锤**：`f_rsimfi` 实为 `sma(((close - open) / (high - low)) * 150, 60) - 2.5`——**完全没调用 `volume`，也没算 RSI**（仅是 60 周期 K 线实体占比均值，`high == low` 有除零风险）；另 `rsiOversold`/`rsiOverbought` 的 `minval`/`maxval` 参数写反 |
| **Smart Money Fakeout / Liquidation Exploits**（AlgoAlpha，**公开说明核验，未拉逐行源码**） | 依赖 `confirmed pivot`（滞后确认）+ 次级 K 线估算 | `Fakeout Detector` 用长影线筛选 + 低周期涨跌占比估算“被套买卖量”气泡；`Liquidation Exploits` 为枢轴流动性位 + 影线扫荡（无成交量/爆仓量估算） | 仅经验对向枢轴虚线 TP，无仓位与资金风控 | 在无真实逐笔 aggressor 数据的现货/CFD 图表上，用低周期 OHLC 方向代理估算的“被套成交量”无法区分真实主动吃单、撤单与跨所对冲，属强视觉隐喻包装 |

> **核验边界说明**：上表前 6 项均已拉取公开 Pine Script 源码逐行核验；AlgoAlpha 两项脚本因未找到公开 GitHub 镜像，仅基于 TradingView 官方脚本说明页核验机制与数据口径，不作行号级断言。

---

## 2. 值得保留的严肃开源工程与数学原语（PineCoders）

相比网红箭头脚本，TradingView 社区真正具长期工程复用价值的是 **PineCoders 官方沉淀范式**（`pinecoders.com/faq_and_code` 与 `pinecoders/pinecoders.github.io/techniques/dsp`）：

1. **严格无重绘多周期对齐模板（`f_security`）**：
   - 将高周期未收盘与已收盘语义显式分离——历史 K 线取 `[0]` 后整体外移 `[1]`，实时 K 线取高周期 `[1]` 外移 `[0]`：

```pinescript
// PineCoders 经典无重绘封装（对照 Pine v4+ 语义；禁在 lookahead_on 下混入 [0] 极值）
f_security(_sym, _res, _src, _rep) =>
    request.security(_sym, _res, _src[not _rep and barstate.isrealtime ? 1 : 0])[
        _rep or barstate.isrealtime ? 0 : 1
    ]
```

   - **底线规则**：在任何 `lookahead = barmerge.lookahead_on` 调用中，元组内**绝不能混入当根未收盘极值**（`high[0]` / `low[0]` / `close[0]`），必须统一 `[1]` 或改用 `f_security(..., false)`。
2. **信号处理与流式滤波原语（Alex Grover, PineCoders `techniques/dsp`）**：
   - 系统给出 **Gaussian FIR / Windowed Sinc FIR / Butterworth IIR / Gaussian IIR** 与 **Rolling Signal-to-Noise Ratio（滚动信噪比）/ Rolling Noise Factor（滚动噪声因子）** 的因果离散实现；
   - **互补定位**：与 `ind-ehlers-dsp-filters-and-cycles`（SuperSmoother / Roofing Filter）及 `sys-pine-script-v6-computation-and-drawing-specification` 互补——这些原语不生成“买卖神箭”，而是提供可做频率响应与阶跃过冲测试的基础算子。

---

## 3. 失效方式与反面证据

1. **将可视化组件误当可执行策略**：上述头部脚本大多属 `indicator` 而非含滑点/手续费/止损/仓位预算的 `strategy`，把其“绿点/红点/订单块”截图当回测收益等于完全忽略执行成本与未成交路径。
2. **静态源码审计的盲区**：源码无 `lookahead_on` 或无删块并不保证策略具备正期望；严格因果的 `WaveTrend`、`SQZMOM_LB` 与因果 `KernelFunctions` 同样会在样本外扣费后因震荡磨损或共线性失效。
3. **跨市场代理数据失真**：无真实盘口/强平流的品种（如多数外汇 CFD 与现货图表）无法计算真实被套筹码或爆仓金额，任何“流动性气泡”都只是 OHLC/Tick Volume 视觉映射。

---

## 关联卡片

- [核回归（Nadaraya-Watson）与在线 k-NN（Lorentzian）指标的原理与重绘/过拟合陷阱](kernel-regression-and-knn-indicators.md)
- [高发网红与伪科学指标避雷审计：ZigZag、TD 九转、谐波形态、零延迟均线与枢轴点实证边界](retail-trap-indicators-audit-zigzag-td-harmonics.md)
- [ICT/SMC 量化形式化：FVG、PD Array、Killzone 与重绘审计](smart-money-concepts-fvg-ob.md)
- [布林带带宽、肯特纳通道与波动率挤压 Squeeze](bollinger-and-keltner-squeeze.md)
- [John Ehlers 数字信号处理滤波：SuperSmoother、Roofing Filter 与 MAMA/FAMA](ehlers-dsp-filters-and-cycles.md)
- [Pine Script v6 计算语义与无重绘绘图上限规范](../06-research-systems/pine-script-v6-computation-and-drawing-specification.md)
- [TradingView Pine Script 回测真实度陷阱：Broker Emulator 4 路径启发式、request.security 重绘矩阵与合成 K 线成交幻觉](../03-backtesting-validation/tradingview-pinescript-backtest-and-repaint-pitfalls.md)
