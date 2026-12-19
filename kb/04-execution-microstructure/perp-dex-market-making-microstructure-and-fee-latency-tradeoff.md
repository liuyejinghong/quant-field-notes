---
id: exec-perp-dex-market-making-microstructure-and-fee-latency-tradeoff
title: "Perp DEX 做市微结构：费率/延迟二元权衡、防毒流排序与拥塞配额博弈"
domain: 04-execution-microstructure
subdomain: market-making
kind: concept
markets: [crypto-perp, crypto-spot]
tags: [perp-dex, market-making, lighter, hyperliquid, paradex, speed-bump, cancel-first, order-priority, rate-limit, adverse-selection]
evidence: empirical
sources:
  - "Lighter Official Docs — Trading Fees & Account Types (https://docs.lighter.xyz/trading/trading-fees , https://docs.lighter.xyz/developers/reference/account-types)"
  - "Lighter Official Docs — LIT Fee Credits, Rate Limits & Volume Quota (https://docs.lighter.xyz/trading/trading-fees/lit-fee-credits , https://docs.lighter.xyz/developers/reference/rate-limits , https://docs.lighter.xyz/developers/reference/volume-quota)"
  - "Hyperliquid Official Docs — Fees, Rate Limits & User Limits, Priority Fees & Exchange Endpoint (https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees , https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/rate-limits-and-user-limits , https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/priority-fees , https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/exchange-endpoint)"
  - "Paradex Official Docs — Trading Fees, Retail Price Improvement (RPI) & Rate Limits (https://docs.paradex.trade/trading/trading-fees , https://docs.paradex.trade/trading/rpi , https://docs.paradex.trade/api/general-information/rate-limits)"
  - "dYdX v4 Official Protocol Docs — Trading Rewards, Fee Tiers & Memclob Matching (https://docs.dydx.xyz/concepts/trading/rewards)"
updated: 2026-12-19
summary: "Perp DEX 做市的真实壁垒不在表面 0 费率，而在费率、撤单减速带、优先权拍卖与成交额挂钩配额的组合约束：小资金陷入零费慢撤单与付费快撤单的二元死结，规模化做市商则靠负返佣与拥塞块空间建立马太护城河。"
---

# Perp DEX 做市微结构：费率/延迟二元权衡、防毒流排序与拥塞配额博弈

> **核心判断**：评估链上永续订单簿（Perp DEX CLOB）的做市可行性，绝不能只看官网首页的“0 费率”或基础费率表，必须同时核对**账户延迟分层（Speed Bump）、撤单优先权（Cancel-First / Priority Fees）与成交额挂钩配额**三层微结构。截至 2026-12 的主流场所呈现出清晰的马太格局：小资金散户（`$1k–$50k`）在零费慢撤单与付费快撤单之间进退两难，而规模化专业做市商凭借负 Maker 返佣、质押/限期购买折扣与拥塞期按份额分配的块空间形成结构性壁垒。

---

## 1. 主流 Perp DEX 费率与返佣真实门槛横评（截至 2026-12）

各场所对 Maker 费率、零费门槛、负返佣资格与质押/现货权重的设计差异极大：

