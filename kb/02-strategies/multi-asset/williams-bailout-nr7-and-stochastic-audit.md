---
id: strat-williams-bailout-nr7-and-stochastic-audit
title: "经典短线形态一手审计：Williams Smash/Oops/Bailout、Crabel NR7 衰减与快慢随机共振空白"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [futures, equities, crypto-perp, multi-asset]
tags: [larry-williams, bailout-exit, nr7, opening-range-breakout, toby-crabel, stochastic, vcp, empirical-audit]
evidence: practitioner
sources:
  - "Williams, L. R. (1999/2011), Long-Term Secrets to Short-Term Trading, John Wiley & Sons (1st ed. ISBN 0-471-29722-4; 2nd ed. ISBN 978-0-470-91573-8, DOI: 10.1002/9781119200789, TOC verified; ch.7/ch.11 prose not opened)"
  - "Connors, L. & Alvarez, C. (2008), Short Term Trading Strategies That Work, TradingMarkets (ISBN 978-0-9819239-0-1, bibliographic verification only)"
  - "Crabel, T. (1990), Day Trading with Short Term Price Patterns and Opening Range Breakout, Traders Press (ISBN 0-934380-17-1); Substack (2026-08-31) Opening Range Breakout: A Century of Evidence (draft, 84 futures 1923–2025, pre-cost) & The Book of Essential Patterns Part 2 (1,4/1,7 BNR naming)"
  - "Holmberg, U., Lönnbark, C. & Lundström, C. (2013), Assessing the profitability of intraday opening range breakout strategies, Finance Research Letters, DOI: 10.1016/j.frl.2012.09.001 (abstract-only)"
  - "Lane, G. C. (1984-05), Lane's Stochastics, TASC V.2(3):87–90 (index) & Schade, G. A. (2011-05), The Origins of the Stochastic Oscillator, CMT Technically Speaking (full text)"
  - "Tharavanij, P., Siraprapasiri, V. & Rajchamaha, K. (2015), Performance of technical trading rules: evidence from Southeast Asian stock markets, SpringerPlus 4:552, DOI: 10.1186/s40064-015-1334-7 (PMC4583561, single-timeframe rules)"
  - "Bollinger, J. (2001), Bollinger on Bollinger Bands, McGraw Hill (ch.15 TOC verified) & Minervini, M. (2013), Trade Like a Stock Market Wizard (bibliographic)"
  - "Jegadeesh, N. (1990), JF 45(3):881–898; Lehmann, B. N. (1990), QJE 105(1):1–28; George & Hwang (2004), JF 59(5):2145–2176; Lo–Mamaysky–Wang (2000), JF 55(4):1705–1765; Marshall–Young–Rose (2006), JBF 30(8):2303–2323; Marshall–Cahan–Cahan (2008), JEF 15(2):199–210 (all abstract-level)"
updated: 2026-12-28
summary: "一手核验三类热门短线形态：分清 Williams 第 2 版 Smash Day/Oops/Bailout（无同行评审回测）；梳理 Crabel NR7 机械记号与 1923–2025 无条件 ORB 毛夏普衰减（2010s 降至 0.91）；证实快慢随机共振未获同行评审证成。"
---

# 经典短线形态一手审计：Williams Smash/Oops/Bailout、Crabel NR7 衰减与快慢随机共振空白

> **核心判断**：坊间流传的“高胜率经典绝招”在剥离二次口播与回测改编后，普遍暴露同一事实——**书目和概念真实存在，但缺乏“固定无自由度规则 + 扣全成本 + 样本外”的同行评审正证**。在接入任何研究池前，应严格区分 **纯机械零自由度特征（如 `NR7`）** 与 **看图事后选点（如主观 `VCP` / 口播改版出场）**。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中阶（证据审计与去魅） | 日内至数日 | 股指/商品期货、股票、加密永续（迁移须重验） |

---

## 1. Larry Williams：`Smash Day` / `Oops!` / `Bailout Exit`（原书目录核验）

依据《Long-Term Secrets to Short-Term Trading》第 2 版（2011/2012 Wiley, DOI `10.1002/9781119200789`）已核验目录，“外包线反转”“Smash Day”与“Oops!”并非同一个名字：

- **第 7 章 `Patterns to Profit`（第 2 版 p.125）**：分列 `My Smash Day Patterns`（p.132）、`How to Use Smash Day Patterns`（p.136）、`Oops! This Is Not a Mistake`（p.145）、`S&P Oops! Trading`（p.151），**目录中无 `Outside Key Reversal` 标题**。
- **第 11 章 `When to Get Out of Your Trades`（第 2 版 p.195；第 1 版 p.157）**：二手转述称 **Bailout / First Profitable Opening（FPO）** 为“设美元止损 + 在**第一笔盈利的开盘**离场 + 反向信号反手”（部分视频常偷换为“盈利收盘”；两版原书具体操作句未核对正文）。
- **风险结构与证据空白**：高胜率 + 宽止损 + 微利开盘离场天然呈现**负偏度**（亏损拖到美元止损、盈利早早截断）。截至 2026 年底，**尚无同行评审研究针对 Smash Day / Oops / FPO 在 ES/NQ/SPY/期货/加密上报告扣费后样本外衰减或与趋势策略的相关系数**。
- **邻近对照区分**：Connors & Alvarez（2008, *Short Term Trading Strategies That Work*）常被二手并列讨论，但其公开代表规则（如 `RSI(2)` 低于阈值买入、收复 `5` 日均线卖出）并非 FPO 出场，不可混作同一策略证据。

---

## 2. Toby Crabel 波动收缩（`NR4` / `NR7`）与 ORB 毛夏普衰减

