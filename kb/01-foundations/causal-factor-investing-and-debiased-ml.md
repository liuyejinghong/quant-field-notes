---
id: found-causal-factor-investing-debiased-ml
title: "因果因子投资与去偏机器学习：DAG、DML 与不变预测"
domain: 01-foundations
subdomain: afml
kind: concept
markets: [equities, multi-asset]
tags: [causal-inference, dag, confounder, collider, double-machine-learning, neyman-orthogonality, invariant-prediction, factor-investing]
evidence: peer-reviewed
sources:
  - "Chernozhukov, V., Chetverikov, D., Demirer, M., Duflo, E., Hansen, C., Newey, W., & Robins, J. (2018). Double/debiased machine learning for treatment and structural parameters. The Econometrics Journal, 21(1), C1–C68."
  - "Peters, J., Bühlmann, P., & Meinshausen, N. (2016). Causal inference by using invariant prediction: identification and confidence intervals. Journal of the Royal Statistical Society: Series B (Statistical Methodology), 78(5), 947–1012."
  - "López de Prado, M. M. (2023). Causal Factor Investing: Can Factor Investing Become Scientific? Elements in Quantitative Finance. Cambridge University Press."
  - "Pearl, J. (2009). Causality: Models, Reasoning, and Inference (2nd ed.). Cambridge University Press."
  - "Cinelli, C., Forney, A., & Pearl, J. (2024). A Crash Course in Good and Bad Controls. Sociological Methods & Research, 53(3), 1071–1104."
updated: 2026-12-12
summary: "因子研究的相关性不等于因果效应：混淆、碰撞与 M-bias 会让控制变量越加越错；DML 用 Neyman 正交得分与交叉拟合去除正则化偏差，ICP 用跨 regime 不变性做保守因果检验，但都不解决未观测时变混淆。"
---

# 因果因子投资与去偏机器学习：DAG、DML 与不变预测

> **核心判断**：因子 zoo 的统计显著性从来不是因果证据。因果问题的顺序是固定的：先画出因果图并确定**可识别**的目标量，再决定控制集，最后才谈估计器。DML 与 ICP 只解决“给定识别假设后如何稳健估计”，**不解决**识别假设本身是否成立；把它们当成“因果万灵药”，是把最强的工具用在了最薄弱的位置。

---

## 1. 三种相关性陷阱：混淆、碰撞与 M-bias

### 1.1 三个结构，三种后果

| 结构 | 图形 | 若不加控制 | 若控制该变量 |
| :--- | :--- | :--- | :--- |
| 混淆（common cause） | $X\leftarrow Z\rightarrow Y$ | 相关性含 $Z$ 的混杂成分 | 正确：移除混杂，趋近因果效应 |
| 碰撞（common effect） | $X\rightarrow C\leftarrow Y$ | 相关性本身干净 | 错误：条件化会制造伪相关，甚至符号反转 |
| M-bias | $X\leftarrow U_1\rightarrow M\leftarrow U_2\rightarrow Y$ | 相关性干净 | 错误：控制 $M$（碰撞）会引入 $U_1,U_2$ 的通道 |

表里最反直觉的一格是 M-bias：$M$ 既不是 $X$ 的原因也不是 $Y$ 的原因，甚至不在任何因果路径上，**控制它仍然有害**。这条结论直接推翻“多控制变量总比少控制更安全”的工程直觉。

### 1.2 好控制与坏控制的判定表

Cinelli–Forney–Pearl (2024) 给出的实用判别可以压缩成四问：

1. 该变量是否为**处理与结果的共同原因**（且不在处理到结果的中介路径上）？是则为好控制。
2. 该变量是否为**处理与结果的共同结果**（碰撞）或其下游？是则为坏控制；缺失值筛选、样本截断、“只保留有大额交易的样本”都属于隐式碰撞条件化。
3. 该变量是否为**中介**（处理经它影响结果）？若目标是总效应则不应控制；若目标是直接效应则应控制，并在报告中标明目标量已改变。
4. 该变量是否是**工具变量**（只影响处理 $X$、不直接影响结果 $Y$）？在直接回归调整中属于**坏控制（偏差放大 / Z-bias）**：控制纯工具会压缩处理的有效方差、降低估计精度，并在存在未观测混淆时放大偏差；工具变量应通过 2SLS/IV 识别使用，而非塞进回归控制集。

