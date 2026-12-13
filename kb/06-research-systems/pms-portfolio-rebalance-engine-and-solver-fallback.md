---
id: sys-pms-portfolio-rebalance-engine-and-solver-fallback
title: "PMS 组合再平衡引擎：凸求解器契约、四级确定性降级阶梯与篮子原子预锁流水线"
domain: 06-research-systems
subdomain: portfolio-engineering
kind: architecture
evidence: practitioner
markets: [equities, futures, crypto-perp, options]
tags: [portfolio-management, convex-optimization, osqp, clarabel, cvxpy, solver-fallback, pre-trade-lock, basket-execution]
sources:
  - "Stellato, B., Banjac, G., Goulart, P., Bemporad, A., & Boyd, S. (2020), OSQP: an operator splitting solver for quadratic programs, Mathematical Programming Computation, 12(4), 637–672, https://web.stanford.edu/~boyd/papers/pdf/osqp.pdf"
  - "osqp/osqp (Apache-2.0), include/public/osqp_api_constants.h：OSQP_SOLVED=1 / SOLVED_INACCURATE / PRIMAL_INFEASIBLE / DUAL_INFEASIBLE / MAX_ITER_REACHED / TIME_LIMIT_REACHED / NON_CVX 状态枚举，默认 OSQP_MAX_ITER=4000、OSQP_TIME_LIMIT=1e10（默认关闭）、OSQP_EPS_ABS=OSQP_EPS_REL=1E-3"
  - "OSQP Official Documentation, Status values and errors, https://osqp.org/docs/interfaces/status_values.html：SOLVED_INACCURATE 满足放宽约 10 倍的容差；P 含轻微负特征值但 P + sigma*I 半正定时可能无法检出非凸"
  - "Goulart, P. J., & Chen, Y. (2024), Clarabel: An interior-point solver for conic programs with quadratic objectives, arXiv:2405.12762；oxfordcontrol/Clarabel.rs (Apache-2.0)"
  - "Boyd, S., Busseti, E., Diamond, S., Kahn, R. N., Koh, K., Nystrup, P., & Speth, J. (2017), Multi-Period Trading via Convex Optimization, Foundations and Trends in Optimization, 3(1), 1–76, DOI: 10.1561/2400000023"
  - "cvxgrp/cvxportfolio (GPL-3.0), cvxportfolio/policies.py：MultiPeriodOptimization.__init__ 默认 fallback_solver='SCS'（约 L743）；求解块仅 except cp.SolverError 才切换备选求解器，status 为 infeasible / infeasible_inaccurate 时抛 ProgramInfeasible、unbounded 时抛 ProgramUnbounded，不做软约束松弛（约 L961–995）"
  - "CVXPY Official Documentation, Problem Statuses, https://www.cvxpy.org/tutorial/intro/index.html：status 为 infeasible 或 unbounded 时变量 .value 不被更新；OPTIMAL_INACCURATE 表示精度下降；求解器失败抛 SolverError"
  - "CME Group 与交易所侧规则、涨跌停与可借券约束以各场所当日参数文件为准；现金缓冲比例、滑点 collar、残差容差属从业者经验区间"
updated: 2026-12-13
summary: "PMS 的核心不是解出 w*，而是把“求解失败”变成确定性降级路径、把“篮子下发”变成三资源原子预锁：求解器状态必须白名单校验并独立复验残差，硬约束绝不为凑可行解而松弛。"
---

# PMS 组合再平衡引擎：凸求解器契约、四级确定性降级阶梯与篮子原子预锁流水线

> **核心判断**：再平衡引擎的失败极少发生在优化模型本身，而几乎全部发生在两个接缝：**求解器返回值被当成"可行且精确的权重"直接下传**，以及**目标权重到订单篮子之间缺少单向事务边界**。前者让一次 `INFEASIBLE` 变成全仓清盘或上一轮权重重放，后者让"多头已满仓、空头缺券"在盘中制造出策略设计之外的净敞口。可靠做法是把求解器当**契约**而非函数，把篮子下发当**事务**而非循环。

