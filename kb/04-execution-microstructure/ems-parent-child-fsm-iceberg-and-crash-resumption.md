---
id: exec-ems-parent-child-fsm-iceberg-and-crash-resumption
title: "执行引擎（EMS）母子单状态机、原生与合成冰山单及崩溃断点续传"
domain: 04-execution-microstructure
subdomain: execution
kind: architecture
evidence: practitioner
markets: [multi-asset, equities, futures, crypto-perp, crypto-spot]
tags: [ems, parent-child-orders, iceberg, execution-fsm, crash-recovery, adverse-selection]
sources:
  - "Van Kervel, V. & Menkveld, A. J. (2019), High-Frequency Trading around Large Institutional Orders, Journal of Finance, Vol. 74, Issue 3, pp. 1091–1137"
  - "nautechsystems/nautilus_trader (develop)：docs/concepts/execution/algorithms.md 与 docs/concepts/strategies.md —— ExecutionAlgorithm 描述母单到生成子单的架构与执行路由约束"
  - "CME Group Globex iLink 官方文档：Tag 1138 DisplayQty 只公开冰山的可见部分，储备量留在撮合引擎；补充切片获得新时间戳并排在同价队列尾部"
  - "NASDAQ Equity Rule 4703：Reserve Order 的补充切片排在已显示订单之后；Minimum Quantity（MinQty）属性阻止低于阈值的碎单 ping 成交"
  - "Binance Spot 官方 Exchange Filters：ICEBERG_PARTS 约束 CEIL(qty / icebergQty) <= limit，超出即拒单"
  - "Deribit 官方订单属性文档（Iceberg 与 Post-Only）：冰山可见切片在簿上按 maker 计费，被扫掉时立即成交的隐藏部分按 taker 计费"
  - "撤单重试次数、最小停留时间、追赶上限系数等具体数值为从业者经验区间，须按场所与时延实测校准"
updated: 2026-12-13
summary: "母单轨迹是连续函数，真实执行是离散异步报文；只有把数量守恒做成不变量、撤单未确认就不释放量、剩余量仅在终态归还，并叠加追赶封顶与恢复门禁，超额成交、追赶海啸与重启孤儿单才能在结构上被排除。"
---

# 执行引擎（EMS）母子单状态机、原生与合成冰山单及崩溃断点续传

> **核心判断**：TWAP/VWAP/AC 给出的是连续的时间-数量轨迹，而执行通路上只有离散的、可能失败的、回执异步的报文。二者之间的缝隙不是"实现细节"，而是 EMS 事故的唯一来源。工程上唯一有效的应对不是把轨迹算得更准，而是把**数量守恒写成不可违反的不变量**：撤单发出只把量搬到"待撤"桶而绝不归还给"未分配"桶，剩余量只在确认终态时才回到可再分配池，并把进程重启后的对账当作恢复门禁。做不到这三条，2 倍超额成交、断线后的追赶海啸和重启孤儿单就是必然事件而非意外。

| 维度 | 结论 |
| :--- | :--- |
| 轨迹与执行 | 连续轨迹 $q^{*}(t)$ 与离散报文之间的差距，只能靠状态机的守恒约束吸收，不能靠提高切片频率弥补 |
| 超额成交 | 撤单与成交在交易所侧并发；把"已发撤单"当作"已撤销"是导致 2 倍超额成交的最直接单点缺陷之一 |
| 可预测性泄露 | 固定切片尺寸 / 固定间隔 / 固定价格锚点的周期性本身就是母单信号，会被最快的对手识别并顺风交易 |
| 冰山单 | 原生冰山把隐藏量交给撮合引擎，代价是补充切片丢失队列位；客户端合成冰山能控节奏，代价是暴露在客户端故障面 |
| 崩溃恢复 | 恢复的入口不是"重算轨迹"，而是"先对账再决定能否继续"，守恒校验通过前不允许再生新子单 |
| 适合 | 自研或二次开发 EMS / 执行算法的工程团队；需要长期承载机构母单的系统 |
| 不适合 | 单笔即全量的手动交易；把"下单快"当作执行质量唯一指标的团队 |

---

