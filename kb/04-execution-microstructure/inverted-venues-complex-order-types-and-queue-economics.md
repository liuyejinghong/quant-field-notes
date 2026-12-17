---
id: exec-inverted-venues-complex-order-types-and-queue-economics
title: "倒挂费率场所（Inverted Venues）、复杂订单类型与队列经济学"
domain: 04-execution-microstructure
subdomain: market-structure
kind: concept
markets: [equities, crypto-spot, crypto-perp]
tags: [inverted-venues, maker-taker, tick-size, queue-priority, complex-orders, price-sliding, iex, reserve-orders, post-only, crypto-cex]
evidence: empirical
sources:
  - "SEC Regulation NMS Tick Size and Access Fee Reform: Release No. 34-101070 (2024-09-18, final rule; Rule 610(c) access fee cap 30 mils to 10 mils; Rule 612 half-cent tick; 74.3% tick-constrained volume), Release No. 34-101899 (2024-12-12, partial stay), Cboe Global Markets, Inc. v. SEC, No. 24-1350 (D.C. Cir. 2025-10-14), Release No. 34-104172 (2025-10-31), Release No. 34-105656 (2026-06-11, compliance extended to first business day of Nov 2027; Rule 611 rescission evaluation proposal)"
  - "Comerton-Forde, C., Grégoire, V., & Zhong, Z. (2019). Inverted fee structures, tick size, and market quality. Journal of Financial Economics, 134(1), 141-164."
  - "Battalio, R., Corwin, S. A., & Jennings, R. (2016). Can Brokers Have It All? On the Relation between Make-Take Fees and Limit Order Execution Quality. Journal of Finance, 71(5), 2193-2238."
  - "Yao, C., & Ye, M. (2018). Why Trading Speed Matters: A Tale of Queue Rationing under Price Controls. The Review of Financial Studies, 31(6), 2157-2183."
  - "Chao, Y., Yao, C., & Ye, M. (2019). Why Discrete Price Fragments U.S. Stock Exchanges and Disperses Their Fee Structures. The Review of Financial Studies, 32(3), 1068-1101."
  - "Cboe Global Markets, Cboe Titanium U.S. Equities BOE Specification — List of Optional Fields (DisplayIndicator(9479), MaxFloor(111), SecondaryOrderID(198))."
  - "SEC Release No. 34-103318 (2025-06-24, SR-IEX-2025-11 Quote Imbalance Indicator; D-Peg/P-Peg 1s Markout improvement 7.9%/11.2% of spread) & IEX Rule 11.190(b)(8)/(b)(10)."
  - "Binance Official Developer Docs, Spot & USD-M Futures API Trade (Spot type=LIMIT_MAKER, Futures timeInForce=GTX, icebergQty, selfTradePreventionMode)."
updated: 2026-12-17
summary: "1 美分法定网格把美股流动性竞争变成队列配给；Inverted 场所用吃单返佣换取跨所队首，2027-11 前 30 mils 上限与 1 美分网格仍有效；复杂订单类型与加密 CEX 各有优先权陷阱。"
---

# 倒挂费率场所（Inverted Venues）、复杂订单类型与队列经济学

> **核心判断**：在 Reg NMS Rule 612 把股价不低于 \$1.00 的报价钉死在 1 美分网格后，高流动性股票的做市竞争从“谁报价更优”退化为“谁排在 FIFO 队列更前”。**Inverted（Taker-Maker）场所**用“吃单返佣、挂单付费”的人工费率差，在离散网格内造出亚美分净价位，让付费挂单者买到跨场所虚拟队列的优先权；只要成交概率提升与逆向选择下降足以覆盖费率补贴，Inverted 就优于传统 Maker-Taker 队尾的返佣。理解这一均衡，比背费率表更重要。

---

## 1. 离散网格、净经济价格与 Inverted 队列均衡

### 1.1 价位受限（Tick-Constrained）是前提

