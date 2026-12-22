---
id: bt-vectorbt-simulation-assumptions
title: "VectorBT 模拟内核假设与 Commons Clause 边界：同 bar 收盘撮合、现金复用与拒单码"
domain: 03-backtesting-validation
subdomain: engine-realism
kind: pitfall
markets: [equities, crypto-spot, crypto-perp, futures, multi-asset]
tags: [vectorbt, vectorized, simulation-assumptions, fill-realism, lookahead, cash-sharing, commons-clause, backtesting]
evidence: practitioner
sources:
  - "polakowo/vectorbt Issue #947 (2026-12-13, open): required_return is read as an annual rate by omega_ratio but as a per-period rate by sortino_ratio, https://github.com/polakowo/vectorbt/issues/947（2026-12-22 读 issue 核验）"
  - "polakowo/vectorbt Issue #934 (2026-12-01, open): Drawdown ignores a loss in the first period, https://github.com/polakowo/vectorbt/issues/934（2026-12-22 读 issue 核验）"
  - "polakowo/vectorbt (Apache-2.0 + Commons Clause v1.0, 10.1k★; `gh api` 源码审计 `vectorbt/portfolio/nb.py::{simulate_from_orders_nb, replace_inf_price_nb, execute_order_nb, process_order_nb}`、`base.py::from_orders/from_signals` 文档串、`LICENSE.md`、`README.md:63-68, 211-215`，2026-12-10)"
updated: 2026-12-22
summary: "VectorBT 开源版默认以当根收盘价成交、同 bar 卖出款在同一循环内被买单复用、PartialFill 是拒单而非成交且无成交量约束；它只适合做快速排雷层，且 Apache-2.0 + Commons Clause 禁止转售与托管服务。"
---

# VectorBT 模拟内核假设与 Commons Clause 边界：同 bar 收盘撮合、现金复用与拒单码

> **核心判断**：VectorBT 的速度来自"**把订单当成每根 bar 最多一拍的数组，而不是挂单队列**"。`simulate_from_orders_nb` 默认用当根收盘价成交、同 bar 内卖出所得在同一个 `for` 循环里立刻被后续买单复用、`PartialFill` 是拒单码而不是部分成交、全程没有成交量与排队约束——这四条假设使它成为极佳的**参数高原快速排雷层**，却也是把普通策略秒变圣杯的放大器。此外其许可为 **Apache-2.0 + Commons Clause v1.0**，内部自用可以，收费产品或托管服务不合规；限价单、杠杆、合约乘数与并行化都是 PRO 版功能。

---

## 1. 许可边界：Apache-2.0 + Commons Clause v1.0

| 维度 | 事实 | 对使用者的含义 |
| :--- | :--- | :--- |
| **许可证** | `LICENSE.md` 为 Apache-2.0 附加 Commons Clause v1.0，禁止 "Sell the Software"；GitHub API 因附加条款显示 `NOASSERTION` | 内部研究、开源策略、非收费工具没问题；把 vectorbt 打进收费 SaaS / 托管回测服务 / 付费信号产品需另行取得授权 |
| **OSS 与 PRO 的切分** | `README.md:63-68, 211-215` 自述为 VectorBT PRO 的 community edition；**限价单、杠杆、合约乘数、并行化、组合优化归 PRO** | 开源版只有市价语义，表达不了挂单排队、保证金借贷与期货乘数；需要这些就只能换引擎或付费 |
| **维护状态** | v1.2.2（2026-11-28）仍在发布，仓库创建于 2017-11 | 不是弃坑项目，但 API 与 PRO 持续分化，升级需锁版本 |

---

## 2. 撮合内核默认假设（`nb.py::simulate_from_orders_nb` 实读）

```text
for group in groups:                      # cash_sharing 的分组
    cash_now = free_cash_now = init_cash[group]
    for i in range(n_bars):               # 逐 bar
        解析 order price:  +inf → close[i]   -inf → close[i-1]   (i==0 且 -inf → NaN)
        解析 val price:    +inf → 订单价     -inf → close[i-1]   (ffill_val_price 沿用上一有效值)
        if cash_sharing and auto_call_seq:  # 按订单价值动态排序，卖出优先
            insert_argsort_nb(approx_order_value_nb(...), call_seq[i, ...])
        for k in range(group_len):        # 逐标的（按 call_seq 重排后的顺序）
            order → process_order_nb → execute_order_nb → 新 cash / position / free_cash 立即回写
```