## 1. 连续轨迹与离散执行之间的四条鸿沟

### 1.1 撤单-成交竞速与 2 倍超额成交

撤单请求与撮合在交易所内部并发执行，因此撤单回执可能是 `CancelReject`（已被成交或已进入撮合）、也可能只撤掉一部分。若 OMS 在**发出**撤单的瞬间就把该子单的剩余量视为"可以再分配"，同一份目标量就会被分配两次。

设父单目标 $Q_{\mathrm{target}} = 10$，当前一张 10 手子单全部在簿。系统决定重定价：发出撤单，同时立刻生成一张新的 10 手子单。若撤单被拒（原单仍在簿），场上同时存在 20 手，最坏成交 20 手 —— 相对目标的 2 倍超额。这不是概率极小的边界，而是"高频重定价 + 无守恒约束"下的稳态行为：重定价越频繁，命中竞速窗口的次数越多。

### 1.2 捕食性 HFT 的识别与顺风交易

Van Kervel 与 Menkveld 对大型机构母单的实证给出了两阶段图景：HFT 起初对机构流**逆风提供流动性**（lean against），随后从重复出现的同向子单中识别出持续性母单，转为**顺风交易**（trade with the wind），从而抬高机构的 implementation shortfall。

工程推论比学术结论更重要：泄露通道不是"信息被偷看"，而是**子单序列自身的统计规律**。固定切片尺寸、固定间隔、固定以盘口为锚的价格、固定的日内节律，构成一组极强的特征，让最快的对手能在几轮之后判定"这里有一个还没走完的母单"。因此随机化不是为了"看起来自然"，而是为了压低子单序列的可检测性（见第 4.2 节）。

### 1.3 断线或急涨后的追赶海啸

轨迹算法按"计划进度 vs 实际成交"计算落后量。断线数分钟或行情单边急动之后，落后量可能等于母单剩余量的绝大部分，一次性补足等价于向市场提交一张明示"我必须在现在成交"的市价单，把全部剩余冲击成本压进一个很短的窗口。追赶必须被**上限约束**，而不是被"目标进度"驱动（见第 3.3 节）。

### 1.4 崩溃重启的失忆与孤儿单

进程崩溃会丢失内存中的父单到子单的映射。重启后的两种天真反应都危险：怕漏单而按计划重发 → 与仍存活的子单叠加成超额；怕超额而完全不动 → 市场上残留无人管理的孤儿单，持仓与保护单脱钩。第三种最坏情形是重启后读到的是崩溃前的快照，把已成交的部分重新计入未成交量。

| 故障 | 触发条件 | 机制性后果 | 结构性防线 |
| :--- | :--- | :--- | :--- |
| 撤单-成交竞速 | 重定价频率高、RTT 与撮合同量级 | 同一份目标量被分配两次，2 倍超额成交 | 守恒不变量 + 待撤桶不归还数量 |
| 母单被识别 | 固定切片 / 固定间隔 / 固定锚点 | 对手顺风交易，实现差额扩大 | 有界随机化 + 节奏抖动 |
| 追赶海啸 | 断线恢复、行情跳空、成交量骤降 | 剩余冲击成本集中释放 | 追赶上限取多因子上界的最小值 |
| 重启失忆 | 进程崩溃、容器重启、部署切换 | 孤儿单、持仓与保护单脱钩、重复成交 | 预派发 WAL + 确定性 ID + 恢复门禁 |
| 停不下来 | 撤单被限频、场所拒单 | 超额敞口在"以为已撤"时继续扩大 | 终态唯一 + 撤单失败升级告警 |

---

## 2. 零超额成交的数量守恒不变量

生产级执行引擎（如 `NautilusTrader` 的 `ExecutionAlgorithm` 母子单架构）将母单目标量作为子单派发的总预算基线；以下用五个互斥桶将其形式化。

### 2.1 五个桶与恒等式

父单的每一份目标数量在任意时刻必须**恰好**落在一个桶里，且五个桶之和恒等于目标量：

$$Q_{\mathrm{filled}} + Q_{\mathrm{inflight}} + Q_{\mathrm{working}} + Q_{\mathrm{pend}} + Q_{\mathrm{unalloc}} = Q_{\mathrm{target}}$$

