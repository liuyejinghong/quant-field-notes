---
id: risk-missing-best-days-clustering-and-concentration-skew
title: "踏空最好交易日（Missing Best Days）、极端日聚簇与持仓集中度正偏度风险"
domain: 05-risk-portfolio
subdomain: risk-management
kind: strategy
markets: [equities, multi-asset, crypto-perp]
tags: [missing-best-days, market-timing, volatility-clustering, concentration, skewness, diversification, tail-risk]
evidence: empirical
sources:
  - "Estrada, J. (2008), Black Swans and Market Timing: How Not to Generate Alpha, Journal of Investing 17(3):20–34, DOI: 10.3905/joi.2008.710917 (full text, 15 markets 627 market-years 160,278 days, price return ex-div)"
  - "J.P. Morgan Asset Management (2026), Principles for a successful retirement (GTR 41) & Guide to Retirement SG (S&P 500 TR 2006–2025, official PDFs)"
  - "Seyhun, H. N. (1994), Stock Market Extremes and Portfolio Performance, Towneley Capital Management commissioned report (full text, 1963–1993 daily & 1926–1993 monthly)"
  - "Shilling, A. G. (1992), Market Timing: Better Than a Buy-and-Hold Strategy, FAJ 48(2):46–50, DOI: 10.2469/faj.v48.n2.46 (abstract-only)"
  - "Evans, J. L. & Archer, S. H. (1968), Diversification and the Reduction of Dispersion, Journal of Finance 23(5):761–767, DOI: 10.1111/j.1540-6261.1968.tb00315.x (bibliographic)"
  - "Statman, M. (1987), How Many Stocks Make a Diversified Portfolio?, JFQA 22(3):353–363, DOI: 10.2307/2330969 (abstract-only)"
  - "Campbell, J. Y., Lettau, M., Malkiel, B. G. & Xu, Y. (2001), Have Individual Stocks Become More Volatile?, Journal of Finance 56(1):1–43, DOI: 10.1111/0022-1082.00318 (abstract & NBER Digest WP 7590)"
  - "Bessembinder, H. (2018), Do stocks outperform Treasury bills?, Journal of Financial Economics 129(3):440–457, DOI: 10.1016/j.jfineco.2018.06.004 (abstract & intro excerpt)"
updated: 2026-12-28
summary: "量化踏空极端日复利损耗与集中度风险：汇总 Estrada 2008（15 市场全文）、JPM 2026（最好 10 日中 6 日落最差两周内）、Seyhun 1994 对称剔除对照，以及 Statman/Campbell/Bessembinder 集中度正偏度证据与空白。"
---

# 踏空最好交易日（Missing Best Days）、极端日聚簇与持仓集中度正偏度风险

> **核心判断**：长期复利高度集中于极少数极端交易日与极少数超级赢家——但**绝不可把不同收益口径的三组“踏空数字”混为一谈**；更关键的是，最好日与最差日并非随机散落，而是**在恐慌暴跌后高度聚簇**。同时，“重仓集中 3–5 只”面临双重非对称风险：不仅放大左尾回撤，在高度正偏度的权益横截面中还会极大提高**漏掉仅占约 `4%` 的全部净财富创造公司**的概率。

---

## 1. 踏空最好交易日的三组一手基准（严禁混淆口径）

| 研究与口径 | 样本区间与规模 | 错过最好 10 日 | 避开最差 10 日 | 关键补充 |
| :--- | :--- | :--- | :--- | :--- |
| **Estrada (2008, *JOI*, 全文)**（价格收益，不含股息，从路径删除） | 15 市场 627 市场年、`160,278` 日（止于 `2006-12-31`） | 终值 **`-50.8%`**（年化 `8.2% → 6.3%`） | 终值 **`+150.4%`**（年化 `8.2% → 10.7%`） | 错过 `20/100` 日终值少 **`70.7% / 97.7%`**；道指 `1900–2006` 错过 10 日少 `65%`、避开 10 日多 `206%`；`>3σ` 日平均 `163` 次 vs 正态 `~29`（约 `5×`） |
| **J.P. Morgan AM (2026 官方 PDF)**（S&P 500 **全收益**，费前；`$10,000`） | `2006-01-02` 至 `2025-12-31`（20 年） | `$80,619 →` **`$35,866`**（年化 `11.0% → 6.6%`） | 未单列 | 错过 `20/30/40` 日降至 `$21,177 (3.8%)` / `$13,826 (1.6%)` / `$9,462 (-0.3%)`；**脚注未说明错过日现金替代收益假设** |
| **Seyhun (1994 Towneley 委托报告, 全文)**（市值加权**全收益**，算术日均复利年化） | 美股日频 `1963–1993`（`7,802` 日） | 累计增益 `23.3 →` **`14.4`**（少 `38%`；年化 `11.83% → 10.17%`） | 累计增益 **`44.8`**（年化 `14.06%`） | **对称同时去掉最好与最差各 10 日**：年化 **`12.37%`**、波动 `12.9% → 11.9%`；去掉最好 `90` 日（`1.2%`）年化 `3.28%` 低于国库券 `6.15%` |

