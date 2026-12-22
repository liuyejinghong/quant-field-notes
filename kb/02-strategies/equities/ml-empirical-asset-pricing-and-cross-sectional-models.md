---
id: strat-ml-empirical-asset-pricing-cross-sectional
title: "横截面机器学习的资产定价：零基准样本外 R²、IPCA 与无套利 SDF"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [machine-learning, cross-section, asset-pricing, ipca, sdf, gan, out-of-sample-r2, limits-to-arbitrage, microcap]
evidence: peer-reviewed
sources:
  - "Gu, S., Kelly, B., & Xiu, D. (2020). Empirical Asset Pricing via Machine Learning. The Review of Financial Studies, 33(5), 2223–2273."
  - "Kelly, B. T., Pruitt, S., & Su, Y. (2019). Characteristics are Covariances: A Unified Model of Risk and Return. Journal of Financial Economics, 134(3), 501–524."
  - "Chen, L., Pelger, M., & Zhu, J. (2024). Deep Learning in Asset Pricing. Management Science, 70(2), 714–750."
  - "Avramov, D., Cheng, S., & Metzker, L. (2023). Machine Learning vs. Economic Restrictions: Evidence from Stock Return Predictability. Management Science, 69(5), 2587–2619."
  - "Nagel, S. (2021). Machine Learning in Asset Pricing. Princeton University Press."
  - "Liu, P., Wang, M., Xu, Y. & Zhang, H. (2026). *The Hidden Structure of the Factor Zoo: When Asset Pricing Meets Kolmogorov–Arnold.* arXiv:2611.41373 (2026-11-30)"
updated: 2026-12-22
summary: "横截面 ML 的胜负不在模型容量，而在零基准样本外 R²、动态 beta 与无套利 SDF 的经济约束；扣掉微盘/困境股与卖空摩擦后，多数『高 alpha』迅速消失。"
---

# 横截面机器学习的资产定价：零基准样本外 R²、IPCA 与无套利 SDF

> **核心判断**：横截面机器学习真正的分歧点不是“树模型还是神经网络”，而是**评价口径**：先问分母用的是零基准还是均值基准，再问载荷是否随特征动态变化，最后问扣掉微盘集中度、困境股暴露与卖空摩擦后还剩多少。统计显著、样本外 $R^2$ 为正、毛收益漂亮，三者都不等于“可交易的定价结论”。

---

## 1. 三层递进的问题链

横截面 ML 文献看似都在“预测收益”，实际回答的是三个不同层次的问题，混用会导致大量误读。

| 层次 | 提问 | 代表工作 | 能回答 | 不能回答 |
| :--- | :--- | :--- | :--- | :--- |
| 统计预测层 | 给定特征，能否提升样本外预测误差？ | Gu–Kelly–Xiu (2020) | 预测集是否有增量信息 | 组合能否赚钱、能否落地 |
| 载荷/因子层 | 因子暴露是否随可观测特征时变？ | Kelly–Pruitt–Su (2019) 的 IPCA | 动态 beta 与潜因子定价误差 | 因果效应、结构参数 |
| 贴现因子层 | 是否存在与横截面一致的 $M$？ | Chen–Pelger–Zhu (2024) | 无套利约束下的定价核拟合 | $M$ 的经济可解释性、$M>0$ |

第三层最容易被过度解读：矩条件成立是一个**拟合约束**，不是经济学证明。往下每一节都围绕“这一层能说什么、不能说什么”展开。

---

## 2. 零基准样本外 $R^2$：先固定分母

### 2.1 定义与面板约定

对固定的样本外面板 $\mathcal{O}=\{(i,t)\}$（资产集合、时间区间、月度/日度频率、加权方式在评估前一次性固定，不得逐资产改变样本），零基准样本外 $R^2$ 定义为：

