---
id: exec-maker-first-and-adverse-selection
title: "Maker-First 被动限价执行与逆向选择控制"
domain: 04-execution-microstructure
subdomain: execution
kind: concept
markets: [crypto-perp, crypto-spot, equities]
tags: [maker, taker, execution, slippage, adverse-selection, limit-order, microstructure]
evidence: practitioner
sources:
  - "Practitioner execution design notes (desensitized engineering heuristics; verify on target venue with paired taker baseline)"
  - "Glosten & Milgrom (1985), Bid, ask and transaction prices in a specialist market with heterogeneously informed traders, Journal of Financial Economics 14(1):71–100, https://doi.org/10.1016/0304-405X(85)90044-3"
  - "Avellaneda & Stoikov (2008), High-frequency trading in a limit order book, Quantitative Finance 8(3):217–224, https://doi.org/10.1080/14697680701381228"
  - "Moallemi & Yuan (2017), A Model for Queue Position Valuation in a Limit Order Book, SSRN 2996221 (working paper；首发 2016-12，修订 2017-06)"
  - "Cont, Stoikov & Talreja (2010), A stochastic model for order book dynamics（limit-order execution literature reference）"
updated: 2026-12-21
summary: "对中高换手策略，将开仓与计划止盈由市价 Taker 切换为受控的 Maker-First 被动限价，可通过降费与少跨价差改善净收益，但须对未成交机会成本与逆向选择做配对回放验证，且保护性止损严禁改被动单。"
---

# Maker-First 被动限价执行与逆向选择控制

> **核心判断**：执行降摩擦不新增信号参数、过拟合风险显著低于调参，但它**不是无条件的“确定性 Alpha”**——省下的 Maker/Taker 费率差必须大于**逆向选择漂移 + 踏空大趋势单的机会成本**。上线前必须在同一信号订单意图样本上与 Taker 基线做配对比较，且保护性止损严禁改为被动单。

---

## 1. 适用边界：哪些单能做 Maker，哪些绝对不能

| 订单类型 | 是否适合 Maker-First | 物理原因 |
| :--- | :---: | :--- |
| **常规开仓单 / 计划调仓单** | 强烈推荐 | 信号产生后有数秒至数十秒的价格缓冲窗口，可挂 BBO（买一/卖一）Post-Only 被动成交，超时再回退市价。 |
| **目标价分批止盈单** | 强烈推荐 | 提前挂在目标位等待行情触及，天然是流动性提供方，零显式跨价差成本且享 Maker 费率（部分交易对甚至 0 费率或返佣）。 |
| **定时/规则主动平仓** | 谨慎受控 | 可设较短超时与严格追价上限（`max_chase_bps`）；若单边急跌/急涨导致频繁追丢，反而不如直接市价。 |
| **保护性硬止损（`STOP_MARKET`）** | 严禁改被动单 | 止损的唯一目标是截断尾部破产风险。极端单边瀑布行情中被动限价单极易完全踏空不成交，酿成爆仓事故。 |

---

## 2. 核心设计参数与权衡

1. **挂单模式（Post-Only / GTX）**：确保绝不意外跨盘口吃单付 Taker 费；若因盘口瞬移被拒（would-cross reject），不得无视拒单状态直接追价，必须按最新 BBO 与风控上限重挂。
2. **重挂间隔（Reprice Interval）**：过短触发交易所频控且每次撤单重挂都会丢失原有队列位置；过长在行情启动时容易漏单。经验起点常设为数秒量级（如 `2s–5s`，具体取决于标的波动与交易所限频，须以目标交易所实测为准）。
3. **最大追价上限（Max Chase Cap）**：防止行情快速单边脱离时一路追高吃尽不利滑点；但上限设得过紧（如在反手平仓腿仅设 2–3 bps）会导致高频超时回退 Taker，反而放大滑点。
4. **总超时回退（Timeout Fallback）**：例如 `15s–30s` 未完全成交则撤单，并在确认撤单成功后以 IOC/市价补齐剩余仓位，保证状态机与策略信号不错拍。

---

## 3. 微观结构机制：知情流、库存与队列位置

Maker-First 的真实对手不是“盘口波动”，而是**条件成交后的不利价格漂移**。典型事件顺序是：策略发出订单意图 → 在 BBO 挂出被动单排队 → 等待期间知情交易者或短时 alpha 单到达 → 被动单被扫成交 → 成交后的价格朝不利于挂单方方向漂移。被动成交条件本身与后续不利漂移正相关，单看“费率省了多少 bps”会系统性高估收益。

