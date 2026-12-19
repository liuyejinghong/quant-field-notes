---
id: exec-mev-supply-chain-ofa-and-scaling-limits
title: "链上 MEV 供应链、订单流拍卖与扩容边界：从 PBS 四拍卖到 spam 税与并行构建"
domain: 04-execution-microstructure
subdomain: onchain-mev
kind: concept
markets: [crypto-spot, defi, crypto-perp]
tags: [mev, pbs, order-flow-auction, exclusive-order-flow, spam-auction, parallel-builder, cross-domain-mev, rollup, fee-escalator]
evidence: empirical
sources:
  - "Flashbots Writings (2022-05-02), The MEV Supply Chain - a peek into the future of this industry, https://writings.flashbots.net/mev-supply-chain"
  - "Flashbots Writings (2022-09-12), order flow, auctions and centralisation I - a warning, https://writings.flashbots.net/order-flow-auctions-and-centralisation"
  - "Flashbots Writings (2022-09-19), order flow, auctions and centralisation II - order flow auctions, https://writings.flashbots.net/order-flow-auctions-and-centralisation-II"
  - "Flashbots Writings (2024-01-17), Illuminating Ethereum's Order Flow Landscape, https://writings.flashbots.net/illuminate-the-order-flow"
  - "Flashbots Writings (2025-06-16), MEV and the Limits of Scaling, https://writings.flashbots.net/mev-and-the-limits-of-scaling"
  - "Flashbots Writings (2024-11-05), Parallel block building, https://writings.flashbots.net/parallel-builder"
  - "Flashbots Writings (2021-12-03), Unity is Strength - A Formalization of Cross-Domain Maximal Extractable Value, https://writings.flashbots.net/cross-domain-mev"
updated: 2026-12-19
summary: "从五角色 MEV 供应链与独占订单流威胁出发，对比显式首价 OFA 与隐式 Dutch fee escalator，汇总 2023-11 以太坊四层顺序拍卖份额，并量化 L2 spam 的 6× 费用错配、~650× 效率缺口与并行构建收益。"
---

# 链上 MEV 供应链、订单流拍卖与扩容边界：从 PBS 四拍卖到 spam 税与并行构建

> **核心判断**：MEV 不是单一搜索者的利润，而是一条由**用户、钱包/前端、搜索者、构建者、验证者**组成的供应链；当订单流在源头被**独占（EOF）**，PBS 的 builder 竞争会被收买或锁定，价值向供应链中游集中。订单流拍卖（显式首价或隐式 fee escalator）把排序租金返还用户，但 2023-11 以太坊数据已显示做市与构建高度集中；在 L2 上，缺乏正式排序拍卖使竞争退化为**原始 gas 消耗的 spam 拍卖**——按 gas 消耗计的效率缺口约 650×（同等经济结果 ~200k vs ~130M gas）；费用/资源错配另为 OP Mainnet ~6×（57% gas / 9% 费用）、Base ~4×（56% gas / 14% 费用，推导值），规模扩张的收益被 spam 吞噬。

---

## 1. 五角色供应链与 Utopia/Dystopia 判据

MEV 供应链描述「帮助用户把意图转化为最终状态转换」的整条活动链，在任意排序规则或缓解机制下都存在。

| 角色 | 职责 | 关键决策/商业动机 |
| :--- | :--- | :--- |
| User | 持有状态转换意图（如以最优价 USDC 换 ETH） | 暴露多少交易信息、使用公开池还是私有路由 |
| Wallet | 把意图编码成链上可理解交易；含 Dapp UI、钱包与合约协议 | 把交易送往公开 mempool，还是送往限制搜索者行为的私有路由（如 Flashbots Protect） |
| Searcher | 从各类来源取得交易，转换为 bundle 等复杂交易类型，提取 MEV | 套利、清算、流动性供给；在失灵供应链中可获取与服务不匹配的价值 |
| Builder | 聚合交易并构造区块；以太坊 PoW 时期由矿池担任，L2 由 sequencer 担任 | 合并冲突交易、竞拍区块价值 |
| Validator | 共识验证与最终确定区块；PBS 将 builder 与 validator 分离 | 通过 MEV-Boost 等市场接收 builder 出价 |

