---
id: exec-pro-rata-matching-overquoting-and-queue-games
title: "Pro-Rata 撮合、超额挂单博弈与一跳市场队列控制"
domain: 04-execution-microstructure
subdomain: matching-mechanisms
kind: concept
markets: [futures, options, rates]
tags: [pro-rata, matching-algorithm, overquoting, queue-games, cme-globex, fifo-exception, market-making, adverse-selection]
evidence: empirical
sources:
  - "CME Group Client Systems Wiki (updated 2026-06-02), CME Globex Matching Algorithm Steps (Algorithm A/C/F/K/O/Q/S/T, TOP/LMM/Split/Leveling/FIFO Exception)"
  - "Field, J. & Large, J. (2008), Pro-rata matching and one-tick futures markets, CFS Working Paper No. 2008/40"
  - "Guilbaud, F. & Pham, H. (2012), Optimal high-frequency trading in a pro-rata microstructure with predictive information, arXiv:1205.3051"
  - "Haynes, R. & Onur, E. (2020), Precedence rules in matching algorithms, Journal of Commodity Markets, 19(C), 100109, DOI: 10.1016/j.jcomm.2019.100109"
  - "Giegrich, M., Oomen, R., & Reisinger, C. (2024), Limit Order Book Simulation and Trade Evaluation with K-Nearest-Neighbor Resampling, arXiv:2409.06514"
  - "Databento Blog (2025-08-01), CME matching algorithms explained"
updated: 2026-12-19
summary: "Pro-Rata 把同价位成交份额从排队位置改为挂单占比，诱发超额挂单与慢撤单逆向选择；CME Algorithm K 的 Split、FIFO Exception 与 Leveling 决定实际分配和风险上界。"
---

# Pro-Rata 撮合、超额挂单博弈与一跳市场队列控制

> **核心判断**：在 Pro-Rata 市场里，「排队靠前」不再保证成交，真正决定份额的是同价位**挂单占比**。这会制造一个内生军备竞赛：每个人都挂出远超目标仓位的巨量来抢份额，再用极速撤单躲避毒流；而 CME Globex 的 FIFO Exception 与冰山穿透规则，会在尾部大单到来时把这种虚增深度一次性变成 Overfill 灾难。

---

## 1. 为什么 Pro-Rata 改变了队列博弈

| 撮合规则 | 同价位分配依据 | 对做市商的核心激励 | 主要失效点 |
| :--- | :--- | :--- | :--- |
| 纯 FIFO | 时间戳先后 | 抢先排队、减量保队列 | 慢速者被队头阻挡；速度租金集中 |
| 纯 Pro-Rata | 挂单量占比 $q_i/Q$ | 超额挂单（Over-quoting）抢比例 | 尾单 Overfill、慢撤单承担毒流 |
| 混合 Split FIFO / Pro-Rata | 先按比例切额度，再 FIFO 与按比例分配 | 兼顾队列优先与深度供给 | 取整残量、最小分配门槛与 Leveling 改变边界收益 |
| FIFO Exception 触发层 | 主动量足以扫光可见深度时改纯 FIFO | 大单扫盘更快穿透 | 冰山隐藏量与全部挂单被一次性扫穿 |

在 Pro-Rata 规则下，单笔被动挂单的期望成交量并不由「前面排了多少手」决定，而由自己在同价位总深度中的相对占比决定；这使做市商之间形成**战略互补**：别人挂得越多，你为了维持份额也必须挂得更多。CME Globex 的 Algorithm K 又把这种纯比例博弈切成 7 个有序步骤，使实际分配同时受 Split 额度、最小分配门槛、Leveling 与 FIFO Exception 共同约束。

---

## 2. CME Globex Algorithm K 的 7 步有序分配

CME 规范定义了 A/C/F/K/O/Q/S/T 等 8 种撮合算法，其中 **Algorithm K（Configurable: Split FIFO / Pro-Rata with LMM）** 是通用形态，最多包含以下 7 步：

