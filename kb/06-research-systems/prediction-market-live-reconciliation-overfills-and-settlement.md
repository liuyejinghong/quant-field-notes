---
id: sys-prediction-market-live-reconciliation-overfills-settlement
title: "Polymarket 实盘对账：6 位小数 Overfill、结算状态机与 Protocol V2 权限边界"
domain: 06-research-systems
subdomain: execution-frameworks
kind: architecture
markets: [prediction-markets, crypto-spot, defi]
tags: [polymarket, nautilus-trader, reconciliation, overfill, micro-shares, settlement, protocol-v2, pusd, oms]
evidence: practitioner
sources:
  - "nautechsystems/nautilus_trader (LGPL-3.0, develop): docs/integrations/polymarket.md; Issues #3221, #3450, #4876, #5375, #5883, #5777, #5936, #5939; PRs #5951, #5962, #5967"
  - "Polymarket Docs: Fees, https://docs.polymarket.com/trading/fees（费用 rounded to 5 decimal places；未说明取整方向）"
  - "Polymarket/ctf-exchange-v2 (BSL-1.1, LICENSE.md; HEAD ccc05960, 2026-04-13): 仅引用仓库结构、MatchType 枚举与许可事实，不摘录源码"
updated: 2026-12-20
summary: "BUY overfill（6 micro-shares；tick=0.001 +10、tick=0.01 +100）；#5962/#5951 合入，#5967 open PR、#4876 open RFC，#5375 not_planned 关闭；V2 pUSD/PositionManager。"
---

# Polymarket 实盘对账：6 位小数 Overfill、结算状态机与 Protocol V2 权限边界

> **核心判断**：链上预测市场的对账不是“把小数位对齐”那么简单。Polymarket 订单签名只锁定 `makerAmount` / `takerAmount` 的比例，价格改善与签名截断会让合法成交份额略高于签名份额（实测 6 micro-shares，tick=0.001 单次舍入步上界 +10 micro-shares，tick=0.01 下同推导为 +100）；如果 OMS 把任何多出份额都当异常拒收，就会出现“本地 ACCEPTED 0 filled、链上已持仓”的断层。NautilusTrader 已在 #5962 / #5951 合入恢复路径与顶层价校验修补；#5967 仍为 open PR（Deposit Wallet reservation deadline 释放）、#4876 为 open RFC，#5375 已于 2026-12-17 按 not_planned 关闭且无修复 PR、维护者保留现有非阻塞持久化模型。Protocol V2 还叠加了 pUSD、PositionManager 与 ExchangeV3 授权权限。

## 1. 链上 6 位小数签名算术与 BUY Overfill

### 1.1 签名只锁定比例，不锁定精确份额

链上份额以 **6 位小数（micro-shares，$10^{-6}$ 股）** 记账。签名订单中的 `makerAmount`（pUSD 支出，截断到 2 位小数）与 `takerAmount`（份额，截断到 tick 位数 + 2 位；tick=0.001 时为 5 位小数）只保证两者的兑换比例。成交时合约按该比例结算，因此实际份额可以略高于签名份额。

**实测个案（#5939，截断链复现自 `2.0.0rc10` 自建环境）**：base-sized IOC 限价买单（FAK）在 0.999 签名 5.425420 份，场馆确认成交 5.425426 份，同一 venue order 多出 0.000006 份（6 micro-shares）。复算链路：

1. 名义份额 $5.43 \times 0.999 = 5.42457$，pUSD 金额截断到 2 位小数得 $5.42$；
2. 由 $5.42 / 0.999 = 5.425425\ldots$，份额截断到 5 位小数得签名量 $5.425420$；
3. maker leg 真实价 `0.9989998942018562`，按 $5.42 / 0.9989998942018562 = 5.425426$ 结算，与签名量差额 $5.425426 - 5.425420 = 0.000006 = 6\times10^{-6}$。单按 `0.999` 取 6 位小数，无论截断或四舍五入都只是 `5.425425`，无法得到 `5.425426`。

Nautilus `develop` 文档 `Precision limits` 节说明：FAK/FOK 限价 BUY 若 `quantity * price` 非整分会在签名前直接拒单；因此上述截断链只对应 #5939 的复现路径，不能外推为 Polymarket 签名通则。

### 1.2 价格改善与签名精度