**价值归属是判据**：在「MEV Dystopia（中心化区块构建）」中，用户产生的 MEV 被供应链中游捕获，路径包括掌握策略垄断的搜索者纵向整合上下游、形成「MEV MegaFund Blackbox」；在「MEV Utopia（去中心化区块构建）」中，MEV 以现金返还、gas 补贴或网络安全补贴返还用户，各角色由低进入壁垒的独立实体在开放市场竞争。Flashbots Auction 成功在搜索者与构建者之间建立市场，Flashbots Protect 与 MEV-Boost 再把市场扩展到其他层。作者强调 Utopia 不可达、现实位于两极之间，框架用于判断产业演化方向而非预测终点。

---

## 2. 独占订单流（EOF）如何威胁 PBS

### 2.1 好 MEV 市场的四个性质

文章把 MEV-Boost 形式的 PBS 市场目标写为：**提议者占优策略**（提议者自行构块的最优收益最多只比通过 builder 市场高出边际收益，approximately dominant strategy，防止质押集中）、**无寻租**（多数 MEV 不停留在搜索者/构建者，回流生态系统）、**抗审查**（合法订单最终被纳入且不明显延迟）、**用户体验改善**（利用供应链新增的专业参与者改进体验）。

### 2.2 订单流定义的排他性

**订单流**（OF）是任何能改变链状态的订单集合（交易、账户抽象 intent 等），**独占订单流**（EOF）是访问 OF 的排他权。若钱包/前端把订单只发给单一 builder：

1. 用户与钱包厌恶延迟，会倾向发给**纳入率最高**的 builder，进一步放大其主导地位；
2. builder 间的竞争在均衡状态下会把大部分收入用于互相竞价；少数 builder 可合谋压低出价形成 **bidding ring**，把租金留在中游；
3. 新 builder（文中 Bob）即使算法更好、功能更强，也无法获得订单流：originator 已与在位 builder 签有 PFOF 或集成协议，切换还会带来延迟惩罚；
4. 掌握多数价值流的 builder 能影响提议者激励：面对 crlist 等诚实行为，主导 builder 可选择不把区块发给该提议者，使提议者被迫在「诚实」与「高收益」间二选一，长期侵蚀抗审查。

原文引用一项估计：**Infura 占以太坊总订单流的比例超过 70%**，提示少数大实体「弹指间」就能破坏 builder 市场；但这只是估计值。EOF 的额外风险还包括：激励错配使 builder 不再有动力开发账户抽象、无 gas 撤销、预确认等用户体验功能；反过来，单纯强制所有订单回公开 mempool 也未必最优，因为统一对称流量下只有算法严格占优的 builder 能拿到区块，未必能维持足够多的 builder 与抗 capture 能力。提出的目标是：**Every order flows to every builder which supports its required features.**

---

## 3. 订单流拍卖的两种设计：显式首价 vs Fee Escalator

