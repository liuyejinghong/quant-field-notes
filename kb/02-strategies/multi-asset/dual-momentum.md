---
id: strat-dual-momentum
title: "双动量"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset]
tags: [multi-asset, dual, momentum, asset-allocation, trend-following, tactical]
evidence: peer-reviewed
sources:
  - "Antonacci, G. (2014). *Dual Momentum Investing: An Innovative Strategy for Higher Returns with Lower Risk.* McGraw-Hill."
  - "Antonacci, G. (2012). *Risk Premia Harvesting Through Dual Momentum.* Journal of Management & Entrepreneurship."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "双动量将跨市场相对强弱与绝对超额收益过滤串联，本质是仅含两只风险资产与一只避险债的极简门控轮动；低换手、容量大，但极度依赖少数历史熊市切换且对单一避险债的股债同跌高度脆弱。"
---

# 双动量

> **核心判断**：双动量（GEM）并非高频 Alpha 引擎，而是将“跨区域相对动量”与“现金门槛绝对动量”串联的尾部截断器；其历史夏普优势高度集中于 2000、2008 等慢熊切换，一旦遭遇股债同跌或 V 型快跌，二值全仓切换机制会产生显著择时损耗。

| 维度 | 机构实务画像 |
|---|---|
| 难度与定位 | 🟢 规则极简 / 战术资产配置（TAA）与尾部防御卫星仓 |
| 调仓频率 | 月末单次评估（年化单边换手约 1.3–2.0 倍，历史平均每年切换 1–2 次） |
| 核心标的池 | 美股大盘（SPY/IVV）、非美发达/全球除美（VEU/EFA）、综合债或短债（AGG/IEF/SHY）、无风险基准（BIL） |
| 典型容量 | 百亿美元级（底层为全球流动性最深的一级指数 ETF） |

## 核心机制与经济逻辑

经典纯多头相对动量（在美股与海外股市间择强）在系统性熊市中仍被迫满仓“跌得稍慢的输家”；而纯绝对动量（时间序列动量）在牛市中无法捕捉区域轮动溢价。双动量（Global Equities Momentum, GEM）采用两阶段决策树：

1. **相对动量（Relative Momentum）**：利用跨区域资本流动惯性、宏观周期错位（美元强弱与欧美盈利周期差异）及机构再平衡滞后，在两个广基权益市场中只持有过去一年表现更强的一方。
2. **绝对动量（Absolute Momentum）**：当胜出权益市场过去 12 个月总收益仍跑输无风险国库券时，意味着风险资产处于下行趋势与高波动区制，策略将 100% 仓位切换至防御性债券，借债市避险凸性（Flight-to-Quality）截断左尾回撤。

## 精确信号与数学定义

设 $P_i(t)$ 为资产 $i \in \{\text{US}, \text{INTL}, \text{BOND}, \text{RF}\}$ 在第 $t$ 个月末的**含股息复权净值（Total Return Index）**，回看窗口为 $L$ 个月（Antonacci 原版取 $L=12$）。定义过去 $L$ 个月累计总收益与超额收益：

$$R_i(t, L) = \frac{P_i(t)}{P_i(t-L)} - 1, \qquad ER_i(t, L) = R_i(t, L) - R_{\text{RF}}(t, L)$$

月末 $t$ 决定下月 $[t, t+1]$ 的全仓配置权重 $w(t+1)$：

$$w(t+1) = \begin{cases} \mathbf{e}_{\text{US}}, & \text{if } ER_{\text{US}}(t, L) > 0 \;\land\; R_{\text{US}}(t, L) \ge R_{\text{INTL}}(t, L) \\ \mathbf{e}_{\text{INTL}}, & \text{if } ER_{\text{INTL}}(t, L) > 0 \;\land\; R_{\text{INTL}}(t, L) > R_{\text{US}}(t, L) \\ \mathbf{e}_{\text{BOND}}, & \text{if } \max\bigl(ER_{\text{US}}(t, L),\, ER_{\text{INTL}}(t, L)\bigr) \le 0 \end{cases}$$

### 工程化改进：消除单一时点与单一窗口运气（Timing Luck）

原版 GEM 的最大统计隐患是 **二值全仓跳变** 与 **月末单一观测日运气**（Rebalance Timing Luck，Hoffstein et al. 实证指出同一规则在月中不同日期调仓，年化收益离散度可达 150–300 bps）。机构化落地通常做三项稳健化处理：

| 维度 | 原版 Antonacci GEM | 机构稳健化改版 | 解决的问题 |
|---|---|---|---|
| 回看窗口 $L$ | 单一 12 个月 | 等权复合 $L \in \{6, 9, 12\}$ 个月（或 1–12 月平均） | 消除单一窗口基数效应与参数过拟合 |
| 切换方式 | 0% / 100% 全仓跳变 | 按多窗口信号投票比例分档配权（如 0/33/67/100%） | 降低边界噪音导致的单月满仓误切 |
| 调仓批次 | 固定月末收市一次性切换 | 4 份周度交错 Tranche（每周滚 1/4 仓位） | 显著压缩月末调仓运气与事件日跳空风险 |
| 防御资产 | 单一长久期综合债（AGG） | AGG 与短期国库券（SHY/BIL）间再加一层绝对动量 | 避免 2022 年高通胀加息周期的股债双杀 |