| 环节 | 常见做法 | 生产契约 |
| :--- | :--- | :--- |
| 求解 | 只判 `status == optimal` 的粗粒度分支 | 全枚举映射 + 残差独立复验 + 硬约束零容差 |
| 失败 | 重试同一次求解，或用零权重兜底 | 四级确定性降级，每级留审计事件与触发原因 |
| 松弛 | 全约束统一加松弛变量换可行解 | 只松弛软约束，硬杠杆/禁买名单/整手永不松弛 |
| 下发 | 按标的循环发单 | 现金/保证金/融券三资源原子预锁后成篮下发 |
| 执行中 | 各腿独立跟踪成交 | 买卖腿进度门控 + 缺券回流二次配平 |

---

## 1. 求解器不是函数：四条必须写进代码的数值契约

生产再平衡的典型问题形式是带风险惩罚、线性成本与一堆硬约束的凸二次规划：

$$\min_{w \in \mathbb{R}^{n}}\; -\alpha^{\top} w + \frac{\gamma}{2} w^{\top} \Sigma w + c_{\text{tc}}^{\top}\lvert w - w_0 \rvert \quad \text{s.t.}\quad A w \in [l, u],\;\; \lVert w - w_0 \rVert_1 \le \tau_{\max}$$

$\alpha$ 是预期收益向量、$\Sigma$ 是协方差、$\gamma$ 是风险厌恶、$\tau_{\max}$ 是单期换手上限。量纲上目标函数各项都必须是"占 NAV 比例的收益"，否则 $\gamma$ 与 $\tau_{\max}$ 的取值失去可比性，降级时也无法判断缩仓幅度是否合理。

### 1.1 OSQP：快，但状态码必须全枚举

OSQP 是 ADMM 算子分裂的一阶法，每步只需求解一个系数矩阵不变的准定 KKT 系统，因此可以做因子分解缓存与热启动，在"同一问题结构、参数连续微调"的再平衡循环里几乎是天然选择。代价是**一阶法的收敛质量高度依赖问题条件数**，`status` 的取值空间远不止"成功/失败"两态。

源码 `include/public/osqp_api_constants.h` 里的状态枚举是连续整数：`OSQP_SOLVED = 1`、`OSQP_SOLVED_INACCURATE = 2`、`OSQP_PRIMAL_INFEASIBLE = 3`、`OSQP_PRIMAL_INFEASIBLE_INACCURATE = 4`、`OSQP_DUAL_INFEASIBLE = 5`、`OSQP_DUAL_INFEASIBLE_INACCURATE = 6`、`OSQP_MAX_ITER_REACHED = 7`、`OSQP_TIME_LIMIT_REACHED = 8`、`OSQP_NON_CVX = 9`、`OSQP_SIGINT = 10`、`OSQP_UNSOLVED = 11`。同一文件里三个默认值决定了事故形态：`OSQP_MAX_ITER = 4000`、`OSQP_TIME_LIMIT = 1e10`（默认关闭时间限制）、`OSQP_EPS_ABS = OSQP_EPS_REL = 1E-3`。

三点工程含义：

1. **`SOLVED_INACCURATE` 不是"略微不精确"，而是"容差放宽约 10 倍后满足"**（官方文档语）。在半正定投影后的协方差上，1e-2 量级的约束违反足以让总杠杆在 1.98 与 2.02 之间无声跨越。把它当 `SOLVED` 用，等于把杠杆红线从硬约束降级为软目标。
2. **时间限制默认关闭**意味着 `MAX_ITER` 是唯一的停机依据。一次病态求解会安静吃掉几千次迭代；在盘中调仓窗口里，"求解器还在算"与"引擎卡死"在外部看起来完全一样。生产配置必须显式设置 `time_limit`。
3. **`OSQP_NON_CVX` 不可依赖**。官方文档明确说明：当 $P$ 有轻微负特征值但 $P + \sigma I$ 仍半正定时，求解器可能检测不到非凸性。也就是说，把一个因样本不足（$T < N$）或浮点累积而失去半正定性的 $\Sigma$ 丢进 OSQP，得到的不是报错，而是一个在病态方向上杠杆极大的"解"。

### 1.2 Clarabel：二阶内点法作为精度兜底

Clarabel 基于齐次自对偶嵌入内点法，原生支持二次目标与 LP/QP/SOCP/SDP/指数锥，不需要为二次目标做 epigraph 变换，且不可行性检测能力强（Apache-2.0，Rust/Julia 实现）。它的价值不在速度而在**精度与不可行证书的可信度**：内点法给出的不可行结论可以作为"这批约束确实自相矛盾"的判决，而一阶法在 `MAX_ITER` 处的"似乎不可行"不能。