$$
R^2_{\mathrm{OOS}}=1-\frac{\sum_{(i,t)\in\mathcal{O}}\left(r_{i,t+1}-\hat r_{i,t+1}\right)^2}{\sum_{(i,t)\in\mathcal{O}} r_{i,t+1}^2}
$$

分母是“始终预测零收益”的误差平方和，因此该指标衡量的是：相对于**不预测**，模型把误差压低了多少。它天然可为负——样本外预测比常数零还差时就会出现负值，这不是程序错误。

均值基准版本换成对样本外均值 $\bar r$ 的偏离：

$$
R^2_{\mathrm{OOS,mean}}=1-\frac{A}{M},\qquad A=\sum_{(i,t)\in\mathcal{O}}\left(r_{i,t+1}-\hat r_{i,t+1}\right)^2,\quad M=\sum_{(i,t)\in\mathcal{O}}\left(r_{i,t+1}-\bar r\right)^2
$$

### 2.2 两个基准的差值恒等式

在**同一残差** $A$ 与**同一样本外均值**下，令 $Z=\sum r_{i,t+1}^2$、样本数 $n=\lvert\mathcal{O}\rvert$，则 $Z=M+n\bar r^2$，于是

$$
R^2_{\mathrm{OOS}}-R^2_{\mathrm{OOS,mean}}=\frac{A}{M}-\frac{A}{Z}=\frac{A\left(Z-M\right)}{MZ}=\frac{A\,n\,\bar r^2}{MZ}\ge 0
$$

这条恒等式给出三条硬性纪律：

1. 在同一面板、同一残差、同一 $\bar r$ 下，零基准数值**不低于**均值基准；因此“用了零基准所以数字更高”本身不构成造假。
2. 若均值基准改用**训练期**均值 $\bar r_{\mathrm{train}}$，则 $M_{\mathrm{train}}=M_{\mathrm{OOS}}+n(\bar r_{\mathrm{OOS}}-\bar r_{\mathrm{train}})^2$，差值符号取决于两项的相对大小，**不可机械换算**。
3. 报告零基准 $R^2$ 时，必须同时报告 $A$、$Z$、$M$、$\bar r$ 与样本外区间；只给一个百分数，读者无法判断口径。

### 2.3 GKX 的口径与量级

Gu–Kelly–Xiu (2020) 报告的 $\approx 0.40\%$ 是**零基准口径的毛样本外 $R^2$**，预测集由三部分拼成：

| 组成 | 维度 | 说明 |
| :--- | :--- | :--- |
| 个股特征本体 | $94$ | 动量、流动性、波动率、估值、盈利等 |
| 特征 × 宏观交互 | $94\times 8$ | 每个特征与 8 个滞后宏观预测变量的两两交互 |
| 行业虚拟变量 | $74$ | 2 位 SIC 行业 |

合计 $94\times(8+1)+74=920$ 维协变量，即 $94\times 9=846$ 维后再加 74 维。在横向比较中，浅层树模型（GBRT/RF）与浅层神经网络（以三层隐藏层网络 NN3 为代表，月度零基准 $R^2_{\mathrm{OOS}}$ 约 $0.40\%$）凭借捕捉特征间非线性交互显著优于简约线性基线（如 OLS-3），居于主导地位的预测变量集中在**价格趋势（动量/反转）、流动性与波动率**三类特征。0.40% 这个量级有三重边界，必须在任何引用处一并说明：

- 它是**零基准**口径，不是 Campbell–Thompson 均值基准口径，也不是样本外均值口径；
- 它是**毛**指标，未扣除交易成本、借券费、冲击成本与卖空约束；
- 它是特定特征集、特定频率、特定样本期下的结果，不构成“ML 一定战胜 OLS”的结论。

---

## 3. IPCA：把静态特征变成动态载荷

### 3.1 模型与两个交替步骤

IPCA（instrumented principal component analysis）把“因子载荷是常数”放宽为“载荷是可观测特征的函数”：