### 1.3 碰撞偏误的代数直觉

设 $Y=\theta X+\varepsilon$ 且真值 $\theta=0$，$X,\varepsilon,\eta$ 相互独立且均为单位方差（从而 $Y=\varepsilon$ 亦为单位方差），$C=X+Y+\eta$。对 $Y$ 关于 $X$ 与 $C$ 做总体线性投影，$X$ 的偏系数为

$$
\beta_{YX\cdot C}=\frac{\operatorname{Cov}(Y,X)\operatorname{Var}(C)-\operatorname{Cov}(Y,C)\operatorname{Cov}(X,C)}{\operatorname{Var}(X)\operatorname{Var}(C)-\operatorname{Cov}(X,C)^2}
$$

代入 $\operatorname{Cov}(Y,X)=0$、$\operatorname{Cov}(Y,C)=1$、$\operatorname{Cov}(X,C)=1$、$\operatorname{Var}(X)=1$、$\operatorname{Var}(C)=3$，分子为 $-1$、分母为 $2$，故偏系数为 $-0.5$。真实因果效应是零，条件化之后却出现了中等强度的反向相关——且当 $\eta$ 的方差趋近零时，偏系数趋近 $-1$。这就是“越控制越显著”的机制来源，它与数据质量无关。

---

## 2. 后门调整与最小充分集

### 2.1 调整公式

在因果图满足后门准则（存在一组变量 $Z$ 阻断 $X$ 与 $Y$ 之间所有以指向 $X$ 的箭头开始的后门路径，且 $Z$ 不含 $X$ 的后代）时，干预分布可由观测分布识别：

$$
P\left(Y\mid do(X)\right)=\sum_z P\left(Y\mid X,z\right)P\left(z\right)
$$

这条公式给出的是**目标量的可识别性**，与估计器的选择无关。工程含义是：如果没有满足后门准则的 $Z$，任何回归技巧都不能把相关性变成因果性。

### 2.2 前门与工具变量：更弱但更贵的替代

- **前门准则**：当混淆变量 $U$ 完全不可观测，但存在一个完全由 $X$ 驱动的中介 $M$，且 $M$ 到 $Y$ 的后门被 $X$ 阻断时，可用 $X\rightarrow M\rightarrow Y$ 的两段关系识别。代价是中介必须“纯”，而金融数据里几乎没有纯中介。
- **工具变量**：需要相关性（$Z$ 影响 $X$）与外生性（$Z$ 只通过 $X$ 影响 $Y$）。最容易被忽略的是**排他性约束的不可检验性**：一旦 $Z$ 有任何直接通道，估计出的就不是因果效应。
- 弱工具下 2SLS 的偏差方向**偏向 OLS**，因此“用了 IV 所以更干净”是错觉；必须报告第一阶段 $F$ 统计量。

### 2.3 目标量必须写清楚

同一份数据可以定义至少四个不同的“效应”：ATE、ATT、LATE、以及某个特定子群的 CATE。工具变量给出的是依从者局部效应（LATE），它与 ATE 在异质效应下不相等，也不覆盖从不接受处理的人群。**因子投资语境下最常被混用的是 LATE 与 ATE**：把“对某类受事件驱动的股票的效应”写成“该因子的普遍效应”。

---

## 3. DML：把正则化偏差降一阶

### 3.1 部分线性模型与朴素插件的失效

部分线性回归（PLR）设定为

$$
Y=D\theta_0+g_0(X)+U,\qquad D=m_0(X)+V
$$

其中 $\theta_0$ 是唯一关心的低维参数，$g_0,m_0$ 是高维 nuisance。朴素做法是直接用机器学习把 $g_0,m_0$ 拟合出来，再代回求解。问题在于：正则化（岭、树深度、早停）会让 $\hat g$、$\hat m$ 系统性偏向零，且这种收缩与 $D$ 的分布相关，于是偏差不会随样本量自动消失，它以 $O(N^{-1/2})$ 的量级直接污染 $\hat\theta$——即使用 $N\to\infty$，置信区间也不会覆盖真值。

