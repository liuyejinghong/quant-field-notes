---
id: sys-hft-market-data-hierarchy-sip-direct-feeds-and-source-economics
title: "行情数据过滤链 L0–L3 与 SIP/直连经济学：Non-Display 费率、DBN 字节布局与加密数据的历史缺口"
domain: 06-research-systems
subdomain: market-data
kind: architecture
markets: [equities, options, crypto-spot]
tags: [market-data, sip, direct-feed, non-display-fee, dbn, opra, binance-data, data-hierarchy]
evidence: peer-reviewed
sources:
  - "Ding, Hanna & Hendershott (2014), How Slow Is the NBBO? A Comparison with Direct Exchange Feeds, The Financial Review 49(2), 313-332"
  - "Bartlett & McCrary (2019), How Rigged Are Stock Markets? Evidence from Microsecond Timestamps, Journal of Financial Markets 45, 37-60"
  - "Nasdaq PHLX Equity 7 Pricing Schedule & US Equities Price List 2025 (PSX TotalView Direct Access, Non-Display enterprise license, ITCH port fees; fee waiver filing SR-Phlx-2026-68 replacing withdrawn SR-Phlx-2026-55), https://listingcenter.nasdaq.com/rulebook/phlx/rules/Phlx%20Equity%207"
  - "Binance Spot API Docs, sbe-market-data-streams.md & web-socket-streams.md (Ed25519 key, 24h connection, 1024 streams, 20s PING / 1min PONG timeout, serverShutdown), https://github.com/binance/binance-spot-api-docs/blob/master/sbe-market-data-streams.md"
  - "binance/binance-public-data issue #371 (no diffDepth history) & Tardis.dev Order Books FAQ, https://github.com/binance/binance-public-data/issues/371"
  - "Databento MBO schema docs, DBN encoding spec, 2024-03-25 engineering blog (OPRA top-of-book ~7 TB/day compressed PCAP, ~37.3 Gbps estimated requirement, 53 Gbps with CTA SIP) & 2025-09-05 talk (OPRA bursts >50 Gbps, ~8 TB/day zstd), https://databento.com/blog/real-time-tick-data"
  - "Databento Blog (2023-10-27), 7 ways to use order book data (MBO) outside HFT (seven non-HFT use cases; odd lots ~half of US market liquidity; Lee-Ready 70-80% accuracy), https://databento.com/blog/mbo-outside-hft"
  - "Databento Blog (2024-03-26), Direct proprietary feeds vs SIPs: which is right for you? (odd lots nearly 50% of unreported activity; SIP aggressor side inference inaccurate on as much as 45% of trades; Mahwah/Carteret latency), https://databento.com/blog/proprietary-feeds-vs-sip-data"
  - "Databento Blog (2026-11-20), CTA and UTP SIP PCAPs now available (four feeds CQS/CTS/UQDF/UTDF; Equinix NY4; nanosecond PTP synced to GPS sub-microsecond; CTA/UTP PCAPs from $1,400/month; historical from 2024-04-24), https://databento.com/blog/cta-utp-sip-pcaps"
  - "databento/dbn (Apache-2.0) source audit: rust/dbn/src/record.rs, rust/dbn/src/v4.rs, rust/dbn/src/v4/records.rs, rust/dbn/src/v4/framing.rs, rust/dbn/src/lib.rs"
updated: 2026-12-19
summary: "数据层级的每一级都在用延迟换带宽：SIP 与直连 NBBO 实测差约 1.5 ms、报价上报延迟 1.13 ms，但按 SIP 吃单者的均值优势只有每股 0.0002 美元；真正的门槛是 Non-Display 许可费与端口费，而加密端根本买不到逐事件 L2 增量历史。"
---

# 行情数据过滤链 L0–L3 与 SIP/直连经济学

