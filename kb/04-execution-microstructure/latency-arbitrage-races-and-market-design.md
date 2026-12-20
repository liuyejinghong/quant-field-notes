---
id: exec-latency-arbitrage-races-and-market-design
title: "延迟套利竞赛与市场设计：CLOB 结构性租金、租金测度与批次拍卖 / Speed Bump / D-Limit 响应谱"
domain: 04-execution-microstructure
subdomain: market-design
kind: concept
markets: [equities, futures, crypto-spot, crypto-perp]
tags: [latency-arbitrage, market-design, frequent-batch-auction, speed-bump, d-limit, iex, colocation, sniping]
evidence: peer-reviewed
sources:
  - "Budish, E., Cramton, P., & Shim, J. (2015). The High-Frequency Trading Arms Race: Frequent Batch Auctions as a Market Design Response. Quarterly Journal of Economics, 130(4), 1547–1621."
  - "Aquilina, M., Budish, E., & O'Neill, P. (2022). Quantifying the High-Frequency Trading 'Arms Race': A Simple New Methodology and Estimates. Quarterly Journal of Economics, 137(1), 493–564."
  - "SEC Order Approving IEX D-Limit Order Type (2020) & Citadel Securities LLC v. SEC, U.S. Court of Appeals for the D.C. Circuit (July 2022)"
  - "Databento Blog (2025-12-19), Where is the CME matching engine located?, https://databento.com/blog/cme-colocation"
  - "Jane Street Tech Blog, Visualizing information propagation in markets, https://blog.janestreet.com/visualizing-information-propagation-in-markets-index/"
updated: 2026-12-20
summary: "连续限价订单簿把「谁的价格更好」的竞争降级为「谁先到达」的竞争，必然产生机械延迟套利租金（单一 ES/SPY 配对约每年 7,500 万美元量级、全球约 50 亿美元/年）；批次拍卖、非对称速度缓冲与 D-Limit 是制度层压回这笔租金的三条不同路径。"
---

# 延迟套利竞赛与市场设计：CLOB 结构性租金、租金测度与批次拍卖 / Speed Bump / D-Limit 响应谱

> **核心判断**：延迟套利不是某个交易员的技巧，而是**连续限价订单簿（Continuous Limit Order Book, CLOB）这一市场结构的机械副产品**——报价一旦挂出就是承诺，无法在信息到达后撤销，于是「谁先到达」的物理延迟差异被直接定价成租金。Budish, Cramton & Shim (2015) 把租金测到单一配对每年约 \$75M，Aquilina, Budish & O'Neill (2022) 在交易所报文级测到相当于成交量 `0.42–0.5 bps` 的隐性税；真正的解法不是让所有人更快，而是**把速度竞赛改造成价格竞赛**。

---

## 1. 租金从哪来：CLOB 的时间优先结构

设同一底层资产在两个场所的报价为 $P^{\text{lead}}_t$ 与 $P^{\text{lag}}_{t^-}$（后者是尚未刷新的陈旧报价）。当公共信息在 $t$ 时刻到达，抢跑者在 $\tau > t$ 的极小延迟内以陈旧价格成交、随后以新价格平仓，单事件净利近似为：

$$\pi_{\text{snipe}} \approx \left|P^{\text{lead}}_{t} - P^{\text{lag}}_{t^-}\right| \cdot q - c_{\text{fee}}(q) - c_{\text{impact}}(q)$$

关键在于三个结构条件同时成立：

1. **报价不可撤销**：挂单方在提交时无法以「未来 50 微秒内会到的信息」为条件撤单，撤单请求本身也要走完同一段物理延迟；
2. **时间优先即执行优先**：同一价位上先到者优先成交，因此抢跑者的收益只取决于相对排名，而非价格判断能力；
3. **跨场所无共享时钟**：两个场所的撮合引擎互不知道对方的最优价，套利窗口在物理传播时间内天然存在。

因此延迟套利对**流动性提供方**而言是税——它表现为成交后价格立即向不利方向移动，也就是 [markout 审计](markout-and-adverse-selection-audit.md) 里那条陡峭的逆向选择曲线；对**抢跑方**而言则是几乎无风险的租金。