$$
r_{i,t+1}=z_{i,t}'\Gamma_\alpha+z_{i,t}'\Gamma_\beta f_{t+1}+\varepsilon_{i,t+1}
$$

其中 $z_{i,t}$ 是特征向量，$\Gamma_\beta$ 是特征到载荷的映射，$f_{t+1}$ 是潜因子收益。在受限设定（$\Gamma_\alpha=0$）下，给定 $\Gamma_\beta$ 时因子步是逐期的横截面回归：

$$
f_{t+1}=\left(\Gamma_\beta' Z_t'Z_t\Gamma_\beta\right)^{-1}\Gamma_\beta' Z_t' r_{t+1}
$$

给定 $f$ 时（受限模型 $\Gamma_\alpha=0$ 的标量演示形式），载荷步是跨期回归：

$$
\Gamma_\beta\leftarrow\frac{\sum_t f_{t+1}\, Z_t'r_{t+1}}{\sum_t f_{t+1}^2\, Z_t'Z_t}
$$

两步交替即交替最小二乘（ALS）。工程实现上有三个必须处理的守卫：

1. $\Gamma_\beta'Z_t'Z_t\Gamma_\beta$ 在秩亏或强共线时奇异，必须降秩或加小的岭惩罚；
2. ALS 只保证目标函数单调不增，**不保证全局唯一**，必须多起点初始化并检查收敛；
3. 单期横截面（$T=1$）时，仅能识别复合项 $Z_t(\Gamma_\alpha+\Gamma_\beta f_{t+1})$，无法分离静态定价误差 $\Gamma_\alpha$ 与潜因子项 $\Gamma_\beta f_{t+1}$。

### 3.2 动态 beta 能说什么

IPCA 的价值在于给出**随特征演化的风险暴露**，从而把“某因子今年赚钱”翻译为“该因子的载荷在某类股票上变大了”。但它输出的是**潜因子载荷**，不是结构参数：$\Gamma_\beta$ 的一个分量变化既可能来自真实风险暴露变化，也可能来自遗漏因子、特征测量误差或样本内旋转。**不得**把 $\Gamma_\beta$ 读成因果效应，也不得把“定价误差变小”读成“市场更有效”。

---

## 4. 从 beta 到 SDF：无套利与对抗测试资产

### 4.1 无套利约束的写法

Chen–Pelger–Zhu (2024) 把问题写成“找一个与横截面一致的随机贴现因子”：

$$
\mathbb{E}_t\left[M_{t+1}R^e_{i,t+1}\right]=0,\qquad M_{t+1}=1-\sum_i w_{i,t}R^e_{i,t+1}
$$

其中 $R^e$ 是超额收益，$w_{i,t}$ 是待估的 SDF 权重。训练机制是 minimax：由两个神经网络对抗博弈——一个负责生成最难被定价的对抗测试资产组合，另一个构造 SDF 主体，宏观状态由 LSTM 编码后输入。这里的 GAN 是**金融对抗测试资产**的博弈框架，与图像生成无关。

### 4.2 矩条件成立 ≠ 定价核合法

一个三状态等概率例子足以说明边界。取两支超额收益向量 $R_1=(0.10,\,0,\,-0.05)$、$R_2=(0.02,\,0.04,\,-0.02)$，以 $w=(w_1,w_2)$ 求解 $\mathbb{E}[M R_1]=\mathbb{E}[M R_2]=0$，得到 $w=(0,\,50/3)$，对应 $M=(2/3,\,1/3,\,4/3)$，两式均精确为零。这个例子的教学价值恰在于它的局限：

- 它只验证矩方程**有解**。对线性形式 $M=1-w^\top R^e$，只要测试资产的二阶矩矩阵可逆（本例行列式为 $\frac{7}{3\times 10^6}\approx 2.33\times 10^{-6}\neq 0$），权重 $w$ 即唯一；真正不唯一的是落在测试资产张成空间正交补上的高维定价核——测试资产越多，可行的 SDF 集合反而越小；
- 它不证明 $M>0$（本例恰好全正，但这属于构造，不是定理）；
- 它不证明 $M$ 可被经济学解释，更不证明对应组合可交易。

