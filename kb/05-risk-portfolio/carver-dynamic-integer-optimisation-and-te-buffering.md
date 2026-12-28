---
id: risk-carver-dynamic-integer-optimisation-and-te-buffering
title: "Carver 动态整数仓位优化（Dynamic Optimisation）与跟踪误差缓冲"
domain: 05-risk-portfolio
subdomain: portfolio-construction
kind: strategy
markets: [futures, crypto-perp, multi-asset]
tags: [carver, pysystemtrade, dynamic-optimisation, integer-sizing, greedy-algorithm, tracking-error-buffer, small-capital]
evidence: practitioner
sources:
  - "Carver, R. (2021-10), Mr Greedy and the tale of minimum tracking error (qoppac.blogspot.com/2021/10/mr-greedy-and-tale-of-minimum-tracking.html, linked from pysystemtrade/docs/production_strategy_changes.md)"
  - "robcarver17/pysystemtrade@bbf5cf8: systems/provided/dynamic_small_system_optimise/{greedy_algo.py,buffering.py,optimisation.py}, systems/provided/static_small_system_optimise/optimise_small_system.py, sysdata/config/defaults.yaml"
updated: 2026-12-28
summary: "解析 pysystemtrade 中小资金离散整数仓位优化机制：以跟踪误差加影子成本为目标逐手贪心搜索，叠加超额跟踪误差缩放缓冲与 0.125/max_pos² 静态离散惩罚，解决最小手数/名义门槛下的多标的配仓失真。"
---

# Carver 动态整数仓位优化（Dynamic Optimisation）与跟踪误差缓冲

> **核心判断**：中小资金在多资产系统里最大的隐性损耗不是选错信号，而是**最小合约手数/名义下单门槛导致连续目标权重无法买齐**——朴素逐标的四舍五入要么长期空仓，要么因跨品种相关性抵消失效而爆表。Rob Carver 在 `pysystemtrade` 中用**跟踪误差（Tracking Error）+ 影子交易成本 + 逐手贪心整数搜索 + 跟踪误差缓冲缩放**，把离散取整问题转化为可在线执行的凸代理优化。

---

## 1. 静态离散惩罚：先看清“小资金到底值不值得上这个品种”

在 `pysystemtrade@bbf5cf8` 的 `static_small_system_optimise/optimise_small_system.py`（L302–314）中，作者为单品种最大可持有整数手数 `max_pos` 给出了闭式净夏普近似：

$$\text{NetSR} = 0.5 - (\text{turnover} \times \text{SR\_cost} \times m_{\text{cost}}) - \text{size\_penalty}(\text{max\_pos})$$

$$\text{size\_penalty}(p) = \begin{cases} 9999, & p < 0.5 \\ \dfrac{0.125}{p^2}, & p \ge 0.5 \end{cases}$$

| 最大整数仓位 `max_pos` | 离散取整夏普惩罚 `0.125 / max_pos²` | 含义 |
| :---: | :---: | :--- |
| `< 0.5` | **`9999`** | 直接淘汰（资本连半手都配不起） |
| `1` | **`0.125`** | 仅离散化就吃掉 1/4 的名义夏普（`0.5`） |
| `2` | `0.03125` | 开始进入可容忍区 |
| `3` | `0.01389` | 损耗显著收敛 |
| `5` | `0.00500` | 近似连续仓位 |
| `10` | `0.00125` | 离散损耗几乎可忽略 |

---

## 2. 贪心整数优化目标与算法（`greedy_algo.py` & `optimisation.py`）

1. **优化目标函数**（`optimisation.py` L219–265）：令 $\mathbf{w}$ 为当前候选整数仓位对应的权重向量、$\mathbf{w}^*$ 为连续最优目标权重、$\mathbf{w}_0$ 为上一期实际权重、$\Sigma$ 为收缩后协方差矩阵（`defaults.yaml` L330 默认 `shrink_instrument_returns_correlation: 0.5`）：