```python
# 多窗口平滑 + 避险腿二次过滤的双动量信号骨架
def dual_momentum_weights(tr_prices, lookbacks=(126, 189, 252)):
    w = {"US": 0.0, "INTL": 0.0, "AGG": 0.0, "BIL": 0.0}
    step = 1.0 / len(lookbacks)
    for L in lookbacks:
        r = tr_prices.iloc[-1] / tr_prices.iloc[-1 - L] - 1.0
        leader = "US" if r["US"] >= r["INTL"] else "INTL"
        if r[leader] > r["BIL"]:
            w[leader] += step
        else:
            safe = "AGG" if r["AGG"] > r["BIL"] else "BIL"
            w[safe] += step
    return w
```

## 摩擦与容量现实

- **交易与冲击成本**：核心标的（SPY、VEU/EFA、AGG、BIL）在美股常规时段买卖价差仅 1–2 bps，单边全口径摩擦（价差 + 佣金 + 市场冲击）通常低于 5 bps；年化换手仅 1.5 倍左右，**交易成本不是瓶颈**，策略容量可达百亿美元级别。
- **数据复权与分红陷阱**：必须使用**含分红再投资的总回报序列**计算 12 个月收益。海外股票 ETF（VEU/EFA）股息率常比美股（SPY）高 1.5%–2.5%，若误用纯价格序列（Price Return），会系统性低估非美资产的相对动量并触发错误切换。
- **税收拖累与跳空执行**：对美股应税账户，频繁全仓切换会提前实现短期资本利得税（年化拖累可达 80–150 bps）；若在月末收盘前 15 分钟通过 MOC（Market-on-Close）或 TWAP 执行，可避开次日开盘跳空与回测收盘价之间的执行偏差。

## 失效方式与反面证据

1. **极低有效样本数与少数切换主导（Low Breadth & Regime Luck）**：全策略仅有 3 只底层资产，1974–2023 近 50 年间绝对动量仅触发约 20 次风险避险切换。其相对于 60/40 组合或纯美股的超额夏普，高度集中在 2000–2002 互联网泡沫破裂与 2008 金融危机两次持续超过 12 个月的慢熊；一旦剔除这两段样本，策略的样本外统计显著性大幅衰减，极易高估真实信息比率。
2. **高通胀股债同跌击穿避险假设（2022 范式失效）**：原版 GEM 默认权益走弱时综合债券（AGG）具备负相关保护。2022 年美联储激进加息周期中，SPY 触发绝对动量退出信号后策略满仓切入 AGG，而 AGG 同年录得约 -13% 的历史级回撤，导致双动量遭遇“股跌接刀、债跌再亏”的双向击穿——这也是必须对防御腿叠加短债/现金二次动量过滤的直接实证教训。
3. **V 型暴跌与高位横盘的双向“锯齿损耗”（Whipsaw）**：12 个月慢速过滤器对急速崩盘与急速反弹天然滞后。例如 2020 年 3 月疫情闪崩中，月末信号在底部附近切出股市，待 12 个月收益重新转正时已错过大片反弹；而在 2011、2015–2016 等高位宽幅震荡年中，信号在阈值附近反复穿越，形成典型的“低位止损、高位追回”负向收益差。
4. **单极市场长周期跑输与追踪误差（Benchmark Risk）**：2010–2024 年美股长期单边领跑全球，相对动量多数时间停留在 SPY，任何短暂切换至 EFA/AGG 的误触发都会造成显著跑输基准（Tracking Error 可达 6%–10%），在机构委托与散户实盘中极易引发“在策略最差年份弃用”的行为失效。

## 原始研究与文献

- Antonacci, G. (2014). *Dual Momentum Investing: An Innovative Strategy for Higher Returns with Lower Risk.* McGraw-Hill.
- Antonacci, G. (2012). *Risk Premia Harvesting Through Dual Momentum.* Journal of Management & Entrepreneurship.
- Hoffstein, C., Sibears, J. & Faber, N. (2019). *Two Centuries of Multi-Asset Momentum (Equities, Bonds, Currencies, Commodities, Sectors and Indexes).* / Newfound Research on Rebalance Timing Luck.

## 关联卡片

[时间序列动量（趋势跟踪）](time-series-momentum.md) · [趋势过滤资产配置（10 个月均线）](trend-filter-asset-allocation.md) · [价值 + 动量无处不在](value-and-momentum-everywhere.md) · [波动率管理组合](volatility-targeting.md) · [风险平价](risk-parity.md) · [横截面动量](../equities/cross-sectional-momentum.md) · [六层防过拟合审计](../../03-backtesting-validation/overfitting-six-layer-audit.md) · [换手缓冲与交易限速](../../05-risk-portfolio/buffering-and-turnover-speed-limit.md)