美股连续限价簿上，Rule 612 要求股价不低于 \$1.00 的股票以 \$0.01 为最小报价增量（100 mils，1 mil = \$0.0001）。当某只股票的均衡价差小于 1 美分时，它进入**价位受限**（tick-constrained）状态：做市商无法用 0.1 美分改善报价来插队，流动性供给退化成纯**速度与队列配给竞赛**（Yao & Ye, 2018）。SEC 2024 年 9 月终稿 `34-101070` 估计，2023 年美股 NMS 股票成交量中高达 **74.3%** 处于该状态。

Chao, Yao & Ye (2019) 从博弈角度给出关键解释：正是离散价格网格阻止了亚美分公开报价，交易所才有动机用**连续可调的费率与返佣**把离散价位重新细分为“亚美分净经济价位”，从而形成 Maker-Taker、Flat 与 Inverted 并存的场所碎片化。换言之，费率结构不是交易成本附属项，而是价格网格的场外补充。

### 1.2 有符号费率与净经济价格

记某场所的吃单费为 $f_T$、挂单费为 $f_M$，单位均为 USD/股，**正值为付费、负值为收取返佣**；交易所净抽成为 $c_{\text{ex}} = f_T + f_M \ge 0$。两类结构的方向相反：

- **传统 Maker-Taker**：$f_T > 0$，$f_M < 0$（吃单付费、挂单收返佣）；
- **倒挂 Inverted（Taker-Maker）**：$f_T < 0$，$f_M > 0$（吃单收返佣、挂单付费）。

对同一名义卖一价 $P_{\text{ask}}$，主动买入者的净成本与被动卖出者的净收入分别为：

$$
P_{\text{ask}}^{\text{net}} = P_{\text{ask}} + f_T, \qquad
P_{\text{ask}}^{\text{maker}} = P_{\text{ask}} - f_M
$$

代入符号可得：

- 主动买方在 Maker-Taker 场所支付 $P_{\text{ask}} + f_T^{\text{MT}} > P_{\text{ask}}$，在 Inverted 场所支付 $P_{\text{ask}} - \lvert f_T^{\text{INV}} \rvert < P_{\text{ask}}$；
- 被动卖方在 Maker-Taker 场所净收 $P_{\text{ask}} + \lvert f_M^{\text{MT}} \rvert$，在 Inverted 场所净收 $P_{\text{ask}} - f_M^{\text{INV}}$。

因此在名义报价同为 $P_{\text{ask}}$ 时，按净价排序的智能订单路由器（SOR）必然**先吃 Inverted 场所**（净成本最低），再吃低费场所，最后才吃高吃单费的 Maker-Taker 场所。Inverted 场所的吃单返佣吸引费用敏感的路由流，这正是其挂单者能获得更高成交概率与更低逆向选择的微观来源（Comerton-Forde, Grégoire & Zhong, 2019）。

| 维度 | 传统 Maker-Taker | Inverted（Taker-Maker） |
| :--- | :--- | :--- |
| 费率符号 | $f_T > 0,\ f_M < 0$ | $f_T < 0,\ f_M > 0$ |
| 主动买方净成本 | $P_{\text{ask}} + f_T$（更贵） | $P_{\text{ask}} - \lvert f_T \rvert$（更便宜） |
| 被动卖方净收入 | $P_{\text{ask}} + \lvert f_M \rvert$（含返佣） | $P_{\text{ask}} - f_M$（付队列费） |
| 典型场所示例 | Nasdaq、NYSE、Cboe BZX/EDGX | Cboe BYX/EDGA、Nasdaq BX |
| 对 SOR 的含义 | 同价时排在净价最后 | 同价时排在净价最前 |
| 对挂单者的含义 | 收返佣但排队靠后、成交通常伴随扫盘 | 付费买队首与低逆向选择流 |

### 1.3 队列优先权均衡不等式

