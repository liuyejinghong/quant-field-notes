---
id: exec-trader-taxonomy-zero-sum-and-dealer-spread-economics
title: "交易者三分法、零和对手方经济学与做市商价差分解（Harris 框架）"
domain: 04-execution-microstructure
subdomain: market-making
kind: concept
markets: [equities, futures, crypto-spot, crypto-perp, multi-asset]
tags: [harris, zero-sum, counterparty, trader-taxonomy, order-anticipator, dealer-spread, adverse-selection, inventory-drift]
evidence: peer-reviewed
sources:
  - "Harris, L. (2003). Trading and Exchanges: Market Microstructure for Practitioners (Ch. 8–14). Oxford University Press."
  - "Glosten, L. R., & Harris, L. E. (1988). Estimating the Components of the Bid/Ask Spread. Journal of Financial Economics, 21(1), 123–142."
  - "Huang, R. D., & Stoll, H. R. (1997). The Components of the Bid-Ask Spread: A General Approach. Review of Financial Studies, 10(4), 995–1034."
  - "Barber, B. M., & Odean, T. (2000). Trading Is Hazardous to Your Wealth: The Common Stock Investment Performance of Individual Investors. Journal of Finance, 55(2), 773–806."
  - "Barber, B. M., Lee, Y.-T., Liu, Y.-J., & Odean, T. (2009). Just How Much Do Individual Investors Lose by Trading? Review of Financial Studies, 22(2), 609–632."
  - "@0xLogicLog (2026-10-26), 量化研究课 1｜先说出钱从谁那里来，再谈策略（Harris Ch. 8–14 实战拆解与山寨币库存漂移分析）"
updated: 2026-12-11
summary: "基于 Larry Harris（2003）第 8–14 章框架，将市场参与者按动机拆为功利型、逐利型与徒劳型，建立策略立项前的零和对手方审问、寄生型订单预测机制与做市商价差及库存漂移分解。"
---

# 交易者三分法、零和对手方经济学与做市商价差分解（Harris 框架）

> **核心判断**：研究任何主动交易策略之前，第一问不该是「这个信号历史回测夏普多高」，而应是 **「利润在会计上从谁口袋里流出来、他为什么愿意或被迫付这笔钱，以及他何时会离场」**。Larry Harris（2003）的参与者三分法与做市商价差拆解证明：净资金长期从**功利型**与**徒劳型**流向**逐利型**与中介；对做市商而言，横截面多币种分散只能平滑随机噪声，**绝不能抵消资产共同的负向漂移与单向累积的逆向选择**。

---

## 1. 零和会计恒等式与立项四问（Counterparty Test）

Harris（2003，第 8 章 *Why People Trade*）指出，从会计恒等式出发，**交易本身是零和博弈**——赢家的毛收益恰好等于输家的毛亏损；扣除交易所手续费、清算费、印花税与经纪佣金后，主动交易整体是**负和博弈**：

$$\sum_{i} \text{PnL}_i^{\text{gross}} = 0, \qquad \sum_{i} \text{PnL}_i^{\text{net}} = -\sum_{i} \text{Friction}_i < 0$$

> **边界区分**：长期持有生产性资产（股票企业盈利增长、债券票息）属于实体经济创造的**正和风险溢价**；上述零和/负和约束严格针对**围绕基准的择时、选股超额与微观结构交易利润**。

因此，策略进入代码编写与参数搜索前必须通过**对手方立项四问**：
1. **谁是对手方**：你赚的钱对应哪一类参与者的亏损或流动性支付？
2. **付款动机是否可持续**：对方是出于制度约束/对冲刚需而长期付费，还是仅凭一时情绪入场？
3. **比较优势为何成立**：你在信息、速度、库存风险承载或规则认知上凭什么排在同类竞争者前面？
4. **付款方撤离的极端情形**：一旦市场转冷、急于成交者离场，策略收益是否立刻跌破摩擦成本？

---

## 2. Harris（2003）交易者三分法与资金流向图谱（Ch. 8–13）

