---
id: exec-rwa-24x7-perp-market-making-and-cross-world-hedging
title: "24×7 链上 RWA 与美股永续做市引擎：三时段定价、内部预言机滚仓与跨世界对冲边界"
domain: 04-execution-microstructure
subdomain: market-making
kind: concept
markets: [crypto-perp, equities, commodities]
tags: [rwa-perp, 24x7-market-making, internal-pricing, oracle-staleness, contract-rolling, corporate-actions, cross-world-hedging]
evidence: empirical
sources:
  - "Lighter Official Docs — Real-World Assets (RWAs) (https://docs.lighter.xyz/trading/real-world-assets-rwas)"
  - "Lighter Official Docs — Internal Pricing Mechanism (https://docs.lighter.xyz/trading/internal-pricing-mechanism)"
  - "Lighter Official Docs — Futures Contract Price Rolling (https://docs.lighter.xyz/trading/real-world-assets-rwas/futures-contract-price-rolling-mechanism)"
  - "Seo, D., Cha, D., Son, S., Lee, J., Lee, M., & Sung, M. (2026), When Cross-Venue Agreement Is Not Price Discovery: Disclosure Frontiers for 24/7 Equity-Perpetual Oracles, arXiv:2608.09188"
  - "Hyperliquid Docs — HIP-3 Builder-deployed perpetuals；Ostium Docs — Vault/OLP 对手方模型"
updated: 2026-12-19
summary: "24×7 RWA/美股永续把做市拆成 RTH、夜盘 ATS 与周末闭市三状态：预言机失联后切内部 EMA 定价，股票分红拆股不做调整而是下架结算，跨 TradFi/链上保证金隔离让中性组合仍会单腿爆仓。"
---

# 24×7 链上 RWA 与美股永续做市引擎：三时段定价、内部预言机滚仓与跨世界对冲边界

> **核心判断**：`US100`/`QQQ`/`XAU` 这类 RWA 永续与 `BTC`/`SOL` 永续的微结构差异，不是“标的不同”这么简单，而是**标的现货市场每天闭市、做市商无法用纯加密 HFT 实时对冲**。结果是更宽的点差、更高的零售占比与更密的毒流暴露，同时必须为周末跳空、公司行动、预言机陈旧与保证金跨世界隔离单独定价；把股票永续当 7×24 的 BTC 永续来做，会在闭市窗口与清算边界上瞬时爆仓。

---

## 1. 为什么 RWA 永续的价差、捕获与毒流密度异于纯加密永续

- **现货腿不可实时交易**：正股/ETF 只在 TradFi 时段与通道内可成交，纯加密 HFT 无法在周末或夜盘用现货实时对冲，只能依赖其他衍生品或接受方向敞口；
- **零售占比与点差**：传统金融的法币与券商门槛挡住了部分专业套利者，链上散户成为主要对手方之一，带来更宽点差与更高毛捕获，但单笔毒流更集中；
- **尾部补偿**：更宽的价差必须覆盖周末跳空方差、公司行动下架风险与预言机断供后的内部定价偏差，否则长期收益会被一次闭市缺口吞掉。

---

## 2. 三家协议官方 RWA 规则对照

| 协议 | 交易与杠杆规则 | 预言机/定价机制 | 清算与尾部边界 |
| :--- | :--- | :--- | :--- |
| Lighter RWA | 24/7 交易；非交易时段杠杆保持不变（如 `10×` XAU 仍为 `10×`）；部分资产如 `H100`、`GEV` 设为逐仓（`market_margin_mode = 1`） | 外部预言机（Pyth/Chainlink/RedStone/Stork/Ornn）陈旧超过默认 `1 min` 时切换内部定价 EMA；可配置相对预言机钳位 | LLP 管理流动性与清算；股票/ETF 永续不做拆股与公司行动调整，受影响市场在生效前下架并结算 |
| Hyperliquid HIP-3 | 独立 builder DEX 自主设置保证金与订单簿；需质押 `500k HYPE` | 部署者可通过 `setOracle` 更换预言机源 | 部署者可调用 `haltTrading` 撤销订单并按当前标记价强制结算全部仓位 |
| Ostium | Vault + OLP 对手方模型，非 CLOB | 依赖外部报价与合约展期/滚仓 | OLP 承担交易者对手方风险；开仓手续费的 `30%` 每日分配给 OLP，另有预言机/滚仓/清算费用 |