| 维度 | 显式首价 OFA（Option 1） | Fee Escalator 隐式 Dutch 拍卖（Option 2） |
| :--- | :--- | :--- |
| 机制 | 用户暂时扣留执行权限（如 2–3 秒），公开足够信息让提取者估值并竞价 | 把随时间变化的费率/价格曲线写进订单本身，随区块推进自动加价，无需受信任拍卖商 |
| 均衡价格 | 完全竞争下出价趋近 $v-\mathbb{E}[\text{inclusion cost}]$，其中 $v$ 为该订单暴露的机会价值 | 若用户知道确切 MEV，可把执行价设为 $v-\epsilon$ 几乎全额回收；不知价值则用曲线近似 |
| 代表实现 | Rook、RFQ 系统（如 1inch、0x、Airswap；只支持市价单等特定格式，理想形式应通用） | 负费用（用户获 pay）与直接支付均可；需 timeout 参数防费用无界；可由钱包/UI 抽象化 |
| 主要风险 | 受信任拍卖商（目前设计均中心化，无公开的去中心化/密码学拍卖方案）；中标者过度出价后行使 last look、恶意出价 griefing、不执行导致需重启或退回公开池；执行强制机制会促使搜索者向多个 builder 提交，带来碎片化 | 曲线设置困难：设得太低且不够陡会拖延执行；设得太高则执行快但用户少拿价值；以太坊出块慢放大该矛盾，倾向陡峭低分辨率曲线而损失价值；需要新订单格式与新 mempool 支持 |
| 共同短板 | 信息不完全下的决策：显式拍卖由提取者面对估值不确定，fee 曲线由用户面对曲线不确定；低效最终体现为**额外延迟**或**用户价值损失** | 同左；两者都显著优于现状，但与直观最优相比仍存在固有成本，且构成一个公开研究问题 |

补充观察：若执行强制足够强，中标搜索者会倾向向多个 builder 同时提交 bundle 以保证执行，从而把订单流分发出去、降低单一 builder 捕获；但这也引入估值近似与执行惩罚成本。

---

## 4. 2023-11 以太坊四层顺序拍卖实证数据

数据窗口为 2023 年 11 月 1–30 日，覆盖 45 个被标注前端；Dune 查询按链上首个入口去重（如 MetaMask 经 1inch 路由只算 MetaMask 的量）。该窗口录得 **\$14B** 直接调用前端路由合约的以太坊 DEX 成交量。

### 4.1 四层拍卖与参与者

| 层级 | 代表机制 | 原文实证数据（时间窗口不一，见各行标注） |
| :--- | :--- | :--- |
| Solver 拍卖 | Cowswap、1inch Fusion、Uniswap X | 三个 solver 拍卖合计 **22 个 solver**、接入 **超过 33 个流动性源**；按类别统计零售量 **\$3.67B（26.3%）** 走这三家；Cowswap 13 个 solver；按前端统计 Uniswap 前端与钱包 **\$4.03B**（2.2M 笔、370K 用户，占 29%/44%/47%）、1inch 前端与 API 集成商 **\$3.9B**（68K 用户） |
| Market Maker/RFQ 拍卖 | 1inch、0x、Airswap RFQ 与 Hashflow | 通过单次 Hashflow API 集成，**8 家做市商**竞争覆盖 Cowswap、1inch Fusion/API、Paraswap 上 **\$1.45B（ETH/BTC 量的 45%）**；Hashflow 做市商实际成交 **\$374M**，超过 0x 与 1inch RFQ 做市商合计两倍；Hashflow/RFQ 对做市商收动态费：风险交易（USDC-WETH）**30 bps**、稳定币（USDC-USDT）**10 bps** |
| 订单流拍卖 OFA | MEV-Blocker、Flashbots Protect（MEV-Share） | **2M 笔（41%）** 零售交易、**\$6.3B（45%）** 成交量经私有 RPC；MEV-Blocker（自 2023-04 起）上 **52 个原子搜索者**累计 207 ETH / 15k 次 backrun；MEV-Share（自 2023-05 上线）上 **38 个** 累计 63 ETH / 2.7K 次 backrun；搜索者出价的 **90%** 退给指定地址、**10%** 归 builder；Cowswap solver 交易自 2023-04 以来被 backrun **7,700 次**、累计退款 **376 ETH**；Cowswap 2023-05 至 12 月发放 solver 奖励 **388 ETH**；Unibot 用户（2023-07 至 12 月）230 次 backrun 共获 3.6 ETH（均值 0.016 ETH，最高单笔 0.255 ETH） |
| 区块拍卖 | MEV-Boost | **41 个 builder** 活跃竞争；2024-01 前两周 **SCP 的 beaverbuild 与 Wintermute 的 rsync 合计构建 61%** MEV-Boost 区块；11 月全网链路涉及 33 个 solver、12 个做市商、90 个 OFA backrunner、41 个 builder，覆盖 12,000 个交易对 |

