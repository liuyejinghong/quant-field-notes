---
id: risk-real-time-pnl-cost-basis-and-multi-currency-fx-attribution
title: "实时 PnL 状态机：成本基础法、Zero-Crossing 双腿分解与多币种 FX 归因"
domain: 05-risk-portfolio
subdomain: pnl-attribution
kind: architecture
markets: [crypto-perp, crypto-spot, futures, equities, fx]
tags: [real-time-pnl, cost-basis, position-flip, zero-crossing, intraday-mtm, fx-attribution, ias-21, eod-cutoff]
evidence: practitioner
sources:
  - "Interactive Brokers Official Guides, TWS Average Price vs Activity Statement FIFO & Mark-to-Market, https://www.interactivebrokers.com/en/general/education/pdfnotes/PDF-TWS_Statements.php"
  - "Interactive Brokers FAQ, Why Realized P/L Differs Between TWS and Activity Statement, https://www.interactivebrokers.com/support/faq/content/realized-p-l-different-tws-51703510"
  - "IFRS Foundation, IAS 21 The Effects of Changes in Foreign Exchange Rates, https://www.ifrs.org/issued-standards/list-of-standards/ias-21-the-effects-of-changes-in-foreign-exchange-rates/"
  - "FASB ASC 830 Foreign Currency Matters（概览性路线图参考）, https://asc.fasb.org/"
updated: 2026-12-13
summary: "实时 PnL 的全部正确性集中在两处：成本法只决定已实现与浮动的切分而不决定总额，以及任何穿越零仓的成交换手必须原子拆成平仓腿与开仓腿。"
---

# 实时 PnL 状态机：成本基础法、Zero-Crossing 双腿分解与多币种 FX 归因

> **核心判断**：管理会计口径的实时 PnL 不是"算一个数"，而是一个状态机：`(数量, 成本基础, 累计已实现, 累计费用)` 四元组在每次成交上做确定性迁移。这个状态机只有两条硬不变量——同一成交序列下**总 PnL 与成本法无关**，以及**穿越零仓的成交必须原子拆成平仓腿与开仓腿**。违反前者导致口径之争，违反后者导致已实现/浮动切分错误且常常不被总量校验发现。

本卡只管日内管理会计：税务批次匹配、洗售、券商年报口径属于 [税务批次（Tax Lots）、成本基础与券商年结对账规范](../04-execution-microstructure/tax-lots-cost-basis-and-broker-reconciliation.md)，组合层面 TWR/MWR 与份额化 NAV 属于 [现金流口径下的净值会计：TWR、MWR 与份额化 NAV](./cash-flow-and-nav-accounting-twr-mwr.md)。

---

## 1. 四种成本基础法：状态规模与更新成本

| 成本法 | 状态表示 | 状态规模 | 单次成交更新成本 | 典型用途 |
|---|---|---|---|---|
| 加权平均 WAC | `(Q, TotalCost)` | $O(1)$ | $O(1)$ | 实时风控、盘中止损、单账户管理会计 |
| 先进先出 FIFO | `Deque<Lot{price, qty}>` | $O(L)$ | 摊还 $O(1)$（弹出队头） | 券商默认活动报表口径 |
| 后进先出 LIFO | `Stack<Lot>` | $O(L)$ | 摊还 $O(1)$（弹出栈顶） | 少数存货/内部模拟口径（IAS 2 禁用 LIFO，美国证券税基亦不适用） |
| 指定批次 SpecID / HIFO | SpecID 用 `LotId -> Lot` 哈希/有序映射；HIFO 须按价格建最大堆或平衡树 | $O(L)$ | $O(\log L)$ 查找/弹出 + 局部删除 | 税务优化、需要人工指定批次或按最高成本优先平仓 |

$L$ 为未平仓批次数量。WAC 的 $O(1)$ 不是"更精确"，而是**丢掉了批次身份**：它无法回答"哪一批在何时被卖掉"，因此不适合税务，但对实时风险足够。FIFO/LIFO 的摊还 $O(1)$ 依赖队列/栈结构，用列表中间删除会退化为 $O(L)$；SpecID 的 $O(\log L)$ 来自有序索引，用线性扫描会退化为 $O(L)$ 且在大账户上成为行情回调的隐性瓶颈。