- **知情交易与正价差（Glosten & Milgrom, 1985）**：当市场存在具有信息优势的知情交易者时，即使做市商风险中性且预期利润为零，买卖价差仍为正——价差是对逆向选择的补偿，而非单纯的摩擦成本。对本卡的直接含义是：被动挂单在“马上要被知情流打穿”时更容易成交，在“行情马上朝有利方向走”时反而飞走；因此必须用成交后的 markout/不利漂移衡量成交质量，而不是只统计成交率。
- **库存效应与保留价（Avellaneda & Stoikov, 2008）**：在库存风险模型下，保留价为 $r(s,q,t)=s-q\gamma\sigma^2(T-t)$，订单到达强度 $\lambda(\delta)=A e^{-k\delta}$，有限时域近似总价差为 $\gamma\sigma^2(T-t)+\frac{2}{\gamma}\ln(1+\frac{\gamma}{k})$。$q>0$ 时保留价低于中间价，双边报价整体下移以偏向卖出减仓。必须强调：这是**inventory effect（库存风险溢价）**，不是知情交易者逆向选择模型；逆向选择机制以 Glosten-Milgrom 为准。推导与做市偏斜细节见 [做市核心模型：Avellaneda-Stoikov 与 GLFT 库存偏斜报价](avellaneda-stoikov-and-glft-mm.md)，本卡不重复推导。
- **队列位置价值（Moallemi & Yuan, 2017，工作论文）**：在 FIFO 价格-时间优先规则下，队列位置价值包含两部分：静态成分是价差收益与逆向选择成本之差，逆向选择成本随队列位置变差或变后而上升；动态成分是前方同侧挂单被成交或撤单带来的“队位提升”期权价值。部分大 tick 股票中队列位置价值可与买卖价差同量级。该文为 SSRN 工作论文、非同行评审，且模型不适用于 pro-rata 市场；不得把大 tick 股票结论外推为加密小 tick 永续或 pro-rata 盘口的固定数值，也不应凭记忆补写闭式公式。在线校准与内部化带实现见 [做市引擎在线校准、队列价值与内部化带：强度拟合、改单迟滞与跨所对冲](mm-online-calibration-queue-value-and-internalization.md)。
- **对 Maker-First 的三点工程含义**：频繁改价重挂不仅重置队位、还把 Moallemi-Yuan 的队位提升期权价值主动扔掉；在快速单边行情中继续死等被动成交，等于用省下的手续费换取更高的知情成交概率；盘口规则必须先核实是 FIFO 还是 pro-rata，再决定重挂与撤单策略。

---

## 4. Maker vs Taker 盈亏平衡成交率

在**同一批信号订单意图**上比较：Taker 基线立即成交，Maker-First 先挂被动单、未成交再回退 Taker。以买入为例定义（单位均为 bps，收费为正、返佣为负）：

- $h=\text{spread}/2$：半价差；Taker 相对中间价多付 $h$，而 Maker 在买一成交等于省下 $2h$（相对卖一 Taker 基准）。
- $f_t$、$f_m$：Taker 与 Maker 单边费率。
- $A\ge 0$：成交时刻中间价 → 评估基准中间价的条件不利漂移（即 markout 卡的 $\text{AS}_{\text{fill}}$ 分量，$A=s\cdot[P_{\text{mid}}(t_0)-P_{\text{mid}}(t_0+\Delta t)]/P_{\text{fill}}$ 方向对齐为不利幅度，不含成交瞬间价差捕获；不能把含价差捕获的 markout 本身当作 $A$）。
- $C\ge 0$：Maker 超时未成交条件下的机会成本（踏空 favorable move、回退时更差价格与延迟损耗），按全部未成交意图计。
- $p$：同一意图样本上的**严格穿透成交率**（strict-through，只有真实成交才计 1，不用盘口触碰 optimistic touch）。

单笔成交相对 Taker 基线的毛节省减去逆向选择后为 $G=2h+f_t-f_m-A$，Maker-First 相对 Taker 的期望净优势为：

$$\Delta = pG - (1-p)C, \qquad p^* = \frac{C}{G+C}\quad (G>0,\ C\ge 0)$$

与 [被动追价执行微结构与 Maker-to-Taker 最优切换](limit-chasing-and-maker-to-taker-optimal-switching.md) 的记号等价：该卡 $s$ 对应此处 $2h+f_t-f_m$、$a$ 对应 $A$、$d$ 对应 $C$，即 $G=s-a,\ C=d$，故 $p^*=d/(s+d-a)$ 与本卡 $C/(G+C)$ 一致。

