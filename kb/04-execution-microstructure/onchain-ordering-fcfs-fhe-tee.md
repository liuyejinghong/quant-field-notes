---
id: exec-onchain-ordering-fcfs-fhe-tee
title: "链上排序隐私与延迟极限：FCFS 抢跑延迟下界、FHE 盲套利与 TEE 区块构建"
domain: 04-execution-microstructure
subdomain: onchain-ordering
kind: concept
markets: [crypto-spot, defi, crypto-perp]
tags: [fcfs, front-running, clock-synchronization, fhe, tfhe, tee, unichain, rollup-boost, mev, commit-reveal]
evidence: empirical
sources:
  - "Flashbots Writings (2022-09-08), Can First Come First Served-Based Transaction Ordering Prevent Front-Running?, https://writings.flashbots.net/fcfs-and-front-running"
  - "Flashbots Writings (2024-07-19), Mitigating MEV with FHE - Blind Arbitrage on Ethereum, https://writings.flashbots.net/blind-arbitrage-fhe"
  - "Flashbots Writings (2025-05-02), The First L2 TEE Block Builder is Live on Unichain Mainnet, https://writings.flashbots.net/unichain-mainnet"
updated: 2026-12-19
summary: "FCFS 抢跑可行性由网络端到端延迟不确定性与 Lundelius–Lynch 时钟同步下界决定；TFHE 盲 backrun 原型中 RLP 解析约 19–39 秒，最优量计算约 504–1,025 秒（80 位 AVX512 下限约 504 秒）。"
---

# 链上排序隐私与延迟极限：FCFS 抢跑延迟下界、FHE 盲套利与 TEE 区块构建

> **核心判断**：FCFS（先到先得）排序无法阻止抢跑——只要「收到待抢跑交易 → 构造抢跑交易并送达多数节点」的时间差小于共识轮长或端到端延迟不确定性 $\varepsilon$，抢跑就成立；而在每个节点看到明文之前必有一个节点先看到，于是 commit-reveal、FHE 与 TEE 只是**把抢跑窗口换成隐私/解密/可信硬件边界**。FHE 盲套利原型证明协议可行，但单次最优量计算需 500–1,000 秒量级且尚未实现密文域内 ECDSA 验签；Unichain 的 Rollup-Boost 已把 TEE 外部构建者与 revert protection 送上主网；可验证排序证明与 200ms Flashblocks 在 2025-05-02 原文发布时均属路线图，截至 2026-12 Unichain 官网仅将 200ms Flashblocks 标为上线，公开可验证排序证明仍未核验/未上线。

---

## 1. FCFS 下抢跑可行性的延迟不等式

设 $d_{E2E}^{\text{nodes}}$ 为交易从发出到被（多数）节点收到的时间，$d_{E2E}^{\text{front-runner}}$ 为抢跑交易从发出到被多数节点收到的时间（近似等于抢跑者收到待抢跑交易的时间），$d_{TX}$ 为抢跑者构造并签名一笔抢跑交易所需时间，$\Delta$ 为 FCFS 共识协议的轮长（须足够大以保证所有节点收到交易，同时也决定节点能区分先后顺序的粒度）。

### 1.1 轮长主导的可行性条件

若网络同步模型下轮长 $\Delta$ 大于抢跑路径时间差，则抢跑可能：

$$
2\cdot d_{E2E}^{\text{front-runner}}+d_{TX}-d_{E2E}^{\text{nodes}}<\Delta \;\Longrightarrow\; \text{front-running possible}
\tag{1}
$$

按原文的粗略估计：$d_{E2E}^{\text{front-runner}}$ 约 **50–200 ms**，$d_{E2E}^{\text{nodes}}$ 约 **100–1000 ms**，$d_{TX}$ 约数毫秒至数十毫秒；在无许可互联网环境下，因丢包重传与超时，$\Delta$ 可能达到**数分钟**量级。取 $d_{TX}$ 两端为 5 ms 与 50 ms，代入式 (1)：

- 下界：$2\times 50+5-1000=-895$ ms；
- 上界：$2\times 200+50-100=350$ ms。

得到区间 $[-895\text{ ms},350\text{ ms}]$，严格小于数分钟；即使把协议改进到能应对部分丢包、$\Delta$ 降至秒级，区间仍然整体小于 $\Delta$，抢跑依然可行。注意这里 $d_{E2E}^{\text{front-runner}}$ 比平均节点快，是因为有经济激励的抢跑者会选择更优网络位置；送交易到多数节点 vs 节点间 gossip 也非独立，原文指出实际可能更容易抢先。