$$
\text{TOP} \longrightarrow \text{LMM} \longrightarrow \text{Split} \longrightarrow \text{FIFO}^* \longrightarrow \text{Pro-Rata}^* \longrightarrow \text{Leveling}^* \longrightarrow \text{FIFO}_{\text{residual}}
$$

设当前最优价位上第 $i \in \{1,\dots,n\}$ 笔被动挂单的可见有效挂单量为 $q_i \in \mathbb{Z}_{>0}$（单位：手；冰山单仅以当前 Display Quantity 参与 TOP、LMM 与 Pro-Rata），该价位总可见深度为 $Q = \sum_{i=1}^n q_i$，到达的主动吃单量为 $M \in \mathbb{Z}_{>0}$（单位：手）。

**前置例外（FIFO Exception）**：若 $M \ge Q_{\text{displayed}}$，CME Globex 对该价位跳过产品预设的 Pro-Rata/K 算法，改用纯 FIFO 撮合，且冰山单按**可见量 + 隐藏总量（Full Remaining Quantity）** 一并参与撮合。该检查逐价位执行：某价位被扫穿后，剩余主动量 $M_{\text{rem}}$ 继续检查下一价位，直到遇到 $M_{\text{rem}} < Q_{\text{level}}$ 的价位才恢复预设算法。

**Step 1**（TOP，Top Order Priority）：新进挂单改善最优买卖价（收窄价差），或在扫空对手盘后剩余量挂入新价位，且初始可见量 $q_{\text{top}} \ge \text{TOP}_{\min}$（多数品种为 1 手，按品种配置）时取得 TOP 资格。其分配量为：

$$
\Delta q_{\text{top}} = \min\left(q_{\text{top}},\; \text{TOP}_{\max} - C_{\text{top}},\; \left\lfloor M \cdot \text{TOP}_{\%} \right\rfloor\right)
$$

其中 $C_{\text{top}}$ 为该单成为挂单后的累计 TOP 成交量（不含入场时的主动吃单部分），$\text{TOP}_{\max}$ 与 $\text{TOP}_{\%}$ 为品种参数。任何增单量、未改善市场的改价或改账号都会立刻丧失 TOP 资格；减单量不丧失；撤单不会把 TOP 资格顺延给次优单。

**Step 2**（LMM，Lead Market Maker）：CME Wiki 规则说明 LMM 主要适用于期权产品（且注明期货无 LMM），但 CME 算法矩阵亦包含带 LMM 步骤的 S/T 变体，且 Databento 2025-08 实测切片中 `SR3` 均价捆绑（averaged price bundles）归类为 `FIFO w/ LMM`；实盘须以目标合约的实时 MDP 3.0 Security Definition 报文核对是否启用 LMM。各 LMM 享有保密比例 $w_k$，且全品种 LMM 总比例严格低于 50%。单笔 LMM 分配量为：

$$
\Delta q_k = \min\left(q_k,\; M_{\text{rem}},\; \max\left(1,\; \left\lfloor M_{\text{rem}} \cdot w_k \right\rfloor\right)\right)
$$

即向下取整但保底 1 手；若剩余量不足以向所有参与 LMM 各分 1 手，按时间戳先到先得（FIFO tie-break）。

**Step 3–5：Split → FIFO\* → Pro-Rata\*。** 设 Split 配置为 $(\alpha_{\text{FIFO}},\, 1-\alpha_{\text{FIFO}})$，该步不直接成交，而是划分两条通道的额度：

$$
M_{\text{FIFO}} = \left\lceil \alpha_{\text{FIFO}} \cdot M_{\text{rem}} \right\rceil, \qquad M_{\text{PR}} = M_{\text{rem}} - M_{\text{FIFO}}
$$

