---
id: strat-turtle-donchian-breakout
title: "海龟交易法则：唐奇安通道突破与 ATR 风险单位"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset, futures]
tags: [trend-following, donchian, breakout, atr, cta, pyramiding]
evidence: practitioner
sources:
  - "Faith, C. (2007). *Way of the Turtle: The Secret Methods that Turned Ordinary People into Legendary Traders.* McGraw-Hill."
  - "Donchian, R. D. (1960). *High Finance in Copper.* Financial Analysts Journal."
  - "ringoshinnytech/tqsdk-strategies (GitHub open-source reference)"
  - "Faith, C. (2003). *The Original Turtle Trading Rules* (original rulebook PDF)."
  - "Schwager, J. D. (1989/2012). *Market Wizards* (interview text re Richard Dennis & William Eckhardt)."
  - "量化Alin (@alin_alphapilot) (2026-12-18), 一个参数都没改，海龟策略的收益从 179% 变成了 431%, X post 2133788371160019328（practitioner-unverified：未公开代码/逐笔数据、含会员墙；仅作作者自报量级案例）"
  - "@dotyyds1234 (2025-11-12), X posts 1988649429705080972, 1988651018176098621 via suoha888/Trader-Archives (MIT) (practitioner-unverified: 非线性逆 ATR 仓位缩放思路，无公开参数与回测曲线)"
updated: 2026-12-22
summary: "以 20/55 日唐奇安通道捕捉趋势突破，并用 ATR 标准化风险单位 N 统一跨品种仓位与金字塔加仓。"
---

# 海龟交易法则：唐奇安通道突破与 ATR 风险单位

> **核心判断**：海龟法则的真正护城河不是 20 日突破本身，而是用 ATR（$N$）把高波动商品与低波动债券拉到同一风险尺度下做分散化趋势跟踪与金字塔加仓。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 数周至数月 | 股指、国债、外汇、金属、能源、农产品期货 |

## 核心机制与经济逻辑

海龟系统由 Richard Dennis 与 William Eckhardt 于 1983 年设计，本质是跨品种多市场趋势跟踪系统（CTA）。当价格创出过去 $L$ 日新高或新低时，意味着供需失衡已突破原有均衡区间，顺势建仓并用波动率归一化头寸：

- **波动率平价前置**：用真实波幅均值 $N = \text{ATR}_{20}$ 度量单日美元波动，使单市场每 1 Unit 的 $1N$ 价格变动对应约 $1\%$ 账户净值；单 Unit 的 $2N$ 止损对应 $2\%$ 账户净值。
- **行为金融驱动**：投资者在基本面缓慢变化时的锚定效应与反应不足，叠加止损盘与产业套保盘的被动追随，使极端突破后往往延续一段可观趋势。
- **不对称收益分布**：胜率通常仅 30%–40%，依靠“截断亏损（$2N$ 止损）、让利润奔跑（10/20 日反向通道离场）”获取正偏度尾部收益。

## 精确规则与数据需求

### 1. 波动率单位 $N$ 与仓位公式

$$TR_t = \max(H_t - L_t,\; |H_t - C_{t-1}|,\; |L_t - C_{t-1}|), \quad N_t = \frac{19 \cdot N_{t-1} + TR_t}{20}$$

其中 $N$ 初始值取 20 日 TR 简单平均，之后按上式 Wilder 平滑递推。每份风险单位（1 Unit）对应净值 $1\%$ 的风险预算：

$$\text{Unit} = \left\lfloor \frac{0.01 \times \text{Equity}}{N_t \times \text{DollarPerPoint}} \right\rfloor$$

### 2. 双系统入场与出场