### 1.2 时钟同步下界把 $\Delta$ 换成 $\varepsilon$

在无许可互联网上，分布式系统时间排序受端到端延迟不确定性限制。即使所有节点诚实、全互连且时钟振荡器完美（无漂移），Lundelius–Lynch 也不可能性结果表明：$n$ 个节点的时钟同步误差不可能优于

$$
\varepsilon\left(1-\frac{1}{n}\right), \qquad \forall n\ge 2
$$

其中 $\varepsilon$ 为端到端延迟不确定性。式 (1) 相应变成：

$$
2\cdot d_{E2E}^{\text{front-runner}}+d_{TX}-d_{E2E}^{\text{nodes}}<\varepsilon \;\Longrightarrow\; \text{front-running possible}
\tag{2}
$$

原文估计 $\varepsilon$ 约 **100–300 ms**（受路由器/交换机缓冲、操作系统调度、时钟误差、非对称单向延迟与路径变化影响），且即使两台直连主机之间也无法精确测量端到端延迟——精确测量要求两台主机时钟完美同步，而这本身不可能。代入式 (2) 得 $[-895\text{ ms},350\text{ ms}]<[100\text{ ms},300\text{ ms}]$：虽然对上界 350 ms 与下界 100 ms 并非处处满足，但区间中**多数取值满足**，说明抢跑仍不能被完全消除；能做的只是把系统推到接近理论极限的位置。

### 1.3 消除位置优势后的残余窗口

若强制 $d_{E2E}^{\text{nodes}}\approx d_{E2E}^{\text{front-runner}}$（例如节点高度全互连，或客户端直接把交易发给多数节点，代价是随节点数增长的通信开销），式 (2) 退化为：

$$
d_{E2E}+d_{TX}<\varepsilon \;\Longrightarrow\; \text{front-running possible}
\tag{3}
$$

取 $d_{E2E}$ 约 **200–400 ms**、$d_{TX}$ 仍为 5–50 ms，得 $[205\text{ ms},450\text{ ms}]$ 与 $[100\text{ ms},300\text{ ms}]$ 比较：区间仍大幅重叠，上界 450 ms 超过 $\varepsilon$ 下界 100 ms，故这种方法只在一定程度上有效，仍不能完全阻止抢跑。

---

## 2. 为什么 FCFS 只能缓解：等待证明与内容隐藏

原文给出三类缓解/预防路径及其硬约束：

1. **强制用户等待可证明的时间**：若能使 $d_{TX}\approx\varepsilon$（客户端提交「交易创建后确实过了 $\gtrsim\varepsilon$ 时间」的证明，且证明不能提前伪造），式 (3) 永久不可满足，抢跑可被阻止。代价是用户必须**可验证地等待**才能发交易：在 FCFS 排序下额外等待可从约三倍区块时间降到约 $\varepsilon$ 量级。
2. **整体拖慢端到端延迟**：把 $d_{E2E}$ 拉长同时会放大 $\varepsilon$，除非 $d_{E2E}$ 能比 $\varepsilon$ 增加得更快，否则无效；在无许可互联网环境中不可行。
3. **在排序固定前隐藏交易内容**：commit-reveal 或阈值加密等价于在**不放大 $\varepsilon$** 的前提下增大有效 $d_{E2E}$，并同时让 $d_{E2E}^{\text{nodes}}\approx d_{E2E}^{\text{front-runner}}$；决定性参数是 commit 与 reveal（或加密与解密）之间的时间差。FCFS 排序的作用是缩短这段所需等待。
   - **Commit-reveal 的免费期权问题**：若 commit 免费且 reveal 无法强制执行，用户可机会主义地批量提交 commit，只在对自己有利时才 reveal，形成 spam 与期权价值。
   - **阈值加密**：面临计算与通信效率挑战，以及如何激励阈值节点在可被收买时持续诚实的问题。
   - **共同的最终揭示者特权**：无论使用何种内容隐藏方法，交易内容终须在某一时刻揭示，**总有一个节点最先看到明文**，因而能最先对其中暴露的 backrun/套利机会行动。即使防住了 front-running，剩余 MEV 机会的访问权也被集中到最先揭示的一个或少数实体手中，而不再民主。

---

## 3. FHE 盲后跑原型：TFHE/tfhe-rs 的实测与缺口

### 3.1 三方协议与安全假设

场景含三方：**用户**（提交加密交易，要求隐私保证）、**搜索者**（用预定义算法策略盲 backrun）、**构建者**（接收有序 bundle 并按原样插入候选区块）。原型假设构建者可信地生成密钥并通过安全信道与用户共享密钥；构建者有权解密 bundle 内两笔交易。使用 tfhe-rs 默认 TFHE 参数，按 Lattice Estimator 提供至少 **128 位安全**；更现实的公钥与阈值 FHE 超出该研究范围。