$$J(\mathbf{w}) = \underbrace{\sqrt{(\mathbf{w} - \mathbf{w}^*)^\top \Sigma (\mathbf{w} - \mathbf{w}^*)}}_{\text{Tracking Error（风险空间偏离）}} + \underbrace{\lambda_{\text{shadow}} \sum_i c_i \left|w_i - w_{0,i}\right|}_{\text{影子交易成本}} + \text{Penalty}_{\text{constraint}}(\mathbf{w})$$

   - `sysdata/config/defaults.yaml`（L326–330）默认参数：`shadow_cost: 50`、`cost_multiplier: 1.0`、`tracking_error_buffer: 0.0125`、`shrink_instrument_returns_correlation: 0.5`。
   - **源码边界提醒**：`buffering.py`（L8–9）dataclass 默认值存在尾逗号笔误（`trade_shadow_cost: float = (10,)`、`tracking_error_buffer: float = (0.02,)` 实际变成了单元素 tuple），生产调用依赖 `defaults.yaml` 显式传入标量覆盖，自行复用代码时务必显式传参。

2. **逐手贪心搜索**（`greedy_algo.py` L6–90）：
   - 从起点权重（全 0 或满足下界约束的最小值）出发；
   - 每轮沿目标符号方向 `direction[i]` 对尚未触达上下界的品种 $i$ 试探 **增加 1 手**（`temp_step[i] += per_contract_value[i] * direction[i]`）；
   - 选择使 $J(\mathbf{w})$ 下降最大的单步更新并迭代，直至任何单步增量均无法降低目标函数为止。
   - **为何优于逐标的 `round()`**：贪心器利用 $\Sigma$ 看全局风险替代性——当某个大合约因资金不够无法买入时，它会自动在相关品种中多配 1 手微合约去近似填补组合风险缺口。

---

## 3. 跟踪误差缓冲与部分执行缩放（`buffering.py`）

与单品种 `10%` 无交易带不同，组合层使用**两级跟踪误差缓冲**（`optimisation.py` L107–217、`buffering.py` L15–65）：

1. **前置死区**：若上一期持仓相对连续目标权重 $\mathbf{w}^*$ 的跟踪误差 $\text{TE}_{\text{prior}} < \text{buffer}$（默认 `0.0125`），**整批零交易**；
2. **部分执行缩放（超额比例调仓）**：当超过缓冲后跑完贪心优化得到整数目标 $\mathbf{w}_{\text{opt}}$，再计算当前持仓相对 $\mathbf{w}_{\text{opt}}$ 的跟踪误差 $\text{TE}_{\text{opt}}$，仅执行超额比例：

$$\text{adj\_factor} = \max\!\left(0,\ \frac{\text{TE}_{\text{opt}} - \text{buffer}}{\text{TE}_{\text{opt}}}\right)$$

$$\mathbf{w}_{\text{new}} = \mathbf{w}_0 + \operatorname{round}_{\text{contract}}\!\big(\text{adj\_factor} \cdot (\mathbf{w}_{\text{opt}} - \mathbf{w}_0)\big)$$

---

## 4. 失效方式与反面证据

1. **贪心局部最优与非凸约束**：逐手贪心只能沿固定方向单调增减，在严格名义杠杆上限或跨品种净敞口等强约束下可能卡在次优整数解（不同于全局 MILP 混合整数规划）。
2. **协方差矩阵非半正定异常**：`optimisation.py`（L241–246）显式检测 `track_error_var < 0` 并抛出 `Negative covariance when optimising!` 熔断；实盘若多资产缺失值不对齐或相关性估计未充分收缩，会直接阻断当日调仓。
3. **小资金加密/微合约迁移边界**：在 `$1,000–$10,000` 账户跑永续合约时，若最小下单名义金额相对总资金过大（如 `max_pos < 2`），仍需按 `0.125 / p²` 惩罚先行裁掉低性价比高门槛标的，而不是指望贪心优化凭空消除离散损耗。
4. **高 `shadow_cost` 滞后风险**：调大 `shadow_cost` 或 `tracking_error_buffer` 虽显著压低换手，但在快跌崩盘初期会延缓组合减仓，需与独立风控硬上限/熔断器解耦。

---

## 关联卡片

- [PySystemTrade 架构评析：Rob Carver 模块化期货 CTA 研究到生产全链路](../06-research-systems/pysystemtrade-architecture.md)
- [调仓缓冲区 No-Trade Band 与交易成本“限速规则”](buffering-and-turnover-speed-limit.md)
- [离散整手组合取整与最低佣金约束](discrete-portfolio-rounding-and-lot-constraints.md)
- [Rob Carver 手工分层配权法（Handcrafting Portfolio Weights）](carver-handcrafting-portfolio-weights.md)
- [Rob Carver 信号标准化、封顶与分散乘数 FDM/IDM 框架](carver-forecast-scaling-and-idm.md)
