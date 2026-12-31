---
id: exec-markout-and-adverse-selection-audit
title: "Markout 曲线与逆向选择实证审计：做市商与限价执行的生死诊断"
domain: 04-execution-microstructure
subdomain: market-making
kind: concept
markets: [crypto-perp, crypto-spot, equities, futures]
tags: [markout, adverse-selection, market-making, toxic-flow, asof-join, tca, passive-execution]
evidence: empirical
sources:
  - "DaruFinance/crypto-adverse-selection — Quoting the Touch Does Not Pay Its Adverse Selection (Binance, Bybit, Hyperliquid empirical replication)"
  - "Cartea, Á., Jaimungal, S., & Penalva, J. (2015), Algorithmic and High-Frequency Trading, Cambridge University Press"
  - "Oxford-Man Institute Empirical Studies on Passive Fill Probability vs. Post-Fill Returns in Perpetual Swaps"
  - "QuestDB & ClickHouse Post-Trade Markout ASOF JOIN Engineering Patterns"
  - "External Public On-Chain Perp DEX Market-Making Ledger Observation (Anonymized, 4.5-day / 6,200+ fills sample)"
updated: 2026-12-21
summary: "Markout 曲线把被动成交拆解为半价差捕获、返佣与成交后逆向漂移；加密永续实证表明裸挂盘口买一/卖一 10 秒净 Markout 普遍为负，靠静态吃价差无法生存。"
---

# Markout 曲线与逆向选择实证审计：做市商与限价执行的生死诊断

> **核心判断**：专业高频做市与执行团队判断策略生死的头号指标不是胜率、也不是净值曲线，而是 **多时间窗口 Markout 曲线**。实证研究表明，在主流加密永续盘口裸挂买一/卖一（Quoting the Touch），成交后 10 秒的净 Markout 普遍为负（`-0.4 ~ -1.0 bps`）——**半价差天然会被逆向选择吃光，被动限价单离开返佣或短窗防毒流信号几乎必然失血**。

---

## 1. 精确定义与盈亏分解方程

当一笔买单或卖单在时刻 $t_0$ 以成交价 $P_{\text{fill}}$ 成交后，追踪未来多个离散时间窗口 $\Delta t \in \{100\text{ms}, 500\text{ms}, 1\text{s}, 5\text{s}, 10\text{s}, 60\text{s}\}$ 的中间价 $P_{\text{mid}}(t_0 + \Delta t)$，定义方向对齐的 **Markout（成交后漂移）** 为：

$$\text{MO}(\Delta t) = s \cdot \frac{P_{\text{mid}}(t_0 + \Delta t) - P_{\text{fill}}}{P_{\text{fill}}}, \qquad s = \begin{cases} +1 & \text{买入成交} \\ -1 & \text{卖出成交} \end{cases}$$

由此可将单笔被动成交的净收益（统一以成交价 $P_{\text{fill}}$ 为分母）精确拆解为三项：

$$\text{MO}(\Delta t) = \underbrace{s \cdot \frac{P_{\text{mid}}(t_0) - P_{\text{fill}}}{P_{\text{fill}}}}_{\text{成交瞬间价差捕获（贴 BBO 时约等于半价差）}} - \underbrace{s \cdot \frac{P_{\text{mid}}(t_0) - P_{\text{mid}}(t_0 + \Delta t)}{P_{\text{fill}}}}_{\text{逆向选择漂移 }\text{AS}_{\text{fill}}(\Delta t)}, \qquad \text{PnL}_{\text{net}}(\Delta t) = \text{MO}(\Delta t) + r_{\text{maker}}$$

注意三点口径约束：(1) 仅当两项共享同一分母 $P_{\text{fill}}$（或金额口径）时分解恒等式才严格成立，不可把以 $P_{\text{mid}}(t_0)$ 为分母的 $\text{AS}_{\text{mid}}$ 与以 $P_{\text{fill}}$ 为分母的 $\text{MO}$ 直接相加减；(2) 首项仅在恰好按当时买一/卖一成交时等于名义半价差，深档位挂单或价内成交时偏离半价差；(3) 须额外叠加入场 Maker 返佣或手续费 $r_{\text{maker}}$ 才是净收益。

> **与已实现价差的代数等价**：站在被动流动性提供方视角（$s = -D_t$，$D_t$ 为主动方方向），金额口径的做市方 Markout 严格等于半个已实现价差：$\frac{1}{2}\text{RS}(\Delta) = (-D_t)(M_{t+\Delta} - P_{\text{fill}}) = \text{Markout}_{\text{maker}}(\Delta)$（$M$ 即上式的 $P_{\text{mid}}$）；因此 Rule 605 披露的 Realized Spread 与自建 Markout 审计可互相校验，推导见 [TCA 卡](slippage-decomposition-tca.md)。