协议流程：

1. 用户提交完整加密交易；搜索者输入策略约束与参数（如目标池、可接受的 gas/限价条件、Uniswap v2 定价常数）。
2. 搜索者无法看到执行结果反馈，FHE 只输出可盈利 backrun 交易或空交易；通过加密 RLP 解析器读取交易字段并逐项与策略比较，维护加密布尔量 `match`；任一条件不满足时输出填零空交易（规避 FHE 难以处理分支）。
3. 满足条件时，用加密算术求 Uniswap v2 最优买入量：

$$
\text{amount}=\frac{\sqrt{\text{PREC}\cdot X\cdot\left(\text{FEE}^{2}\cdot\text{PREC}\cdot X+4\cdot\text{PRICE}\cdot Y\cdot(1-\text{FEE})\right)}+\text{PREC}\cdot X\cdot(\text{FEE}-2)}{2\cdot\text{PREC}\cdot(1-\text{FEE})}
$$

式中 $X,Y$ 为初始储备，搜索者把 `FEE`、`PRICE`、`PREC` 作为策略参数输入，$X,Y$ 来自加密用户交易。最大难点是标量除法与加密数开方；原型用 Newton 法求平方根并限制到 **5 轮**，开方本身在 AWS hpc7a.96xlarge 上约需 **20 秒**。

**数据类型**：Uniswap v2 合约把储备表示为 112 位无符号整数，FHE 版改用 tfhe-rs 支持的 128 位无符号整数；EVM 不支持分数，Uniswap 用 224 位（112 位整数 + 112 位小数）表示分数；计算推进时进一步采用 256 位无符号整数避免加密乘法与后续运算溢出。

### 3.2 性能、内存与通信实测

测试平台：128 核 Intel Xeon Platinum 8375C（2.90 GHz，启用 AVX512）。策略常数以 128 位明文无符号整数表示；密钥生成与加密耗时相对核心负载可忽略，可放入预处理阶段摊销。

| 阶段 | 128 位运行时间 (s) | 内存 (kB) | 80 位运行时间 (s) | 相对 128 位加速 |
| :--- | :--- | :--- | :--- | :--- |
| RLP（明文） | 36.706 (±0.193) | 331,992 | 22.607 (±0.143) | 1.62× |
| RLP（加密） | 38.782 (±0.336) | 334,000 | — | — |
| RLP（明文 + AVX512） | 31.787 (±0.921) | 337,100 | 19.277 (±0.098) | 1.90× |
| Amount | 1024.928 (±0.925) | 432,116 | 619.325 (±0.429) | 1.65× |
| Amount（AVX512） | 846.409 (±3.134) | 462,146 | 504.351 (±10.25) | 2.03× |

要点：

- **最优量计算比 RLP 解析慢约 28×（约 1.45 个数量级；原文粗称约两个数量级）**：128 位明文下 1024.928 / 36.706 ≈ 27.9×，AVX512 下 846.409 / 31.787 ≈ 26.6×，原因是 Newton 迭代中的连续同态除法/开方。
- **AVX512 相对 AVX2 约快 20%**（原文对比结论），但消费级 CPU 通常不具备 AVX512，需要服务器级硬件；表中加速列按原文以 128 位基线计（如 Amount AVX512 行为 1024.928 / 504.351 ≈ 2.03×，而同启 AVX512 的 128→80 位比值为 846.409 / 504.351 ≈ 1.68×），80 位整体节省约 1.6–2.0×。
- **带宽与密钥体积**：TFHE 的 server key 约 **105 MB**，交易与策略密文分别约 **47 MB** 与 **20 MB**；尽管密文膨胀显著，仍比上一版基于秘密共享的 MPC 后跑协议通信更高效。
- **未实现的关键步骤**：以太坊要求交易带 ECDSA 签名，把搜索者私钥纳入加密输入意味着要在密文域完成 ECDSA 签名（含模逆等重运算），当前原型**跳过该步骤**，因此尚未可用于真实链上部署。此外仅支持单笔输入交易、仅针对 Uniswap v2，策略分支能力有限。

---

## 4. Unichain Rollup-Boost：TEE 外部构建者与回滚保护

Flashbots 与 Uniswap Labs 于 2025-05-02 宣布 Unichain 成为首个发布 Rollup-Boost 并在主网部署 TEE 区块构建的 L2。已上线/声明的能力与路线图需分开看：

