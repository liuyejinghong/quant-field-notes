---
id: strat-value-and-momentum-everywhere
title: "价值 + 动量无处不在"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset]
tags: [multi-asset, value, and, momentum, everywhere, cross-asset, factor-investing]
evidence: peer-reviewed
sources:
  - "Asness, C. S., Moskowitz, T. J. & Pedersen, L. H. (2013). *Value and Momentum Everywhere.* Journal of Finance, 68(3), 929–985."
  - "Moskowitz, T. J., Ooi, Y. H. & Pedersen, L. H. (2012). *Time Series Momentum.* Journal of Financial Economics, 104(2)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "在八大市场横截面上同步构建市场中性价值与动量多空组合，利用二者约 -0.4 至 -0.6 的结构性负相关实现低相关性风险对冲，但受共同流动性冲击与跨资产因子自由度约束。"
---

# 价值 + 动量无处不在

> **核心判断**：价值与动量并非仅属于股票的局部异象，而是横跨股票、国家股指、主权债、外汇与商品的全球共同因子结构；单看任一风格都存在数年级漫长回撤，真正的机构级红利来自二者约 $-0.4$ 到 $-0.6$ 的深度负相关——50/50 风险等权组合在不牺牲期望收益的前提下大幅压缩尾部回撤并提升夏普比率。

| 维度 | 机构实务画像 |
|---|---|
| 难度与定位 | 🟡 中高阶 / 机构级多资产替代风险溢价（ARP）核心底座 |
| 调仓频率 | 月度再平衡（动量年化换手约 1.5–2.5 倍，价值约 0.4–0.8 倍，合并组合因内部轧差换手显著降低） |
| 覆盖资产池 | 4 个个股市场（美、英、欧、日）+ 4 个宏观跨资产市场（国家股指、G10 利率债、G10 外汇、大宗商品期货） |
| 典型容量 | 百亿美元级（宏观期货腿容量极大，个股多空腿受融券与小盘流动性约束） |

## 核心机制与经济逻辑

Asness, Moskowitz & Pedersen (2013) 在 8 个迥异市场中证实了两大统一事实：第一，价值与动量在每个资产类别内部均具有显著正溢价；第二，**跨资产的同类风格高度正相关**（股票价值与商品价值、债券价值同向波动），而**资产内外的价值与动量高度负相关**（平均相关系数约 $-0.45$）。

这种结构性负相关源于清晰的微观经济学互补机制：
- **反向价格机制**：动量买入过去 12 个月上涨的资产（推高其估值倍数），价值买入过去 3–5 年下跌变便宜的资产；在趋势延续期动量盈利、价值承压，而在拐点与估值修复期价值暴涨、动量崩盘。
- **共同流动性因子暴露相反**：实证表明全球价值因子对**资金流动性（Funding Liquidity）** 呈负向或弱相关暴露，而动量因子对流动性冲击呈相反符号的敏感度；二者等风险组合天然对冲了大部分宏观流动性风险与风格择时风险，并可在组合层面实现**交易内部轧差（Internal Crossing）**，将总换手率削减 20%–35%。

## 精确信号与跨资产定义

### 1. 跨资产价值与动量统一指标矩阵

| 资产类别 | 价值信号 $V_i(t)$（越高越便宜） | 动量信号 $M_i(t)$（12-1 跳过近 1 月） | 底层交易工具 |
|---|---|---|---|
| 个股（美/英/欧/日） | 账面市值比 $B_i(t) / ME_i(t)$（滞后 6 月财务数据防前视） | 过去 12 至 1 月累计收益 $r_{i,t-12:t-2}$ | 现金股票多空 / 掉期（Swap） |
| 国家股指 | 周期调整盈利收益率或指数账面市值比（MSCI B/P） | 股指期货过去 12-1 超额收益 | 股指期货（MSCI 国家合约） |
| 主权国债 | 5 年期实际收益率（10Y 名义收益率减通胀预期）或 5 年收益率变化 | 10Y 国债期货过去 12-1 超额收益 | G10 国债期货（持续久期调整） |
| 外汇（G10） | 5 年实际汇率负变化（相对 PPP 偏离）：$-\ln(S_{t}/S_{t-60}) + \Delta\text{CPI}_{t-60:t}$ | 含利差即远期过去 12-1 总收益 | 1M FX 远期 / 期货 |
| 大宗商品 | 5 年现货价格对数负变化：$\ln(\bar{P}_{t-54:t-66} / P_t)$ | 展期调整期货过去 12-1 超额收益 | 流动性主力商品期货 |

### 2. 秩标准化权重与 50/50 风险预算组合

在每个资产类别 $c$ 与风格 $s \in \{V, M\}$ 内部，Asness 等人采用**无极端值影响的横截面秩加权（Rank-Weighted Zero-Cost Portfolio）**。设资产 $i$ 在当期横截面共 $N_c$ 个标的中的信号排名为 $\text{rank}(S_{i,t}) \in \{1, \dots, N_c\}$，横截面均值为 $\bar{r}_c = (N_c + 1)/2$：

$$w_{i,t}^{(c,s)} = c_t \left(\text{rank}(S_{i,t}) - \bar{r}_c\right), \qquad \sum_{w_i > 0} w_i = +1,\quad \sum_{w_i < 0} w_i = -1$$

