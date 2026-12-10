---
id: strat-dispersion-trading
title: "离散度交易（相关性风险溢价）"
domain: 02-strategies
subdomain: options-volatility
kind: strategy
markets: [options, equities]
tags: [options-volatility, dispersion, trading, correlation-risk, vega-neutral, straddle]
evidence: peer-reviewed
sources:
  - "Driessen, J., Maenhout, P. J. & Vilkov, G. (2009). *The Price of Correlation Risk: Evidence from Equity Options.* Journal of Finance, 64(3), 1377-1406."
  - "Meissner, G. (2016). *Correlation Risk Modeling and Management.* Risk Books / Journal of Derivatives."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "卖出宽基指数波动率并按权买入成分股波动率，保持整体 Vega/Delta 近似中性以收割指数隐含相关性持续高于实际相关性的相关性风险溢价；属于多腿高摩擦专业交易台策略，核心风险是危机期相关性趋近 1。"
---

# 离散度交易（相关性风险溢价）

> **核心判断**：离散度交易把纯粹的波动率卖方改造为“相关性卖方”——用买入个股期权对冲掉一部分整体波动率飙升风险，精准收割指数隐含相关性相对实际相关性的结构性溢价；但它绝不是无风险套利：数十条期权腿的高昂买卖价差会吃光小资金收益，且系统性崩盘时相关性飙升至 $0.85+$ 会令空头指数腿亏损远超多头个股腿盈利。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🔴 高级 | 1 至 3 个月（跨财报季周期尤佳） | 指数期权（SPX/NDX/SX5E）+ 核心成分股期权或方差互换 |

## 核心机制与经济逻辑

一个市值加权股票指数的方差不仅取决于成分股各自的波动率，更高度取决于成分股之间的**两两相关性**。Driessen, Maenhout & Vilkov (2009) 发现，美股大盘指数期权的方差风险溢价远高于个股期权——核心驱动力并非个股自身波动被高估，而是市场为**相关性风险（Correlation Risk）** 支付了高昂溢价。

- **宏观对冲买盘推高指数 IV**：机构投资者集中通过买入 SPX/SX5E 指数看跌期权来对冲全市场系统性暴跌，抬高了指数隐含波动率；与此同时，结构化产品（如 Autocallable）和备兑策略在个股端持续卖出期权，相对压低了个股隐含波动率。
- **相关性均值与危机跳跃不对称**：常态市场中成分股受财报与行业分化驱动，实际相关性通常维持在 $0.25\text{–}0.45$；但投资者害怕“危机发生时所有股票齐跌、相关性瞬间跃升至 $0.80\text{–}0.95$”，因此期权市场定价的隐含相关性长期比随后实际相关性高出 $10\text{–}20$ 个百分点。

## 精确信号公式与数学定义

1. **指数方差与平均隐含相关性分解**：设成分股权重为 $w_i$（$\sum_i w_i = 1$），单股波动率为 $\sigma_i$，指数波动率为 $\sigma_I$，则指数方差满足精确恒等式：

$$\sigma_I^2 = \sum_{i=1}^{N} w_i^2 \sigma_i^2 + \sum_{i=1}^{N}\sum_{j \ne i} w_i w_j \sigma_i \sigma_j \rho_{ij}$$

由上式可直接反解出**隐含平均相关性 $\rho_{\text{imp}}$**（在等相关性近似下，忽略对角项 $\sum w_i^2 \sigma_i^2$ 时简化为 $\rho_{\text{imp}} \approx \sigma_I^2 / (\sum_i w_i \sigma_i)^2$）：

$$\rho_{\text{imp}} = \frac{\sigma_{I,\text{imp}}^2 - \sum_{i=1}^{N} w_i^2 \sigma_{i,\text{imp}}^2}{\sum_{i=1}^{N}\sum_{j \ne i} w_i w_j \sigma_{i,\text{imp}} \sigma_{j,\text{imp}}}$$

2. **相关性风险溢价（CRP）与建仓信号**：比较当前隐含相关性 $\rho_{\text{imp},t}$ 与过去 $60$ 日已实现相关性 $\rho_{\text{real},t}$ 的利差（或历史分位数）：

$$\text{CRP}_t = \rho_{\text{imp},t} - \rho_{\text{real},t}$$

当 $\text{CRP}_t > 0.12$（或 $\rho_{\text{imp},t}$ 处于过去 1 年 $70\%$ 以上分位）时，做空指数方差、做多个股方差具有显著正期望。

3. **Vega-Flat 与 Theta-Flat 权重配比**：在标准 **Vega-Neutral 离散度**中，令买入成分股期权篮子的总 Vega 与卖出指数期权的 Vega 相等（设篮子选取前 $M$ 只高流动性龙头股，如 $M = 30\text{–}50$，重归一化权重 $\tilde{w}_i$）：

$$\sum_{i=1}^{M} n_i \mathcal{V}_i = n_I \mathcal{V}_I, \qquad \text{其中 } \frac{n_i \mathcal{V}_i}{n_I \mathcal{V}_I} = \tilde{w}_i \quad \text{或按 } \tilde{w}_i \sigma_{i,\text{imp}} \text{（方差权重）分配}$$

## 组合构建、权重与执行规则

