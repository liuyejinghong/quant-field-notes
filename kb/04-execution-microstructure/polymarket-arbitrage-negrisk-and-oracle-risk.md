---
id: exec-polymarket-arbitrage-negrisk-uma
title: "Polymarket 套利实战：NegRisk 多结局荷兰账本、py-clob-client 下单签名陷阱与跨平台 / UMA 预言机风险"
domain: 04-execution-microstructure
subdomain: prediction-markets
kind: strategy
markets: [prediction-markets, crypto-spot, defi]
tags: [polymarket, negrisk, kalshi, uma, py-clob-client, arbitrage, oracle-risk, cross-platform]
evidence: practitioner
sources:
  - "Polymarket/py-clob-client (MIT), py_clob_client/order_builder/{builder.py::create_order, get_order_amounts, ROUNDING_CONFIG; helpers.py::round_down/round_up/round_normal} 源码审计（gh api, 2026-12-10）"
  - "ImMike/polymarket-arbitrage, core/cross_platform_arb.py::{MarketMatcher (L168/L299/L344), CrossPlatformArbitrageEngine.__init__ (L592-609)}、core/risk_manager.py::RiskConfig、config.yaml 源码审计（gh api 读码记录）"
  - "Practitioner field notes on CLOB conditional-token markets, NegRisk adapter bundles and optimistic-oracle resolution（仓位上限与措辞缓冲阈值为 practitioner 经验口径，落地前须核对官方文档）"
  - "FMZ Digest 10887, Polymarket 二元对冲套利：从思路到实盘的完整拆解, ianzeng123, https://www.fmz.com/digest-topic/10887（作者实盘/模拟自述，未经独立审计；Redeem 接口行为未独立核对官方文档）"
  - "nautechsystems/nautilus_trader (LGPL-3.0, develop): docs/integrations/polymarket.md 与 PR #5951（merged 2026-12-19）、#5967（open，Deposit Wallet reservation deadline）（状态截至 2026-12-20）"
  - "Polymarket/ctf-exchange-v2 (BSL-1.1, LICENSE.md, HEAD ccc05960, 2026-04-13): 仅引用仓库结构、MatchType 枚举与许可事实，不摘录源码"
  - "crypto.news (@cryptodotnews) (2026-11-18), X post 2123197057296891955（小时与日度加密 Up or Down 改用 Chainlink Data Streams 60 秒 TWAP 结算）"
  - "@0xvacola (2026-12-16), X post 2133102595803611481 / 2133202628641210851（称 5m/15m/4h 结算于 Chainlink 60s TWAP；24h 采集 Binance 与 Chainlink 基差约 37–39 美元、未调基差 17.63% 窗口方向不一致、调整后 1.80%）"
  - "@Oliver_Asyou (2026-12-16), X post 2133186982708682864（按 seconds_to_close 分段 Brier 实测：最后 20 秒反转、最后 5 秒 PM 中价 Brier 0.0014 vs Binance 代理 0.0119）"
  - "@xmayeth (2026-11-16), X post 2122349620151877851（5m BTC 尾盘 99¢ 限价 vs 市价：限价约 226:1、市价约 89:1 且优势为 0；自述无成交审计）"
  - "WIRED (2025-07-08). *Volodymyr Zelensky’s Clothing Has Sparked a Polymarket Rebellion.* https://www.wired.com/story/volodymyr-zelensky-suit-polymarket-rebellion/ (媒体报道口径)"
  - "Decrypt (2025-07-09). *Polymarket Rules 'No' on $237M Controversial Bet Over Zelenskyy's Suit.* https://decrypt.co/329210/polymarket-rules-no-237m-bet-zelenskyys (媒体报道口径)"
  - "Decrypt (2025-03-26). *Polymarket Breaks 'Deafening' Silence on Oracle Manipulation Allegations.* https://decrypt.co/311634/polymarket-allegations-oracle-manipulation (媒体报道口径)"
  - "Kalshi Official Fee Schedule (effective 2026-07-07), https://kalshi.com/docs/kalshi-fee-schedule.pdf"
  - "Practitioner public account of resolution-proposal behavior (@polymarketbet, 2026-12-19, https://x.com/polymarketbet/status/2134224053728657847) — 未经独立审计的对手行为机制描述，无链上提案哈希"