考虑价位受限股票上的被动挂单。设半价差为 $\Delta p / 2$（$\Delta p$ 为最小报价增量，量纲 USD/股）；限价单在价格移走前的成交概率为 $P_{\text{fill}} \in [0, 1]$；成交后逆向选择损失为 $\text{AS}$（USD/股，正值表示不利）。在 Inverted 场所付费挂单优于在 Maker-Taker 场所收返佣挂单的条件为：

$$
\begin{aligned}
\underbrace{P_{\text{fill}}^{\text{INV}} \cdot \left(\frac{\Delta p}{2} - f_M^{\text{INV}} - \text{AS}^{\text{INV}}\right)}_{\text{Inverted venue expected net profit}}
&\gt
\underbrace{P_{\text{fill}}^{\text{MT}} \cdot \left(\frac{\Delta p}{2} + \lvert f_M^{\text{MT}} \rvert - \text{AS}^{\text{MT}}\right)}_{\text{Maker-Taker venue expected net profit}}
\end{aligned}
$$

两边量纲均为 USD/股（每单位挂单的期望净收益）。Inverted 挂单者用相对 Maker-Taker 的每股价差补贴 $f_M^{\text{INV}} + \lvert f_M^{\text{MT}} \rvert$ 换取两项东西：更高的 $P_{\text{fill}}$ 与更低的 $\text{AS}$。Battalio, Corwin & Jennings (2016) 的实证正对应这一机制：为赚取最高挂单返佣而把不可立即成交限价单统一路由到高返佣 Maker-Taker 场所的券商，其客户限价单成交率显著更低，且成交后逆向选择更重。

**数值算例**（示意参数，非现行官方费率表）：取 $\Delta p = 0.01\text{ USD}$（半价差 $0.005$）、$f_M^{\text{INV}} = +0.0015$、$f_M^{\text{MT}} = -0.0020$、$\text{AS}^{\text{INV}} = 0.0005$、$\text{AS}^{\text{MT}} = 0.0040$、$P_{\text{fill}}^{\text{INV}} = 0.35$、$P_{\text{fill}}^{\text{MT}} = 0.08$：

| 场所 | 每成交股净收益（USD） | 期望净收益（USD/股） |
| :--- | :--- | :--- |
| Inverted | $0.005 - 0.0015 - 0.0005 = 0.0030$ | $0.35 \times 0.0030 = 0.00105$ |
| Maker-Taker | $0.005 + 0.0020 - 0.0040 = 0.0030$ | $0.08 \times 0.0030 = 0.00024$ |

单笔成交的净收益相同，但成交概率与逆向选择不同，Inverted 的期望净收益约为 Maker-Taker 的 4.4 倍，不等式成立。反向边界同样重要：若股票并非价位受限，做市商可直接把报价改善 1 美分插到队首，无需支付 Inverted 排队费，此时 Inverted 的净价劣势反而占主导（Comerton-Forde et al., 2019）。实际估计 $P_{\text{fill}}$ 与 $\text{AS}$ 必须按场所、标的与时段分别标定，见[跨场所 SOR 卡](multi-venue-sor-latency-equalization-and-collateral-routing.md)与 [Markout 审计卡](markout-and-adverse-selection-audit.md)。

### 1.4 路由打分的最小实现（量纲自检）

把上述不等式落成代码时，唯一容易写错的是 `maker_fee` 的符号与“每成交股”口径。以下最小函数同时覆盖主动腿净价排序与被动腿期望收益打分：

```python
def passive_score(half_spread, maker_fee, fill_prob, adverse_selection):
    """USD/share; maker_fee > 0 means paying, < 0 means rebate."""
    per_fill = half_spread - maker_fee - adverse_selection
    return fill_prob * per_fill

def taker_net_buy(ask, taker_fee):
    """Signed taker_fee: positive = pay, negative = rebate."""
    return ask + taker_fee

# §1.3 example: INV = 0.35 * (0.005 - 0.0015 - 0.0005) = 0.00105
# MT  = 0.08 * (0.005 - (-0.0020) - 0.0040) = 0.00024
```

