---
id: strat-crypto-basis-shift-equity-perps-and-covered-call-vrp
title: "2026 基差套利切换（BTC 压缩→股权永续）、BIS 保证金摩擦与系统化 BTC 备兑 VRP 边界"
domain: 02-strategies
subdomain: crypto
kind: strategy
markets: [crypto-perp, futures, options, equities]
tags: [basis-trade, equity-perps, rwa, covered-call, vrp, margin-friction, ethena, deribit]
evidence: empirical
sources:
  - "Talos (2026-11-17), Ved, T., Following the Funding: The Shift Towards the Equity Basis Trade, State of the Network #390 (full text)"
  - "Schmeling, M., Schrimpf, A. & Todorov, K. (2023-03-24/2026), Crypto Carry, BIS Working Paper 1087 (full text, 2023-03-24 version: up to 60%) & Management Science 72(12):11042–11059, DOI: 10.1287/mnsc.2024.05069 (abstract: sometimes >40%)"
  - "Anchorage Digital Intelligence (2026-05-28), Lawant, D., Synthetic Yield on Bitcoin: Implementation, Discipline, and Performance Boundaries of Systematic Covered Call Writing (40-page whitepaper PDF)"
updated: 2026-12-29
summary: "梳理 2026 加密套息迁移：Talos 实证 BTC 基差压至 3–5% 而股权永续升至 ~18% OI（~11% 资金费）；补齐 BIS WP 1087 强平数据与 Anchorage BTC 备兑看涨（无过滤 -0.5% vs 过滤 +23.7%）。"
---

# 2026 基差套利切换（BTC 压缩 → 股权永续）、BIS 保证金摩擦与系统化 BTC 备兑 VRP 边界

> **核心判断**：纯加密 BTC 永续/30 日期货基差套息已从 `2024` 初的 `20%–40%` 压缩至 `2026` 年 **`3%–5%`**（与美债持平或更低），资金正转向**股权/RWA 永续合约**；同时，机构白皮书实证证实**无脑系统化卖 BTC 备兑看涨全样本反而微亏（`-0.5%`）**，唯有叠加趋势/IV 过滤与止盈止损才可能兑现正 VRP 贡献。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🔴 高阶（跨市保证金/期权尾险） | 数周至数季度 | BTC 永续/30d 期货、RWA 股权永续、Deribit BTC 期权 |

---

## 1. 基差收益迁移：BTC 压缩 vs 股权永续崛起（Talos, `2026-11-17`）

依据 `Talos State of the Network #390` 全文核验：

- **加密基差压缩与协议缩表**：BTC 永续资金费率与 30 日期货基差由 `2024` 初年化峰值 **`20%–40%`** 回落至 `2026` 年约 **`3%–5%`**（与美国国债收益率持平或更低；`2026 Q2` 一度转负）。Ethena 加密基差配置峰值超 `$8B`，`USDe` 市值由峰值超 **`$14B`** 缩至写作时的 **`$4.5B`**。*口径纠偏：该文未单列 CME 或 ETH 基差序列，亦未出现“对冲基金撤离”原句。*
- **RWA / 股权永续吸纳流动性**：自 `2025-10` 起，RWA 永续占主要场所永续未平仓比重由 `~0%` 升至 **`~18%`**（`2026-11` 逾 **`$11B`**；Binance 占 `39%` ≈ `$4.3B`、Hyperliquid `38%`）。
- **收益与跨所价差对照（`2026` 前十大 OI）**：
  - 平均年化资金费：**股权永续 `~11%`** vs **加密永续 `~3%`**（剔除 SK Hynix 后股权永续仍约 **`8%`**）；
  - 同标的跨场所资金费价差：股权永续均 **`23%`** vs 加密永续均 **`12%`**（接近 `2×`）；
  - 现货对冲腿示例：Binance `bStocks` 3 个月现货成交逾 **`$13B`**；扣 `20 bp` 往返（不含融资成本）后，CRCL、SNDK、MU、NVDA 净 carry 约 **`7%–10%`/年**（SK Hynix 在资金费转负后转亏）。