### 2.1 Lighter 内部定价机制与 2026-07-10 关键变更

外部价源陈旧时，Lighter 用订单簿冲击价的指数加权移动平均替代：

$$\text{EMA}_t = \alpha P_t + (1 - \alpha)\text{EMA}_{t-1},\qquad \alpha = 1 - e^{-\Delta t / \tau}$$

默认时间常数：指数（Index）为 `30 min`，标记价（Mark）分量为 `2 min`。当某帧价差占冲击价的比例超过阈值时该帧被忽略：Lighter 为 `2%`，XTEN 为 `3%`，MINIMAX 为 `4%`，Lighter on Robinhood Chain（RH Chain）为 `1%`。

若启用相对预言机钳位，则：

$$\text{Index}_{\text{int}},\, \text{Mark}_{\text{int}} \in \left[P_{\text{oracle}}(1 - 1/L),\; P_{\text{oracle}}(1 + 1/L)\right],\qquad L = 1/\text{IMR}$$

其中 $L = 1/\text{IMR}$ 是该市场允许的**最大杠杆**（不是用户当前选择的杠杆）。

**2026-07-10 重要更新**：Lighter 已对 `31` 个主要 RWA 市场**移除**相对预言机价格上限（包括 `SPY`、`US500`、`QQQ`、`US100`、`XAU`、`XAG`、`NVDA`、`TSLA`、`AAPL`、`AMZN`、`MSFT`、`GOOGL`、`META`、`XCU`、`WTI`、`NATGAS`、`BRENTOIL` 等），转而依赖跨所风险检查。阈值与覆盖范围会继续变化，必须实时轮询 `GET /api/v1/priceOracleInfo` 核验，绝不能把旧钳位规则写死进风控。

### 2.2 期货合约价格滚仓

Lighter 对 `BRENTOIL`、`GASOIL` 等仍采用线性滚仓的商品类期货按下式滚仓：

$$P_{\text{index}}^{(k)} = (1 - 0.2k)F_1 + 0.2k F_2,\qquad k = 0,\ldots,5$$

其中 $F_1$ 与 $F_2$ 分别为近月与次月合约价格，$k = 1,\dots,5$ 为滚仓步长（$k = 0$ 表示纯近月、$k = 5$ 表示纯次月）。当前规则：

- **BRENTOIL 与 GASOIL**：在每月第 `5–9` 个工作日按 `20%` 步长线性转仓，每日 `23:59`（Europe/London 时间）执行；历史上 BRENTOIL 曾按 `7:00 PM ET` 执行。
- **截至 `2026-10-22`**：`WTI`、`NATGAS` 与 `XCU` 已改用 RedStone 价格；此前 `17:30 ET` 的旧时间表仅属历史；
- `US500` 与 `US100` 同样使用 RedStone 价格；`WHEAT` 已下架。

### 2.3 公司行动：下架结算而非价格调整

Lighter 对已开仓的股票/ETF 永续**不进行拆股或公司行动调整**。若标的发生拆股、合并或其他公司行动，受影响市场会在变更生效前**下架并按规则结算**。这意味着持仓者面对的不是价格连续性，而是**被迫提前退出与基差/结算价风险**；做市商必须把公司行动日历纳入库存约束，而不是当作普通分红事件。

---

## 3. 三时段做市定价状态机

RWA 永续做市商必须按标的现货市场状态切换定价锚。设当前库存为 $q$、最大库存为 $Q_{\max}$，三状态如下：