---

## 2. Budish, Cramton & Shim (2015)：毫秒级相关断裂与军备竞赛

这篇 *QJE* 130(4) 论文的贡献是把「抢跑」从道德叙事变成可测的结构缺陷：

- **ES vs SPY 的毫秒级相关断裂**：芝加哥（CME ES 期货）与新泽西（美股 SPY 撮合场所）跟踪同一底层指数，长期收益高度相关，但在毫秒尺度上相关性出现断层——信息先在领先场所触发更新，在芝加哥与新泽西之间的物理信号传播耗时内，滞后场所的报价仍停留在旧价格。两者的无套利关系在物理学意义上需要时间才能恢复，这段时间就是租金窗口。
- **单配对机械租金约 \$75M/年**：论文按 ES 与 SPY 这一对标的的报价更新间隙、成交量与价差估算，即便只利用这一组机械关系，每年可提取的租金量级也在数千万美元，且不需要任何方向性判断。
- **社会性浪费（socially wasteful）**：军备竞赛的支出——托管机房（colocation）、专用光纤、微波链路、FPGA 与内核旁路——在私人层面是理性投资，在社会层面只决定「谁拿到这笔租金」而不创造额外价值。这是论文最锋利的一刀：**延迟军备竞赛的均衡支出趋近于租金总量**。
- **Frequent Batch Auctions（FBA）的设计回应**：把连续撮合切成固定长度的离散批次（论文以 `100ms` 为示例），每个批次内所有订单按**单一统一清算价**成交：

$$p^{*} = \arg\max_{p} \min\bigl\{D(p),\, S(p)\bigr\}$$

批次内部按价格优先（同价则随机）排序，因此抢跑者的优势不再是「早到 80 微秒」，而必须是「在批次内报出更激进的价格」。竞争维度从速度切换到价格，军备竞赛的私人收益随之消失。

---

## 3. Aquilina, Budish & O'Neill (2022)：报文级税负测度

第二篇 *QJE* 137(1) 论文把测度从「一对标的的推算」推进到「全市场报文级核算」：

| 维度 | 测度结果 | 方法要点 |
| :--- | :--- | :--- |
| 隐性税负 | 相当于成交量的 `0.42–0.5 bps` | 用伦敦证券交易所（LSE）逐条报文（含未成交的失败撤单与 IOC，即“观测竞赛输家”）识别延迟竞赛，按成交额加权 |
| 全球股票市场租金规模 | 约 \$5B/年 | 由英国样本税率外推到全球股票成交额，外推依赖成交额与市场结构相似性假设 |
| 消除竞赛的收益 | 整体流动性成本下降约 `17%` | 把延迟套利税从有效价差中剔除后的反事实计算 |

这项测度的价值在于**把负外部性货币化**：延迟套利不是「零和博弈里有人赢」，而是**所有被动方共同支付的一笔税**，且这笔税约占整体流动性成本的六分之一量级。任何关于「HFT 是否改善流动性」的争论，都必须先回答这笔税由谁承担。

---

## 4. 市场设计响应谱：四条路径的取舍

| 机制 | 速度竞争的形态 | 主要收益 | 主要代价与约束 |
| :--- | :--- | :--- | :--- |
| **连续 CLOB**（现状） | 相对延迟排名决定谁先成交 | 即时性强、撮合确定性高、跨场所碎片化低 | 机械租金与军备竞赛支出内生于结构；慢速流动性方持续缴税 |
| **Frequent Batch Auctions** | 批次内按价格优先、同价随机 | 速度优势失去回报，租金大幅压缩 | 牺牲 $\Delta t$ 量级的即时性；批次间隔越长，跨连续场所的碎片化越严重 |
| **速度缓冲 + 预测重定价（IEX Speed Bump + D-Limit）** | 外部入单统一过 `350µs` 缓冲；交易所内部挂单重定价直连外盘不经缓冲 | 不改连续撮合主框架即可在 `350µs` 窗口内保护钉价与 D-Limit 挂单免遭跨场所抢跑 | 保护强度**被本场所自身流量份额硬性封顶**；对普通未受保护限价单及场外抢跑无约束 |
| **链上批次 / 区块级排序** | 区块内排序权（builder / sequencer）决定先后 | 天然离散化，无「纳秒竞赛」 | 抢跑没有消失，只是从「延迟竞赛」变成「排序权竞赛」（MEV 与 PBS 议题） |

