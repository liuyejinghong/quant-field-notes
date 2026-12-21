---
id: exec-metric-xyz-propamm-markout-lp-economics
title: "PropAMM 主动池 LP 经济学：Metric 费用分成、Markout 毒性与策展人激励错配"
domain: 04-execution-microstructure
subdomain: onchain
kind: case-study
markets: [defi, crypto-spot]
tags: [propamm, metric-xyz, markout, adverse-selection, lp-economics, curator-incentives, tokenized-stocks, order-flow-toxicity]
evidence: practitioner
sources:
  - "Metric Docs (2026), Introduction / Fees / Curators / Contract addresses, https://docs.metric.xyz/start-here/readme.md ; https://docs.metric.xyz/use-metric/fees.md ; https://docs.metric.xyz/use-metric/provide-and-manage-liquidity/public-pools-and-curation.md ; https://docs.metric.xyz/reference/supported-chains-and-deployments.md (accessed 2026-12-21)"
  - "zea (@zea2D_) (2026-11-27), Metric.xyz! Order Flow, Adverse Selection and LP Economics, X post 2126391461105070290（上线 42 天窗口订单流与 Binance 10s markout 快照，部分指标分别为近四周/本样本口径；个人分析、非官方披露、未独立审计、未公开 SQL）"
updated: 2026-12-21
summary: "PropAMM 主动池把选价与分仓解耦，官方确认分成比例可无锁修改、notional fee 仅归协议；非审计 10s markout 快照显示账面价差约 21.8% 净留 LP，收益指标分属上线 42 天/近四周/本样本三套窗口，逆向选择与跳空风险由 LP 独担。"
---

# PropAMM 主动池 LP 经济学：Metric 费用分成、Markout 毒性与策展人激励错配

> **核心判断**：PropAMM 主动池没有消除被动 AMM 的逆向选择，而是把**报价策略**交给 `curator` 及其选定的 `Price Provider`，把**资金与损失吸收**留给 LP。官方文档确认交易者零显式手续费、报价内嵌价差与可选费用，且策展人与协议可**无时间锁**修改分成比例；一份非官方、未独立审计的 10s markout 快照（三套披露窗口见 §2）进一步显示，账面价差只有约 `21.8%` 净留 LP，而策展人无论 markout 正负都照拿分成。

> **证据分层**：本文机制与默认参数来自 Metric 官方文档（primary）；所有订单流、markout、年化百分比与分成金额快照来自个人分析（secondary），未公开 SQL、未独立审计，不可外推为全协议或全行业收益率；文中不固化任何当前 TVL、成交量、链数或 points 宣传。

---

## 1. 官方文档确认的机制：主动池、报价内嵌费用与可变分成

### 1.1 定价与分仓解耦

官方文档把主动池（active pool）拆成两层：

- **Price Provider**：提供参考买/卖价，可来自预言机、链上或自定义来源；
- **Pool bins**：LP 在百分比价格区间内提供资金，由 **curator** 选择 Price Provider、配置参数与更新依赖方式；
- 协议同时提供 PropAMM 与 oracle-guided pool 两种形态，并区分 public 与 private 池、update-dependent 与 update-independent 报价。

这意味着 LP 并不直接决定报价公式；同一资产在不同策展人、不同链上可以呈现完全不同的点差、更新频率与毒性暴露。

### 1.2 费用结构与分成默认值（官方口径）

| 项目 | 官方文档口径 |
| :--- | :--- |
| 交易者显式手续费 | 零显式手续费；成本内嵌在报价中 |
| 报价组成 | `half spread` + 可选 `bin fee`（由 curator 设定，与 `half spread` 一同在 LP / curator / Metric 间三方分成）+ 可选 `notional fee`（仅归协议，默认关闭，上限 `1%`） |
| 分成对象 | `half spread + bin fee` 在 LP、curator、Metric 之间分成 |
| Metric 默认协议份额 | `15%`（合约参数 `spreadProtocolFeeE6=150000`，可从 on-chain factory state / API 读取） |
| 分成比例修改权 | curator 与 Metric 可**无时间锁随时修改**，即使 Price Provider 被设为不可变；新费率不追溯已赚取费用 |
| LP 剩余收益 | 扣除分成后的剩余按份额复利滚入 LP 仓位 |

关键点：`notional fee` 是**协议单独收入**，不进入 LP 分成；“报价内嵌费用”不等于“LP 赚到全部价差”。分成比例修改权把部分经济参数从技术不可变约束中抽离出来，这是评估任何 PropAMM 池时必须先读当前链上/文档参数的硬理由。

### 1.3 策展人验证、扩展与路由层边界