> 口径提示：按前端统计（Uniswap \$4.03B / 29%、1inch \$3.9B）与按类别统计（Solver 拍卖 \$3.67B / 26.3%）为重叠分区，不可直接相加；各行时间窗口不一，已按原文标注。

### 4.2 质押门槛与集中度

- **准入质押**：Cowswap 要求 solver 质押 750K/1.5M COW（约 **\$415k**）与 500k cUSDC；1inch Fusion 要求 resolver 至少持有 **5% unicorn power**，约 1M 1INCH（约 **\$435k**）锁定两年。通过 Hashflow 等集成接入可绕过 solver 质押门槛，同时接触更多交易对；但控制执行与 last look 的权利又强化了直接集成动机。
- **集中度**：1inch Fusion 在 2023-11 由 1inch Labs 自己吃掉 **50%** 量，Wintermute（Rizzolver）与 Tokka Labs（The T）分别 **24%** 与 **10%**；Uniswap X 上 **90%** 量由四家 incumbent 做市商成交，其中 Wintermute 独占 **60%**；Uniswap X 要求中标 solver 对其赢得的拍卖中 **90%** 订单必须成交（聚合口径）。
- **信息泄漏**：Uniswap X 在授予独占期、做市商选择不成交、拍卖失败各阶段都会泄露价格信号，其他参与者可在链上与 CEX 抢在成交前行动；Cowswap 与 1inch Fusion 的开放限价簿也能看到交易对、方向与限价。作者指出这些隐私缺口会伤害长尾与大额交易，而 MEV-Blocker/MEV-Share 的隐私承诺依赖中心化 RPC/构建者可信。

### 4.3 与 TradFi PFOF 的对照

超过 **90%** 的美国零售订单被直接路由给六家批发做市商，而非挂牌交易所；SEC 在 2022 年 12 月提议以 **100–300ms 的逐单拍卖**（由「开放竞争交易中心」运营）替代 PFOF。Citadel 的评论信则警告逐单拍卖会公开标的、方向与限价，并在 100–300ms 延迟窗口内引发抢跑与拍卖失败，且对单笔大额订单与低流动性/长尾股票影响更大。作者据此认为，DeFi 的 solver 拍卖是在规模上试验「逐单竞争报价」，但开放订单簿与受信任 OTC/RPC 同样需要解决隐私与抢跑。

---

## 5. L2 Spam 拍卖与扩容的极限

### 5.1 四个根因

高吞吐链上的垃圾交易并非偶然，而是四项性质的合理反应：

1. **交易表达力**：交易是可编程合约，能表达依赖入块时状态的复杂条件逻辑；
2. **私有 mempool**：保护用户免受抢跑，同时让搜索者看不到待执行用户流，只能盲发交易探测；
3. **低费用**：单次成功利润可覆盖数百次失败；
4. **缺少高效拍卖**：没有正式表达交易排序偏好的渠道，竞争退化为原始 gas 消耗——**spam 拍卖**。

### 5.2 实测规模与错配

Spam 判定启发式：交易至少 4 次调用 DEX 价格接口（如 `slot0()`、`getReserves()`）且不转移任何代币。该判定主要覆盖盲 backrun 套利，**不覆盖清算等其他 MEV**。