结算数量偏差与向上取整一致：若精确应得份额为 $x$，链上按 6 位小数向上取整给出 $F \le \lceil x \rceil$，而不是截断结果。

- **价格改善**：签名比例锁的是“支付多少 pUSD / 得到多少份额”。若 9 股 @ 0.58 的买单全部在 0.56 成交，精确应得 $9\times0.58/0.56 = 9.321428\ldots$ 股，链上 6 位小数向上取整得到 9.321429 股（不是 9 股，也不是截断结果）。
- **签名精度**：5 pUSD @ 0.66 签名时份额截断为 7.5757（隐含 `tick=0.01`、4 位精度），精确应得 $5/0.66 = 7.575757\ldots$ 股，链上 6 位小数向上取整为 7.575758 股，差额 +0.000058 = +58 micro-shares（≤ `tick=0.01` 下单次舍入步的 +100 上界）。

### 1.3 单次舍入步上界：tick=0.001 为 +10 micro-shares

在 **签名份额截断到 tick 位数 + 2 位小数、单次舍入步** 下，舍入步长为 $10^{4-\text{tick位数}}$ micro-shares：`tick=0.001`（3 位）为 10 micro-shares，`tick=0.01`（2 位）为 100 micro-shares。以 `tick=0.001` 为例，令 $x$ 为精确应得份额（以 micro-shares 计），签名份额 $S$ 是 10 micro-shares 的整数倍，即

$$S = 10\left\lfloor \frac{x}{10} \right\rfloor,\qquad x < S + 10$$

若单笔全成份额 $F \le \lceil x \rceil$，则

$$F \le \lceil x \rceil \le S + 10$$

所以 `tick=0.001` 时单次舍入步最多多出 **+10 micro-shares**；`tick=0.01` 下同推导为 **+100 micro-shares**。这个上界**只适用于单次舍入步**，不覆盖价格改善，也不覆盖一笔订单拆成多笔撮合的情况。

### 1.4 Taker 费用曲线与尘埃循环

Taker 费用曲线为：

$$\text{fee} = C \times \text{feeRate} \times p(1-p)$$

该曲线在 $p=0.5$ 时最大、在两端趋近 0。Polymarket 官方文档只说费用 rounded to 5 decimal places，Nautilus 文档也只说 rounds，无法据此断言向下取整或每笔 maker 匹配汇总（且向下取整费用会使净份额增多而非短缺）。

尘埃残余循环的根因是适配器文档给出的下单侧规则：市价 SELL 会把 `makerAmount` 截断到 2 位小数——例如持有 5.1975 股仅提交 5.19 股，剩余 0.0075 股；此外还有 `DUST_SNAP_THRESHOLD=0.01` 股、1 pUSD 可成交最小额与 5 股挂单最小量，使小额残余难以单独平仓，只能反复补单或留下不可交易的尘埃仓位，形成“尘埃循环”。对账系统需要把这种合法的小额残余与真正的数量错配区分开。

## 2. NautilusTrader 一手时间线与状态

下表严格区分已修复/已关闭与开放/未合入（状态截至 2026-12-20）：