因此分工是稳定的：OSQP 作快路径（热启动、毫秒级），Clarabel 作高精度重解与判决路径（几十到几百毫秒，取决于问题规模）。不要指望 Clarabel 也做热启动加速——内点法每次重新分解 KKT 矩阵，参数微调的边际成本远高于一阶法。

### 1.3 CVXPY：`INFEASIBLE` 不刷新 `.value`

CVXPY 官方文档的这条规定值得抄进代码注释：当 `status` 为 `infeasible` 或 `unbounded` 时，**优化变量的 `.value` 不会被更新**。这意味着两种事故共享同一个根：

- 每次新建 `Problem` 对象：`.value` 为 `None`，下游若做 `np.nan_to_num` 或"默认零权重"处理，目标权重变成全零，引擎发出**全仓清盘**指令。
- 复用同一个 `Problem` 对象做参数化序列求解：`.value` 保留**上一轮的最优权重**，引擎把过期的调仓单原样再发一次。

两种都不是理论风险，因为它们是"看起来最合理"的默认写法。硬防线只有一条：出口处做白名单校验。

```python
if prob.status != cp.OPTIMAL:           # OPTIMAL_INACCURATE 也不在白名单
    raise SolverRejected(prob.status)
w = np.asarray(var.value, dtype=float)
if w.shape != (n,) or not np.all(np.isfinite(w)):
    raise SolverRejected("nonfinite")
# 独立复验：不使用求解器自报的残差
viol = np.maximum(A @ w - u, l - A @ w).max()
if viol > viol_tol:                      # 硬约束零容忍或极小容差
    raise SolverRejected("constraint_residual")
```

### 1.4 cvxportfolio 的真实边界：只降级求解器，不松弛约束

`cvxgrp/cvxportfolio`（GPL-3.0）是最常被当作"开箱可用 PMS"引用的实现，它的容错边界必须说清楚。`cvxportfolio/policies.py` 中 `MultiPeriodOptimization` 的 `__init__` 默认 `fallback_solver='SCS'`，但降级分支的捕获类型是 `cp.SolverError`——即"数值求解器崩溃"。而问题真正返回 `infeasible` / `infeasible_inaccurate` 时，代码走的是另一条路：直接 `raise ProgramInfeasible`，并在异常文本里建议"把部分约束换成等价 SoftConstraints"，`unbounded` 则抛 `ProgramUnbounded`。

这两条路径的差别是全部差别：**求解器崩溃会被自动换求解器，模型不可行不会被自动松弛**。所以把 cvxportfolio 直接接进实盘再平衡循环，遇到"重仓标的停牌 + 行业中性 + 换手上限"的经典三撞时，引擎拿到的是一个异常而不是一个降级方案。这不是缺陷，而是它把"松弛哪条约束"这个决策明确留给了使用者——而这正是下一节的内容。

---

## 2. 四级确定性降级阶梯

降级阶梯的设计原则是三条：**严格单向**（不允许跳级"猜"更省事的方案）、**每级可审计**（记录触发原因、求解器状态、降级后的硬约束残差）、**硬约束不参与交易**（任何级别都不得通过松弛硬约束换取可行）。

```mermaid
flowchart TD
    IN["冻结输入快照<br/>w_0 / alpha / Sigma / 约束集"] --> PRE["前置卫生检查<br/>NaN 与 Inf 拦截 + 协方差最小特征值 >= eps"]
    PRE -->|失败| L4["L4: 安全熔断<br/>w_target = w_0 仅允许降风险<br/>+ P0 告警与人工介入"]
    PRE -->|通过| L0["L0 主路径: OSQP 热启动<br/>显式 time_limit + 独立残差复验"]
    L0 -->|"SOLVED 且残差达标"| OUT["进入执行翻译管线<br/>No-Trade Band -> 离散取整 -> 三资源预锁 -> 篮子"]
    L0 -->|"INACCURATE / MAX_ITER / TIME_LIMIT"| L1["L1 换二阶内点法: Clarabel 重解原问题<br/>高精度 + 可信不可行证书"]
    L1 -->|"SOLVED 且残差达标"| OUT
    L1 -->|"INFEASIBLE 或数值失败"| L2["L2 仅松弛软约束<br/>换手 / 行业中性 / 因子中性加高额 L1 罚项 M*s<br/>硬杠杆与禁买名单绝不松弛"]
    L2 -->|"SOLVED 且硬约束 100% 满足"| OUT
    L2 -->|"仍失败或 Sigma 病态"| L3["L3 降风险投影<br/>Sigma + delta*I 对角加载后重解<br/>或退化为确定性规则缩仓"]
    L3 -->|"通过硬风控校验"| OUT
    L3 -->|失败| L4
```