| 场所与账户轨 | 基础 Maker / Taker | 零 Maker 真实门槛 | 负 Maker 返佣门槛 | 质押 / 积分折扣与权重系数 |
| :--- | :---: | :--- | :--- | :--- |
| **Lighter Core · Standard**（默认） | `0.00 / 0.00 bps`（TWAP/高级单与 RFQ `1 bp`） | 默认即 0，但附带 **300ms 撤单/改单/Taker 减速带** | 无 | 无；最多 `4` 子账户，REST `60 req/min`（受加权上限封顶） |
| **Lighter Core · Plus**（可选） | `0.40 / 1.00 bps` | 无（面向延迟不敏感高限流用户） | 无 | 无；仍带 **300ms 撤单/改单/Taker 延迟**，`16` 子账户 |
| **Lighter Core · Advanced**（原 Premium） | `0.40 / 2.80 bps`（0 LIT 基准） | 无（质押或限期购买最高降 30% 至 `0.28 / 1.96 bps`） | 无 | 质押 `LIT` 或限期购买 **LIT Fee Credits**（免锁仓等同计档，L1 主子账户合并）：`1k`→`-2.5%` 至 `500k LIT`→`-30%` |
| **Hyperliquid**（永续 / 现货分表） | 永续 `1.50 / 4.50 bps`；现货 `4.00 / 7.00 bps` | **14 日加权成交额 `>$500M`**（Tier 4 永续 Taker `2.80 bps`；Tier 6 `>$7B` 永续 Taker `2.40 bps`、现货 `2.50 bps`） | **14 日加权 Maker 份额**：`>0.5%` `-0.1 bps`、`>1.5%` `-0.2 bps`、`>3.0%` `-0.3 bps`（逐笔实时入账） | **现货量 2× 计入**（$\text{Vol}_{14\text{d}} = V_{\text{perp}} + 2V_{\text{spot}}$）；**HYPE 质押折扣**叠加：`>10` `5%` 至 `>500k` `40%`；HIP-3 Growth Mode 协议费/返佣/量级与 L1 限流贡献同步降 `90%`（含部署者分成后基础全口径 Taker 为 `0.45–0.90 bps`，较基准降 `80%–90%`） |
| **Paradex**（Retail vs Pro 双轨） | Retail 永久 `0 / 0`；Pro 固定 `0.50` Maker / `3.50–4.50` Taker | Retail 轨默认 0，但带 **300ms 双向减速带**与极严限流 | 无（Pro Taker 折后下限 `1.75 bps`） | Pro Taker 支持 `$DIME` 质押/付息与 FastFills 折扣；另设 **RPI** 仅匹配 Retail 流 |
| **dYdX v4**（30 日滚动量级） | `<$1M` 为 `1.00 / 5.00 bps` | **30 日量 `≥$25M`**（Taker `3.50 bps`） | **30 日量 `≥$100M`** `-0.7 bps`；`≥$200M` `-1.1 bps`（治理可调） | 无平台币质押折扣；依赖量级分层与链上治理激励 |

要点拆解：

1. **Hyperliquid 的高门槛双层筛选**：散户 Tier 0 的 `1.5 bps` Maker 费率直接封死常规高频做市，想跨过零 Maker 门槛需达到 14 日 `$500M` 加权量（日均约 `$3,570 万` 永续或 `$1,785 万` 现货），想拿负返佣更需占全所 Maker 成交额 `0.5%–3.0%` 以上；但跨过门槛后还能叠加 HYPE 质押折扣（最高 40%）与现货 2× 权重。
2. **Lighter 的延迟—费率显式定价**：Lighter 将原本隐含在机房与通道里的速度差直接产品化为 `Standard` / `Plus` / `Advanced` 三档，且允许用 **LIT Fee Credits**（前置以 LIT 付费、按日流式分给质押者）替代重资本锁仓获取与质押等价的费率与速率档位。

---

## 2. 撤单保护与排序机制：五类防毒流设计对比

传统股票市场的批次拍卖与 IEX `350µs` 盘绕光纤（见 [延迟套利竞赛与市场设计](latency-arbitrage-races-and-market-design.md)）在 Perp DEX 上演化出了五种截然不同的工程形态：

| 机制 | 代表场所 | 运行方式与核心参数 | 对做市商的真实含义 |
| :--- | :--- | :--- | :--- |
| **非对称 Speed Bump** | Lighter | `Standard`/`Plus` 的 Post-Only 挂单 `0ms`，但 **撤单、改单与 Taker 均延迟 `300ms`**；`Advanced` 挂单与撤单 `0ms`、Taker `140ms`。**按 API Key 串行排队** | `Standard` 是“挂得快、跑得慢”的毒流陷阱；`Advanced` 虽具 `0ms` 撤单，但须将 Maker/Cancel 与 Taker/转账拆分至不同 API Key，否则慢单会造成**队头阻塞（Head-of-Line Blocking）** |
| **Cancel-First + ALO 优先** | Hyperliquid | 内存池按 `effective_time = arrival_time + f(action, priority_fee)` 排序，**所有撤单偏移为 `0` 且严格优先于全部可立即成交单**；撤单支持快速标志 `f: true`；ALO（Post-Only）在内存池享与撤单同级低延迟 | 制度层保护被动方先撤单再撮合；工程上应将 **ALO 批次与 IOC/GTC 分开打包**，避免普通单拖累 ALO 批次的验证者优先处理 |
| **Order Priority（写优先权）** | Hyperliquid | 仅支持非结果类资产的纯 IOC 或纯非减仓 ALO 批次，附加费率 `p / 10^8`（`p = 10,000` 即 `1 bp`），从非委托质押 HYPE 扣款销毁（IOC 按**成交名义额**计费，ALO 按**挂单名义额**下单即扣）。**IOC**：`0–8 bps` 线性降延迟（官方主网实证每 `1 bp` 约降 **`45ms`**），`8 bps–100%` 在 `70ms` 桶内按价高者先，**但仍严守 Cancel-First**；**ALO**：不改内存池先后，而在链上同价位队列任意新挂单的 `T = 400ms` 连续尾窗内按优先费重排队序，前序挂单满 `400ms` 即锁定队位 | 将传统物理延迟竞赛货币化：激进抢跑者可直接花钱买时间提前量，但无法越过做市商撤单；同价位队列尾窗 `400ms` 内队位可被 ALO 优先费竞拍改写 |
| **Gossip Priority（读优先权）** | Hyperliquid | 3 场独立荷兰式拍卖按 **3 分钟**同步轮转（底价 `0.1 HYPE`，每轮重置为上轮中标价 `10×`，现货 HYPE 扣款销毁），供节点**可选遵循**（基金会非验证节点已启用）以决定向绑定 IP 推送未确认流与客户端区块的先后，主网实证每升一档约降 **`20ms`** 读延迟 | 把“谁先看到未确认流”变成链上公开拍卖；对依赖链上流反应速度的套利与清算方构成显性运营成本 |
| **流隔离 RPI** | Paradex | Retail 轨（UI / `token_usage=interactive`）承担 **300ms 下单与撤单双向减速带**；做市商可挂 **RPI（Retail Price Improvement）** 限价单，引擎硬保证仅与 Retail Taker 撮合、对标准 API 不可见且同价位优先级低于非 RPI 单 | 不靠速度博弈而靠**订单流分层隔离**（类似美股零售内部化的透明链上版），让专业做市商敢为散户报更窄点差 |

