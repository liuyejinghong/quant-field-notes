---
id: risk-var-cvar-and-stress-testing
title: "VaR 的次可加性缺陷、条件风险价值 CVaR/ES 与压力测试框架"
domain: 05-risk-portfolio
subdomain: tail-risk
kind: concept
markets: [multi-asset, equities, futures, crypto-perp]
tags: [var, cvar, expected-shortfall, tail-risk, stress-testing, coherent-risk]
evidence: peer-reviewed
sources:
  - "Artzner, Delbaen, Eber & Heath (1999), Coherent Measures of Risk"
  - "Rockafellar & Uryasev (2000), Optimization of Conditional Value-at-Risk"
  - "Basel III Fundamental Review of the Trading Book (FRTB)"
updated: 2026-12-11
summary: "VaR 不满足次可加性且对尾部形状盲视，可能惩罚分散化并掩盖爆仓风险；CVaR（期望损失）是一致性风险度量，实盘需叠加历史与假设情景压力测试。"
---

# VaR 的次可加性缺陷、条件风险价值 CVaR/ES 与压力测试框架

> **核心判断**：VaR 只告诉你“正常情况下最多亏多少”，却刻意忽略了“一旦击穿阈值会亏多惨”；在厚尾、期权或高杠杆策略中，用 VaR 管风控甚至会**鼓励交易员把风险藏在 99% 分位数之外的尾部**，必须用一致性风险度量 **CVaR（Expected Shortfall）** 与**极端情景压力测试**补齐。

---

## 1. VaR 的三大致命缺陷

给定置信水平 $\alpha \in (0, 1)$（如 99%），日度风险价值 $\text{VaR}_\alpha$ 定义为损失分布 $L$ 的 $\alpha$ 分位数：

$$\text{VaR}_\alpha(L) = \inf \{ x \in \mathbb{R} : P(L > x) \le 1 - \alpha \}$$

1. **违背次可加性（Non-Subadditivity）**：对于厚尾或离散违约资产，可能出现 $\text{VaR}_\alpha(A + B) > \text{VaR}_\alpha(A) + \text{VaR}_\alpha(B)$，即合并两个组合反而显示“风险更大”，违背分散化基本公理。
2. **尾部形状盲视**：两个策略的 99% 日 VaR 都是 $-2\%$，但 A 策略在剩余 1% 极端日平均亏 $-2.5\%$，B 策略（如裸卖深度虚值期权）平均亏 $-45\%$，VaR 对此完全无感。
3. **非凸性**：无法直接作为线性/凸规划的目标或约束进行组合优化。

---

## 2. CVaR / Expected Shortfall（期望损失）

条件风险价值（CVaR，又称 Expected Shortfall, ES）衡量在损失超过 $\text{VaR}_\alpha$ 的条件下的**平均尾部损失**：

$$\text{CVaR}_\alpha(L) = \mathbb{E}\left[ L \mid L \ge \text{VaR}_\alpha(L) \right] = \frac{1}{1-\alpha} \int_\alpha^1 \text{VaR}_u(L)\, du$$

- **满足一致性风险度量（Coherent Risk Measure）四公理**：单调性、平移不变性、正齐次性、**次可加性**（分散化必降风险）。
- **凸优化友好（Rockafellar-Uryasev 定理）**：可通过引入辅助变量 $\zeta$ 将最小化 CVaR 转化为标准线性规划（LP），直接嵌入组合权重优化器。
- **动态无分布建模与联合评分**：若不愿假设正态/厚尾参数分布，可用分位数回归与 CAViaR 直接递归追踪时变 $\text{VaR}_t$；同时需注意 Fissler & Ziegel (2016) 证明 ES **单独不可引出**（无唯一严格一致评分函数），对 ES 的模型比较与回测必须采用 (VaR, ES) 联合评分损失（如 FZ0），详参 [分位数回归与 CAViaR](../01-foundations/quantile-regression-caviar-and-tail-modeling.md)。
- **监管与行业转向**：Basel III 交易账簿基本审查（FRTB）已正式用 97.5% ES 取代 99% VaR 作为市场风险资本计量核心。

---

## 3. 历史模拟、参数法与压力测试框架

| 维度 | 参数法（正态假设） | 历史模拟法（Historical） | 压力测试（Stress Testing） |
| :--- | :--- | :--- | :--- |
| **核心假设** | 收益服从正态分布 | 未来极端分布重复历史样本 | 主动构造跨制度、非线性极端冲击 |
| **厚尾与偏度捕捉** | 极差（严重低估尾部） | 依赖样本窗口是否包含危机 | 极强（显式注入黑天鹅情景） |
| **适用范围** | 日常线性资产粗略估算 | 常规风控监控 | 保证金安全垫、极端流动性枯竭测试 |

### 实盘压力测试必测三类情景
1. **历史危机重演（Historical Replay）**：2008 雷曼、2020.03 全球流动性踩踏、2022 LUNA/FTX、2024.08 日元套息平仓冲击。
2. **结构性假设情景（Hypothetical Shocks）**：全资产相关性瞬间升至 $0.9$、隐含/实现波动率翻倍、交易所盘口深度萎缩 80% + 滑点放大 5 倍。
3. **反向压力测试（Reverse Stress Test）**：倒推“什么程度的连续跳空或相关性崩塌会导致账户触发强平或净值跌破 30%”。

---

## 4. 失效方式与局限边界

1. **后验样本不足（Data Sparsity）**：99% 或 99.5% CVaR 仅由过去一年中最差的 1–2 个交易日决定，样本极度稀疏，估计方差极大（需用 Cornish-Fisher 展开、极值理论 EVT 或更长危机样本缓解）。
2. **波动率聚集滞后**：平静期滚动 250 日历史 CVaR 会不断缩小，诱导组合在低波顶部加杠杆；一旦危机爆发，滚动窗口反应过慢。
3. **流动性与强平反馈未建模**：静态 CVaR 假设头寸可以按收盘价无冲击平仓，忽略了全市场同时去杠杆时的踩踏滑点与交易所 ADL/强平机制。

---

## 关联卡片

- [危机中的相关性趋 1 陷阱与真正低相关多策略组合构建](correlation-breakdown-and-diversification.md)
- [回撤与崩盘：回撤数学与恢复代价](drawdown-circuit-breakers-and-exit.md)
- [分层回撤熔断机制 vs 净值曲线择时陷阱](drawdown-circuit-breakers-and-exit.md)
- [期货与永续合约保证金仓位计算：名义杠杆、维持保证金缓冲与跨币种联合保证金](futures-and-margin-sizing.md)
- [分位数回归与 CAViaR：Pinball 损失、动态 VaR 与 (VaR, ES) 联合评分](../01-foundations/quantile-regression-caviar-and-tail-modeling.md)
- [国债现券-期货基差与资金套利](../02-strategies/multi-asset/treasury-cash-futures-basis-and-fi-arbitrage.md)
- [案例尸检：LTCM 1998（高杠杆收敛套利）](../07-postmortems-cases/case-ltcm-1998.md)