updated: 2026-12-25
summary: "Polymarket 套利的门槛不在看见 ΣP≠1，而在 n 条腿的成交与赎回路径、neg_risk 签名域、按价格建模的费用曲线和 UMA 预言机争议；NegRisk 互补、跨平台对冲、LLM 语义组合三类玩法死法各异。"
---

# Polymarket 套利实战：NegRisk 多结局荷兰账本、py-clob-client 下单签名陷阱与跨平台 / UMA 预言机风险

> **核心判断**：在 Polymarket 类 CLOB 预测市场里，"看见 $\sum_i P_i \ne 1$" 只是入门——真正决定盈亏的是 **n 条腿能否同时成交、完整组合能否走通赎回路径、订单签到的合约地址是否正确、费用曲线是否按价格建模、两家平台的措辞与预言机会不会给出不同答案**。二元拆分 / 合并与 NegRisk 多结局荷兰账本是结构性最强的套利，但腿深、抢跑与执行失败会把"无风险"变成单边敞口；跨平台（Polymarket vs Kalshi）对冲的最大杀手是语义错配与预言机争议，而不是费率本身。

| 玩法 | 盈利来源 | 核心风险 | 证据口径 |
|---|---|---|---|
| 二元拆分 / 合并 | `Yes` + `No` 互补赎回为 1 USDC | 双腿成交时序、链上拆分 / 合并的 gas 与确认延迟 | 代码审计 + 推导 |
| NegRisk 多结局荷兰账本 | $\sum_i a_i < 1 - c$ 时买齐全部结局赎回 | 腿深不足、抢跑、执行失败留下单腿、赎回依赖"恰好一个胜出" | 代码审计 + 推导 |
| 跨平台对冲（Polygon/USDC vs CFTC/USD） | 同一事件在两平台的价差 $q_B - q_A$ | 结算源差异、措辞错配、预言机争议、费用曲线建模错误 | practitioner |
| LLM 语义组合套利 | 跨市场逻辑约束（$A \subset B$、互斥完备等） | 执行失败与抢跑率高、语义判断本身可错 | practitioner，不作独立策略 |

---

## 1. 二元拆分 / 合并与 NegRisk 多结局荷兰账本

### 1.1 二元互补：原子的是支付，不是时间

条件代币（CTF）市场里 1 USDC 可拆分为 1 `Yes` + 1 `No`，1 `Yes` + 1 `No` 可合并赎回 1 USDC，所以 $q_{\text{Yes,ask}} + q_{\text{No,ask}} < 1 - c$ 时同时买入双方再合并即锁定利润。但两腿是**链下 CLOB 订单**，合并是**链上交易**：从第一腿成交到合并确认之间，第二腿价格可以消失。互补套利的真实成本 = 两腿费用 + 合并 gas + 一腿未成交时按市价补齐的滑点。

### 1.2 NegRisk 多结局：$\sum_i P_i = 1$ 的荷兰账本

NegRisk 事件把 $n$ 个互斥结局包在一个 adapter 合约下：买 `No_i` 等价于"其他所有结局都 Yes"，而每个结局各持 1 份则是一张"事件结算必付 1 USDC"的凭证，经 adapter 赎回。无套利边界与可执行条件：

$$\sum_{i=1}^{n} a_i < 1 - \sum_{i=1}^{n} f_i - \varepsilon_{\text{redeem}}, \qquad \sum_{i=1}^{n} b_i > 1 + \sum_{i=1}^{n} f_i + \varepsilon_{\text{mint}}$$

