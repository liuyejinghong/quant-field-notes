---
id: exec-onchain-clob-architectures-consensus-zk-verifiable-and-fba
title: "新一代链上 CLOB 架构横评：BFT 链上撮合、ABCI++ Memclob、ZK 可验证执行与链上 FBA"
domain: 04-execution-microstructure
subdomain: market-design
kind: architecture
markets: [crypto-perp, crypto-spot]
tags: [onchain-clob, hyperliquid, hyperbft, dydx-v4, memclob, zk-proof, frequent-batch-auction, injective, latency-decomposition]
evidence: practitioner
sources:
  - "Hyperliquid Docs — Optimizing Latency (https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/optimizing-latency)"
  - "dYdX v4 Docs & dydxprotocol/v4-chain repository metadata (NOASSERTION; 仅架构描述，零代码摘录)；v9.0 Designated Proposer Set 公告 (2025-08-31)"
  - "Lighter Docs & elliottech/lighter-go / elliottech/lighter-python (Apache-2.0) SDK 概览"
  - "Paradex Docs & Starknet/STARK 架构说明；Injective Exchange Module（Frequent Batch Auctions）文档"
  - "hyperliquid-dex/order_book_server repository metadata (license=null; 仅运行行为描述，零代码摘录)"
updated: 2026-12-19
summary: "链上 CLOB 分四代：BFT 原生链上撮合、验证者内存簿 ABCI++、链下快速撮合加 ZK 证明、以及按区块统一价 FBA；ZK 只证明撮合规则，不证明无刷量、无审查或冻结期可平仓。"
---

# 新一代链上 CLOB 架构横评：BFT 链上撮合、ABCI++ Memclob、ZK 可验证执行与链上 FBA

> **核心判断**：链上订单簿绕不开**执行三难**——低延迟（亚毫秒到百毫秒级确定性）、抗审查/抗 MEV、以及无需信任的自托管与可验证性。现有四类架构各让渡其中一角：原生 BFT 链上簿最快但验证者集与客户端受闭源/限频约束；ABCI++ 内存簿把短期单留在验证者内存而只把撮合结果上链；链下撮合 + ZK 证明把软确认与 L1 硬终局解耦；链上批次拍卖用统一清算价消除块内重排序，却牺牲连续微秒执行。选型前必须先分清**软确认延迟**与**硬终局/可退出性**是两条不同的时间轴。

---

## 1. 执行三难与延迟分解

任何链上 CLOB 都在以下三者间取舍：

1. **执行延迟**：从下单/撤单到可确定性成交，目标从亚毫秒到百毫秒级；
2. **抗审查与抗 MEV**：排序者、验证者或提议者能否重排、抢跑、审查订单；
3. **自托管与可验证**：用户是否无需信任中心化运营方即可证明资产与执行规则。

端到端延迟可分解为：

$$T_{\text{soft}} = T_{\text{net}} + T_{\text{seq/prop}} + T_{\text{consensus/exec}} + T_{\text{throttle}},\qquad T_{\text{finality}} = T_{\text{soft}} + T_{\text{batch/proof}} + T_{\text{L1/DA}}$$

分别对应网络传输、排序/提议、共识与执行、限频与账户抽象开销，以及批次/证明与 L1/DA 落账；其中 $T_{\text{batch/proof}}$ 只计入硬终局 $T_{\text{finality}}$，不计入软确认 $T_{\text{soft}}$。关键区分是：软确认（`0.5–5ms` 甚至 `0ms` Maker）只代表排序者/撮合方已接受，不代表 L1 硬终局；硬终局前发生回滚，跨所对冲腿就会裸露。

---

## 2. 四类架构对比