| 桶 | 语义 | 进入条件 | 离开条件 |
| :--- | :--- | :--- | :--- |
| `Q_filled` | 已确认成交（去重后累加；含双边减量型 STP 内部净额成交） | 收到带唯一 `trade_id` 的成交回执或双边减量型 STP 内部抵消 | 单调递增，**永不减少** |
| `Q_inflight` | 已发出、尚未获得 `NEW` / `ACCEPTED` 回执 | 报文出站且写入 WAL | 收到接受回执 → `Q_working`；收到拒绝 → `Q_unalloc` |
| `Q_working` | 确认在簿、可被撮合 | 收到接受回执 | 部分成交 → `Q_filled`；撤单发出 → `Q_pend` |
| `Q_pend` | 已发撤单、等待终态确认 | 撤单报文出站 | 撤单确认 / 已确认全部成交 → 终态；`CancelReject`（仍在簿）→ `Q_working`；（已全部成交）→ 补拉成交回报 → `Q_filled` |
| `Q_unalloc` | 尚未分配给任何子单 | 初值、确认终态释放、撤单类 STP 终态释放（经状态解除门禁） | 通过 Spawn Gate 生成新子单 |

恒等式的工程价值在于：它不是事后校验，而是**状态迁移的准入条件**。任何一次尝试让某个桶变动的迁移，都必须先证明恒等式仍成立；不可能成立的迁移在代码里应该根本写不出来。

### 2.2 数值自检（含竞速成交）

目标 10 手，首张子单部分成交 3 手后决定撤销：

| 步骤 | `Q_filled` | `Q_inflight` | `Q_working` | `Q_pend` | `Q_unalloc` | 合计 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 初始 | 0 | 0 | 0 | 0 | 10 | 10 |
| 派发子单 10 | 0 | 10 | 0 | 0 | 0 | 10 |
| 收到接受回执 | 0 | 0 | 10 | 0 | 0 | 10 |
| 部分成交 3 | 3 | 0 | 7 | 0 | 0 | 10 |
| 发出撤单 | 3 | 0 | 0 | 7 | 0 | 10 |
| 竞速再成交 2 | 5 | 0 | 0 | 5 | 0 | 10 |
| 撤单确认（剩 5 撤销） | 5 | 0 | 0 | 0 | 5 | 10 |
| 父单终态 | 5 | 0 | 0 | 0 | 5 | 10 |

`Q_target` 10、成交 5、撤销 5，三者闭合。注意第 5 行：撤单发出时 7 手从 `Q_working` 搬到 `Q_pend`，**没有**回到 `Q_unalloc`；若此处误归还，后续任何重定价都能把可分配量推到 10 以上，2 倍超额在结构上变得可表达。

### 2.3 终态释放红线与 `CancelReject` 处理

剩余量的归还条件必须是**确认终态**，且归还量必须用场所回报的原始量与累计成交量相减，而不是本地重算：

$$q_{c}^{\mathrm{release}} = q_{c}^{\mathrm{orig}} - q_{c}^{\mathrm{cum}},\qquad \text{仅在已确认终态时执行}$$

`CancelReject` 不是终态，它有三类常见语义：① 该单已全部成交（此时 $q_c^{\mathrm{cum}} = q_c^{\mathrm{orig}}$，释放量为 0，须补拉成交回报并将数量迁入 `Q_filled`）；② 该单仍在簿且因瞬态竞争可重试撤单（回到 `Q_working` 并受撤单重试上限约束，超限即升级告警）；③ 订单未知、早已终态或被限频拒绝（保持锁定并转查单对账，绝不盲目释放）。把 `CancelReject` 直接映射成"已撤销、归还数量"，是把守恒式打成不闭合的最常见单点缺陷。

**STP 阻止量必须按模式分流（严禁双释放与错误归还）**：