> **核心判断**：行情选型的本质不是“哪个数据源更全”，而是**先确定策略到底依赖哪一层信息、再为那一层付出对应的延迟与许可成本**。学术实证显示 SIP 与直连的 NBBO 时间差只有毫秒级（约 1.5 ms），且据此套利的收益极薄（每股均值 0.0002 美元量级）；与之相比，Nasdaq 单一交易所的 Non-Display 企业许可就达每月 1.7 万美元量级——真正把小团队挡在直连门外的常常是**合规费用与端口费**，不是带宽。加密市场则反过来：历史文件免费，但逐事件 L2 增量根本不提供，只能自建 7×24 采集。

| 维度 | 结论 |
| :--- | :--- |
| 数据过滤链 | `L0 OHLCV ⊂ L1 BBO ⊂ L2 Top-N 快照 ⊂ L2 增量 MBP ⊂ L3 全量 MBO`，越往右带宽与重建复杂度指数上升 |
| SIP vs 直连 | 实测 NBBO 差约 1.5 ms（2012 样本）；报价上报延迟均值 1.13 ms、成交 22.84 ms |
| 直连收益 | 按 SIP NBBO 吃单者均值 +0.0002 美元/股（2017 工作稿累计约 1110–1160 万美元）；直连套利不是 HFT 利润主来源 |
| 成本门槛 | PSX TotalView Direct Access 内部 Non-Display 企业许可 2025 年 17,670 美元/月，TCP ITCH 端口 400 美元/月 |
| 加密历史 | `data.binance.vision` 无 diffDepth 逐事件历史；第三方样本时间戳为采集节点侧 |
| 适合 | 需要按信息层定价的采集预算、数据采购与自建录盘决策 |
| 不适合 | 分钟级以上的中低频策略——`L0`/`L1` 足够，向上付费纯属浪费 |

---

## 1. 数据过滤链：五级信息集与各自的推断代价

行情数据不是“一个流”，而是一条**信息过滤链**。从左向右每一级都严格包含上一级，因此只能向下聚合降级、无法从低层反推高层——这是选型时最容易被忽略的方向性事实。

| 层级 | 内容 | 典型载体 | 能支撑的推断 | 无法支撑的推断 |
| :--- | :--- | :--- | :--- | :--- |
| `L0` OHLCV / K 线 | 区间聚合开高低收量 | REST K 线、日线文件 | 趋势、波动率、横截面因子 | 排队位置、价差捕捉、微观结构 |
| `L1` BBO / bookTicker / NBBO | 最优买卖一档 | SIP NBBO、OPRA 期权合并顶档、Binance `bookTicker` | 价差成本估计、简单做市报价 | 盘口厚度、撤单流、深度失衡 |
| `L2` Top-N 快照 | 前 N 档价格与量 | 定期快照接口、按百分比分桶的深度文件 | 深度加权价格、冲击成本 | 档位间事件顺序、撮合队列演化 |
| `L2` 增量 MBP | 逐事件的档位新增/修改/删除 | 交易所增量 diff 流 | OFI、订单簿失衡、短周期预测 | 单笔订单身份、队列内先后 |
| `L3` 全量 MBO | 逐订单新增/成交/撤单 | Nasdaq TotalView-ITCH、CME MBO、DBN `MboMsg` | 队列位置概率、单订单生命周期 | 隐藏单、场外流动性 |
| 辅助层 | 自采 Order-Ack RTT 遥测 | 自有下单网关打点 | 真实延迟分布与注入仿真 | 交易所内部撮合延迟 |

这条链的工程含义有两条：

1. **降级是合法的，升维是不可能的**。用 `L1` 训练出的 OFI 特征在 `L2` 增量上重算会得到另一个分布，反向迁移通常失败；因此回测与实盘必须锁定同一层。
2. **每一级的边际成本不同，且合约数量级可压倒层级差异**。加密市场的 `L0`–`L2` 快照多为免费文件，`L2` 增量需自建采集，`L3` 只在少数原始提供者处存在；美股期权则是极端反例——**即使是 `L1` 顶档级的 OPRA**（汇集各参与交易所的顶档报价与成交），因期权合约数量庞大，仍是带宽与存储灾难：Databento 2024-03 披露 OPRA 单日压缩 PCAP 约 7 TB（约 Nasdaq MBO 体积的 80 倍）、官方估算带宽需求 37.3 Gbps（叠加 CTA SIP 合计 53 Gbps），其 2025-09 分享进一步指出 OPRA 实测微突发已超 50 Gbps、单日 zstd 压缩体积约 8 TB。