### 4.1 FBA 的批次间隔是两个矛盾的折中

批次间隔 $\Delta t$ 同时决定两件事：越短则即时性越好，但跨批次边界的“压线概率”（$\propto \delta_{\text{latency}}/\Delta t$，即更快者在 $k\Delta t$ 截止前挤进当前批次、慢者落入 $k+1$ 批次的概率）随之升高、速度优势重新浮现；越长则抢跑空间越小，但报价在批次间隔内完全不可执行——限价单在跨场所套利者眼里变成「每 $\Delta t$ 刷新一次的固定价格」。因此 FBA 不是「更快的撮合」，而是**把流动性从连续供给换成周期性供给**，这对大额母单拆单（见 [VWAP/TWAP/Almgren-Chriss 卡](algorithms-twap-vwap-almgren-chriss.md)）与被动做市的库存管理都意味着不同的最优策略。

### 4.2 IEX：`350µs` 盘绕光纤 + Crumbling Quote Signal + D-Limit

IEX 走的是与 FBA 完全不同的路线——**不改连续撮合主规则，而是在外部入单路径上叠加固定延迟，并让交易所内部重定价引擎绕过该延迟**：

- **Speed Bump 的真实非对称点**：所有外部成员发往 IEX 的入单与撤单都要经过一段约 `350µs` 的盘绕光纤（coiled fiber）。**注意：如果仅仅把所有消息对称延迟 `350µs`，抢跑者与普通做市商的相对先后完全不变，根本拦不住抢跑**；IEX 之所以生效，是因为其**内部撮合/重定价引擎直连外部交易所行情而不经过这 `350µs` 延迟**，从而在抢跑主动单仍在光纤中穿行的 `350µs` 窗口内，抢先完成挂钩单（Pegged）与 D-Limit 订单的改价。（相比之下，TSX Alpha / EDGA 等另一类非对称减速带则直接延迟吃单而豁免撤单。）
- **Crumbling Quote Signal（CQS）**：模型化预测某个报价是否处于「即将失效」状态（即大概率在极短时间内被信息性成交打穿），当信号触发时，D-Limit 订单自动按新的保护价重新定价，而不是按已陈旧的限价被动成交。
- **D-Limit 与法律确定性**：D-Limit 订单类型于 2020 年获 SEC 批准，并在 *Citadel Securities LLC v. SEC*（D.C. Cir., 2022 年 7 月）判决中得到维持，为「按预测信号重定价」这一做法提供了监管层面的确定性——这是绝大多数市场设计提案都缺的一环。
- **边界必须写明**：speed bump 只保护**经过本场所撮合的那部分订单**。若某标的的绝大部分主动流仍在其他场所，则本场所的做市报价依旧会被跨场所抢跑打穿，因此「上了 speed bump 就安全」是错的。具体保护强弱取决于该场所自身的流量份额，这一份额随标的与时段剧烈变化，不宜按单一百分比对外推算。

### 4.3 链上「批次」不等于 FBA

链上区块天然是离散批次（区块时间内所有交易一起结算），形式上接近 FBA，但两者在**谁决定批次内顺序**上完全不同：FBA 用价格优先 + 随机化，链上用 builder/sequencer 的排序权。结果是抢跑从「谁的光纤更短」变成「谁出的优先费更高」或「谁与排序方关系更近」，租金并未消失，只是换了计价单位。参见 [MEV、PBS 与订单流保护](mev-pbs-and-orderflow-protection.md)。

### 4.4 CME Aurora 托管拓扑：物理延迟层级与营销口径

