---
id: exec-crypto-spot-etf-fixing-weekend-spillover-and-dual-options
title: "2024–2026 加密现货 ETF 机构化微结构：定盘聚集、周末溢出、双轨期权偏度与 ETHB 质押 ETF"
domain: 04-execution-microstructure
subdomain: crypto-market-structure
kind: architecture
markets: [crypto-spot, crypto-perp, options, equities]
tags: [btc-etf, brrny, weekend-volatility, ibit, deribit, options-skew, ethb, staking-etf]
evidence: empirical
sources:
  - "Kaiko Research (2024-06-27), McCarthy, A., BTC ETFs' Impact on Spot Market Structure (Internet Archive archived report full text)"
  - "Ebadollahyvahed, P. & Umeorah, N. (2026-10-26), Weekend Crypto Volatility and Monday Market Risk, arXiv:2610.35702v1, DOI: 10.48550/arXiv.2610.35702 (abstract-level)"
  - "Kaiko & MerQube, Measuring Risk in Crypto Options (report PDF excerpts on IBIT vs Deribit 1M skew & convexity, 2024-11 to 2025-12)"
  - "SEC EDGAR, iShares Staked Ethereum Trust ETF (ETHB, CIK 0002099103): 424(b)(3) prospectus (2026-03-11, reg. 333-291992) & 10-Q for period ended 2026-06-30 (indexed text)"
updated: 2026-12-29
summary: "梳理现货 ETF 上市后加密市场四项微结构变化：Kaiko 2024 美东 15:00–16:00 定盘聚集与周末成交降至 16%、周末加密方差向周一美股/黄金/美债溢出（arXiv:2610.35702）、IBIT vs Deribit 偏度三阶段反转及 ETHB 质押 ETF 备案费率结构。"
---

# 2024–2026 加密现货 ETF 机构化微结构：定盘聚集、周末溢出、双轨期权偏度与 ETHB 质押 ETF

> **核心判断**：现货 ETF 上市改变了加密市场的时间结构与定价锚点——**工作日美东 `15:00–16:00`（BRRNY 定盘窗）流动性显著聚集、周末成交占比萎缩**，而周末加密共同波动因子开始向周一传统资产（标普 500/黄金/美债 ETF）显著溢出；期权端则出现 **IBIT 与 Deribit 双轨偏度分阶段反转与收敛**，不再是单一离线曲面。

---

## 1. 美东 15:00–16:00 定盘聚集与周末空心化（Kaiko, 2024-06-27）

IBIT 等现货比特币 ETF 采用 **CME CF Bitcoin Reference Rate – New York Variant（BRRNY）** 作为估值基准（观察窗美东 `15:00–16:00`，EST 冬令时对应 `20:00–21:00 UTC`）。Kaiko Deep Dive 实测：

- **定盘窗成交聚集**：2024 Q1 工作日 `20:00–21:00 UTC` 累计成交超 **`$17.6B`**，占全天成交超 **`6.7%`**（较 2023 Q4 的 **`4.5%`** 明显抬升）；工作日成分交易所收盘时段占比超 **`6.6%`**，周末同时段仅略高于 **`4%`**。
- **周末占比结构性下降**：2024 年周末成交占比降至 **`16%`**（对比 2019 年峰值 **`28%`**）；美国交易所市场深度份额升至 **`45%`**（一年前 **`35%`**）；Coinbase 收盘时段均量约 **`$2.2 亿`**。
- **亚洲参考对照**：香港现货 ETF 收盘时段成交上市当周 `$37M`、3 月峰值 `$73M`。

---

## 2. 周末加密波动向周一传统资产溢出（`arXiv:2610.35702`，摘要级）

`Ebadollahyvahed & Umeorah (2026-10-26, Cardiff University)` 在 2017–2026 日度区间方差上用 HAR 模型叠加**共同周末加密因子**（对象含 BTC、ETH、XRP、S&P 500、黄金与美国国债 ETF）：

- **内生结构断点**：出现在 **2023 年末**（紧贴现货 BTC ETF 预期发酵期）；2024 年前共同因子作用微弱（weak），2024 年后变为**统计显著（significant）**。
- **定量溢出**：2024 年后，共同周末加密因子每上升 **`1` 个标准差**，拟合的**周一方差高出 `27%–54%`**，样本外 **QLIKE 损失降低 `11%–22%`**。
- **反例与机制边界**：周五加密波动无法复现该结果；单币种特异波动在共同因子之外无增量；且已测周一 ETF 资金流交互项并未放大该效应（区别于仅测股票周一收益的 `SSRN 5382090`）。