从信息层级看，`L3` MBO 并非只服务低延迟 HFT。Databento 2023-10 归纳的七类非 HFT 用途可直接作为“是否值得为 MBO 付费”的检查表：

1. **回测被动单成交**：为被动挂单与执行算法提供逐订单时序，更准确地模拟排队与成交动态。
2. **全深度可见性**：几乎所有 order book feed 都暴露每一档，便于估计容量、扫单成本与滑点，对大单或稀疏品种尤其有意义。
3. **增量 delta 替代快照**：增量格式通常比逐档快照更省带宽与处理。
4. **仅提供订单簿源的场所**：部分场所只提供增量 order book feed，接入这些场所必须使用 MBO。
5. **统一软件抽象**：只消费 order book 数据的抽象比同时处理价位级与 MBO 混合源更简单。
6. **流动性洞察**：SIP 顶档缺少 odd lot、各场所非顶档、主动方向与失衡等信息；odd lot 约占美股流动性一半，规则化方向推断不可靠。
7. **特征构造**：book pressure 等特征无法从价位级数据完美构造。

---

## 2. SIP vs 直连：延迟机制与两条实证

### 2.1 机制：为什么 SIP 天然慢，且慢得不均匀

SIP（证券信息处理器）是**监管强制的一层汇聚**：各交易所把报价与成交上报给 SIP 运营方，运营方合成 NBBO 后再分发给所有订阅者。与直连相比，它多出三段串行延迟——交易所到 SIP 的上报链路、SIP 内部合成、SIP 到用户的再分发。因此 SIP 与直连的差距不是常数，而是随**上报延迟的尾部**变化：某交易所上报慢一拍，SIP 合成出的 NBBO 就在那段时间内是错的。

这个机制有个反直觉推论：**SIP 的错位集中在高波动与高成交时段**，因为此时（1）消息速率高，（2）跨所报价更新频繁，价格错位（dislocation）的发生频次显著上升。

### 2.2 实证一：NBBO 平均落后约 1.5 ms

Ding、Hanna 与 Hendershott（2014，*The Financial Review* 49(2) 313–332）在 BATS 侧对比了 SIP 合成 NBBO 与直连合成 NBBO：以 2012-05-09 AAPL 单日跨交易所均值为例，SIP 平均落后约 **1.5 ms**；活跃股票每秒出现数次 1–2 ms 量级的价格错位，且在波动高、成交放量的交易日更严重。

关键限制：该数字来自 2012 年样本与当时的 SIP 架构，**不能外推到 2026 年的 SIP 实现**。SIP 的链路与合成逻辑此后多次改造，本文不需要也不应该给出今日的具体毫秒数。

### 2.3 实证二：1.13 ms / 22.84 ms 与“套利并非主利润来源”

Bartlett 与 McCrary（2019，*Journal of Financial Markets* 45, 37–60；2015-08 至 2016-06 样本）用微秒时间戳做了更大范围的测量，得到两个不同量级的延迟：

| 消息类型 | SIP 上报延迟均值 | 含义 |
| :--- | :--- | :--- |
| 报价（quote） | 约 1.13 ms | 与上一节 1.5 ms 同量级，互相印证 |
| 成交（trade） | 约 22.84 ms | 主要受场外/TRF 上报拖累；论文脚注 13 明确指出，剔除非交易所成交后，交易所成交平均上报延迟**小于 1 ms** |

该文同时给出三个推翻“直连套利是 HFT 印钞机”这一叙事的实证：

