---
id: exec-implied-orders-and-multi-leg-orderbook-microstructure
title: "隐含订单与多腿订单簿微结构：CME 隐含引擎、美股期权 COB 与加密组合簿"
domain: 04-execution-microstructure
subdomain: multi-leg-orderbook
kind: concept
markets: [futures, options, crypto-options, crypto-perp]
tags: [implied-orders, multi-leg, combo-book, cme-globex, options-cob, legging-risk, deribit-combos, nitro-spreads, spread-trading]
evidence: empirical
sources:
  - "CME Group Client Systems Wiki (updated 2026-05-15 / 2025-05-08), Implied Orders; Futures Implied Order Matching Priority; Implied Options"
  - "Brendan Wilson, CME Group (2024-10-23), Liquidity in implied inter-commodity spread markets"
  - "Cboe Global Markets (2024-11-19 / Tech Spec), Cboe Titanium U.S. Options Complex Book Process"
  - "Nasdaq PHLX / SEC Federal Register (2025-12-05), SR-Phlx-2025-61 (Phlx Options 3, Section 7(k) & 14(d)(2))"
  - "SEC DERA (2025-03), Simple Roles for Complex Options"
  - "Galati, L., Hendershott, T., Khan, K., & Riordan, R. (2026-06), Not Dead Yet: Options Trading Floors, SSRN 6850360"
  - "Deribit Support, Combo Books & Fees"
  - "OKX Help Center, Nitro Spreads"
  - "Bybit Help Center, Spread Trading"
updated: 2026-12-17
summary: "CME 隐含订单把单腿流动性派生为多腿深度，但无时间优先且会瞬间蒸发；美股期权 COB 按交易所分裂为 Pro-Rata 与 Time Priority；加密组合簿则是无隐含注入的独立原子 CLOB。"
---

# 隐含订单与多腿订单簿微结构：CME 隐含引擎、美股期权 COB 与加密组合簿

> **核心判断**：多腿订单簿的流动性来源完全不同：CME 是「单腿派生、无时间优先、随时蒸发」的隐含拓扑；美股期权是「单腿自成交优先 + 组合簿按交易所分裂优先权」的混合结构；Deribit/OKX/Bybit 则是与单腿盘口隔离的独立原子 CLOB。把这三类场所当作同一种「组合盘口」建模，必然误判深度与成交概率。

---

## 1. 三类多腿微结构对照

| 体制 | 多腿流动性来源 | 同价优先规则 | 核心执行风险 |
| :--- | :--- | :--- | :--- |
| CME Globex 期货/期权隐含 | 单腿与直接价差单实时派生 Implied-In / Implied-Out | 直接单（Generation 0）优先；隐含单无时间优先；多隐含源按 8 级字典序 | 隐含深度共享、瞬间蒸发；非 1:1 比例隐蔽可成交 |
| 美股期权复杂单簿（COB） | 复杂单与单腿 Simple Book 通过 Legging 互相映射 | PHLX：Customer Priority + Pro-Rata by Size；ISE/MRX：Time Priority；C1：拆腿上限为 4 腿并有 COA | 优先权置换、拆腿上限、跨所规则碎片化 |
| 加密组合簿（Deribit/OKX/Bybit） | 独立组合 CLOB 原子撮合，**无单腿↔组合簿隐含注入** | 各场所自身价格-时间优先规则 | 组合簿真空断层、Mark Price 腿价映射偏差、Maker 返佣归零与淘汰规则差异 |

---

## 2. CME Globex 隐含订单：公式、方向与优先序

### 2.1 方向约定与 Implied-In / Implied-Out

下式以日历价差 **Buy Spread = +L1 - L2**（即 $P_S = P_1 - P_2$，买近月 $L_1$、卖远月 $L_2$）为例；不同产品的价差方向约定须核对具体合约规范，不可与 Deribit 的 $S = B - A$ 写法混用。记近月 $L_1$ 的买/卖价为 $B_1, A_1$、挂单量 $Q_1^b, Q_1^a$，远月 $L_2$ 为 $B_2, A_2$、挂单量 $Q_2^b, Q_2^a$。

**Implied-In**（两条单腿合成价差簿）：

$$
B_S^{\text{imp}} = B_1 - A_2, \qquad Q_S^{b,\text{imp}} = \min\left(Q_1^b,\, Q_2^a\right)
$$

$$
A_S^{\text{imp}} = A_1 - B_2, \qquad Q_S^{a,\text{imp}} = \min\left(Q_1^a,\, Q_2^b\right)
$$