---

## 3. API 动作限流、成交额配额与拥塞块空间分配

与 CEX 常见的“高未成交率（UFR）封禁”不同，主流 Perp DEX 普遍用**成交额挂钩的动作配额 + 撤单独立安全阀 + 拥塞期按 Maker 份额分块空间**来治理高频撤改单：

1. **Hyperliquid：地址级成交额配额 + 撤单双倍安全阀 + 拥塞 Maker 份额制**
   - **IP 级**：REST 聚合 `1,200 weight/min`（批量交易所请求权重 `1 + floor(batch_length / 40)`），WS 上限 `2,000 msg/min`、`10` 连接、`1,000` 订阅；
   - **地址级动作配额**（主子账户独立）：自开户起每累计成交 `$1` USDC 换取 `1` 次请求（初始缓冲 `10,000` 次；批量 `n` 单计 `n` 次）；撞限后降至每 `10s` 1 次，亦可通过 `reserveRequestWeight` 以 `0.0005 USDC/req` 预购；
   - **撤单安全阀**：撤单累计上限扩容为 $\min(\text{limit} + 100{,}000,\; 2 \times \text{limit})$，确保普通下单撞限后仍能撤单逃生；
   - **挂单数上限**：默认 `1,000` 单，每 `$5M` 成交额 `+1` 单至硬顶 `5,000` 单（在途满 `1,000` 单后拒绝减仓单与触发单）；
   - **拥塞期动态块空间**：高拥堵时各地址可用块空间按**前一日 UTC 加权 Maker 份额**动态分配（批量打包可摊薄每签名固定开销；主账户前日 Maker 份额 `≥0.5%` 时响应头返回 `rate-limit-remaining` 实时水位）。
2. **Lighter：L1 级令牌桶 + Volume Quota + 单笔撤单免配额**
   - **REST / WS 与发单桶**：`Standard` 仅 REST `60 req/min`（且受 `advanced_weighted / endpoint_weight` 较小值封顶）；`Plus`/`Advanced` 享 REST `24,000` 加权只读/min，WS 非 `sendTx` 客户端消息按 IP 限 `200 msg/min`（认证 `Advanced 1,000+ LIT` 提至 `1,000 msg/min`）；`sendTx`/`sendTxBatch` 走独立 L1 令牌桶（batch 计 1 次请求，单次权重 6；`Plus` 与 `0 LIT` `Advanced` 为 `4,000 req/min`，随 LIT 质押/Fee Credits 阶梯升至 `72,000 req/min`）；
   - **Volume Quota（仅约束 `Plus`/`Advanced`）**：`L2CreateOrder`、`L2ModifyOrder`、`L2CreateGroupedOrders`（整组计 1）与 `L2CancelAllOrders` 每次消耗 `1` 配额；默认每成交 `$2` 赚 `1` 配额（指定列表品种与部分现货 `$1` 赚 `1` 配额，交易累积上限 `15,000,000`，每 `15s` 赠 `1` 次免费 `sendTx`，也可通过 `buyVolumeQuota` 以 `500` USDC 基础单位（`0.0005 USDC`）/配额购买，即 `500 USDC` 购 `1,000,000` 配额；新上市 7 天内净值 `≥$5,000` 账户对单市场下单/改单免配额，但不含 `L2CancelAllOrders` 与二元期权）；
   - **撤单安全阀与切档陷阱**：单笔撤单 `L2CancelOrder` 消耗 **`0` Volume Quota** 且走独立的 per-L1 撤单令牌桶；但 **`L2CancelAllOrders` 仍消耗 `1` 配额且走 `sendTx` 桶**，此外从 `Standard` 切换至 `Plus`/`Advanced` 时 Volume Quota 会重置为 `1,000`（不继承 `Standard` 期间累积量）。