- Dow 30 成分股约 **97%** 的成交发生时，SIP NBBO 与直连 NBBO 一致；
- 以 SIP NBBO 为参照吃单的参与者，平均收益为 **+0.0002 美元/股**（2017 年工作稿对应累计毛额约 1,110–1,160 万美元）；
- 结论是直连/SIP 之间的套利**不是 HFT 利润的主要来源**（注意该样本同样覆盖 2015-08 至 2016-06，不能直接外推至十年后的 SIP 架构）。

把两条实证合起来读，才有可操作的结论：延迟差真实存在（毫秒级），但可提取的经济价值被竞争压到极薄。**为“比别人快 1 ms”付费之前，必须先证明自己的策略收益对这段延迟有弹性**——否则付的是许可费，赚的是别的 alpha。

### 2.4 SIP 的三个结构性盲区：odd lot、主动方向与路径延迟

SIP 是监管强制的“顶档 + 成交”汇总层，其信息缺口与延迟来自覆盖范围本身，而非单纯实现缺陷：

| 盲区 | 一手口径 | 对研究的含义 |
| :--- | :--- | :--- |
| odd lot 报价 | ① 2024-03 文称 odd lot quotes 占**未上报至 CTA/UTP SIP 的美股活跃度**近 50%；② 2023-10 文称 odd lots 约占**美国市场流动性**一半 | 忽略 odd lot 会系统性低估小额流动性与成交机会 |
| 主动方向 | SIP 从不告诉你成交是买方还是卖方发起；用报价与参与方时间戳推断时，多达 45% 的成交方向可能不准确；经典 Lee-Ready 准确率仅 70–80% | 把规则推断方向当“真值”训练与回测，会把噪声注入 OFI 与逆向选择度量 |
| 上报路径 | CTA/UTP SIP 因位于 Mahwah 与 Carteret 而引入不必要的延迟（例如在 Carteret 的 Nasdaq 上报 NYSE 上市股票成交到 Mahwah 的 CTA） | 延迟敏感回测不能把 SIP 时间戳当作“交易所发出时刻”的同义源 |

“多达 45% 不准确”与“Lee-Ready 仅 70–80%”是不同口径：前者强调规则推断的失效率上限，后者给出经典算法本身的准确率量级。无论采用哪一口径，**主动方向字段只存在于直连 proprietary feed，SIP 侧只能推断**。

### 2.5 CTA/UTP 的四路 SIP 与 NY4 PCAP 口径

CTA 与 UTP 的 SIP 并非单一流，而是按 tape 与“报价/成交”拆成四路：

| 数据流 | 覆盖内容 |
| :--- | :--- |
| CQS（Consolidated Quotation System） | NYSE 上市（Tape A）及 NYSE Arca、Cboe 等区域上市（Tape B）报价与 NBBO |
| CTS（Consolidated Tape System） | Tape A 与 Tape B 成交 |
| UQDF（UTP Quotation Data Feed） | Nasdaq 上市（Tape C）报价与 NBBO |
| UTDF（UTP Trade Data Feed） | Tape C 成交 |

报价流汇总各交易所报价，成交流同时覆盖交易所成交与场外/TRF 上报成交。Databento 提供 CTA 与 UTP 的 SIP PCAP（原文称现已上线，历史回溯自 **2024-04-24** 起），采集点位于新泽西 Secaucus 的 Equinix NY4，保留源端原始报文，时间戳为 GPS 同步的纳秒级 PTP（亚微秒精度）；CTA 与 UTP PCAP 各自 **1,400 美元/月起**。以上价格与覆盖为**厂商公开口径**，不能当作交易所官方费率或实证结论。

---

## 3. 直连的入场券：Non-Display Fee 与端口费

直连的成本结构常被低估成“一条专线”。以 Nasdaq PHLX（PSX）公开价目（2025 年版本）为例，同一份 TotalView Direct Access 数据被拆成三层收费：

