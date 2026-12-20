---
id: risk-path-preserving-conditional-sizing
title: "单仓位状态机的零路径偏移条件缩仓与最小名义占位单"
domain: 05-risk-portfolio
subdomain: position-sizing
kind: concept
markets: [multi-asset, crypto-perp, futures, equities]
tags: [position-sizing, conditional-sizing, path-divergence, state-machine, meta-labeling, volatility-drag]
evidence: practitioner
sources:
  - "López de Prado, M. (2018). Advances in Financial Machine Learning. Wiley (Ch. 3 Meta-Labeling & Ch. 10 Bet Sizing)."
  - "Practitioner / empirical engineering synthesis (single-position state-machine path preservation, conditional down-sizing, and fixed minimal placeholder orders)"
updated: 2026-12-20
summary: "在单仓位或反手互斥状态机中，二元硬过滤删信号会触发路径分叉与混杂归因；改用零路径偏移的条件缩仓或固定最小名义占位单，可在锁死交易路径的同时精准剥离低质风险敞口。"
---

# 单仓位状态机的零路径偏移条件缩仓与最小名义占位单

> **核心判断**：经典元标签（Meta-Labeling）常假设候选信号彼此独立、可直接将低置信度信号仓位置零；但在**单仓位、持仓占位链或反手互斥状态机**中，二元硬过滤（`0/1` 删信号）会提前释放空闲槽位，引发不可预测的**路径分叉（Path Divergence）**，令收益变化被偶然顺延的新交易彻底混杂。改用保持状态转移不变的**条件缩仓**（$m \in (0, 1)$）或**固定最小名义占位单**（$O(1)$ 敞口）（从业者/经验工程扩展，*practitioner/empirical*），才能在不破坏主状态机路径的前提下做干净的仓位归因与复利降拖。

---

## 1. 为什么单仓位状态机不能随便做二元硬过滤？

在独立横截面事件模型中（如 López de Prado 2018, Ch. 3 元标签框架），删掉一笔低质量交易 $s_k$ 只影响 $s_k$ 自身，其余交易集合不受干扰。但在单标的或单槽位耦合状态机（如“持仓中忽略同向/新信号，仅在止损、止盈或反手时切换状态”）中，这一独立性假设不再成立：

```mermaid
flowchart LR
    A["基线路径：入场 s1（持仓至 t2）"] --> B["期间信号 s2 被占位屏蔽"]
    A --> C["t2 正常离场并进入 s3"]
    D["硬过滤删去 s1（m=0）"] --> E["状态机保持空仓，意外放行 s2"]
    E --> F["s2 持仓覆盖 t2，反过来屏蔽 s3"]
```

设基线交易序列为 $T_{\text{base}} = (s_1, s_2, \dots, s_N)$。一旦对 $s_k$ 施加硬过滤（$m_k = 0$）：

