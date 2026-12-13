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
  - "Meissner, G. (2014). *Correlation Risk Modeling and Management.* Wiley."
  - "Eifert, B. / QVR Advisors. Structured Products and Volatility Supply Flows (practitioner notes)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-11
summary: "卖出宽基指数波动率并按权买入成分股波动率，保持整体 Vega/Delta 近似中性以收割指数隐含相关性持续高于实际相关性的相关性风险溢价；属于多腿高摩擦专业交易台策略，核心风险是危机期相关性趋近 1。"
---

# 离散度交易（相关性风险溢价）

> **核心判断**：离散度交易把纯粹的波动率卖方改造为“相关性卖方”——用买入个股期权对冲掉一部分整体波动率飙升风险，精准收割指数隐含相关性相对实际相关性的结构性溢价；但它绝不是无风险套利：数十条期权腿的高昂买卖价差会吃光小资金收益，且系统性崩盘时相关性飙升至 $0.85+$ 会令空头指数腿亏损远超多头个股腿盈利。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🔴 高级 | 1 至 3 个月（跨财报季周期尤佳） | 指数期权（SPX/NDX/SX5E）+ 核心成分股期权或方差互换 |

## 核心机制与经济逻辑

一个市值加权股票指数的方差不仅取决于成分股各自的波动率，更高度取决于成分股之间的**两两相关性**。Driessen, Maenhout & Vilkov (2009) 发现，美股大盘指数期权的方差风险溢价远高于个股期权——核心驱动力并非个股自身波动被高估，而是市场为**相关性风险（Correlation Risk）** 支付了高昂溢价。

- **宏观对冲买盘推高指数 IV**：机构投资者集中通过买入 SPX/SX5E 指数看跌期权来对冲全市场系统性暴跌，抬高了指数隐含波动率；与此同时，备兑 / 收益类策略在个股端持续卖出期权、相对压低个股隐含波动率，而结构化产品（如 Autocallable）发行方的对冲方向随产品结构与 Vega Flip 状态切换——常规高于敲入位时多呈多头 Vega 并向市场供给波动率，而在 Vega Flip 触发时（见下文第 4 条指数端追买）或 2025–2026 年高存量个股/Worst-of 偏度对冲流下（见 [期权相对价值交易台闭环](relative-value-vol-trading-desk-workflow-and-sizing.md) §6）则转为净买入波动率。
- **相关性均值与危机跳跃不对称**：常态市场中成分股受财报与行业分化驱动，已实现相关性显著低于危机水平（Driessen et al. 2009 S&P 100 样本均值约 $28.88\%$，日频范围约 $0.10\text{–}0.50$）；但投资者防范“危机发生时所有股票齐跌、相关性瞬间跃升至高位”，因此期权市场定价的隐含相关性（同期均值约 $46.68\%$）长期系统性高于随后实际相关性。

## 精确信号公式与数学定义

1. **指数方差与平均隐含相关性分解**：设成分股权重为 $w_i$（$\sum_i w_i = 1$），单股波动率为 $\sigma_i$，指数波动率为 $\sigma_I$，则指数方差满足精确恒等式：

$$\sigma_I^2 = \sum_{i=1}^{N} w_i^2 \sigma_i^2 + \sum_{i=1}^{N}\sum_{j \ne i} w_i w_j \sigma_i \sigma_j \rho_{ij}$$

由上式可直接反解出**隐含平均相关性 $\rho_{\text{imp}}$**（在等相关性近似下，忽略对角项 $\sum w_i^2 \sigma_i^2$ 时简化为 $\rho_{\text{imp}} \approx \sigma_I^2 / (\sum_i w_i \sigma_i)^2$）：

$$\rho_{\text{imp}} = \frac{\sigma_{I,\text{imp}}^2 - \sum_{i=1}^{N} w_i^2 \sigma_{i,\text{imp}}^2}{\sum_{i=1}^{N}\sum_{j \ne i} w_i w_j \sigma_{i,\text{imp}} \sigma_{j,\text{imp}}}$$

2. **相关性风险溢价（CRP）与建仓信号**：比较当前隐含相关性 $\rho_{\text{imp},t}$ 与过去 $60$ 日已实现相关性 $\rho_{\text{real},t}$ 的利差（或历史分位数）：

$$\text{CRP}_t = \rho_{\text{imp},t} - \rho_{\text{real},t}$$

常见建仓过滤会要求 $\text{CRP}_t$ 处于正值高位（例如 $> 0.12$ 或 $\rho_{\text{imp},t}$ 位于过去 1 年 $70\%$ 以上分位的经验阈值），以预留多腿点差与跟踪误差的安全边际（具体阈值属经验参数，需结合实时点差与样本外检验设定）。