### 3.2 Neyman 正交得分

正交得分要求：在真值 $(\theta_0,\eta_0)$ 处对 nuisance 的一阶 Gateaux 导数为零，

$$
\partial_\eta\,\mathbb{E}\left[\psi\left(W;\theta_0,\eta_0\right)\right]\left[\eta-\eta_0\right]=0
$$

PLR 的正交得分是 $\psi=\left(Y-D\theta-g(X)\right)\left(D-m(X)\right)$。沿 $\delta g$ 方向的导数等于 $-\mathbb{E}\left[V\delta g(X)\right]$，当 $\mathbb{E}\left[V\mid X\right]=0$ 时为零；沿 $\delta m$ 方向的导数等于 $-\mathbb{E}\left[U\delta m(X)\right]$，当 $\mathbb{E}\left[U\mid X\right]=0$ 时为零。**这个性质只在一阶成立**：它把 nuisance 误差的影响推到二阶乘积项，而不是消除它。

### 3.3 两种得分的区别：$g_0(X)$ 与 $\ell_0(X)$

文献里有两个容易混淆的估计量，必须分清：

- **含 $g_0(X)$ 的得分**：$\hat\theta=\dfrac{\sum_i\left(D_i-\hat m_i\right)\left(Y_i-\hat g_i\right)}{\sum_i\left(D_i-\hat m_i\right)D_i}$。这里 $g_0(X)=\mathbb{E}\left[Y-D\theta_0\mid X\right]$，需要先有一个初步的 $\hat\theta_{\mathrm{init}}$ 才能构造 $\hat g$。
- **Robinson 部分消除（partialling-out）得分**：$\psi_{\mathrm{PO}}=\left(\left(Y-\ell(X)\right)-\theta\left(D-m(X)\right)\right)\left(D-m(X)\right)$，对应

$$
\hat\theta_{\mathrm{PO}}=\frac{\sum_i\left(D_i-\hat m_i\right)\left(Y_i-\hat\ell_i\right)}{\sum_i\left(D_i-\hat m_i\right)^2},\qquad \ell_0(X)=\mathbb{E}\left[Y\mid X\right]=\theta_0 m_0(X)+g_0(X)
$$

关键差别是：$\ell_0(X)$ 可以直接对 $Y$ 关于 $X$ 回归得到，不需要任何先验 $\theta$；而 $g_0(X)$ 必须依赖一个初始估计。二者在总体上都无偏，但有限样本下的数值稳定性与实现复杂度不同，**在同一个估计量里混用 $\hat\ell$ 与 $\hat g$ 是明确的实现错误**。

用一个四观测的确定性例子可以核对代数符号：$X=(0,0,1,1)$、$V=(1,-1,1,-1)$、$D=(1,-1,2,0)$、$g=X^2=(0,0,1,1)$、$U=(1,-1,-1,1)$、$Y=D+g+U=(2,-2,2,2)$。此时 $\sum_i V_i\left(Y_i-g_i\right)=4$、$\sum_i V_iD_i=4$，两种得分都精确给出 $\hat\theta=1$。这个例子只验证正交得分的代数，不是实证验证。

### 3.4 交叉拟合与速率条件

DML 的第二根支柱是交叉拟合：把样本分成 $K$ 折，nuisance 只在第 $k$ 折以外的数据上估计，得分只在第 $k$ 折上求和：

$$
\frac{1}{K}\sum_{k=1}^{K}\mathbb{E}_{n,k}\left[\psi\left(W;\tilde\theta,\hat\eta_k\right)\right]=0
$$

交叉拟合的作用是切断“同一批数据既估 nuisance 又估目标参数”的自相关，使 nuisance 误差不再与得分相关。代价是速率条件：

