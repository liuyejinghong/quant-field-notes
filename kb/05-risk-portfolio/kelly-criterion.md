---
id: risk-kelly-criterion
title: "凯利公式与机构仓位管理"
domain: 05-risk-portfolio
subdomain: position-sizing
kind: concept
markets: [multi-asset]
tags: [risk, position-sizing, kelly-criterion, fractional-kelly, volatility-targeting, drawdown, leverage]
evidence: peer-reviewed
sources:
  - "Kelly, J. L. (1956). A New Interpretation of Information Rate. Bell System Technical Journal."
  - "Thorp, E. O. (2006). The Kelly Criterion in Blackjack, Sports Betting, and the Stock Market. Handbook of Asset and Liability Management."
  - "MacLean, L. C., Thorp, E. O., & Ziemba, W. T. (2011). The Kelly Capital Growth Investment Criterion. World Scientific."
  - "Carver, R. (2026-11), Why optimising for the left tail of outcomes is like playing chess, qoppac, https://qoppac.blogspot.com/2026/11/why-optimising-for-left-tail-of.html"
  - "Carver, R. (2025-02), How much should we get paid for skew risk?, qoppac, https://qoppac.blogspot.com/2025/02/how-much-should-we-get-paid-for-skew.html"
  - "Carver, R. (2024-12), Probabilistic Kelly with regular withdrawals, qoppac（2016 起草、2024-12 发布）, https://qoppac.blogspot.com/2016/03/taking-income-from-your-trading-account.html"
updated: "2026-12-19"
summary: "凯利公式给出了长期复利增长率最大的理论仓位上限，但参数估计误差与厚尾会让全凯利沦为爆仓加速器；实盘须采用分数凯利，并与波动率目标及等风险贡献协同使用。"
---

# 凯利公式与机构仓位管理

> **核心判断**：信号决定你有没有正期望，仓位决定你能不能活着兑现期望；全凯利是数学上的**增长上界而非实盘目标**，一旦因高估优势导致下注超过 $2f^*$，哪怕策略拥有真实正收益也必然长期归零。

## 凯利公式的三类标准形式

### 1. 离散二元下注与非对称赔率

设每次下注赢的概率为 $p$、赔率为 $b$（赢赚 $b$ 倍本金），输的概率为 $q = 1 - p$（输掉 $a$ 比例本金，标准全损下注取 $a=1$），最大化对数财富增长率 $\mathbb{E}[\ln(1 + f R)]$ 得到：

$$f^* = \frac{p}{a} - \frac{q}{b} \;\xrightarrow{a=1}\; f^* = p - \frac{q}{b} = \frac{bp - q}{b}$$

示例：胜率 $p = 0.55$、赔率 $b = 1.0$ 时，$f^* = 0.55 - 0.45 = 10\%$；而在二元预测市场以价格 $q_m$ 买入 `Yes`（$b = (1-q_m)/q_m$），简化为 $f^* = (p - q_m)/(1 - q_m)$。

### 2. 连续收益与多资产组合凯利

对超额年化收益为 $\mu$、波动率为 $\sigma$ 的连续收益流，其复利增长率为 $g(f) = r_f + f\mu - \frac{1}{2}f^2\sigma^2$。令 $\mathrm{d}g/\mathrm{d}f = 0$ 得单资产与多资产向量解：

$$f^* = \frac{\mu}{\sigma^2} = \frac{\text{SR}}{\sigma}, \qquad \mathbf{f}^* = \boldsymbol{\Sigma}^{-1}\boldsymbol{\mu}$$

例如：某策略年化超额收益 $\mu = 8\%$、波动率 $\sigma = 16\%$（$\text{SR} = 0.5$），全凯利要求 $f^* = 0.08 / 0.16^2 = 3.125$ 倍杠杆——这恰好解释了为何不加约束的全凯利在实盘极其危险。

### 3. 分数凯利的增长–回撤权衡

取仓位 $f = c \cdot f^*$（$c > 0$），复利增长率相对全凯利最优值 $g^* = \frac{\mu^2}{2\sigma^2}$ 满足抛物线对称律，而最大回撤触及比例 $D$ 的渐近概率呈幂律改善：