- **撤单类 STP**（`EXPIRE_TAKER` / `EXPIRE_MAKER` / `EXPIRE_BOTH`、`CancelMaker` / `CancelTaker`）：`preventedQuantity` **不得**在 STP 事件时单独归还一次再在终态按 $q_c^{\mathrm{orig}} - q_c^{\mathrm{cum}}$ 释放一次（例如原单 100、已成交 30、被阻止 40，双释放会放出 $40 + 70 = 110$ 击穿守恒）；正确做法是等待确认终态后**一次性**按 $q_c^{\mathrm{orig}} - q_c^{\mathrm{cum}}$ 归还 `Q_unalloc`，且后续重发必须通过对侧自有单终态或价格不再交叉的状态解除门禁并叠加有界退避。
- **双边减量/过户类 STP**（`DECREMENT` / `TRANSFER`、`STPD` / `dc`）：与[自成交预防（STP/SMP）与洗售合规](self-trade-prevention-stp-smp-and-wash-trade-compliance.md)一致，相撞量 $\Delta$ 已从买卖双边同步扣减，应直接计入 `Q_filled`（记为虚拟子账本内部净额成交），存活方按 `availableQty` 恒等式同步下调 `Q_working`，**绝不退回 `Q_unalloc`**（否则 maker 100 对 taker 60 减量后把 60 退回重派，会导致相对 100 目标最终卖出 160）。

### 2.4 成交幂等去重

重复的成交回报（重连重放、交易所重推、双通道订阅）会让 `Q_filled` 重复累加，直接破坏守恒。去重键必须取场所提供的三元组 `(symbol, order_id, trade_id)`，而不是 `(order_id, price, qty)` 这类会误合并同价同量碎单的软键。

### 2.5 Spawn Gate

新子单的生成不是由"计划进度"驱动，而是由一组合取不等式与状态门禁共同驱动：

$$q_{\mathrm{new}} \le \min\left(Q_{\mathrm{unalloc}},\ \gamma\, q_{\mathrm{slice}},\ \rho_{\mathrm{POV}}\, \hat{V}_{\text{slice}},\ \eta\, D\right)$$
$$Q_{\mathrm{inflight}} + Q_{\mathrm{working}} + q_{\mathrm{new}} \le \kappa\, q_{\mathrm{slice}},\qquad \sum_{\text{window}} q_{\mathrm{new}} \le \rho_{\mathrm{POV}}\, \hat{V}_{\text{window}}$$

其中 $\hat{V}_{\text{slice}}$ 为单个切片窗口的预期成交量、$D$ 为头档累计深度、$\gamma / \rho_{\mathrm{POV}} / \eta / \kappa$ 为经验参考系数。若最小可用量低于场所 `minQty` 或 `minNotional` 则跳过本次派发；若上笔子单因撤单类 STP 终止，还须先满足对侧自有单不再交叉的状态解除门禁与退避计数上限。数值示例：$Q_{\mathrm{unalloc}} = 4200$、$\gamma q_{\mathrm{slice}} = 3 \times 1000 = 3000$、$\rho_{\mathrm{POV}}\hat{V}_{\text{slice}} = 0.05 \times 40000 = 2000$、$\eta D = 0.10 \times 15000 = 1500$，取最小值得 $q_{\mathrm{new}} \le 1500$ —— 此时约束来自**深度**而不是剩余量。

第二式（在场并发门）同时计入 `Q_inflight + Q_working`：单飞（$\kappa = 1$）时只要场内已有 1 倍切片在途或在簿，就严禁继续叠加新子单；窗口累计 POV 约束则防止 $\kappa > 1$ 时多张并发子单叠加突破窗口参与率上限。

---

## 3. Chase-Limit 三重断路器

追价是必要能力（否则挂单永远落在已走开的盘口上），但追价必须同时被三个独立条件限制，任何一个缺失都会被单边行情或抖动放大。

### 3.1 有符号到达价滑点硬上限

设 $s = +1$ 为买、$s = -1$ 为卖，$P_{\mathrm{arr}}$ 为母单到达时参考价（arrival price），$p_c$ 为当前子单报价：

$$\frac{s\,(p_c - P_{\mathrm{arr}})}{P_{\mathrm{arr}}} \le \sigma_{\max}$$