CME 官方规范要求 FIFO 份额**向上取整**至整手：以 40/60 配置为例，49 手分出 FIFO = 20 手、Pro-Rata = 29 手；1 手全归 FIFO，2 手为 1/1，3 手为 2/1。随后先按时间戳分配 $M_{\text{FIFO}}$，更新各单剩余量 $q'_i$ 与剩余总深度 $Q' = \sum_i q'_i$；若 $Q'=0$ 则本价位可见深度已在 FIFO 步耗尽。接着执行 Pro-Rata，设最小分配门槛为 $\text{PR}_{\min} \in \mathbb{Z}_{\ge 1}$（如 SR3 Outright Allocation 算法中 $\text{PR}_{\min}=2$ 手）：

$$
\tilde{a}_i = \left\lfloor \frac{q'_i}{Q'} \cdot M_{\text{PR}} \right\rfloor, \qquad
a_i^{\text{PR}} =
\begin{cases}
\tilde{a}_i, & \tilde{a}_i \ge \text{PR}_{\min} \\
0, & \tilde{a}_i < \text{PR}_{\min}
\end{cases}
$$

**Step 6**（Leveling，Algorithm K 可选）：因向下取整与 $\text{PR}_{\min}$ 截断产生的未分配残量为 $R_{\text{PR}} = M_{\text{PR}} - \sum_i a_i^{\text{PR}}$。Leveling 只面向**参与了上一步 Pro-Rata 计算且 $a_i^{\text{PR}} = 0$** 的订单，按以下字典序排序：先按当前剩余挂单量 $q'_i$ 由大到小，再按时间戳由早到晚；每单**最多分配 1 手**。若无 Leveling（A/C/O/Q 等无 Leveling 变体）或仍有剩余，进入下一步。

**Step 7**（Residual FIFO）：若经过第 6 步后仍有残量 $R_{\text{final}} > 0$，全部按时间戳顺序（FIFO）分配完毕。