3. **Paradex 与 dYdX v4 对照**
   - Paradex 将 Retail 限流压至 `3/s, 30/min, 500/hr, 2,000/24h`，而 Pro API 为 `800/s, 17,250/min`，从物理上禁止用免费 Retail 轨跑高频改单；
   - dYdX v4 按区块窗口强制执行链上可查询的 `max_stateful_orders_per_n_blocks` 与 `max_short_term_orders_and_cancels_per_n_blocks`，无独立撤单豁免通道。

---

## 4. 实操可行性边界：资金体量与品种分层

### 4.1 小资金散户（`$1k–$50k`）vs 规模化专业 MM

| 参与主体 | Hyperliquid 可行性 | Lighter 可行性 | 真实盈利路径与死穴 |
| :--- | :--- | :--- | :--- |
| **小资金散户（`$1k–$50k`）** | **常规永续做市不可行**：Tier 0 `1.5 bps` Maker 费率直接碾压 `0.3–0.8 bps` 正常毛捕捉；离零 Maker 门槛（14 日 `$500M`）差 2–4 个数量级（按 14 日成交额计） | **二元死结**：`Standard` 零费但 `300ms` 撤单 + `60 req/min` 必遭毒流收割；`Advanced` 快撤但 `0.4 bps` Maker + `2.8 bps` Taker 吃穿微薄毛利 | 仅剩极窄缝隙：HIP-3 Growth Mode 减费新盘口、非高频资金费率/基差套利，或短窗口机制/积分活动（须严格计磨损） |
| **规模化专业 MM** | **高壁垒主战场**：跨过 `$500M` 零 Maker 与 `>0.5%–3.0%` 负返佣后，同步拿到拥塞块空间优先权、高挂单上限与 Cancel-First/Priority 护盾 | **可行但依赖资本效率**：通过 `LIT` 质押或限期购买 `LIT Fee Credits` 把费率压至 `0.28 / 1.96 bps`、`sendTx/sendTxBatch` 扩至 `72,000 req/min`，并严格隔离 Maker/Taker API Key | 核心利润来自负返佣/窄点差规模化周转 + 多所库存内部化；拥塞期靠份额优先权反向收割掉队小做市商 |

### 4.2 品种分化：BTC/SOL 头部对 vs US100/QQQ/XAU 等 RWA/次主流对

1. **BTC / ETH / SOL 等头部加密对**：专业做市商全天候重兵驻守、有效点差常被压至 `1 tick`，且币安等价格发现主场（见 [跨市场 Lead-Lag 套利与防御](../02-strategies/market-microstructure/cross-venue-lead-lag-arbitrage.md)）的毫秒级单边脉冲会直接引发跨所扫单。小资金在此类品种上即便把 Maker 占比做到 `99%`、胜率做到 `70%+`，扣费前毛 Markout 仍常为负（详见 [Markout 曲线与逆向选择审计](markout-and-adverse-selection-audit.md)）。
2. **US100 / QQQ / XAU 等 RWA 与次主流对**：具备清晰的外部传统主盘（Nasdaq/CME/现货黄金）定价锚，同时链上专业 MM 覆盖度与速度内卷显著低于 BTC/SOL，有效点差相对更宽，小资金依托外部锚定公允价有机会切出微弱正毛捕捉（约 `+0.2 ~ +0.4 bps` 量级）。但这类品种同样受三重硬约束：一是毛利仍常跑不赢付费加速档的单边 Maker 费率（如 `0.4 bps`）；二是单边深度浅、扩资即自撞容量天花板；三是美股/商品休市期间存在预言机切换与周一开盘跳空风险（见 [美股 RWA 永续合约周末预言机与套利](../02-strategies/crypto/crypto-rwa-stock-perp-weekend-oracle-and-arb.md)）。