| 一级分类 | 典型参与者与子类 | 交易动机与行为特征 | 长期净资金流向与实证证据 |
| :--- | :--- | :--- | :--- |
| **功利型交易者**<br>（Utilitarian，Ch. 8） | 养老金/ETF 定投配置、被动指数调仓、套期保值生产商、换汇/链上换 Gas 刚需、急于变现或止损出逃者 | 追求**交易之外的效用**（风险转移、资产调拨、即时成交或娱乐体验），交易只是工具，理性接受支付价差与时机成本。 | **结构性净付款方**：为市场提供最核心的外部利润池；一旦其交易理由消失，所有逐利策略收入同步变薄。 |
| **徒劳型交易者**<br>（Futile，Ch. 8） | 过度自信的高频散户、听信消息/KOL 加杠杆追涨者、未做样本外验证的过拟合策略 | 主观认为自己具备盈利优势，但客观上缺乏统计或信息边际，沦为无信息噪声流。 | **非理性净付款方**：Barber & Odean（2000 *JF*）显示 1991–1996 年美股交易最频繁的五分之一散户年化净收益仅 `11.4%`（同期大盘 `17.9%`）；Barber et al.（2009 *RFS*）核算台湾全市场个人投资者交易总亏损达当地 GDP 的 `2.2%`（个人总收入的 `2.8%`），年化拖累 `3.8` 个百分点，而机构同期获 `+1.5` 个百分点增益。 |
| **逐利型：知情交易者**<br>（Informed，Ch. 10） | 基本面价值研究者、快讯新闻交易者、跨市场/ETF 套利者 | 拥有更优估值或更快公共信息处理能力，主动扫除陈旧报价。 | **净收割方（正外部性）**：从落后报价与无知情流获利，同时推动价格向基本面收敛（价格发现）。 |
| **逐利型：订单预测者**<br>（Order Anticipators，Ch. 11） | 抢跑者、贴单抢档者、逼空控盘者、止损/清算狩猎者 | 不研究资产基本面，专门预测他人即将落地的订单流并提前卡位。 | **净收割方（负外部性）**：不提供流动性也不提供基本面定价，像寄生税一样把功利型资金逼出市场。 |
| **逐利型：虚张声势者**<br>（Bluffers，Ch. 12） | 幌骗（Spoofing）、对敲刷量、散布谣言与 KOL 喊单出货者 | 主动制造虚假订单流或伪信息，诱使动量追高者与徒劳型参与者跨价差接盘。 | **操纵型收割方**：多数受监管辖区属违法行为；若遭遇价值交易者识破并反手承接（Calling the Bluff），操纵方自身会高价套牢。 |
| **逐利型：交易商**<br>（Dealers，Ch. 13） | 传统做市商、高频被动做市团队、链上 AMM/CLMM 流动性提供者（LP） | 不预测长期公允价值，持续挂出双边报价，向急于成交方出售**即时性（Immediacy）**。 | **流动性净收割方**：盈利取决于能否用无知情流的价差收入覆盖知情流造成的逆向选择亏损。 |

---

## 3. 寄生型订单预测（Order Anticipators）的四类手法与反噬风险（Ch. 11）