- **Verified curator 不等于官方背书或担保**：`verified curator` 仅表示平台对 curator 的 KYB、身份与尽调分层，明确不构成 endorsement / warranty（背书或担保）。
- **Best Practices 是池级护栏**：文档另列 `Best Practices` 池级检查项，包括不可变 Price Provider（immutable Price Provider）、最大 bin width（max bin width）、不可变 StopLoss（immutable StopLoss）、未启用提款扩展（no withdrawal extension）等，不等于收益承诺。
- **默认开放存款**：公开池默认允许外部存款，除非 curator 启用 `DepositAllowlistExtension`。
- **扩展清单**：文档列出 `OracleValueStopLossExtension`、`DepositAllowlistExtension`、`PriceVelocityGuardExtension`、`SwapAllowlistExtension` 等；其中 `SwapAllowlistExtension` **未在路由/报价层强制生效**，且公开 API 不索引其白名单成员，不能假定它自动挡住特定 taker。
- **部署与链数**：v1 `Contract addresses` 文档列出多链部署表（Ethereum、BNB Smart Chain 与 Robinhood Chain 等）；本卡不写死瞬时链数、TVL 或累计成交量。

---

## 2. 订单流与 10s Markout 快照：三套披露窗口（secondary，非官方、未审计）

以下数据来自 @zea2D_ 在 2026-11-27 公开的个人统计快照（secondary，个人分析、非官方披露），以 **Binance 现货 10 秒后价格**计算 markout，扣减定价误差、逆向选择与协议/curator 分成。原文披露三套窗口，引用时不可混用：`上线 42 天`（截至发文时协议开放时间）、`近四周`（private bots `56%` 成交量占比所在窗口）、`本样本`（private bots 净 `-0.17 bps` 所在样本，占比 `46.2%`）。它是订单流毒性的诊断样本，不是官方审计，也不能直接当作 LP 完整损益。

### 2.1 总账：账面价差与净留存

| 口径 | 数值 | 说明 |
| :--- | :---: | :--- |
| 账面价差（booked spread） | `$793k` | 合约记录的价差价值 |
| LP 净留（Net LP 10s markout） | `$173k` | 扣定价误差、逆向选择、协议与 curator 费用后 |
| LP 留存率 | `21.8%`（$173/793$） | 近八成账面价差未落到 LP |
| 被动 AMM 对照 | 样本内均为负，1 秒内快速衰减 | 与 Metric 池的定价架构形成对照 |

> **分母边界警告**：作者给出基准池约 `30%` 年化净边际、最大 curator `16%`、以及“减少六合约负 markout 一半后 `12.9% → 16.6%`”三组年化百分比。原文称按 **average TVL** 归一化并年化，但未披露具体池集与平均 TVL 数值，三者不得混为同一资本口径；`12.9% → 16.6%` 相对提升约 `28.7%`。另注意 `$793k×365/42 ≈ $6.9M` 是按上线 42 天年化的账面价差，而由年化 LP `$13.2M / 0.80` 反推的年化账面价差约 `$16.5M`，二者并非同一窗口，不能相互校验或混算。

### 2.2 毒性来源拆分

| 维度 | 快照观察（单一协议；窗口按原文披露口径） |
| :--- | :--- |
| 下单规模 | U 型：小额较无毒（多数初始价差留存），中等规模最毒（几乎不留），大额另成一段 |
| 波动率 | 点差随波动率扩大，LP 留存比例也更高；有别于传统 AMM 的 LVR 随波动率单调恶化 |
| 代币化股票 | 全体净留仅 `0.26 bps`；常规交易时段 `+0.04 bps`、盘后 `-0.32 bps`；隔夜/周末以 `45.5%` 成交量贡献 `97%` 净边际 |
| `NVDAB` 跳涨 | 2026-11-23 消息冲击致数分钟内跳涨：`$1.67M` 成交对 `$1.03M` TVL（`1.62×`），10s 净 markout `-$8.4k`（约 `-50.3 bps`）；**`NVDAB` 池当时已启用 `stop-loss` 与 `velocity guard`，仍继续成交并产生亏损**；Bebop 结算交易者占该期 `65%` 成交量与 `61%` 60s 毛亏损 |
| 合约集中度 | 6 个合约占负向 10s 净 markout 的 `50.1%`（`-$100.3k`），最大单一合约占 `23%`；按比例倒推总负 markout 约 `$200k` |
| Order flow 类别 | private bots/searchers 近四周 `56%` 成交量；本样本（占比 `46.2%`）净 `-0.17 bps`；atomic arb `+0.04 bps`、volatile routing `+0.21 bps`；intent/solver 仅 `3.1%` 且无毒（CoW 单位美元毛边际约为 private bots 的 `16×`） |
| 疑似 points 刷量 | 估计占总成交量 `3.4%–7.6%`；两个地址约 `$194M`（占保守口径刷量 `43%`） |

### 2.3 结构性错配：谁收分成、谁担逆向选择

