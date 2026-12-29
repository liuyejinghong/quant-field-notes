---
id: ind-crypto-inverse-leverage-mixed-vol-and-kase-devstop
title: "加密“反向杠杆效应”正反实证、Carver 混合波动率口径、Kase DevStop 与双滤波换手边界"
domain: 09-indicators-factors
subdomain: volatility
kind: indicator
markets: [crypto-spot, crypto-perp, futures, equities]
tags: [inverse-leverage-effect, tgarch, mixed-volatility, yang-zhang, kase-devstop, double-filter, turnover]
evidence: empirical
sources:
  - "Baur, D. G. & Dimpfl, T. (2018), Asymmetric volatility in cryptocurrencies, Economics Letters 173:148–151, DOI: 10.1016/j.econlet.2018.10.008 (gamma coefficients from ResearchGate 2018-10-31 preprint)"
  - "Bouri, E., Azzi, G. & Dyhrberg, A. H. (2017), On the return-volatility relationship in the Bitcoin market around the price crash of 2013, Economics 11:2017-2, DOI: 10.5018/economics-ejournal.ja.2017-2 (abstract-only)"
  - "de Sousa Filho, F. N. M. et al. (2021), arXiv:2004.05870 (BTC-USD intraday 2013–2020, abstract-only)"
  - "Baltas, N. & Kosowski, R. (2012/2020), Demystifying Time-Series Momentum Strategies: Volatility Estimators, Trading Rules and Pairwise Correlations, SSRN 2140091 / Wiley Market Momentum chapter (abstract-only)"
  - "robcarver17/pysystemtrade (master): sysdata/config/defaults.yaml & systems/provided/rob_system/config.yaml (mixed_vol_calc)"
  - "Kase, C. A. (1996), Trading with the Odds, Irwin Professional Publishing (ISBN 1-55738-911-X, catalog verified; formula not opened)"
  - "Sepp, A. & Lucic, V. (2026-07-21), The Science and Practice of Trend-Following Systems, arXiv:2607.19497v1 (Propositions 4.6–4.7)"
updated: 2026-12-29
summary: "正反并陈加密反向杠杆效应（破除高频上涨必推高波动泛化）、澄清 Carver 混合波动率 70/30 vs 65/35 口径、梳理 Baltas-Kosowski 降换手与 Kase 局限及双滤波换手偏差。"
---

# 加密“反向杠杆效应”正反实证、Carver 混合波动率口径、Kase DevStop 与双滤波换手边界

> **核心判断**：把美股“下跌推高波动率（经典杠杆效应）”照搬到加密资产同样危险——但反过来喊“加密高频上涨一律推高波动”也属以偏概全。一手文献呈现**日频弱反向但 BTC/ETH 不显著、日内存在反证**的分化格局；而在低波加杠杆与止损风控工程上，源码核验揭示了 `Carver` 混合波动率的 **`70/30` vs `65/35` 配置分叉**，以及双滤波换手代理对完整流水线的显著低估。

---

## 1. 加密“反向杠杆效应”：正反实证并陈

| 研究与样本 | 核心发现与统计显著性 | 核验等级与边界 |
| :--- | :--- | :--- |
| **Baur & Dimpfl (2018, *Economics Letters* 173:148–151)**（20 个最大币种日频 TGARCH） | 多数币种 $\gamma < 0$（正冲击更推高方差，与股票相反）；**但预印本表 2 中 BTC $\gamma = -0.0043$（$p=0.9017$）、ETH $\gamma = -0.0278$（$p=0.6430$）均不显著**，XRP $\gamma = -0.2742$（$p=0.1410$） | 书目正式刊；系数来自 2018-10-31 手稿（排版差未核） |
| **Bouri, Azzi & Dyhrberg (2017, *Economics* 11:2017-2)**（BTC 2013 崩盘前后） | 全样本不对称未通过检验；崩盘前正冲击更抬高条件波动（归因于避险效应而非杠杆反馈），**崩盘后该关系不再成立** | 摘要级 |
| **de Sousa Filho et al. (2021, `arXiv:2004.05870`)**（BTC-USD 日内 `2013–2020`） | **反证**：摘要明确指出日内 BTC 典型事实接近股票，**存在经典杠杆效应**（与法币外汇相反） | 摘要级 |