四个级别的设计要点：

**L1 与 L0 解的是同一个问题**。L1 的价值不只是"换个更准的求解器"，更是**把 L0 的"不精确"与"真不可行"区分开**。若 Clarabel 在原问题上返回可信的不可行证书，才允许进入 L2 讨论松弛；若 Clarabel 直接解出满足硬约束的解，说明问题本身没错，只是 OSQP 的收敛没到——这种情况下进入 L2 就是**为求解器缺陷错误地修改业务模型**，会永久性地把约束软化。

**L2 的松弛必须逐个约束标注**。把 $s \ge 0$ 加进换手上限、行业中性、因子中性，罚项取 $M \lVert s \rVert_1$，且 $M$ 的量纲与 $\alpha$、线性交易成本系数一致（占 NAV 的单位收益），取值应显著大于违反该约束一单位所能换取的目标改善上界（实务上取其若干倍并做灵敏度检查），否则优化器会主动用违反约束来换取收益。可松弛集合必须写成显式白名单：杠杆上限、禁买/禁卖名单、整手与最小名义额、单标的集中度上限、融券可借量——这些一旦松弛，"可行解"就等价于"违规单"。

**L3 是数值修复而非业务让步**。对角加载 $\Sigma + \delta I$ 中 $\delta$ 的选择要有量纲依据：取 $\delta \approx \max(0, -\lambda_{\min}(\Sigma)) + \epsilon$，使加载后矩阵可证半正定，$\epsilon$ 与 NAV 量级无关（协方差矩阵本身的量纲是收益平方）。规则缩仓 $w_{\text{target}} = w_0 \cdot \theta$（$\theta \in (0,1)$ 由风险预算反解）是无模型兜底，必须显式记录"该轮未采用优化结果"。

**L4 不是"什么都不做"**。冻结开仓但保留降风险指令，是因为"不交易"本身在保证金逼近时就是一种风险选择。L4 的语义应精确为：目标权重等于当前权重，允许的偏差方向只限降低净敞口、降低总杠杆、降低单标的名义额。

---

## 3. 从 $w^{*}$ 到篮子：单向事务与三资源原子预锁

拿到合法 $w^{*}$ 之后的每一步都必须**不可跨步**，因为每一步都可能让后续步骤的前提失效。

### 3.1 No-Trade Band 与离散取整

先按标的应用缓冲区：若 $\lvert w_i^{*} - w_{0,i}\rvert < \delta_i$ 且未触及硬性风控红线、退市、强平，则令 $\Delta w_i = 0$。这一步的收益结构属于[调仓缓冲区与换手限速](../05-risk-portfolio/buffering-and-turnover-speed-limit.md)的范畴，此处只强调工程含义：**NTB 必须在取整之前**。反过来先取整再过滤，会让"取整后恰好跨过缓冲区"的标的反复进出，形成抖动式换手。

随后把连续增量翻译成整数交易量：

$$\Delta q_i = \operatorname{round}_{\text{lot}}\left(\frac{\Delta w_i \cdot \text{NAV}}{p_i^{\text{ref}} \cdot m_i}\right)$$

$m_i$ 是合约乘数，$p_i^{\text{ref}}$ 必须是**冻结的参考价**而不是循环中反复读的实时价——否则同一批次内不同标的用了不同时点的价格，取整后的现金残差无法闭合。取整算法本身（整手、最小名义额、最低佣金、保证金联合约束）见[连续权重到可成交离散组合](../05-risk-portfolio/discrete-portfolio-rounding-and-lot-constraints.md)，本卡只约定它的输出契约：整数目标交易量、每标的残差、批次级现金残差三个字段，缺一不可进入下一步。

### 3.2 三资源原子预锁

这是整条流水线唯一不能"边做边看"的地方。任何一笔子单发出之前，同一批次必须一次性完成三项锁定，或者整体放弃：

