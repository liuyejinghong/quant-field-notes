---
id: ind-smart-money-concepts-fvg-ob
title: "ICT/SMC 量化形式化：FVG 缺口、BOS/CHoCH 与订单块"
domain: 09-indicators-factors
subdomain: price-action
kind: indicator
markets: [crypto-perp, fx, futures, equities]
tags: [smc, fvg, order-block, bos, choch, liquidity-sweep, repainting, amd-pattern, stop-cascade]
evidence: heuristic
sources:
  - "joshyattridge/smart-money-concepts (MIT) — FVG、Swing Highs/Lows、BOS/CHoCH 与 Order Block Python 实现"
  - "cantolab/forever-model (MIT) — 开源 FVG + SMT + OB 复刻实现与作者失效自述"
  - "Inner Circle Trader (ICT) price action taxonomy & quantitative falsification notes"
  - "Osler, C. L. (2003). Currency Orders and Exchange Rate Dynamics: An Explanation for the Predictive Success of Technical Analysis. Journal of Finance, 58(5), 1791-1819."
  - "Osler, C. L. (2005). Stop-Loss Orders and Price Cascades in Currency Markets. Journal of International Money and Finance, 24(2), 219-241."
  - "Brunnermeier, M. K. & Pedersen, L. H. (2005). Predatory Trading. Journal of Finance, 60(4), 1825-1863."
updated: 2026-12-11
summary: "将主观 ICT/SMC 概念（FVG 失衡缺口、BOS/CHoCH 结构破坏、订单块、流动性扫荡、AMD 假突破）转化为可回测规则；核心警告是多数开源波段识别依赖未来 K 线窗口导致重绘，且“扫荡必反转”缺少同业评审支持并遭止损级联证据部分反驳。"
---

# ICT/SMC 量化形式化：FVG 缺口、BOS/CHoCH 与订单块

> **核心判断**：SMC 的经济学本质是**微观流动性失衡与止损扫荡（Liquidity Sweep）** 的几何化表达；但其开源实现（如默认 `swing_length=50` 的波段高低点）普遍包含**事后未来窗口**，直接回测极易产生虚假高胜率。同业评审的订单流证据只支持“挂单在整数关口聚集、止损被击穿后形成正反馈级联”，并不支持“每次扫荡必然反转”。

---

## 1. 核心原语与组合叙事的量化定义

参考 `smart-money-concepts` 库的算法口径，将主观盘面语言映射为严格 OHLC 规则：

| 概念 | 精确数学定义（以多头为例，空头对称） | 市场微观含义 |
|---|---|---|
| **FVG（公允价值缺口）** | $C_{t-1}$ 阳线推进时，满足 $H_{t-2} < L_t$；区间为 $[H_{t-2}, L_t]$，当后续低点跌破 $H_{t-2}$ 时标记为已回补（Mitigated） | 急涨过程中卖方流动性真空区，价格常回踩填补失衡 |
| **Swing High / Low** | $H_t$ 为前后各 $L$ 根 K 线最高点（**注意：含未来 $L$ 根**） | 市场结构锚点与外部流动性集中区 |
| **BOS / CHoCH** | 顺原趋势突破前 Swing High 为 **BOS**（结构延续）；逆原趋势跌破前 Swing Low 为 **CHoCH**（结构反转） | 区分趋势延续与趋势结构切换 |
| **Order Block (OB)** | 引发 BOS/CHoCH 强脉冲前的最后一根反向 K 线（如大涨前最后一根阴线）的 `[Low, High]` 区间 | 机构建仓或空头回补遗留的未成交限价单密集区 |
| **SMT 背离（跨品种背离）** | 高相关资产对（如 ES/NQ、BTC/ETH）相对同一锚点极值出现一破一不破：$(L_t - L_0)(L'_t - L'_0) < 0$ | 企图识别跨相关标的的局部吸筹/派发背离 |
| **AMD（Accumulation → Manipulation → Distribution）** | 吸筹段 = 已因果确认的 Swing High / Swing Low 区间内震荡；Manipulation = 向区间一侧破出的 Liquidity Sweep 随后**反向收回**到区间内（未收回即判失败）；Distribution = 反向的 BOS / CHoCH 确认后的趋势段 | ICT 版“假突破 → 反向趋势”三段叙事；仅作为上方 Swing、BOS / CHoCH 原语与 Liquidity Sweep 的组合命名，不引入独立统计假设 |

---

## 2. 实战用法与去重绘改造

- **FVG 无未来函数特性**：3 根 K 线构成的 FVG 在第 $t$ 根收盘时即可完全确定，**不重绘**；量化中常将其作为“回调入场限价区”或衡量单边动能强度的特征（缺口宽度 / ATR）。
- **Swing / BOS / OB 必须改为因果确认（Causal Confirmation）**：
  - 原版 `smc.swing_highs_lows(ohlc, swing_length=50)` 需等待 $t+50$ 根 K 线才能确认 $t$ 时刻是否为波段高点；
  - 实盘与严谨回测中，**只能在 $t + L$ 时刻**（通常取较小窗口如 $L=3\text{–}5$ 或分形 Fractal）才将 $t$ 标记为“已确认 Swing”，并在 $t + L$ 之后才允许使用该锚点判断 BOS 或生成 Order Block。