符号自检：买入时 $p_c > P_{\mathrm{arr}}$ 给出正值（追高即不利），卖出时 $p_c < P_{\mathrm{arr}}$ 使 $(p_c - P_{\mathrm{arr}}) < 0$，乘以 $s = -1$ 后同样为正值（追杀即不利）。两种方向的不利偏移都被映到同一个正数轴上，因此一个上界就能同时约束两侧。

数值：$P_{\mathrm{arr}} = 100.00$、$\sigma_{\max} = 0.0025$（25 bps，经验参考）。买：$p_c = 100.20$ → $0.20/100 = 0.0020 \le 0.0025$ 放行；$p_c = 100.30$ → $0.0030 > 0.0025$ 拒绝并转被动。卖：$p_c = 99.78$ → $-0.0022 \times (-1) = 0.0022$ 放行；$p_c = 99.72$ → $0.0028$ 拒绝。

### 3.2 追价次数上限与最小停留时间

| 断路器 | 约束对象 | 缺了会怎样 | 经验参考 |
| :--- | :--- | :--- | :--- |
| 次数上限 $N_{\max}$ | 累计追价轮数 | 单边趋势里无限追价，滑点无上界 | 3–5 次 / 切片 |
| 最小停留 $\tau_{\mathrm{dwell}}$ | 两次追价的最小间隔 | 抖动行情里反复撤改，烧配额又丢队列位 | 200–500 ms |
| 滑点上限 $\sigma_{\max}$ | 相对到达价的偏离 | 追价把自身变成市价单 | 15–40 bps |

三者必须**同时**成立才允许重定价：次数到顶即放弃该子单的主动性、转为被动等量；停留时间不足则合并请求而不是排队撤销；滑点触顶则直接触发"转被动 + 告警"，而不是继续追。

### 3.3 三上界 + 剩余量追赶上限

断线恢复或进度大幅落后时，单切片补量必须取剩余量与三个独立市场/切片上界的最小值：

$$q_{\mathrm{catchup}} = \min\left(Q_{\mathrm{unalloc}},\ \gamma\, q_{\mathrm{slice}},\ \rho_{\mathrm{POV}}\, \hat{V}_{5\mathrm{min}}\cdot \frac{\Delta t_{\mathrm{slice}}}{5\ \mathrm{min}},\ \eta\, D\right)$$

追赶期用较长窗口估计 $\hat{V}_{5\mathrm{min}}$ 抑制瞬时成交量噪声，但**必须按单切片时长 $\Delta t_{\mathrm{slice}}$ 折算回单切片口径**（若直接把 5 分钟成交量代入 1 分钟切片，会在最危险的追赶期把参与率放宽 5 倍）。数值自检：$\hat{V}_{5\mathrm{min}} = 250{,}000$、$\Delta t_{\mathrm{slice}} = 60$ s、$\rho_{\mathrm{POV}} = 0.05$ → 折算后单切片 POV 上限为 $0.05 \times 250{,}000 \times (60/300) = 2{,}500$，与 $Q_{\mathrm{unalloc}} = 4{,}200$、$\gamma q_{\mathrm{slice}} = 3{,}000$、$\eta D = 1{,}500$ 取最小仍由深度绑定在 $1{,}500$。把追赶量直接绑定在"计划落后量"上而不设上限，是追赶海啸的标准成因。

---

## 4. 原生冰山单与客户端合成冰山单

### 4.1 五种典型实现的对比（仅收录一手文档可核对的规则）

