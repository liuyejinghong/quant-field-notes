---
id: strat-piotroski-f-score
title: "Piotroski F 分数"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, piotroski, score, value, accounting, quality, distress]
evidence: peer-reviewed
sources:
  - "Piotroski, J. D. (2000). *Value Investing: The Use of Historical Financial Statement Information to Separate Winners from Losers.* Journal of Accounting Research, 38(Suppl.)."
  - "Piotroski, J. D. & So, E. C. (2012). *Identifying Expectation Errors in Value/Glamour Strategies: A Fundamental Analysis Approach.* Review of Financial Studies, 25(9)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "用 9 项二元会计健康检查在低估值价值股中剥离财务恶化的价值陷阱，原始高收益高度集中于低关注度小盘困境股，机构实盘宜将其改造为连续质量评分或排雷过滤层。"
---

# Piotroski F 分数

> **核心判断**：Piotroski F 分数不是独立的通用选股神技，而是高账面市值比（高 B/M）股票池内的“财务排雷器”；原版 0–9 离散打分的大部分超额收益来自信息匮乏的小盘股与空头端财务垂死企业，在现代大中盘市场中将其改造为连续标准化的基本面改善因子并与价值/质量联合使用更具实盘生命力。

| 难度 | 持有周期 | 市场 | 典型换手与容量 |
|---|---|---|---|
| 🟢 入门至 🟡 中级（财报 PIT 拼接易错） | 年度（或季度滚动 TTM）再平衡 | 全球股票（高 B/M 价值股池内效果最强） | 低换手（年化单边 40%–65%）、原版纯 8–9 分容量偏小 |

## 核心机制与经济逻辑

高账面市值比（便宜股）组合虽然长期跑赢市场，但 Piotroski（2000）统计发现，高 B/M 五分位中**超过 55% 的个股实际上跑输大盘**——平均正超额收益仅由少数成功走出困境的赢家拉动。

- **财务困境分离与错误预期修正**：低估值股普遍处于经营低谷或行业出清期，卖方分析师覆盖稀缺，市场对困境股往往“一刀切”悲观定价。通过历史财务报表检验盈利改善、现金流兑现、去杠杆与经营效率回升，可提前识别正在脱离违约边缘的公司（Piotroski & So, 2012）。
- **免于参数挖掘的先验会计框架**：9 项信号全部源自经典财务报表分析的二元指示函数，无复杂权重拟合，降低了样本内过拟合风险，特别适合作为[价值（账面市值比）](value-book-to-market.md)策略的“排雷过滤层”。

## 精确财务定义与公式

Piotroski F 分数在账面市值比最高的 20% 股票池内计算，总分 $F_i \in \{0, 1, \dots, 9\}$ 为三大维度共 9 个二元指示变量之和：

$$F_{i,t} = \underbrace{F_{\text{ROA}} + F_{\text{CFO}} + F_{\Delta\text{ROA}} + F_{\text{ACCRUAL}}}_{\text{盈利能力与现金质量 (0–4)}} + \underbrace{F_{\Delta\text{LEVER}} + F_{\Delta\text{LIQUID}} + F_{\text{EQ\_OFFER}}}_{\text{杠杆、流动性与融资来源 (0–3)}} + \underbrace{F_{\Delta\text{MARGIN}} + F_{\Delta\text{TURN}}}_{\text{运营效率 (0–2)}}$$

| 维度 | 指标代号 | 精确会计公式与得 1 分判定条件 | 排雷经济含义 |
|---|---|---|---|
| **盈利能力** | $F_{\text{ROA}}$ | $\text{ROA}_t = \text{NI}_t / \text{AT}_{t-1} > 0$ | 确认企业当前具备真实账面盈利能力 |
| **盈利能力** | $F_{\text{CFO}}$ | $\text{CFO}_t = \text{OCF}_t / \text{AT}_{t-1} > 0$ | 排除靠账面盈利维持但持续烧现金的公司 |
| **盈利能力** | $F_{\Delta\text{ROA}}$ | $\text{ROA}_t - \text{ROA}_{t-1} > 0$ | 确认盈利能力处于同比改善通道 |
| **盈利能力** | $F_{\text{ACCRUAL}}$ | $\text{CFO}_t > \text{ROA}_t$（即负应计） | 防止利润由应收账款/存货等应计粉饰（见[应计异象](accrual-anomaly.md)） |
| **财务稳健** | $F_{\Delta\text{LEVER}}$ | $\frac{\text{LTD}_t}{\overline{\text{AT}}_t} < \frac{\text{LTD}_{t-1}}{\overline{\text{AT}}_{t-1}}$ | 长期有息负债率下降，违约与再融资风险缓释 |
| **财务稳健** | $F_{\Delta\text{LIQUID}}$ | $\text{CurrentRatio}_t > \text{CurrentRatio}_{t-1}$ | 短期偿债能力（流动资产/流动负债）增强 |
| **财务稳健** | $F_{\text{EQ\_OFFER}}$ | 过去一年未增发普通股（$\Delta\text{Shares} \le 0$） | 排除现金流枯竭被迫折价增发稀释股东的企业 |
| **运营效率** | $F_{\Delta\text{MARGIN}}$ | $\text{GrossMargin}_t > \text{GrossMargin}_{t-1}$ | 产品定价权回升或成本端改善 |
| **运营效率** | $F_{\Delta\text{TURN}}$ | $\frac{\text{Sales}_t}{\text{AT}_{t-1}} > \frac{\text{Sales}_{t-1}}{\text{AT}_{t-2}}$ | 资产使用效率提升，库存与产能出清见效 |