| 假设 | 源码事实 | 对回测结论的影响 |
| :--- | :--- | :--- |
| **默认成交价 = 当根收盘** | `price=np.inf` 时 `_price = close[i]`（注释 "upper bound is close"）；`price=-np.inf` 时取 `close[i-1]`（"lower bound is prev close"）；首根 bar 无前收盘则置 `NaN`，订单以 `Ignored / PriceNaN` 落地 | 信号在 bar 收盘计算、又按同一收盘价成交，等于假设自己能在收盘瞬间以收盘价足额成交；对日内反转、动量类信号系统性乐观，必须显式 `shift(1)` 信号或把 `price` 设为下一根开盘 |
| **估值价与成交价分离** | `val_price=+inf` 取订单价，`-inf` 取前收盘，`ffill_val_price=True` 时沿用上一有效估值 | 仓位市值按"订单价"估值会让同 bar 买卖的 PnL 看起来像零摩擦；核对 `value` 曲线时须确认估值价来源 |
| **同 bar 现金复用** | `cash_now` / `free_cash_now` 是 group 级标量，每笔 `process_order_nb` 返回后立即回写，下一个 `k` 直接读到新值 | 同一根 bar 内卖 A 的钱立刻能买 B，隐含"同步撮合、零结算延迟"；实盘 T+1 / 资金在途会让等权再平衡的买入端系统性不足 |
| **`call_seq='auto'` 卖出优先** | `auto_call_seq=True` 时按 `approx_order_value_nb` 估算订单价值并 `insert_argsort_nb` 排序，注释 "selling comes first to release funds early"；要求 `call_seq` 初值为 `CallSeqType.Default` | 排序后 `size_type=Percent` 的订单相互依赖，前一笔成交改变现金池后一笔的基数；同一组信号换个 `call_seq` 结果会变，参数扫描时须固定 |
| **`lock_cash` 走 `free_cash`** | `execute_order_nb` 从 `state.free_cash` 起算，`lock_cash=True` 时锁定金额从 `free_cash` 扣减 | 回测里"冻结保证金"只是账面扣减，不代表交易所真实冻结与解冻时序 |
| **无成交量 / 排队约束** | 全函数签名无 `volume` 参数，订单大小只受 `max_size`、`cash_sharing` 现金与 `min_size / size_granularity` 约束 | 小币种、低流动性合约的任意大单都能一次性足额成交，容量与冲击成本须在 vectorbt 之外另算 |

**同 bar 成交错位示意**：

```text
bar i   : 信号在 close[i] 计算完毕 ──► vectorbt 默认以 close[i] 成交（假设零延迟、零冲击）
bar i+1 : 实盘最早只能在 open[i+1] 成交，且要付隔夜跳空与开盘价差
```

这个错位对日内均值回归信号（在 bar i 低点买入、bar i 收盘已反弹）会凭空制造正收益；对突破追涨信号则会低估真实买入价。两种偏差方向相反，但都与"同 bar 收盘成交"假设直接相关。

---

## 3. `from_orders` / `from_signals` 关键参数默认值（签名实读）

| 参数 | 默认值 | 含义与陷阱 |
| :--- | :--- | :--- |
| `price` | `np.inf` | 解析为 `close[i]`（见上表）；想用开盘价须显式传 `price=open` |
| `size_type` | `SizeType.Amount` | 默认按股数 / 币数下单；`SizeType.Percent` 在 `call_seq='auto'` 下相互依赖 |
| `direction` | `Direction.Both` | 同时允许买与卖；只做多或只做空须显式传 `direction` |
| `fees` / `fixed_fees` / `slippage` | `0.0` / `0.0` / `0.0` | **默认零摩擦**，不改则所有成本分析无效 |
| `min_size` / `max_size` / `size_granularity` | `0.0` / `np.inf` / `np.nan` | 无最小下单量、无上限、无精度约束；实盘的最小名义额与 tick 粒度要自己填 |
| `reject_prob` | `0.0` | 大于 0 时按 `np.random.uniform(0, 1) < reject_prob` 随机拒单（`RandomEvent`），只模拟限流不模拟排队 |
| `lock_cash` | `False` | 开启后锁定金额走 `free_cash`，仅账面扣减 |
| `allow_partial` | `True` | 关闭后现金不足整单以 `PartialFill` 拒绝；开启时也只是"缩到可用范围"，不是按盘口深度部分成交 |
| `raise_reject` | `False` | 拒单静默写入 `order_records`，不抛异常；不看 `status` 列就会把拒单当成交 |
| `val_price` | `np.inf` | 估值价默认跟随订单价，`ffill_val_price=True` 沿用上一有效值 |
| `cash_sharing` / `group_by` | 底层 `cash_sharing = is_grouped_nb(group_lens)` | 分组即共享现金；`base.py::from_orders` 文档要求 "use the same timestamp for all order prices in the group with cash sharing" |
| `call_seq` | 文档推荐 `'auto'` | `call_seq='auto'` 先卖后买释放现金；底层 `build_call_seq_nb` 支持 Default / Reversed / Random / Auto 四种顺序 |