直觉校验：价差卖方（$-L_1 + L_2$）卖 $L_1$ 得 $B_1$、买 $L_2$ 付 $A_2$，净收 $B_1 - A_2$，对应价差买价 $B_S^{\text{imp}}$；价差买方（$+L_1 - L_2$）买 $L_1$ 付 $A_1$、卖 $L_2$ 得 $B_2$，净付 $A_1 - B_2$，对应价差卖价 $A_S^{\text{imp}}$。

**Implied-Out**（一条单腿 + 一条价差单合成另一单腿）：

$$
B_1^{\text{imp}} = B_S + B_2, \qquad Q_1^{b,\text{imp}} = \min\left(Q_S^b,\, Q_2^b\right)
$$

$$
A_1^{\text{imp}} = A_S + A_2, \qquad Q_1^{a,\text{imp}} = \min\left(Q_S^a,\, Q_2^a\right)
$$

由 $P_1 = P_S + P_2$ 可验证方向自洽：买 $L_1$ 等价于买价差（$+L_1 - L_2$）加上买 $L_2$，故隐含买价是 $B_S + B_2$；卖 $L_1$ 等价于卖价差加上卖 $L_2$，故隐含卖价是 $A_S + A_2$。

**非 1:1 比例与不同最小跳价**（MPI）取整规则：当两条腿 MPI 不同或价差比例非 1:1（如蝶式 `+1:-2:+1` 或国债曲线价差 NOB/FYT/TUB）时，隐含买价**向下取整**至合法 tick，隐含卖价**向上取整**至合法 tick；由此产生的价格改善在**期货市场归属最近到期的单腿（Earliest Expiring Outright Leg）**，在**期权市场归属价差单本身**。非 1:1 比例下 CME **不播报 Implied-Out 挂单量但允许其被成交**，仅靠 L2/MBO 行情重建盘口会低估真实可成交深度。跨品种价差（ICS, type `IV`）的 Implied-In/Out 量同样取两源挂单量的 $\min$（Brendan Wilson, CME Group 2024）。

### 2.2 撮合硬约束与 8 级隐含源优先序

**硬约束**：

1. **隐含单不享有时间优先权**；直接单（Generation 0 / Customer Outright & Direct Spread）恒优先于同价隐含单。
2. **隐含买单绝不与隐含卖单互相成交**。若同价或倒挂，CME 停止向行情播报隐含买单，但内部仍继续计算，并允许直接单与隐含单成交。
3. **CME 期权隐含严格禁止二代隐含（Second-Generation Implieds）**，且仅在客户端发送 Quote Request（`35=R`）后按配置窗口（Delay + Duration）临时开启，只播报 1 档；期货隐含为全时段流式、播报 2 档。
4. 价格改善归属不同：期货归于最近到期单腿，期权归于价差单；两套规则不可混用。

**期货隐含源同价竞争时的 8 级字典序优先权**（CME 官方页面说明该优先序主要适用于 **FIFO 期货市场**；在非 FIFO 分配算法下仅作等量平局判定；从高到低依次比较，前一级相同才进入下一级）：

1. **Generation**：0 代单腿优先于 1 代价差；
2. **Strategy Type Priority**：按 CME 预设价差类型表排序；
3. **Implied ICS Product Priority**：跨品种价差产品优先级；
4. **首腿最后交易日**：越早越优先；
5. **后续腿最后交易日**：越早越优先；
6. **隐含源腿数**：腿数越多越优先；
7. **后续价差最后交易日**：越早越优先；
8. **最小 SecurityID**（MDP 3.0 tag 48）。

---

## 3. 美股期权复杂单簿（COB）：优先权分叉与实证规模

### 3.1 合成价与交易所规则分叉

合成最优价（SBBO）由各单腿 Simple Book 的 BBO 按腿比例加权求和得到；组合单净价 $P_{\text{net}} = \sum_j r_j P_j$（买腿 $r_j>0$ 为净支出，卖腿 $r_j<0$ 为净收入）。期权腿允许 \$0.01 增量，股期组合（Stock-Option）净价支持 4 位小数，且股票腿允许超出美股 NBBO 最多 \$0.25 缓冲（Cboe 规范）。

| 交易所 / 账簿 | 同价优先权 | Legging / 竞价限制 |
| :--- | :--- | :--- |
| **Nasdaq PHLX COB** | Customer Priority + Pro-Rata by Size | 单腿簿自动生成的 Legging Order 遇更高优先权（Customer）同价组合单时会被自动撤销并替换 |
| **Nasdaq ISE / MRX COB** | Time Priority | 与 PHLX 同属 Nasdaq 体系但 COB 同价规则不同 |
| **Cboe C1 / BZX** | 复杂单簿自身规则 + COA（注：Priority Quoter 按 Pro-Rata 分配仅在 **BZX** 启用，C1 不启用 Priority Quoter） | C1 仅 $\le 4$ 腿的复杂单允许拆腿进入 Simple Book（Legging）；仅 Customer / Pro Customer 可在 C1 触发 Complex Order Auction（COA） |