### 1.1 总 PnL 不变性

设同一标的、乘数 $M$，成交序列 $\{\Delta Q_k, P_k\}$，当前标记价 $P_t$，无外部现金流。总 PnL 为

$$\text{TotalPnL}_t = -\sum_k \Delta Q_k P_k M + Q_t P_t M - \text{Fees}_t$$

成本法只通过"哪一批被卖出"影响已实现与浮动的切分，不影响上式中的任何一项，因为 $\{\Delta Q_k\}$ 与 $Q_t$ 都由成交数量唯一确定。代数上，已实现加浮动对批次求和后是 telescoping：

$$\underbrace{\sum_{\text{closed}} q_j (P^{\text{exit}}_j - C_j) M}_{\text{Realized}} + \underbrace{\sum_{\text{open}} q_i (P_t - C_i) M}_{\text{Unrealized}} = \sum_{\text{all units}} (\text{exit or } P_t - \text{entry}) M$$

右端与配对顺序无关，因为每个单位有一个入场价，出场价或标记价由"是否已平"决定，集合本身只由数量决定。**只有切分与时序改变，总额不变。**

数值校验（$M = 1$）：买 10 手 @ 100，买 10 手 @ 120，卖 10 手 @ 125，标记 130。

| 成本法 | 已实现 | 剩余批次成本 | 浮动 | 合计 |
|---|---|---|---|---|
| FIFO | $10 \times (125-100) = 250$ | 10 @ 120 | $10 \times (130-120) = 100$ | 350 |
| LIFO | $10 \times (125-120) = 50$ | 10 @ 100 | $10 \times (130-100) = 300$ | 350 |
| WAC（均价 110） | $10 \times (125-110) = 150$ | 10 @ 110 | $10 \times (130-110) = 200$ | 350 |

现金流校验：$-1000 - 1200 + 1250 = -950$，持仓市值 $10 \times 130 = 1300$，合计 350，与三种成本法一致。

### 1.2 同一账户出现两套口径

IBKR 的官方说明给了一个产业级例子：TWS 持仓用**平均价**展示成本，活动报表默认**FIFO** 批次匹配且把佣金净额化进成本基础/卖出收入，而 Mark-to-Market（MTM）业绩摘要按"每日收盘平仓再重开"估值并把佣金单列一行、另附现金外汇折算（Cash FX Translation）。同一笔交易在三个界面上出现三个已实现 PnL 是**结构性的**，不是 bug。工程含义：实时 PnL 服务必须显式声明自己的口径三元组 `(成本法, 费用处理, 折算时点)`，并把口径标识写进每条快照，否则跨界面核对会成为日常运维噪声。

---

## 2. Position Flip（零仓穿越）原子双腿分解

### 2.1 三条迁移规则

线性合约（乘数 $M$，价格线性进入 PnL）下，一次成交 $\Delta Q$ 于价格 $P$ 相对旧状态 $(Q_0, C_0)$ 只有三类：

| 情形 | 判定 | 平仓腿 | 开仓腿 |
|---|---|---|---|
| 同向加仓 | $\operatorname{sgn}(\Delta Q) = \operatorname{sgn}(Q_0)$ | 无 | $Q_1 = Q_0 + \Delta Q$，成本 $C_1 = \frac{Q_0 C_0 + \Delta Q P}{Q_0 + \Delta Q}$（WAC）或追加批次（FIFO） |
| 部分/全部减仓 | $\operatorname{sgn}(\Delta Q) \ne \operatorname{sgn}(Q_0)$ 且 $\lvert \Delta Q \rvert \le \lvert Q_0 \rvert$ | $\Delta Q_{\text{close}} = \Delta Q$ | $Q_1 = Q_0 + \Delta Q$，成本不变 |
| 零仓穿越 | $\operatorname{sgn}(\Delta Q) \ne \operatorname{sgn}(Q_0)$ 且 $\lvert \Delta Q \rvert > \lvert Q_0 \rvert$ | $\Delta Q_{\text{close}} = -Q_0$ | $Q_1 = Q_0 + \Delta Q$，成本重置 $C_1 = P$ |

三者的已实现 PnL 统一为一条公式，对多空双向自洽：

