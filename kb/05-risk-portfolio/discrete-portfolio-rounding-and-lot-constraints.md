---
id: risk-discrete-portfolio-rounding-and-lot-constraints
title: "连续权重到可成交离散组合：整手、最小名义额、最低佣金与保证金联合取整"
domain: 05-risk-portfolio
subdomain: portfolio-construction
kind: concept
markets: [equities, futures, crypto-perp, crypto-spot, multi-asset]
tags: [portfolio-rounding, lot-size, min-notional, mixed-integer, fixed-cost, rebalance, margin-constraint]
evidence: peer-reviewed
sources:
  - "Lobo, M. S., Fazel, M., & Boyd, S. (2007), Portfolio Optimization with Linear and Fixed Transaction Costs, Annals of Operations Research, 152(1), pp. 341–365"
  - "Practitioner portfolio-construction constraints: exchange lot_size, min_notional, minimum ticket commission, and post-rounding exposure audits"
updated: 2026-12-12
summary: "优化器输出的连续目标权重无法直接下单；逐标的朴素四舍五入在小资金或高单手名义额下会破坏现金/保证金上限并制造严重净敞口漂移，必须按离散整手、最低佣金与敞口容差做联合取整与残差审计。"
---

# 连续权重到可成交离散组合：整手、最小名义额、最低佣金与保证金联合取整

> **核心判断**：组合优化器给出的是连续实数权重 $w^* \in \mathbb{R}^N$，而交易所只接受离散最小步长 $q_i \in \Delta_i \mathbb{Z}$（整手、合约张数）并叠加最小名义额与单笔最低佣金。**逐标的独立 `round()` 看似无害，实则会同时击穿现金/保证金上限、破坏多空市场中性，并把低权小单变成固定费用黑洞**。

---

## 1. 为什么连续最优解一进实盘就变形（非凸本质）

Lobo, Fazel 与 Boyd（2007）指出：仅含线性比例成本、方差与线性敞口约束的单期组合优化是凸问题，可在毫秒级求得全局最优；但一旦叠加真实交易约束，问题立刻失去凸性，演变为组合优化 / 混合整数规划（MIP）：

1. **离散整手与步长（`lot_size` / `qty_step`）**：A 股买入须 100 股整数倍、期货按整张、加密合约有各自 `stepSize`，持仓量满足 $q_i = k_i \Delta_i,\ k_i \in \mathbb{Z}$；
2. **最小名义额与最小变动额（`min_notional`）**：低于交易所最小下单金额的微调会被拒单，或形成不可平仓的“尘埃仓位（dust）”；
3. **固定单笔成本 / 最低佣金（Fixed Ticket Cost）**：如每笔最低佣金 `$1–$5` 或 A 股最低 `5` 元；若按连续权重微调 `$200` 仓位，固定佣金等效单边滑点即高达 `50–250 bps`，直接吃光 Alpha；
4. **现金与保证金硬约束**：取整后的总买入额不得超过可用现金，衍生品多空组合不得超过初始保证金上限：
   $$\sum_{i} \max(0, q_i p_i) \le E_{\text{cash}},\qquad \sum_{i} m_i |q_i| p_i \le E_{\text{margin}} - B_{\text{buf}}$$
5. **净敞口与行业偏离容差**：多空策略要求 $\left|\sum_i q_i p_i\right| / E \le \epsilon_{\text{net}}$，行业权重偏离 $\left|w_g^{\text{disc}} - w_g^*\right| \le \epsilon_{\text{sec}}$。

---

## 2. 数值反例：市场中性组合被朴素 `round()` 打出 `-28.75%` 净空敞口

设资金规模 `$24,000`，目标为 4 只股票等权美元中性组合（每只名义目标 `±$6,000`，理论净敞口 `$0`，总敞口上限 `$24,000`），最小交易单位 `lot_size = 100` 股：

| 标的 | 目标方向与名义额 | 单价 | 1 手名义额 | 连续目标股数 | 朴素 `round()` 股数与金额 | 联合约束解股数与金额 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **A** | `+$6,000` | `$41` | `$4,100` | `+146.34` | `+100` (`+$4,100`) | `+100` (`+$4,100`) |
| **B** | `+$6,000` | `$42` | `$4,200` | `+142.86` | `+100` (`+$4,200`) | `+200` (`+$8,400`) |
| **C** | `-$6,000` | `$37` | `$3,700` | `-162.16` | `-200` (`-$7,400`) | `-100` (`-$3,700`) |
| **D** | `-$6,000` | `$39` | `$3,900` | `-153.85` | `-200` (`-$7,800`) | `-200` (`-$7,800`) |
| **合计** | 净 `$0` / 总 `$24,000` | — | — | — | 多 `$8,300` / 空 `-$15,200`<br>**净敞口 `-$6,900`（`-28.75%`）**<br>总敞口 `$23,500` | 多 `$12,500` / 空 `-$11,500`<br>**净敞口 `+$1,000`（`+4.17%`）**<br>总敞口 `$24,000` |

**教训**：朴素四舍五入恰好把两只高价多头都舍下去、把两只低价空头都入上去，原本设计为 0 Beta 的市场中性策略在实盘悄悄变成了 **`-28.75%` 单边做空大盘**；联合约束取整在严格遵守 `$24,000` 总敞口上限的前提下，将净敞口漂移压缩至 `+4.17%`。

---

## 3. 工程求解阶梯（从百标的小组合到千标的横截面）

