---
id: strat-carver-afts-orthogonal-rules-and-cost-gating
title: "Carver《Advanced Futures Trading Strategies》非趋势正交策略谱系与成本淘汰线"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [futures, crypto-perp, multi-asset]
tags: [carver, afts, carry, relative-momentum, asset-class-trend, accel, skew, mean-reversion, cost-gating]
evidence: practitioner
sources:
  - "Carver, R. (2023), Advanced Futures Trading Strategies: 30 fully tested strategies for multiple trading styles and time frames (Harriman House)"
  - "robcarver17/pysystemtrade@bbf5cf8: systems/provided/rules/{carry.py,rel_mom.py,accel.py,cs_mr.py,mr_wings.py,factors.py} & systems/provided/rob_system/config.yaml"
updated: 2026-12-28
summary: "依据 pysystemtrade 官方源码梳理 Carver 2023 非趋势正交子策略（Carry、Relative Momentum、Accel、CS-MR、MR Wings、Neg Skew），并以 BITCOIN vs SP500_micro 实际权重展示成本淘汰快规则。"
---

# Carver《Advanced Futures Trading Strategies》非趋势正交策略谱系与成本淘汰线

> **核心判断**：单靠 `EWMAC` 纯价格趋势不仅在宽幅震荡市长期回撤，还把整个组合暴露在单一因子上。`robcarver17/pysystemtrade` 中对应《Advanced Futures Trading Strategies》（2023）的实盘配置证明，真正抬升组合夏普的不是调优趋势参数，而是**叠加 Carry、相对动量、截面均值回归、加速度与负偏度等低相关正交子策略，并用严格成本门槛把高换手快规则在高费率品种上清零**。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中高阶 | 数日至数季度（多速度组合） | 全球期货、加密永续（经成本筛选与 Carry 映射） |

---

## 1. 官方源码定义的 6 大非趋势 / 扩展子策略（`pysystemtrade@bbf5cf8`）

| 策略规则（源码文件） | 精确数学定义 | 与纯趋势的核心差异 / 风险源 |
| :--- | :--- | :--- |
| **`carry` & `relative_carry`**（`rules/carry.py` L1–41） | `carry = raw_carry.ewm(smooth_days=90).mean()`（年化展期夏普平滑）；`relative_carry = smoothed_carry - median_carry_for_asset_class` | 收获期限结构/贴水收益；**慢崩盘或利率逆转时与趋势同向回撤** |
| **`relative_momentum`**（`rules/rel_mom.py` L4–34） | 资产类内超额规范化价格 $o_t = p^{\text{norm}}_i - p^{\text{norm}}_{\text{class}}$，取窗口 $H$ 平均斜率 `((o - o.shift(H))/H).ewm(span=max(H/4, 2)).mean()`（默认 `H=250`；*注：源码 L11 docstring 误复制为 mean reversion*） | 剔除板块整体 Beta 后抓“强中之强” |
| **`accel`**（`rules/accel.py` L4–10） | `ewmac(price, vol, L, 4L) - ewmac(price, vol, L, 4L).shift(L)`（默认 `L=4`；配置常取 `16/32/64`） | 趋势**二阶导（动量加速度）**，转折更早但噪声与换手更高 |
| **`cross_sectional_mean_reversion`**（`rules/cs_mr.py` L1–29） | 相对收益滚动均值取**负号**：`-(outperformance.diff().rolling(H).mean()).ewm(span=max(H/4, 2)).mean()`（`rob_system` 配 `mrinasset1000`） | 捕捉同一资产类内部长期极端偏离后的均值回归 |
| **`mr_wings`**（`rules/mr_wings.py` L4–11） | 计算快速 `ewmac(L, 4L)` 及滚动标准差（`window=5000`），仅当 `abs(ewmac) >= 3 × std` 时取 **`-ewmac`**，否则输出 `0` | **极端超涨超跌反手均值回归**（平时静默，仅在 3σ 尾部触发） |
| **`factor_trading_rule`（`neg_skew`）**（`rules/factors.py` L6–28；`rob_system/config.yaml` L284–319） | 去均值因子除以稳健波动率后 EWM 平滑（`smooth=45` 或 `90`）；配置使用 `neg_skew`（回看 `180/365` 天），分全市场去均值（`skewabs`）与资产类内去均值（`skewrv`） | 偏度溢价/彩票股厌恶：避开正偏度彩票暴跌，倾斜稳健负偏度；**尾部极端跳跃风险高** |