$$\text{RealizedPnL} = (-\Delta Q_{\text{close}})\,(P - C_0)\,M$$

减仓时 $\Delta Q_{\text{close}}$ 与 $Q_0$ 反号，故 $-\Delta Q_{\text{close}} = \operatorname{sgn}(Q_0)\lvert \Delta Q \rvert$（多头为 $+\lvert \Delta Q \rvert$，空头为 $-\lvert \Delta Q \rvert$），代入得 $\operatorname{sgn}(Q_0)\lvert \Delta Q \rvert (P - C_0) M$；穿越时 $\Delta Q_{\text{close}} = -Q_0$，故 $-\Delta Q_{\text{close}} = Q_0$，得 $Q_0 (P - C_0) M$。

穿越情形的关键点是**成本重置**：新腿在成交价 $P$ 上开仓，与旧腿的成本 $C_0$ 无关。旧腿的盈亏已经在平仓腿一次性实现，不能再借道新腿成本递延。

$$\text{Leg 1}:\ \Delta Q_{\text{close}} = -Q_0,\quad \text{RealizedPnL} = Q_0 (P - C_0) M\ \ (\text{written to revenue/contra-revenue});\qquad \text{Leg 2}:\ \Delta Q_{\text{open}} = Q_1,\quad C_1 = P$$

适用范围：线性合约与现货。**反向合约（inverse）不适用**，因为其 PnL 含 $1/P$ 非线性，穿越点两侧的美元价值不可加，必须按合约面值单独折算；同理，含路径依赖（如分批建仓的期权组合、带阶梯费率的永续）也不适用简单双腿分解。

### 2.2 Long-to-Short 数值校验

$+10$ @ 100，卖出 15 @ 110，随后标记 105，$M = 1$。

- Leg 1：$Q_0 = +10$，$\Delta Q_{\text{close}} = -10$，已实现 $= 10 \times (110 - 100) = +100$。
- Leg 2：$Q_1 = 10 - 15 = -5$，$C_1 = 110$。
- 浮动：$-5 \times (105 - 110) = +25$。合计 $+125$。
- 现金流校验：$-1000 + 1650 - 525 = +125$（105 处买回 5 手）。

### 2.3 Short-to-Long 数值校验

$-10$ @ 100，买入 15 @ 90，随后标记 95，$M = 1$。

- Leg 1：$Q_0 = -10$，$\Delta Q_{\text{close}} = +10$，已实现 $= -10 \times (90 - 100) = +100$。
- Leg 2：$Q_1 = -10 + 15 = +5$，$C_1 = 90$。
- 浮动：$5 \times (95 - 90) = +25$。合计 $+125$。
- 现金流校验：$+1000 - 1350 + 475 = +125$（95 处卖出 5 手）。

两向对称性说明符号约定自洽：已实现公式 $Q_0 (P - C_0) M$ 对空头（$Q_0 < 0$）自动产出"价格下跌为正收益"，无需额外分支。

### 2.4 反面实现：把穿越当同向加仓

若实现者没有分支判断，直接用"混合成本"公式

$$C_1 = \frac{Q_0 C_0 + \Delta Q \, P}{Q_1}$$

代入 2.2 的数：$(10 \times 100 + (-15)\times 110)/(-5) = (1000 - 1650)/(-5) = 130$，已实现报告为 0，浮动 $= -5 \times (105 - 130) = +125$。**总额仍然对（125）**，所以任何只校验“总 PnL 与权益变化一致”的测试都会通过；但相对正确值（已实现 +100、浮动 +25），已实现被少报 100、浮动被多报 100，月中业绩、止损触发、绩效费计提、税务计提全部错位。这正是总 PnL 不变性带来的陷阱：它既是正确性的保证，也是坏实现最好的掩体。

对应的对偶 bug 在 2.3 上给出 $C_1 = (-10\times 100 + 15 \times 90)/5 = 70$，同样已实现 0（少报 100）、浮动 125（多报 100）。

### 2.5 手续费在穿越成交上的按比例

一笔穿越成交的手续费要在两条腿间分摊。用补数法保证总额无残差：