| 编号 | 类型与状态 | 核心内容 | 边界 |
| :--- | :--- | :--- | :--- |
| **#3221** | Issue，created 2025-11-24，closed 2025-11-26 | FOK 订单量 5 被多成 5.012345 时 `leaves_qty=-0.012345` 触发 `ValueError` 并导致引擎降级停机；维护者说明默认在应用事件前检查 overfill 并清晰报错，`ExecutionEngineConfig(allow_overfills=True)` 可允许并告警，不再崩溃 | 只说明引擎不再因负 `leaves_qty` 崩溃；不自动修正策略层按原下单量计算的对冲/平仓头寸 |
| **#3450** | Issue，created 2026-01-20，closed 2026-01-21 | 单笔市价单吃多张挂单时多个 `OrderFilled` 复用同一 `trade_id` 触发 `KeyError Duplicate TradeId`；修复为 `(trade_id, venue_order_id)` 复合 ID | 只修重复 `trade_id` 键冲突；不证明多腿结算全链路幂等 |
| **#5939** | Issue，created 2026-12-15，closed 2026-12-20 | 5.425420 签 vs 5.425426 成交（差 6 micro-shares）；`allow_overfills=false` 时 targeted check 与 startup reconciliation 均以 `potential_overfill=0.000006` 拒收；本地订单停在 ACCEPTED 0 filled 而 venue 已有持仓；四次运行累计 265 次拒收（261 targeted + 4 startup）。维护者建议 startup 配对 FillReport 与 OrderStatusReport，targeted 先测 `requires_authoritative_fills()` | issue 本身不是修复；6 micro-shares 是实测个案（截断链复现自 `2.0.0rc10` 自建环境），tick=0.001 下单次舍入步理论上界 +10 micro-shares（tick=0.01 为 +100） |
| **#5962** | PR，created 2026-12-18，**merged 2026-12-19T10:00:05Z**（merge commit `12245e88`） | `mod.rs` 的 `requires_authoritative_fills()` 返回 `true`；`reconciliation.rs` 把 `cap_order_reports_to_confirmed_fills` 的首个参数由切片 `&mut [OrderStatusReport]` 改为 `&mut Vec<...>` 并新增 `append_cached_buy_overfills`：CLOB 缺失已关闭订单行时，为缓存 open base-sized BUY 配对已确认成交，多出份额时生成终态 Filled 报告；`set_terminal_quantity` 将 `ts_last` 设为 $\max(\text{ts\_last},\text{ts\_init})$，使数量修正定在恢复时点而 fill 保留 venue match 时间；仅允许 BUY / 非 quote-sized / 同 account-instrument-单 venue order / 未 filled。四个回归场景（targeted、startup 无订单行、仓位已含、状态先于成交；60 分钟回看是 `startup_bounded` 测试参数）在 `develop 930aa1a20c` 失败、修复后通过；保留原始 trade ID 与 0.000270 pUSD commission；不开启 `allow_overfills`，仍拒绝 SELL / quote-sized / 错 venue order / 已 filled；测试 3,067 passed, 7 ignored | 仅覆盖该 PR 列出的恢复路径与排除边界，不代表所有恢复竞态解决；不得把打开 `allow_overfills` 当推荐方案 |
| **#5951** | PR，created 2026-12-17，**merged 2026-12-19T06:06:50Z**（merge commit `bd7beed8`） | 把顶层 `taker_price` 校验移入 `matches.is_empty()` 分支；有 `maker_orders` 时顶层价不使用，venue 可报 1 或 0（无效价）而 maker 价格真实（如 0.001）；参数化测试验证 `price=0/1` 且 `with_matches=true` 被接纳（leg `last_px=0.99225`、commission 0.01537），无 matches 仍 `AdmissionError::Invalid`；PR 正文称线上 reconciliation 每次启动重复遇到同一 trade 导致节点重启循环 | 只跳过有 maker 匹配时未使用的顶层价校验；不改变无匹配时的 Invalid，不证明其他字段校验或全部多腿解析完备 |
| **#5967** | PR，created 2026-12-19，**state=open, merged=false**（截至 2026-12-20） | 标题为 Fix polymarket position expiry recovery，但正文实际范围是 **Deposit Wallet 批提交 reservation 的 signed deadline 到期释放**，不是市场仓位到期结算/赎回。改动 `positions/{mod.rs,wallet.rs}`、`tests/integration/positions.rs` 与 docs；`WalletSubmission` 存 deadline；遇到 `STATE_FAILED` / `STATE_INVALID` 或无 `transaction_id` 的 unknown submit 且 nonce 未推进时，之前会终身阻塞该钱包仓位操作。拟通过 `eth_getBlockByNumber(finalized,false)` + EIP-1898 canonical blockHash 的 `eth_call` 读 nonce，仅在 `block.timestamp > deadline` 且 `finalized_nonce == reserved_nonce` 时释放；RPC 错误、nonce 改变、latest nonce 回退时 fail closed | **未合入，不构成已上线修复**；不得当作市场到期结算或僵尸持仓回收机制 |
| **#4876** | Maintainer RFC，created 2026-08-27，**state=open** | Polymarket 在链上最终结算前就报成交；`MATCHED_NOT_BROADCASTED` / `MATCHED` / `MINED` / `RETRYING` 为临时状态，`CONFIRMED` / `FAILED` 为终态；用户流不重放断连期间全部更新。RFC 定义 process-local settlement registry：Settlement = Provisional / StreamConfirmed / Quarantined / RestConfirmed / RestFailed；Application = Absent / FillPending / FillObserved / VoidPending / VoidObserved；首个被接纳的终态 targeted REST 结果为最终，后续冲突 REST 触发 hard fault；hard fault 粘滞并阻塞账户新单与撤改直到 reset/restart。RFC 自述 registry 已在 develop 部分实现 | 认证 trades endpoint 的账户 scope 与完整 owned-leg 覆盖仍缺证明（V2 市场、多腿、部分成交等未采样）；historical fee authority 仍开放；provider contract 未证明前多 owned maker legs 需 targeted terminal REST |
| **#5375** | RFC，created 2026-10-20，**closed 2026-12-17（not_planned），无修复 PR** | 预期 venue order id 为 EIP-712 order hash（`submitter.rs:225-227`、`submitter.rs:533-537`）；未知提交时关联保存在进程内状态。跨进程重启且有 cache db 时关联丢失：恢复的订单无带 venue id 的事件（market order 仍 INITIALIZED），startup reconciliation 查不到对应订单，只能生成独立 EXTERNAL 订单或丢弃 fill，原 client order id / strategy ownership 丢失。建议传输前持久化 expected venue-order↔client-order 关联并在启动恢复；开放设计点含持久载体、market `OrderSubmitted` 生命周期、错配替换规则；2026-10-31 评论称 develop 已把 market `OrderSubmitted` 改为 POST 前发出；2026-12-17 维护者回复承认关联会跨重启丢失 | **2026-12-17 按 `not_planned` 关闭、无修复 PR，维护者保留现有非阻塞持久化模型**；进程内关联行为不可外推到跨重启 |
| **#5883 / #5777 / #5936** | Issue 摘要 | #5936（created 2026-12-15，closed 2026-12-16）：无序号（unsequenced）snapshot 之后到达的陈旧 NEX `price_change` 使 book recovery 进入循环；#5883（created 2026-12-10，closed 2026-12-17）：Polymarket 失败的数据请求永不完成，`RELEASES.md` 列已修复；#5777（created 2026-11-27，closed 2026-12-17，not_planned）：PolyBolt 自 2026-11-30 强制 `filter.provider` 与 Chainlink API key 认证 | 仅按 issue 标题/日期/摘要与 release note 条目提及，未实读各自修复 diff，不外推未列出的数据 API 行为 |