### 3.2 复杂单规模的实证背景

- **SEC DERA（2025-03）** 基于 OPRA 长期期权数据研究指出，拆股等公司行为会显著影响复杂单成交结构，且日历/对角价差的近腿交易高度集中在临近到期窗口。
- **Galati, Hendershott, Khan & Riordan（2026-06，SSRN 6850360）** 利用 2020 年 Cboe SPX 物理交易大厅临时关闭的自然实验证实：SPX 等高名义指数期权的复杂多腿流高度依赖电子 COB 与物理地板的协同承接；该结论具有独家垄断指数期权的强结构特征，不可直接外推至多所竞争的单只股票期权。

---

## 4. 加密多腿组合簿：独立原子 CLOB 与 Mark Price 腿价映射

**共同结构**：Deribit Combos、OKX Nitro Spreads 与 Bybit Spread Trading 均运行**独立的价差/组合 CLOB**，单腿盘口挂单**不会**隐含进入组合簿，组合簿挂单也**不会**隐含回单腿簿（仅在 UI/API 展示参考性质隐含价差或 `BBO Offset`）。组合单原子撮合，双腿同时成交或全部不成交。

### 4.1 Deribit Combos 与期货价差腿价分配

- 组合簿无单腿隐含流动性注入；每个标的（如 BTC、ETH）**同时开放的期权组合订单簿数量**设软上限 10、硬上限 50——仅当活跃组合簿数量超过软上限 10 时，引擎才会自动下线最近 2 小时成交不足 5 张的低活跃组合簿（创建不足 2 小时的新组合与期货价差豁免）。
- 费率结构：期权与期货组合均享有特定的减免规则（具体各腿折扣与 Maker 返佣以 Deribit 最新费率表为准）；大额多腿仍须走 Block RFQ（最多 20 腿，含 1 条对冲腿）。
- 期货价差以 $S = B - A$ 定义（与第 2 节日历价差方向约定不同）。设两腿当前标记价格为 $M_A, M_B$，标记价差 $M_S = M_B - M_A$，成交价差为 $P_S^{\text{exec}}$，成交偏离 $\Delta = P_S^{\text{exec}} - M_S$。交易所按均分偏离反推单腿成交价：

$$
P_A^{\text{exec}} = M_A - \frac{\Delta}{2}, \qquad P_B^{\text{exec}} = M_B + \frac{\Delta}{2}
$$

校验恒等式：

$$
P_B^{\text{exec}} - P_A^{\text{exec}} = \left(M_B - M_A\right) + \Delta = M_S + \Delta = P_S^{\text{exec}}
$$

即两腿成交价差严格等于组合簿成交的价差，但单腿成交价并非取自单腿实时盘口，而是由 Mark Price 均分偏离构造。

### 4.2 OKX Nitro Spreads 与 Bybit Spread Trading

- **OKX Nitro Spreads**：支持 Spot/Perp/Quarterly/Bi-Quarterly 独立原子价差簿，保证双腿等量成交或全不成交；以 Mark Price 分配两腿成交价以保持成交价差；提供相对中央盘口隐含最优价的 `BBO Offset` 指标（具体费率折扣与挂单有效期以最新官方规则为准）。
- **Bybit Spread Trading**：支持 Spot/Perp/Expiry 组合的独立组合订单簿，原子锁定价差以消除腿间滑点，同样无单腿隐含流动性（具体杠杆与费率折扣以最新官方规则为准）。
- **Binance 公开现状（截至 2026-12）**：公开 API 文档未见面向公众的原生原子多腿价差 CLOB（如上述三家独立组合簿）；跨腿执行须自行拆单并发，在波动率飙升或 API 限频时直接暴露于单腿成交、另一腿跑飞的 Legging Risk。

---

## 5. 工程落地与建模要点