| 实现 | 隐藏量存放位置 | 补充切片的队列位置 | 关键约束 / 费用含义 | 工程代价 |
| :--- | :--- | :--- | :--- | :--- |
| CME Globex（Tag 1138 `DisplayQty`） | 交易所撮合引擎 | 补充切片取得**新时间戳**，排在同价队列尾部 | 只公开 `DisplayQty`，储备量不可见 | 队列位反复丢失，实质是"每次补充都在排队尾重新开始" |
| NASDAQ（Rule 4703 Reserve） | 交易所 | 补充切片排在**已显示订单之后** | 另有 Minimum Quantity（`MinQty`）属性，阻止低于阈值的碎单 ping 成交 | 与 `MinQty` 组合时，可见量与最小成交量必须协调，否则长期不成交 |
| Binance Spot（`ICEBERG_PARTS` 过滤器） | 交易所 | 由场所规则决定 | $\lceil q / q_{\mathrm{iceberg}}\rceil \le \text{limit}$，超出即拒单 | 参数必须按 symbol 从 `exchangeInfo` 读取，不能写死 |
| Deribit 冰山 | 交易所 | 由场所规则决定 | 可见切片在簿上按 **maker** 计费；被扫掉时立即成交的隐藏部分按 **taker** 计费 | 同一张单可能同时产生 maker 与 taker 两笔费用，成本模型必须分段 |
| 客户端合成冰山 | 本地（客户端内存） | 由客户端自己决定（可重挂到队尾，也可不动） | 无场所侧约束；节奏完全可控 | 暴露在客户端故障面：崩溃即孤儿单，重启必须靠[对账](../06-research-systems/live-oms-reconciliation-and-recovery.md)收敛 |

三个必须记住的差异：

1. **原生冰山的"隐藏"是相对于市场，不是相对于撮合引擎**。隐藏量在引擎内部参与撮合，补充切片的队列位由场所规则决定，客户端无法优化。想要队列位就只能用小可见量 + 主动补充，代价是更多报文。
2. **费用口径可能在同一张单上分裂**。Deribit 的 maker/taker 分段意味着 TCA 不能按"订单级单一费率"记账，必须按成交片段记账，否则[交易成本分析](slippage-decomposition-tca.md)会系统性低估。
3. **合成冰山把隐藏量的管理权拿回本地，同时把故障域也拿回本地**。它换来的是节奏控制（可以不用固定补充量），付出的是进程崩溃后必须在簿上找回自己的单。

### 4.2 合成冰山的有界随机化

合成冰山的固有风险是**统计可检测性**：固定补充量 $u$、固定间隔 $v$ 会让可见切片序列呈现周期性，最快的对手可以用频谱或直方图识别出这是同一个母单（对应第 1.2 节的识别机制）。因此补充量与间隔都应该是**有界均匀随机**而非固定值：

$$u_k \sim \mathcal{U}\left[(1-\alpha)\bar{u},\ (1+\alpha)\bar{u}\right],\qquad v_k \sim \mathcal{U}\left[(1-\beta)\bar{v},\ (1+\beta)\bar{v}\right],\qquad 0 \le \alpha, \beta < 1$$

随机采样后的 $u_k$ 须再按场所 `stepSize` 向下取整并检验 $\ge \text{minQty}$。数值：$\bar{u} = 100$、$\alpha = 0.4$ → $u_k \in [60, 140]$；$\bar{v} = 2.0$ s、$\beta = 0.5$ → $v_k \in [1.0, 3.0]$ s。随机化只在**有界区间**内有效：界越宽，单次切片越难预测，但超大切片本身又成为新信号，且过宽的间隔会让执行进度不可控。这一组区间属于从业者经验参考，必须由实际母单规模与场所深度标定，不存在通用常数。

随机化必须显式排除两个陷阱：不能在同一价格档上用同一随机序列重复（否则序列本身成为指纹）；不能在随机化上叠加"目标进度补偿"（补偿项会把随机量拉回确定性的均值，随机化形同虚设）。

---

## 5. 崩溃重启的断点续传协议

### 5.1 七个步骤，顺序不可交换