其中 $a_i$ / $b_i$ 为第 $i$ 个结局的卖一 / 买一，$f_i$ 为费用，$\varepsilon$ 为赎回 / 铸造的 gas 与资金锁定摩擦。左边不等式成立时买齐全部结局持有到结算；右边成立时用 1 USDC 铸造整套并分别卖出。

### 1.3 腿深、抢跑与执行失败：从"无风险"到单边敞口

1. **腿深**：冷门结局的卖一只有几美元深度，扫穿后的 VWAP 可使 $\sum_i \text{VWAP}_i \ge 1$。可执行规模由最薄的一腿决定，而不是由纸面边缘决定。
2. **执行失败**：设各腿独立成交概率为 $\pi_j$，全部成交概率约为 $\prod_j \pi_j$——随 $n$ 指数衰减。缺第 $k$ 腿时手里的 $n-1$ 份组合等价于做空 `Yes_k` 的单边赌注：
   $$\text{残腿敞口} = \sum_{i \ne k} \text{Yes}_i \;\equiv\; 1 - \text{Yes}_k$$
3. **抢跑**：$\sum_i P_i$ 对所有观察者可见，竞争者在你第一腿成交后立刻拉高其余腿的报价；先扫最薄的腿、再扫深腿，是把 $\prod_j \pi_j$ 最大化的经验次序（heuristic）。
4. **赎回前置条件**：adapter 只在结算后恰好一个结局胜出时按 1 USDC 赎回；预言机给出"无胜者"或进入争议流程时，完整组合同样被冻结（见第 4 节）。

工程结论：每次尝试的期望边缘要乘以 $\prod_j \pi_j$，而残腿损失必须有**即时对冲**兜底——缺腿立刻市价补齐，或把已成交的腿卖回，而不是"等等看"。

### 1.4 LLM 语义组合套利：只配当过滤器

跨市场的逻辑约束（$A \subset B \Rightarrow P(A) \le P(B)$、互斥完备、时间一致性）可以由 LLM 大规模扫描，但每个"违例"都需要人工逐字核对措辞，可交易深度极薄，且执行失败率与抢跑率高。从业口径把它当作**候选筛选器**而非独立策略：没有人工确认的措辞等价，不做腿。

---

## 2. `py-clob-client` 代码审计：`neg_risk` 签名域与数量取整

### 2.1 `create_order` 的 `neg_risk` 开关决定签名域

`order_builder/builder.py::create_order` 的调用链：

1. `get_order_amounts(side, size, price, ROUNDING_CONFIG[tick_size])` 先算出 `makerAmount` / `takerAmount`；
2. 组装 `OrderData(maker=funder, taker, tokenId, makerAmount, takerAmount, side, feeRateBps, nonce, signer, expiration, signatureType)`；
3. `get_contract_config(chain_id, options.neg_risk)` 取 `exchange` 地址，交给 `UtilsOrderBuilder(exchange, chain_id, signer).build_signed_order(data)` 做 EIP-712 签名。

含义：签名的 verifying contract 是 **exchange 地址**，而 NegRisk 市场的 exchange 是 NegRiskAdapter，不是二元市场的 CTF Exchange。`neg_risk` 标志错 → 签名对错误合约有效 → 撮合合约验签失败拒单；若授权（approve）对象也跟着错位，资金对撮合合约不可见。规则：`neg_risk` 必须来自市场元数据（API 返回的字段），禁止按市场手工硬编码；上线前 dry-run 校验签名域与 approve 对象（本卡未审计 approve 路径）。

### 2.2 `get_order_amounts` 的取整与隐式成本

`ROUNDING_CONFIG` 按 tick 给出（价格位, 数量位, 金额位）：`0.1 → (1, 2, 3)`、`0.01 → (2, 2, 4)`、`0.001 → (3, 2, 5)`、`0.0001 → (4, 2, 6)`。买单分支：