- 当 $G\le 0$ 时，$p$ 再高也无法优于 Taker；当 $C=0$ 时任意 $p>0$ 都值得挂单（但真实市场很少 $C=0$，且需防“只统计成交单”的选择偏差）。
- 盈亏平衡点为 $p^*=C/(G+C)$：观测到的严格穿透成交率必须高于 $p^*$ 才能上线；若 $p<p^*$，应扩大追价或回退 Taker；缩短超时仅在实测能同步降低 $C$ 或 $A$ 时采用。
- 算例：取 $\text{spread}=5$ bps（$h=2.5$）、$f_t=4.5$、$f_m=1.5$、$A=3$、$C=4$，则 $G=5$ bps、$p^*=4/(5+4)=44.44\%$；$p=60\%$ 时 $\Delta=+1.4$ bps，$p=40\%$ 时 $\Delta=-0.4$ bps。若逆向选择上升至 $A=5$ bps，则 $p^*$ 升至 $57.14\%$；$A=7$ bps 时 $G=1$ bps、$p^*=80\%$，说明毒流环境下被动成交率再高也未必划算。

---

## 5. Post-Only → ACK → 重挂 → 撤单在途 → 超时回退状态机

| 阶段 | 事件与动作 | 关键不变量 / 禁止动作 |
| :--- | :--- | :--- |
| **意图冻结与幂等键** | 生成确定性 `clientOrderId`（绑定 intent、方向、数量、attempt 编号），持久化意图快照 | 网络重试复用同一键，禁止每次重连生成新 ID 造成重复挂单 |
| **下单 Post-Only** | 以 Post-Only/GTX 挂 BBO；等待 ACK 或拒绝回报 | 收到 would-cross 拒绝后先确认无残余挂单，再按最新 BBO 重挂或回退，不能把 ACK 当成交 |
| **挂单等待** | 监听私有订单回报与成交回报，更新累计已成交量；跟踪撤单在途请求，区分撤单 ACK 与终态 | 部分成交时剩余量仍是唯一可操作数量；禁止在旧单未终结时再发同方向新单 |
| **重挂（Reprice）** | 行情移动或超时触发撤单；进入 `CANCEL_PENDING`（撤单在途），等待该请求对应订单的终态回报；设 `cancel_pending_timeout` 在途超时上界 | 撤单 ACK 仅表示请求被接受，不等于终态；必须等终态（`CANCELED`/`EXPIRED`）或查询确认后才能发新价格单；若期间发生部分成交，在撤单终态后按剩余量重挂；在途超时进入未知挂起并查询/重连对账，仍不得发新单 |
| **超时回退** | 总超时（如 `15s–30s`）到达且撤单终态确认后，对确认的剩余量发 IOC/市价单 | IOC 回报须区分全成、部分成交、拒单/过期：部分成交按已成交量扣减、残量按追价上限改挂或重试；拒单/过期不得当已平仓，残量保留并告警；若撤单状态未知，绝不能回退发新单，否则可能原单继续成交导致双倍仓位；禁止把保护性止损改被动单 |
| **终态与对账** | 成交/撤销/拒绝/过期后写终态；对账开放订单、成交与平均成本；按 attempt 统计拒单率、撤单在途时长与滑点 | 下单 ACK 与撤单 ACK 均不是终态；断线前状态为未知的单不许假设已撤，必须重连后查询/撤单；单笔意图全生命周期可审计 |

工程护栏：

- **撤单在途与断线恢复**：WS/REST 超时只代表“未知”，不代表“已撤”。断线重连后先按 `clientOrderId` 查询开放订单与近期成交并撤销孤儿挂单，再允许策略继续发单；若交易所支持 cancel-on-disconnect 可配置，但仍需本地对账兜底。
- **STP（自成交保护）**：如有反向仓位或旧挂单，按交易所支持的 STP 模式配置并验证撤单/回退路径不会造成自成交；IOC 回退前先确认无可能在盘口自撞的对手单。
- **保护性止损隔离**：`STOP_MARKET`/保护性止损走独立通道与独立状态机，Maker-First 的重挂、超时与撤单逻辑不得修改或延迟它；止盈与开仓可被动，止损必须保证尾部成交。
- **观测指标**：按 attempt 记录严格穿透成交率、须与策略持仓/改价周期对齐的 1s/5s/30s markout（记录 markout 的价差捕获 / $\text{AS}_{\text{fill}}$ 分解，令 $A$ 取 $\text{AS}_{\text{fill}}$ 分量）、超时回退率、撤单在途 P95 时长、拒单率与配对 Taker 基线净差值。

---

## 6. 配对评估方法与失效边界

