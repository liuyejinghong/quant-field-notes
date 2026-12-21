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
  - "Rockafellar & Uryasev (2000), Optimization of Conditional Value-at-Risk, The Journal of Risk 2(3):21–42（Crossref 元数据列 21–41）, https://doi.org/10.21314/JOR.2000.038"
  - "Acerbi & Székely (2014), Backtesting Expected Shortfall, Risk 27(11):76–81；同主题 MSCI Research Insight white paper（Oct 2014）"
  - "Fissler & Ziegel (2016), Higher order elicitability and Osband's principle, Annals of Statistics 44(4):1680–1707, https://doi.org/10.1214/16-AOS1439"
  - "BCBS (2019), Minimum capital requirements for market risk, d457, January 2019 (corrected 25 Feb 2019), effective 1 January 2022"
  - "Gneiting (2011)（ES 单独不可引出的前人结果，转述见 §2.2）"
updated: 2026-12-21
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

条件风险价值（CVaR，又称 Expected Shortfall, ES）衡量最坏 $1-\alpha$ 尾部的**平均损失**。一般（含离散原子）定义以分位积分式或 R-U 凸优化为准：

$$\text{CVaR}_\alpha(L) = \frac{1}{1-\alpha} \int_\alpha^1 \text{VaR}_u(L)\,du = \min_{\zeta\in\mathbb{R}}\left\{\zeta+\frac{1}{1-\alpha}\mathbb{E}\left[(L-\zeta)^+\right]\right\}$$

当损失分布 $L$ 在 $\mathrm{VaR}_\alpha$ 处连续（无原子）时，上式等于 $\mathbb{E}[L\mid L\ge \mathrm{VaR}_\alpha]$；存在原子时，直接取含 $\ge$ 的简单条件期望会与分位积分/R-U 值不同（情景 C 的 `51.9045` vs `101.8090` 见 §5 第 4 条）。

### 2.1 一致性、凸优化表示与 Euler 边际分解

- **满足一致性风险度量（Coherent Risk Measure）四公理**：单调性、平移不变性、正齐次性、**次可加性**（分散化必降风险）。
- **Rockafellar–Uryasev 辅助变量表示**：引入自由辅助变量 $\zeta$（最优值即 $\text{VaR}_\alpha$，在离散/平坦尾部分位数处可落在分位区间内），把 CVaR 写成可嵌入线性规划的目标：

$$\text{CVaR}_\alpha(L) = \min_{\zeta \in \mathbb{R}} \left\{ \zeta + \frac{1}{1-\alpha} \mathbb{E}\left[(L - \zeta)^+\right] \right\}, \qquad (x)^+ = \max(x, 0)$$

  组合权重线性进入目标后即为标准 LP/凸优化，可直接用于 CVaR 最小化与带尾部风险约束的配置。
- **Euler 边际 ES 分解**：ES 为正齐次风险度量，在可微（或连续分布）情形下满足

$$\text{CVaR}_\alpha(L(w)) = \sum_i w_i \frac{\partial \text{CVaR}_\alpha(L(w))}{\partial w_i}, \qquad \frac{\partial \text{CVaR}_\alpha}{\partial w_i} = \mathbb{E}\left[ L_i \mid L > \text{VaR}_\alpha \right]$$

  离散经验分布存在结（ties）与分位点非唯一时，导数应取方向导数/次梯度并用有限差分核对总量守恒（见第 4 节算例）。

### 2.2 可引出性归因：ES 单独不可引出 ≠ Fissler–Ziegel 的结论

- **ES 单独不可引出是前人结果**（如 Gneiting 2011 及 Acerbi & Székely 2014 的转述）：不存在以真 ES 为唯一最小值点的严格一致评分函数（strictly consistent scoring function），故不能像 VaR 那样用单一一致评分做模型排序。
- **Fissler & Ziegel (2016)** 研究高阶可引出性与 Osband 原则，给出严格一致评分函数存在的必要/充分条件，并证明一维不可引出泛函可作为高阶可引出泛函的分量；其核心应用结论是 **二元组 $(\text{VaR}, \text{ES})$ 在温和条件下联合可引出**。因此 ES 的模型比较与回测应采用联合评分损失（如 [分位数回归与 CAViaR](../01-foundations/quantile-regression-caviar-and-tail-modeling.md) 中的 FZ0），而不是把“ES 单独不可引出”误归给该文或误读成 ES 无法检验。

### 2.3 ES 不可引出 ≠ 不可回测：Acerbi–Székely 三类非参数检验

Acerbi & Székely (2014) 提出三类 model-free 非参数 ES 回测（以 MSCI white paper Oct 2014 表述为准，Risk 刊出版本的具体措辞/编号可能略有差异）：