```python
raw_price    = round_normal(price, cfg.price)          # 价格按 tick 精度四舍五入
raw_taker    = round_down(size, cfg.size)              # 买方得到的份额：向下取整
raw_maker    = raw_taker * raw_price                   # 支付的 USDC
if decimal_places(raw_maker) > cfg.amount:
    raw_maker = round_up(raw_maker, cfg.amount + 4)    # 先在更细精度上抬一位
    if decimal_places(raw_maker) > cfg.amount:
        raw_maker = round_down(raw_maker, cfg.amount)  # 再截到金额位
maker_amount, taker_amount = to_token_decimals(raw_maker), to_token_decimals(raw_taker)  # 1e6
```

卖单分支对称。隐式成本：份额向下、支付额按取整后的价格重算，实际成交比例 `makerAmount / takerAmount` 与下单意图有至多一个精度单位的偏差；对 1–2¢ 级别的 $\sum P$ 套利边缘，这个偏差与 tick 取整、费用一起决定"纸面边缘"能否落地。规则：套利边缘用 6 位整数最小单位计算，并把取整方向写进信号过滤条件，而不是用浮点。

### 2.3 Protocol V2 双轨、pUSD 与顶层价陷阱

Polymarket 正从 v1 CTF 走向双轨兼容：NautilusTrader 适配器文档同时描述 protocol v1 CTF 与 Protocol V2（`CTFExchangeV2` signed order structure、`ExchangeV3`）。V2 下 pUSD 为 6 位小数抵押代币；BUY 需要 ExchangeV3 的 max pUSD allowance，SELL / 仓位操作需要 PositionManager operator approval，Router / PositionManager 负责 split / merge / redeem，AutoRedeemer 权限单列；2026-05-04 起新账户使用 Deposit Wallet。授权到期值为 4,315 小时，文档称该周期为 180 天（4,320 小时），相差 5 小时；签名批处理 deadline 为 600 秒，默认 signed deadline 为 1,800 秒。

链上成交解析还有一个与套利/对账直接相关的陷阱：有 `maker_orders` 时 venue 可能把未使用的顶层 `taker_price` 报成 1 或 0（无效价），而 maker 价格真实（如 0.001）。Nautilus PR #5951（2026-12-19 merged）只在存在 maker 匹配时跳过顶层价校验；无 matches 时仍报 `AdmissionError::Invalid`。不要因为顶层价无效就丢弃整笔成交，也不要把它当作所有多腿解析已完备的证明。

`Polymarket/ctf-exchange-v2` 仓库为 BSL-1.1（Licensor Blockratize Inc.，`Additional Use Grant: None`，2030-03-27 转 MIT），仅可引用公开树结构、`MatchType` 枚举（`COMPLEMENTARY` / `MINT` / `MERGE`）与许可事实，不摘录或再分发源码；仓库树中也没有 PositionManager / AutoRedeemer 合约文件（未在 Nautilus 文档中核验到 `OracleAggregator` 这一名称）。实盘恢复路径与开放边界见 [Polymarket 实盘对账卡](../06-research-systems/prediction-market-live-reconciliation-overfills-and-settlement.md)。

---

## 3. 跨平台套利：Polymarket（Polygon / USDC）vs Kalshi（CFTC / USD）