---

## 2. 四种典型 Markout 曲线形态与诊断含义

把所有成交按 $\Delta t$ 求成交额加权均值，画出的曲线会直接暴露策略的真实病因：

| 曲线形态 | `0 -> 1s` 表现 | `1s -> 60s` 表现 | 真实病因与处方 |
| :--- | :--- | :--- | :--- |
| **健康做市曲线** | 略低于半价差（轻度逆向） | 快速走平并稳定在 `+0.3 ~ +1.0 bps` 之上 | 吃到了噪音流价差，仅需控库存与防尾部脉冲。 |
| **毒流收割曲线（悬崖下跌）** | 100ms–1s 内断崖跌破 0 | 持续走低且不反弹 | **被延迟套利/知情流反复打穿旧报价**；必须接入主场 Lead-Lag 公允价、降延迟或撤离该标的。 |
| **队列末位陷阱曲线** | 成交瞬间即亏，1–5s 持续下探 | 小幅均值回归但仍为负 | 排在队列后段，只在盘口被彻底砸穿时才轮到成交；应改写报价逻辑或优先抢新档位队头。 |
| **中低频 Alpha 有效曲线** | 初始因 Taker 吃单为负 | 10s–60s 以上稳步爬升翻正 | 具备真实方向 Alpha，但当前执行偏急；可引入 Maker 贴盘或拆单降低初始冲击。 |

---

## 3. 加密永续的硬核实证发现

对 Binance、Bybit、Hyperliquid 永续逐笔盘口与成交带的大规模复现研究（如开源基准 `DaruFinance/crypto-adverse-selection` 与牛津 Man Institute 永续做市实证）揭示了两条反直觉规律：

1. **裸挂买一/卖一的净 Markout 为负**：在不含返佣的情况下，静态贴盘口（BBO）被动成交在 10 秒窗口内的净 Markout 跨交易所普遍落在 **`-0.4 bps` 至 `-1.0 bps`** 区间。也就是说，表面上每笔赚了半个价差，实际上全被知情扫单方的后续顺势漂移吞没。
2. **成交概率与成交后收益高度负相关（逆向选择权衡）**：在主流永续盘口回放样本中，离盘口越近、越容易成交的挂单（尤其是排在厚队列末尾的被动单），成交后逆向漂移通常越差；挂在偏离盘口 1–2 档的保守单 Markout 往往改善，但成交率骤降且容易漏掉有利行情（具体弹性需按标的 tick 大小与队列深度分样本估计）。

---

## 4. 反直觉实证模式：「高胜率但毛亏」的链上做市账本解剖

> **样本口径声明**：以下数据来自**外部公开链上账本观测（严格脱敏单户样本，非跨周期普适均值）**——账户本金约 `$1k`、连续运行 4.5 天、`6,200+` 笔成交、名义成交额约 `$1.68M`、Maker 占比 `84%–99.8%`（运行于付费加速档：`0.4 bps` Maker / `2.8 bps` Taker）。该账本浓缩了小资金高频做市中最具欺骗性的三类逆向选择形态：

1. **「高胜率、负毛利」的典型毒流指纹**：该账户在 `BTC` 某段 `113` 笔成交样本中（`99.1%` Maker、中位持仓仅 `10s`），**平仓回合胜率高达 `75.6%`，但扣费前毛盈亏仍为负（`-0.21 bps`/成交额）**。病因正是典型的负偏态“小赚大亏”：绝大多数噪音流成交只赚取微薄半价差，而不到四分之一被知情脉冲打穿的逆向成交，在 10 秒内造成的单笔亏损足以吞噬前面全部盈利——这直接证伪了“胜率高 = 报价健康”的直觉。
2. **品种毛利分化与付费加速档费率截断**：同一套做市逻辑在 `US100` / `QQQ` / `XAU` 等有外部传统主盘锚定、链上专业 MM 竞争相对较弱的品种上，能录得微弱正毛捕捉（约 `+0.21 ~ +0.40 bps`/成交额）；但在付费加速档 `0.4 bps`/边的 Maker 费率下，正毛利仍被手续费完全吃穿。能否盈利不仅取决于是否跑出正 Markout，更取决于毛捕捉能否跨过“换取快撤单所支付的费率地板”（详见 [Perp DEX 做市微结构](perp-dex-market-making-microstructure-and-fee-latency-tradeoff.md)）。
3. **Taker 尾部事故主导账本亏损**：整份账本中仅占约 `16%` 成交额的 Taker 强平/去库存操作，贡献了**全部毛亏与近六成手续费**（其中包含单小时 `SOL` 放量 `$134k` 的异常吃单事故）。在 Markout 与损益审计中，必须将**被动 Maker 账本**与**主动 Taker 应急去库存账本**物理拆离：否则一次失控的 Taker 强平循环或异常放量，会同时淹没策略在正常时段的真实报价质量与真正的风控死穴。