1. **状态释放与路径分叉**：原本在 $[t_k^{\text{in}}, t_k^{\text{out}})$ 期间被持仓状态屏蔽的后续信号 $s_{k'}$ 会被放行，进而改变其后的止损位、持仓区间甚至反手方向，最终成交集满足 $T_{\text{hard}} \neq T_{\text{base}} \setminus \{s_k\}$。
2. **混杂归因（Confounded Attribution）**：硬过滤后的收益改善或恶化，混合了“躲开 $s_k$ 本身的效果”与“偶然接住或错过下游 $s_{k'}$ 的路径运气”。在有限样本上，这种偶然分叉极易在回测里制造伪 Alpha，或在实盘出现与回测方向相反的“硬过滤反噬”。
3. **统计检验失效**：当对照组与实验组的成交笔数、持仓时间段均不同步时，逐笔配对检验（如配对 Wilcoxon 或条件分层置换检验）失去共同样本对齐基础。

---

## 2. 零路径偏移不变量与几何复利数学

为消除路径分叉，从业者工程实践（*practitioner/empirical*）将策略解耦为两层：**路径层**（严格保持基线入场、离场、止损与反手状态转移 100% 不变）与**敞口层**（仅对满足特定条件的交易缩放名义仓位系数 $m_i > 0$）。

### 2.1 条件缩仓的几何复利判据

设策略基础杠杆为 $L > 0$，某低质子状态桶 $B$ 内的单笔基础收益率（已扣按比例计提的交易摩擦）具有均值 $\mu_B$ 与正方差 $\sigma_B^2 > 0$，且满足 $1 + L m r_i > 0$。沿用连续时间几何复利二阶近似（详见[波动率拖累与杠杆衰减](volatility-drag-and-leverage-decay.md)）：

$$g(L m) \approx L m \mu_B - \frac{1}{2} L^2 m^2 \sigma_B^2$$

在状态桶 $B$ 内，将仓位系数由 $m = 1$ 下调至 $m \in (0, 1)$ 带来的单期对数增长率增量 $\Delta g = g(L m) - g(L)$ 为：

$$\Delta g = L(m - 1)\mu_B - \frac{1}{2} L^2 (m^2 - 1)\sigma_B^2 = (1 - m)\left[\frac{1}{2} L^2 (1 + m)\sigma_B^2 - L \mu_B\right]$$

因 $1 - m > 0$ 且 $L > 0$，条件缩仓严格提升几何复利增长率（$\Delta g > 0$）的充要条件为：

$$\frac{\mu_B}{\sigma_B^2} < \frac{1 + m}{2} L$$

据此可清晰区分三种完全不同的经济机制（并避免误判）：

| 子状态桶 $B$ 的特征 | 局部凯利 $L_B^* = \mu_B / \sigma_B^2$ | 条件缩仓 $m \in (0, 1)$ 的效果 | 推荐工程动作 |
| :--- | :---: | :--- | :--- |
| **负期望垃圾桶**（$\mu_B \le 0$） | $L_B^* \le 0$ | 对任意 $m \in (0, 1)$ 均有 $\Delta g > 0$，且 $m$ 越小越好 | 压至**固定最小名义占位单**（或虚拟影子占位） |
| **高波过杠杆桶**（$0 < L_B^* < L$） | $0 < L_B^* < L$ | 当 $m \in (\max(0,\, 2 L_B^*/L - 1),\, 1)$ 时缩仓降低的方差拖累大于损失的算术收益，$\Delta g > 0$（最优系数 $m^* = L_B^*/L \in (0, 1)$）；当 $m = 2 L_B^*/L - 1$ 时 $\Delta g = 0$；若 $m < 2 L_B^*/L - 1$ 会因缩仓过猛反而导致 $\Delta g < 0$ | 离散化条件缩仓（$m \in (\max(0,\, 2 L_B^*/L - 1),\, 1)$，匹配局部波动率与优势） |
| **高优势主升桶**（$L_B^* \ge L$） | $L_B^* \ge L$ | 对任意 $m \in (0, 1)$ 均有 $\Delta g < 0$，缩仓直接损伤复利 | 保持 $m = 1$，严禁误伤 |

> **关键警示（降杠杆幻觉 vs 真实排序力）**：若策略整体本就处于过杠杆区间（$L > L_{\text{all}}^*$），即便**完全随机**挑出一部分交易缩仓，也会因为平均杠杆下降而提升几何增速并压缩最大回撤。因此条件缩仓绝不能只与未降杠杆的 $m \equiv 1$ 曲线对比，必须通过**等平均杠杆静态基线**与[条件分层置换检验](../03-backtesting-validation/monte-carlo-and-permutation-tests.md)证明其具备真实的排序区分力。

---

## 3. 固定最小名义占位单（$O(1)$ 敞口）与虚拟影子状态机

当某个子状态桶被证实为负期望（$\mu_B \le 0$），按账户净值比例缩仓（$m \cdot L \cdot E_t$）虽然减小了失血速度，但其名义亏损仍随复利净值 $E_t$ 线性放大（$O(E_t)$）。此时存在两条等价保持零路径偏移的工程路线（*practitioner/empirical*）：

1. **固定最小名义占位单（Fixed Minimal Notional Placeholder）**：
   - 触发负期望过滤条件时，不取消下单，而是将名义规模固定锁定在交易所允许的最小可成交/可挂保护单名义额度 $N_{\min} = \max(\text{min\_notional},\, q_{\min} \cdot P_t)$（不随净值 $E_t$ 复利增长）。
   - 随着净值 $E_t$ 增长，该类交易的有效杠杆 $L_{\text{eff}}(t) = N_{\min} / E_t \to 0$，风险敞口保持 $O(1)$ 常数级，既近似消除负期望失血，又让交易所真实持仓记录天然充当状态机真相源（适合重启后直接从交易所仓位恢复状态的无状态执行架构）。
2. **内存/数据库虚拟影子状态机（Virtual Shadow State Machine）**：
   - 执行引擎在本地持久化“基线虚拟持仓状态”（完整跟踪虚拟入场价、止损触发与反手切换），对被过滤交易实际向交易所发送 `0` 敞口。
   - **优势**：真正实现零资金暴露、零最小名义摩擦与零碎单残留。
   - **代价**：系统不再满足“交易所持仓即唯一状态真相”，必须承担本地虚拟状态持久化、断电恢复对账与实盘/虚拟状态撕裂的运维复杂度。

### 离散化映射纪律

借鉴 López de Prado (2018, Ch. 10) 的 Bet Sizing 离散化思想，条件缩仓在实盘中应优先采用**少数离散档位**（如 `1.0 / 缩仓档 / 最小占位`）而非对连续噪声指标做高频微调：一方面避免连续阈值过度拟合，另一方面防止持仓期间反复加减仓放大滑点与换手磨损。

---

## 4. 失效条件与常见陷阱

1. **小账户下的 $N_{\min}$ 地板失效**：固定最小名义占位单的渐近优势依赖 $N_{\min} \ll E_t$。若账户本金较小、交易所最小名义额本身已占净值数个百分点以上，所谓“占位单”仍带有显著仓位风险，此时不能将其误当作近似零敞口。
2. **固定手续费与整手取整放大摩擦**：在按笔收取最低佣金的券商（如部分美股/期货通道）或最小变动手数较大的标的上，极小名义占位单的固定费用占比会急剧飙升（详见[离散整手组合取整与最低佣金约束](discrete-portfolio-rounding-and-lot-constraints.md)）；这类市场应优先使用虚拟影子状态机而非实盘发碎单。
3. **交易所碎单、保护单与减仓约束**：部分交易所允许市价开出刚好贴近 `minNotional` 的仓位，但一旦价格小幅不利变动导致持仓名义额跌破门槛，后续挂止损条件单或减仓单可能被拒单，或因币本位扣费残留无法平清的碎单（Dust）。实盘使用最小占位单前必须留出安全倍数余量并实测保护单挂单门槛。
4. **未剥离静态降杠杆的假阳性**：若仅看到“缩仓后最大回撤下降、夏普略升”就直接上线，却未对比**等平均杠杆静态缩仓**或未运行**分层置换检验**，极易把单纯的降杠杆效应误当成条件择时信号。
5. **非单仓/独立槽位策略的过度工程化**：若策略本身是多标的独立开平仓（无状态互斥与占位链），删除低质信号本就不会触发路径分叉，强行保留占位单只会徒增无谓手续费与账户状态复杂度。
6. **把事后回测子桶错当成事前稳健体制**：任何条件缩仓规则都必须由**严格因果（无前视）特征**驱动，并接受跨时间留出与跨标的零重调检验；若只在单一标的某一年碰巧避开几笔亏单，上线后往往沦为纯粹丢弃收益的噪音折价。

---

## 关联卡片

- [三栏位标签 Triple-Barrier 与元标签 Meta-Labeling 框架](../01-foundations/triple-barrier-and-meta-labeling.md)
- [波动率拖累 Volatility Drag、杠杆 ETF 复利损耗与再平衡溢价 / 波动率收割](volatility-drag-and-leverage-decay.md)
- [蒙特卡洛路径重排、块自助法与 White 现实检验](../03-backtesting-validation/monte-carlo-and-permutation-tests.md)
- [止损几何学：固定百分比、ATR 止损、时间止损与追踪锁利的收益分布权衡](stop-loss-geometry-and-tail-cost.md)
- [量价确认与缩量减仓：信息精度、流动性反转与无前视计算](../09-indicators-factors/volume-confirmation-and-low-volume-desizing.md)
- [离散整手组合取整与最低佣金约束](discrete-portfolio-rounding-and-lot-constraints.md)
- [6 层反过拟合与跨标的零重调审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
- [平台无关的量化策略 7 步研究流水线](../08-agent-workflows/quant-research-pipeline.md)
- [分批止盈最优停时、跳跃扩散过冲与多子规则单槽仲裁偏误](optimal-stopping-scaling-out-and-single-slot-arbitration.md)