- **监管动态**：CFTC 于 `2026-11-03` 确认个股永续可在受监管美国交易所交易（文引 CFTC `9319-26`）；Kalshi 上线约两周累计成交 `$3B`（58 只个股）。

---

## 2. 保证金摩擦与强平风险定量（BIS WP 1087, `2023-03-24` 全文）

`Schmeling, Schrimpf & Todorov`（`Management Science 2026, 72(12):11042–11059` Crossref/RePEc 摘要表述为“有时逾 `40%`”；BIS 官方 PDF `2023-03-24` 稿仍保留 `up to 60%` 摘要，未见 `2025-10` 修订版）：

- **2019-04 至 2022-01 跨所基差均值**：约 **`10%`/年**（极高 `>40%`、极低 `<-20%`；跨所相关通常 `>90%`，与 CME 相关约 `60%–70%`）。
- **CME 1M BTC 期货现金持有腿**：期货腿月均超额 `3%–4%`、月波动约 **`25%`**、负偏，扣费及融资利差前夏普仅约 **`0.6`**；**假设 `10×` 杠杆时，样本内超过一半月份触发强平**。
- **反身清算预测**：表 6 显示 carry 上升 `10%` 预测下月**卖出清算（相对 OI）上升 `44%`**（仅预测空头清算，不预测多头清算）。核心根因在于 CME 无法与现货交叉保证金，到期收敛不等于持有期无风险。

---

## 3. 系统化 BTC 备兑看涨 VRP 边界（Anchorage Digital, `2026-05-28`）

40 页机构白皮书（非期刊）：基于 Deribit 小时级隐含波动率曲面（`2021-10-01` 至 `2026-04-30`），Black-76 定价，双边各 **`1` 个波动点**对称滑点，**`>37,000`** 次逐入场时点回测与 **`108`** 组参数网格（`delta 5–45` × 期限 `7–90` 日）：

| 策略口径（卖 `20-delta`, `30` 日 BTC 看涨） | 期权叠加净收益 | 组合夏普 vs 纯现货 | 关键行为特征 |
| :--- | ---: | ---: | :--- |
| **无过滤 · 近 12 个月**（`2025-04` 至 `2026-04`，现货 **`-19.4%`**） | **`+5.5%`** | `-0.39` vs `-0.47` | 熊市防守有效（波动 `40.6% → 35.0%`，`13/16` 归零） |
| **无过滤 · 全样本**（`2021-10` 至 `2026-04`） | **`-0.5%`**（年化 `-0.1%`） | `0.25` vs `0.20` | 胜率高但牛市封顶被穿，**期权盈亏仍略亏**（PF `1.00`） |
| **过滤版 · 全样本**（10/30/50 均线栈非强多头 + IV 高于均值 + `75%` 止盈 + delta 止损） | **`+23.7%`**（年化 **`+5.2%`**） | **`0.30`** vs `0.20` | **仅在 `44%` 时间持有**（约 `56%` 空仓等待），Sortino `0.27 → 0.39` |

- **参数可行区**：`delta < 10` 收益过薄、`delta > 25` 在牛市被方向敞口击穿；作者将可行区划定在 **`10–25 delta`、期限 `≥21` 日**。BTC 25-delta 上行 VRP（隐波减随后 21 日已实现上行波动）约为 SPY/QQQ 的 **`2–3×`**。
- **白皮书局限**：未建模真实保证金、借券、对手方违约与永续资金费；且滑点仅假设 `1` 个波动点对称成本。

---

## 关联卡片

- [跨所资金费率套利](crypto-cross-exchange-funding-arb.md)
- [美股与 RWA 永续合约微结构：周末预言机断供、资金费上限与跨市基差套利](crypto-rwa-stock-perp-weekend-oracle-and-arb.md)
- [加密期权四维选品与曲面交易](../options-volatility/crypto-options-four-dimensional-selector.md)
- [备兑看涨、现金担保认沽与车轮策略机制](../options-volatility/covered-call-csp-wheel-and-collar-mechanics.md)