*纠偏提醒*：`Katsiampa (2017, EL)` 仅做 GARCH 模型对比；`Smales` 名下无反向杠杆论文。切勿把“加密暴涨一定推高波动率”当作已证成铁律用于动态降杠。

---

## 2. 波动率估计量降换手与 Carver 混合波动率源码口径

1. **Baltas & Kosowski（SSRN 2140091 / 2020 Wiley 书章，摘要级）**：摘要指出将**更有效的波动率估计量**与**价格趋势识别**联合使用，可将时间序列动量组合换手降低 **逾三分之一**（且业绩损失未通过显著性检验）。*边界：单用 Yang–Zhang 降低的百分比（如网传 `17%` 或 `24%`）未在摘要或已打开正文核实，不作定论录入。*
2. **Carver 混合波动率 `mixed_vol_calc` 精确源码分叉**（`pst-group/pysystemtrade`）：
   - 计算公式：`vol = slow_ewm * proportion_of_slow_vol + fast_ewvol * (1 - proportion_of_slow_vol)`；
   - **默认配置 `sysdata/config/defaults.yaml`**：`days: 35`、`min_periods: 10`、**`slow_vol_years: 10`**、**`proportion_of_slow_vol: 0.3`**（即 **快 `70%` + 10 年慢均值 `30%`**）；
   - **实盘示例 `systems/provided/rob_system/config.yaml`**：覆盖为 **`slow_vol_years: 20`**、**`proportion_of_slow_vol: 0.35`**（即 **快 `65%` + 20 年慢均值 `35%`**）。直接调用函数而省略 yaml 键时，`slow_vol_years` 会静默回退到 `20` 年。

---

## 3. Kase DevStop（1996）与双滤波换手代理偏差

1. **Cynthia Kase（1996, *Trading with the Odds*, Irwin, ISBN `1-55738-911-X`）**：针对真实波幅右偏分布提出的自适应方差止损思想（实务书，**无同行评审大样本回测**）。公开社区对 `DTR = HHV(H,2) - LLV(L,2)` 及其偏度校正倍数（常见重建约 `1 / 2.2 / 3.6` σ，而非常规 `1/2/3`）互相不一致，且原书公式未直接核验，工程复用前须自行在目标资产真实波幅分布上标定分位数。
2. **Sepp & Lucic（2026-07-21, `arXiv:2607.19497v1` 命题 4.6–4.7）**：衔接库内已有 [趋势跟踪凸性引擎卡](../02-strategies/multi-asset/trend-following-convexity-variance-and-signal-saturation.md)，其解析双滤波（多空 EWMA）信号换手代理在高斯独立假设下不含波动率更新项：**完整流水线在波动跨度 `33` 天时，单滤波实际换手比代理高约 `4%`，而双滤波代理将真实换手低估 `1.6–2.3 倍`**（波动跨度 `250` 天时低估最多 `29%`）。

---

## 4. 失效方式与反面证据

1. **长慢波动锚在危机初段反应迟钝**：将 `30%–35%` 权重压在 `10–20` 年慢均值上能抑制低波期盲目加杠，但在长期低波突然跳入宏观崩盘初期会导致定仓偏大，需配独立杠杆硬顶与熔断保护。
2. **误信信号换手代理而低估摩擦**：使用双滤波（`LS-EWMA`）设计参数时若直接代入纯信号换手代理公式，会系统性低估真实仓位调整成本（幅度可达 `1.6–2.3×`）。

---

## 关联卡片

- [ATR 与波动率估计器家族：Parkinson、Garman-Klass、Rogers-Satchell、Yang-Zhang](atr-and-volatility-estimators.md)
- [趋势跟踪的凸性引擎：方差差恒等式、单日跳空盲区与信号饱和](../02-strategies/multi-asset/trend-following-convexity-variance-and-signal-saturation.md)
- [波动率目标仓位管理](../02-strategies/multi-asset/volatility-targeting.md)
- [止损几何学：固定百分比、ATR 止损、时间止损与追踪锁利的收益分布权衡](../05-risk-portfolio/stop-loss-geometry-and-tail-cost.md)