| 收费项 | 口径 | 金额 |
| :--- | :--- | :--- |
| Non-Display 企业许可（内部使用） | 不向终端展示、仅供内部系统消费 | 2025 年 17,670 美元/月；2026 年 18,190 美元/月；2027 年 18,485 美元/月（注：2026 年规则修订 `SR-Phlx-2026-68`（取代已撤回的 `SR-Phlx-2026-55`）对符合条件的公司提供 PSX TotalView 费率减免窗口，须查最新生效条款） |
| TCP ITCH 端口 | 每端口 | 400 美元/月 |
| Multicast TotalView-ITCH 软件端口 | 每端口 | 1,000 美元/月 |

三条可迁移的观察：

1. **Non-Display 许可与端口费是两条独立曲线**。算法交易属于典型的 Non-Display 用途，即使只用一个组播端口，许可费仍是端口费的十几倍——所以“多接一个交易所”的边际成本主要是**许可**，不是带宽。
2. **组播端口是 TCP 端口的 2.5 倍**（1,000 对 400 美元/月），但组播省掉的是 TCP 重传与队头阻塞的尾部延迟；这是“用钱买尾部”的典型定价，与[线协议与会话恢复的成本阶梯](wire-protocols-fix-sbe-itch-and-latency-tuning-roi.md)里“先量化瓶颈在哪一侧”的顺序一致。
3. **口径仅限 PSX 示例**。Nasdaq 主 TotalView、NYSE 与 CME 各有独立价目与定义，本文不给这些交易所的具体数字；任何预算表都必须按目标交易所的当期 schedule 逐项核对，且价格年度递增需要写进多年 TCO。

---

## 4. 二进制封装：DBN 的 v3/v4 布局差异

买到的数据最终要以某种二进制格式落盘。Databento 的 DBN 是一个可审计的参考实现（Apache-2.0），它的价值不在于“用哪个库”，而在于展示了两个关键设计：**固定长度记录**与**每日 UTC 合成快照**。

固定长度记录意味着解析器可以用 `O(1)` 定位记录边界，无需扫描分隔符；代价是每次布局升级都会改变字节宽度。源码审计给出的两代布局差异：

| 字段（v2/v3 `RecordHeader`） | 宽度 | 字段（v4 `RecordHeader`） | 宽度 |
| :--- | :--- | :--- | :--- |
| `length` | `u8` | `length` | `u16` |
| `rtype` | `u8` | `rtype` | `u16` |
| `publisher_id` | `u16` | `publisher_id` | `u16` |
| `instrument_id` | `u32` | 保留位 | `2 B` |
| `ts_event` | `u64` | `instrument_id` | `u64` |
| — | — | `ts_event` | `u64` |
| **合计** | **16 B** | **合计** | **24 B**（8 字节对齐） |

记录体随之膨胀，因此“同一个 `MboMsg` 是多少字节”这个问题**没有唯一答案**：

| 记录类型 | v2/v3 | v4 |
| :--- | :--- | :--- |
| `MboMsg` | 56 B | 64 B（恰好一个 cache line） |
| `TradeMsg` | 48 B | 56 B |
| `Mbp1Msg` | 80 B | 88 B |
| `Mbp10Msg` | 368 B | 376 B |
| `BboMsg` | 80 B | 88 B |

工程纪律由此得出：

- **按协议版本的长度语义跳读，永远不要按硬编码宽度遍历**。`length` 的单位在两代间并不相同：v2/v3 的 `u8` 字段以 **32-bit word（4 字节）** 为单位（最大可表示 $255 \times 4 = 1{,}020$ B，故 368 B 的 `Mbp10Msg` 仅占 92 个 word，且解码时按 `rtype` 或 `length * 4` 确定总长）；v4 的 `u16` 字段改为头部之后的**纯字节数**，解析器可直接按 `length` 跳读记录体。
- **版本不匹配是静默错误**。该库把编码器默认版本与最大可读版本分开声明（默认仍写 v3，可读到 v4），因此“能读”不等于“写出的文件别人能读”；落盘前必须显式固定版本并与下游消费方对齐。
- **v4 引入了可跳过的帧记录**：`rtype` 落在 `0x00F0`–`0x00FF` 区间的记录带 32 B 固定段与可变长尾部（承载流布局与代码区间映射），解析器应按 `length`/`trailer_length` 跳过未知伪记录而不是报错退出——这是前向兼容的正确姿势。
- **价格是定点整数**：`FIXED_PRICE_SCALE = 1e9`，即价格以 10^-9 为单位存 `int64`。不要先转 `float` 再算——这与[定点数与确定性舍入](fixed-point-arithmetic-and-deterministic-rounding.md)的纪律同源。

