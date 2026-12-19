---
id: exec-perp-dex-protocol-vaults-hlp-llp-megavault-gmx
title: "Perp DEX 协议级被动做市与清算国库：HLP、LLP、MegaVault 与 GMX V2 收益分解及坏账边界"
domain: 04-execution-microstructure
subdomain: market-making
kind: concept
markets: [crypto-perp]
tags: [hlp, llp, megavault, gmx-v2, liquidator-vault, backstop-liquidity, short-volatility, bad-debt, adl]
evidence: empirical
sources:
  - "Hyperliquid Official Docs — Liquidations (https://hyperliquid.gitbook.io/hyperliquid-docs/trading/liquidations)"
  - "Lighter Official Docs — Real-World Assets (RWAs) & Trading Fees (https://docs.lighter.xyz/trading/real-world-assets-rwas , https://docs.lighter.xyz/trading/trading-fees)"
  - "dYdX v4 Terms of Use & dydxprotocol/v4-chain repository metadata (NOASSERTION; 仅机制描述，零代码摘录)"
  - "GMX Synthetics Docs & gmx-io/gmx-synthetics repository metadata (NOASSERTION; 仅机制描述，零代码摘录)"
  - "suoha888/Trader-Archives (MIT) — agintender (@agintender)、vida_bwe (@Vida_BWE) 2025 JELLY 复盘"
  - "WisdomTree Onchain Research (2025-03-17) — Hyperliquid ETH Great Whale Slap"
  - "CCN / Halborn (2025-11) — Hyperliquid POPCAT Fake Buy Wall Attack"
updated: 2026-12-19
summary: "协议金库（HLP/LLP/MegaVault/GMX V2）以点差、费分成、资金费与清算缓冲换取短波动率收益，但负偏尾部、隔离池 ADL 与尾部市场提款滑点会一次吞掉长期利润。"
---

# Perp DEX 协议级被动做市与清算国库：HLP、LLP、MegaVault 与 GMX V2 收益分解及坏账边界

> **核心判断**：协议级金库不是无风险“收益池”，而是向全网卖出波动率与清算保险的**最后接盘者**。它长期赚取稳定的点差与手续费份额，却在极端行情里被迫承接被清算者的烂尾仓位，收益分布呈典型的**短波动率、负偏**结构；判断一座金库是否安全，关键不看年化，而看其清算触发阈值、仓位隔离规则、ADL 与提款流动性边界。

---

## 1. 协议金库的统一收益分解与短波动率本质

无论金库由协议自营、做市商池还是清算后备队运营，其净收益都可写成同一恒等式：

$$R_{\text{vault}} = \text{Spread}_{\text{capture}} + \text{Fee/Rebate}_{\text{share}} + \text{Funding}_{\text{carry}} + \text{Liq}_{\text{buffer}} - \text{AS}_{\text{toxic}} - \text{BadDebt}_{\text{attack}}$$

其中 $\text{AS}_{\text{toxic}} \ge 0$ 与 $\text{BadDebt}_{\text{attack}} \ge 0$ 均定义为**正向损失量级**（positive loss magnitudes），因此在恒等式中以负号扣减；不要把二者再定义为负值，否则会与公式中的负号发生双重取反导致符号翻转。

各项含义与风险方向：

| 收益/损失项 | 来源 | 常态符号 | 尾部行为 |
| :--- | :--- | :--- | :--- |
| $\text{Spread}_{\text{capture}}$ | 被动双边报价吃到的买卖价差 | 正 | 波动放大时逆向选择上升，实际捕获可能为负 |
| $\text{Fee/Rebate}_{\text{share}}$ | 协议手续费/返佣分成 | 正 | 成交量越高越多，但无法覆盖单次穿仓 |
| $\text{Funding}_{\text{carry}}$ | 金库库存方向与资金费率的净收付 | 可正可负 | 拥挤单边行情中库存与费率可能同向亏损 |
| $\text{Liq}_{\text{buffer}}$ | 清算罚没、剩余保证金缓冲 | 正 | 深度不足或预言机失真时缓冲被击穿 |
| $\text{AS}_{\text{toxic}}$ | 知情/toxic flow 的逆向选择亏损 | 扣减项（$\ge 0$） | 波动率跳升时非线性放大 |
| $\text{BadDebt}_{\text{attack}}$ | 破产价无法成交、坏账被社会化给金库 | 扣减项（$\ge 0$） | 单次围猎即可吞掉数月点差收入 |

因此金库的经济实质是**卖出保险**：平时收保费（点差、手续费、资金费、清算缓冲），极端时赔付（承接被清算仓位、承担穿仓损失）。若把金库历史平稳期收益率直接年化，等于忽略卖波动率策略的负偏尾部与攻击者可主动构造坏账的动机。

---

## 2. Hyperliquid HLP：两级清算阶梯与清算后备金库

### 2.1 保证金与强平价格