- 光滑情形下常见的充分速率（crude rate）要求各 nuisance 至少达到 $o\left(N^{-1/4}\right)$，而真正起约束作用的是乘积率条件：
- 含 $g_0$ 得分的乘积率条件为 $\left\lVert\hat m-m_0\right\rVert_{P,2}\cdot\left\lVert\hat g-g_0\right\rVert_{P,2}=o\left(N^{-1/2}\right)$（Robinson 部分消除得分则需 $\left\lVert\hat m-m_0\right\rVert_{P,2}^2=o\left(N^{-1/2}\right)$ 与 $\left\lVert\hat m-m_0\right\rVert_{P,2}\cdot\left\lVert\hat\ell-\ell_0\right\rVert_{P,2}=o\left(N^{-1/2}\right)$）；
- 满足条件时 $\sqrt N\left(\tilde\theta-\theta_0\right)$ 渐近正态，方差为 $\left[\mathbb{E}V^2\right]^{-1}\mathbb{E}\left[V^2U^2\right]\left[\mathbb{E}V^2\right]^{-1}$，可用夹心估计。

若其中一项 nuisance 收敛过慢，**且另一项的收敛速率不足以弥补乘积项**（例如 Robinson 得分下需同时满足 $\lVert\hat m-m_0\rVert_{P,2}^2=o(N^{-1/2})$ 与 $\lVert\hat m-m_0\rVert_{P,2}\cdot\lVert\hat\ell-\ell_0\rVert_{P,2}=o(N^{-1/2})$），乘积率条件才会失效，此时 DML 的正则化偏差不再可忽略，置信区间会系统性过窄。**因此 DML 不是“用了就无偏”，而是“必须同时报告两项 nuisance 的样本外误差与速率敏感度”**。

### 3.5 金融面板的时间结构

金融收益面板几乎不可能满足独立同分布抽样。正确做法是：

1. 用**连续时间块**代替随机打乱，切分点必须在时间上单调；
2. 在每个测试块两侧做 purge（至少剔除一个完整标签跨度）与 embargo（$1\%\text{–}5\%$ 的缓冲期）；
3. 重叠 $h$ 期标签下，有效独立样本量约为 $n/h$，显著性检验必须按此折算；
4. 若 $D$ 是政策或事件变量，先做前趋势检验与事件研究设计，DML 不能替代识别设计。

用随机 i.i.d. K 折处理重叠收益面板，会同时制造两种错误：训练集含未来信息（前视），以及测试集的标签窗口与训练集重叠（泄露）。任何“样本外 $R^2$ 惊人”的金融 ML 结果，都应先检查这一条。

---

## 4. ICP：跨 regime 的不变性检验

### 4.1 核心假设

不变因果预测（ICP）假设在每个环境中存在同一组因果父节点 $S^*$，使得

$$
Y^e=\mu+X^e\gamma^*+\varepsilon^e,\qquad \varepsilon^e\sim F_\varepsilon,\qquad \varepsilon^e\perp X^e_{S^*}
$$

注意这里的“不变性”包含两层含义：**误差分布 $F_\varepsilon$ 跨所有环境 $e\in E$ 保持相同**且与因果父集独立（$\varepsilon^e\perp X^e_{S^*}$），而允许变化的只有协变量的边际/联合分布 $P(X^e)$。机制与残差分布不变、输入分布随环境变化，正是 ICP 得以识别因果父集的前提；若跨环境连误差分布 $F_\varepsilon$ 也发生变化，残差不变性检验会拒绝真实父集 $S^*$。

### 4.2 预测集与置信集

对每个候选集 $S$，在不同环境上分别拟合，检验残差分布是否一致；把未被拒绝的 $S$ 取交集：

$$
\hat S(E)=\bigcap_{S:\,H_{0,S}(E)\ \text{未被拒绝}} S,\qquad \hat\Gamma(E)=\bigcup_{S:\,H_{0,S}(E)\ \text{未被拒绝}}\hat\Gamma_S(E)
$$

理论保证是**保守下界**：

$$
P\left(\hat S(E)\subseteq S^*\right)\ge 1-\alpha,\qquad P\left(\gamma^*\in\hat\Gamma(E)\right)\ge 1-2\alpha
$$

### 4.3 三条必须写进结论的边界