$$\text{Fee}_{\text{close}} = \operatorname{round}\!\left(\text{Fee} \cdot \frac{\lvert Q_0 \rvert}{\lvert \Delta Q \rvert}\right),\qquad \text{Fee}_{\text{open}} = \text{Fee} - \text{Fee}_{\text{close}}$$

校验：`Fee = 6.00`，$Q_0 = 10$，$\Delta Q = -15$ → 平仓腿 $6 \times 10/15 = 4.00$，开仓腿 $2.00$，合计 6.00。非整除例：`Fee = 1.00`，按 `3/8` 与 `5/8` 拆分为 `0.375` 与 `0.625`——若两条腿各自独立做 `HALF_UP` 取整到分，会得到 `0.38 + 0.63 = 1.01`（多出 1 分）；再如三腿等分 `1.00/3` 各自取整得 `0.33 + 0.33 + 0.33 = 0.99`（少 1 分）。采用补数法（例如 `Fee = 5.00` 按 `2/3` 先取 `HALF_EVEN` 得 `3.33`，另一腿取差 `5.00 - 3.33 = 1.67`）是保证单笔无漂移的关键；若业务要求各腿独立取整，则差额必须显式记入 `5040 Expense:RoundingVariance`（见 [定点算术与确定性舍入](../06-research-systems/fixed-point-arithmetic-and-deterministic-rounding.md)）。

### 2.6 状态机

```mermaid
stateDiagram-v2
    [*] --> Flat
    Flat --> Long: Buy dQ open
    Flat --> Short: Sell dQ open
    Long --> Long: Buy add same side
    Long --> Flat: Sell qty equal Q0 full close
    Long --> Long: Sell qty below Q0 partial reduce
    Long --> Short: Sell qty above Q0 flip close then open
    Short --> Short: Sell add same side
    Short --> Flat: Buy qty equal abs Q0 full close
    Short --> Short: Buy qty below abs Q0 partial reduce
    Short --> Long: Buy qty above abs Q0 flip close then open
```

`Long -> Short` 与 `Short -> Long` 两条边必须是**单事务内的两条腿**：写入两条平仓/开仓记录并一次提交，任何"先平仓、稍后开仓"的两步实现都会在中间态被行情回调读到错误的 $Q$ 与 $C$，进而污染浮动与风险额度。

---

## 3. 日内 MTM 与 Inception-to-Date 口径

日内盯市 PnL（相对当日结算起点的变化）为

$$\text{PnL}_{\text{MTM}, t} = Q_{\text{EOD}}(P_{\text{mark}, t} - P_{\text{EOD}}) M + \sum_{k \in \text{today}} \Delta Q_k (P_{\text{mark}, t} - P_k) M - \text{Fees}_{\text{today}}$$

它的意义是"今天开了多少、睡前的仓位挪了多少"，与累计已实现无关。推导即权益变化恒等：$Q_t = Q_{\text{EOD}} + \sum_k \Delta Q_k$，

$$\Delta E = Q_t P_t M - Q_{\text{EOD}} P_{\text{EOD}} M - \sum_k \Delta Q_k P_k M = Q_{\text{EOD}}(P_t - P_{\text{EOD}})M + \sum_k \Delta Q_k (P_t - P_k)M$$

数值校验：隔夜 $Q_{\text{EOD}} = +10$，$P_{\text{EOD}} = 100$；今日卖出 4 @ 110；标记 108，$M = 1$。

- 隔夜项：$10 \times (108 - 100) = 80$。
- 今日成交项：$-4 \times (108 - 110) = +8$。
- MTM = 88。权益校验：期初 $10 \times 100 = 1000$；期末持仓 6 手 @ 108 = 648，现金 $+4 \times 110 = 440$，合计 1088，变化 88。

ITD（Inception-to-Date）则是 $Q_t P_{\text{mark}, t} M - \sum_k \Delta Q_k P_k M - \text{Fees}_{\text{cum}}$ 的全历史版本，等于“累计已实现 + 当前浮动 - 累计费用”。两者不可混用：日内风控看 MTM（隔夜仓位对今日 PnL 的贡献被重置为 0），业绩归因与对账看 ITD。

### 3.1 日切口径的四个分歧源