| 规则模块 | System 1（短线） | System 2（长线） |
|---|---|---|
| 入场信号 | 突破 20 日高/低点 | 突破 55 日高/低点 |
| 过滤条件 | 若上一笔 S1 突破盈利（无论是否实际成交均计入）则跳过本次 20 日突破，并由 55 日 Failsafe 突破兜底 | 无过滤（强制捕获大趋势） |
| 止损规则 | 入场价 $\mp 2N$ | 入场价 $\mp 2N$ |
| 追踪离场 | 跌破 10 日低点 / 突破 10 日高点 | 跌破 20 日低点 / 突破 20 日高点 |

### 3. 金字塔加仓与相关性上限

- **加仓节奏**：价格顺向移动 $+0.5N$ 时加仓 1 Unit，单品种上限 4 Units；每次加仓后，所有持仓止损统一上移/下移至最新入场价 $\mp 2N$。
- **组合集中度约束**：单一市场 $\le 4$ Units，高度相关品种组 $\le 6$ Units，松散相关品种组 $\le 10$ Units，单向总头寸 $\le 12$ Units。

### 4. 满载金字塔真实风险暴露与跳空穿仓数学

设 4 个 Unit 依次在 $P_0$、$P_0+0.5N$、$P_0+1.0N$、$P_0+1.5N$ 顺势入场，且按规则把所有持仓止损统一上移至最新入场价下方 $2N$，即 $P_0 - 0.5N$。由于 1 Unit 的 $1N$ 价格变动对应 $1\%$ 账户净值，各 Unit 的止损亏损分别为：

| Unit | 入场价 | 统一止损 | 每 Unit 亏损（$N$） | 账户净值亏损 |
| :--- | :--- | :--- | :--- | :--- |
| 第 1 个 | $P_0$ | $P_0-0.5N$ | $0.5N$ | $0.5\%$ |
| 第 2 个 | $P_0+0.5N$ | $P_0-0.5N$ | $1.0N$ | $1.0\%$ |
| 第 3 个 | $P_0+1.0N$ | $P_0-0.5N$ | $1.5N$ | $1.5\%$ |
| 第 4 个 | $P_0+1.5N$ | $P_0-0.5N$ | $2.0N$ | $2.0\%$ |

无滑点理想情形下，4 Units 满仓统一止损的总亏损为 $\sum_{k=1}^{4}(\text{loss}_k/N)\times 1\% = (0.5+1.0+1.5+2.0)\times 1\% = 5.0\%$ 账户净值，而不是单笔 2% 的简单相加。若发生隔夜或事件跳空，实际成交价低于止损线 $\Delta_{\text{gap}} \ge 0$（以 $N$ 计），每个 Unit 额外亏损 $\Delta_{\text{gap}} \times 1\%$ 账户净值，4 个单位合计：

$$\text{总亏损} = \left(5.0 + 4\Delta_{\text{gap}}\right)\% \ \text{账户净值}$$

例如 $\Delta_{\text{gap}} = 1.5$（即跳空 $1.5N$）时总亏损为 $5.0\% + 4 \times 1.5\% = 11.0\%$ 账户净值。原版规则手册另记载“Whipsaw 备选止损”思路：若每个 Unit 各自维持 $0.5N$ 止损而非统一上移到 $P_0-0.5N$，则 4 Units 总风险为 $4 \times (0.5N/N) \times 1\% = 2.0\%$ 账户净值；备选规则要求被止损后价格回到原入场价即重新入场，以牺牲趋势容错换取总风险封顶（原文取舍：盈利更高但亏损次数更多、胜率更低、心理执行更难）。

### 5. 数据需求

- 至少 20 个低相关性期货品种的复权连续日线 OHLC（需严格处理换月跳空，见 [期货换月与连续合约复权](../commodities/futures-roll-and-continuous-contracts.md)）及各合约乘数、最小变动价位。

## 失效方式与反面证据