| 状态 | 时段 | 主动定价锚 | 库存/价差处理 |
| :--- | :--- | :--- | :--- |
| 状态 1：RTH 主市场活跃 | 正股/期货常规交易时段 | $P_t^{\text{FV}} = P_{\text{TradFi}}^{\text{micro}} + \hat{b}_t^{\text{eq}} - \kappa_f \mathbb{E}[f_{\text{next}}]$ | 以现货微观价与均衡基差为锚，资金费预期修正；点差最窄，库存可实时对冲 |
| 状态 2：ETH / 夜盘 ATS | 盘后至隔夜 ATS 交易 | 下调 ATS 锚权重并加价差罚项 | ATS 深度薄、报价可能陈旧；保留方向敞口并要求更高补偿 |
| 状态 3：周末闭市窗口 | 现货市场完全关闭 | $\delta_3(q) = \delta_{\text{base}} + \frac{1}{2}\gamma \sigma_{\text{gap}}^2 \Delta T_{\text{closed}}(1 + 2\lvert q\rvert/Q_{\max})$ | 对不可对冲跳空方差定价，并设置更紧的周末库存上限 |

其中状态 1 的 $P_{\text{TradFi}}^{\text{micro}}$ 为 TradFi 微观现货价，$\hat{b}_t^{\text{eq}}$ 为均衡基差估计，$\kappa_f$ 为资金费敏感系数，$\mathbb{E}[f_{\text{next}}]$ 为下一期资金费预期。状态 3 的公式是**启发式**（heuristic）而非严格最优化结果：$\delta_{\text{base}}$ 为基础半价差，$\gamma$ 为风险厌恶系数，$\sigma_{\text{gap}}^2$ 为单位时间跳空方差率，$\Delta T_{\text{closed}}$ 为预计闭市时长，$q$ 为当前库存，$Q_{\max}$ 为最大库存上限。

### 3.1 夜盘 ATS 失效实例

`2024-08-05` Blue Ocean ATS 因过载在 `01:45–03:06 AM ET` 取消成交，导致链上永续成交成为不可逆的裸敞口：做市商以为 ATS 提供了可对冲的夜盘现货价，但实际对冲腿无法成交，价格发现只能由链上自身承担。这类事件说明状态 2 不能简单把 ATS 报价当作 TradFi 主市场报价的等价替代。

### 3.2 闭市窗口预言机循环锚定定理

Seo、Cha、Son、Lee、Lee 与 Sung（2026, arXiv:2608.09188，工作论文）证明：当多个交易所在现货市场闭市时相互引用彼此的永续标记价，**外部锚定与循环同伴引用在观测上等价**——即使使用完整路径动态、领先滞后与信息份额检验，其检验功效也等于检验水平（power equal to size，即无超出随机第一类错误率的区分力）。打破非识别需要协议披露（披露的对角调整 diagonal adjustment，或披露带禁止锚点 forbidden anchors 的支持集），或者等待现货市场重开后的外部验证。对做市商的含义是：闭市期间仅凭跨所永续价格相关性无法区分“真实外部信息”与“互引循环”，任何以跨所永续一致性作为风控证据的做法都可能自我参照。

---

## 4. TradFi（IBKR/CME）与 Perp DEX 跨世界对冲边界

跨世界对冲看似能做到 Delta 中性：在 TradFi 券商/期货持有正股或期货，同时在链上永续开反向仓位。但两边保证金账户彼此隔离，周末法币通道关闭，单腿清算边界由各自可用缓冲决定。设两腿名义敞口相等均为 $N$（等名义线性敞口假设），空腿与多腿的账户可用权益分别为 $M_{\text{short}}$ 与 $M_{\text{long}}$，维持保证金分别为 $\text{MM}_{\text{short}}$ 与 $\text{MM}_{\text{long}}$，对应分数维持保证金率为 $m_{\text{short}}$ 与 $m_{\text{long}}$，则：