| 维度 | Polymarket | Kalshi |
|---|---|---|
| 结算层 | 链上条件代币；撮合在链下 CLOB，结算上链 | CFTC 监管的指定合约市场（DCM），法币 USD |
| 费用 | 官方公式 `fee = C × feeRate × p(1 - p)`（仅 Taker 付费，Maker 恒为 0；Geopolitics `0`，常规 `0.01`，BTC 短周期/Sports/Finance/Tech/Elections/Combos `0.05`，见 [全品类策略卡](../02-strategies/market-microstructure/prediction-market-category-strategies-and-pricing.md)） | 官方费率（2026-07-07 生效）：taker `round up(M × 0.07 × C × P × (1-P))`、maker `round up(M × 0.0175 × C × P × (1-P))`；Kalshi taker `M` 默认 `1`（按标准公式收费）、maker `M` 默认 `0`（免费）；列名 series 按表覆盖（含 `0/0` 如 `KXBTCY`/`KXETHY`、`1/1` 如 `KXFED`/`KXCPIYOY`、`KXMVECombos` 按官方网页版为 taker `1` / maker `2` 即 taker 的 50%）；官方 PDF 未写明按订单还是按 fill 取整，部分成交须实测；算例与细则见 [全品类策略卡](../02-strategies/market-microstructure/prediction-market-category-strategies-and-pricing.md) |
| 仓位上限 | 以市场规则为准 | 从业口径：单市场仓位上限量级约 \$25k（practitioner，未核对） |
| 结算源 | UMA Optimistic Oracle | 交易所规则文档指定的结算源 |
| 资金路径 | USDC（Polygon） | 银行转账 / USD |

套利条件：平台 A 买 `Yes`（$q_A$）、平台 B 买 `No`（价 $1 - q_B$），净边缘为

$$\epsilon = q_B - q_A - f_A(q_A) - f_B(1 - q_B) - \text{摩擦}$$

其中 $f(\cdot)$ 是**依价格变化的费用函数**而不是常数；两边各按自己的费用曲线计费，才能把机会排序排对。

### 3.1 `ImMike/polymarket-arbitrage` 的费用模型错误（反面教材）

- `CrossPlatformArbitrageEngine.__init__`（L592–595）：`min_edge=0.02`、`polymarket_taker_fee=0.015`、`kalshi_taker_fee=0.01`（注释 "~1% estimate"）、`gas_cost=0.02`/单；净边缘 = 价差 −（`poly_yes_ask × 0.015 + kalshi_yes_bid × 0.01 + gas_cost × 2`），再与 `min_edge` 比较。
- 两处结构性错误：① Kalshi 费用被建成常数比例，而真实费用按 `C × P(1-P)` 随价格凹化：在 5¢ 腿上按官方公式 100 张为 `$0.34`（占价格 6.8%，1 张为 `$0.01` 占 20%），并非「接近零」——简单按价 1% 在 5¢ 会**低估费用（制造假机会）**、在 95¢ 会**高估费用（放弃真机会）**；② 对 CLOB 订单计固定 gas，而签名订单由运营方撮合上链、签名者不付 gas（practitioner 口径，本卡未审计结算路径），每单固定 \$0.02 的摩擦同样扭曲排序。
- 仓位与风控（`RiskConfig` / `config.yaml`）：`max_position_per_market=200`、`max_global_exposure=5000`、`max_daily_loss=500`、`max_drawdown_pct=0.10`、`min_24h_volume=10000`、`default_order_size: 5`（"\$50 budget"）、`mm_enabled: false`（注释 "markets too efficient"）——玩具级仓位，且日损上限等于全局敞口的 10%。

### 3.2 语义错配：`MarketMatcher` 的 0.6 阈值

`MarketMatcher` 默认 `min_similarity=0.5`；"球队 + 日期"精确匹配给 0.95（L299）；"同一人物、不同预测类型"给 0.6 即接受（L344）。两平台对"同一事件"的措辞在触发条件（谁宣布 / 何时生效 / 以何数据为准）上不同，结算就会不一致——`Yes` 在 A 赢、`No` 在 B 输，双腿同丢，损失接近全部本金而不是零。从业做法：除费用外要求价差 ≥ 15¢ 作为措辞风险缓冲，并逐字比对规则文本；这个阈值是经验值，不是实证结论。

---

## 4. UMA Optimistic Oracle 与 DVM 争议风险

流程：提议人提交结果 → 挑战期（liveness）内无异议则生效；被挑战则交 DVM（Data Verification Mechanism）由 UMA 代币持有者投票裁决；争议期间市场不结算、资金锁定。三类风险：