## 3. Protocol V2 与 `ctf-exchange-v2`

### 3.1 Nautilus 适配器文档确认的 V2 边界

- **双轨支持**：`docs/integrations/polymarket.md` 同时描述 protocol v1 CTF 与 Protocol V2（`protocol v2`、`CTFExchangeV2` signed order structure、`ExchangeV3`）。
- **抵押品与权限**：pUSD 为 **6 位小数**抵押代币；V2 BUY 需要 ExchangeV3 的 max pUSD allowance；V2 SELL / 仓位操作需要 PositionManager operator approval；Router / PositionManager 负责 split / merge / redeem；AutoRedeemer 权限单列；2026-05-04 起新账户使用 Deposit Wallet。
- **时间与签名参数**：授权 **4,315 小时**到期，文档称该周期为 180 天（$180\times24=4{,}320$ 小时），SDK/raw 值比 180 天少 **5 小时**；签名批处理有 **600 秒** deadline，默认 signed deadline 为 **1,800 秒**；会话模式建议 `position_check_interval_secs=None` 且 `load_cache=True` 以保留订单/成交历史。
- **文档边界**：适配器文档不是交易所规则书；V2 切换的具体日历日期、AutoRedeemer 实现细节未核实，不把文档描述当作所有分支已实现。

### 3.2 `Polymarket/ctf-exchange-v2` 仓库事实与许可