1. **预派发 WAL 检查点**：报文出站**之前**先落盘（父单 ID、子单 ID、目标量、桶的当前值、代际号）。顺序颠倒意味着"发出去了但没记下来"，重启后这笔量变成既不在 `Q_inflight` 也不在 `Q_unalloc` 的幽灵量。
2. **确定性子单 ID**：`child_cloid` 由 `(parent_id, generation, sequence)` 确定性地派生，而不是随机生成。恢复时必须能重算出崩溃前所有可能已发出的 ID，否则查单无从下手。
3. **`RECOVERING` 屏障**：状态机进入恢复态，**禁止任何新子单生成**。这一步的作用是让"恢复中的系统"不能通过 Spawn Gate —— 因为此时的桶值全是可疑的。
4. **在簿订单与成交对账**：按重算出的 `child_cloid` 集合逐单查询，把实际存在与本地记录做双向差集；成交按 `(symbol, order_id, trade_id)` 幂等累加。
5. **`Q_inflight` 安全窗与 `Q_pend` 不可释放红线**：崩溃前处于 `Q_inflight` 且无回执的子单，在安全窗内（经验参考：数个 RTT 或明确查单超时）保持 `Q_inflight` 不变，查到在簿则迁 `Q_working`、查到终态则按终态释放、过窗仍查无此单才按"未接受"归还 `Q_unalloc` 并告警；而崩溃前处于 **`Q_pend`（已确认在簿后发撤）** 的子单若查不到确权终态，**必须保持待撤锁定并升级人工复核，绝不得因超时释放**。
6. **守恒校验与追赶门禁**：核对 $\sum = Q_{\mathrm{target}}$，并逐子单核对 `child_cloid` 对应的场所成交累计与 $Q_{\mathrm{filled}}$ 一致（仅在单租户独占账户或经由虚拟子账本归因时，才额外做账户级持仓比对）。任一不成立即转入 `HALTED` 告警，校验通过后才允许按第 3.3 节上限恢复执行。
7. **墓碑表（Tombstone）与硬截止时间**：因 `Q_inflight` 安全窗到期而释放的 `child_cloid` 必须写入墓碑表留档——若后续收到迟到成交回报，立即回冲扣减 `Q_unalloc`（必要时触发超额告警）以防止守恒永久失闭；在支持签名截止时间的场所（如 Hyperliquid `expiresAfter`，见[多交易所统一抽象层的语义泄露与能力矩阵架构](../06-research-systems/multi-venue-adapter-semantic-leaks-and-capability-matrix.md)），发单必带截止时间，从根源消灭"窗外迟到成交"。

### 5.2 父子单状态机（$\kappa = 1$ 单子单视图）

```mermaid
stateDiagram-v2
    [*] --> INIT
    INIT --> SPAWNING: 目标量锁定且守恒校验通过
    SPAWNING --> INFLIGHT_NEW: 报文出站并写入 WAL
    INFLIGHT_NEW --> WORKING: 收到接受回执
    INFLIGHT_NEW --> TERMINAL: 收到拒单回执且释放配额
    INFLIGHT_NEW --> PENDING_CANCEL: 超时转入保护性撤销
    WORKING --> WORKING: 部分成交累加 Q_filled
    WORKING --> PENDING_CANCEL: 撤单报文出站
    PENDING_CANCEL --> WORKING: CancelReject 且确认仍在簿
    PENDING_CANCEL --> TERMINAL: 撤单确认或补拉满额成交终态
    WORKING --> TERMINAL: 子单全部成交或 STP 终态
    TERMINAL --> SPAWNING: Q_unalloc 大于零且通过 Spawn Gate
    TERMINAL --> DONE: Q_unalloc 等于零
    SPAWNING --> PARENT_CANCELING: 用户撤母单 / 到期 / 风控暂停
    WORKING --> PARENT_CANCELING: 用户撤母单 / 到期 / 风控暂停
    PARENT_CANCELING --> DONE: 全部活跃子单终态确认
    WORKING --> RECOVERING: 进程重启或连接断线
    PENDING_CANCEL --> RECOVERING: 进程重启或连接断线
    INFLIGHT_NEW --> RECOVERING: 进程重启或连接断线
    RECOVERING --> WORKING: 对账确认仍在簿
    RECOVERING --> TERMINAL: 对账确认已终态
    RECOVERING --> SPAWNING: 守恒校验通过且追赶上限已设定
    RECOVERING --> DONE: 对账确认已满额完成或父单已过期终止
    RECOVERING --> HALTED: 守恒校验失败或 Q_pend 无法确权
    HALTED --> [*]
    DONE --> [*]
```

状态机有三条硬约束（$\kappa > 1$ 多子单并发时父单与各子单各自维护独立子状态机并共享五桶账本）：`RECOVERING` 没有直接回到 `INIT` 的边（否则重启等于重来）；`TERMINAL` 只能通过 `SPAWNING` 回到执行（数量必须重新过 Spawn Gate）；`DONE` 只允许在全部活跃子单已达终态时进入（含满额完成或经 `PARENT_CANCELING` 确认部分完成并输出精确剩余量报告）。