1. **Test 1（$Z_1$ 类）**：条件于 VaR 例外样本，检验例外后的损失幅度是否与 ES 预测匹配。
2. **Test 2（$Z_2$ 类）**：直接用例外频率与幅度构造统计量，不要求例外独立性。
3. **Test 3（$Z_3$ 类）**：基于概率积分变换（PIT）秩的尾部检验，对 ES 预测做整体校准。

**关键区分**：elicitability 属于“用什么评分函数做模型选择/排序”的问题，回测属于“预测是否被数据拒绝”的假设检验问题；ES 不可单独引出**不等于**不可回测。论文以 $\alpha=2.5\%$（即 97.5% 置信水平）的 ES 为例，FRTB 延续该口径。

### 2.4 BCBS d457（2019）监管口径与边界

- **MAR10.18**：ES 定义为超过 VaR 置信水平的所有潜在损失的平均值；**MAR33.3**：计算 ES 使用 97.5th percentile 的单尾置信水平（one-tailed confidence level）。
- **MAR32.18 / MAR32.19**：IMA 交易台回测同时监控 97.5% 与 99% 分位；97.5% 档达到 **30 次**例外（原文 *30 exceptions*）或 99% 档超过 **12 次**例外，即触发回退至标准法（standardised approach）。
- **口径边界**：d457 是银行市场风险 IMA 的审慎监管标准（2019 年 1 月发布、2019-02-25 更正、2022-01-01 生效），**不是加密资产账户的监管要求**；且 97.5% ES 不能在所有分布下等同于 99% VaR，不得把监管阈值直接套用到个人/加密策略的停机线。

---

## 3. 历史模拟、参数法与压力测试框架

| 维度 | 参数法（正态假设） | 历史模拟法（Historical） | 压力测试（Stress Testing） |
| :--- | :--- | :--- | :--- |
| **核心假设** | 收益服从正态分布 | 未来极端分布重复历史样本 | 主动构造跨制度、非线性极端冲击 |
| **厚尾与偏度捕捉** | 极差（严重低估尾部） | 依赖样本窗口是否包含危机 | 极强（显式注入黑天鹅情景） |
| **适用范围** | 日常线性资产粗略估算 | 常规风控监控 | 保证金安全垫、极端流动性枯竭测试 |

历史模拟/ES 的尾部外推还可结合极值理论（POT/GPD、Copula 尾部相依），推导与拟合细节不在此重复，见 [极值理论 EVT、肥尾分布与 Copula 尾部相依](../01-foundations/extreme-value-theory-and-copulas.md)。

### 实盘压力测试必测三类情景
1. **历史危机重演（Historical Replay）**：2008 雷曼、2020.03 全球流动性踩踏、2022 LUNA/FTX、2024.08 日元套息平仓冲击。
2. **结构性假设情景（Hypothetical Shocks）**：全资产相关性瞬间升至 $0.9$、隐含/实现波动率翻倍、交易所盘口深度萎缩 80% + 滑点放大 5 倍。
3. **反向压力测试（Reverse Stress Test）**：倒推“什么程度的连续跳空或相关性崩塌会导致账户触发强平或净值跌破 30%”。

---

## 4. 纯 Python / numpy 验算：同 VaR 不同 CVaR 与 R-U 目标函数

```python
import numpy as np

def var_es(losses, alpha=0.99):
    x = np.sort(np.asarray(losses, dtype=float))
    k = int(np.ceil(alpha * len(x))) - 1
    var = x[k]
    es = var + np.mean(np.maximum(x - var, 0.0)) / (1.0 - alpha)
    return var, es

def ru_obj(zeta, losses, alpha=0.99):
    x = np.asarray(losses, dtype=float)
    return zeta + np.mean(np.maximum(x - zeta, 0.0)) / (1.0 - alpha)

head = np.concatenate([np.zeros(980), np.full(10, 2.0)])  # 1000 等概率情景
scen = {
    "A": np.concatenate([head, np.full(10, 2.01)]),
    "B": np.concatenate([head, np.full(10, 3.00)]),
    "C": np.concatenate([head, np.full(9, 2.01), [1000.0]]),
}
grid = np.linspace(1.5, 3.2, 170001)
for name, L in scen.items():
    var, es = var_es(L)
    vals = np.array([ru_obj(z, L) for z in grid])
    mask = np.isclose(vals, vals.min(), rtol=0, atol=1e-9)
    print(name, f"VaR99={var:.4f} CVaR99={es:.4f}",
          f"RU_min_zeta=[{grid[mask][0]:.4f},{grid[mask][-1]:.4f}] RU_min_obj={vals.min():.4f}",
          f"E_ge={L[L >= var].mean():.4f}")

L1 = np.array([0.0] * 8 + [0.5, 1.5])
L2 = np.array([0.0] * 8 + [1.5, 2.5])
def es_w(a, b):
    return var_es(a * L1 + b * L2, alpha=0.8)[1]
w1, w2, eps = 0.5, 0.5, 1e-4
g1 = (es_w(w1 + eps, w2) - es_w(w1 - eps, w2)) / (2 * eps)
g2 = (es_w(w1, w2 + eps) - es_w(w1, w2 - eps)) / (2 * eps)
euler = w1 * g1 + w2 * g2
print(f"euler_sum={euler:.6f} es={es_w(w1, w2):.6f} diff={abs(euler - es_w(w1, w2)):.2e}")
```