CME Group 期货与期权的**主撮合引擎不在芝加哥市中心，而在 CyrusOne Aurora I**（伊利诺伊州 Aurora，芝加哥市中心以西约 30 英里、近 I-88 走廊）。该设施原为 CME 的 Aurora DC3：2009 年开建、2010 年 CME 迁入、2016 年出售给 CyrusOne 并更名 Aurora I，CME 继续回租并运营撮合基础设施。部分厂商仍使用 DC3 或 AUR1 站点代码，CyrusOne 则用 CHI1、CHI2、CHI3 指代 Aurora 园区数据中心。

> 口径标注：以下托管拓扑、机柜月租五位数美元级、350 E Cermak 相对 Aurora I 单程光纤至少高 287 µs 及芝加哥机房营销口径提示，均取自 Databento（Aurora I 租户）2025-12-19 公开文章口径，未独立第三方复核。

| 地点 | 与主引擎的物理/延迟关系 | 适用性 |
| :--- | :--- | :--- |
| CyrusOne Aurora I（CHI1） | 主撮合引擎所在；最低延迟与最高时间戳确定性 | 延迟关键型托管首选；机柜月租常在**五位数美元**级，且通常要求多机柜直签，小规模用户多经转售商或 MSP |
| CyrusOne Aurora II/III（CHI2/CHI3） | 同园区相邻设施；延迟与确定性仅次于 Aurora I，成本较低 | 邻近主楼但不在主楼 |
| Equinix CH1/4/5 | 单程光纤延迟**至少 287 µs**，时间戳确定性低于 AUR1 | 芝加哥主要互联枢纽，运营商与公有云接入便捷，但非最低延迟 |
| 其他区域站点（CoreSite CH1、Databank ORD1/ORD2、Digital Realty ORD11、Equinix CH7 Westmont 等） | 成本更低，但抖动与延迟更高 | 不适合延迟关键型策略 |

历史与设施事实：McKay Brothers 于 **2012** 年推出微波网络；为追求 Aurora 与东京（经西雅图海底电缆登陆站）之间的无线路径，名为 **Go West** 的网络于 **2017** 年投入运营；2018 年 CyrusOne 在 Aurora 园区建成 **350 英尺**塔，以标准化屋顶与天线安装治理。**2025 年感恩节期间**，Aurora 数据中心制冷设备全面故障导致**全市场停摆**。2024 年 CME 与 Google Cloud 宣布长期计划建设 Aurora 私有区域与托管设施，但截至 2026 年 Globex 撮合引擎仍留在 Aurora。部分厂商以「Chicago-based access」营销而不写明具体机房；由于 Aurora 之外设施显著更便宜，这种模糊口径可能掩盖实质性的延迟取舍。

### 4.5 物理传播光锥：跨时区股指期货信息扩散观测

- **方法**：用多个全球股指期货交易所数据，把「5 毫秒内价格变化超过 0.01%」定义为一次移动；把一个交易所的移动与随后另一交易所的移动按时间先后相关；在一次美联储公告时段观察（该时段信息应从标普 500 向外扩散，以芝加哥为中心）。
- **覆盖市场**：S&P 500（芝加哥）、FTSE 100（伦敦）、Nikkei 225（东京）、Hang Seng China Enterprises（香港）、ASX SPI 200（悉尼）、Euro Stoxx 50（法兰克福）；播放速度放慢至实时 1/30。
- **可视化**：从芝加哥画两条向外扩散的环——光速环与 0.5 倍光速环；多数相关移动落在两环之间，说明信息不快于光速、但常紧随其后——光纤以可观比例的 $c$ 传输信号（作者用 18 世纪 Dojima 米市信使/望远镜故事作历史类比，不作为实证）。
- **边界**：相关顺序非因果证明；5ms/0.01% 阈值与单一公告窗口是示例口径；跨交易所时钟与不同步报价会制造伪顺序，只能说明物理传播下界与量级，不能直接生成交易信号。

---

## 5. 失效方式与反面证据