GAN 的对抗测试资产只是有限样本下的鉴别压力，它把“能被轻易套利的定价核”筛掉，但不会把“经济上荒谬的定价核”筛掉。

---

## 5. 经济约束：微盘、困境与卖空摩擦

Avramov–Cheng–Metzker (2023) 的问法与 GKX 完全不同：不是“预测集有没有样本外增量”，而是“把这些增量做成组合、扣掉真实经济约束后还剩多少”。其核心发现是，ML 的超额收益高度集中于**微盘股、困境/无评级股与高波动时期**，一旦剔除微盘与困境段、并计入换手与卖空摩擦，经济增益大幅缩水。

这两篇并不矛盾，因为它们在回答不同问题。一篇说“预测误差被压低了”，另一篇说“压低误差带来的钱在摩擦后消失”。

把摩擦写成可核算形式：

$$
\alpha_{\mathrm{net}}=\mu_g-\tau\left(\frac{s}{2}+c\right)-b\,\omega_{\mathrm{short}}
$$

其中 $\mu_g$ 为毛年化收益，$\tau$ 为年单边换手（按成交名义本金/NAV 计，每单位单边换手承担半价差 $s/2$ 与单边佣金 $c$；若按双边口径统计换手则须同步折半避免重复计费），$s$ 为买卖价差，$c$ 为单边佣金，$b$ 为年化借券费，$\omega_{\mathrm{short}}$ 为平均空头名义占比。同一台机器放到两个股票池里，命运可以完全相反：

| 参数 | 微盘组合 | 大盘组合 |
| :--- | :--- | :--- |
| 毛年化收益 $\mu_g$ | $8\%$ | $4\%$ |
| 年单边换手 $\tau$ | $12\times$ | $4\times$ |
| 买卖价差 $s$ | $2.00\%$ | $0.10\%$ |
| 佣金 $c$ | $5$ bps | $1$ bp |
| 借券费 $b$ | $1.0\%$ | $0.5\%$ |
| 空头占比 $\omega_{\mathrm{short}}$ | $0.5$ | $0.5$ |
| 净年化 $\alpha_{\mathrm{net}}$ | $-5.10\%$ | $+3.51\%$ |

表格只用于说明**摩擦的量级敏感性**，不是任何论文的实测参数：微盘组合在 $2\%$ 价差与 $12\times$ 年换手下，毛收益 $8\%$ 会被吃成负值；同样的信号逻辑放到低摩擦大盘股上依然为正。这也是“微盘 ML alpha 不可外推”的算术根源。

---

## 6. 收缩与不确定性纪律

受 Nagel (2021) 对高维资产定价中收缩估计与弱信号纪律的讨论启发，实践中评估高维横截面模型至少应并列汇报三项指标，缺一项就无法判断结论强度：

1. **收缩强度**：有效自由度是多少？岭/Lasso 的惩罚强度、早停轮数、树的深度与叶子数，必须与“最终预测方差里有多少被收缩掉”一起报告。两个模型样本外 $R^2$ 相同但收缩强度差一个量级，意味着完全不同的风险。
2. **基准**：历史均值、零收益、3 特征 OLS、单因子模型，至少要有一个简约基线同表并列；只在“自己打自己”的模型矩阵里取胜没有信息量。
3. **不确定性**：滚动窗口的 $R^2$ 与夏普序列必须给出分块置信区间，而不是单点；多重比较下应使用紧缩夏普比率（Deflated Sharpe Ratio，Bailey & López de Prado）而非原始 $t$ 值。

关于时间分离验证、重叠 $h$ 期标签的 Purge/Embargo 与有效样本量折算，参见[交易者的机器学习（不自欺版）](../../01-foundations/machine-learning.md)与[因果因子投资与去偏机器学习](../../01-foundations/causal-factor-investing-and-debiased-ml.md)第 3.5 节，此处不重复展开。