- **假突破拥挤与短周期磨损**：20 日整数周期突破处易堆积止损单与假突破磨损，法则公开后短周期突破滑点与噪声放大；这属于机制性判断，尚无同行评审跨资产单因子消融表证实具体夏普差值，也不能用短周期替代长周期或分散化。
- **宽幅震荡市连续止损（Whipsaw）**：在宏观无主线的高波动震荡期（如 2015–2016 年部分大宗商品），频繁触发入场并被 $2N$ 止损，产生持续“锯齿型”回撤。
- **隔夜跳空穿价与 `2N` 止损可执行性**：若品种遭遇涨跌停封板或重大突发新闻跳空，实际成交价可能远差于 $2N$ 止损线，单笔亏损远超预设的 $2\%$ 净值预算。原版手册记载，1987 年 10 月股灾次日部分满仓利率期货账户单日亏损达账户权益的 20%–40%；但原文恰恰强调，若无最大仓位上限，亏损还将按比例更高——真正失效的是极端跳空下 `2N` 止损的可执行性（注：手册称美联储降息背景下满仓做多利率期货，与《Market Wizards》记载 Dennis 当时做空利率期货存在方向张力，援引时须存疑）。
- **金字塔加仓的尾部反噬**：4 Units 满仓后若遭遇 V 型反转，即便止损随之上移，回吐利润与冲击成本仍十分剧烈（满仓统一止损的实际预算见第 4 节，无滑点情形下即达 $5.0\%$ 净值，跳空 $1.5N$ 时达 $11.0\%$）。

### 原版模块隐含假设与历史失效案例

- **System 1 Last-Trade Profit Filter 的隐含假设**：该过滤条件押注相邻两笔突破交易的收益呈负一阶自相关——上一笔盈利后本次突破更可能失败。但在超级趋势中的第二浪回调再突破阶段，上一笔信号盈利而趋势仍在延续，过滤器会错过 20 日入场、被迫等待 55 日兜底，导致入场更晚且止损距离变差。该假设对“强趋势中的短暂回调再突破”非常脆弱，且原版未公开跨市场消融证明其稳定正收益。
- **4/6/10/12 静态人工相关性分组的失效**：原版按历史平均相关性把品种分成 4/6/10/12 Units 上限，假设相关结构在压力期保持稳定。但极端宏观危机中原本低相关的品种会同步下跌或流动性同时枯竭，跨品种止损单扎堆触发，静态分组无法阻止风险集中。
- **管理人自身账户的历史回撤案例**：《Market Wizards》记载 Richard Dennis 自身管理的基金在 1987 年末至 1988 年初的亏损触及 **50%** 的停止交易线（属管理人自身账户，非海龟规则账户）。
- **加密永续合约迁移陷阱：资金费率逆风与滚动流动性截断**：把海龟突破照搬到加密永续时，单品种多头突破在牛市拥挤期往往持续支付正向资金费率（carry drag），拉长水下时间；机械扩展到全市场尾部小币种又会引入插针假突破与高度同涨同跌的相关性伪分散。在等权、等方差与平均两两相关性近似下，设 $B$ 为品种数，加密截面的有效独立下注宽度受公式 $\text{BR}_{\text{eff}} = B / (1 + (B - 1)\bar{\rho})$ 约束，因此应优先用按时点（PIT）滚动成交额排名截断流动性池（并将当时在池、后来退市的合约纳入历史池以防幸存者偏差），同时严格保留原版同方向相关性组不超过 6 Units 的上限。

**加密永续迁移量级案例（practitioner-unverified）**：量化Alin (@alin_alphapilot) (2026-12-18) 自报同规则同参数、抵扣手续费与资金费的加密永续日线回测（2020-08 至 2026-12，未公开代码/逐笔数据、含会员墙，不可独立复核，也不代表未来收益）：