| 资源 | 锁定对象 | 计算依据 | 失败动作 |
| :--- | :--- | :--- | :--- |
| 现金 / 可用保证金 | 全部买单的最坏情形资金占用 | 参考价叠加滑点 collar 上沿 + 预估费用 + 既有在途占用 | 按比例缩减买单腿，直至占用低于可用额度 |
| 融券 Locate | 每只新增净空头的可借数量 | 券商返回的 `LocateID` 与可借股数，非"预计可借" | 触发缺券回流局部二次配平 |
| 数量可用性 | 卖出腿的可卖数量 | 现有多头可卖量扣除挂单占用与未交收 | 缩减该腿，禁止透支卖出 |

现金锁定用最坏情形而非参考价，是因为多标的并发买单的成交价格互相关联（同向冲击），按参考价锁定必然在批量成交时被打穿：

$$C_{\text{lock}} = \sum_{i \in \text{buy}} \Delta q_i \, p_i^{\text{ref}} \, m_i \, (1 + \text{collar}) + \sum_i \widehat{\text{fee}}_i$$

对于期货与永续等保证金品种，上述名义额还需乘以各场所初始保证金率（外加压力缓冲）折算为真实保证金占用，而非锁定全额名义资金。

**缺券回流局部二次配平**是这组锁定里最容易被跳过、后果最直接的一环。假设目标为买 \$10M 多头 / 卖 \$10M 空头，若三只 Hard-to-Borrow 标的的 Locate 只批下 30%，而下单顺序恰好先发买腿，则多头迅速成交 100%、空头开不出来，组合在盘中从市场中性变成高净多头敞口——策略的收益预期与风险预算同时失效，且这种偏离不会被"每笔订单都合法"的任何单笔校验发现。正确动作是：在**发出任何子单之前**先逐标的用各自可借上限截断空头腿，再按总名义额可实现比例同步等比回缩多头腿（绝不可跨标的汇总未截断的 $q_i^{\text{loc}}$ 统一缩放，否则宽裕标的的冗余可借量会掩盖缺券标的并击穿单券 Locate 上限）：

$$\theta = \min\!\left(1,\; \frac{\sum_i p_i^{\text{ref}} m_i \min\big(\lvert \Delta q_i^{\text{short}} \rvert,\; q_i^{\text{loc}}\big)}{\sum_i p_i^{\text{ref}} m_i \lvert \Delta q_i^{\text{short}} \rvert}\right),\qquad \Delta q_i^{\text{short,new}} = -\min\big(\lvert \Delta q_i^{\text{short}} \rvert,\; q_i^{\text{loc}}\big)$$

再以 $\theta$ 等比回缩多头腿 $\Delta q_j^{\text{long}} \leftarrow \operatorname{round}_{\text{lot}}(\theta \cdot \Delta q_j^{\text{long}})$ 以维持净敞口与因子暴露，而不是"先买满再想办法"。融券规则的细节（Reg SHO 强平日历、Recall、负返息）见[美股融券做空微结构](../04-execution-microstructure/us-stock-loan-reg-sho-rebate-and-buy-in-mechanics.md)。

### 3.3 篮子下发与部分成交进度门控

篮子执行期的核心观测量不是"已成交占比"，而是**买卖腿的进度差**：

$$\Delta V_{\text{imbal}}(t) = V^{\text{filled}}_{\text{buy}}(t) - V^{\text{filled}}_{\text{sell}}(t)$$

若 $\lvert \Delta V_{\text{imbal}}(t)\rvert > V_{\max}$，暂停**领先侧**的下一批切片发送，等待滞后侧追平。这条门控直接对应 3.2 的同一风险：高流动性腿秒成、低流动性腿（宽价差、跌停、停牌、缺券）只成 20%，篮子执行到一半时组合的净 Beta 与行业暴露都处在"设计之外"的中间态。$V_{\max}$ 的量纲应是 NAV 的一个比例（经验区间：单市场篮子取 NAV 的 0.5%–2%，视策略跟踪误差容忍度而定），而不是固定金额。

三个配套约定：

1. **不可成交腿的替代**：滞后侧若因缺券或停牌不可成交，允许用高相关性替代券或股指期货临时对冲残余 Beta，但必须在账本中标记为"临时对冲腿"，并在下期再平衡时显式纳入初始权重 $w_0$，否则临时对冲会变成永久持仓。
2. **窗口末端的残余处理**：调仓窗口结束时未成交部分进入下期初始状态，**严禁在尾盘无视冲击成本强行市价扫单**。尾盘扫单的隐性成本会以数倍于模型预估的形式出现在 TCA 里，而这个成本在下单时刻是不可见的。
3. **部分成交对 $w_0$ 的回写**：下一轮优化的 $w_0$ 必须是**实际成交后的持仓**（含未交收与在途），不是"上轮目标权重"。用目标权重回写 $w_0$ 会让引擎认为上轮已完美达成，从而低估后续换手并系统性放大漂移。