| 手法 | 运行机制 | 传统市场与加密/链上映射 | 自身反噬与失败条件 |
| :--- | :--- | :--- | :--- |
| **抢跑与三明治**<br>（Front-Running / Sandwich） | 借经纪通道、交易所权限或公开内存池窥见大额市价单，先一步买入抬价再卖给原单。 | 传统证券市场属明确违法；公链公开 Mempool 演化为 MEV 夹子攻击，见 [MEV、PBS 与订单流保护](mev-pbs-and-orderflow-protection.md)。 | 倒逼大单转向暗池、私密 RPC 或 RFQ 批处理，导致可捕获订单流萎缩。 |
| **贴单抢档**<br>（Quote-Matching / Penny-Jumping） | 识别盘口大额限价托单后，在前方 1 tick 挂买单；若上涨吃走全部涨幅，若下跌直接砸给背后的托单当止损垫。 | 美股次美分插队与加密 CEX 盘口厚墙前置挂单。 | 大单识别后撤单或改用冰山单/隐匿单，抢档者瞬间失去免费看跌期权保护。 |
| **控盘逼空**<br>（Squeezing / Cornering） | 集中锁定现货可交割流通盘，同时在空头拥挤的期货/永续端推升价格与持仓成本，迫使空头不计成本平仓。 | Harris 剖析的经典原型：1888 年芝加哥期货交易所（CBOT）Benjamin "Old Hutch" Hutchinson 垄断九月小麦现货与期货逼空（价格由约 \$1.00 拉至 \$2.00/蒲式耳）；加密翻版为低流通山寨币永续负费率 + 现货控盘轧空，见 [做市商借币期权与控盘足迹](mm-token-loan-call-option-and-operator-terms.md)。 | 若未能完全锁定隐性现货供给（场外解锁、跨所转币、大户抛压），拉盘方会在高位接走全部筹码，下跌时无流动性出货。 |
| **扫止损与清算狩猎**<br>（Stop / Liquidation Hunting） | 探测密集止损位或公开强平线，主动冲击触发连锁市价强平，借强平抛盘/买盘反向平仓获利。 | 关键整数关口扫损；透明链上永续 DEX（如公开仓位与强平价带的 Hyperliquid）清算密集区博弈。 | 若触发后未能引发连锁踩踏（对手追加保证金或深盘承接），点火方独自承担双边冲击与手续费损耗。 |

---

## 4. 做市商价差分解与库存风险双源拆解（Ch. 13–14）

### 4.1 买卖价差的三成分与盈亏不对称

Glosten & Harris（1988 *JFE* 21(1), 123–142）首次用逐笔成交数据将有效价差拆分为 **临时成分（Transitory，成交后价格回弹）** 与 **永久成分（Adverse Selection，成交后价格因信息冲击永不回弹）**；Huang & Stoll（1997 *RFS* 10(4), 995–1034）进一步构建统一时间序列框架，将价差细拆为三项：

$$\text{Spread} = \underbrace{c_{\text{proc}}}_{\text{订单处理与清算成本}} + \underbrace{c_{\text{inv}}}_{\text{库存持有风险补偿}} + \underbrace{c_{\text{AS}}}_{\text{逆向选择（知情交易）成本}}$$

站在做市商视角，每一笔被动成交的净账本是 **「从无知情急单赚回来的价差收益」减去「输给知情扫单的净逆向选择亏损」**（等价于全部成交的半价差之和减去知情流造成的永久价格位移）：

$$\text{PnL}_{\text{dealer}} = \text{Uninformed Reverting Spread} - \text{Informed Net Adverse-Selection Loss}$$

**直观不对称算例**：设做市商被动承接 100 笔成交，其中 85 笔为无知情功利/徒劳急单（价格随后弹回，每笔净赚 2 单位），15 笔为知情扫单（价格单边穿行不回弹，每笔净亏 9 单位）。表面胜率高达 85%，但最终毛利仅剩 $85 \times 2 - 15 \times 9 = 170 - 135 = 35$ 单位——**少数高毒性单即可吞噬近 80% 价差利润**。因此，只要知情交易占比 $\pi$ 抬升，做市商必须拉宽报价以向无知情方多收保护费（严格贝叶斯推导见 [Glosten-Milgrom 序贯交易模型](market-impact-kyle-amihud-sqrt.md)，实盘逐笔归因见 [Markout 曲线与逆向选择审计](markout-and-adverse-selection-audit.md)）。

### 4.2 库存风险双源：零均值随机噪声 vs 结构性漂移

做市商持有库存 $q$ 期间面临两类性质完全不同的价格变动：

$$\Delta P_{i,t} = \underbrace{\mu_i\,\Delta t}_{\text{系统性漂移（不可分散）}} + \underbrace{\sigma_i\,\Delta W_{i,t}}_{\text{随机涨跌噪声（可分散）}}$$