1. **机械定义与年份区分**：`Crabel (1990)` 经典书目页为 Traders Press 1990（ISBN `0-934380-17-1`；作者 2026 年 Substack 文章《The Book of Essential Patterns》Part 2 自称 “the 1989 book”，将 `NR4` / `NR7` 改记为 **`1,4 BNR` / `1,7 BNR`**，即单根区间相对比较窗最窄）。`NR7` 只依赖 `H/L` 与固定 7 日窗口，**不含选点主观自由度**；但 `1990` 年原书表未核验正文。
2. **103 年无条件 ORB 毛夏普衰减（非 NR7 增量！）**：Crabel（2026-08-31 Substack 草稿，84 个期货日线 `1923-01` 至 `2025-07-04`，无止损、次日开盘出场、**不含佣金与滑点**）报告：
   - 全样本**流夏普 `1.40`**，`103` 年中有 `22` 年年度夏普为负；
   - **年度平均夏普显著衰减**：1970s–1990s 处于 `6` 以上高位，**2000s 降至 `2.92`，2010s 进一步降至 `0.91`**。
   - *边界提示*：该数据属**无条件开盘区间突破（ORB）的扣费前毛结果**，安静日过滤（NR7）相对基线的增量位于付费墙后未核验；`Holmberg, Lönnbark & Lundström (2013, FRL)` 亦仅核验原油期货（1983–2011）ORB 摘要为正，并未对照 NR7 与随机突破。
3. **三类波动收缩工具的自由度阶梯**：

| 工具 | 核心输入 | 事前机械化程度 | 公开同行评审证据现状 |
| :--- | :--- | :---: | :--- |
| **`NR7` / `1,7 BNR`** | 仅 `high - low` 7 日最小 | **高（零自由度）** | 原书表未核；无同行评审对照无条件突破的扣费净增量 |
| **Bollinger Squeeze**（Bollinger 2001 ch.15） | 布林带宽度 / 相对通道 | 中（含均线与倍数参数） | 书目有专章；独立跨资产扣费正证薄弱 |
| **Minervini VCP**（2013） | 基地回撤递减 + 缩量 + 枢轴 | **低（看图自由度高）** | 无固定参数事前规则的同行评审样本外检验（参见 [窄止损波段定仓卡](../../05-risk-portfolio/narrow-stop-swing-sizing-and-post-windfall-deceleration.md)） |

### 2.1 低均线乖离（ATR/ADR 标准化）+ 窄幅/孕线组合突破：文献空白声明

截至 2026 年底，公开同行评审文献中**尚无针对“价格距均线距离 ÷ ATR/ADR（低乖离/贴近均线）叠加 `NR7 / Inside Day`”组合突破的假突破率降幅与盈亏比大样本实证**（美股、期货、加密均缺）。邻近经典论文（均为摘要级）均未覆盖该组合，引用时严禁张冠李戴：`Jegadeesh (1990, JF)` 与 `Lehmann (1990, QJE)`（非 *JF*）研究的是月/周频反转；`George & Hwang (2004, JF)` 研究的是月频 52 周高点接近度；`Lo, Mamaysky & Wang (2000, JF)` 识别几何形态而不含 `NR7`；`Marshall, Young & Rose (2006, JBF)` 检验道指蜡烛图（bootstrap 后无价值）；`Marshall, Cahan & Cahan (2008, JEF)`（注意刊年为 **2008** 而非 2006）检验 SPDR `7,846` 个日内规则规格（双重 bootstrap 与数据窥探调整后无一显著盈利）。

---

## 3. 多周期快慢随机震荡共振（Stochastic Pullback）：未证成

- **指标史核验**：`Schade (2011-05, CMT Technically Speaking 全文)`（梳理自 `Lane 1984-05, TASC V.2:3:87–90`）确认 Lane 教授的是快随机 `%K/%D`，慢随机是 1978 年后才逐渐普及的二次平滑变体，原典并无“慢速高位锁定强趋势 + 快速超卖回踩”的跨周期共振统计。
- **单周期实证反证**：`Tharavanij, Siraprapasiri & Rajchamaha (2015, SpringerPlus 4:552)` 在 5 个东南亚股指（2000–2013）检验**单周期**随机规则（`%K < 20 / > 80` 或交叉），**扣交易成本后多数规则无净收益（仅泰国例外）**。
- **结论**：多周期快慢随机共振目前**无同行评审跨周期实证支持，属未证成**。

---

## 4. 失效方式与反面证据

1. **混淆原著与二手回测改编**：将油管口播的“收盘离场 / 多重主观过滤 / 特定牛市胜率”当成 Larry Williams 或 Crabel 的原始结论，会导致严重过拟合与参数幻觉。
2. **24/7 强趋势与跳空穿损**：`Bailout / FPO` 常被二手转述为高胜率出场，但若搬到 24/7 单边暴力趋势加密品种上，宽止损/硬扛亏损可能被连续击穿。
3. **无成本毛夏普高估现实 edge**：连 Crabel 本人 84 期货无条件 ORB 的年平均毛夏普都在 2010s 降至 `0.91`，计入真实滑点与佣金后边缘更薄。

---

## 关联卡片

- [抛物线暴涨衰竭做空策略与逼空风控红线](../equities/parabolic-short-exhaustion.md)
- [开盘区间突破 ORB](../equities/opening-range-breakout.md)
- [短周期 CTA（STTI）与反趋势谱系](short-term-cta-stti-and-counter-trend.md)
- [布林带带宽、肯特纳通道与波动率挤压 Squeeze](../../09-indicators-factors/bollinger-and-keltner-squeeze.md)
- [低胜率高盈亏比窄止损波段定仓与“大赚后主动减速”风控](../../05-risk-portfolio/narrow-stop-swing-sizing-and-post-windfall-deceleration.md)