- **speed bump 的保护被场所份额封顶**：IEX 的机制只对经过 IEX 撮合的订单生效。当某标的的主流量集中在其他连续场所时，跨场所延迟套利照旧，本场所的 speed bump 只是让本地做市商面对更窄的可保护范围。把「某场所部署了防御」直接读成「该标的延迟套利消失」是典型的一阶误判。
- **FBA 的即时性—碎片化两难**：批次间隔越长抢跑越少，但跨连续场所的套利窗口反而更宽（本场所报价在整段间隔内完全不可成交）。若只有部分场所改批次而其余保持连续，流动性提供方会优先挂到能即时成交的场所，FBA 场所可能先失去流量、再失去报价。
- **批次化不消除信息优势，只改变租金分配**：批次内仍按价格优先，拥有更好私有信息的参与者在批次里出价更激进即可获胜。FBA 压缩的是「纯机械延迟」租金，不是「信息」租金——把两者混为一谈会高估市场设计的效果。
- **监管与在位流动性锁链**：任何改变撮合规则的提案都会触动在位交易所、批发商与做市商的收入结构，落地速度远慢于学术论证速度；D-Limit 的 `2020 → 2022` 诉讼周期就是例证。研究者若按「提案已被论证为优」来推演市场结构变化，会系统性高估改革速度。
- **租金测度的外推风险**：\$5B/年与 `17%` 这两个数字来自英国股票样本加全球外推，其成立依赖「其他市场结构与英国相似」的假设。直接用同一税率去估加密或新兴市场租金会失真——这些市场的费率结构、场所数量与做市商集中度完全不同。
- **把 CEX 毫秒套利与链上 MEV 混为一谈**：前者是同一撮合引擎下的相对延迟竞赛，后者是区块排序权市场；两者共享「抢跑」这个词，却不共享成本结构与防御手段。跨市场迁移结论前先分清自己站在哪条链路上。

---

## 关联卡片

- [HFT 公司经济学与速度层级：收入三分法、单户 P&L 解剖与赢家通吃的延迟排名](hft-firm-economics-and-speed-hierarchy.md)
- [跨市场领先-滞后（Lead-Lag）套利与防御：价格发现层级、延迟悬崖与毒流博弈](../02-strategies/market-microstructure/cross-venue-lead-lag-arbitrage.md)
- [高频回测中的概率队列位置与双边延迟建模](queue-position-and-latency-modeling.md)
- [美股订单路由、Wholesaler 内部化与 PFOF：价格改善、Make-Take 利益冲突与 Rule 605 审计](us-equity-order-routing-pfof-and-internalization.md)
- [Markout 曲线与逆向选择实证审计](markout-and-adverse-selection-audit.md)
- [Perp DEX 做市微结构：费率/延迟二元权衡、防毒流排序与拥塞配额博弈](perp-dex-market-making-microstructure-and-fee-latency-tradeoff.md)
- [非对称减速带（Asymmetric Speed Bump）微观结构均衡、幽灵流动性与跨所负外部性](asymmetric-speed-bumps-and-fragmented-liquidity-externalities.md)
- [新一代链上 CLOB 架构横评：BFT 链上撮合、ABCI++ Memclob、ZK 可验证执行与链上 FBA](onchain-clob-architectures-consensus-zk-verifiable-and-fba.md)
- [交易者三分法、零和对手方经济学与做市商价差分解（Harris 框架）](trader-taxonomy-zero-sum-and-dealer-spread-economics.md)
- [MEV、PBS 与订单流保护：区块排序权市场与链上抢跑](mev-pbs-and-orderflow-protection.md)
- [做市核心模型：Avellaneda-Stoikov 与 GLFT 库存偏斜报价](avellaneda-stoikov-and-glft-mm.md)
- [主动管理基本定律与有效下注宽度：IC、TC、相关性折损与高频大数定律边界](../05-risk-portfolio/fundamental-law-of-active-management-and-breadth.md)
- [美股 23/5 隔夜交易微结构](us-equities-23-5-overnight-market-structure.md)
- [链上 MEV 供应链、订单流拍卖与扩容边界](mev-supply-chain-ofa-and-scaling-limits.md)
- [链上排序隐私与延迟极限：FCFS、FHE 与 TEE](onchain-ordering-fcfs-fhe-tee.md)