---

## 4. 拒单码语义：`PartialFill` 是拒单，不是部分成交

`execute_order_nb` 与 `process_order_nb` 处理的 `OrderStatusInfo` 包括 `NoCashLong`、`NoOpenPosition`、`MaxSizeExceeded`、`CantCoverFees`、`MinSizeNotReached`、`PartialFill`、`RandomEvent`，另有 `Ignored` 类的 `SizeNaN / PriceNaN / ValueNaN / ValPriceNaN` 与 `Rejected / ValueZeroNeg`。

- **`PartialFill`**：源码把 `allow_partial` 透传给买卖撮合辅助函数，`PartialFill` 作为 `OrderStatusInfo` 在 `process_order_nb` 中按拒单记录——它表示"现金不够全额、又不允许缩量，整单作废"，**不是**按盘口深度成交了一部分。无论 `allow_partial` 取何值，都只是"要么缩、要么拒"，与实盘的部分成交是两回事。
- **`RandomEvent`**：`reject_prob > 0` 时 `np.random.uniform(0, 1) < reject_prob` 直接拒单，是唯一的随机拒单来源，可用于模拟交易所限流，但不模拟排队。
- **`CantCoverFees` / `MinSizeNotReached`**：手续费与最小下单量的硬门槛，对应实盘的最小名义额；vectorbt 不会像交易所那样先四舍五入再部分成交。
- **读日志的正确姿势**：`order_records` 的 `status / status_info` 两列才是成交真相，`size > 0` 不代表成交；统计换手率、持仓时长前先过滤 `Ignored` 与 `Rejected`。

---

## 5. `from_signals` 的止损优先级与信号时点

- **止损优先**：`base.py::from_signals` 文档明确 "Stop signal has priority … within the same bar"，同一根 bar 同时触发止损与入场信号时止损先算；这与 Passivbot 等回测器"同根先止盈后入场"是同一类乐观路径假设。
- **信号时点**：文档自述 "signaling logic happens at the very end of the bar … otherwise … look-ahead bias"，即引擎假设信号在收盘后才可知，但成交仍默认用当根收盘价，二者之间的不一致由用户用 `shift` 或 `price` 参数弥补。
- **`+inf → close`、`-inf → prev_close`**（`nb.py::replace_inf_price_nb`）：这是布尔信号转订单时的价格解析规则，也是"默认收盘成交"的根源；想用开盘价成交必须自己传 `price=open`，引擎不会替你后移。

---

## 6. 诊断信号：在已有结果里发现这些假设

1. **首笔成交 bar 与信号 bar 是否相同**：取 `order_records` 最早一行的索引，与信号数组第一个 `True` 的索引比较；相等即存在同 bar 成交。
2. **`price` 列是否等于 `close` 同行**：若 `order_records['price'] == close[i]` 对所有记录成立，说明用的是默认收盘撮合，而非真实的下一根开盘。
3. **`status_info.value_counts()`**：`Ignored` / `Rejected` 占比高说明大量订单根本没成交，换手率与持仓统计须重算；`PartialFill` 出现即代表策略在高杠杆边界频繁撞现金墙。
4. **`cash_sharing=False` 对照跑**：等权再平衡在关闭现金共享后若净值大幅下降，说明原结果依赖同 bar 卖买复用，实盘会被结算延迟打回原形。
5. **零费用基线**：默认 `fees=slippage=0`，若结果对高频信号异常友好，先填真实费率再下结论。

---

## 7. 把 VectorBT 安全地用作快速筛选层的检查清单