---

## 5. 工程落地：构建生产级 Markout 审计管道

1. **必须用原生主动成交标志，禁用启发式猜方向**：
   - 在加密与衍生品交易所中，务必记录交易所原生推送的 `is_buyer_maker` / 主动方字段；使用 Lee-Ready 或 Tick Rule 推断方向在高频波动期可能产生约 10%–25% 的符号误判（从业经验估计，未获原文献准确率数字核验；分类口径与误差结构见 [交易方向分类](../09-indicators-factors/trade-direction-classification-lee-ready-tick-bvc.md)），足以扭曲整条 Markout 曲线。
2. **用 `ASOF JOIN` 批量对齐多窗口中间价**：
   - 在 ClickHouse、QuestDB 或 DuckDB 中，用成交时间戳加上偏移量（如 `ts + INTERVAL 1 SECOND`）与 `mid_price` 流做向前 `ASOF JOIN`，避免 Python 循环逐笔查找导致千万级成交回溯卡死。
3. **按条件切片归因，而不是只看全局均值**：
   - 至少按**品种、挂单档位、排队耗时、挂单侧（开仓 vs 去库存平仓）、盘口毒性分位（VPIN / OBI 高低）与交易所主盘冲量**六个维度切片。往往 80% 的负 Markout 集中在 10% 的高毒性切片里，精准停挂这部分切片就能让策略扭亏为盈。

---

## 6. 工程状态机模式：亏损速率熔断 vs 累计回撤水位熔断

Markout 曲线的恶化往往先表现为持续的小幅负漂移，再演化为急性毒流。实盘护栏需要两种互补的熔断器：**亏损速率熔断（loss-velocity breaker）** 盯滚动窗口内的已实现亏损斜率，**累计回撤水位熔断（drawdown-level breaker）** 盯距高水位（HWM）的累计回撤水位。分层回撤与恢复路径的通用设计见 [分层回撤熔断机制 vs 净值曲线择时陷阱](../05-risk-portfolio/drawdown-circuit-breakers-and-exit.md)。

| 维度 | 亏损速率熔断 loss-velocity breaker | 累计回撤水位熔断 drawdown-level breaker |
| :--- | :--- | :--- |
| 触发量 | 滚动时间窗内已实现亏损 / 时间斜率（或窗口净亏损 ≤ 阈值） | 账户权益距 HWM 的回撤水位（$\text{Equity}/\text{HWM} - 1 \le -D$） |
| 捕捉对象 | 急性失血、毒流爆发、Markout 短窗断崖 | 累计生存红线、长期结构性亏损 |
| 主要盲区 | 低样本/低成交时噪声大，震荡行情易误触发 | 慢速持续失血可能长期不过阈值；HWM 虚高会扭曲水位 |
| 最小样本 / 时间窗下限 | 同时满足最小成交笔数 $N_{\min}$ 与最短时间窗 $T_{\min}$ 才评估斜率，低于下限不触发；无自身成交是常态，样本不足时弃权并保持当前状态 | 至少覆盖最小回合数或最短运行时间，避免首笔成交即触发 |
| 滞回与冷却 | 触发后进入冷却期 $T_{\text{cool}}$（降速或暂停挂新单）；触发阈值与解除阈值分离 | 触发降档后，回到阈值上方需先满足滞回带，不因单次反弹直接复位 |
| 显式恢复条件 | 冷却结束后，需至少一个不重叠的新窗口满足亏损速率回落阈值且样本量重新达标，才逐级恢复 | 需权益回升至滞回带上方并完成人工或自动核查，才解除降档；L3 红线的恢复必须人工授权 |

状态机实现要点（`NORMAL → REDUCE → HALT → COOLING → RAMP → NORMAL`）：