先在各资产类别内将价值与动量按目标波动率（或等波动率倒数）缩放至相同风险水平 $\sigma_{\text{target}}$，再合成跨资产 50/50 组合：

$$r_{t}^{\text{COMBO},c} = 0.5\,\frac{\sigma_{\text{target}}}{\hat{\sigma}_{V,t-1}^c}\,r_t^{V,c} + 0.5\,\frac{\sigma_{\text{target}}}{\hat{\sigma}_{M,t-1}^c}\,r_t^{M,c}, \qquad r_t^{\text{EVERYWHERE}} = \sum_{c} \omega_c\, r_t^{\text{COMBO},c}$$

其中 $\hat{\sigma}_{s,t-1}^c$ 为滚动 36 个月（或日频 EWMA）实现的因子波动率，跨资产权重 $\omega_c$ 按各资产类别组合的逆波动率设定，使股票、利率、外汇与商品四条线贡献近似相等的风险预算。

## 摩擦与容量现实

- **内部轧差降本（Netting Advantage）**：实盘切忌将价值与动量放在两个独立子账户分别下单。当某标的处于动量买单、价值卖单时，在组合层先汇总净权重 $w_i^{\text{net}} = w_i^V + w_i^M$ 再执行，可将个股腿年化换手与冲击成本压低 25% 以上。
- **跨资产摩擦分层**：宏观腿（股指、G10 国债、FX 远期、主流商品期货）买卖价差仅 1–4 bps、无融券难题、保证金效率高，容量可达数十至上百亿美元；个股多空腿的空头融券费率（小盘高波动股特殊费率可达 2%–10%+）与市场冲击是收益折损主因，实务中通常限定在各市场市值前 17%–30% 的高流动性股票池内运行。
- **宏观期货展期与期限结构耦合**：商品的“5 年价格反转价值”与期限结构升贴水高度相关，若不剥离展期收益（Roll Yield），在深度贴水/升水期可能承担非预期的基差风险。

## 失效方式与反面证据

1. **2018–2020“价值寒冬”与同步回撤（Simultaneous Drawdown）**：尽管长期相关性为负，但在 2018–2020 年间，全球股票价值因子遭遇自 1926 年以来最深回撤（多空回撤超 40%–50%），且在 2020 年 3 月疫情流动性枯竭与 2020 年 11 月疫苗反转等节点，价值与动量出现短周期相关性向正跳变或单边亏损幅度远超另一腿对冲能力，导致 50/50 组合仍录得显著亏损。
2. **宏观价值定义的隐性自由度与数据窥探（Hidden Degrees of Freedom）**：个股价值有清晰会计锚（B/P、E/P、FCF/P），但商品与外汇缺乏内在现金流，以“5 年价格负收益”充当价值代理实质是**长期均值回归**。在结构性通胀中枢迁移、技术替代（如页岩油革命重塑原油均衡价）或央行长期汇率干预下，5 年反转信号会持续逆势接刀，且不同学者对商品/债券价值定义差异巨大，回测存在显著规格挖掘风险。
3. **资金流动性枯竭与拥挤平仓（2007 量化地震式去杠杆）**：由于价值+动量是全球大型量化多策略基金（AQR、Two Sigma 等 ARP 产品）的标配底座，当主经纪商收紧融资保证金或风险平价/多策略基金被迫统一去杠杆时，原本负相关的价值与动量会因**持仓拥挤度（Crowding）** 在极端周度内同时遭遇流动性踩踏。
4. **结构性估值范式迁移（Intangibles & Book Value Decay）**：传统个股账面市值比（B/P）未计入研发与无形资产资本化，在科技轻资产主导的近 15 年美股中有效性显著弱化；若不将单一 B/P 升级为含无形资产调整的综合价值（B/P + E/P + FCF/P + EV/EBITDA），股票价值腿会持续做空高盈利科技龙头并拖累全组合。

## 原始研究与文献

- Asness, C. S., Moskowitz, T. J. & Pedersen, L. H. (2013). *Value and Momentum Everywhere.* Journal of Finance, 68(3), 929–985.
- Asness, C. S., Frazzini, A., Israel, R. & Moskowitz, T. J. (2015). *Fact, Fiction, and Value Investing.* Journal of Portfolio Management, 42(1), 34–52.
- Arnott, R., Harvey, C. R., Kalesnik, V. & Linnainmaa, J. T. (2021). *Reports of Value's Death May Be Greatly Exaggerated.* Financial Analysts Journal, 77(1), 44–67.

## 关联卡片

[时间序列动量（趋势跟踪）](time-series-momentum.md) · [双动量](dual-momentum.md) · [风险平价](risk-parity.md) · [横截面动量](../equities/cross-sectional-momentum.md) · [价值（账面市值比）](../equities/value-book-to-market.md) · [外汇价值](../currencies/currency-value.md) · [外汇动量](../currencies/currency-momentum.md) · [商品动量](../commodities/commodity-momentum.md) · [相关性崩塌与分散化失效](../../05-risk-portfolio/correlation-breakdown-and-diversification.md)
