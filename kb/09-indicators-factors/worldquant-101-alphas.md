---
id: ind-worldquant-101-alphas
title: "WorldQuant 101 公式化 Alpha 体系与衰减规律"
domain: 09-indicators-factors
subdomain: alpha-factors
kind: indicator
markets: [equities, crypto-perp, futures]
tags: [alpha101, formulaic-alpha, cross-sectional, operators, turnover, decay]
evidence: peer-reviewed
sources:
  - "Kakushadze, Z. (2016), 101 Formulaic Alphas, Wilmott Magazine / arXiv:1601.00991"
  - "STHSF/alpha101 (MIT) — 两阶段截面与时序 Alpha101 工程拆解"
  - "Menooker/KunQuant (Apache-2.0) — 向量化 SIMD/GPU 表达式计算引擎"
updated: 2026-12-10
summary: "Kakushadze 公开的 101 个实盘公式化短周期 Alpha 集合，以量价截面排序与时序算子组合为核心，但高换手特性使其极度依赖低摩擦执行且已大幅拥挤衰减。"
---

# WorldQuant 101 公式化 Alpha 体系与衰减规律

> **核心判断**：Alpha101 的真正价值不在直接照搬其中某个公式去实盘，而在于它示范了“基础量价原语 + 时序/截面算子 + 行业中性化”的标准化因子语法与低相关性组合工程。

---

## 1. 算子体系与核心结构族

Alpha101 基于 5 类基础量价输入（`open`, `high`, `low`, `close`, `volume`, `vwap`, `returns`, `adv{d}`）与两类算子正交组合而成：

| 算子类别 | 代表算子 | 数学/工程语义 |
|---|---|---|
| **时序算子 (`ts_`)** | `ts_rank(x, d)`, `ts_argmax(x, d)`, `delta(x, d)`, `decay_linear(x, d)` | 刻画单标的在过去 $d$ 日窗口内的相对位置、极值时间差与线性衰减动量 |
| **截面算子** | `rank(x)`, `scale(x)`, `indneutralize(x, g)` | 剥离量纲并压缩极端值；`indneutralize` 对行业组 $g$ 做去均值 |
| **量价耦合** | `correlation(x, y, d)`, `covariance(x, y, d)` | 捕捉量价背离或共振（如 Alpha#6：`(-1 * correlation(open, volume, 10))`） |

从经济学直觉看，101 个因子中超过 70% 属于**短周期均值回归**（如 `close - vwap` 偏离修复）与**量价背离反转**（如高换手放量滞涨做空），平均持仓期仅 **0.6–6.4 天**。

---

## 2. 工程落地与两阶段计算范式

参考 `STHSF/alpha101` 与 `Menooker/KunQuant` 的生产实践，直接按单只标的双重循环计算会导致内存带宽瓶颈，标准工程做法分为两步：

1. **时序中间变量层**：按标的分组预先计算 `returns`、`vwap`、`adv20` 及各 `ts_*` 窗口统计量，利用算子融合（Operator Fusion）消除 `sum`/`avg`/`stddev` 的重复扫描。
2. **截面合成层**：在指定可交易股票池（排除停牌、ST 与涨跌停不可成交样本）上统一执行 `rank()` 与 `indneutralize()`，避免把流动性枯竭标的的极端排序污染组合权重。

```python
# 典型 Alpha101 风格短周期反转公式结构（以 Alpha#6 / Alpha#12 为例）
# Alpha#6: 量价开盘负相关（量升价跌或放量滞涨反转）
alpha_6 = -1.0 * ts_corr(open_px, volume, window=10)

# Alpha#12: 放量下跌做多、缩量下跌做空
alpha_12 = np.sign(delta(volume, 1)) * (-1.0 * delta(close_px, 1))

# 工程合成前必须做截面去极值（Winsorize）与行业中性化
alpha_clean = indneutralize(winsorize(rank(alpha_6) - 0.5, 0.025), sector)
```

---

## 3. 实战用法与参数边界

- **多因子去相关**：论文统计 101 个因子的平均两两相关性低于 `0.16`，单因子 Sharpe 普遍不高，必须通过等权、IC 加权或正交化合成为综合 Alpha。
- **跨市场迁移边界**：美股/A 股日频中性设计依赖大截面（数百至数千只股票）；迁移至加密永续合约（截面常不足 100 个高流动性标的）时，`rank()` 离散度下降且行业中性（`indneutralize`）需替换为板块或市值分组中性。
- **换手惩罚与缓冲带**：直接按每日全截面排序调仓换手过高，实盘常加入目标权重缓冲带（如仅当新旧目标仓位偏离超过 `15%` 时调仓）或对因子做指数平滑（`decay_linear`）。

---

## 4. 失效方式与反面证据

- **高换手摩擦击穿**：Alpha101 原生换手率极高（日均单边换手常达 40%–100%+），在普通 Taker 费率或高冲击成本下，交易费用可直接吞噬全部毛收益。
- **公开拥挤衰减**：自 2016 年论文公开以来，原始公式（如 Alpha#1、Alpha#6、Alpha#12）在主流股票池的样本外 IC 已显著衰减甚至转负，仅作为表达式挖掘的基准对照（Baseline）与算子模板。
- **VWAP 不可交易幻觉**：部分公式直接用当期 `vwap` 与 `close` 差值做信号并在同根 K 线收盘成交，若未区分执行窗口与信号窗口，会引入隐性前视偏差。

---

## 关联卡片

- [Qlib Alpha158/360 与 KunQuant 表达式因子体系](alpha158-and-expression-engines.md)
- [Barra/Toraniko 多因子风险模型](barra-style-factors.md)
- [指标计算的 6 大工程坑](technical-indicator-computation-pitfalls.md)
- [回测十二大陷阱](../03-backtesting-validation/twelve-backtest-pitfalls.md)