---

## 5. 失效方式与反面证据

- **把“0 费率标准档”误当成“0 成本做市”**：忽略 `300ms` 非对称撤单减速带，等同于在币安等主场脉冲后原地站桩 `300ms` 供套利者免费挑选，省下的 `0.4 bps` 费率会被 `1–3 bps` 的逆向选择损失数倍吞没。
- **同一 API Key 混发慢单导致 `0ms` 撤单名存实亡**：在 Lighter `Advanced` 上若用同一 API Key 同时发送 Taker（`140ms`）与 Post-Only 撤单，按 Key 串行的减速带队列会阻塞后续全部撤单，在插针行情中直接爆仓。
- **把全撤指令当成免配额安全阀**：Lighter 上单笔 `L2CancelOrder` 免 Volume Quota，但 `L2CancelAllOrders` 仍消耗配额并占用 `sendTx` 桶；极端行情下若配额耗尽又依赖全撤逃生，会导致撤单失败。
- **拥塞期块空间断供与优先费军备竞赛**：Hyperliquid 拥塞时按前日 Maker 份额分配块空间，小份额账户在暴跌插针瞬间最容易被限流；而 Order/Gossip Priority 的存在意味着速度租金并未消失，只是从硬件机房转移为持续燃烧的 HYPE 优先费。
- **规则高时效性边界**：本卡所有费率、毫秒数、质押分档与配额参数均核验自各交易所截至 **2026-12** 的官方文档，Perp DEX 费率与治理参数迭代极快（如 HIP-3 费用系数、dYdX 治理调整、Lighter 档位改名与跨链差异），实盘上线前必须以实时 API（如 `feeTiers`、`accountLimits`、`userFees`）为准。

---

## 关联卡片

- [个人小资金零费率高频做市：Lead-Lag 公允价、GLFT 偏斜、UFR 约束与容量边界](retail-zero-fee-market-making.md)
- [延迟套利竞赛与市场设计：CLOB 结构性租金、租金测度与批次拍卖 / Speed Bump / D-Limit 响应谱](latency-arbitrage-races-and-market-design.md)
- [Markout 曲线与逆向选择实证审计：做市商与限价执行的生死诊断](markout-and-adverse-selection-audit.md)
- [Perp DEX 机制套利、RFQ/OLP 国库做市与积分挖矿磨损会计](../02-strategies/crypto/crypto-perp-dex-mechanism-arb-and-points-ev.md)
- [跨市场领先-滞后（Lead-Lag）套利与防御：价格发现层级、延迟悬崖与毒流博弈](../02-strategies/market-microstructure/cross-venue-lead-lag-arbitrage.md)
- [美股 RWA 永续合约周末预言机机制与套利风险](../02-strategies/crypto/crypto-rwa-stock-perp-weekend-oracle-and-arb.md)
- [构建者部署永续 DEX（HIP-3）预言机操控与流动性风险](builder-deployed-perp-dex-hip3-oracle-and-liquidity-risks.md)
- [Perp DEX 协议级被动做市与清算国库：HLP、LLP、MegaVault 与 GMX V2 收益分解及坏账边界](perp-dex-protocol-vaults-hlp-llp-megavault-gmx.md)
- [加密 CEX/DEX 订单流分层、RPI（零售价格改善）双轨盘口与链上防毒流工具箱](crypto-rpi-orderflow-segmentation-and-anti-toxic-design.md)
- [非对称减速带（Asymmetric Speed Bump）微观结构均衡、幽灵流动性与跨所负外部性](asymmetric-speed-bumps-and-fragmented-liquidity-externalities.md)
- [24×7 链上 RWA 与美股永续做市引擎：三时段定价、内部预言机滚仓与跨世界对冲边界](rwa-24x7-perp-market-making-and-cross-world-hedging.md)
- [新一代链上 CLOB 架构横评：BFT 链上撮合、ABCI++ Memclob、ZK 可验证执行与链上 FBA](onchain-clob-architectures-consensus-zk-verifiable-and-fba.md)
- [链上订单簿的验证者/排序器 MEV 实证审计与 L1 逃生舱（Escape Hatch）风控边界](onchain-clob-validator-mev-and-l1-escape-hatch-mechanics.md)
- [交易所限频治理、令牌桶与优先级队列](../06-research-systems/exchange-rate-limit-governance-token-buckets-and-priority-queuing.md)