1. **先检查样本下限，再评估速率**：$N < N_{\min}$ 或 $\Delta T < T_{\min}$ 时返回“样本不足”而不是“安全”；冷却与恢复同样要求重新积累最小样本。
2. **第一触发者优先**：两类熔断并行评估、取更严格的状态；低成交时段由水位熔断兜底，急跌时段由速率熔断提前降速。
3. **禁止自动直跳回 NORMAL**：从 HALT 恢复必须经 COOLING 与显式恢复事件（重新达标的新窗口/人工确认），并记录带时间戳的状态迁移日志；进程重启不得重置状态。
4. **区分「无自身成交」与「数据断流」**：无自身成交（滚动窗口内成交笔数 $N=0$ 或样本不足）是常态，速率熔断应返回「样本不足/弃权」并保持当前状态，不能当作数据故障永久停挂；而行情心跳超时、盘口/中间价陈旧或权益/成交账本断流属于数据故障，走 fail-safe——标记未知、暂停新挂单并告警，恢复后按冷却与恢复条件回到正常，避免死锁在 HALT。
5. **快慢指标互补**：仅用已实现亏损会滞后于库存浮亏（亏损尚未平仓时速率熔断看不到），可加入 mark-to-mid 或短窗 Markout 作为快腿，与已实现亏损共同评估滚动斜率；快腿同样须按数据新鲜度校验，避免陈旧中间价触发假熔断。
6. **阈值按账户校准**：最小样本、窗口、冷却时长与阈值均由账户波动、成交量与风险预算标定，上面的符号只是工程骨架，不是普适常数。

---

## 7. 失效方式与常见陷阱

- **用本地慢盘口 `Mid-Price` 算 Markout 造成自欺**：在小所或链上 DEX 上，成交后 500ms 本地盘口还没来得及跟跌，表面看 Markout 为正；一旦对齐高流动性主场（如币安现货/永续）的同步中间价，才发现成交瞬间就已经亏了 2 bps。
- **忽略撤单失败（Cancel-Reject）的幸存偏差**：盘口剧烈跳动时，你发出撤单但因网络抖动被拒绝而被动成交的那批单子，往往贡献了全场最毒的负 Markout，必须在审计中单独标红归类。
- **只看短窗口不看持仓平仓窗口**：如果策略实际平均持仓 30 秒才平完库存，只优化 500ms Markout 而忽略 30s 漂移，依然会在慢趋势中持续流血。

---

## 关联卡片

- [高频回测中的概率队列位置与双边延迟建模（含 Taker 成交条件化逆向选择）](queue-position-and-latency-modeling.md)
- [Maker-First 被动限价执行与逆向选择控制](maker-first-and-adverse-selection.md)
- [个人小资金零费率高频做市：Lead-Lag 公允价、GLFT 偏斜、UFR 约束与容量边界](retail-zero-fee-market-making.md)
- [Perp DEX 做市微结构：费率/延迟二元权衡、防毒流排序与拥塞配额博弈](perp-dex-market-making-microstructure-and-fee-latency-tradeoff.md)
- [知情交易概率 PIN/VPIN 与订单流毒性预警](vpin-and-order-flow-toxicity.md)
- [跨市场领先-滞后（Lead-Lag）套利与防御](../02-strategies/market-microstructure/cross-venue-lead-lag-arbitrage.md)
- [滑点分解与交易成本分析（TCA）](slippage-decomposition-tca.md)
- [美股订单路由、Wholesaler 内部化与 PFOF：价格改善、Make-Take 利益冲突与 Rule 605 审计](us-equity-order-routing-pfof-and-internalization.md)
- [交易者三分法、零和对手方经济学与做市商价差分解（Harris 框架）](trader-taxonomy-zero-sum-and-dealer-spread-economics.md)
- [深度学习限价订单簿预测（DeepLOB / TLOB）与实盘落地边界](../06-research-systems/deep-lob-and-transformer-microstructure.md)
- [做市商侧 RFQ 定价引擎：五态删失 Hit-Ratio、赢家诅咒与聚合器晋升门控](rfq-dealer-pricing-engine-hit-ratio-and-winners-curse.md)
- [被动追价执行微结构与 Maker-to-Taker 最优切换](limit-chasing-and-maker-to-taker-optimal-switching.md)
- [PropAMM 主动池 LP 经济学：Metric 费用分成、Markout 毒性与策展人激励错配](metric-xyz-propamm-markout-lp-economics.md)
- [分层回撤熔断机制 vs 净值曲线择时陷阱](../05-risk-portfolio/drawdown-circuit-breakers-and-exit.md)
- [幽灵成交与执行模型失真：CME MBO 改价吃单事件序如何反转做市回测结论](../03-backtesting-validation/bt-phantom-fills-and-execution-model-bias.md)