Hyperliquid 最高杠杆区间为 `3–40×`，维持保证金率 MM 等于最大杠杆对应初始保证金率的一半：`40×` 时为 `1.25%`，`3×` 时升至 `16.7%`。标记价格由外部 CEX 价格与 Hyperliquid 自身盘口状态共同决定。官方给出的强平价格公式为：

$$\text{liq}_{\text{price}} = P - \text{side}\cdot\frac{M_{\text{avail}}}{Q\cdot(1 - l\cdot\text{side})},\qquad l = \frac{1}{\text{MAINTENANCE}_{\text{LEVERAGE}}}$$

其中 $P$ 为当前标记价；$\text{side} = +1$（多）或 $-1$（空）；$M_{\text{avail}} = \text{account\_value} - \text{MM}_{\text{required}}$（全仓）或 $\text{isolated\_margin} - \text{MM}_{\text{required}}$（逐仓）；$Q$ 为仓位规模；$l = 1/\text{MAINTENANCE\_LEVERAGE}$，由清算价所在保证金档位的维持保证金率决定，全仓模式下与用户自选杠杆无关。杠杆越高时，强平价离当前价越近主要通过**更小的 $M_{\text{avail}}$** 实现；在固定 $M_{\text{avail}}$ 下，更小的 $l$ 会使多头的 $1 - l$ 增大、从而把强平价推近（`1 - l` 增大），但会使空头的 $1 + l$ 减小、从而把强平价推远（`1 + l` 减小）。标记价一旦受现货源或盘口状态影响发生跳变，强平价会同步被推近。

### 2.2 两阶段清算：先砸盘口，再转交 HLP

| 触发条件 | 执行路径 | 关键细节 |
| :--- | :--- | :--- |
| 账户权益 < MM | 向订单簿发送市价清算单 | 待清算仓位超过 `$100k` USDC 时先发 `20%` 的部分市价单并进入 `30s` 冷却；冷却期内任何后续清算单按全额发送；此阶段不收清算手续费 |
| 账户权益 < `2/3` MM | Backstop 清算，转交 HLP Liquidator Vault | 全仓模式转移全仓仓位与全仓保证金；逐仓模式转移对应逐仓仓位与逐仓保证金；用户损失剩余 MM 缓冲，缓冲留归 HLP |

这条阶梯的含义是：**HLP 并非普通意义上的对手盘，而是第二级清算的兜底接盘者**。当行情剧烈、盘口深度不足，第一级市价清算无法在用户权益归零前平掉仓位时，剩余仓位连同剩余保证金被整体转给 HLP。若价格继续朝不利方向运动，HLP 承担的就是被清算者原本的破产风险，而非赚取点差。

### 2.3 对 HLP 收益结构的含义

HLP 的日常收益来自做市点差与清算缓冲，但在单边插针、小币种预言机被污染或巨鲸主动制造强平时，会集中兑现 $\text{BadDebt}_{\text{attack}}$。2025 年多起事件表明，这类损失并非“黑天鹅”，而是**可被有准备的攻击者利用公开规则触发的负和围猎**（见 [2025 加密永续引擎双尸检](../07-postmortems-cases/case-2025-jelly-oracle-and-usde-collateral-cascade.md)）。

---

## 3. Lighter LLP、dYdX MegaVault 与 GMX V2 GM Pools

### 3.1 三类机制的横向对比

| 协议/金库 | 角色定位 | 关键机制 | 主要风险边界 |
| :--- | :--- | :--- | :--- |
| Lighter LLP | 管理流动性并处理清算，替代 RWA 市场早期 XLP | 作为清算后备，最后手段为 ADL，并保留以太坊 L1 Escape Hatch；LIT 质押门控 LLP 准入 | 准入与质押绑定带来集中度；后备角色在极端行情承接亏损仓位 |
| dYdX v4 MegaVault | 主金库向各市场 `sub-vaults` 分配流动性 | 覆盖波动大、流动性差的尾部市场；官方条款明确提款可能承受显著滑点，且无投资者保护基金 | 尾部市场库存风险与提款滑点叠加；无外部赔付兜底 |
| GMX V2 GM Pools | 按市场独立建池的对手方金库 | 预言机驱动的两步 Keeper 执行以防抢跑；市场区分 Fully Backed 与 Synthetic；Synthetic 市场在交易者盈利超过池抵押品时触发 ADL | 合成市场盈利腿可能被 ADL 削减；孤立池在单边行情承受全部方向风险 |

Lighter 的 LLP 与 dYdX 的 MegaVault 都是**跨市场共享或分层的后备流动性**，差别在于分配粒度与提款条款；GMX V2 则采用更彻底的**市场级隔离**，代价是单个池无法调用其他池的盈余来吸收亏损。

### 3.2 GMX V2 的价格冲击与借款费曲线

GMX V2 的指数型价格冲击可写为：

