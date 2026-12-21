---
id: strat-post-earnings-drift
title: "财报公布后漂移（PEAD）"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, post, earnings, drift, pead, sue, underreaction, event-driven]
evidence: peer-reviewed
sources:
  - "Bernard, V. L. & Thomas, J. K. (1989). *Post-Earnings-Announcement Drift: Delayed Price Response or Risk Premium?* Journal of Accounting Research, 27(Suppl.)."
  - "Livnat, J. & Mendenhall, R. R. (2006). *Comparing the Post-Earnings Announcement Drift for Surprises Calculated from Analyst and Time Series Forecasts.* Journal of Accounting Research, 44(1)."
  - "Martineau, C. (2022). *Rest in Peace Post-Earnings Announcement Drift.* Critical Finance Review, 11(3–4)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-21
summary: "盈余超预期后的价格漂移源于投资者对季度盈余自相关的反应不足与有限注意力，但现代美股大盘股漂移已基本在公告当日消化完毕，残余 Alpha 高度集中于中小盘、高交易摩擦与营收/指引复合意外。"
---

# 财报公布后漂移（PEAD）

> **核心判断**：PEAD 曾被 Fama 称为“所有异象之母”，但 Martineau（2022）的最新实证已明确宣告**大盘股传统 EPS 意外漂移基本终结**（价格在公告后几分钟至 1 个交易日内完成重估）；当前可交易的 PEAD 仅残存于中小盘低覆盖标的、财报扎堆日注意力受限窗口，以及叠加营收意外（SURGE）与业绩指引上修的复合事件信号。

| 难度 | 持有周期 | 市场 | 典型换手与容量 |
|---|---|---|---|
| 🟡 中级至 🔴 高级（时间戳与预期数据极易踩坑） | 公告后 1 日至 60 个交易日（现代有效窗口缩短至 10–30 日） | 全球股票（中小盘及新兴市场残余漂移更显著） | 高换手（单边年化 300%–600%）、受中小盘流动性约束 |

## 核心机制与经济逻辑

Ball & Brown（1968）最早观察到盈余公布后的持续同向收益，Bernard & Thomas（1989, 1990）系统证实该漂移无法用风险溢价解释，而是纯粹的**延迟价格反应（Underreaction）**：

- **低估季度盈余的正自相关结构**：季度盈余变动在滞后 1、2、3 季呈显著正自相关（滞后 4 季轻度负自相关），而投资者天真地假设盈余遵循季节性随机游走，未能将本季超预期充分映射到未来三个季度的盈利预测中，导致下一次财报公告窗集中再现同向意外。
- **有限注意力与分析师保守主义**：Hirshleifer, Lim & Teoh（2009）证明，在同日扎堆发布财报的高峰期（如季报季周三/周四盘后），市场注意力被稀释，公告日即时反应偏弱，后续漂移显著更强；DellaVigna & Pollet（2009）进一步证实周五财报公告的即时反应比周中低 15%、而后续延迟漂移高 70%（详见[有限注意力与“懒惰价格”卡](lazy-prices-and-limited-attention-signals.md)）；同时卖方分析师修正目标价存在锚定效应，机构买方建仓与尽调亦需数周消化。
- **动量的底层基本面引擎**：Chan, Jegadeesh & Lakonishok（1996）与 Novy-Marx（2015）指出，[横截面动量](cross-sectional-momentum.md)的大部分收益可被盈余动量（SUE 与公告日超额收益）解释。

**与分析师预期修正的信号边界**：本卡的季度 SUE/PEAD 基于已公布财报的滞后盈余意外，而前瞻一致预期修正、个体分析师同人匹配修正与评级调整是另一条更高频、可覆盖非财报月的信号链，详见 [分析师预期修正](analyst-estimate-revisions.md)；两者可以叠加，但不可混用口径，预期数据同样受 PIT 入库时点与数据口径影响。

## 精确财务定义与公式

实盘中度量盈余意外有三类主流口径，其中分析师预期口径与市场价格反应口径的复合效果显著优于单一口径：

**1. 季节性随机游走标准化未预期盈余（Time-Series SUE）**：