$$\frac{\Delta P}{P_0} \ge \frac{M_{\text{short}} - \text{MM}_{\text{short}}}{N(1 + m_{\text{short}})},\qquad -\frac{\Delta P}{P_0} \ge \frac{M_{\text{long}} - \text{MM}_{\text{long}}}{N(1 - m_{\text{long}})}$$

其中第一式为向上跳空时空腿的清算边界，第二式为下跌时多腿的清算边界。忽略空腿分母中的 $(1 + m_{\text{short}})$ 会系统性低估向上跳空时空腿的强平风险。即使两边合并权益在会计上完全 Delta 中性，只要任一腿先触及自己的维持保证金线，就会被单独强平，另一腿随即变成裸露方向仓位。此外，跨世界基差 $\Delta b$ 的独立变动与 TradFi 隔夜保证金上调（overnight margin step-ups）都会让某一腿更早触线，周末法币与银行通道关闭会进一步阻止及时补保证金或调拨资金，使“中性组合”在闭市窗口的生存能力受限于**最弱的那条腿**。

---

## 5. 失效方式与反面证据

1. **把股票永续当 7×24 连续标的**：现货闭市期间没有可执行对冲腿，周末跳空方差必须预先定价；用纯加密永续的历史波动率与点差参数校准 RWA 做市会系统性低估尾部。
2. **把旧预言机钳位写死**：Lighter 在 `2026-07-10` 已移除 `31` 个主要 RWA 市场的相对预言机价格上限；依赖旧钳位假设设计的风控在价格剧烈偏离时可能失去保护。
3. **公司行动导致被动下架结算**：股票/ETF 永续不调整拆股与公司行动，而是在生效前下架结算；忽视公司行动日历会遭遇非自愿的提前平仓与结算基差损失。
4. **滚仓时间表变更**：`WTI`、`NATGAS`、`XCU` 已于 `2026-10-22` 改用 RedStone，`WTI`、`NATGAS`、`XCU` 上旧 `17:30 ET` 时间表与线性滚仓假设不再适用（`BRENTOIL/GASOIL` 仍按 `23:59 London` 线性滚仓）；商品做市商若不核对最新规则会算错基差。
5. **夜盘 ATS 失效造成不可逆成交**：Blue Ocean ATS 的过载取消说明 ATS 不是可靠的无条件对冲场所；把状态 2 当作状态 1 的延长会把可逆报价当可执行深度。
6. **跨世界保证金隔离**：会计中性不等于清算中性，单腿强平边界由各自 `(M - MM)/(N(1±m))` 决定（空腿 `1+m_short`、多腿 `1-m_long`）；周末法币通道关闭使调拨与追保不可用。
7. **闭市窗口循环锚定不可识别**：跨所永续价格互相引用时，相关性、领先滞后与信息份额检验无法区分外部锚定与循环锚定；仅靠跨所永续价差做风控会误判。
8. **HIP-3 部署者治理权限**：`setOracle` 与 `haltTrading` 允许部署者更换预言机并强制按当前标记价结算所有仓位，第三方 builder DEX 的规则风险高于中心化交易所的固定规则。

---

## 关联卡片

- [Perp DEX 做市微结构：费率/延迟二元权衡、防毒流排序与拥塞配额博弈](perp-dex-market-making-microstructure-and-fee-latency-tradeoff.md)
- [HIP-3 第三方部署永续 DEX：质押罚没、预言机硬钳位与 Backstop / ADL 流动性风险](builder-deployed-perp-dex-hip3-oracle-and-liquidity-risks.md)
- [美股与 RWA 永续合约微结构：周末预言机断供、资金费上限与跨市基差套利](../02-strategies/crypto/crypto-rwa-stock-perp-weekend-oracle-and-arb.md)
- [Markout 曲线与逆向选择实证审计：做市商与限价执行的生死诊断](markout-and-adverse-selection-audit.md)
- [跨资产日内季节性、宏观公告盘口抽离与周末跳空边界](../02-strategies/multi-asset/intraday-seasonality-macro-withdrawal-and-weekend-gaps.md)