1. **非对称结算分歧**：同一事件在 UMA 投票与受监管交易所结算源下可以有不同答案。跨平台"对冲"在一边被裁决 Yes、另一边为 No 时是本金全损，而不是 0。
2. **投票人利益冲突**：DVM 投票者可能持有相关仓位，UMA 代币持有者不等于中立裁判；奖励机制能否压过利益冲突取决于争议规模。
3. **多周资金锁定**：争议期间不能赎回、不能平仓；锁定期的机会成本（无风险利率 + 不能再部署）必须计入套利边缘，用结算时间的分布而不是名义结算日计算资金占用。
4. **锁定盘上的“旧标题/旧法令”争议提议与社媒放量出货（从业者未经独立审计的指控，仅作机制提示）**：有从业者公开描述过一条对手行为链：挑已锁定结果的市场 → 挖出不符合 resolution criteria 的旧标题、官员旧法令等素材 → 低价悄悄买入 `Yes` → 提交 `Yes` 结算提议并在大社媒账号造势 → 关注与成交放量、价格上冲 → 在平台澄清前卖出 `Yes` 或用小号转向另一侧 → 平台澄清后价格跌回。该描述未给出链上提案哈希、市场地址或独立审计数据，所涉市场数量与价格幅度均未复核，不得据此断言具体主体操纵或把相关数字当作定量事实。
5. **公开媒体报道的两宗 UMA 谢林点争议真实案例（媒体报道口径，WIRED / Decrypt）**：
   - **乌克兰矿产协议市场（2025-03，约 `$7M`）**：合同询问美乌是否在 4 月前达成矿产协议；尽管协议并未达成，且经两次争议复议，UMA 投票仍提前裁定为 `Yes`。Polymarket 在 Discord 称其为“前所未有的情况（unprecedented situation）”且“结算违背用户预期”，但以非市场故障为由拒绝退款补偿（Decrypt 2025-03-26；WIRED 2025-07-08）。
   - **泽连斯基“是否穿西装”市场（2025-07，成交额逾 `$237M`）**：尽管多家媒体（含 BBC 等）将该着装称为 suit，UMA 最终以“缺乏可信报道共识（consensus of credible reporting）”为由在 7 月 1 日裁定并维持 **`No`**（支持者引用 5 月相似先例，UMA 联创否认存在投票操纵；Decrypt 2025-07-09；WIRED 2025-07-08）。两案共同证明：**主观措辞与代币加权投票组合时，“常识上的谢林点”并不能替代无歧义的客观结算源**。

工程上把"预言机争议"当作与腿风险同等级的一等风险源：对结算规则含糊（措辞依赖主观判断、无明确数据源）的市场不做"无风险"套利；跨平台对冲两边都要读结算源文本。对“结果已无悬念却突然放量、价格急涨”的已锁定市场，先核对 resolution criteria 原文与 UMA 提案/争议状态，不在澄清前追价或充当出货对手盘；此类行情按流动性/叙事风险处理，而不是套利边缘。

---

## 5. 单一二元市场互补腿执行：并发限价、末段停建与主动 Redeem（FMZ 10887 实操补丁）

针对单个 15 分钟二元市场（`Up + Down = 1`），作者把“先买第一腿再被动等第二腿回落”的串行思路改成**暴跌瞬间双腿并发限价**，用于锁住市场过度反应时 Up/Down 更新不同步的短暂失衡：

```text
leg1Price = dumpAsk + SLIPPAGE
leg2Price = SUM_TARGET - leg1Price
```

两条腿同时提交限价买单，使两腿限价合计锁定在 `SUM_TARGET`（实际成交更优时低于目标，如 0.34 + 0.60 = 0.94）。作者示例：Down 从 0.43 暴跌 18.60% 到 0.35，第一腿 Down 挂 0.37、第二腿 Up 挂 `0.97 - 0.37 = 0.60`；实际成交为 Down 0.34 + Up 0.60 = 0.94。该结构只在暴跌触发的失衡窗口有效，平稳行情会长期空转；`SUM_TARGET` 越高机会越多但单次利润越薄，越低则等待时间越长。