| 组合规模与约束复杂度 | 推荐解法 | 核心思路与注意 |
| :--- | :--- | :--- |
| **小规模（$N \le 50$，如 CTA 期货/核心 ETF）** | **混合整数二次规划（MIQP）** 或有限枚举 | 直接在整数格点 $k_i \in \{\lfloor q_i^*/\Delta_i \rfloor, \lceil q_i^*/\Delta_i \rceil\}$ 上最小化追踪误差 + 净敞口惩罚，同时硬约束现金/保证金；候选空间通常极小。 |
| **中大规模（$N = 50\text{–}1000+$，如股票多因子）** | **Lobo–Fazel–Boyd 序列重加权凸松弛 + 贪心残差配平** | (1) 凸阶段先通过迭代重加权 $\ell_1$ 稀疏化剔除会被固定佣金吞噬的小仓位；(2) 全标的先向零截断取整保证不超现金/保证金；(3) 在残余现金与敞口预算内，按“单位资金对追踪误差（或净敞口失衡）的边际改善”贪心补加 1 手，直到预算耗尽或改善低于交易成本死区。 |
| **小资金 / 高单手门槛冲突** | **降维缩池（Cardinality Reduction）** | 当账户资金 $E < 20 \times \text{median}(\text{1 手名义额})$ 时，任何取整算法都无法精确跟踪 50 只分散权重；正确解是**事前缩减持仓标的数量或改用支持碎股/微型合约的标的**。 |

### 3.1 极简可复用校验与配平骨架（Python）

```python
def audit_discrete_portfolio(targets, qty, prices, lot_sizes, equity, gross_cap):
    """核查取整后四项硬不变量：整手合法、总敞口/现金上限、净敞口漂移、最大单标的权重偏离。"""
    assert all(q % step == 0 for q, step in zip(qty, lot_sizes)), "lot_size violation"
    notionals = [q * p for q, p in zip(qty, prices)]
    long_val = sum(v for v in notionals if v > 0)
    short_val = sum(-v for v in notionals if v < 0)
    gross = long_val + short_val
    net = long_val - short_val
    max_w_err = max(abs(v - t) / equity for v, t in zip(notionals, targets))
    return {
        "gross": gross,
        "gross_ok": gross <= gross_cap + 1e-9,
        "net_pct": round(net / equity * 100.0, 2),
        "cash_residual_pct": round((gross_cap - gross) / equity * 100.0, 2),
        "max_weight_drift_pct": round(max_w_err * 100.0, 2),
    }

targets = [6000, 6000, -6000, -6000]
prices = [41.0, 42.0, 37.0, 39.0]
lots = [100, 100, 100, 100]
print("naive:", audit_discrete_portfolio(targets, [100, 100, -200, -200], prices, lots, 24000, 24000))
print("joint:", audit_discrete_portfolio(targets, [100, 200, -100, -200], prices, lots, 24000, 24000))
```

---

## 4. 下单前四项强制校核清单

1. **现金与保证金留白**：预留价格滑点缓冲（如 1%–2% 现金/可用保证金），防止按昨日收盘价刚好卡满上限、开盘高开 1% 即触发拒单或保证金不足；
2. **交易成本死区过滤（No-Trade Band）**：仅当 `|目标离散张数 - 当前张数| × 单价` 超过最低佣金与换手阈值（配合[交易缓冲区卡](buffering-and-turnover-speed-limit.md)）时才发单；
3. **取整后敞口再审计**：在订单网关提交前复算净敞口、行业/风格偏离、单标的上限与剩余现金，超容差直接告警并拒发；
4. **回测同口径化**：对小资金账户或期货 CTA，回测器本身必须启用相同 `lot_size` 与最低佣金离散化——用连续权重回测小资金期货，会严重高估分散化与夏普。

---

## 5. 失效方式与反面证据

1. **小资金硬塞宽截面**：用 `$20,000` 跑 30 只美股/A 股多因子，取整误差本身就会主导组合方差，此时继续精细化协方差矩阵或优化器毫无意义；
2. **只按绝对美元误差取整而忽略风险权重**：高波动小盘股与低波动债券同样偏离 `$1,000`，对组合波动率与因子敞口的冲击相差数倍，贪心补余目标函数应以风险加权追踪误差 $(w - w^*)^\top \Sigma (w - w^*)$ 或净敞口残差为准；
3. **盘中价格漂移导致“整手可行解过期”**：按前收盘价算出的满仓整手单，在隔夜跳空后可能同时击穿买方现金上限与卖方融券额度；必须在发单前用实时最新盘口价重跑可行性校验；
4. **反面陷阱——把零碎尾仓留成不可平尘埃**：加密现货或分红送股产生的低于 `min_notional` 尾仓若未在 OMS 单独记账，会导致对账循环反复报“仓位不一致”并无限重试平仓。

---

## 关联卡片

- [多期凸优化与交易净额化（Gârleanu–Pedersen / Boyd MPC）](multi-period-portfolio-optimization-and-transaction-costs.md)
- [交易缓冲区与换手速度限制](buffering-and-turnover-speed-limit.md)
- [期货与永续合约保证金仓位计算](futures-and-margin-sizing.md)
- [滑点分解与交易成本分析（TCA）](../04-execution-microstructure/slippage-decomposition-tca.md)
- [港股量化微结构：牛熊证 MCE 残值与对冲冲击、CAS 两阶段价限与阶梯价位表新规](../04-execution-microstructure/hkex-microstructure-cbbc-mce-cas-and-trading-frictions.md)
- [定点算术与确定性舍入：float64 失效、加宽溢出证明与 RoundingVariance 记账](../06-research-systems/fixed-point-arithmetic-and-deterministic-rounding.md)