```python
# 因果确认的 5-Bar 分形高点（仅在 t 时刻确认 t-2 是否为局部高点，零前视）
is_confirmed_swing_high_at_t_minus_2 = (
    (high.shift(2) > high.shift(4)) & (high.shift(2) > high.shift(3)) &
    (high.shift(2) > high.shift(1)) & (high.shift(2) > high)
)
# FVG 多头缺口（在 t 收盘即时确定，不重绘）
bull_fvg = (low > high.shift(2)) & (close.shift(1) > open.shift(1))
```

- **大周期结构与小周期执行**：若将 SMC 纳入量化框架，通常仅用 4h/1d 级别的已确认未回补 FVG 作为支撑/阻力过滤，在 15m/1h 结合真实订单流（CVD 吸收）触发入场。

---

## 3. 失效方式与反面证据

1. **事后重绘与前视偏差（最大陷阱）**：若直接调用未做因果延迟处理的 SMC 开源库做回测，策略会在波段最高点刚刚形成时就“提前知道”它是未来 50 根的最高点并立刻做空，实盘根本无法复现。
2. **回补即失效的幸存者幻觉**：盘面上肉眼可见的“精准反弹 Order Block”往往经过了事后筛选——那些被直接一穿而过（Invalidated / Breaker）的失败 OB 不会留在图表的视觉焦点里；实证统计单靠无过滤 OB 接针胜率并无显著优势。
3. **流动性扫荡（Liquidity Sweep）误判**：扫过前高后迅速收回看似诱多，但在真实突破行情中同样会先刺穿前高；缺乏订单流确认（如 CVD 吸收或成交量萎缩）时难以区分真突破与假扫荡。
4. **FVG 过高频率与日内 SMT 噪声（来自开源复刻实证）**：任何顺畅的三连 K 线波段几乎都会出现 FVG，模式本身极不稀缺；日内相关性资产（如指数权重股消息、加密单币插针或跨所报价微差）随时制造假 SMT 背离，且多数商业/复刻脚本默认**在图表上直接删除已止损的 OB 与失效 FVG**，仅冻结展示止盈单，制造极具误导性的视觉幸存者偏差。
5. **同业评审证据支持“聚集”，不支持“每次扫荡必反转”**：真实订单流的结论是整数关口聚集加剧级联，与常见零售叙事里的“扫荡后必然反向”部分相反：
   - **Osler（2003，*Journal of Finance*）**：基于一家主要外汇做市银行的客户止盈 / 止损挂单账簿，止盈单聚集在整数关口**上**（负反馈流动性，形成局部支撑阻力与局部反转），而止损单聚集在整数关口**略外侧**（正反馈流动性，一旦被击破就加速同一方向）；
   - **Osler（2005，*Journal of International Money and Finance*）**：聚集的止损单在被击破后触发正反馈的“价格瀑布”，是快速单边行情与厚尾分布的来源之一——把 Manipulation 腿当成必然假突破去反手，等于站在正反馈的对立面；
   - **Brunnermeier & Pedersen（2005，*Journal of Finance*）**：掠夺性交易需要两个前提——一个被迫平仓的困境大额交易者，加上一批与之同向交易的对手方；价格先过度冲击再回补。所以“猎杀止损”要成立必须有订单流 / 强平证据，单看 K 线形态的猜测不构成证据；
   - **两条适用边界**：上述外汇做市商账簿证据**只证明**整数关口的订单聚集与级联机制，**不能**用来验证零售 OB / FVG 规则的有效性；而单场次晒出的盈利截图是未公开试验池的右尾（同一套规则在没回收到位的扫荡上照样亏），要检验就必须把每个场次都算进去，包括从未回收的扫荡。

---

## 关联卡片

- [江恩摆动图（Gann Swing Chart）、HiLo Activator 与波段突破陷阱](gann-swing-chart-and-pivot-breakout.md)
- [平均 K 线 Heikin-Ashi、砖形图 Renko 与回测成交价幻觉](heikin-ashi-and-renko-bars.md)
- [主动买卖差 Delta、累积成交量差 CVD 与背离陷阱](cvd-and-order-flow-delta.md)
- [指标计算的 6 大工程坑](technical-indicator-computation-pitfalls.md)
- [回测十二大陷阱](../03-backtesting-validation/twelve-backtest-pitfalls.md)
- [止损几何学：固定百分比、ATR 止损、时间止损与追踪锁利的收益分布权衡](../05-risk-portfolio/stop-loss-geometry-and-tail-cost.md)
- [加密永续合约强平瀑布与去杠杆后流动性反弹](../02-strategies/crypto/crypto-liquidation-cascade-reversal.md)
- [日本蜡烛图形态：跨市场同行评审实证、TA-Lib 源码陷阱与连续 OHLC 重构](japanese-candlestick-patterns-empirical-and-engineering.md)
- [缠论形式化审计：六级递归状态机、确认滞后重绘与开源实现对照](chan-theory-formalization-and-repainting-audit.md)
- [威科夫方法论的量化形式化：三大定律、无前视事件与 Phase 标签隔离](wyckoff-methodology-quantitative-formalization.md)