两条路由层约束：主动腿必须按 `taker_net_buy` 的净价排序，绝不能按原始盘口价；被动腿不能只对回佣排序，必须把各场所估计的 $P_{\text{fill}}$ 与 $\text{AS}$ 放进同一分数，并对 `maker_fee` 保留有符号记账。

---

## 2. SEC Rule 610(c) 与 Rule 612 改革时间线（截至 2026-12）

若 Access Fee Cap 从 30 mils 压到 10 mils，Maker-Taker 的高返佣空间将被压缩约三分之二，Inverted 场所的跨所费率差套利空间同步收窄；若 Rule 612 同时把部分价位受限股票的最小变动价位缩至半美分，队列配给租金本身也会被削弱。但截至 **2026-12**，整套规则仍处于“已通过、被诉、维持、再延期”的未生效状态：

| 日期 | 文件 / 事件 | 关键内容与状态 |
| :--- | :--- | :--- |
| 2024-09-18 | SEC Release No. `34-101070` | 终稿：Rule 610(c) Access Fee Cap 由 **30 mils（\$0.0030/股）下调至 10 mils（\$0.0010/股）**；Rule 612 对部分价位受限股票引入半美分报价；估计 2023 年 **74.3%** 的 NMS 股票成交量处于价位受限状态 |
| 2024-12-12 | SEC Release No. `34-101899` | 部分暂缓令，暂停 Rule 610(c) 与 Rule 612 相关条款以待司法审查 |
| 2025-10-14 | *Cboe Global Markets, Inc. v. SEC*, No. 24-1350（D.C. Cir.） | 哥伦比亚特区巡回上诉法院驳回交易所诉请，维持 SEC 规则效力 |
| 2025-10-31 | SEC Release No. `34-104172` | 临时豁免令，推迟合规日期 |
| 2026-06-11 | SEC Release No. `34-105656` | 再次延期，将 Rule 610(c) 与 Rule 612 的合规日期推迟至 **2027 年 11 月首个交易日**；同期 SEC 提议评估废除 Rule 611 订单保护规则 |

**现状判断**：在 2027 年 11 月首个交易日之前，美股仍按现行 **30 mils 上限与 1 美分网格**运行，Inverted 队列博弈处于完全活跃期。2026-06 关于 Rule 611 的提案尚属政策评估阶段，不构成现行规则；各 Inverted 场所届时的最终费率表也尚未公布，不能凭机制方向臆测具体 mils 数值，任何 2027 年后的费率建模都必须保留规则变动开关。

---

## 3. 美股复杂订单类型与微观优先权

### 3.1 Post-Only、Display Price Sliding 与 Cancel Back

Reg NMS Rule 610(d) 禁止故意锁盘或穿盘（locked/crossed market）。若买方提交一张价格等于他所卖一（NBO）的普通限价买单，可能被拒单、自动转市价吃单（支付吃单费）或触发锁盘。Cboe Titanium BOE 规范提供 `DisplayIndicator(9479)` 等字段处理这一冲突：

- **`S`（Display Price Sliding）与 `M`（Multiple Display Price Sliding）**：系统把该买单的**工作价隐蔽挂在锁盘价位（NBO）**，但对外行情展示价低 1 tick（`NBO - 1 tick`）。这样既不对外显示锁盘，又保留在原价位与隐藏对手单成交的资格；当他所 NBO 撤走时，展示价自动“滑回”原限价。`M` 支持多次重定价。
- **`R`（Cancel Back）与 `P`（Price Adjust）**：`R` 在会锁盘时直接撤单而非滑移；`P` 按规则调整价格。`RoutingInst` 另支持 `P`（Post-Only）与 `S`（Super Aggressive）等路由指令。