---

## 2. 成本淘汰线的实盘证据：`BITCOIN` vs `SP500_micro`

直接对照 `systems/provided/rob_system/config.yaml`（`forecast_cap: 20.0`，共 `40` 条子规则）：

| 对比维度 | `SP500_micro`（低成本核心品种，L6150–6190） | `BITCOIN`（高成本/高波动品种，L820–860） |
| :--- | :--- | :--- |
| **活跃非零权重规则数** | **`40 / 40`**（全部启用，`sum = 1.000`） | **`21 / 40`**（**近半快规则被归零**，`sum = 1.003`） |
| **`forecast_div_multiplier` (FDM)** | `1.804` | `1.816` |
| **被归零的代表规则** | 无 | `accel16/32/64`、`assettrend2/4/8`、`breakout10/20/40/80`、`momentum4/8/16`、`normmom2/4/8`、`relmomentum10/20/40` |
| **保留的核心正交规则** | 趋势 + `breakout` + `carry/relcarry` + `skew` + `accel` + `relmom` + `mrinasset1000` | **慢速趋势**（`breakout160/320`、`momentum32/64`、`normmom16–64`、`assettrend16–64`）+ **`carry10–125`/`relcarry`** + **`skewabs/skewrv 180/365`** + **`relmomentum80`** + **`mrinasset1000`** |

**工程铁律**：同一套规则库绝不能对所有品种一视同仁；高交易成本或高滑点标的必须按单笔预期换手成本上限**直接砍掉快速度规则（尤其是 `accel` 与短周期 `breakout/momentum`）**，仅靠 `FDM` 放大分散度无法挽救负期望快规则。

---

## 3. 独立交易员与加密永续迁移边界

1. **Carry 口径映射**：期货的期限结构展期 Carry 在加密永续中没有传统交割月，需替换为**资金费率平滑值（并扣除强平/负费率逼空尾巴）**，不可直接照搬 `carry10/30`。
2. **`neg_skew` 在加密小币上的致命尾险**：传统期货做多负偏度赚取的是温和连续的波动率/流动性补偿；但在山寨币与杠杆盘上，极端负偏度常意味着**归零、脱锚或断头铡崩盘**，绝不可盲目照搬 `skewabs/skewrv`。
3. **资产类内相对规则依赖截面宽度**：`relative_carry`、`relative_momentum`、`cs_mr` 均要求同一板块内有足够多可比标的；若独立交易员仅交易 3–5 个币种或单品种，此类截面规则退化为双品种配对噪声。
4. **`mr_wings` 3σ 的滚动预热陷阱**：`mr_wings.py` L7 使用 `rolling(5000, min_periods=3)`——实盘冷启动若历史不足，极早阶段的标准差估计极不稳定，务必设定充足最小预热期或在无完整历史时禁用。

---

## 关联卡片

- [Rob Carver EWMAC 多速度均线差趋势预测](ewmac-trend-forecast.md)
- [管理期货 CTA 基金层架构：多资产 × 多速度 × 波动率目标 × Carry 互补](managed-futures-cta-architecture.md)
- [跨资产套息与全球套息因子](cross-asset-carry-and-global-carry-factor.md)
- [PySystemTrade 架构评析：Rob Carver 模块化期货 CTA 研究到生产全链路](../../06-research-systems/pysystemtrade-architecture.md)
- [Carver 动态整数仓位优化（Dynamic Optimisation）与跟踪误差缓冲](../../05-risk-portfolio/carver-dynamic-integer-optimisation-and-te-buffering.md)
- [Rob Carver 手工分层配权法（Handcrafting Portfolio Weights）](../../05-risk-portfolio/carver-handcrafting-portfolio-weights.md)