---

## 4. 生产陷阱与失效边界

1. **用 `status != 'optimal'` 的单分支兜底**。`infeasible`、`unbounded`、`optimal_inaccurate`、`user_limit`（迭代/时间上限）、求解器异常，这五类需要完全不同的处置，折叠成一个 `else: return w_0` 会让"约束真的自相矛盾"与"求解器跑太慢"共享同一个静默路径，问题永远不会被修复。
2. **`SOLVED_INACCURATE` 直接放行**。一阶法在紧约束附近返回的"近似可行"解，常常恰好把杠杆推到上限之外。复验必须用**独立于求解器的代码**重算 $Aw$ 与上下界之差，而不是信任求解器自报的残差。
3. **协方差卫生缺失**。$\Sigma$ 由样本协方差直接估计时，$T < N$ 必然奇异。进入求解器前必须做特征值截断或 Ledoit-Wolf 类收缩，并把 $\lambda_{\min}(\Sigma)$ 写入审计事件；否则 `OSQP_NON_CVX` 的漏检会让你在"看起来收敛了"的解上建仓。
4. **降级阶梯无声运行**。降级本身不是事故，**不知道自己在降级**才是。每次触发 L1 以上都必须有指标与告警：若 L2 每天触发，说明约束集已经与市场结构脱节（例如换手上限低于最小可交易单位造成的结构性不可行），这时继续"每天自动松弛"就是在慢性侵蚀风控。
5. **可松弛集合被写成了"全部约束"**。一个 `for c in constraints: c.relax()` 的便利写法会在某次重构后把杠杆上限也纳入松弛。可松弛集合必须是显式枚举，且单元测试应断言"删除硬约束时测试失败"。
6. **预锁与发单之间存在时间窗**。三资源锁定完成后到实际发单之间若间隔过长（例如等待风控审批），Locate 可能已过期、保证金可能已被其他策略占用。锁定必须带 TTL，过期即视为未锁定，重新走流程而不是继续使用陈旧锁定。
7. **`w_0` 用目标权重回写**。见 3.3 第 3 条，这是导致"每期都觉得自己很准、实盘却持续漂移"的最常见单一原因。
8. **适用边界**：本卡处理的是"给定模型与约束集，如何可靠地求解与安全地下发"。模型是否值得解（$\alpha$ 的信噪比、成本模型是否校准）不在本卡范围内，属于[多期组合优化与交易成本](../05-risk-portfolio/multi-period-portfolio-optimization-and-transaction-costs.md)的课题。另外，降级阶梯能保证"不发出违规单"，但无法保证"降级后的组合仍是好组合"——L3/L4 的本质是**用收益换取确定性**，这笔账必须在绩效归因里单独记，否则降级会被误读为策略表现。

---

## 关联卡片

- [多期组合优化与交易成本：SPO / MPC、aim portfolio 与交易净额化](../05-risk-portfolio/multi-period-portfolio-optimization-and-transaction-costs.md)
- [连续权重到可成交离散组合：整手、最小名义额、最低佣金与保证金联合取整](../05-risk-portfolio/discrete-portfolio-rounding-and-lot-constraints.md)
- [调仓缓冲区 No-Trade Band 与交易成本"限速规则"](../05-risk-portfolio/buffering-and-turnover-speed-limit.md)
- [美股融券做空微结构：Reg SHO、Short Rebate 负返息、Recall 强制买回与合成做空边界](../04-execution-microstructure/us-stock-loan-reg-sho-rebate-and-buy-in-mechanics.md)
- [定点算术与确定性舍入：float64 失效、加宽溢出证明与 RoundingVariance 记账](fixed-point-arithmetic-and-deterministic-rounding.md)
- [内联前置风控网关：15c3-5 监管蓝本、五道确定性硬校验与四级 Kill Switch](pre-trade-risk-gateway-15c3-5-and-kill-switches.md)
- [执行引擎（EMS）母子单状态机、原生与合成冰山单及崩溃断点续传](../04-execution-microstructure/ems-parent-child-fsm-iceberg-and-crash-resumption.md)