**微观优先权陷阱**：在滑动展示状态下，订单的“隐藏工作价”与“公开展示价”分离。部分场所或重定价事件会重置订单时间戳，使原本排在展示队列前排的订单在滑回或再定价后跌到同价位新来订单之后；隐藏工作价也可能与对向隐藏单在未预期时刻成交。不同交易所对滑动单的时间戳重置与多次滑动边界规则并不统一，跨所 SOR 必须逐所核对规则书，不能假设“Post-Only 一定保住队首”。对严格要求时间优先权的策略，应优先选 `R`（Cancel Back）并由本地低延迟引擎主动重报。

### 3.2 Midpoint Peg 与 IEX D-Peg / P-Peg（CQI 与 QII）

**Midpoint Peg** 是非展示订单，锚定 NBBO 中点 $(P_{\text{NBB}} + P_{\text{NBO}})/2$ 撮合，消除半价差；代价是它暴露在报价即将崩塌时的延迟套利狙击下。

**IEX Discretionary Peg（D-Peg）** 与 **Primary Peg（P-Peg）** 按 IEX Rule 11.190(b)(8) / (b)(10) 均走“退后驻留、对手来袭时行使裁量权”的路线：两者平时均静默挂在比主报价（NBB / NBO）**外侧（退后 / less aggressive）1 tick** 的价位，只有对手单到达时才行使价格自由裁量权——其中 **D-Peg** 可裁量至 **NBBO 中点**成交，而 **P-Peg** 的裁量上限是**主报价本身（NBB / NBO，而非中点）**。当 IEX 的 **Crumbling Quote Indicator（CQI，早期文献亦称 CQS）** 或 **Quote Imbalance Indicator（QII）** 判定行情即将不利跳变时，D-Peg 与 P-Peg 自动收回自由裁量权，拒绝向更激进价位成交。SEC 于 2025-06-24 公告 `34-103318`（`SR-IEX-2025-11` 即刻生效备案）启用可选 QII；IEX 备案测算显示，QII 虽过滤掉部分成交量，却使 D-Peg 与 P-Peg 的 **1 秒 Markout 分别改善 7.9% 与 11.2% 的价差**。

边界需写清：QII 仅适用于 D-Peg 与 P-Peg，不改变 D-Limit 与 C-Peg 的既有 CQI 机制；Markout 改善以牺牲部分成交率为代价，不适合必须立即完单的紧急策略。IEX Speed Bump 与 D-Limit 的物理延迟和重定价原理已在[延迟套利竞赛与市场设计卡](latency-arbitrage-races-and-market-design.md)展开，此处不重复。

### 3.3 Reserve / Iceberg 补单降级与 `SecondaryOrderID`

Cboe 规范中的 `MaxFloor(111)` 明确规定冰山单的优先权次序：

1. **展示部分（Displayed）优先于同价位所有隐藏部分**成交；
2. 当展示量消耗至低于 1 手（Round Lot）时，系统从隐藏池补足至 `MaxFloor`；
3. **每次补单生成新的时间戳**，排到同价位展示队列的最末尾；
4. 行情流可用 `SecondaryOrderID(198)` 掩盖补单与母单的关联，使外部难以直接识别“同一张母单又在队尾补了一块”。

这意味着原生冰山单的隐藏量虽然留在撮合引擎内参与成交，但**每次公开切片吃完后的补单都会丢失时间优先权**。固定切片规模与固定补单节奏还会形成可被高频对手识别的周期性指纹。合成冰山单的随机化、崩溃续传与报文守恒见 [EMS 母子单与冰山单卡](ems-parent-child-fsm-iceberg-and-crash-resumption.md)，本卡不重复其状态机细节。