- **“两周内聚簇”精确出处纠偏**：**Estrada (2008) 全文并未自行检验最好日与最差日的两周聚簇**（仅在文中转述 Mandelbrot 的幂律聚簇概念）；“10 个最好日中有 **`6` 个**落在 10 个最差日两周内（其中 **`5` 个**在最差日之后）”出自 **J.P. Morgan AM (2026) `2006–2025` 图表计数**（例如 2020-03-12 次差日紧接着出现当年次好日）。
- **月频对照（Shilling, 1992, *FAJ*, 摘要级）**：道指 `1946–1991` 全程年复合 `11.2%`；错过最强 `50` 个月降至 `4.0%`，避开最弱 `50` 个月升至 `19.0%`（注：单位是**月**而非日）。

---

## 2. 持仓集中度：方差收敛与极端正偏度财富集中

1. **分散需要多少只股票**：
   - `Evans & Archer (1968, JF)` 常被通俗概括为“约 10 只足够”（书目已核，原文未开不录细节）；
   - **`Statman (1987, JFQA, 摘要级)`** 反驳该通行说法，指出随机等权组合要算充分分散，**借入投资者至少需 `30` 只、贷出投资者至少需 `40` 只**；
   - **`Campbell, Lettau, Malkiel & Xu (2001, JF 56(1):1–43, 摘要 & NBER Digest WP 7590)`** 发现 `1962–1997` 美股**公司层特质方差翻倍以上**（对应标准差升逾四成），个股平均相关性降至 1960s 初约 `1/3`，**达到同样分散度所需的随机股票数显著上升**。
2. **集中持仓漏掉超级赢家的偏度代价（Bessembinder, 2018, *JFE* 129(3):440–457）**：
   - 样本为 CRSP 普通股 `1926–2016`（约 `25,300` 家公司，含退市收益与股息再投资，对比 1 个月国库券，总净财富创造接近 **`$35` 万亿**）：
   - 月收益仅 **`47.8%`** 高于国库券；终身买入持有仅 **`42.6%`** 跑赢匹配期限的 1M 国库券；
   - 前 **`90` 家**（略多于 `0.33%`）贡献**逾一半**财富创造；前 **`1,092` 家**（略多于 **`4%`**）贡献**全部净财富创造**，其余约 `96%` 股票合计与国库券相当。

---

## 3. 失效方式与公开文献空白

1. **集中度“单日跳空左尾”精确文献空白**：上述经典文献回答的是**随机组合方差收敛**与**终身右尾财富集中**；截至 2026 年底，公开同行评审文献**尚缺直接比较“3–5 只 vs 10–20 只动量/波段持仓”在单日极端跳空左尾上的精确分位数压降表**（实盘需按持仓单日跳空相关性自行压测）。
2. **比特币踏空 10 日权威空白**：尚无同行评审论文报告比特币“错过最好 10 日”的精确终值基准，不可把机构营销博客数值混作学术定论。
3. **误用“不能踏空”为永不止损借口**：`Seyhun (1994)` 对称剔除结果表明，若风控/波动率目标能同时削掉最差与最好两端（如各剔除 10–90 日），**年化波动可由 `12.9%` 降至 `10.6%–11.9%` 且年化收益不降反略升**（`12.36%–12.42%`，仅属事后对称剔除极值的示意上界）——踏空最好日杀伤的是 **“大跌后恐慌清仓、反弹不敢上车”的非对称择时**，而非对称风险控制本身。

---

## 关联卡片

- [低胜率高盈亏比窄止损波段定仓与“大赚后主动减速”风控](narrow-stop-swing-sizing-and-post-windfall-deceleration.md)
- [危机中的相关性趋 1 陷阱与真正低相关多策略组合构建](correlation-breakdown-and-diversification.md)
- [波动率管理组合](../02-strategies/multi-asset/volatility-targeting.md)
- [止损几何学：固定百分比、ATR 止损、时间止损与追踪锁利的收益分布权衡](stop-loss-geometry-and-tail-cost.md)
- [回撤熔断与退出纪律](drawdown-circuit-breakers-and-exit.md)