| 架构范式 | 代表项目 | 撮合/上链位置 | 确认与延迟特征 | 主要取舍 |
| :--- | :--- | :--- | :--- | :--- |
| 原生 BFT 链上 CLOB | Hyperliquid（HyperCore / HyperBFT） | 订单与撮合直接在 BFT 链上执行 | 中位出块确认约 `0.2s`、p99 约 `0.9s`；撤单/ALO 端到端两区块流水线约 `380ms`，排序抖动 `<10ms` | 延迟受共识/执行约束，验证者集与客户端生态较封闭 |
| 验证者内存簿 + ABCI++ | dYdX v4 | 短期订单在验证者 Memclob 中撮合，仅撮合结果与有状态订单提交链上 | Cosmos SDK + CometBFT；`v9.0`（`2025-08-31`）引入 Designated Proposer Set 压缩提议者延迟与 MEV 方差 | 以提议者去中心化程度换执行一致性 |
| 链下快速撮合 + ZK 有效性证明 | Lighter Core、Paradex、EdgeX、Bullet、Hibachi | 链下撮合，L1/DA 承担结算与数据可用性，ZK 证明撮合正确性 | 软确认 `0.5–5ms`；Lighter 报 `0ms` Maker / `140–300ms` Taker；硬终局取决于证明与 L1/DA | 软件体验好，但证明与 DA 延迟带来硬终局滞后 |
| 链上 FBA（批次拍卖） | Injective Exchange 模块 | Cosmos PoS 模块按区块运行统一清算价批次拍卖 | 块内不再连续撮合，消除块内提议者重排序 MEV | 牺牲连续微秒级执行与队列优先权 |

### 2.1 原生 BFT + 自托管客户端的工程边界

Hyperliquid 的 `hl-node` 二进制闭源，且公开 L2 API 限频，做市商需要运行非验证节点以获取低延迟输入。官方给出的节点配置门槛包括至少 `32` 逻辑核、`128 GB` 内存、`500 MB/s` 磁盘读写，并通过 `--disable-output-file-buffering` 与 `split_client_blocks: true` 获得输入读取加速（约 `70–150ms` 的读取加速明确对应启用 `split_client_blocks: true` 的情形）。官方示例客户端 `hyperliquid-dex/order_book_server`（`license=null`，未积极维护）使用 `hl-node` 的 `--batch-by-block` 标志做批处理，且未覆盖 ALO 优先费（ALO priority fees）等边界情况；它不是生产级低延迟客户端的等价替代。

### 2.2 验证者内存簿 + ABCI++（dYdX v4）

dYdX v4 由 Cosmos SDK 与 CometBFT 构成，短期/未成交订单位于验证者内存的 Memclob，只有撮合事件与需持久化的有状态订单写入链上状态。这种设计缩短了连续撮合的 I/O 路径，但把排序与部分订单状态放在验证者侧；`2025-08-31` 的 `v9.0` 引入 Designated Proposer Set，以压缩提议者延迟与 MEV 方差，代价是活跃提议者数量减少、抗审查与去中心化属性被削弱。

### 2.3 链下快速撮合 + ZK 有效性证明

这一范式把撮合与结算解耦：

| 项目 | 软确认/撮合延迟 | DA 与证明栈 | 工程锚点 |
| :--- | :--- | :--- | :--- |
| Lighter Core | `0ms` Maker / `140–300ms` Taker | EIP-4844 Blobs | 提供 `elliottech/lighter-go` 与 `elliottech/lighter-python`（均为 Apache-2.0） |
| Paradex | 软确认低延迟 | Starknet Appchain + Apache-2.0 S-two STARK | 带 `300ms` 速度缓冲与严格限频的零售通道 |
| EdgeX | 软确认 | StarkEx | ZK 可验证执行 |
| Bullet | `0.5–5ms` | Solana + Celestia + RISC Zero | 早期阶段深度较薄 |
| Hibachi | `0.5–5ms` | SP1 + Celestia（加密） | ZK 与 DA 组合 |

### 2.4 链上 FBA（Injective）

Injective 在 Cosmos PoS Exchange 模块中实现 Budish 等（2015）的 Frequent Batch Auctions：每个区块收集订单后按**单一统一清算价**成交，块内不存在连续时间上的排队先后，因此消除了块内提议者重排序 MEV。代价是放弃了连续限价簿的微秒级执行与价格优先/时间优先的队列收益；适合对块内抢先不敏感、对排序公平性要求高的场景。

### 2.5 按瓶颈选型的判据