1. **单一环境什么也识别不了**：$\lvert E\rvert=1$ 时任何候选集都不会被拒绝，交集按定义为空集 $\varnothing$。因此“只有一个样本期”的因子研究无法使用 ICP，必须真的找到多个机制相同、分布不同的环境（不同市场、不同制度期、不同资产类别）。
2. **空集是合法输出**：模型误设或隐藏混淆存在时，交集可能为空，而误差控制依然有效。空集应当被解读为“在当前假设下找不到不变的父集”，而不是“程序出错”。
3. **主要设定假定无隐藏混淆**：ICP 的原始设定明确考虑无隐藏混淆变量的情形；一旦存在同时影响 $X$ 与 $Y$ 的未观测变量，不变性检验可能把错误的集合留在候选池里。干预 $Y$ 也会直接破坏不变性（机制本身被改变）。

---

## 5. 可执行数值核验

两段脚本分别核对“控制变量的符号”与“正则化偏差的量级”。第一段验证遗漏变量混淆偏差与碰撞偏误的总体代数——对结构方程 $X=\gamma U+\nu$、$Y=\theta_0 X+\beta U+\varepsilon$，单变量回归的总体极限为

$$
\operatorname{plim}\hat\theta_{\mathrm{naive}}=\theta_0+\frac{\beta\gamma\sigma_U^2}{\gamma^2\sigma_U^2+\sigma_\nu^2}
$$

代入 $\theta_0=1$、$\beta=2$、$\gamma=1$、$\sigma_U^2=\sigma_\nu^2=1$ 得 $1+2/2=2$；第二段在同一合成数据上比较朴素单方程岭回归与交叉拟合部分消除。

```python
import math, random

SEED, N = 20261211, 20000

def solve(A, b):
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda i: abs(M[i][c]))
        if abs(M[p][c]) < 1e-15:
            raise ValueError("singular normal equations")
        M[c], M[p] = M[p], M[c]
        for i in range(c + 1, n):
            fac = M[i][c] / M[c][c]
            for k in range(c, n + 1):
                M[i][k] -= fac * M[c][k]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (M[i][n] - sum(M[i][k] * x[k] for k in range(i + 1, n))) / M[i][i]
    return x

def ols(cols, y):
    m = len(cols)
    A = [[sum(a * b for a, b in zip(cols[i], cols[j])) for j in range(m)] for i in range(m)]
    rhs = [sum(a * yi for a, yi in zip(cols[i], y)) for i in range(m)]
    return solve(A, rhs)

# (a) 混淆偏差：X = U + nu，Y = 1.0 * X + 2.0 * U + noise
rng = random.Random(SEED)
U = [rng.gauss(0.0, 1.0) for _ in range(N)]
nu = [rng.gauss(0.0, 1.0) for _ in range(N)]
X = [U[i] + nu[i] for i in range(N)]
Y = [X[i] + 2.0 * U[i] + rng.gauss(0.0, 0.5) for i in range(N)]
one = [1.0] * N
naive = ols([one, X], Y)[1]
adjusted = ols([one, X, U], Y)[1]
print(f"naive={naive:.4f} adjusted={adjusted:.4f}")

# (b) 碰撞偏差：真 theta = 0，条件化共同结果 C 之后出现反向相关
rng2 = random.Random(SEED + 1)
Xc = [rng2.gauss(0.0, 1.0) for _ in range(N)]
Yc = [rng2.gauss(0.0, 1.0) for _ in range(N)]
eta = [rng2.gauss(0.0, 1.0) for _ in range(N)]
C = [Xc[i] + Yc[i] + eta[i] for i in range(N)]

def cov(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    return sum((ai - ma) * (bi - mb) for ai, bi in zip(a, b)) / len(a)

num = cov(Yc, Xc) * cov(C, C) - cov(Yc, C) * cov(Xc, C)
den = cov(Xc, Xc) * cov(C, C) - cov(Xc, C) ** 2
beta = num / den
print(f"beta_YX_given_C={beta:.4f}")
assert all(math.isfinite(v) for v in (naive, adjusted, beta))
assert abs(naive - 2.0) < 0.05 and abs(adjusted - 1.0) < 0.05
assert abs(beta - (-0.5)) < 0.03
```