---

## 3. IBIT vs Deribit 双轨期权偏度三阶段（Kaiko & MerQube）

统一口径为 **1 个月同到期期权偏度与凸性**（报告 PDF 检索摘录）：

| 阶段 | 时间窗口 | 代表观测点 | 关键结构特征 |
| :--- | :--- | :--- | :--- |
| **阶段 1** | `2024-11` 至 `2025-03` | `2025-03-03`：BTC `23.5%` vs IBIT **`13.6%`**（差 ~10pp）；`2024-11-25`：IBIT `4.8%` vs BTC `9.3%` | IBIT 偏度显著低于 Deribit，看涨/看跌比 **`>4:1`** |
| **阶段 2** | `2025-03` 下旬至 `2025-07` | `2025-07-01`（7-25 到期）：IBIT **`33.4%`** vs BTC `18.1%`（差 **15.4pp**）；凸性 `22.5%` vs `12.0%` | 关系反转，恰逢 SEC 将 IBIT 持仓限额由 `25,000` 提至 `250,000` 并引入现金结算 FLEX |
| **阶段 3** | `2025-08` 至 `2025-12` | `2025-09-23`：BTC `17.6%` vs IBIT `17.5%`；2025-12（`10-10` 清算后）IBIT 回落至 BTC 下方 | 双轨显著收敛后随清算冲击再分化 |

全样本 1M 凸性均值：IBIT **`12.2%`**（区间 `5.9%–22.5%`）vs Deribit BTC **`11.7%`**（区间 `7.0%–17.7%`）。

---

## 4. ETH 质押型 ETF：`ETHB` 官方备案结构（SEC EDGAR 索引正文）

**必须严格区分 `ETHB` 与未质押的 `ETHA`**：
- **`ETHB`（iShares Staked Ethereum Trust ETF，CIK `0002099103`）**：2025-12-05 递交 S-1，`2026-03-11` 提交 424(b)(3) 招股书（拟上市 Nasdaq）；截至 **`2026-06-30`** 的 10-Q 确认已在 Nasdaq 交易并开始质押。
- **核心条款**：正常情形下发起人拟质押 **`70%–95%`** 的以太坊；**毛质押对价中发起人与 Coinbase Prime 执行代理合计抽取 `18%`**；托管走 Coinbase Custody，单篮子 `40,000` 份，基准为 CME CF Ether–Dollar Reference Rate – New York Variant。
- **未核实与边界**：`ETHB` 精确首个交易日、AUM 及与 `ETHA` 资金流对比尚缺一手 10-Q 明细核验；`ETHE`（Grayscale）历史转质押日期/费率同样待直接核验 SEC/Grayscale 原页，暂不作为定论录入。

---

## 5. 失效方式与反面证据

1. **美东定盘窗的瞬时冲击与拥挤**：集中于 `15:00–16:00 ET` 的申赎对冲流提高短期波动与价差跳跃风险，跨时段执行算法须避免在定盘前后无保护追单。
2. **周末薄深度误判信号**：周末成交仅占 `16%` 时，小额成交更容易制造极端插针与虚假突破，跨周末模型需将周五收盘至周日夜盘视作低流动性异质体制。
3. **跨轨期权无套利不成立**：IBIT 与 Deribit 的担保品（法币 vs 币本位）、交易时段（美股盘 vs 7×24）和持仓限额均不同，偏度差值不能当作无风险套利价差硬扛。

---

## 关联卡片

- [美股与 RWA 永续合约微结构：周末预言机断供、资金费上限与跨市基差套利](../02-strategies/crypto/crypto-rwa-stock-perp-weekend-oracle-and-arb.md)
- [加密期权四维选品与曲面交易](../02-strategies/options-volatility/crypto-options-four-dimensional-selector.md)
- [加密永续合约强平瀑布与去杠杆后流动性反弹](../02-strategies/crypto/crypto-liquidation-cascade-reversal.md)
- [FX 基准定盘微结构：东京 Nakane、ECB 与伦敦 WMR 16:00 的三定盘日内节律](../02-strategies/currencies/fx-benchmark-fixings-gotobi-and-wmr.md)