---

## 5. 加密侧的现实：能免费拿到什么，拿不到什么

加密市场看起来是“数据最开放”的市场，但开放的是**聚合层**，不是**事件层**。

### 5.1 `data.binance.vision`：没有逐事件 L2 增量

官方历史数据仓库覆盖的粒度是：K 线、逐笔成交、聚合成交、`bookTicker`（最优一档）、以及按百分比分桶的盘口深度。**没有逐事件的 L2 增量（diffDepth）历史**。

这一条足以改变整个架构：

- 想回测“订单簿增量驱动的做市/OFI 策略”，无法靠下载历史文件解决；
- 唯一可行路径是**从现在开始自建 7×24 采集**，数据资产从第一天起累积，且无法回溯补课；
- 因此“要不要现在开始录”不是成本决策，而是**机会成本决策**——每晚一天，就永久少一天可回测样本。

替代方案是买第三方样本，但必须看清它的口径边界。

### 5.2 第三方样本：全深度 L2 增量可买，`L3` 只在少数市场存在

Tardis.dev 对主流中心化交易所录制**全深度 L2 增量**；`L3` 级逐订单数据只在那些**原始提供者本身就提供 L3** 的市场存在（如 Bitfinex、Coinbase Exchange、Bitstamp）。

两个必须写进研究记录的 caveat：

1. **`L3` 不是“更细的 L2”**。在只提供 L2 的市场，任何声称 `L3` 的样本都只能是重建结果，而重建无法恢复订单身份——这对排队位置模型是致命的。
2. **时间戳属于采集节点侧，不是你的托管侧**。样本里的时间戳反映的是提供方采集节点的接收时刻，若你的实盘部署在另一个区域，真实延迟分布必须自行测量后重新标定。把样本时间戳直接当“交易所发出时刻”注入回测，会系统性低估延迟。

### 5.3 官方二进制流：SBE 的免费午餐与它的四条硬约束

Binance Spot 提供 SBE 二进制行情流（`stream-sbe.binance.com:9443`），需要 Ed25519 密钥并通过 `X-MBX-APIKEY` 头认证。它的四条运行期约束直接决定了连接管理的设计：

| 约束 | 数值 | 对采集器的含义 |
| :--- | :--- | :--- |
| 单连接最长存活 | 24 小时 | 必须实现主动轮换，不能等被断开 |
| 单连接最多订阅 | 1,024 条 stream | 全市场订阅需分片，分片即意味着多进程/多连接 |
| 心跳 | 服务端每 20 s 发 PING，1 分钟内无 PONG 即断开 | 心跳必须由独立任务处理，不能与解析共用一个阻塞线程 |
| 控制面 | 二进制 SBE 帧含微秒时间戳；JSON 文本控制帧携带 `serverShutdown` | 同一条连接上二进制与文本混流，解析器必须双模 |

`serverShutdown` 是这里最容易被漏掉的一条：它是**计划内停机的事前通知**，收到后应当主动清空待重连队列并按通知时间对齐，而不是立刻重连撞在维护窗口上。轮换与重连状态机的完整实现见[采集器与开源录制框架](hft-market-data-capture-recorder-and-open-source-collectors.md)。

---

## 6. 为什么小团队“买样本 + 自建录盘”同时做

把上面的成本结构拼起来，小团队的最优组合通常是**双轨**，而不是二选一：