实际运行输出：

```text
naive=1.9995 adjusted=0.9958
beta_YX_given_C=-0.4980
```

第二段在同一合成设定上比较朴素插件与交叉拟合：$n=600$、$p_x=30$ 维独立标准正态混淆因子、衰减权重分别为 $0.7/\sqrt{j+1}$ 与 $1.2/\sqrt{j+1}$，真值 $\theta_0=1$，处理方程与结果方程都加标准正态扰动，岭惩罚强度 $\lambda=40$（截距与朴素回归中的 $D$ 不惩罚）。

```python
import math, random

SEED, N, PX, LAM, K = 20261211, 600, 30, 40.0, 5

def solve(A, b):
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda i: abs(M[i][c]))
        if abs(M[p][c]) < 1e-15:
            raise ValueError("singular / ill-conditioned normal equations")
        M[c], M[p] = M[p], M[c]
        for i in range(c + 1, n):
            fac = M[i][c] / M[c][c]
            for k in range(c, n + 1):
                M[i][k] -= fac * M[c][k]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (M[i][n] - sum(M[i][k] * x[k] for k in range(i + 1, n))) / M[i][i]
    return x

def ridge(cols, y, lam, penalize):
    m = len(cols)
    A = [[sum(a * b for a, b in zip(cols[i], cols[j])) for j in range(m)] for i in range(m)]
    rhs = [sum(a * yi for a, yi in zip(cols[i], y)) for i in range(m)]
    for i in range(m):
        if penalize[i]:                                   # 截距不惩罚
            A[i][i] += lam
    return solve(A, rhs)

rng = random.Random(SEED)
X = [[rng.gauss(0.0, 1.0) for _ in range(PX)] for _ in range(N)]
V = [rng.gauss(0.0, 1.0) for _ in range(N)]
U = [rng.gauss(0.0, 1.0) for _ in range(N)]
wm = [0.7 / math.sqrt(j + 1) for j in range(PX)]       # 处理方程 D = X'wm + V
wg = [1.2 / math.sqrt(j + 1) for j in range(PX)]       # 结果方程 Y = D + X'wg + U
D = [sum(X[i][j] * wm[j] for j in range(PX)) + V[i] for i in range(N)]
Y = [D[i] + sum(X[i][j] * wg[j] for j in range(PX)) + U[i] for i in range(N)]

theta_naive = ridge([[1.0] * N, D] + [[X[i][j] for i in range(N)] for j in range(PX)],
                    Y, LAM, [False, False] + [True] * PX)[1]

idx = list(range(N))
random.Random(SEED + 7).shuffle(idx)
fold = [0] * N
for r, i in enumerate(idx):
    fold[i] = r % K
num = den = 0.0
for k in range(K):
    tr = [i for i in range(N) if fold[i] != k]
    te = [i for i in range(N) if fold[i] == k]
    Xtr = [[1.0] * len(tr)] + [[X[i][j] for i in tr] for j in range(PX)]
    bm = ridge(Xtr, [D[i] for i in tr], LAM, [False] + [True] * PX)
    bl = ridge(Xtr, [Y[i] for i in tr], LAM, [False] + [True] * PX)
    for i in te:
        row = [1.0] + X[i]
        dt = D[i] - sum(row[j] * bm[j] for j in range(PX + 1))
        yt = Y[i] - sum(row[j] * bl[j] for j in range(PX + 1))
        num, den = num + dt * yt, den + dt * dt
assert math.isfinite(den) and den > 0.0
theta_dml = num / den

print(f"theta_naive={theta_naive:.8f} bias={theta_naive - 1.0:.8f}")
print(f"theta_dml={theta_dml:.8f} bias={theta_dml - 1.0:.8f}")
print(f"ratio={abs(theta_dml - 1.0) / abs(theta_naive - 1.0):.6f}")
assert all(math.isfinite(v) for v in (theta_naive, theta_dml))
assert abs(theta_naive - 1.0) > 0.15
assert abs(theta_dml - 1.0) < 0.35 * abs(theta_naive - 1.0)
```

实际运行输出：