---

## 7. 可执行数值核验

以下脚本只用标准库，覆盖三件事：零基准与均值基准的恒等式对账、IPCA 单因子一步 ALS 的固定点性质、以及两种不同毛利与摩擦环境（微盘高毛利高摩擦 vs 大盘低毛利低摩擦）下的净收益对照。

```python
import math, random

SEED = 20261211

def finite(*vals):
    if not all(math.isfinite(v) for v in vals):
        raise ValueError("non-finite value")

def r2_pair(r, rhat, rbar):
    A = sum((ri - fi) ** 2 for ri, fi in zip(r, rhat))
    Z = sum(ri ** 2 for ri in r)
    M = sum((ri - rbar) ** 2 for ri in r)
    if Z <= 0.0 or M <= 0.0:
        raise ValueError("degenerate OOS panel: zero denominator")
    rz, rm = 1.0 - A / Z, 1.0 - A / M
    finite(rz, rm)
    return rz, rm, A, Z, M

def synthetic_oos(n_assets=400, n_months=120, seed=SEED):
    rng = random.Random(seed)
    r, rhat = [], []
    for t in range(n_months):
        mu = 0.001 + 0.0005 * math.sin(t / 10.0)
        for _ in range(n_assets):
            s = rng.gauss(0.0, 1.0)
            r.append(mu + 0.0040 * s + rng.gauss(0.0, 0.06))
            rhat.append(mu + 0.0025 * s)
    cut = n_assets * (n_months - 40)              # 末 40 个月为样本外
    return r[cut:], rhat[cut:]

# (a) 零基准 vs 均值基准：同一面板、同一残差、同一 OOS 均值
r, rhat = synthetic_oos()
rbar = sum(r) / len(r)
rz, rm, A, Z, M = r2_pair(r, rhat, rbar)
identity = A * len(r) * rbar ** 2 / (M * Z)
print(f"n_obs={len(r)} rbar={rbar:.10f}")
print(f"R2_zero={rz:.8f} R2_mean={rm:.8f} diff={rz - rm:.10f} identity={identity:.10f}")
assert abs((rz - rm) - identity) < 1e-14 and rz >= rm

# (b) IPCA 单因子一步 ALS：因子步与载荷步互为固定点
z, rr, gamma = [1.0, 2.0], [0.02, 0.05], 1.0
f = sum(zi * ri for zi, ri in zip(z, rr)) / sum(zi * zi for zi in z)
sse = sum((ri - gamma * zi * f) ** 2 for zi, ri in zip(z, rr))
sse0 = sum(ri ** 2 for ri in rr)
gamma_new = sum(f * zi * ri for zi, ri in zip(z, rr)) / sum(
    f * f * zi * zi for zi in z)
print(f"f={f} sse={sse:.3e} R2={1.0 - sse / sse0:.8f} gamma_new={gamma_new}")
assert abs(f - 0.024) < 1e-15 and abs(gamma_new - 1.0) < 1e-15

# (c) 摩擦前后净 alpha：同一毛信号下微盘与大盘的命运
def net_alpha(mu_gross, turnover, spread, commission, borrow, short_frac):
    return mu_gross - turnover * (spread / 2.0 + commission) - borrow * short_frac

micro = net_alpha(0.08, 12.0, 0.0200, 0.0005, 0.0100, 0.5)
large = net_alpha(0.04, 4.0, 0.0010, 0.0001, 0.0050, 0.5)
print(f"micro_net={micro:.4f} large_net={large:.4f}")
assert abs(micro - (-0.051)) < 1e-12 and abs(large - 0.0351) < 1e-12
```

实际运行输出（固定种子，纯标准库，断言全部通过）：