**数值算例**（验证取整与残量去向）：设某价位有 3 笔挂单，按时间戳由早到晚为 A、B、C，挂单量分别为 40、35、25 手（$Q=100$），主动吃单 $M=49$ 手，Split 为 40/60，无 TOP/LMM，$\text{PR}_{\min}=2$。因 $M=49 < Q=100$，不触发 FIFO Exception。Split 得 $M_{\text{FIFO}}=\lceil 0.4\times 49\rceil=20$、$M_{\text{PR}}=29$。FIFO 步 A 先成交 20 手，剩余 $(q'_A,q'_B,q'_C)=(20,35,25)$，$Q'=80$。Pro-Rata 步：A 得 $\lfloor 20/80\times 29\rfloor=7$，B 得 $\lfloor 35/80\times 29\rfloor=12$，C 得 $\lfloor 25/80\times 29\rfloor=9$，合计 28 手，残量 $R_{\text{PR}}=1$。由于三笔订单的 Pro-Rata 分配均非 0，**不满足** Leveling 的「$a_i^{\text{PR}}=0$」资格，故 Leveling 不分配，残量 1 手进入 Residual FIFO 归最早时间戳的 A：最终 A=28、B=12、C=9，合计 49 手。

> 规模感知：Databento 2025-08-01 的实测切片给出各算法/产品成交量份额（详见下表），随利率周期与品种活跃度变化，只作 2025 年横截面量级参考。

### 2.1 CME 算法家族、成交量份额与规则定义

Databento 2025-08-01 文章汇总了 CME Globex 的算法家族与成交量份额，并给出 TOP、Minimum allocation、Split、Leveling 的简明定义。六类公开百分比合计 100.0%，另有 Pro rata <0.0001%：

| 算法/产品示例 | 成交量份额 | 关键分配规则 |
| :--- | :--- | :--- |
| FIFO（ES、NQ、ZN、ZF、ZB、CL 期货） | 70.3% | 同价位按时间优先成交，直至主动量耗尽，剩余量留在簿上 |
| Configurable（ZT、ZQ、ZC、ZS、ZW 期货） | 12.7% | 可按产品需求开关步骤 |
| Allocation（SR3 期货） | 10.5% | 先 TOP 百分比分配，再按最小分配 2 手的 Pro-Rata，最后 FIFO |
| Threshold pro rata w/ LMM（10 年期 T-Note 期权） | 4.6% | 先 TOP 百分比，再 LMM，再带可配置最小分配的 Pro-Rata，最后 FIFO |
| Threshold pro rata（Corn 期权） | 1.4% | 先 TOP 百分比，再带可配置最小分配的 Pro-Rata，最后 FIFO |
| FIFO with LMM（SR3 均价捆绑） | 0.5% | LMM 先按可配置比例分配，再进入 FIFO |
| Pro rata（6S、6M 日历价差） | <0.0001% | 按各挂单占比向下取整（可为 0）分配，剩余手数按 FIFO |
| FIFO with TOP and LMM | 目前未使用 | 先分配改善市场的 TOP 单，再 LMM，再 FIFO |

四个术语的准确含义：**Top order** 优先分配给入场时改善市场的订单，可与 FIFO 等算法组合；**Minimum allocation** 是订单必须获得的最小数量，低于门槛的分配被忽略或留空；**Split** 按产品参数把数量切分给 FIFO 与 Pro-Rata；**Leveling** 仅面向参与 Pro-Rata 计算且 $a_i^{\text{PR}}=0$ 的未获分配订单，每单最多分配 1 手。FIFO with TOP and LMM 当前未部署于活跃品种，说明算法矩阵存在但并非所有组合都在使用。

---

## 3. 一跳市场超额挂单的静态博弈与实证

**Field & Large (2008)** 的静态同时博弈刻画了核心激励。设 $N$ 个做市商在同一侧最优价提交挂单量 $q_i$，其他人之和为 $Q_{-i}$，总深度 $Q = q_i + Q_{-i}$，随后随机市价单 $M \sim F_M$ 到达。忽略取整时，交易者 $i$ 的成交量为：

$$
f_i(q_i, Q_{-i}, M) = \min\left(q_i,\; \frac{q_i}{q_i + Q_{-i}} M\right)
$$

设最小变动价位为 $\delta$，每手赚取半价差 $\delta/2$；若成交量超过目标库存上限 $\bar{y}_i$，超额部分（Overfill）需承受单位惩罚成本 $c_{\text{over}} > \delta/2$（如穿价平仓成本 $\delta/2 + \varepsilon$ 加逆向选择损失）。其期望收益可写为：

$$
\Pi_i(q_i, Q_{-i}) = \frac{\delta}{2}\,\mathbb{E}\big[f_i\big] - c_{\text{over}}\,\mathbb{E}\big[(f_i - \bar{y}_i)^+\big]
$$

当其他人增大 $Q_{-i}$ 时，固定 $q_i$ 下的份额 $q_i/(q_i+Q_{-i})$ 下降；为维持期望成交份额，最优反应 $q_i^*(Q_{-i})$ 随 $Q_{-i}$ 递增，形成战略互补。只要尾部分布的期望 Overfill 惩罚足够高（$c_{\text{over}} > \delta/2$ 使边际超额手数为负期望），原本会无限追加挂单的激励才被压住——**尾部大市价单触发 Overfill 的期望惩罚，是过量挂单唯一的自然上界**。

该文筛选全球 100 个期货中的 40 个活跃电子盘，定位出 4 个「一跳 + Pro-Rata」市场（Eurodollar、Euribor、Short Sterling、2-Year US Treasury Note）：最优价盘口平均深度超出平均市价单规模**两个数量级**（如 3M Euribor 约 200 倍），单手挂单撤单率显著高于 **96%**。样本为 2008 年前金融危机前市场，静态单期模型未刻画多期库存动态。

**Haynes & Onur (2020)** 利用美国国债期货自然实验比较 FIFO、Pro-Rata 与 K-algo 优先权规则，指出 FIFO 将离散定价租金集中于极速交易者（速度竞赛），而 Pro-Rata/K-algo 改变队列租金分配与盘口深度激励；但样本聚焦低波动、大深度的美国国债期货，不可直接外推到薄流动性小品种或高波动加密市场。**arXiv:2409.06514（2024）** 则在 CME 3M SOFR 期货 Allocation 机制下，用历史盘口与逐笔成交回放做 K-NN 重采样，用于校准 Pro-Rata 环境下清仓限价单的挂单超额规模（Overquoting）；该方法不含极端宏观日的内生冲击反馈。

---

## 4. 动态随机控制：不可控跳跃与市价止损对冲

**Guilbaud & Pham (2012)** 把一跳 Pro-Rata 做市写成混合连续/冲动随机控制。设中间价为 $P_t$，最优买卖报价固定在 $P_t \pm \delta/2$。由于盘口挂单普遍严重超额，做市商无法通过单笔限价单量精确封顶成交量，成交过程退化为不可控幅度的复合泊松跳跃：

$$
\vartheta_t^a = \sum_{n=1}^{N_t^a} \zeta_n^a
$$

其中 $N_t^a$ 为强度 $\lambda^a$（单位 $\text{s}^{-1}$）的泊松计数过程，$\zeta_n^a$ 为单次成交量（手，服从分布 $\mu^a$）。做市商的控制变量退化为二值挂单开关 $L_t^a, L_t^b \in \{0,1\}$ 与主动市价止损的冲动控制 $(\tau_n, \xi_n)$。在均值-方差目标（$Y_t$ 为库存手数，$P_t$ 为中间价，$\varrho(P_t)$ 为单位时间价格方差，$\gamma$ 为风险厌恶系数）下：

$$
\sup \mathbb{E}\left[L(X_T, Y_T, P_T) - \gamma \int_0^T Y_t^2 \varrho(P_t)\,dt\right]
$$

值函数满足积分拟变分不等式（Integro-QVI），最优解呈两区结构：小库存时靠限价单被动收割半价差；库存触及边界时主动发市价单（Take）止损降仓，以对冲 Overfill 与逆向选择风险。基于 3M Euribor 参数（$\delta = 12.5$ EUR、$\varepsilon = 1.05$ EUR、$\bar{\mu}=20$ 手、$\lambda=0.05\text{ s}^{-1}$）的 $N_{\text{MC}}=10,000$ 次蒙特卡洛仿真显示：最优策略信息比为 0.238（基准恒挂策略 0.104），但约 **37%** 的成交量须靠主动市价单平仓来对冲 Overfill 与逆向选择。该结论假设市价单零价格冲击且到达强度恒定，不可当作实盘无冲击收益承诺。

---

## 5. 工程落地与回测建模要点

1. **撮合模拟器必须实现完整步骤链**：至少按 $M \ge Q_{\text{displayed}}$ 先判 FIFO Exception，再按 Split 向上取整、Pro-Rata 向下取整、$\text{PR}_{\min}$ 截断、Leveling（每单最多 1 手）与残量 FIFO 顺序结算；只按比例分配会系统性高估被动成交量。
2. **FIFO 队列模型在 Pro-Rata 下失效**：L2 队列位置衰减模型（如 [`queue-position-and-latency-modeling.md`](queue-position-and-latency-modeling.md) 中的 FIFO 队列假设）不能直接用于 Pro-Rata 市场；这里的成交份额由挂单占比 $q_i/Q$ 决定，而非排队前序量。
3. **把撤单延迟当作风险因子**：Pro-Rata 下慢撤单的暴露不是线性的。示意算例：你挂 20 手，其他做市商共 80 手，则你的份额为 $20/(20+80)=20\%$；若其他人提前撤走 75 手只剩 5 手，而你的 20 手未能撤出，份额瞬间升至 $20/(20+5)=80\%$（放大 4 倍），几乎全额承接最毒的知情流。
4. **冰山隐藏量必须纳入压力测试**：只要 $M$ 触及该价位可见总深度 $Q_{\text{displayed}}$，FIFO Exception 会让冰山单一并动用隐藏剩余量参与撮合，Display Quantity 不构成保护。
5. **参数不可跨品种硬编码**：Split 比例、$\text{PR}_{\min}$、TOP 参数与 LMM 比例（总比例低于 50% 且具体值保密）随产品与商业配置变化，实盘接入前须以 CME MDP 3.0 Security Definition 等实时报文核对，不可照搬某品种的公开示例。

---

## 失效方式与反面证据

- **超额挂单撞上尾部大单与 FIFO Exception**：为博取目标成交量而在盘口挂出巨量，一旦 CPI/FOMC 等事件引来机构大扫单，先承受全额 Overfill，再因 $M \ge Q$ 触发 FIFO Exception 穿透冰山隐藏量，库存瞬间远超上限。示意：某价位可见深度 100 手（含早期冰山单显示 10 手、隐藏 490 手），主动买单 120 手到达即满足 $120 \ge 100$，该价位转入纯 FIFO 且冰山单的全部剩余量参与撮合，隐藏的 490 手不再是缓冲。
- **慢撤单的逆向选择放大**：头部极速做市商提前撤掉大部分深度后，未及撤单者的份额占比 $q_i/Q$ 暴涨，接到的往往是知情单边流；这正是 Guilbaud & Pham (2012) 中约 37% 成交量仍需主动市价止损的微观根源。
- **误用 FIFO 回测结论**：在 Pro-Rata 市场沿用「排在队头就能成交」的 FIFO 回测，会低估成交额与 Overfill 频率，也会错过 Split 取整、$\text{PR}_{\min}$ 截断和 Leveling 导致的成交阈值跳变。
- **静态模型外推风险**：Field & Large (2008) 样本早于 2008 年金融危机且为单期博弈；Haynes & Onur (2020) 聚焦美国国债期货；Guilbaud & Pham (2012) 仿真假设零市场冲击与恒定到达强度。将「深度超均单两个数量级」「37% 市价对冲」等数字硬套到现代品种、Split 混合规则或加密市场都不成立。
- **把算法族当成同一种规则**：CME 的 8 种算法（A/C/F/K/O/Q/S/T）并非同一分配逻辑，无 Leveling 的变体与 Algorithm K 的残量去向不同；未核对产品级撮合配置就复用回测撮合器，会产生系统性偏差。
- **忽略 K-NN 重采样校准的边界**：arXiv:2409.06514 的回放重采样用于校准清仓限价单的超额挂单规模，但不能替代极端宏观冲击下的内生反馈与对手撤单行为建模。

---

## 关联卡片

- [限价订单簿 LOB 机制、队列优先规则与微价格 Microprice](lob-queue-priority-and-microprice.md)
- [高频回测中的概率队列位置与双边延迟建模](queue-position-and-latency-modeling.md)
- [隐含订单与多腿订单簿微结构：CME 隐含引擎、美股期权 COB 与加密组合簿](implied-orders-and-multi-leg-orderbook-microstructure.md)
- [Maker-First 被动执行与逆向选择控制](maker-first-and-adverse-selection.md)
- [知情交易概率 PIN/VPIN 与订单流毒性预警](vpin-and-order-flow-toxicity.md)
- [交易所撮合引擎架构与微结构实现](../06-research-systems/exchange-matching-engine-architecture.md)
- [延迟套利竞赛与市场设计：CLOB 结构性租金、租金测度与批次拍卖 / Speed Bump / D-Limit 响应谱](latency-arbitrage-races-and-market-design.md)
- [美股 23/5 隔夜交易微结构](us-equities-23-5-overnight-market-structure.md)
- [链上 MEV 供应链、订单流拍卖与扩容边界](mev-supply-chain-ofa-and-scaling-limits.md)
- [链上排序隐私与延迟极限：FCFS、FHE 与 TEE](onchain-ordering-fcfs-fhe-tee.md)