| 关键设计项 | 机构标准实现 | 关键风控考量 |
|---|---|---|
| 标的与篮子构建 | 卖出 SPX（或 NDX）跨式/宽跨式；买入前 30–50 只权重股的平值跨式 | 覆盖 $55\%\text{–}70\%$ 指数权重即可；全量 500 只股的尾部期权点差会毁掉策略 |
| 权重中性方案 | Vega-Neutral（主流）、Variance-Neutral（纯相关性，个股总 Vega 为指数的 $1/\sqrt{\rho}$） | Vega-Neutral 在极端暴跌中仍略带净空 Gamma；Variance-Neutral 更抗崩盘但日常 Theta 损耗更大 |
| Delta 对冲频率 | 每日收盘对冲各成分股与指数 Delta，或设置 $\lvert\Delta_i\rvert > 0.15$ 阈值动态对冲 | 财报发布前后个股大幅跳空会释放多头 Gamma 利润，构成核心正收益来源 |
| 期限与财报日历 | 优先选择 2–3 个月期限且覆盖完整美股财报季的合约，到期前 1–2 周展期 | 财报季个股特异波动放大而指数相对平稳，是离散度最佳收割窗口 |

```python
# 计算隐含平均相关性与 Vega-Neutral 离散度腿张数配比
import numpy as np

def dispersion_setup(w, iv_stocks, vega_stocks, iv_idx, vega_idx, target_idx_vega=50000.0):
    w = np.asarray(w) / np.sum(w)
    diag = np.sum((w * iv_stocks) ** 2)
    off_diag = (np.sum(w * iv_stocks) ** 2) - diag
    rho_imp = (iv_idx ** 2 - diag) / off_diag
    n_idx = -target_idx_vega / vega_idx               # 卖出指数跨式张数
    n_stocks = (w * target_idx_vega) / vega_stocks    # 按权重买入成分股跨式张数
    return float(rho_imp), float(n_idx), n_stocks
```

## 市场摩擦与数据需求

- **多腿点差成本墙**：同时建仓 1 条指数腿 + 50 条个股跨式等于操作 102 个期权合约。即便指数期权点差极窄，二三线成分股期权的相对买卖价差常达 $2\%\text{–}6\%$；若不通过做市商 RFQ 组合打包报价（Package/Combo Order）或场外相关性互换（Correlation Swap）执行，单次建仓点差就可能吃掉整季相关性溢价。
- **跨腿保证金折抵（Portfolio Margin）**：离散度严重依赖跨产品组合保证金（将指数空单与个股多单风险互抵）；在普通 Reg-T 账户中双边独立收取保证金，资金占用效率极低。
- **数据需求**：指数及前 50–100 成分股每日精确权重、历史期权链（含精确股息预期与借券费率，因股息突变会影响欧式/美式看跌期权定价）、个股财报日历以及复权日线收益。

## 学术与实证表现边界

Driessen, Maenhout & Vilkov (2009) 在 1996–2003 年 S&P 100 成分股实证中测得：平均隐含相关性为 $0.43$，而同期已实现相关性仅 $0.32$；做空指数方差并做多个股方差的离散度组合产生极高的理论夏普比率（跨期毛夏普常达 $1.5\text{–}2.5$）。但专业交易台（如 JP Morgan、CBOE 衍生品研究）指出，计入真实个股期权买卖价差、日频 Delta 对冲股票交易费及不完全篮子跟踪误差（Proxy Tracking Error）后，实盘净夏普回落至 $0.7\text{–}1.3$，且策略高度依赖财报季事件波动释放。

## 失效方式与反面证据

1. **系统性危机相关性趋近 1（2008 年、2020 年 3 月、2022 年宏观利率冲击）**：当宏观冲击主导市场时，个股分化消失、所有股票同涨同跌，实际相关性瞬间飙升至 $0.85\text{–}0.95$；指数空头期权的 Gamma/Vega 亏损远超个股多头盈利，导致策略在单周内发生剧烈回撤。
2. **结构性拥挤导致隐含相关性倒挂（2023–2024 年 AI 巨头权重集中）**：近年来大型多策略对冲基金（Pod Shops）大举涌入离散度交易，叠加 NVDA、MSFT、AAPL 等前 7 大科技股占标普权重超 $30\%$，导致个股隐含波动率被买贵、指数隐含相关性屡次被压至 $0.15\text{–}0.20$ 的历史极低位；此时建仓已无安全边际，一旦宏观回调极易触发全行业离散度踩踏平仓（Dispersion Unwind）。
3. **代理篮子跟踪误差（Proxy Error）与美式期权提前行权**：若只买入前 30 只龙头股对冲 SPX 500，当未纳入篮子的中小权重板块爆发集体波动或龙头股出现极端单边时，篮子与指数偏离导致对冲失效；此外个股期权多为美式期权，除息日前后的提前指派风险会打乱 Delta 中性结构。

## 原始研究与文献

- Driessen, J., Maenhout, P. J. & Vilkov, G. (2009). *The Price of Correlation Risk: Evidence from Equity Options.* Journal of Finance, 64(3), 1377-1406.
- Deng, Q. (2008). *Volatility Dispersion Trading.* Working Paper, NYU Stern.

## 关联卡片

[波动率风险溢价（卖出看跌期权）](volatility-risk-premium.md) · [Gamma 对冲（Gamma Scalping）](gamma-scalping.md) · [相关性崩塌与分散化失效](../../05-risk-portfolio/correlation-breakdown-and-diversification.md) · [VIX 期货基差](vix-futures-basis.md)