第一腿成交后仍可能长期等不到第二腿，必须给单腿敞口套上边界：

- **保底止损**：设绝对低位 `FLOOR_PRICE`（作者例 0.05），持仓腿 bid <= `FLOOR_PRICE` 即离场；
- **前期止盈**：未到末段时，第一腿价格上涨达到 `EARLY_TAKE_PROFIT` 可直接卖出锁定利润，不等第二腿；
- **末段规则**：进入 `LAST_MIN_S` 末段时间后不再尝试建第二腿，撤掉未成交对侧挂单；持仓跌破末段止损线 `LAST_MIN_STOP_LOSS` 市价退出，否则持有到结算。先撤对侧挂单并确认清空，再平掉已成交腿；
- **链上确认与部分成交**：Polymarket 下单后订单/持仓回报可能延迟数秒，必须轮询订单终态；超时后先撤单并继续确认最终状态，撤单成功不代表此前没有部分成交，需核对订单、成交记录与实际持仓后再决定是否重试；
- **主动 Redeem**：合约结算后不会自动把兑付金额打回余额，必须主动遍历可赎回持仓调用 Redeem（作者策略在每轮切换时批量执行；漏掉这一步资金会锁在已结算持仓里；按作者 10887 实操口径，未独立复核官方接口）。

作者的实盘缺陷自述同样重要：行情平稳时无机会、单腿止损阈值过紧易被正常波动扫出而过松则真走坏时损失过大、双腿合计目标价本身是频率与单笔利润的权衡；该策略依赖固定阈值，尚未做波动率自适应与外部 BTC 趋势过滤。

## 6. 套利落地检查清单

- [ ] `neg_risk` 从市场元数据读取；签名域与 approve 对象同路径核对；
- [ ] 边缘用 6 位整数单位计算，取整方向计入成本；
- [ ] $\sum P$ 边缘 > $\sum$ 费用 + 腿深 VWAP + 赎回摩擦 + 锁定机会成本；
- [ ] 每腿带保护：缺腿立即市价补齐或把已成交腿卖回；
- [ ] 跨平台：逐字比对规则文本、费率按价格函数计算、仓位上限与地域规则先查官方文档；
- [ ] 预言机：读结算源文本，含糊市场不做；争议期资金锁定计入年化。

## 7. 2026-11 结算源切换：Chainlink 60 秒 TWAP 与 5 分钟盘微结构

- 2026-11-18 起，Polymarket 小时与日度加密 Up or Down 市场改用 **Chainlink Data Streams 60 秒 TWAP** 结算（crypto.news 报道）；@0xvacola 称 5m/15m/4h 盘同样结算于该源（2026-08-07 从单点快照改 30 秒 TWAP，2026-08-14 改 60 秒 TWAP）。
- 60 秒均值使最后 60 秒的每一秒都锁进历史：剩 20 秒已锁定 66.7%，剩 10 秒锁定 83.3%。@Oliver_Asyou 的分段 Brier 实测显示最后 20 秒盘口反超 Binance 代理价并停止跟随；@0xvacola 的 24 小时采集显示未调基差的 Binance 比 Chainlink 高约 \$37–39（约 8 bp），17.63% 的 5 分钟窗口与结算方向不一致，基差调整后降至 1.80%。
- 尾盘 99¢ 限价与市价买 99¢ 卖单的对手方不同（限价接提前离场者，市价接做市商报价），盈亏平衡胜率高达 99%——详见 [Polymarket 5 分钟 BTC 结算微结构：Chainlink 60 秒 TWAP、Binance 基差与最后 60 秒 Brier 反转](polymarket-5m-btc-settlement-chainlink-twap-vs-binance.md)。

---

## 失效方式与反面证据