$$\frac{g(c)}{g^*} = 2c - c^2, \qquad P(\text{MaxDD} \ge D) \approx (1 - D)^{\frac{2}{c} - 1}$$

| 凯利系数 $c$ | 长期增长率保留比例 | 组合波动率比例 | 生涯遭遇 $\ge 50\%$ 腰斩概率 | 实盘定位 |
|---|---|---|---|---|
| **0.25（四分之一凯利）** | $43.75\%$ | $25\%$ | 约 $0.78\%$（$0.5^7$） | 强估计不确定性、高相关性加密/多策略组合 |
| **0.50（半凯利）** | **$75.00\%$** | **$50\%$** | **约 $12.5\%$（$0.5^3$）** | 机构单策略最常用上限（性价比最高点） |
| **1.00（全凯利）** | $100.00\%$ | $100\%$ | $50.0\%$（$0.5^1$） | 仅作理论天花板，几乎不在真实资金上运行 |
| **2.00（双倍凯利）** | **$0.00\%$（零增长）** | $200\%$ | 趋近 $100\%$ | 任何高于 $2f^*$ 的仓位都将把正优势变成必然破产 |

## 主流仓位管理方法横向对比

| 仓位方法 | 核心计算规则 | 优点与适用场景 | 核心短板 |
|---|---|---|---|
| **固定分数 / 固定风险（%R）** | 单笔止损额 $= k\% \cdot \text{Equity}$（典型 $k \in [0.5\%, 2\%]$） | 极简、自带盈利加仓与亏损缩仓；适合离散趋势/突破策略 | 忽视波动率聚集与多标的横向相关性 |
| **波动率目标（Vol Targeting）** | $w_t = \frac{\sigma_{\text{target}}}{\hat{\sigma}_t} \cdot s_t$（典型 $\sigma_{\text{target}} = 10\%\text{--}20\%$） | 不依赖脆弱的 $\hat{\mu}$ 估计；自动在危机高波期降杠杆 | 信号强度不变时若极端闪崩先于 $\hat{\sigma}_t$ 发生仍会承压 |
| **等风险贡献（ERC / Risk Parity）** | 各资产边际风险贡献 $w_i (\boldsymbol{\Sigma}\mathbf{w})_i$ 相等 | 防止单一高波标的垄断组合风险，适合多资产配置 | 危机下相关性跳向 1 时分散化迅速衰减 |
| **分数凯利（Fractional Kelly）** | $f = c \cdot \hat{\mu}/\hat{\sigma}^2$（$c \in [0.25, 0.5]$） | 唯一直接最大化长期几何复利的框架 | 对 $\hat{\mu}$ 误差极度敏感；高估 2 倍优势即退化为双倍凯利 |

## 考虑参数不确定性的贝叶斯收缩凯利

当 $\mu$ 来自有限样本估计且估计方差为 $s_\mu^2 = \hat{\sigma}^2 / n$ 时，对未知参数积分后的贝叶斯最优凯利仓位会自动收缩：

$$f^*_{\text{shrink}} \approx \frac{\hat{\mu}}{\hat{\sigma}^2 + s_\mu^2} = \frac{f^*_{\text{naive}}}{1 + 1/n_{\text{eff}}}$$

```python
def safe_fractional_kelly(mu_ann, sigma_ann, n_years, fraction=0.35, max_leverage=2.0):
    """结合估计不确定性收缩与硬杠杆上限的实盘分数凯利仓位计算。"""
    if mu_ann <= 0 or sigma_ann <= 0:
        return 0.0
    var_est_mu = (sigma_ann ** 2) / max(n_years, 0.5)
    kelly_shrunk = mu_ann / (sigma_ann ** 2 + var_est_mu)
    return min(fraction * kelly_shrunk, max_leverage)
```

## 概率凯利、偏度定价与提款（practitioner）

Carver 把凯利目标从“最大化中位终值”推广为“最大化指定分布分位点”，并讨论偏度与提款（作者自述合成高斯/混合高斯与蒙特卡洛，非同行评审）：

