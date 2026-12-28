---
id: risk-threshold-vs-calendar-rebalancing-and-optimal-no-trade-band
title: "阈值再平衡 vs 日历再平衡：最优无交易带宽（c^{1/3}）与高波混配实证边界"
domain: 05-risk-portfolio
subdomain: portfolio-construction
kind: strategy
markets: [multi-asset, equities, commodities, crypto-perp]
tags: [rebalancing, no-trade-band, threshold-rebalancing, calendar-rebalancing, transaction-cost, dynamic-programming, volatility]
evidence: empirical
sources:
  - "Leland, H. E. (1996), Optimal Asset Rebalancing in the Presence of Transactions Costs, UC Berkeley IBER RPF-261 / SSRN 1060, DOI: 10.2139/ssrn.1060 (working paper; indexed HTML excerpts)"
  - "Leland, H. E. (1999/2000), Optimal Portfolio Management/Implementation with Transactions Costs and Capital Gains Taxes, RPF-290 / SSRN 206871, DOI: 10.2139/ssrn.206871 (working paper)"
  - "Sun, W., Fan, A. C., Chen, L.-W., Schouwenaars, T. & Albota, M. A. (2006), Optimal Rebalancing for Institutional Portfolios, Journal of Portfolio Management 32(2):33–43, DOI: 10.3905/jpm.2006.611801 (full text)"
  - "Donohue, C. & Yip, K. (2003), Optimal Portfolio Rebalancing with Transaction Costs, JPM 29(4):49–63, DOI: 10.3905/jpm.2003.319894 (abstract-only)"
  - "Masters, S. J. (2003), Rebalancing, JPM 29(3):52–57, DOI: 10.3905/jpm.2003.319883 (abstract-only)"
  - "Zilbering, Y., Jaconetti, C. M. & Kinniry, F. M. (2015-11), Best Practices for Portfolio Rebalancing, Vanguard Research (full text, 1926–2014 pre-cost); Zhang et al. (2022-10, indexed) & Zhang et al. (2024-12 TDF 200/175 bp, full text)"
updated: 2026-12-28
summary: "对比阈值与日历再平衡的一手理论与实证：Leland 比例成本立方根带宽（c^{1/3}）与高波缩放、Sun–Fan–Chen–Schouwenaars–Albota (2006) 20 年 DP 成本表、Vanguard 三代规则口径区分，以及加密/黄金/杠杆 ETF 混配公开文献空白。"
---

# 阈值再平衡 vs 日历再平衡：最优无交易带宽（$c^{1/3}$）与高波混配实证边界

> **核心判断**：在比例交易成本下，最优策略不是固定日历全额拉回目标，而是**围绕目标构建无交易区、越界仅交易至最近边界**；其带宽随交易成本立方根（$c^{1/3}$）和波动率（$\sigma^{2/3}$）放大。但高波动资产混配并非“挂一个固定 `5%` 带就高枕无忧”——机构级 20 年动态规划模拟表明，**在高方差组合里固定 `5%` 容忍带被频繁击穿，交易成本甚至比年度日历再平衡高出 `48%`**。

---

## 1. Leland 比例成本自由边界与立方根缩放

**Leland（1996, RPF-261 / SSRN 1060）**（两资产固定目标权重，比例交易成本 $c$）与后续含税/多资产续作 **Leland（1999/2000, RPF-290 / SSRN 206871）**（索引正文核验）给出核心近似律：

- **越界只回边界、不回目标**：带内不交易；任一时刻几乎必然只交易一种风险资产。
- **立方根缩放律**：

$$w_{\max} - w_{\min} \propto c^{1/3}, \qquad \text{Turnover} \propto c^{-1/3}, \qquad \text{TotalCost} \propto c^{2/3}$$

  - 1999/2000 税费续作中 $k/\lambda$ 较小时写作 $(w_{\max}-w_{\min}) \approx 2 Z k^{1/3}$；成本 $k$ 翻倍，带宽按 $2^{1/3} \approx 1.26$ 缩放。
- **高波动资产的双刃效应**（1996 索引正文数值例）：相对方差从 `0.038` 减半至 `0.019` 时，单边年换手由基准降至 `5.66%`；相对波动翻倍时，区间放宽至 `[1.402, 1.594]`，**但换手仍升至 `14.2%`**——即带宽随方差立方根（$\sigma^{2/3}$）变宽，同时最优换手仍随方差的 $2/3$ 次方（$\text{var}^{2/3}$）上升。

> *关联经典（摘要级）*：**Donohue & Yip（2003, *JPM* 29(4):49–63）** 进一步刻画无交易区形状并指出可提取启发式规则逼近最优；**Masters（2003, *JPM* 29(3):52–57）** 讨论依风险承受、成本与风险制定“何时调、调多远”政策。两篇全文付费未取得，不引用二手网传数字。

---

## 2. 机构级动态规划实证表（Sun, Fan, Chen, Schouwenaars & Albota, 2006）