```text
n_obs=16000 rbar=0.0010025224
R2_zero=0.00435318 R2_mean=0.00407863 diff=0.0002745443 identity=0.0002745443
f=0.024 sse=2.000e-05 R2=0.99310345 gamma_new=1.0
micro_net=-0.0510 large_net=0.0351
```

三行数字各自的含义与边界：

| 输出 | 读法 | 不能推出的结论 |
| :--- | :--- | :--- |
| `R2_zero` 与 `R2_mean` 之差等于恒等式 | 合成面板上的代数校准，该差值为正 | 不代表 GKX 复现；量级相同纯属构造 |
| `f=0.024`、`gamma_new=1.0` | 单因子一步 ALS 在该点是不动点 | 不证明多因子或多起点下收敛到全局解 |
| `micro_net` 为负、`large_net` 为正 | 微盘高毛利在 $12\times$ 换手与 $2\%$ 价差下被磨平，而大盘低摩擦保留正净收益 | 不是任何论文的实测收益；真实冲击与容量未建模 |

---

## 8. 失效边界与反面证据

1. **基准口径混用**：把零基准 $R^2$ 当成均值基准汇报，或反之，是横截面 ML 最常见的可比性错误。凡是出现“某模型样本外 $R^2$ 达到 $x\%$”而不写分母，结论不可采信。
2. **把预测误当定价**：样本外 $R^2$ 为正只说明预测误差的改善，不说明改善集中在可交易股票上，也不说明换手可控。
3. **微盘与流动性幻觉**：横截面预测的增量往往来自最不流动、最难做空、最容易受价格冲击的尾部，等权月度组合会把这些噪声放大成“收益”。
4. **困境股暴露**：困境/无评级股票的收益分布高度偏斜，少量极端反弹会主导组合表现；统计上稳健的 $t$ 值在经济上是不可重复的一次性事件。
5. **载荷旋转与不稳定**：IPCA 的 $\Gamma_\beta$ 在小样本上容易随窗口旋转，导致“动态 beta”看似合理但不可外推；多起点与平滑惩罚是必要的工程守卫。
6. **SDF 的过度解释**：矩条件成立是拟合结果。任何“我们找到了定价核”的说法都需要额外给出 $M$ 的符号、稳定性与经济叙事，否则只是高容量网络的插值能力。
7. **多重检验与有效样本**：同时比较几十个模型、几十个 horizon，再挑最好的那一个，会把选择性偏差伪装成样本外证据；重叠标签下有效样本约为 $n/h$，必须做 purge 与 embargo。
8. **反面证据的定位**：经济约束类研究发现扣掉微盘/困境与摩擦后增益大幅缩水，这并不否定“预测集有增量”的统计结论，而是否定“增量可直接变现”的推论。两者必须并列陈述。

---

## 关联卡片

- [交易者的机器学习（不自欺版）](../../01-foundations/machine-learning.md)
- [因果因子投资与去偏机器学习：DAG、DML 与不变预测](../../01-foundations/causal-factor-investing-and-debiased-ml.md)
- [为什么 Transformer 在股票/低信噪比金融预测中常不敌树模型](../../06-research-systems/transformer-vs-tabular-in-quant.md)
- [学术争论尸检：复杂度之美（Kelly et al. vs 简约原则的高维岭回归边界）](../../07-postmortems-cases/case-virtue-of-complexity-debate.md)
- [6 层反过拟合统计审计框架](../../03-backtesting-validation/overfitting-six-layer-audit.md)
- [PCA 统计套利](pca-statistical-arbitrage.md)
- [规模因子与小盘股](size-small-caps.md)
- [案例拆解：Nefedov (2026) 虚幻夏普的 4 项硬伤](../../07-postmortems-cases/case-nefedov-2026-illusory-sharpe.md)
- [Kolmogorov–Arnold 资产定价模型（KAPM）：因子动物园的两层非线性压缩与三因子结构](kapm-kolmogorov-arnold-factor-zoo.md)