$$\text{SUE}_{i,q}^{\text{RW}} = \frac{E_{i,q} - E_{i,q-4}}{\sigma_{i,q}^{(8\text{Q})}}, \qquad \sigma_{i,q}^{(8\text{Q})} = \operatorname{std}\bigl(E_{i,q-k} - E_{i,q-k-4}\bigr)_{k=1}^{8}$$

**2. 分析师一致预期意外（Analyst-Based SUE，Livnat & Mendenhall, 2006）**：

$$\text{SUE}_{i,q}^{\text{AF}} = \frac{\text{EPS}_{i,q}^{\text{Actual}} - \text{Median}(\hat{\text{EPS}}_{i,q}^{\text{IBES}})}{P_{i,t_q - 2}}$$

**3. 公告窗累计异常收益（EAR / CAR，无需会计口径对齐，直接捕捉指引与电话会信息）**：

$$\text{EAR}_{i,q} = \prod_{\tau \in \{-1, 0, +1\}}\bigl(1 + r_{i,t_q+\tau}\bigr) - \prod_{\tau \in \{-1, 0, +1\}}\bigl(1 + r_{m,t_q+\tau}\bigr)$$

在机构现代版本中，常将 EPS 意外与**标准化营收意外（SURGE）** 及**公告日异常成交量（$\text{Vol}_{t_q} / \text{ADV}_{20}$）** 组合，以剔除靠回购或一次性税项“凑出来”的虚假 EPS 超预期：

$$\text{Score}_{i,q}^{\text{PEAD}} = 0.4\,z\bigl(\text{SUE}_{i,q}^{\text{AF}}\bigr) + 0.3\,z\bigl(\text{SURGE}_{i,q}\bigr) + 0.3\,z\bigl(\text{EAR}_{i,q}\bigr)$$

| 意外信号口径 | 核心优点 | 致命缺陷与实盘注意 |
|---|---|---|
| **时间序列 $\text{SUE}^{\text{RW}}$** | 覆盖全部无分析师追踪的小微盘股 | 滞后于市场真实预期，易受去年同期一次性基数扭曲 |
| **分析师预期 $\text{SUE}^{\text{AF}}$** | 贴合机构真实预期差，漂移幅度大于时间序列版 | **严禁使用复权四舍五入后的 IBES 数据**（Payne & Thomas, 2003 陷阱） |
| **公告日超额收益 EAR** | 自动吸收营收、毛利率、业绩指引与管理层语调 | 易混入盘后流动性冲击与短期反转噪声，须过滤无放量假跳空 |
| **营收意外 SURGE + 指引修正** | 极难财务造假，持续性强于纯 EPS 意外 | 需要 PIT 营收一致预期及公告文本/指引结构化数据 |

## PIT 滞后处理、中性化与组合构造

1. **精确时间戳对齐（BMO vs AMC，最易泄露的 PIT 环节）**：
   - 财报发布分为**盘前（BMO, Before Market Open）**、**盘中（Intraday）** 与**盘后（AMC, After Market Close）** 三类。若某公司于 $t$ 日盘后 16:05 ET 发布财报，市场对该信息的首次正常交易日反应发生在 **$t+1$ 日**！若回测误将 $t$ 日收盘价当作入场价，就会把公告瞬间 $\pm 10\%$ 的跳空收益偷算进 PEAD，导致回测完全失真。
   - **安全执行规则**：BMO 公告定义事件日 $t_0 = t$，最早入场为 $t$ 日收盘（或 $t+1$ 日开盘）；AMC 公告定义有效事件日 $t_0 = t+1$，最早入场为 $t+1$ 日收盘（或 $t+2$ 日开盘）；缺失精确时间戳的历史记录一律强制保守延后至 `rdq + 2` 个交易日入场。
2. **IBES 未调整原始预期库（防拆股四舍五入陷阱）**：
   - Payne & Thomas（2003）指出，使用 IBES 拆股调整后保留两位小数的 `EPS` 数据计算意外，会因多次拆股把 $0.03$ 的真实意外四舍五入为 $0.00$，彻底破坏排序准确性。必须使用 **IBES Unadjusted（未复权原始值）** 配对同口径的实际 EPS，并仅纳入公告前 90 天内更新过的有效分析师预测。