| 机制 / 订单类型 | 核心作用 | 队列与优先权要点 | 主要陷阱 |
| :--- | :--- | :--- | :--- |
| Display Price Sliding（`S`/`M`） | 防锁盘同时保留隐藏工作价 | 展示价低 1 tick，工作价在 NBO；重定价可能重置时间戳 | 意外被隐藏对向单成交或丢失队首 |
| Cancel Back（`R`） | 锁盘即撤 | 不滑移、不保留原工作价 | 需本地主动重报，增加报文与延迟 |
| Midpoint Peg / D-Peg / P-Peg（QII） | 避免主动跨价差吃单 | 非展示挂钩；D-Peg/P-Peg 平时退后 1 tick，QII 触发时收回裁量（D-Peg 裁量至中点，P-Peg 裁量至主报价） | 牺牲部分成交率；不适用于紧急完单 |
| Reserve / Iceberg（`MaxFloor`） | 隐藏母单规模 | 展示部优先；补单排至展示队尾 | 固定切片指纹、反复失去时间优先权 |
| CEX `GTX` / `LIMIT_MAKER` | 加密 Post-Only | 触碰对向盘口即整单撤销 | 高波动下拒单率高，需本地盘口预测 |
| CEX `icebergQty` | 加密原生冰山 | 展示先于隐藏，补单重新排队 | 与美股类似的时间优先权损失与指纹 |

---

## 4. 加密 CEX 横向对照：GTX、原生冰山与 VIP 负 Maker Rebate

加密 CEX 没有跨交易所 NBBO，也没有 Reg NMS Rule 611 的订单保护与 Rule 610(d) 的锁盘禁令，因此订单类型语义与美股并不一一对应：

- **Post-Only 语义更干脆（但 Spot 与 Futures 参数不同）**：Binance **Spot API** 原生通过 `type="LIMIT_MAKER"` 实现 Post-Only（不传 `timeInForce`），而 **Futures API（USD-M / COIN-M）** 则通过 `type="LIMIT"` 搭配 `timeInForce="GTX"` 实现（若订单会立即成交则自动撤单），并配合 `selfTradePreventionMode` 防自成交。它没有美股“对外展示低 1 tick、工作价留在锁盘位”的 Display Price Sliding 机制；代价是高波动时拒单率显著上升，执行引擎需结合本地盘口与偏移提前量管理重报。
- **原生冰山同样丢失时间优先权**：Binance 的 `icebergQty` 等原生冰山单同样遵循展示部分先于隐藏部分、补单排至同价位队尾的逻辑。不同 CEX 对隐藏单/冰山单的费率归类（Maker 还是 Taker）与最小展示量阈值并不统一，跨所部署前必须逐所核对最新官方 API 文档，不能按美股或他所默认值写死参数。
- **VIP 负 Maker Rebate 的结构性挤压**：美股通过**独立 Inverted 场所**让挂单者跨所付费买队首；加密 CEX 则在**同一交易所内**按 30 天成交量或做市商计划给予 VIP/MM 负 Maker 费率（返佣），普通账户支付正费率，不存在跨所 Inverted 分层。在稳定币对或高流动性永续等窄点差、接近“加密版价位受限”的币对上，顶级做市商同时享有费率优势与速度优势，普通账户的被动挂单结构性处于队列尾部与逆向选择劣势：温和流先被队首吃掉，轮到队尾成交时往往已是毒性扫盘。普通账户无法像美股那样通过“付费挂 Inverted”直接购买跨场所优先权，只能依赖费率档位、速度、库存与微结构信号或改走 Block RFQ。

---

## 5. 失效边界、陷阱与反面证据