1. **腿风险吞掉"无风险"**：NegRisk 套利的 $\sum a_i < 1$ 只是支付等式，不是成交保证；腿深、抢跑与独立成交概率的指数衰减，使大规模套利的实际边缘远低于纸面，残腿敞口等同于方向性赌注。
2. **语义错配导致双腿同输**：`MarketMatcher` 以 0.6 的相似度接受"同人物不同预测类型"的配对，是跨平台套利最常见的死法；阈值应服务"措辞等价"而不是"主题相似"。
3. **预言机争议冻结资金**：UMA 争议把"无风险"变成多周锁定的单边持仓；跨平台对冲在非对称裁决下是本金全损。
4. **费用模型错误**：固定百分比费用 + 对 CLOB 计 gas（`ImMike` 仓库）会把机会排序排错——极端价格上漏掉真机会，中间价格上做出假机会。
5. **取整隐式成本**：`get_order_amounts` 的向下份额与重算金额使每笔订单有至多一个精度单位的偏差；1–2¢ 级别的边缘会被 tick 与精度一起吃掉。
6. **资金锁定与提前退出折价**：远期市场锁定全部本金（见[预测市场微结构卡](prediction-markets.md)的贴现公式），争议期再叠加多周不可平仓；纸面年化要按真实占用天数折算。
7. **平台规则与监管变更**：费率、仓位上限、地域限制与结算源规则可在无通知下变化，套利边界随之漂移；本卡的 Kalshi 费率已按官方费率表（2026-07-07 生效）核对，单市场约 \$25k 仓位上限仍为从业口径，落地前必须核对官方文档。
8. **LLM 语义组合不可独立成策略**：语义"违例"的措辞等价需要人工确认，可交易深度薄、执行失败率高，只适合做候选过滤器。

## 关联卡片

- [预测市场微结构与错价套利](prediction-markets.md)
- [组合预测市场套利：边际多面体、Bregman 投影与 Polymarket 链上实证纠偏](combinatorial-prediction-market-arbitrage.md)
- [预测市场全品类策略图谱：跨市场定价公式、微观实证基准与证伪矩阵](../02-strategies/market-microstructure/prediction-market-category-strategies-and-pricing.md)
- [预测市场 CLOB 做市：三资产库存、A-S/Logit 改造与开源审计](../02-strategies/market-microstructure/prediction-market-clob-market-making.md)
- [跨市场领先-滞后套利与防御](../02-strategies/market-microstructure/cross-venue-lead-lag-arbitrage.md)
- [Polymarket 实盘解剖：135 倍模拟盘幻觉](../07-postmortems-cases/case-polymarket-autopsy.md)
- [Maker-First 被动限价执行与逆向选择控制](maker-first-and-adverse-selection.md)
- [集中流动性 AMM、LVR 与 JIT 流动性博弈](uniswap-v3-lvr-and-jit.md)
- [链上数据与 PIT 实证边界](onchain-data.md)
- [凯利公式与仓位管理](../05-risk-portfolio/kelly-criterion.md)
- [GitHub 量化开源生态全景与选型](../06-research-systems/open-source-quant-projects-landscape.md)
- [量化数据源、券商 API 与数据卫生清单](../06-research-systems/data-sources-and-brokers.md)
- [Polymarket 实盘对账：6 位小数 Overfill、结算状态机与 Protocol V2 权限边界](../06-research-systems/prediction-market-live-reconciliation-overfills-and-settlement.md)
- [Polymarket 历史订单簿归档数据层：V1–V3.1 语料分级、9 大统计陷阱与回放边界](../06-research-systems/polymarket-orderbook-archive-data-layer-and-nine-traps.md)
- [Polymarket 5 分钟 BTC 结算微结构：Chainlink 60 秒 TWAP、Binance 基差与最后 60 秒 Brier 反转](polymarket-5m-btc-settlement-chainlink-twap-vs-binance.md)