$$\text{Impact} = \alpha_{\text{pi}} |D_{\text{init}}|^{p_{\text{pi}}} - \alpha_{\text{pi}} |D_{\text{next}}|^{p_{\text{pi}}}$$

其中 $D_{\text{init}}$ 与 $D_{\text{next}}$ 为交易前后池子净敞口，$p_{\text{pi}} > 1$，$\alpha_{\text{pi}}$ 为冲击系数（GMX V2 对正向与负向冲击采用独立的正/负冲击因子，分别记为 $\alpha_{\text{pi}}^{(+)}$ 与 $\alpha_{\text{pi}}^{(-)}$）。按此符号约定：当不平衡 $|D|$ 上升（$|D_{\text{next}}| > |D_{\text{init}}|$）时 $\text{Impact}$ 为**负**（对交易者的成本罚项），当不平衡下降时为正（奖励/返利）。利用率驱动的借款费因子为：

$$\text{BF}_{\text{curve}} = b_0 \cdot \left(\frac{\text{reservedUsd}}{\text{poolUsd}}\right)^{\gamma} \quad [\text{s}^{-1}]$$

其中 $\text{reservedUsd}/\text{poolUsd}$ 为无量纲利用率，$\gamma > 1$，$b_0$ 使借款费因子具有时间单位 $\text{s}^{-1}$（再乘以持仓时长计费）。当池内某一方向敞口或利用率升高时，绝对冲击成本与借贷费同步非线性上升，用以把流量推回平衡；但如果行情单边持续，池子仍会面对库存无法及时对冲的风险。

### 3.3 与做市商借币协议的连接

项目方与机构做市商之间的 Token Loan + Call Option 协议，常把做市商变成事实上的库存承接者；协议金库则把承担库存风险的范围扩大到所有存款人。二者的共同点是把方向性库存风险包装成“提供流动性”的稳定收益，差异在于责任主体与是否可被治理干预（见 [做市商借币期权协议与运营条款](mm-token-loan-call-option-and-operator-terms.md)）。

---

## 4. 失效方式与反面证据

1. **负和围猎会把金库收益一次清零**：共享/后备金库面对的不是随机流量，而是可以主动构造亏损并转嫁给金库的攻击者。2025 年 JELLY 事件、2025-03 ETH “Great Whale Slap”（WisdomTree Onchain Research 复盘）中约 `$4M` 的 HLP 损失、2025-11 POPCAT 事件（CCN / Halborn 复盘）中约 `$4.5M–$4.9M` 的 HLP 坏账，都说明“点差收入稳定”无法作为金库安全性的证据。
2. **短波动率幻觉**：把 HLP/LLP 的历史高年化外推为无风险收益率，忽略了尾部损失由全部流动性提供者按份额承担；一旦发生穿仓，单位份额净值会跳降，且提款可能集中在事件前后。
3. **GMX V2 合成市场的 ADL 会削减盈利对冲腿**：当交易者盈利超过合成池抵押品时触发 ADL，盈利方的仓位被强制缩减；对跨所中性策略而言，亏损腿仍在而盈利腿被削，组合由“对冲”瞬间变为裸露方向敞口。
4. **dYdX MegaVault 的尾部市场与提款滑点**：主金库向低流动性 `sub-vaults` 分配资金，官方条款不承诺提款平价且无投资者保护基金；在极端行情中，账面净值与实际可提金额可能显著背离。
5. **Lighter LLP 的质押准入与 Escape Hatch 并非日内止损**：LIT 质押门控准入意味着谁能获得该收益与风险敞口受治理与质押约束；Ethereum L1 Escape Hatch 保障的是资产可退出，不是开放杠杆仓位在冻结窗口内可平仓。
6. **孤立池的反面**：GMX V2 的逐市场隔离能防止一个池子的坏账污染其他池子，但在单市场剧烈单边行情中，该池没有跨池盈余可调用，亏损更集中地落在本池流动性提供者身上。

---

## 关联卡片

- [Perp DEX 做市微结构：费率/延迟二元权衡、防毒流排序与拥塞配额博弈](perp-dex-market-making-microstructure-and-fee-latency-tradeoff.md)
- [永续合约引擎黑盒：资金费率、标记价算法、清算瀑布与 ADL 机制对比](perp-funding-mark-algorithm-design-and-adl.md)
- [HIP-3 第三方部署永续 DEX：质押罚没、预言机硬钳位与 Backstop / ADL 流动性风险](builder-deployed-perp-dex-hip3-oracle-and-liquidity-risks.md)
- [加密做市商借币期权协议（Token Loan + Call Option）与低流通控盘足迹](mm-token-loan-call-option-and-operator-terms.md)
- [案例尸检：2025 JELLY 预言机围猎 HLP 与 10·11 USDe 抵押品级联](../07-postmortems-cases/case-2025-jelly-oracle-and-usde-collateral-cascade.md)