实测输出：

```text
A VaR99=2.0000 CVaR99=2.0100 RU_min_zeta=[2.0000,2.0100] RU_min_obj=2.0100 E_ge=2.0050
B VaR99=2.0000 CVaR99=3.0000 RU_min_zeta=[2.0000,3.0000] RU_min_obj=3.0000 E_ge=2.5000
C VaR99=2.0000 CVaR99=101.8090 RU_min_zeta=[2.0000,2.0100] RU_min_obj=101.8090 E_ge=51.9045
euler_sum=1.500000 es=1.500000 diff=1.65e-13
```

三情景的 99% VaR 完全相同（2.0000），但 CVaR 从 2.0100 到 101.8090（C/A 约 **50.65 倍**）；各情景 R-U 目标函数最小值与 CVaR 数值一致（2.0100 / 3.0000 / 101.8090），最小点 $\zeta^*$ 在离散平坦区形成区间 `[2.0000,2.0100]` / `[2.0000,3.0000]` / `[2.0000,2.0100]` 而非单点，故验算按 `np.isclose(..., rtol=0, atol=1e-9)` 输出整个最小点区间。对两组资产损失做有限差分验证，$\sum_i w_i \partial \text{ES}/\partial w_i = \text{ES}$（如 $w=(0.5,0.5)$、$\alpha=0.8$ 时均为 1.5000，差约 $1.65\times10^{-13}$），确认 Euler 分解与正齐次性。

---

## 5. 失效方式与局限边界

1. **后验样本不足（Data Sparsity）**：99% 或 99.5% CVaR 仅由过去一年中最差的 1–2 个交易日决定，样本极度稀疏，估计方差极大（需用 Cornish-Fisher 展开、极值理论 EVT 或更长危机样本缓解）。
2. **波动率聚集滞后**：平静期滚动 250 日历史 CVaR 会不断缩小，诱导组合在低波顶部加杠杆；一旦危机爆发，滚动窗口反应过慢。
3. **流动性与强平反馈未建模**：静态 CVaR 假设头寸可以按收盘价无冲击平仓，忽略了全市场同时去杠杆时的踩踏滑点与交易所 ADL/强平机制。
4. **离散分布分位点、原子与导数不唯一**：经验分布存在大量相同损失值时，VaR 定义含 `>` 与 $\le$ 差异，`E[L | L >= VaR]` 与分位积分/R-U 定义不一致，且 ES 在分位点处的次梯度不唯一。例如情景 C 中 VaR=2.0000、原子概率 1%，直接取 $\mathbb{E}[L\mid L\ge \mathrm{VaR}]$ 得 51.9045，而分位积分/R-U 的 CVaR 为 101.8090；Euler 分配必须固定结处理规则并核对贡献求和守恒。
5. **回测检验的模型风险与多重检验**：非参数 ES 回测依赖 VaR 例外或 PIT 秩的统计行为，阈值/窗口选择会带来拒绝率失真；多策略/多模型比较仍需多重检验校正，且监管阈值不能替代加密实盘的流动性压力测试。

---

## 关联卡片

- [危机中的相关性趋 1 陷阱与真正低相关多策略组合构建](correlation-breakdown-and-diversification.md)
- [分层回撤熔断机制 vs 净值曲线择时陷阱](drawdown-circuit-breakers-and-exit.md)
- [期货与永续合约保证金仓位计算：名义杠杆、维持保证金缓冲与跨币种联合保证金](futures-and-margin-sizing.md)
- [分位数回归与 CAViaR：Pinball 损失、动态 VaR、分位交叉修正与 (VaR, ES) 联合评分](../01-foundations/quantile-regression-caviar-and-tail-modeling.md)
- [极值理论 EVT、肥尾分布与 Copula 尾部相依](../01-foundations/extreme-value-theory-and-copulas.md)
- [国债现券-期货基差与资金套利](../02-strategies/multi-asset/treasury-cash-futures-basis-and-fi-arbitrage.md)
- [案例尸检：LTCM 1998（高杠杆收敛套利）](../07-postmortems-cases/case-ltcm-1998.md)