按账面价差分成倒推，作者给出的年化金额约为 LP `80%`（`$13.2M`）、Metric `15%`（`$2.4M`）、curator `5%`（`$730k`）；按三项加总约为 `80.8% / 14.7% / 4.5%`。这与官方默认协议 `15%` 同量级，但两者口径不同：官方默认比例针对 `half spread + bin fee`，作者金额是账面价差分解。

- **收益与损失不对称**：curator 与 Metric 无论单笔 markout 正负都拿分成；逆向选择、库存与跳空损失由 LP 承担。作者据此质疑纯按成交量分成缺乏绩效对齐，并提出基于表现计酬的机制设计问题。
- **最大 curator 集中度**：作者称最大 curator 管理约 `80%` TVL、按作者口径年化净边际 `16%`，多数小 curator 无法产生正净边际；其运营与关联关系未经独立证实，本卡不点名、不作归因。
- **自营型 curator**：`39%` 已注资池由小型 curator 运营且自供 `≥95%` 流动性，贡献 `20%` 账面费用；另 `11%` 成交量来自最大 curator 之外的单 LP 池（curator 与出资地址不同）。

---

## 3. 可迁移的评估与风控约束

1. **把费用分成分解为三本账**：交易者显式费率（可为 0）、报价内嵌的 `half spread + bin fee + notional fee`、以及 LP 实收净 markout。只对比名义点差或只报协议收入都会误判 LP 真实留存。
2. **先审分成可变性与费用归属**：确认协议/curator 份额、`notional fee` 开关与上限、修改是否有时间锁；把“不可变 Price Provider”与“可变分成”分开尽调。
3. **Markout 窗口必须对齐风险来源**：10s markout 能剥离库存收益、聚焦逆向选择，但代币化股票隔夜/周末的短窗改善可能只是参考价更新更慢；同时必须检查长周期库存、基差、跳空与 IL。
4. **集中度与激励审计**：统计负向 markout 的合约/交易者集中度（前几个合约即可占一半）、curator 集中度与自出资比例，并检验策展人在负边际池上是否仍收费。
5. **扩展不是自动护栏**：`SwapAllowlistExtension` 不在路由/报价层强制且 API 不索引，不能凭启用扩展就假设毒流已被隔离；需在成交后数据核验真实对手方构成。

---

## 4. 失效边界与局限

- **10s Binance 现货 markout 不是完整 LP 损益**：它忽略库存风险、长周期基差、无常损失（IL）、流动性区间耗尽与跳空穿价；隔夜/周末的“留存高”可能是参考价更新滞后而非真实做市能力。
- **单协议、未独立审计**：数据未公开 SQL，作者为个人分析；年化 `30% / 16% / 12.9% → 16.6%` 仅称按 average TVL 归一化并年化，具体池集与平均 TVL 未公开，不能用 `$13.2M` 等分成金额反推总 TVL。
- **官方机制与快照数据严格分层**：官方文档确认费用结构与可变分成，但**不包含**上述收益统计；`spreadProtocolFeeE6=150000` 是默认参数，不是所有池的当前实际参数。
- **策展人验证与集中度**：`verified curator` 不是官方背书或担保；最大 curator 的运营与关联关系仅来自作者观察，未有独立证实。
- **积分/刷量与流量结构会漂移**：points 刷量估计、bot 份额与单期事件（如 `NVDAB` 跳涨）会随激励与市场结构变化；6 合约占比等都是单快照，不能外推。
- **协议可调参数风险**：分成比例可无时间锁修改，即使 Price Provider 不可变；`notional fee` 默认关闭但上限 `1%` 且仅归协议，若开启将直接改变交易者总成本与协议收入，不改变 LP 分成基数。
- **隐含资本口径示例**：若把“减半 6 合约负 markout 节省 `$50.15k`”直接除以 `3.7` 个百分点，隐含资本约 `$1.36M`；若把 42 天节省按 365/42 年化再除以 `3.7` 个百分点，则约 `$11.8M`。两种算法都说明作者未交代分母，引用时须保留该歧义。

## 关联卡片

- [Markout 曲线与逆向选择实证审计：做市商与限价执行的生死诊断](markout-and-adverse-selection-audit.md)
- [集中流动性 AMM、再平衡损失 LVR 与 JIT 流动性博弈](uniswap-v3-lvr-and-jit.md)
- [Perp DEX 协议金库：HLP、LLP、Megavault 与 GMX](perp-dex-protocol-vaults-hlp-llp-megavault-gmx.md)
- [Perp DEX 做市微结构：费率/延迟二元权衡、防毒流排序与拥塞配额博弈](perp-dex-market-making-microstructure-and-fee-latency-tradeoff.md)
- [RWA 7×24 永续做市与跨市场对冲](rwa-24x7-perp-market-making-and-cross-world-hedging.md)