| 版本 | 关键口径与结果 | 失效观察 |
| :--- | :--- | :--- |
| 单 BTC 永续 | `+179.2%`，同期 BTC 买入持有 `+274.2%`；累计资金费吃掉本金 `56.2%`（**累计本金口径，非年化费率**） | 最长 `32` 个月无新高；2021-03 前已赚 `+131.2%`，之后仅 `+20.8%` |
| PIT Top20 + 同向≤6 Units | 滚动 30 日成交额 Top20（作者称含当时在榜、后来退市币），同向最多 6 Units：`+430.6%`，CAGR `30.2%`，MDD `33.3%` | 收益主要来自广度而非单个趋势 |
| 全成交额 Top20%（约 100 币） | 六年约 `10×` | 2024-04 至 12 九月内八个月负收益，MDD `59.8%` |
| 同回撤缩放对照 | 把单 BTC 仓位放大到与 Top20 相同的月终 MDD `27.7%`：全六年单 BTC `+465%`；但 **2021-04 后单 BTC 仅 `+29.8%`，Top20 为 `+218.1%`** | 平均敞口约 `20%+` 对 `50%`；放大仓位不能凭空造出下注机会 |

该案例与上文 `BR_eff` 约束一致：扩大 PIT 流动性池并用同向 6 Units 上限约束共同风险暴露，本质是提高独立下注广度（作者引用 Grinold 的 `IR = IC × √BR`）而非调参；但单一作者回测缺公开代码与逐笔，数字仅作量级参照。

## 后海龟时代：向现代连续 CTA 的数学桥接

原版海龟的仓位输出是离散整数阶跃 $K_{i,t} \in \{-4,\dots,+4\}$，依赖 2N 止损、0.5N 金字塔步长与静态相关性上限控制风险。现代连续 CTA 把同一思想连续化、参数化与组合化：

| 维度 | 原版海龟（1983/2003） | 现代连续 CTA |
| :--- | :--- | :--- |
| 信号 | 20/55 日离散通道突破 | 多速度 TSMOM / EWMAC 连续预测值（快慢均线差） |
| 仓位 | 整数 Units $\in \{-4,\dots,+4\}$ | 连续预测缩放 + 逆波动率定仓 + 组合波动率目标 |
| 风险汇总 | 4/6/10/12 人工相关性分组 | 动态协方差 / 有效独立押注数（ENB）风险预算 |
| 交易控制 | 2N 止损 + 0.5N 加仓 | 预测封顶、调仓缓冲区、换手限速与 VaR/止损叠加 |
| 品种广度 | 原版手册所列 21 个美盘期货 | 跨四大资产数十个流动性期货 |

### 量纲一致的离散海龟与连续 CTA 权重桥接

令日频近似 $N_i / P_i \approx c\,\sigma_{d,i}$（$c \approx 1.6$，$\sigma_{d,i}$ 为日收益率波动率），年化波动率 $\sigma_{\text{ann},i} = \sqrt{252}\,\sigma_{d,i}$。海龟单市场名义权重与现代连续 CTA 权重分别为：

$$w_i^{\text{Turtle}} = \frac{0.01 K_i}{N_i / P_i}, \qquad w_i^{\text{CTA}} = \frac{F_{\text{comb},i}/10}{\sigma_{\text{ann},i}} \cdot \sigma_{\text{tgt}}$$

因此海龟单市场的年化波动贡献为：

$$w_i^{\text{Turtle}} \sigma_{\text{ann},i} = \frac{0.01 K_i}{N_i/P_i}\sqrt{252}\,\sigma_{d,i} \approx \frac{0.01 K_i \sqrt{252}}{c} \approx 9.9\% \cdot K_i$$

即 1 Unit 约贡献 `10%` 年化波动，4 Units 满仓约 `40%`；若误把日频 $N_i/P_i$ 当成年化 $\sigma_{\text{ann},i}$，单 Unit 风险会被低估约 $\sqrt{252} \approx 15.9$ 倍。