```text
theta_naive=1.17078823 bias=0.17078823
theta_dml=1.02075946 bias=0.02075946
ratio=0.121551
```

读法要精确：朴素单方程岭回归把 $\theta_0=1$ 估成 $1.1708$，偏差 $+0.1708$；交叉拟合的 Robinson 部分消除把偏差压到 $+0.0208$，降至前者的 $12.2\%$。这不是“DML 无偏”的证明，而是“正交化在 $\lambda\ll n$ 区间把一阶正则化偏差 $O(\lambda/n)$ 降为二阶乘积项 $O((\lambda/n)^2)$”的**代数演示**：偏差没有消失，只是小了一个量级；若把 $\lambda$ 从 $40$ 继续推向极大，对 $X$ 的控制会被完全压成常数，两种估计量都会退化回未调整混淆的朴素 OLS（本设定总体极限约 $2.13$），而不是收敛到零。上方两段代码都是 i.i.d. 行设计，仅用于代数核对，**不构成任何金融面板上的实证证据**。

---

## 6. 失效边界与反面证据

1. **DML 不修复未观测混淆**：若 $U$ 与 $D$ 相关（例如管理层在利好前主动披露、或因子暴露与流动性冲击同源），正交得分对 nuisance 的一阶不敏感并不能替你识别因果效应；此时需要 IV、断点、双重差分或自然实验，而不是更聪明的机器学习。
2. **速率条件被静默违反**：报告了 DML 点估计却不报告 nuisance 的样本外误差与乘积率，就无法判断置信区间是否可信。深度网络在低信噪比金融数据上的收敛速率经常达不到 $o\left(N^{-1/4}\right)$。
3. **弱条件方差与 trimming**：在连续处理的 PLR 设定中，若处理变量的条件方差 $\operatorname{Var}(D\mid X)$ 极小（在二元处理下对应倾向得分接近 0 或 1），会让 $\mathbb{E}\left[V^2\right]$ 趋近于零、方差爆炸。必须显式报告重叠/条件方差诊断，并说明 trimming 规则改变了目标人群。
4. **ICP 的空集与多重检验**：交集为空是合法结果；同时检验大量候选集时，不校正的多重检验会系统性缩小 $\hat S$，需要用校正后的 $\alpha$ 或 sample-splitting。
5. **ICP 不是“隐藏混淆免疫”**：原始主要设定假定无隐藏混淆。若存在同时驱动 $X$ 与 $Y$ 的未观测变量，不变性可能被伪机制满足，把错误的集合留下。
6. **中介与碰撞的隐式条件化**：按交易活跃度筛选样本、剔除停牌期、只保留有分析师覆盖的公司，都是在条件化某个（可能是碰撞的）变量。这类隐性选择偏差在代码里看不出来，只在 DAG 里看得出来。
7. **LATE 与 ATE 的混用**：异质效应下 DML 的 PLR 系数是加权平均，权重取决于处理方差结构；把它写成“该因子对全市场的效应”是高估。
8. **多重比较与文件抽屉**：同一份数据上试了 40 个控制集与 20 个样本期，再报告最好的那个显著结果，本质是用研究者自由度替换了统计显著性。控制集必须在看到结果前由 DAG 决定。

---

## 关联卡片

- [交易者的机器学习（不自欺版）](machine-learning.md)
- [金融特征重要性与替代效应：MDI / MDA / SFI 与聚类特征重要性](feature-importance-mdi-mda-sfi.md)
- [交易者的统计学](statistics.md)
- [滚动前推与组合清除交叉验证 CPCV](../03-backtesting-validation/walk-forward-and-cpcv.md)
- [ML4T 机器学习交易全链路架构：从数据宇宙、特征工程、因果推断到实盘治理](../06-research-systems/ml4t-end-to-end-pipeline.md)
- [学术争论尸检：复杂度之美（Kelly et al. vs 简约原则的高维岭回归边界）](../07-postmortems-cases/case-virtue-of-complexity-debate.md)
- [横截面机器学习的资产定价：零基准样本外 R²、IPCA 与无套利 SDF](../02-strategies/equities/ml-empirical-asset-pricing-and-cross-sectional-models.md)