| 瓶颈 | 优先考虑 | 需要额外验证 |
| :--- | :--- | :--- |
| 需要连续微秒级挂单成交 | 原生 BFT 链上簿或验证者内存簿 | 客户端闭源/提议者集中度与限频 |
| 接受软确认与硬终局分离、要可验证 | 链下撮合 + ZK 有效性证明 | 证明/DA 延迟、软确认回滚与 OI 深度 |
| 以块内公平排序为首要目标 | 链上 FBA 统一清算价 | 连续报价与队列优先权缺失 |
| 必须自托管并抗排序者停摆 | 结合 L1 逃生舱与多桥/多场所分散 | 冻结窗口内杠杆仓位无法平仓的风险 |

---

## 3. ZK 有效性证明能证明什么、不能证明什么

ZK 证明的验证对象是**给定排序者输入后的状态转移正确性**：撮合、清算与保证金计算是否按价格-时间优先规则执行。但它不能证明：

- **无刷量交易**：证明只能覆盖“撮合规则被正确执行”，无法证明成交量来自真实经济需求；
- **排序前审查与延迟**：排序者可以在交易进入证明批次前不包含、延迟或重排撤单，证明只覆盖已进入批次的输入；
- **冻结窗口内可退出**：证明不解决排序器/L1 暂停期间的仓位风险，也不能替代 L1 Escape Hatch（见 [链上 CLOB 验证者/排序器 MEV 审计与 L1 逃生舱](onchain-clob-validator-mev-and-l1-escape-hatch-mechanics.md)）。

---

## 4. 失效方式与反面证据

1. **把软确认当硬终局**：`0.5–5ms` 或 `0ms` Maker 只是链下/排序者软确认；在 L1/DA 硬终局前若发生回滚或排序器故障，跨所对冲腿仍暴露。
2. **误以为 ZK-CLOB 等于零刷量、零审查**：ZK 证明只保证给定输入下的撮合确定性，不能证明无 wash trading，也不能阻止排序前对撤单的延迟或审查。
3. **官方示例客户端被当作生产级 HFT 客户端**：`order_book_server`（`license=null`，未积极维护）使用 `hl-node` 的 `--batch-by-block` 批处理，且未覆盖 ALO 优先费等边界情况；在高波动时把 L4 快照重建当作可靠低延迟状态机，会遭遇状态失步与维护缺失风险。
4. **低 OI 新兴 ZK-CLOB 的空盘口**：早期 Bullet 等实现可提供亚毫秒至数毫秒级软确认，但深度与未平仓量薄，撮合延迟优势抵不过滑点与无法平仓的风险。
5. **验证者内存簿的去中心化让渡**：dYdX v9.0 Designated Proposer Set 降低延迟与 MEV 方差，但活跃提议者更集中；把“验证者内存撮合”当作完全无需信任的 L1 撮合会低估排序者风险。
6. **链上 FBA 的连续执行缺失**：统一清算价消除块内重排序，但无法提供连续限价簿的微秒执行与队列优先；依赖被动挂单成交的策略在 FBA 架构下收益模型不成立。
7. **原生 BFT 客户端的开放性与限频**：闭源 `hl-node` 与 L2 API 限频迫使做市商自建节点并调整分块同步参数；不掌握这些工程配置就无法获得文档所述延迟优势。

---

## 关联卡片

- [链上订单簿的验证者/排序器 MEV 实证审计与 L1 逃生舱（Escape Hatch）风控边界](onchain-clob-validator-mev-and-l1-escape-hatch-mechanics.md)
- [Perp DEX 做市微结构：费率/延迟二元权衡、防毒流排序与拥塞配额博弈](perp-dex-market-making-microstructure-and-fee-latency-tradeoff.md)
- [延迟套利竞赛与市场设计：CLOB 结构性租金、租金测度与批次拍卖 / Speed Bump / D-Limit 响应谱](latency-arbitrage-races-and-market-design.md)
- [撮合引擎三代演进：按市场分片写线程、状态变更 binlog 组提交与热路径低分配内核](../06-research-systems/exchange-matching-engine-architecture.md)
- [撮合引擎高可用复制与订单簿内存结构：Raft 共识热备、无锁环形缓冲与缓存行隔离](../06-research-systems/matching-engine-ha-replication-and-orderbook-structures.md)