- 公开 Solidity 仓库 HEAD `ccc05960`（2026-04-13）；根目录无 `LICENSE`，只有 `LICENSE.md`：**Business Source License 1.1**（Licensor Blockratize Inc.，Licensed Work CTF Exchange V2 (c) 2026，`Additional Use Grant: None`，Change Date 2030-03-27，Change License MIT）；合约 SPDX 为 BUSL-1.1。许可条款中的 `Additional Use Grant: None` 限制生产使用；本卡自设规则仅引用仓库结构、枚举与许可事实，不摘录源码。
- 仓库结构包含 `src/exchange/CTFExchange.sol` 与 `src/exchange/mixins/{Trading,Assets,Fees,Signatures}.sol`、`src/collateral/CollateralToken.sol`、`src/adapters/{CtfCollateralAdapter,NegRiskCtfCollateralAdapter}.sol` 与 libraries；`MatchType` 枚举（`COMPLEMENTARY` / `MINT` / `MERGE`）位于 `src/exchange/libraries/Structs.sol`；`src/collateral/CollateralToken.sol` 为 6 位小数 pUSD UUPS ERC20。
- 仓库树中**未发现** PositionManager / AutoRedeemer 合约文件；这两者只出现在 NautilusTrader 适配器文档的链接与权限说明中，不能据此推断它们已核验或已实现。未在 Nautilus 文档中核验到 `OracleAggregator` 这一名称。
- `CalculatorHelper.calculateTakingAmount` 为截断整数除法，无法单独解释 `+6`（最多对应向下取整偏差），且互补撮合不做该除法；本卡只描述行为与结构，不摘录或再分发源码。

## 4. 跨平台通用 OMS 对账不变量

| 不变量 | 失效症状 | 最低要求 |
| :--- | :--- | :--- |
| **成交数量以 authoritative fills 为准** | 本地停在 ACCEPTED 0 filled，链上已有仓位；或按签名量拒收合法小额 overfill | 区分 side / quote-sized / base-sized / venue order；仅对允许的 BUY 恢复路径生成终态报告，其余显式拒绝 |
| **顶层价与 maker 价分离** | 有 `maker_orders` 时顶层价报 1 或 0 导致启动反复失败、节点重启循环 | 有 maker 匹配时跳过未使用的顶层价校验；无匹配时仍严格报 Invalid |
| **终态权威与冲突处理（open RFC #4876 拟议设计）** | 临时状态与 REST 终态冲突；断连期间更新丢失 | targeted REST 终态优先；冲突进入 sticky hard fault，阻塞新单/撤改直至 reset/restart |
| **恢复时间戳语义** | 把恢复时点误写成 venue 成交时间，或反之导致时间线错位 | 数量修正记在恢复时点，fill 保留 venue match 时间；`ts_last = max(ts_last, ts_init)` |
| **订单关联跨重启持久化** | 重启后 venue order id ↔ client order id 丢失，只能生成 EXTERNAL 单或丢 fill | 传输前持久化预期关联并在启动恢复；未知提交不能只靠进程内状态 |
| **链上 reservation 与市场结算分离（open PR #5967 拟议设计）** | 把钱包批提交 deadline 到期误当市场到期结算 | 只在 finalized block timestamp 超过 deadline 且 finalized nonce 未变时释放；RPC 错误 fail closed |
| **费用与尘埃处理** | 市价 SELL 将 `makerAmount` 截断到 2 位小数（如 5.1975 股仅提交 5.19 股）并叠加 `DUST_SNAP_THRESHOLD=0.01` 股与最小成交/挂单量限制，形成尘埃残余循环 | 对账容忍并单列合法小额净差，不与真正错配混为一谈 |
| **缓存与回看窗** | 会话重启后缺历史，回看窗之前的外部单造成仓位漂移 | 保留订单/成交缓存；明确 reconciliation lookback 与权威持仓报告 |

## 5. 异步成交与恢复时序

```mermaid
sequenceDiagram
    participant S as Strategy
    participant O as OMS
    participant A as Adapter
    participant V as CLOB/Venue
    S->>O: submit BUY order (unsigned)
    O->>A: route order request
    A->>A: sign order / encode payload
    A->>V: POST signed order
    V-->>A: ACCEPTED / order status
    V-->>O: FillReport shares >= signed amount
    O->>O: classify side, quote-sized, base-sized, venue order
    alt authoritative fills and allowed BUY recovery
        O->>O: append cached buy overfill, terminal Filled
        O->>O: ts_last = max(ts_last, ts_init), keep venue match time
    else not allowed recovery (reject)
        O->>O: explicit reject
    end
    opt allowed recovery requires terminal REST
        O->>V: query terminal trades by venue order id
        V-->>O: terminal REST result
        O->>O: conflicting REST triggers sticky hard fault
    end
    Note over O,V: #5967 reservation deadline release is wallet nonce/deadline, not market expiry settlement
```

## 6. 失效方式与边界