1. **在非价位受限的宽点差股票上滥用 Inverted**：若股票价差远大于 1 美分，做市商可直接改善报价插队，Inverted 的付费排队费换不到额外成交概率，反而净亏费率差。Inverted 优势只在 1 美分网格真正绑定、队列配给成为主要竞争维度时成立。
2. **只按名义价或返佣排序，忽略成交概率与逆向选择**：Maker-Taker 队尾看似拿返佣，但 $P_{\text{fill}}$ 极低，一旦成交常对应大单横扫整个档位，$\text{AS}$ 远超返佣；反之 Inverted 付费也可能在极端行情中被逆向选择吞没。正确排序对象是 $P_{\text{fill}} \times (\text{半价差} - \text{费率} - \text{AS})$，不是费率单项。
3. **误解 Display Price Sliding 的时间戳语义**：滑动展示期间订单在隐藏工作价与展示价之间切换，重定价或 NBO 撤走可能触发时间戳重置，导致原本的队列优先权丢失或隐藏工作价被意外击中。用 `S`/`M` 追求“既防锁盘又保队首”前，必须按目标场所规则回放重定价事件；强时间优先策略应使用 `R` 并本地重报。
4. **把原生冰山单当成“隐藏且优先”的免费午餐**：展示部优先于隐藏部，补单排到同价位展示队尾；固定手数与固定节奏会暴露母单指纹，诱发对手扫穿或在补单间隙抢先。原生冰山不能解决时间优先权损失，必须评估合成冰山的随机化与运维故障域（见 [EMS 卡](ems-parent-child-fsm-iceberg-and-crash-resumption.md)）。
5. **把 QII / D-Peg / P-Peg 当成无条件中点成交工具**：D-Peg 与 P-Peg 平时均退后（外侧）1 tick 驻留，且只有 D-Peg 裁量至中点、P-Peg 仅裁量至主报价 NBB/NBO；QII 只保护 D-Peg 与 P-Peg，在行情不稳定时收回裁量权导致成交率下降，且不改变 D-Limit 与 C-Peg 机制。紧急平仓或必须 100% 完单的策略不能依赖 QII 保护。
6. **外推 2027-11 之后的费率表与 Rule 611 状态**：截至 2026-12，30 mils 上限与 1 美分网格仍有效；2026-06 的 Rule 611 评估提案与未来 Inverted 费率表均未定稿。回测与路由规则若硬编码 10 mils 或半美分网格而不留规则开关，会在合规日前后产生系统性错价。
7. **默认加密 CEX 与美股订单语义一致**：加密无 NBBO 与跨所锁盘禁令，`GTX` 直接拒单、原生冰山费率与最小展示量各所不同，VIP 负 Maker Rebate 也不是跨所 Inverted 分层。把美股的 `S`/`M`、`R`、`MaxFloor` 行为直接套用到 Binance/OKX/Bybit 会得到错误的成交概率与 TCA。

---

## 关联卡片

- [美股订单路由、Wholesaler 内部化与 PFOF](us-equity-order-routing-pfof-and-internalization.md)
- [跨场所智能订单路由（SOR）：费率修正合并簿、延迟均衡化与抵押品影子成本路由](multi-venue-sor-latency-equalization-and-collateral-routing.md)
- [延迟套利竞赛与市场设计：CLOB 结构性租金、租金测度与批次拍卖 / Speed Bump / D-Limit 响应谱](latency-arbitrage-races-and-market-design.md)
- [限价订单簿 LOB 机制、队列优先规则与微价格 Microprice](lob-queue-priority-and-microprice.md)
- [高频回测中的概率队列位置与双边延迟建模](queue-position-and-latency-modeling.md)
- [执行引擎（EMS）母子单状态机、原生与合成冰山单及崩溃断点续传](ems-parent-child-fsm-iceberg-and-crash-resumption.md)
- [CEX 交易费率优化与交易对选择策略](cex-fees-and-symbol-selection.md)
- [暗池（ATS）与加密 Block RFQ 微结构：中点撮合、Ping 探测防御与逆向选择博弈](dark-pools-ats-pinging-and-crypto-rfq-adverse-selection.md)
- [自成交预防（STP/SMP）与洗售合规](self-trade-prevention-stp-smp-and-wash-trade-compliance.md)