- **首个小里程碑**：Unichain 是首批拥有**外部区块构建者**的 L2 之一（去中心化路线的一步）；该外部构建者运行在 **TEE（可信执行环境）** 中，为首个部署于 L2 的此类构建者。
- **首个主网 revert protection**：内置回滚保护减少用户摩擦、提升 AMM 等 DeFi 系统效率，并降低用户为失败交易付费的概率；文章强调这是 Rollup-Boost 最重要的特性之一。
- **路线图（截至 2025-05-02 原文发布时非已上线）**：Unichain × Rollup-Boost 路线图包括 **200ms Flashblocks**（截至 2026-12 Unichain 官网已标为上线）以及面向 **TEE 排序可验证性**的公开证明（public attestations）。
- **测试方法**：Flashbots 使用 Contender 在真实链状态上可重复模拟交易与 bundle，基准测试入块时间、gas 用量等指标后再上线主网；参与者还包括 OP、Base、World、Conduit、Gelato、Nethermind 等。

---

## 失效方式与边界风险

- **误以为 FCFS 能消灭抢跑**：FCFS 只把排序粒度压到端到端延迟不确定性 $\varepsilon$ 附近；在 $\varepsilon$ 与网络位置优势下，式 (2)、式 (3) 的区间仍与 $\varepsilon$ 重叠，且更细粒度只能在更许可、更受信任的网络中实现。把「协议保证 FCFS」当成「无抢跑」会系统性高估用户保护。
- **把增加延迟当解决方案**：整体拉长 $d_{E2E}$ 会同步放大 $\varepsilon$；而强制等待证明会把成本转嫁到用户体验（约 $\varepsilon$ 的可验证等待），在无许可互联网下并非免费。
- **忽略 commit-reveal 的免费期权与垃圾提交**：若 commit 不收费、reveal 无强制，搜索者/用户可以批量占位、只在有利时揭示，把隐私机制变成 spam 源。
- **误以为隐藏内容就能民主化剩余 MEV**：最终揭示必有最先看到明文的节点，backrun/套利机会会向该节点集中；阈值加密还需解决效率与节点诚实激励，尚未有完整答案。
- **把 FHE 原型当可部署系统**：单次 Amount 计算约 **504–1,025 秒**（AVX512 也约 504 秒），RLP 解析约 **19–39 秒**，内存约 **332–462 MB**，密钥 105 MB、密文 47 MB+20 MB；并且**跳过 ECDSA 签名**、仅单交易/Uniswap v2、依赖可信构建者与 128 位参数假设，距离实时区块竞拍不可用。
- **把 TEE 当无信任根**：Unichain 已上线的是 TEE 外部构建者与 revert protection；TEE 本身仍需信任硬件与远程证明假设，且截至该文公开排序证明与 200ms Flashblocks 仍属路线图目标（截至 2026-12 Unichain 官网已将 Flashblocks 标为上线），不能把公开证明当作已实测吞吐或已可验证排序结论。
- **revert protection 的边界**：它降低用户为失败交易付费与失败执行摩擦，但不改变区块重组、排序者宕机或跨链桥等系统性风险，也不等于交易执行价格无滑点保证。

---

## 关联卡片

- [美股 23/5 隔夜交易微结构](us-equities-23-5-overnight-market-structure.md)
- [链上 MEV 供应链、订单流拍卖与扩容边界](mev-supply-chain-ofa-and-scaling-limits.md)
- [Pro-Rata 撮合、超额挂单博弈与一跳市场队列控制](pro-rata-matching-overquoting-and-queue-games.md)
- [自成交预防（STP/SMP）与洗售合规](self-trade-prevention-stp-smp-and-wash-trade-compliance.md)
- [高频回测中的概率队列位置与双边延迟建模](queue-position-and-latency-modeling.md)
- [延迟套利竞赛与市场设计](latency-arbitrage-races-and-market-design.md)
- [提议者-构建者分离 PBS、私有 RPC 与 DEX-CEX 套利机制](mev-pbs-and-orderflow-protection.md)
- [链上 Backrun 与 1inch 限价单套利](onchain-backrun-and-1inch-limit-order-arbitrage.md)
- [链上订单簿验证者/排序器 MEV 与 L1 逃生舱](onchain-clob-validator-mev-and-l1-escape-hatch-mechanics.md)
- [集中流动性 AMM、LVR 与 JIT 流动性博弈](uniswap-v3-lvr-and-jit.md)
- [美股订单路由、Wholesaler 内部化与 PFOF](us-equity-order-routing-pfof-and-internalization.md)