1. **把合法小额 overfill 当异常拒收**：Polymarket 签名只锁比例，价格改善与签名截断会产生 6 micro-shares 实测差额；`tick=0.001` 下单次舍入步最高 +10 micro-shares（`tick=0.01` 下同推导为 +100）；一律拒收会让本地订单停在 ACCEPTED 而链上已持仓。上界不覆盖价格改善与多笔拆分撮合。
2. **把 #5967 当已上线修复或市场到期结算**：#5967 截至 2026-12-20 仍是 open PR，实际处理 Deposit Wallet 批提交 reservation deadline 释放，不是市场到期赎回或僵尸持仓回收。
3. **把 #4876 当全部边界已交付**：它是开放 RFC，认证 trades endpoint 的账户 scope、V2 市场、多腿与部分成交覆盖仍未证明；hard fault 粘滞也会阻塞账户新单与撤改，运维必须准备 reset/restart 流程。
4. **把 #5375 当持久关联已实现**：#5375 于 2026-12-17 按 `not_planned` 关闭、无修复 PR，维护者保留现有非阻塞持久化模型；跨进程重启仍可能丢失 venue-order ↔ client-order 关联，只能生成独立 EXTERNAL 单或丢弃 fill。
5. **把 #5951 外推到全部多腿解析**：#5951 只在存在 `maker_orders` 时跳过未使用的顶层 `taker_price` 校验；无匹配时仍报 `Invalid`，不证明其他字段校验或全部多腿解析完备。
6. **把 #5962 当所有恢复竞态解决**：它只覆盖列出的 BUY 恢复路径与排除边界，不开启 `allow_overfills` 仍是推荐姿态；打开 `allow_overfills` 不能替代 authoritative fills 与显式分类。
7. **V2 权限与许可误判**：适配器文档确认 pUSD 6 位小数、PositionManager / Router 权限与 4,315 小时授权（比 180 天少 5 小时），但文档不是交易所规则书；`ctf-exchange-v2` 为 BSL-1.1 且 `Additional Use Grant: None`，许可条款限制生产使用；本库仅引用结构、枚举与许可事实、不摘录源码，这是本卡自设规则；仓库树中也没有 PositionManager / AutoRedeemer 合约文件。
8. **费用与尘埃循环**：taker 费曲线在 $p=0.5$ 最大，官方文档只说费用 rounded to 5 decimal places（Nautilus 文档只说 rounds），不能断言向下取整或逐笔 maker 匹配汇总；尘埃残余循环的根因是适配器文档所述市价 SELL 将 `makerAmount` 截断到 2 位小数（5.1975 股仅提交 5.19 股，剩 0.0075 股），另叠加 `DUST_SNAP_THRESHOLD=0.01` 股、1 pUSD 最小成交额与 5 股挂单最小量；对账必须与真实错配区分。

## 关联卡片

- [实盘 OMS 对账与恢复：未知回执分类、启动与周期对账、保护单绑定与硬重启损失矩阵](live-oms-reconciliation-and-recovery.md)
- [NautilusTrader 架构评析：Rust 核心 + Python 绑定与回测实盘同构设计](nautilus-trader-architecture.md)
- [Polymarket 套利实战：NegRisk 多结局荷兰账本、py-clob-client 下单签名陷阱与跨平台 / UMA 预言机风险](../04-execution-microstructure/polymarket-arbitrage-negrisk-and-oracle-risk.md)
- [预测市场微结构与错价套利](../04-execution-microstructure/prediction-markets.md)
- [定点算术与确定性舍入：float64 失效、加宽溢出证明与 RoundingVariance 记账](fixed-point-arithmetic-and-deterministic-rounding.md)
- [事件溯源复式记账交易账本：科目表、逐币种守恒、双时态与 TigerBeetle/PostgreSQL 落地](event-sourced-double-entry-trading-ledger.md)
- [盘后 T+1 清算、独立 Drop Copy 与四方自动对账分诊](post-trade-clearing-drop-copy-and-four-way-reconciliation.md)
- [Mock 交易所混沌测试与不变量断言：十二类故障注入矩阵、DST 架构与安全/活性对偶](mock-venue-chaos-testing-and-invariant-assertions.md)
- [Polymarket 历史订单簿归档数据层：V1–V3.1 语料分级、9 大统计陷阱与回放边界](polymarket-orderbook-archive-data-layer-and-nine-traps.md)