3. **三种常见配比必须区分清楚**（混用是本策略最常见的记账错误）。设 $N$ 为方差名义、$V$ 为 Vega 名义，两者由 $V = 2\sigma N$ 换算：

   - **Vega-Flat**（Vega 中性）：$\sum_i n_i\mathcal{V}_i = |n_I|\mathcal{V}_I$（$n_I < 0$ 为卖出指数张数），即个股期权篮子总 Vega 等于指数期权空头 Vega，按重归一化权重 $\tilde w_i$ 分配到各腿。这是执行层最常用的口径。
   - **线性权重方差中性**（$N_i = w_i N_I$）：等波动率近似 $\sigma_I \approx \sqrt{\rho}\,\bar\sigma$ 下，个股腿与指数腿的 Vega 名义之比满足 $\sum_i V_i / V_I \approx \bar\sigma/\sigma_I \approx 1/\sqrt{\rho} > 1$。也就是说**方差中性不等于 Vega 中性**，个股腿的总 Vega 必然是指数腿的 $1/\sqrt{\rho}$ 倍。
   - **平方权重纯相关性**（$N_i = w_i^2 N_I$）：个股对角项 $\sum_i w_i^2\sigma_i^2$ 与指数方差的对角项精确抵消，剩下的是纯 $-\rho$ 已实现方差敞口。

4. **两种方差配比的净损益分解与等价性**。设期初隐含相关性 $\rho_0$、执行价固定，等波动率近似（$\sigma_i = \bar\sigma$）下，**已实现方差净敞口**（多头个股腿减去空头指数腿，不含期初执行价项）满足：

$$\text{RV}_{\text{net}} = \sum_i N_i \sigma_i^2 - N_I \sigma_I^2 = \begin{cases} N_I\Big[\sum_i w_i(1-w_i)\sigma_i^2 - \sum_{i\ne j}w_i w_j \sigma_i \sigma_j \rho_{ij}\Big] \xrightarrow{\,\sigma_i=\bar\sigma\,} N_I\Big(1-\sum_i w_i^2\Big)\bar\sigma^2(1-\rho), & N_i = N_I w_i \\ -N_I\sum_{i\ne j}w_i w_j \sigma_i \sigma_j \rho_{ij} \xrightarrow{\,\sigma_i=\bar\sigma\,} -N_I\Big(1-\sum_i w_i^2\Big)\bar\sigma^2\rho, & N_i = N_I w_i^2 \end{cases}$$

   加上期初执行价项 $\big(N_I K_I^2 - \sum_i N_i K_i^2\big)$ 后得到总损益 $\text{PnL}_{\text{total}} = \text{RV}_{\text{net}} + \big(N_I K_I^2 - \sum_i N_i K_i^2\big)$。含义分两层：

   - **两者对 $\rho$ 均为线性敞口**：当各腿波动率相等且期初执行价均按 $K_i=\bar\sigma$、$K_I^2=\big(\sum w_i^2 + (1-\sum w_i^2)\rho_0\big)\bar\sigma^2$ 平价锁定时，两种配比的总损益严格坍缩为**同一个线性相关性赌注** $N_I(1-\sum_i w_i^2)\bar\sigma^2(\rho_0-\rho)$——在极端 $\rho \to 1$ 时的最大亏损均为 $N_I(1-\sum_i w_i^2)\bar\sigma^2(1-\rho_0)$。数值例（$N_I=1$、$\bar\sigma=0.25$、$w=0.5/0.5$、$\rho_0=0.50$）：$\rho=0.30$ 得 $+0.00625$、$\rho=0.95$ 得 $-0.01406$，与闭式一致。
   - **真实差异来源**：两种配比并非“谁更抗崩盘”，差异来自两处——一是单票方差风险溢价（$\sigma_i^2 \ne K_i^2$）的净暴露权重不同（差值为 $N_I\sum_i(w_i-w_i^2)(\sigma_i^2-K_i^2)$），二是在期权（跨式/宽跨式）而非纯方差互换实现下，不同腿数配比在价格大幅移动时的路径 Gamma 与 Theta 衰减结构不同。

## 组合构建、权重与执行规则