3. **日历时间组合（Calendar-Time Portfolio）与行业/市值中性**：
   - 事件时间（Event-Time）统计极易因财报扎堆重叠导致显著性高估与资金利用率失真。实盘采用**日历时间滚动叠加组合**：每日滚动维护过去 $H \in [20, 60]$ 个交易日内发布财报且信号落入行业/市值中性分位前/后 10% 的标的，采用信号强度加权与衰减权重（越接近公告日权重越高），控制每日换仓冲击与净市场 Beta 接近于零。

## 衰减、拥挤度与交易摩擦现实

- **美股大盘股 PEAD 基本消失（Martineau, 2022）**：随着高频新闻解析（Machine-Readable News）、彭博/路透秒级财报抓取与量化统计套利资金普及，2006 年后美股大盘股的盈余公告信息几乎在公告当日完成定价，60 日漂移收益统计上不再显著异于零。
- **残余收益的流动性与摩擦壁垒**：当今仍可测得的 PEAD 主要集中在**中小盘股、低机构持股、高特质波动率**标的及非美新兴市场——这恰好是买卖价差最宽、市场冲击最大、融券成本最高的区域（Ng, Rusticus & Verdi, 2008）。
- **与技术面爆发策略的融合**：纯定量多空 PEAD 在大盘股衰减后，实盘衍生出两条路径：一是结合多因子框架将 `SUE/EAR` 转化为[残差动量](residual-momentum.md)的增强特征；二是结合量价放量跳空做精选波段（参见[事件驱动爆发枢轴 Episodic Pivot](episodic-pivot-and-canslim.md)）。

## 失效方式与反面证据

1. **大盘股信息效率跃升导致的策略消亡（Martineau, 2022）**：在标普 500 等高覆盖大盘股中，近十五年传统 SUE 十分位多空漂移收益趋近于零，扣除双边换手与冲击成本后稳定为负。
2. **盘前/盘后时间戳错位制造的虚假 Alpha**：将盘后公告错误对齐到当日收盘入场，会把“不可交易的公告跳空”伪装成“可交易的公告后漂移”，是量化初学者最常犯的回测前视错误。
3. **高换手与中小盘双向交易成本侵蚀**：按每季触发、持有 40–60 天估算，全市场滚动 PEAD 组合单边年化换手常超过 400%；在中小盘池中单边实施成本 $30\text{–}80\text{ bps}$ 足以吃光 2%–4% 的残余漂移价差。
4. **低质量 EPS 超预期与业绩指引反转**：公司可通过削减研发、释放准备金或股票回购实现 EPS 超预期 1–2 美分，但同时在电话会下调下季营收指引（Beat-and-Lower）；机械买入纯 EPS 正意外股极易在公告次日遭遇机构砸盘。

## 原始研究与文献

- Bernard, V. L. & Thomas, J. K. (1989). *Post-Earnings-Announcement Drift: Delayed Price Response or Risk Premium?* Journal of Accounting Research, 27(Suppl.), 1–36.
- Livnat, J. & Mendenhall, R. R. (2006). *Comparing the Post-Earnings Announcement Drift for Surprises Calculated from Analyst and Time Series Forecasts.* Journal of Accounting Research, 44(1), 177–205.
- Martineau, C. (2022). *Rest in Peace Post-Earnings Announcement Drift.* Critical Finance Review, 11(3–4), 613–646.

## 关联卡片

[财报公告溢价](earnings-announcement-premium.md) · [有限注意力与“懒惰价格”](lazy-prices-and-limited-attention-signals.md) · [信息扩散与动量溢出](information-diffusion-and-lead-lag-spillovers.md) · [事件驱动爆发枢轴 Episodic Pivot 与 CANSLIM](episodic-pivot-and-canslim.md) · [分析师预期修正](analyst-estimate-revisions.md) · [横截面动量](cross-sectional-momentum.md) · [残差动量](residual-momentum.md) · [空头头寸信号](short-interest.md) · [PIT 数据与公司行动](../../03-backtesting-validation/point-in-time-and-corporate-actions.md)