1. **CME 隐含深度必须按源追踪，而不是聚合成一个数字**：同一单腿可同时为多个跨期/蝶式价差提供隐含流动性；本地盘口重建要给每个隐含报价记录来源腿、生成代数与 8 级优先序键，才能在某一价差先成交时同步扣除其他价差的隐含深度。
2. **区分直接单与隐含单的成交优先级**：不要假设同价隐含单与直接单公平竞争；直接单（Generation 0）恒优先，且隐含单无时间优先权。期权隐含还要叠加 RFQ 触发窗口（`35=R` 后 Delay + Duration）与禁止二代隐含。
3. **美股期权按交易所代码分别建模**：PHLX 与 ISE/MRX 的同价优先权不同；Cboe C1 拆腿 $\le 4$ 腿且 COA 仅对特定客户类别开放。跨所策略不能在 PHLX 的 Legging Order 上假设稳态排队。
4. **加密组合簿需单独监控流动性真空**：组合簿无隐含注入，做市商撤单时即便单腿簿仍有深度，组合簿也可能瞬间无报价；应实时对比 OKX `BBO Offset` 与单腿合成价差，避免在组合簿吃到劣于单腿的净价。
5. **腿价清算依赖 Mark Price**：用组合簿成交反推单腿成交价时，必须按交易所公式（如 Deribit 均分偏离）与自身本地账本对齐，不能把组合成交价差直接当作单腿盘口成交价。

---

## 失效方式与反面证据

- **隐含深度的「幻影蒸发」与 Legging Risk**：同一笔单腿挂单可同时支撑多个跨期/蝶式价差；只要其中一个价差先被吃掉或单腿撤单，其余价差簿上的隐含深度在同一微秒内全部消失。把隐含深度当作独立深度分腿下单，会遭遇单腿成交后另一腿无流动性的 Legging Risk。
- **非 1:1 隐蔽隐含与停播陷阱**：蝶式中腿、NOB/FYT/TUB 等非 1:1 比例价差不播报 Implied-Out 量但可被成交；隐含买卖同价或倒挂时 CME 停播隐含买单但内部仍计算并允许直接单成交；Pre-Open 阶段还会触发 Side Effect Trading（单腿隐含价差与静息价差单在开盘瞬间连锁撮合）。仅靠公开行情重建的本地盘口既可能低估可成交量，也可能误判开盘成交链。
- **价格改善归属混淆**：期货隐含取整产生的价格改善归最近到期单腿，期权隐含归价差单；若策略按统一口径归属改善，会在跨产品对冲与 TCA 中算错真实成交价。
- **美股期权 COB 优先权置换与拆腿上限**：PHLX 上非客户组合单在单腿簿生成的 Legging Order 并非稳态排队——更高优先权的 Public Customer 同价组合单到达时会被静默撤销并替换；Cboe C1 上超过 4 腿的复杂单不能拆腿进入 Simple Book，流动性紧张时会出现「单腿可成交但组合单挂死」的割裂。
- **加密组合簿无隐含流动性断层**：Deribit/OKX/Bybit 组合簿在剧烈波动做市商撤单时会瞬间真空；Deribit 每个标的活跃期权组合簿超软上限 10 个时，2 小时成交不足 5 张的老组合会被自动下线（新组合与期货价差豁免），与 CME 的连续隐含深度供给完全不同。
- **Mark Price 腿价失真**：极端插针或钉扎行情中，基于 Mark Price 均分偏离反推的单腿成交价可能显著偏离单腿盘口实时成交价，干扰依赖单腿成交价的风控与统计套利模型；费前费后净价差核算也须按目标交易所最新组合费率规则逐腿核对。
- **实证外推边界**：SEC DERA 与 Galati et al. (2026) 的复杂单研究基于美股期权（尤其 SPX 独家指数期权）与特定时期数据，不能直接外推到多所竞争个股期权或加密期权组合簿。

---

## 关联卡片

- [限价订单簿 LOB 机制、队列优先规则与微价格 Microprice](lob-queue-priority-and-microprice.md)
- [Pro-Rata 撮合、超额挂单博弈与一跳市场队列控制](pro-rata-matching-overquoting-and-queue-games.md)
- [期权自动做市（OMM）：无套利 SVI 曲面、组合 Greeks 偏斜与 Mass Quote/MMP 保护](automated-option-market-making-svi-mass-quote-mmp.md)
- [期权实盘清算与爆仓防坑：OCC 自动行权、除息提前指派、Pin Risk、AM/PM 结算与 Box Spread](options-exercise-assignment-pin-risk-and-settlement.md)
- [交易所撮合引擎架构与微结构实现](../06-research-systems/exchange-matching-engine-architecture.md)
- [自成交预防（STP/SMP）与洗售合规：两层次防御、跨场所原生规格矩阵与防环状态机](self-trade-prevention-stp-smp-and-wash-trade-compliance.md)
- [多资产协同做市：协方差交叉库存偏斜、内部化与外部 Taker 对冲边界](multi-asset-market-making-cross-skew-and-hedging.md)