- **常用概念澄清**：被动挂单在“行情马上要对你不利”时被知情流扫单成交，在“行情马上要大涨大赚”时飞走踏空——表面省了手续费，实则丢掉了最肥的盈利单。必须把已成交的逆向选择与未成交的机会成本同时计入。
- **同信号订单意图配对对照**：在同一批订单意图样本上同时评估 `Maker-First + 超时回退` 与 `全 Taker 基线`，把未成交/超时追价的机会成本全额计入净差额，不单独拿“成交的那部分省了几 bps”报喜。
- **Strict-Through 保守口径**：只有逐笔成交价真正穿过你的挂单价才算成交，绝不能按“盘口触碰即 100% 成交（Touch）”乐观估测；队列排位、冰山单与延迟都要靠保守穿透口径吸收。
- **按盈利分桶核查成交率**：重点检查大赢单（如收益 $\ge 3\%$ 的主升浪单）的 Maker 成交率与净节省 bps，确认没有因为省手续费而把大趋势单踏空。
- **队列深度压测**：模拟不同订单体量（如 1× / 5× / 10× 名义规模）在盘口排队时的成交衰减；核实目标市场是 FIFO 还是 pro-rata，pro-rata 下 Moallemi-Yuan 的 FIFO 队位结论不适用。
- **失效方式**：只看费率差忽略 $A$ 与 $C$；用 touched 代替 strict-through；用错误 horizon 测 markout；把部分成交当全量成交；重挂过频丢失队位期权价值；撤单在途未确认就回退造成双倍成交；把保护性止损改成被动限价；忽视 Maker 费率档位/返佣变化与交易所限频；用样本内挑选的成交子集宣称“稳定省费”。

---

## 7. 纯 stdlib Python 验算

复核盈亏平衡成交率、逆向选择敏感性，以及 Avellaneda-Stoikov 保留价的符号方向：

```python
import math
spread_bps, fee_taker, fee_maker = 5.0, 4.5, 1.5
h = spread_bps / 2.0
adverse, opp_cost = 3.0, 4.0
G = 2 * h + fee_taker - fee_maker - adverse
p_star = opp_cost / (G + opp_cost)
print(f"G={G:.2f}bps p_star={p_star:.4f}")
for p in (0.40, 0.4444, 0.60):
    print(f"p={p:.4f} delta={p * G - (1 - p) * opp_cost:+.4f}bps")
for a in (1.0, 3.0, 5.0, 7.0):
    g = 2 * h + fee_taker - fee_maker - a
    ps = opp_cost / (g + opp_cost) if g > 0 else None
    print(f"adverse={a:.1f} G={g:+.2f} p_star={None if ps is None else round(ps, 4)}")
s, q, gamma, sigma, T_minus_t, k = 100.0, 1.0, 0.1, 0.2, 1.0, 1.5
r = s - q * gamma * sigma * sigma * T_minus_t
spread_approx = gamma * sigma * sigma * T_minus_t + (2.0 / gamma) * math.log(1.0 + gamma / k)
print(f"reservation_price={r:.4f} (q>0 => r<s: {r < s}) spread_approx={spread_approx:.4f}")
```

输出：`G=5.00bps p_star=0.4444`；`p=0.4000 delta=-0.4000bps`、`p=0.4444 delta=-0.0004bps`、`p=0.6000 delta=+1.4000bps`；`adverse=1.0 G=+7.00 p_star=0.3636`、`adverse=3.0 G=+5.00 p_star=0.4444`、`adverse=5.0 G=+3.00 p_star=0.5714`、`adverse=7.0 G=+1.00 p_star=0.8`；`reservation_price=99.9960 (q>0 => r<s: True) spread_approx=1.2948`。上述 Maker/Taker 与逆向选择算例量纲为 bps；末两行 Avellaneda–Stoikov（A-S）输出为价格量纲（$s, r$ 为价格），不适用于 bps 口径；临界点处 $p^*$ 两侧净优势变号，与正文方向一致。

---

## 关联卡片

- [最优执行](algorithms-twap-vwap-almgren-chriss.md)
- [平台无关的量化策略 7 步研究流水线](../08-agent-workflows/quant-research-pipeline.md)
- [做市策略](avellaneda-stoikov-and-glft-mm.md)
- [限价订单簿 LOB 机制、队列优先规则与微价格 Microprice](lob-queue-priority-and-microprice.md)
- [知情交易概率 PIN/VPIN 与订单流毒性预警](vpin-and-order-flow-toxicity.md)
- [交易方向分类：Tick Rule、Lee-Ready 与 BVC](../09-indicators-factors/trade-direction-classification-lee-ready-tick-bvc.md)
- [美股订单路由、Wholesaler 内部化与 PFOF：价格改善、Make-Take 利益冲突与 Rule 605 审计](us-equity-order-routing-pfof-and-internalization.md)
- [回测引擎真实度 6 大失真陷阱](../03-backtesting-validation/backtest-engine-realism-pitfalls.md)
- [改策略前的交易亏损病因体检框架](../03-backtesting-validation/trade-loss-forensics.md)
- [Nefedov (2026) 消融与容量案例](../07-postmortems-cases/case-nefedov-2026-illusory-sharpe.md)
- [被动追价执行微结构与 Maker-to-Taker 最优切换](limit-chasing-and-maker-to-taker-optimal-switching.md)
- [幽灵成交与执行模型失真：CME MBO 改价吃单事件序如何反转做市回测结论](../03-backtesting-validation/bt-phantom-fills-and-execution-model-bias.md)