- **分位点框架**：最大化中位终值即经典 Kelly；最大化 1% 极左尾接近极端 minmax 思路（作者类比象棋/博弈论），而 10%–25% 左尾是作者更偏好的实务区间；1% 极左尾的 bootstrap 估计已超出可靠范围。
- **偏度风险的价格是二阶小量**：在有杠杆的高斯世界，标准差风险的价格为零（只看 SR 即可）；引入偏度后，5 单位偏度在 Kelly 投资者、SR≈0.52 时只值不到 3bp SR，高 SR 时最多约 6bp SR。传统趋势“+0.5 偏度换 −0.30 SR”被作者称“约贵 50 倍”；原文量纲存在歧义（按 0.30 SR = 3,000bp 折算应约为 5,000 倍），详见 [概率凯利、定期提款与偏度/左尾风险定价](probabilistic-kelly-withdrawals-and-skew-pricing.md)。
- **最优杠杆随偏度变化**：偏度会小幅改变最优杠杆（低 SR 约从 2.7 到 3.7、高 SR 约从 4.2 到 5.6；10% 分位投资者高 SR 约 1.7 到 2.8），但幅度远不足以合理化牺牲大量 SR。
- **定期提款不改变最优杠杆**：确定性情形下最优杠杆与提款率无关（SR 0.5、5% rf、10 年时提款约 18% 仍可保本，20% 则任何杠杆都不保本）；概率提款会显著压低可持续提款率，基准表见 [概率凯利、定期提款与偏度定价](probabilistic-kelly-withdrawals-and-skew-pricing.md)。

## 失效方式与反面证据

1. **样本内夏普高估导致的隐性「超双倍凯利」**：回测因为数据窥探算出 $\widehat{\text{SR}} = 1.6$，团队谨慎地用了「半凯利」；但实盘真实夏普只有 $0.35$，名义上的 $0.5 \times f^*_{\text{hat}}$ 实际等于真实世界的 $2.3 \times f^*_{\text{true}}$，复利增长率直接翻负并持续失血。
2. **厚尾跳跃击穿连续凯利假设**：连续凯利公式 $f^* = \mu/\sigma^2$ 依赖二阶泰勒展开（忽略三阶偏度与四阶峰度）；在卖期权、加密永续高杠杆或套息策略中，一次 $-30\%$ 闪崩跳空可以直接在 $1\times$ 凯利下触发强平，根本等不到长期收敛。
3. **多策略独立算凯利忽略相关矩阵 $\boldsymbol{\Sigma}$**：对 5 个表面不同的加密山寨币策略各自按单资产半凯利分配 $1\times$ 杠杆，总名义敞口达 $5\times$；一旦比特币暴跌导致山寨币相关性跃升至 $0.9$，组合实际处于严重超凯利状态。
4. **忽略融资成本与维持保证金路径依赖**：套用无摩擦凯利杠杆，未扣除永续资金费率、借贷利率或交易所阶梯维持保证金率（MMR），在连续逆风期因强平或 ADL 提前出局。
5. **反向加仓序列就是反凯利**：马丁格尔“越亏越加倍”等价于让有效凯利系数随回撤递增，必然穿过 $2f^*$ 的零增长边界；反马丁 / 金字塔只加浮盈仓，则是凯利“按余额比例下注”的离散化。有限资金下的破产概率与每周期期望推导见[马丁格尔 / DCA / 反马丁仓位卡](martingale-dca-anti-martingale-sizing.md)。

## 关联卡片

- [波动率拖累与杠杆衰减](volatility-drag-and-leverage-decay.md)
- [期货与保证金仓位计算](futures-and-margin-sizing.md)
- [回撤熔断与退出纪律](drawdown-circuit-breakers-and-exit.md)
- [波动率目标策略](../02-strategies/multi-asset/volatility-targeting.md)
- [相关性崩溃与分散化失效](correlation-breakdown-and-diversification.md)
- [马丁格尔、定投 DCA 与反马丁加仓（马丁格尔 = 反凯利）](martingale-dca-anti-martingale-sizing.md)
- [交易者的概率论](../01-foundations/probability.md)
- [量化核心术语表](../01-foundations/glossary.md)
- [概率凯利、定期提款与偏度/左尾风险定价](probabilistic-kelly-withdrawals-and-skew-pricing.md)
- [生命周期动态杠杆、时间分散风险与退休序列风险（Lifecycle Investing）](lifecycle-investing-temporal-diversification-and-sequence-risk.md)