| 关键设计项 | 机构标准实现 | 关键风控考量 |
|---|---|---|
| 标的与篮子构建 | 卖出 SPX（或 NDX）跨式/宽跨式；买入前 30–50 只权重股的平值跨式 | 覆盖 $55\%\text{–}70\%$ 指数权重即可；全量 500 只股的尾部期权点差会毁掉策略 |
| 权重中性方案 | Vega-Flat（主流执行口径）、线性方差中性（个股总 Vega 约是指数的 $1/\sqrt{\rho}$）、平方权重纯相关性（抵消对角项） | 三者对单票方差溢价的暴露权重与路径 Gamma/Theta 结构不同，不可混记口径 |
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

Driessen, Maenhout & Vilkov (2009) 在 1996–2003 年 S&P 100 成分股样本上测得：平均隐含相关性 $IC \approx 46.68\%$、平均已实现相关性 $RC \approx 28.88\%$，溢价差约 $17.8$ 个百分点（隐含均值高出已实现约 $61.6\%$）；日频隐含相关性在约 $0.20\text{–}0.95$ 区间波动，已实现相关性约 $0.10\text{–}0.50$；滞后隐含相关性可解释约 $35\%$ 的未来已实现相关性时序变异。

学术组合的毛收益几乎全部来自相关性溢价本身。计入个股期权双边点差、日频 Delta 对冲摩擦与代理篮子跟踪误差（Proxy Tracking Error）后，净收益对样本之外的成本假设高度敏感——本卡因此不给出普适的夏普区间。策略收益高度依赖财报季的事件波动释放。

还有一条关键实证限定：个股方差风险本身基本没有被显著定价，指数方差风险溢价几乎完全由相关性风险驱动。这既是离散度策略存在的经济学理由，也是单卖个股波动率长期不赚钱的原因。

## 失效方式与反面证据

1. **系统性危机相关性趋近 1（2008 年、2020 年 3 月、2022 年宏观利率冲击）**：当宏观冲击主导市场时，个股分化消失、所有股票同涨同跌，实际相关性瞬间飙升至 $0.85\text{–}0.95$；指数空头期权的 Gamma/Vega 亏损远超个股多头盈利，导致策略在单周内发生剧烈回撤。
2. **结构性拥挤导致隐含相关性倒挂（2023–2024 年 AI 巨头权重集中）**：近年来大型多策略对冲基金（Pod Shops）大举涌入离散度交易，叠加 NVDA、MSFT、AAPL 等前 7 大科技股占标普权重超 $30\%$，导致个股隐含波动率被买贵、指数隐含相关性屡次被压至 $0.15\text{–}0.20$ 的历史极低位；此时建仓已无安全边际，一旦宏观回调极易触发全行业离散度踩踏平仓（Dispersion Unwind）。
3. **代理篮子跟踪误差（Proxy Error）与美式期权提前行权**：若只买入前 30 只龙头股对冲 SPX 500，当未纳入篮子的中小权重板块爆发集体波动或龙头股出现极端单边时，篮子与指数偏离导致对冲失效；此外个股期权多为美式期权，除息日前后的提前指派风险会打乱 Delta 中性结构。
4. **供给端同侧踩踏（从业者定性机制）**：在 `practitioner` 供给视角下（Eifert / QVR），Autocallable 发行方在标的跌近敲入障碍、发生 Vega Flip 后可能被迫在跌势中顺势卖现货并**追买指数波动率**回补空头 Vega，方向上与离散度策略被迫止损平仓（买回空头指数腿、卖出多头个股腿）同侧共振，危机中易放大指数 IV 飙升并触发踩踏（机制边界见 [波动率曲面、远期方差与做市商 Gamma 流向](vol-surface-rv-forward-vol-vvix-and-dealer-flows.md)）。

## 原始研究与文献

- Driessen, J., Maenhout, P. J. & Vilkov, G. (2009). *The Price of Correlation Risk: Evidence from Equity Options.* Journal of Finance, 64(3), 1377-1406.
- Deng, Q. (2008). *Volatility Dispersion Trading.* Working Paper, NYU Stern.

## 关联卡片

[波动率风险溢价（卖出看跌期权）](volatility-risk-premium.md) · [Gamma 对冲（Gamma Scalping）](gamma-scalping.md) · [相关性崩塌与分散化失效](../../05-risk-portfolio/correlation-breakdown-and-diversification.md) · [VIX 期货基差](vix-futures-basis.md) · [动态对冲的影子希腊字母与 RV 估计器](dynamic-hedging-shadow-greeks-and-rv-estimators.md) · [波动率曲面、远期方差与做市商 Gamma 流向](vol-surface-rv-forward-vol-vvix-and-dealer-flows.md) · [期权相对价值交易台闭环](relative-value-vol-trading-desk-workflow-and-sizing.md)