| 指标 | 原文实测值 |
| :--- | :--- |
| Solana | MEV bot 消耗 **40%** blockspace |
| 多 rollup | spam 占 gas 消耗常超过 **50%**，但付费低于总费用 **10%** |
| OP Mainnet | spam 用约 **57%** gas、只付约 **9%** 费用，错配约 **6×**（57/9 ≈ 6.3） |
| Base（2025 年 2 月百万区块） | 约 **56%** gas、**26%** L1 DA、**14%** 费用；费用占比 14% 与 gas 56% 错配约 4×（推导值） |
| Base 原文示例机器人单次成功套利成本（单主体样本，非全网均价） | 一次成功套利利润 \$0.12、费用 \$0.02，但平均消耗约 **132M gas**（约 4 个完整以太坊区块），伴随约 **350 笔**失败交易；单笔失败约 2.6M gas 为原文高耗样例，与 132M gas / ~350 笔失败交易（隐含均值 ~377k gas/笔）不可直接相乘 |
| Base 扩容被 spam 吃掉 | 2024-11 总 gas 吞吐 15 Mgas/s、有效吞吐仅 12 Mgas/s；2024-11 至 2025-02 总吞吐增加 11 Mgas/s（约三个以太坊主网容量），几乎全部由 spam 消耗，有效吞吐大致持平；2 月中 Libra 事件后交易/MEV 下降，有效吞吐才重新贴合总吞吐 |
| 集中度 | 仅 **2 个实体** 贡献 Base 上超过 **80%** 的 spam（按利润归集地址聚合） |
| 效率缺口 | Uniswap v3 两跳套利可低至约 **200,000 gas**，同等经济结果在 Base 消耗约 **130M gas**，缺口 **~650×**（130M / 200k = 650） |

### 5.3 缓解方向与其边界

文章主张：保留智能合约表达力与低费用，通过**可编程隐私**（TEE 内允许搜索者读取待执行状态但可验证地只能 backrun、不能 sandwich/泄漏）与**显式排序竞价**替代 spam 拍卖。需注意原文脚注明确指出：高效且公平的显式拍卖需要网络传播与计算时间，会给区块时间带来下界，因而存在「最大化区块空间利用率」与「最小化出块时间」的权衡；且 spam 启发式可被「转账代币」轻易规避，分类需随对抗演化迭代。

---

## 6. 并行区块构建：冲突图架构与收益分布

并行构建不把所有交易视为潜在冲突，而是把共享存储读写的交易归入冲突组、独立交易并行处理：

- **Conflict finding**：维护存储槽与交易组的映射，按冲突数走三条路径：无冲突新建独立组、单冲突并入既有组、多冲突合并所有相关组；
- **Task generation**：为每个冲突组生成带优先级（Low/Medium/High）的任务，并允许多算法（Greedy、ReverseGreedy、Length、AllPermutations、Random）并行尝试；
- **Conflict resolution**：线程池从共享任务队列取任务并行求解，写入共享 `BestResults`，并缓存公共子序列仿真结果降低重复计算；
- **Block assembly**：汇总每组最优解与独立交易，合并成最终区块。

| 测试环境 | 结果 |
| :--- | :--- |
| 高 MEV 日 2,000 区块回测 | 并行构建在 **50%** 区块优于单用贪心算法，合计多产出 **40 ETH**；收益高度集中：前 20 个区块贡献 25 ETH，前 75 个贡献 35 ETH |
| 低 MEV 2,000 区块回测 | **60%** 区块优于任一贪心算法，但增量极小：最佳区块多 0.05 ETH，有增量的中位区块低于 0.005 ETH |
| 实盘首周（低 MEV） | **19%** 区块优于其他算法；其中 **3%** 的区块价值比次优算法高 **100%**；作者认为实盘 19% 低于回测 50–60% 可能源于冲突发现与异步通信延迟 |
| 已知缺陷 | 少数交易被贪心算法纳入而未被并行构建纳入，原文承认实现仍有 bug |

---

## 7. 跨域 MEV 合谋的形式化