- [ ] **信号后移一根**：信号数组 `shift(1)` 或把成交 `price` 显式设为下一根 `open`，并在日志里确认首笔成交 bar 晚于信号 bar。
- [ ] **固定 `call_seq`**：参数扫描全程用同一 `call_seq`（默认或 auto），不要在一组实验里混用，否则同 bar 现金复用顺序会变成隐藏参数。
- [ ] **关掉同 bar 现金复用做敏感性**：把 `cash_sharing=False` 或拆成两次调用（先卖后买）对比，若净值差异显著说明策略依赖同步撮合。
- [ ] **显式声明费用、滑点、最小下单量**：`fees` / `fixed_fees` / `slippage` / `min_size` 全部按交易所真实值填，并用 `allow_partial=False` 看拒单率。
- [ ] **容量与冲击另算**：vectorbt 不读 volume，任何大额定投、小币种策略必须在事件驱动引擎里用盘口深度复核。
- [ ] **通过后再进事件驱动引擎**：按[双引擎对账卡](event-driven-vs-vectorized.md)做零摩擦基线对齐，vectorbt 结果只作方向性参考。

---

## 失效方式与常见陷阱

- **把 `PartialFill` 当部分成交**：看到订单记录里 `PartialFill` 以为成交了一部分，实际上仓位没变，后续 `Position` 曲线与真实意图脱节。
- **`call_seq='auto'` 下的 `SizeType.Percent` 互相踩踏**：订单价值按估算排序，前一笔成交后后一笔的百分比基数已变，同一信号在不同标的顺序下得到不同权重。
- **同 bar 卖买复用掩盖资金在途**：再平衡策略在 vectorbt 里永远"卖完就能买"，实盘 T+1 或结算延迟会让买入端欠配，排查方法见[实盘与回测偏差排查手册](live-backtest-discrepancy-debugging.md)。
- **默认零摩擦被遗忘**：`fees / fixed_fees / slippage` 默认全为 0，高频信号的"高夏普"往往只是没扣成本；先用真实费率重跑再谈参数。
- **许可误判**：看到 GitHub 显示 Apache-2.0 就以为可以嵌进付费 SaaS，Commons Clause 的 "Sell the Software" 禁令在 `LICENSE.md` 里，不在 API 的 license 字段里。
- **审计范围边界**：`rust/` 目录未读；`base.py` 只读文档串，未逐行核对 Python 层对 `nb.py` 默认参数的包装；`allow_partial` 在撮合辅助函数内的缩量公式未读；PRO 版功能边界只依据 README 自述。

---

## 8. 2026-12 新缺陷：#947 与 #934

- **#947（2026-12-13，open）**：`required_return` 被 `omega_ratio_1d_nb` 当作**年化率**（`(1 + required_return) ** (1 / ann_factor) - 1`），被 `sortino_ratio_1d_nb` / `downside_risk_1d_nb` 当作**单期率**直接相减；同一个 `Portfolio.stats` 传入 `settings` 的 `required_return` 会给出矛盾结果。例：364 个日收益交替 −1.5% / +2%、`year_freq='365D'`、`required_return=0.08` 时 Omega 1.301 而 Sortino −18.636（正确 Sortino 约 +4.066）。
- **#934（2026-12-01，open）**：`ReturnsAccessor.drawdown()` / `max_drawdown()` 从首个累计值（已含首期收益）开始记峰，首期亏损被忽略：`[-0.5, 0.1, 0.1]` 的 `drawdown()` 全为 0、`max_drawdown()` 为 0，而 `total()` 为 −0.395；issue 报告 230/800 组随机序列与 `quantstats` / `empyrical` 不一致。

## 关联卡片

- [向量化回测 vs 事件驱动回测与双引擎对账](event-driven-vs-vectorized.md)
- [回测引擎真实度 6 大通用失真陷阱与网格 / DCA 专属幻觉修复准则](backtest-engine-realism-pitfalls.md)
- [实盘与回测偏差的系统排查手册](live-backtest-discrepancy-debugging.md)
- [GitHub 量化交易高含金量开源生态全景与选型指南](../06-research-systems/open-source-quant-projects-landscape.md)
- [LEAN 引擎架构评析：五阶段 Algorithm Framework、撮合模型分层与自托管摩擦](../06-research-systems/lean-engine-architecture.md)
- [Passivbot 架构审计：Rust 核心 DCA 机器人、动态间距、unstuck 认亏与回测真实度边界](../06-research-systems/passivbot-architecture.md)