| 分歧源 | 机制 | 表现 | 处理 |
|---|---|---|---|
| 收盘撮合 / 盘后 / 24x7 UTC 切分 | 加密无“收盘”，用 UTC 00:00 切；股票有收盘竞价与盘后时段 | 同一笔成交在两个日切边界上归属不同日期，日内 MTM 与日终报表差一笔 | 明确切点并写入快照（不仅存日期，存 epoch 秒边界） |
| 期货变动保证金结算价 vs 最后成交价 | 实时 PnL 按最新价/标记价，但交易所日终变动保证金按官方结算价（settlement）划转 | 日终权益与“按最新价算的浮盈”系统性偏离 | 结算口径单独建模：$P_{\text{EOD}} = P_{\text{settle}}$，并把结算价与最新价差额分开披露 |
| 佣金净额化 vs 单列 | 部分报表把佣金折进成本/收入，部分单列 | 同一笔交易的已实现金额相差一个佣金 | 口径三元组显式化（见 1.2）；账本层单列 `5060 Expense:Commission` |
| 公司行为除权除息 | 除息日价格跳空对应现金或份额调整 | 未调整的持仓成本与市价出现假亏损 | 用总回报序列或显式记公司行为分录，不能用原始价格差 |

---

## 4. 多币种 FX 归因

框架层面：IAS 21 区分功能货币（functional）与列报货币（presentation），把"交易所产生的汇兑差额"与"折算产生的差额"分开处理；ASC 830 在概念层面给出同一分工（外币交易重新计量进损益，外币报表折算进权益的累计折算调整）。工程上要落地的是**把本币 PnL 与汇率效应分开报告**。

### 4.1 报价约定

以本币为 USD、外币为 JPY 为例，直接标价 $S_t$ 定义为“1 单位外币折合多少本币”（按 ISO 4217 记作 `JPY/USD` $= 0.0065$，对应市场习惯的间接标价 `USD/JPY` $\approx 153.85$；务必在接口层锁死基准/计价货币方向，避免 150 倍倒数误用）。外币资产本币价值 $V_{\text{base}} = q P S$，$q$ 为持仓数量，$P$ 为以外币计的价格。

### 4.2 零残差三项分解

$$\Delta V_{\text{base}} = \underbrace{q(P_1 - P_0)S_0}_{\text{本币 PnL（原汇率折算）}} + \underbrace{q P_0 (S_1 - S_0)}_{\text{本金汇率效应}} + \underbrace{q (P_1 - P_0)(S_1 - S_0)}_{\text{交叉项}}$$

三项严格覆盖 $\Delta V = q P_1 S_1 - q P_0 S_0$，无残差。若采用两项惯例，则把交叉项吸收进"按期末汇率折算的本币 PnL"：

$$\Delta V_{\text{base}} = q(P_1 - P_0)S_1 + q P_0 (S_1 - S_0)$$

两种写法总额相同，差别只在归因职责：三项法把交叉项单列（便于评估"汇率变动放大了多少本币收益"），两项法把它并入交易贡献（便于向组合经理汇报"这笔交易赚了多少"）。选一种并全局统一，切口径会造成归因表内部不闭合。

### 4.3 JPY/USD 全额出资 vs 外币现金融资

参数：$q = 1{,}000$ 股（或份），$P_0 = 1{,}000$ JPY，$P_1 = 1{,}100$ JPY，直接标价 $S_0 = 0.0065$、$S_1 = 0.0070$（`JPY/USD`，对应 `USD/JPY` 由 `153.85` 变动至 `142.86`）。

三项分解：

- 本币 PnL：$1{,}000 \times 100 \times 0.0065 = 650$ USD
- 本金汇率效应：$1{,}000 \times 1{,}000 \times 0.0005 = 500$ USD
- 交叉项：$1{,}000 \times 100 \times 0.0005 = 50$ USD
- 合计 $+1{,}200$ USD

总额校验：期初 $1{,}000{,}000$ JPY $\times 0.0065 = 6{,}500$ USD，期末 $1{,}100{,}000 \times 0.0070 = 7{,}700$ USD，差 $1{,}200$。

全额出资（Fully Funded，用本币换汇买入）：三项全得，$+1{,}200$ USD。