文章把每个互联区块链（如以太坊执行层、Layer 2、分片等）称为一个 **domain**，定义跨域 MEV 为「依赖两个或更多域的交易共同排序才能提取的价值」。其核心用途是**度量不同域 sequencer 之间相互合谋的激励**，并刻画何时存在这种合谋动机，以及跨域提取带来的负外部性；作者明确该形式化仍是进行中工作（work-in-progress），用于为后续形式分析工具与缓解讨论奠基，完整论文见 arXiv:2112.01472。

---

## 失效方式与边界风险

- **把 2023-11 横截面当作稳态份额**：所有份额、退款与集中度数据均为单月（或首两周）观察，UNI/AMM、做市商与搜索者策略随市场周期快速变化；Dune 去重依赖前端路由合约识别，未知前端会高估已知前端份额。
- **把独占订单流论证当作实证定律**：EOF 的 bidding ring、crlist 施压与「Infura 超 70%」均属机制推演或第三方估计，不是协议层可验证统计；其结论依赖钱包/前端行为与 PFOF 合约结构。
- **把 OFA 退款当作无摩擦收益**：OFA 退款依赖搜索者竞争与可信隐私；MEV-Blocker/MEV-Share 仍需信任中心化 RPC/构建者。显式拍卖受限于受信任拍卖商、griefing、last look 与执行强制碎片化；fee escalator 对曲线与区块时间敏感，设低拖延、设高损失用户价值。
- **只盯平均利润忽略尾部集中**：并行构建在高 MEV 日多出的 40 ETH 中，前 20 个区块就贡献 25 ETH；若以均值或普通区块评估，会同时低估尾部机会与实盘延迟代价（实盘首周 19% 远低于回测 50–60%）。
- **把 spam 判定当完备分类**：无转账且 ≥4 次 DEX 询价会漏掉清算等 MEV，也只需转账代币即可规避；数据仅覆盖可取得 trace 的 OP-Stack 链（`trace_block` 可用性受限），对 Solana 等仅为交叉印证。
- **把扩容等同于加区块空间**：Base 在 2024-11 至 2025-02 新增 11 Mgas/s 几乎全被 spam 吸收，有效 gas 吞吐持平；若不改变排序拍卖结构，新增容量会被理性 MEV 竞争吞噬，且显式拍卖本身受网络/计算延迟下界约束。
- **跨链/跨域外推**：跨域 MEV 论文为理论形式化，未给出实测合谋收益；不同域的共识、排序器与费用结构不同，不能把 L2 spam 或以太坊 builder 集中度直接套用到其他链。

---

## 关联卡片

- [五家 NMS 交易所 23/5 隔夜微结构](us-equities-23-5-overnight-market-structure.md)
- [链上排序隐私与延迟极限：FCFS、FHE 与 TEE](onchain-ordering-fcfs-fhe-tee.md)
- [Pro-Rata 撮合、超额挂单博弈与一跳市场队列控制](pro-rata-matching-overquoting-and-queue-games.md)
- [自成交预防（STP/SMP）与洗售合规](self-trade-prevention-stp-smp-and-wash-trade-compliance.md)
- [高频回测中的概率队列位置与双边延迟建模](queue-position-and-latency-modeling.md)
- [延迟套利竞赛与市场设计](latency-arbitrage-races-and-market-design.md)
- [提议者-构建者分离 PBS、私有 RPC 与 DEX-CEX 套利机制](mev-pbs-and-orderflow-protection.md)
- [链上 Backrun 与 1inch 限价单套利](onchain-backrun-and-1inch-limit-order-arbitrage.md)
- [链上订单簿验证者/排序器 MEV 与 L1 逃生舱](onchain-clob-validator-mev-and-l1-escape-hatch-mechanics.md)
- [集中流动性 AMM、LVR 与 JIT 流动性博弈](uniswap-v3-lvr-and-jit.md)
- [美股订单路由、Wholesaler 内部化与 PFOF](us-equity-order-routing-pfof-and-internalization.md)