1. **随机噪声风险（Idiosyncratic Noise）**：与交易对手身份无关，若无新信息时资产期望漂移 $\mu_i = 0$，在 $N$ 个近乎不相关（$\bar{\rho} \approx 0$）品种上等权做市时，组合特质噪声波动率按 $\sigma/\sqrt{N}$ 收缩（若存在共同正相关 $\bar{\rho} > 0$，波动率下限受制于 $\sigma\sqrt{\bar{\rho}}$），单笔期望为零且大样本均值趋近于零。
2. **结构性漂移与累积逆向选择（Structural Drift & Cumulative AS）**：
   - **山寨币与高稀释资产陷阱**：多数山寨币因代币持续解锁、项目方/VC 分发与热度消退，天然带有负漂移 $\mu_i < 0$；当做市商被动接盘持有正多头库存（$q > 0$）时，分散只能压缩 $\sigma_i$，**100 个平均下跌的标的分散组合后平均依然下跌**（$\bar{\mu} = \frac{1}{N}\sum \mu_i < 0$）。
   - **逆向选择单向累积**：知情者只会在价格即将继续向不利于你的方向运行前击穿你的报价，这部分亏损永远不会因大数定律正负抵消，只会随成交笔数单调累积。

因此，可持续做市环境必须同时满足四项前提：急于成交的无知情流充足、知情流占比受控（或可被短窗毒性指标提前过滤）、持仓周期内的标的漂移风险有对冲或库存偏斜保护（见 [Avellaneda-Stoikov 与 GLFT 模型](avellaneda-stoikov-and-glft-mm.md)），以及单边市场转冷时具备主动缩容停机机制。

---

## 5. 失效方式与反面证据

1. **混淆「长期投资正和」与「主动交易零和」**：企业盈利增长与风险承担报酬构成长期正和收益，不能用交易零和律否定低成本分散化指数配置；Harris 的零和框架约束的是**相对基准的超额择时、短线博弈与微结构价差收益**。
2. **把「对手方故事」当作实证通行证**：能流畅说出「我在收割散户恐慌盘 / 机构被动调仓」绝不等于策略有效——绝大多数显而易见的功利型流量早已被更低延迟、更低费率的专业机构充分竞争至边际收益归零，必须叠加 [6 层反过拟合审计](../03-backtesting-validation/overfitting-six-layer-audit.md) 验真。
3. **忽视付款方周期性离场导致体制失效**：在加密牛市高 FOMO 窗口，功利型与徒劳型交易量充沛，诸多高频反转与被动做市策略回测夏普虚高；一旦进入熊市缩量期，无知情流枯竭而场内仅存专业套利者互搏，策略即使零 Bug 也会持续失血。
4. **误用多标的分散对冲共同负漂移**：在持续解锁的山寨币或退市风险小盘股上铺开上百个做市网格，表面看似「风险高度分散」，实则把共同负漂移 $\bar{\mu} < 0$ 与极端行情下的流动性共振全部暴露在多头库存上。

---

## 关联卡片

- [Markout 曲线与逆向选择实证审计：做市商与限价执行的生死诊断](markout-and-adverse-selection-audit.md)
- [做市核心模型：Avellaneda-Stoikov 与 GLFT 库存偏斜报价](avellaneda-stoikov-and-glft-mm.md)
- [市场冲击：Kyle Lambda、Amihud、Glosten-Milgrom 与平方根律](market-impact-kyle-amihud-sqrt.md)
- [滑点分解与交易成本分析（TCA）](slippage-decomposition-tca.md)
- [美股订单路由、Wholesaler 内部化与 PFOF：价格改善、Make-Take 利益冲突与 Rule 605 审计](us-equity-order-routing-pfof-and-internalization.md)
- [知情交易概率 PIN/VPIN 与订单流毒性预警](vpin-and-order-flow-toxicity.md)
- [做市商借币期权条款与低流通控盘足迹](mm-token-loan-call-option-and-operator-terms.md)
- [量化策略与回测的独立挑刺审查清单（Skeptic Review）](../08-agent-workflows/hostile-quant-review-checklist.md)
- [HFT 公司经济学与速度层级：收入三分法、单户 P&L 解剖与赢家通吃的延迟排名](hft-firm-economics-and-speed-hierarchy.md)
- [延迟套利竞赛与市场设计：CLOB 结构性租金与市场设计响应谱](latency-arbitrage-races-and-market-design.md)
- [被动指数重构、需求弹性与现代对手方实证账本：量化到底在赚谁的钱](passive-indexing-reconstitution-elasticity-and-counterparty-ledger.md)