---

## 6. 工程陷阱与失效边界

1. **把"已发撤单"当"已撤销"**。这是导致 2 倍超额成交的最直接单点缺陷之一，也是最常见的自研缺陷。判据很简单：代码里是否存在某条路径，在不等待任何场所回执的前提下把数量从 `Q_working` 搬回 `Q_unalloc`。存在即为缺陷。
2. **`CancelReject` 当成终态**。它可能是"已全部成交"也可能是"仍在簿"，两者要求的后续动作完全相反。统一按"归还剩余量"处理，会把已成交的量算成可再分配，等价于第 1 条。
3. **用"计划进度"代替"实际成交"驱动追赶**。计划进度在断线与跳空面前毫无信息量；追赶量必须被深度、POV 与切片上限三重夹住，否则断线恢复就是一次集中冲击。
4. **固定节奏的冰山单**。固定补充量 + 固定间隔 + 固定价格锚，三者叠加构成母单指纹。随机化若不在有界区间内、或叠加了"进度补偿"，等于没做。
5. **本地重算剩余量**。交易所的 `q_c^{orig}` 与 `q_c^{cum}` 才是唯一真相；本地按"成交量之和"重算会在部分成交回报乱序时出错。始终用场所回报的原始量相减。
6. **成交去重键用软键**。`(order_id, price, qty)` 会合并同价同量的不同碎单，导致 `Q_filled` 少算 —— 少算比多算更危险，因为它会让系统以为还有余量而继续派发。
7. **`Q_inflight` 安全窗过短**。崩溃前的在途单在窗内被判定为失败并归还数量，随后该单真实成交，守恒式永久不闭合（表现为"总成交量比目标多出几手，且对不上任何一轮"）。安全窗必须以实测查单可达性设定，不能取经验常数。
8. **合成冰山的孤儿单**。客户端崩溃后隐藏量仍在簿上但无人补充。恢复协议必须把"在簿但不在本地记录中的同向订单"纳入对账差集，而不是只查自己记得的 ID。
9. **适用边界**：本卡假设场所提供可用的订单查询与成交查询接口，且撤单/查单不会被长时间限频。若场所限频严重（见[交易所限频治理](../06-research-systems/exchange-rate-limit-governance-token-buckets-and-priority-queuing.md)），恢复协议的第 4、5 步会退化为长时间阻塞 —— 此时正确做法是把父单切到只减仓并等待人工判定，而不是放宽守恒校验。

---

## 关联卡片

- [机构拆单算法：TWAP、VWAP、POV 与 Almgren-Chriss 最优执行](algorithms-twap-vwap-almgren-chriss.md)
- [Maker-First 被动限价执行与逆向选择控制](maker-first-and-adverse-selection.md)
- [跨场所智能订单路由（SOR）：费率修正合并簿、延迟均衡化与抵押品影子成本路由](multi-venue-sor-latency-equalization-and-collateral-routing.md)
- [自成交预防（STP/SMP）与洗售合规：两层次防御、跨场所原生规格矩阵与防环状态机](self-trade-prevention-stp-smp-and-wash-trade-compliance.md)
- [实盘 OMS 对账与恢复：未知回执分类、启动与周期对账、保护单绑定与硬重启损失矩阵](../06-research-systems/live-oms-reconciliation-and-recovery.md)
- [内联前置风控网关：15c3-5 监管蓝本、五道确定性硬校验与四级 Kill Switch](../06-research-systems/pre-trade-risk-gateway-15c3-5-and-kill-switches.md)
- [多交易所统一抽象层的语义泄露与能力矩阵架构](../06-research-systems/multi-venue-adapter-semantic-leaks-and-capability-matrix.md)
- [Mock 交易所混沌测试与不变量断言：十二类故障注入矩阵、DST 架构与安全/活性对偶](../06-research-systems/mock-venue-chaos-testing-and-invariant-assertions.md)