注：原论文中 $\text{ROA}$、$\text{CFO}$ 与资产周转率统一以**期初总资产** $\text{AT}_{t-1}$ 标度，杠杆率以期初期末平均总资产 $\overline{\text{AT}}_t = \frac{1}{2}(\text{AT}_t + \text{AT}_{t-1})$ 标度，确保口径一致。

## PIT 滞后处理、中性化与组合构造

1. **严格的 PIT 财报滞后与同比窗口对齐**：
   - Piotroski 原论文在财年结束后第 5 个月初建仓（假设 4 个月内完成 10-K 披露）；实盘与现代回测必须改为 **PIT 公告日触发**（读取 10-K/10-Q 原始 `filing_date + 2` 交易日，禁止用历史重述财务数据），同比项（$\Delta\text{ROA}$、$\Delta\text{MARGIN}$ 等）必须用当前已公告期与上年同期原始快照比较，避免会计准则变更或重述制造虚假改善。
   - **股本增发项 $F_{\text{EQ\_OFFER}}$ 坑点**：直接比较流通股数极易被员工期权小额行权、拆股或并股误判为“增发”；机构通常以现金流量表的普通股发行融资额（`SSTK`）占市值比例 $\le 1\%$ 或净股本变动（调整拆股后）$\le 1\%$ 替代严格零门槛。
2. **行业过滤与连续化改造**：
   - 银行、保险与 REITs 无传统流动比率和毛利率概念，必须排除金融/地产板块或将其指标替换为资本充足率与拨备覆盖率。
   - 离散 0–9 分容易造成极端尾部持仓过少（有时高 B/M 池中仅 15–30 只股票达 8–9 分）；机构实盘常将 9 个子项改为**行业内 Winsorize 后的连续 $z$-score 等权合成**，并叠加市值中性化与流动性门槛（剔除市值后 20% 微盘股及 ADV $<\$2\text{M}$ 标的）。
3. **多空与纯多头部署定位**：
   - 高 B/M 池内做空低 F 分数（0–2 分）的小盘困境股虽在回测中贡献逾半数 Alpha，但实盘面临高融券费、不可借与破产重组逼空风险；纯多头价值组合将其作为“剔除 F ≤ 3 价值陷阱 + 超配 F ≥ 7”的增强模块，费后稳定性最高。

## 衰减、拥挤度与交易摩擦现实

- **发表后衰减与量化普及**：2000 年论文发表后，F 分数成为几乎所有基本面选股器与多因子量化平台的标配子指标；在大盘高流动性池中，单一离散 F 分数的独立超额收益在 2005 年后已大幅收窄。
- **小盘与流动性摩擦集中**：原论文核心超额收益（约 7.5% 年化多头增强、23% 多空年化）绝大多数来自小盘股与无分析师覆盖的低流动性股；在按市值加权并计入真实双向冲击成本与借券费后，纯多空策略净收益缩水超过 60%。
- **与现代质量/盈利因子的高度重合**：F 分数的 9 个子项本质上是盈利能力（[质量 / 毛利率](quality-profitability.md)）、[应计异象](accrual-anomaly.md)、净股本发行与去杠杆的打包组合；在 Fama–French 五因子（含 RMW、CMA）下检验时，其独立增量 Alpha 主要保留在中小盘价值股与财报预期差场景。

## 失效方式与反面证据

1. **小盘低流动性依赖与执行滑点吞噬**：实证复现表明，在 NYSE 大盘股池中，高 F 分数与低 F 分数价值股的收益差往往不具统计显著性；真正的高价差藏在买卖价差宽、借券稀缺的小微盘困境股中。
2. **极端集中度与样本稀疏风险**：在经济衰退末期或行业全面景气下行时，高 B/M 池内能同时满足 8–9 项改善标准的标的极少，导致组合高度集中于个别周期子行业，特质风险骤增。
3. **“低基数假改善”与周期顶反转**：强周期企业处于景气见顶年份时，毛利率、周转率与 ROA 同比全部为正，极易拿下 8–9 分满分，随后伴随商品价格回落遭遇盈利断崖。
4. **二元阈值悬崖效应（Cliff Effect）**：例如 $\Delta\text{ROA}$ 为 $+0.01\%$ 得 1 分而 $-0.01\%$ 得 0 分，微小的会计估计变动即可引起评分剧烈跳变并触发不必要的年化换手。

## 原始研究与文献

- Piotroski, J. D. (2000). *Value Investing: The Use of Historical Financial Statement Information to Separate Winners from Losers.* Journal of Accounting Research, 38(Suppl.), 1–41.
- Piotroski, J. D. & So, E. C. (2012). *Identifying Expectation Errors in Value/Glamour Strategies: A Fundamental Analysis Approach.* Review of Financial Studies, 25(9), 2841–2875.
- Mohanram, P. S. (2005). *Separating Winners from Losers among Low Book-to-Market Stocks using Financial Statement Analysis.* Review of Accounting Studies, 10(2), 133–170.

## 关联卡片

[价值（账面市值比）](value-book-to-market.md) · [质量 / 毛利率](quality-profitability.md) · [应计异象](accrual-anomaly.md) · [规模（小盘股溢价）](size-small-caps.md) · [资产增长效应](asset-growth.md) · [PIT 数据与公司行动](../../03-backtesting-validation/point-in-time-and-corporate-actions.md)