这一桥接对应四个方向：多速度趋势预测见 [时间序列动量](time-series-momentum.md) 与 [EWMAC 趋势预测](ewmac-trend-forecast.md)；基金层的“广度 × 速度 × 风险缩放 × 袖套”见 [管理期货 CTA 基金层架构](managed-futures-cta-architecture.md)；监管基准与数据库偏差见 [CTA 机构图谱与基准指数](cta-industry-landscape-benchmarks-cot-and-database-biases.md)；名义资金与复制产品机制见 [CTA 资金与产品机制](cta-notional-funding-collateral-yield-and-replication-etfs.md)。

### 非线性逆 ATR 压缩期仓位缩放变体（从业者思路）

原版海龟仓位与 ATR 成线性反比（$w \propto \text{ATR}^{-1}$），目的是维持“每 Unit 固定风险预算”。部分加密趋势从业者（`@dotyyds1234`，`practitioner-unverified`，未公开具体函数与回测）提出改为非线性缩放，以聚焦“长期横盘低波动压缩 → 启动突破”这一类行情、在高波动噪音期近似空仓；以下以**幂函数 $p>1$ 作示意参数化**（非原作者公开形式）：

$$w(t) = w_{\text{ref}} \cdot \left(\frac{\text{ATR}_{\text{ref}}}{\text{ATR}_t}\right)^p, \qquad p > 1$$

| $\text{ATR}_t / \text{ATR}_{\text{ref}}$ | 线性海龟权重（$p=1$） | 平方缩放权重（$p=2$） | 若遭遇固定幅度 $2\cdot\text{ATR}_{\text{ref}}$ 跳空时的损失倍数（相对于 $p=1, \text{ratio}=1$） |
| :---: | :---: | :---: | :---: |
| $0.25$（极度压缩） | $4.00\times$ | **$16.00\times$** | $4.00\times$（线性） vs **$16.00\times$（平方）** |
| $0.50$ | $2.00\times$ | $4.00\times$ | $2.00\times$ vs $4.00\times$ |
| $1.00$（基准） | $1.00\times$ | $1.00\times$ | $1.00\times$ vs $1.00\times$ |
| $2.00$ | $0.50\times$ | $0.25\times$ | $0.50\times$ vs $0.25\times$ |
| $4.00$（高波动噪音） | $0.25\times$ | $0.06\times$ | $0.25\times$ vs $0.06\times$ |

- **风险警告（尾部放大）**：非线性放大器在低波动末期极具破坏力。若市场并非“向上突破”，而是因突发利空直接从极度横盘状态（上表 $\text{ATR}_t/\text{ATR}_{\text{ref}} = 0.25$）跳空暴跌（例如绝对冲击达 $2\cdot\text{ATR}_{\text{ref}}$），平方缩放的亏损是基准仓位的 $16$ 倍（且高杠杆下易击穿保证金）。实盘若探索此类缩放，必须叠加**硬名义权重上限（cap）与 $\text{ATR}$ 地板保护**，避免波动率趋近零时仓位发散。

## 关联卡片

[时间序列动量（趋势跟踪）](time-series-momentum.md) · [EWMAC 多速度均线差趋势预测](ewmac-trend-forecast.md) · [Dual Thrust 日内区间突破](dual-thrust.md) · [波动率管理组合](volatility-targeting.md) · [期货换月与连续合约复权](../commodities/futures-roll-and-continuous-contracts.md) · [主动管理基本定律与有效下注宽度](../../05-risk-portfolio/fundamental-law-of-active-management-and-breadth.md) · [资金费率套息 / 期现基差](../crypto/funding-rate-basis.md) · [管理期货 CTA 基金层架构](managed-futures-cta-architecture.md) · [CTA 机构图谱、基准指数与 COT 拥挤度](cta-industry-landscape-benchmarks-cot-and-database-biases.md) · [CTA 资金与产品机制](cta-notional-funding-collateral-yield-and-replication-etfs.md) · [PySystemTrade 架构评析](../../06-research-systems/pysystemtrade-architecture.md)

> [!CAUTION]
> 仅供学习与研究参考，不构成投资建议。历史回测不代表未来收益。