| 需求 | 买历史样本 | 自建 7×24 采集 |
| :--- | :--- | :--- |
| 冷启动回测 | 立刻可用，覆盖数月到数年 | 需要累积，第一天几乎为零 |
| `L2` 增量 | 可买（全深度） | 唯一能拿到“你自己视角”的版本 |
| 时间戳口径 | 采集节点侧，与你的托管位置不一致 | 与实盘同机房、同网卡、可自证 |
| 成本结构 | 一次性/订阅费，无运维 | 存储与运维持续支出，但边际成本随分层下降 |
| 适用阶段 | 策略验证、特征工程原型 | 上线前标定、事故复现、监管级审计 |

判断依据很简单：**样本负责“够不够想清楚”，自建负责“能不能证明”**。策略研究阶段买样本可以省下数月工程量；一旦进入实盘标定与事故复盘，唯一可信的数据是自己的网卡收到的那些字节——这也是[分层存储 TCO 与利用流水线](tiered-market-data-storage-tco-and-utilization-pipeline.md)里“原始帧永不丢弃”的根因。

---

## 7. 失效边界与常见陷阱

1. **把 1.5 ms 当成今日的 SIP 延迟**。Ding/Hanna/Hendershott 的样本是 2012 年，SIP 架构此后多次变更。正确用法是“数量级与机制”，不是“参数”。
2. **把 `L1` 上验证的微结构特征迁移到 `L2` 增量上**。信息集不同源，特征分布不同源，迁移失败是默认结果而非意外。
3. **把第三方样本的时间戳当交易所发送时刻**。采集节点侧延迟与本机托管延迟是两条不同分布，混用会系统性低估策略对延迟的敏感性。
4. **忽略 Non-Display 的口径定义**。“内部使用”与“对外展示/再分发”是不同许可；把研究用的许可直接套到生产分发上，是典型的合规事故。
5. **只预算端口费，漏掉许可费的年度递增**。上表已显示三年期价格单调上行，多年 TCO 必须按年度爬坡建模。
6. **把 `L3` 当作“更细的 `L2`”**。在原始不提供 `L3` 的市场，`L3` 只能是重建物，订单身份不可恢复。
7. **忽略带宽量级导致的“数据不可能全留”**。OPRA 全量期权约 7 TB/日压缩 PCAP 意味着本地全留的存储与回放成本必须提前建模，否则会在某一周突然发现盘满。
8. **把 odd lot 当噪声过滤**：odd lot 约占未上报 SIP 活动近 50%，直接丢弃会让流动性估计与成交机会出现系统性缺口。
9. **把规则推断的成交主动方向当真值**：SIP 侧方向只能推断，经典 Lee-Ready 准确率仅 70–80%，用其构建的 OFI/毒流标签会带入显著标签噪声。
10. **把 CTA/UTP 的四路流混为单流**：CQS/CTS/UQDF/UTDF 按 tape 与报价/成交拆分，混用会造成标的覆盖与 NBBO 合成口径错误。

---

## 关联卡片

- [采集器与开源录制框架：Raw-First 落盘、A/B 仲裁、重叠重连与背压隔离](hft-market-data-capture-recorder-and-open-source-collectors.md)
- [采集侧容量、内核丢包四层模型、NVMe 耐久与时钟同步](hft-capture-capacity-network-hardware-and-clock-sync.md)
- [分层行情存储 TCO 与下游利用流水线](tiered-market-data-storage-tco-and-utilization-pipeline.md)
- [FIX / SBE / ITCH 线协议与会话恢复：141=Y 陷阱、二进制编码对比与四级延迟调优 ROI](wire-protocols-fix-sbe-itch-and-latency-tuning-roi.md)
- [行情摄入与 LOB 同步：序列契约、缺口重同步与交易日历](market-data-ingestion-lob-sync-and-trading-calendars.md)
- [量化数据源、券商 API 与免费替代清单](data-sources-and-brokers.md)
- [定点数与确定性舍入](fixed-point-arithmetic-and-deterministic-rounding.md)