外币现金融资（FX-Funded，借入 $1{,}000{,}000$ JPY 形成外币现金负债买入日股）：外币负债的汇兑重估损益 $-500$ USD 精确抵消资产本金的 $+500$ USD 汇率效应，扣除借款利息前净本位币盈亏为：

$$\Delta V_{\text{hedged, gross}} = 650 + 50 = +700\ \text{USD},\qquad \Delta V_{\text{hedged, net}} = 700 - I_{\text{JPY}} S_1$$

校验：以 JPY 计，持仓盈亏 $+100{,}000$ JPY、负债本金不变，故 $\Delta V = 100{,}000 \times 0.0070 = 700$ USD，与上式一致。

这就是"自然对冲"的真实结构与局限：

| 暴露类型 | 全额出资 | 外币融资 |
|---|---|---|
| 本金（$q P_0$）汇率暴露 | $+500$ USD 敞口 | 归零（资产与负债同币种对冲） |
| 未实现本币 PnL（$q(P_1 - P_0)$）汇率暴露 | $+650$ 与 $+50$ 中的汇率敏感部分 | 仍然存在：交叉项 50 与 PnL 的后续汇率变动全部保留 |
| 资金成本 | 本币机会成本 | 外币借款利息 $-I_{\text{JPY}} S_1$，随外币利率与汇率双重波动 |

结论：自然对冲只抵掉本金腿，残余暴露恰好是"未实现 PnL 的外币金额"。因此需要**周期性 FX Sweep**（把外币已实现/未实现 PnL 按阈值换回本币），阈值过紧会造成频繁换汇成本，过松会让残余暴露在汇率跳空时一次性兑现。阈值应基于残余外币敞口的历史波动与换汇点差，而不是固定金额。

---

## 5. 失效边界与反面证据

| 反面模式 | 为什么看起来可行 | 失效方式 |
|---|---|---|
| 只校验总 PnL | 权益变化对得上 | 穿越分解错的实现照样通过，已实现与浮动长期互换（第 2.4 节） |
| 用 $1/P$ 线性化处理反向合约 | 小价格变动下近似成立 | 大幅行情下穿越点两侧美元价值不可加，双腿分解产生系统性偏差 |
| 用 WAC 报税 | 实现简单 | 丢失批次身份，无法复现具体批次的持有期与匹配规则 |
| 把佣金折进成本当作唯一口径 | 减少一行分录 | 与券商 MTM 报表永久对不上，且无法单独归因执行成本 |
| 日内 MTM 与 ITD 混用 | 两者在无隔夜仓时数值相同 | 有隔夜仓的当天起就出现无法解释的差 |
| 用最新价当日终结算价 | 期货/期权上两者接近 | 结算价与最新价在交割与限价日大幅偏离，日终权益错 |
| 把交叉项当噪声丢弃 | 通常量级小 | 本币大幅波动加高收益期时，交叉项可达本币 PnL 的显著比例，归因表不闭合 |
| 对冲后不再监控 | 本金已中性 | 未实现 PnL 的外币暴露仍在，且被"已对冲"标签掩盖 |

还有两条边界值得写进文档：FX 归因假设**单一折算汇率**（mid 或官方价），实际成交用 bid/ask 时须把点差单列，否则会凭空产生或吞掉损益；浮动 PnL 的符号在空头与负成本场景下容易反向，任何符号逻辑都应先通过"多空镜像"成对测试。

## 关联卡片

- [事件溯源复式记账交易账本：科目表、逐币种守恒、双时态与 TigerBeetle/PostgreSQL 落地](../06-research-systems/event-sourced-double-entry-trading-ledger.md)
- [定点算术与确定性舍入：float64 失效、加宽溢出证明与 RoundingVariance 记账](../06-research-systems/fixed-point-arithmetic-and-deterministic-rounding.md)
- [税务批次（Tax Lots）、成本基础与券商年结对账规范](../04-execution-microstructure/tax-lots-cost-basis-and-broker-reconciliation.md)
- [现金流口径下的净值会计：TWR、MWR 与份额化 NAV](./cash-flow-and-nav-accounting-twr-mwr.md)
- [多策略虚拟子账户、内部净额化与归因：双账本不变量、反逆向选择转移定价与目标-增量聚合](../06-research-systems/multi-strategy-virtual-subaccounts-attribution-and-internal-netting.md)