刊出作者为 **Sun, Fan, Chen, Schouwenaars & Albota（2006, *JPM* 32(2):33–43，全文核验）**。蒙特卡洛 20 年 × `10,000` 条路径（月度决策；两资产 Exhibit 5 买卖各 `40 / 60 bp`）：

| 两风险资产·二次效用（Exhibit 5，bp/年） | 交易成本 | 次优成本（跟踪偏离） | **合计成本** |
| :--- | ---: | ---: | ---: |
| **Optimal DP** | `1.57` | `0.46` | **`2.03`** |
| **5% 容忍带** | `3.68` | `0.13` | `3.81` |
| **年度日历** | `3.71` | `0.26` | `3.97` |
| **不交易** | `0.00` | `4.74` | `4.74` |
| **季度日历** | `7.46` | `0.05` | `7.51` |
| **月度日历** | `12.92` | `0.00` | `12.92` |

- **五资产扩展（Exhibit 9，合计 bp/年；对冲基金/新兴/私募 `60 bp`、发达 `40 bp`、美股 `30 bp`）**：二次效用下 `DP 5.47` vs `5% 容忍带 7.99` vs `年度 8.39` vs `季度 13.96` vs `月度 23.67` vs `不交易 30.18`（启发式网格最优为 `18` 个月日历 `7.53 bp` 与 `9%` 容忍带 `6.25 bp`，均仍输 DP）。
- **高方差组合预警**：在**对数财富效用**（组合方差显著更高）下，固定 `5%` 带被频繁击穿——**交易成本升至 `11.95 bp`（比年度日历交易成本 `8.05 bp` 高出 `48%`），合计成本达 `12.38 bp`（比年度合计 `10.22 bp` 高出约 `21%`，而 DP 为 `6.72 bp`）**——直接证明高波资产切勿机械套用低波股债的 `5%` 阈值。

---

## 3. Vanguard 三代研究口径区分（严禁混为一谈）

| 版本与对象 | 规则口径 | 核心结果与局限 |
| :--- | :--- | :--- |
| **Zilbering et al. (2015-11)**（1926–2014 历史 50/50 股债，全文） | 年度/半年监测 + `5%` 阈值 | `月度 0%`：`1,068` 次 / 年换手 `2.6%`；`年度 + 5%`：**`36` 次 / `1.6%`**，年化 `8.2%` / 波动 `9.8%`（**收益表不含交易成本**；脚注 7 明示高波集中组合需更频监测） |
| **Zhang et al. (2022-10)**（*Rational Rebalancing*，索引正文） | 年度或年度 + `1%–2%` | 年度相对月度的优势中，约 `10%–20%` 来自省交易成本、**`80%–90%` 来自保留股票风险溢价**（`1%` 与 `2%` 阈值无实质差异） |
| **Zhang et al. (2024-12)**（TDF 目标日期基金滑道，全文） | 每日监测，偏离 `200 bp` 触发调回 **`175 bp`** | 相对月度预期年化多 `15–22 bp`（积累）/ `22–25 bp`（提取）；**属 VCMM 前瞻模拟 + 成本模型，不含外部现金流或期货缓冲，对象为股债滑道** |

---

## 4. 失效方式与公开文献空白

1. **加密 + 黄金 + 高波杠杆 ETF 混配的实证空白**：截至 2026 年底，公开同行评审文献**尚缺专门针对该三类高波异质资产混配的最优无交易带宽实证**。相邻文献（如 `Lin et al. 2025 SSRN 5421274` 测杠杆 ETF 衰减套利、`Guasoni & Mayerhofer 2023 QF` 测单只杠杆基金复制带宽、`Platanakis & Urquhart 2020 BAR` 与 `Hanicova & Vojtko 2021 SSRN 3982120` 均为早于 2022 样本）均不可直接当作跨三资产再平衡阈值参数。
2. **比例成本假设破裂**：固定手续费（如链上 Gas / 最低佣金）占主导时应调回目标中心，仅比例成本占优时才调至最近边界；混合成本下“调回中点”属工程启发式而非封闭最优解。
3. **跨资产相关性跳变与隔夜/周末休市**：把 24/7 加密永续与非 24/7 黄金/美股杠杆 ETF 放在同一阈值框架内时，需叠加周末预言机/流动性断供保护，不可让盘口失真触发无意义再平衡。

---

## 关联卡片

- [调仓缓冲区 No-Trade Band 与交易成本“限速规则”](buffering-and-turnover-speed-limit.md)
- [高波动杠杆 ETF 路径非对称、跨资产聚类风险平价与联合保证金并发安全缓冲](cluster-risk-parity-letf-reversion-and-shared-margin-concurrency.md)
- [波动率拖累 Volatility Drag、杠杆 ETF 复利损耗与再平衡溢价 / 波动率收割](volatility-drag-and-leverage-decay.md)
- [Carver 动态整数仓位优化（Dynamic Optimisation）与跟踪误差缓冲](carver-dynamic-integer-optimisation-and-te-buffering.md)
- [美股与 RWA 永续合约微结构：周末预言机断供、资金费上限与跨市基差套利](../02-strategies/crypto/crypto-rwa-stock-perp-weekend-oracle-and-arb.md)
