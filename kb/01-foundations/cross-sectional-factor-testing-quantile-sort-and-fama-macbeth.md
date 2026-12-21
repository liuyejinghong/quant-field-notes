---
id: found-cross-sectional-factor-testing-fama-macbeth
title: "横截面因子检验：分层组合排序、Fama-MacBeth 两步回归与 Shanken 修正"
domain: 01-foundations
subdomain: statistics
kind: concept
markets: [equities, multi-asset]
tags: [cross-section, factor-testing, portfolio-sorts, fama-macbeth, shanken, newey-west, quantile-sort, multiple-testing]
evidence: peer-reviewed
sources:
  - "Fama, E. F., & MacBeth, J. D. (1973). Risk, Return, and Equilibrium: Empirical Tests. Journal of Political Economy 81(3), 607-636. DOI: 10.1086/260061."
  - "Shanken, J. (1992). On the Estimation of Beta-Pricing Models. The Review of Financial Studies 5(1), 1-33. DOI: 10.1093/rfs/5.1.1."
  - "Shanken, J., & Zhou, G. (2007). Estimating and Testing Beta Pricing Models: Alternative Methods and their Performance in Simulations. Journal of Financial Economics 84(1), 40-86. DOI: 10.1016/j.jfineco.2006.02.003."
  - "Hou, K., Xue, C., & Zhang, L. (2020). Replicating Anomalies. The Review of Financial Studies 33(5), 2019-2133. DOI: 10.1093/rfs/hhy131."
  - "Patton, A. J., & Timmermann, A. (2010). Monotonicity in asset returns: New tests with applications to the term structure, the CAPM, and portfolio sorts. Journal of Financial Economics 98(3), 605-625. DOI: 10.1016/j.jfineco.2010.06.006."
  - "Gow, I. D., Ormazabal, G., & Taylor, D. J. (2010). Correcting for Cross-Sectional and Time-Series Dependence in Accounting Research. The Accounting Review 85(2), 483-512. DOI: 10.2308/accr.2010.85.2.483."
  - "Jagannathan, R., & Wang, Z. (1998). An Asymptotic Theory for Estimating Beta-Pricing Models Using Cross-Sectional Regression. The Journal of Finance 53(4), 1285-1309. DOI: 10.1111/0022-1082.00053."
  - "Newey, W. K., & West, K. D. (1987). A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix. Econometrica 55(3), 703-708. DOI: 10.2307/1913610."
  - "Hansen, L. P., & Hodrick, R. J. (1980). Forward Exchange Rates as Optimal Predictors of Future Spot Rates: An Econometric Analysis. Journal of Political Economy 88(5), 829-853. DOI: 10.1086/260910."
  - "Cochrane, J. H. (2005). Asset Pricing, Revised Edition. Princeton University Press. ISBN: 9780691121376."
updated: 2026-12-21
summary: "分层组合排序刻画单调性与非线性，Fama-MacBeth 两步回归估计线性风险溢价；两者分别受微盘/断点与 Shanken 误差变量、NW/HH 重叠修正和多重检验约束。"
---

# 横截面因子检验：分层组合排序、Fama-MacBeth 两步回归与 Shanken 修正

> **核心判断**：分层组合排序回答“分档收益长什么样、是否单调、非线性在哪里”，Fama-MacBeth 两步回归回答“控制多个特征或贝塔后的线性风险溢价是多少”，横截面 IC 只回答“排序相关有多稳定”；三者不可互相替代，且都受断点与加权口径、微盘放大、成本换手、重叠修正与多重检验约束。

## 1. 分层组合排序：单变量、双变量与断点口径

按因子值把资产分入 $P_1,\dots,P_G$（常用 $G=5$ 或 $10$），组合收益与多空收益为

$$
R_{p,t}=\sum_{i\in P_p}w_{i,t-1}R_{i,t},
\quad
w^{\mathrm{EW}}_{i,t-1}=\frac{1}{N_{p,t}},
\quad
w^{\mathrm{VW}}_{i,t-1}=\frac{\mathrm{MCap}_{i,t-1}}{\sum_{j\in P_{p,t}}\mathrm{MCap}_{j,t-1}},
\quad
R_{\mathrm{LS},t}=R_{\mathrm{top},t}-R_{\mathrm{bottom},t}
$$

单变量排序看整体梯度；双变量排序要区分**独立排序**：按两个因子各自的全样本断点独立分档（如 $5\times5$ 网格，可能出现空格）；**条件排序**：先按一个因子分档，再在每个档内按另一因子分档，两者回答的问题不同。三个容易改变结论的口径选择：

- **分档数与断点样本**：5 档与 10 档的极端组样本量不同；用 NYSE 股票计算断点与用全样本计算断点，会把微盘股的分布差异带进分组。全样本断点下微盘股更容易填满低分位组，等权时被过度加权。
- **EW 与 VW**：EW 给每只股票相同权重，小市值股票的极端收益对组合贡献被放大；VW 按上期市值加权，更接近可容量组合，但会稀释小盘信号。报告必须写明加权口径，并与因子定义、断点样本一致。
- **断点与加权对齐**：Hou、Xue 与 Zhang（2020）在 NYSE 断点加市值加权口径下复现 452 个异象，65% 不能通过 $|t|>1.96$，在 5% 多重检验门槛 2.78 下失败率升至 82%，交易摩擦类异象有 96% 不能通过 1.96。这组数字说明“改用更严格的分组与加权口径”本身就会淘汰大量异象；不能把美股 452 个异象的失败率直接外推到 A 股或其他资产。A 股的主板断点、市值加权与微盘壳价值证据见 [案例拆解：A 股异象复现——469 个异象在市值加权下 83%–87% 不显著与 CH-3 / CH-4 定价](../07-postmortems-cases/case-anomaly-replication-in-china-a-shares.md)。

只检验顶底两组差值会丢掉中间分档的信息。Patton 与 Timmermann（2010）提出基于非参数 bootstrap 的 MR 与 Up/Down 单调性检验，同时利用所有分档信息，并给出双变量联合单调性检验；文中示例包括短期反转、动量与规模分档，且顶底 $t$ 检验可以显著而中间分档并不单调。落地时应报告全分档收益序列与相邻差分、单调性检验或全分档方向一致性摘要；若因子经济含义是非线性的，要明确写出预期形状，不要把“顶底显著”写成“因子单调有效”。脚本中的 `monotonicity_summary` 只是描述性摘要（`argsort` 双排序为无并列简写），不能替代 Patton 与 Timmermann（2010）的 bootstrap MR/Up-Down 检验。

毛多空收益必须扣除换手与摩擦后才能比较：$R^{\mathrm{net}}_{\mathrm{LS},t}=R^{\mathrm{gross}}_{\mathrm{LS},t}-\mathrm{Turnover}_t\times c_{\mathrm{unit}}-\mathrm{Borrow}_t-\mathrm{Impact}_t$。其中 $c_{\mathrm{unit}}$ 仅含佣金与价差（不含已单列的冲击成本 $\mathrm{Impact}_t$），并要固定单边还是往返口径，换手要按分档成员变动或权重变动计算；融券费、做空约束与冲击成本在微盘或高换手因子上往往主导净收益。最低报告口径是 **Gross / Net / 2× 摩擦** 三列，并给出容量与参与率上限；成本与换手的通用审查见 [回测核心评估指标体系与解读陷阱](../03-backtesting-validation/backtest-metrics.md)。

## 2. Fama-MacBeth 两步截面回归

Fama 与 MacBeth（1973）的两步法把“贝塔估计”和“风险溢价估计”分开，原文具体实证表与样本期未逐页核读，本卡只写方法学步骤；Cochrane（2005）在教科书层面对两步法及其误差变量修正做了系统整理。第一阶段用时间序列回归估计每只资产的因子暴露：

$$
R_{i,t}=\alpha_i+\beta_i'f_t+\varepsilon_{i,t}
\quad\Longrightarrow\quad
\hat\beta_i
$$

第二阶段逐期做横截面回归，有两种常见设定：**特征回归** $R_{i,t}=\gamma_{0,t}+Z_{i,t-1}'\gamma_t+\eta_{i,t}$，回归元是可直接观测的滞后特征 $Z_{i,t-1}$；**贝塔定价回归** $R_{i,t}=\gamma_{0,t}+\hat\beta_i'\gamma_t+\eta_{i,t}$，回归元是第一阶段估计出的 $\hat\beta_i$。对逐期系数序列取均值与标准误：$\hat\gamma_k=\frac{1}{T}\sum_{t=1}^{T}\hat\gamma_{k,t}$，$\mathrm{SE}_{\mathrm{FM}}(\hat\gamma_k)=s(\hat\gamma_{k,t})/\sqrt{T}$。其中 $s(\cdot)$ 是系数序列的样本标准差（通常用 $T-1$ 分母）。OLS 逐期截面回归对所有资产等权，小市值股票影响更大；WLS 可用逆残差方差或市值作为权重 $W_t$，结果会向大市值或低残差方差资产倾斜。选择 OLS 还是 WLS 要与组合口径（EW 还是 VW）对照，不能一边用等权组合讲故事、一边用市值加权 FM 下结论。

## 3. Shanken（1992）误差变量修正与结构边界

在**贝塔定价回归**中，第二阶段回归元 $\hat\beta_i$ 含第一阶段估计误差，形成 errors-in-variables；Shanken（1992）给出的标准修正把第一阶段时间序列残差协方差项乘以误差变量放大因子，并在斜率块加入因子协方差项。按两阶段 OLS 的标准线性化，可写成：

$$
\hat V_{\mathrm{Shanken}}(\hat\gamma)
=
\frac{1}{T}\left[
(1+c)\,(X'X)^{-1}X'\hat\Sigma_\varepsilon X(X'X)^{-1}
+
\begin{pmatrix}
0 & 0\\
0 & \hat\Sigma_f
\end{pmatrix}
\right],
\qquad
c=\hat\gamma'\hat\Sigma_f^{-1}\hat\gamma
$$

其中 $X=[1,\hat\beta]$，$\hat\Sigma_\varepsilon$ 是第一阶段时间序列回归 $R_{i,t}=\alpha_i+\beta_i'f_t+\varepsilon_{i,t}$ 的残差协方差矩阵（跨资产 $N\times N$），$\hat\Sigma_f$ 是因子收益协方差矩阵，$\hat\gamma$ 为斜率风险溢价向量（不含截距）。等价写法为

$$
\hat V_{\mathrm{Shanken}}(\hat\gamma)
=
\widehat{\mathrm{Var}}_{\mathrm{FM}}(\hat\gamma)
+
\frac{c}{T}(X'X)^{-1}X'\hat\Sigma_\varepsilon X(X'X)^{-1}
$$

其中 $\widehat{\mathrm{Var}}_{\mathrm{FM}}(\hat\gamma)$ 由逐期 FM 系数序列直接估计，已含 $\hat\Sigma_f/T$，不得再把因子项重复相加。单因子时 $c=\hat\gamma^2/\hat\sigma_f^2$，乘子为 $1+c$，同时斜率方差还要计入 $\hat\sigma_f^2/T$ 的因子协方差项。结构边界必须写清：

- **只适用于贝塔定价两步回归**：直接特征回归的回归元 $Z_{i,t-1}$ 是可观测滞后特征，不存在第一阶段估计 $\hat\beta$ 的误差变量，不能把标准误乘上 $\sqrt{1+c}$；
- **滚动时变 $\hat\beta$ 不可机械套用**：固定样本第一阶段的 $\hat\beta$ 误差结构与滚动窗口、时变贝塔或状态空间估计不同，$c=\hat\gamma'\hat\Sigma_f^{-1}\hat\gamma$ 不能直接移植，应使用块自助、显式误差变量模型或相应渐近理论；
- **WLS/GLS 与结构边界**：该块结构对任意对称权重（OLS/WLS/GLS）成立；仅当额外施加因子组合约束、零贝塔利率/截距设定或模型误设时结构才变。从 FM 系数序列方差 $\widehat{\mathrm{Var}}_{\mathrm{FM}}(\hat\gamma)$ 出发时已含 $\hat\Sigma_f/T$，不得重复相加；也不能只背乘子 $1+c$ 而忽略 $\hat\Sigma_f/T$；
- **原文推导边界**：Shanken（1992）Theorem 1 的完整协方差推导、有限样本高阶项与加权变体未逐页核读，生产实现前应以原文或权威实现核对；Shanken 与 Zhou（2007）的 Q 统计量含 $1+(\bar F+\lambda)'\Delta^{-1}(\bar F+\lambda)$ 分母，也说明修正项依赖因子均值与协方差结构；
- **条件异方差与误设**：Jagannathan 与 Wang（1998）指出条件异方差下 FM 标准误未必高估风险溢价精度；因子误设时风险溢价估计可有偏且 $t$ 值依概率趋于无穷（即使真实溢价为零），特征回归的 $t$ 值在误设下也会发散，可作为误设诊断但不能当作因果风险溢价。

## 4. 重叠收益、NW/HH 与 Gow 警示

当第二阶段系数序列 $\{\hat\gamma_{k,t}\}$ 存在自相关或使用重叠 $h$ 期收益时，把朴素 $\mathrm{SE}_{\mathrm{FM}}$ 换成 HAC 标准误。Newey 与 West（1987）的 Bartlett 核为 $\hat S_\gamma(L)=\hat\Gamma_0+2\sum_{l=1}^{L}w_l\hat\Gamma_l$，$w_l=1-l/(L+1)$，$\mathrm{SE}_{\mathrm{NW}}=\sqrt{\hat S_\gamma(L)/T}$；对单个系数序列，$\hat\Gamma_l=\frac{1}{T}\sum_{t=l+1}^{T}(\hat\gamma_t-\bar{\hat\gamma})(\hat\gamma_{t-l}-\bar{\hat\gamma})$ 为去均值序列除以 $T$ 的 $l$ 阶样本自协方差。Hansen 与 Hodrick（1980）对重叠 $h$ 期误差的 MA($h-1$) 结构使用等权截断 $w_l=1$、$L=h-1$：$\hat S_{\mathrm{HH}}=\hat\Gamma_0+2\sum_{l=1}^{h-1}\hat\Gamma_l$，$\mathrm{SE}_{\mathrm{HH}}=\sqrt{\hat S_{\mathrm{HH}}/T}$。HH 的 uniform 核不是半正定核，有限样本下 $\hat S_{\mathrm{HH}}\le 0$ 时必须显式标记无效或抛错，回退到 Bartlett HAC、块自助或非重叠抽样，严禁静默截断为 0 后开方；细节与有限样本偏差见 [重叠标签 IC 序列自相关、VIF 推导与 HAC 检验](overlapping-horizon-ic-hac-and-hansen-hodrick.md)。

Gow、Ormazabal 与 Taylor（2010）的警示针对另一维度：Newey-West 修正的 Fama-MacBeth 标准误不能同时吸收横截面依赖与时间序列依赖，同时修正两类依赖会实质改变会计研究中的推断结论。对 $\hat\gamma_{k,t}$ 做 NW 只处理了系数序列的时间自相关，不能替代对面板残差横截面相关的处理；面板聚类与双向标准误见 [面板标准误：Petersen 误差结构、双向聚类与 Driscoll-Kraay 时空 HAC](panel-standard-errors-clustering-and-driscoll-kraay.md)。

## 5. 分层组合、FM 与横截面 IC 的取舍矩阵

| 方法 | 回答的问题 | 主要优势 | 主要代价与边界 |
| :--- | :--- | :--- | :--- |
| **分层组合排序** | 分档收益梯度、单调性、非线性与多空价差 | 直观、可展示全分档形状、可做双变量条件排序 | 受断点样本、5/10 档、EW/VW 与微盘放大影响；难以同时控制多个特征；顶底显著不等于单调 |
| **Fama-MacBeth** | 控制多个特征或贝塔后的线性风险溢价与显著性 | 可多特征联合回归、逐期截面回归、支持 WLS | 强加线性设定；贝塔定价回归需 Shanken 类修正；重叠与误设下标准误易失真；仍受遗漏因子影响 |
| **横截面 IC / ICIR** | 因子排序与未来收益的逐期相关及其稳定性 | 计算快、便于批量筛查；Spearman rank IC 或缩尾后的 IC 对极端收益相对稳健（Pearson IC 并不稳健） | 压缩尾部与非线性信息；无法直接给出多空组合收益；IC 序列同样受重叠、自相关与多重检验影响 |

三者都需要多重检验约束：单次 $|t|>1.96$ 不够，候选因子池搜索沿用 [交易者的统计学](statistics.md) 的 $t>3$ 与 DSR 口径；Hou、Xue 与 Zhang（2020）在 452 个异象上给出的 5% 多重检验门槛为 2.78，也说明门槛应随搜索规模抬升。

## 6. 可运行纯 numpy/stdlib 参考脚本

```python
import math
import numpy as np


def quantile_sort(factor, ret, weights=None, n_groups=5, breakpoints=None):
    f, r = np.asarray(factor, float), np.asarray(ret, float)
    w = np.ones_like(f) if weights is None else np.asarray(weights, float)
    assert f.shape == r.shape == w.shape and f.ndim == 1 and f.size >= n_groups
    assert np.all(np.isfinite(w)) and np.all(w >= 0.0) and w.sum() > 0
    cuts = (np.quantile(f, np.linspace(0.0, 1.0, n_groups + 1)[1:-1]) if breakpoints is None
            else np.asarray(breakpoints, float))
    assert cuts.size == n_groups - 1
    g = np.clip(np.searchsorted(cuts, f, side="right"), 0, n_groups - 1)
    rets, counts, share = np.full(n_groups, np.nan), np.zeros(n_groups, int), np.zeros(n_groups)
    for k in range(n_groups):
        m = g == k
        counts[k], share[k] = int(m.sum()), float(w[m].sum() / w.sum())
        if m.any():
            rets[k] = float(np.sum(w[m] * r[m]) / w[m].sum())
    ls = float(rets[-1] - rets[0]) if counts[0] > 0 and counts[-1] > 0 else float("nan")
    return {"group_ret": rets, "counts": counts, "weight_share": share, "ls": ls}

def fm_two_pass(exposure, ret, weights=None):
    Z, R = np.asarray(exposure, float), np.asarray(ret, float)
    T, N, K = Z.shape
    assert T >= 2 and R.shape == (T, N)
    X = np.concatenate([np.ones((T, N, 1)), Z], axis=2)
    path = np.empty((T, K + 1))
    for t in range(T):
        w = np.ones(N) if weights is None else np.asarray(weights[t], float)
        assert np.all(w > 0) and w.size == N
        w = w / w.sum() * N
        Xw = X[t].T * w
        path[t] = np.linalg.solve(Xw @ X[t], Xw @ R[t])
    mean = path.mean(axis=0)
    se = path.std(axis=0, ddof=1) / math.sqrt(T)
    return {"gamma_path": path, "gamma_mean": mean, "se_fm": se, "t_fm": mean / se}

def shanken_multiplier(gamma, sigma_f):
    g, S = np.asarray(gamma, float).ravel(), np.atleast_2d(np.asarray(sigma_f, float))
    return 1.0 + float(g @ np.linalg.solve(S, g))

def nw_hh_se(series, lags, kernel="bartlett"):
    x = np.asarray(series, float)
    T = x.size
    assert T > 1 and lags >= 0
    assert kernel in ("bartlett", "uniform")
    if not np.all(np.isfinite(x)):
        return {"lrv": float("nan"), "se": None, "valid": False}
    xc = x - x.mean()
    lrv = float(xc @ xc / T)
    for k in range(1, min(int(lags), T - 1) + 1):
        weight = 1.0 - k / (lags + 1.0) if kernel == "bartlett" else 1.0
        lrv += 2.0 * weight * float(xc[: T - k] @ xc[k:] / T)
    if lrv <= 0.0:
        return {"lrv": float(lrv), "se": None, "valid": False}
    return {"lrv": float(lrv), "se": math.sqrt(lrv / T), "valid": True}

# 仅作描述性摘要，并非 Patton-Timmermann 的 bootstrap MR/Up-Down 检验；
# argsort 双排序是无并列（no ties）时的秩次简写
def monotonicity_summary(group_ret):
    g = np.asarray(group_ret, float)
    diffs = np.diff(g)
    corr = float(np.corrcoef(np.arange(g.size), np.argsort(np.argsort(g)))[0, 1])
    return {"diffs": diffs, "monotone_up": bool(np.all(diffs > 0)),
            "monotone_down": bool(np.all(diffs < 0)),
            "positive_steps": int(np.sum(diffs > 0)), "rank_corr": corr,
            "top_minus_bottom": float(g[-1] - g[0])}


if __name__ == "__main__":
    rng = np.random.default_rng(20261221)
    N = 100
    factor = np.linspace(-1.0, 1.0, N)
    ret = 0.02 + 0.03 * factor + rng.normal(0.0, 0.002, N)
    ret[:10], mcap = 0.80, np.full(N, 100.0)
    mcap[:10] = 1.0
    ew = quantile_sort(factor, ret, n_groups=5)
    vw = quantile_sort(factor, ret, weights=mcap, n_groups=5)
    cuts_large = np.quantile(factor[10:], [0.2, 0.4, 0.6, 0.8])
    vw_nyse = quantile_sort(factor, ret, weights=mcap, n_groups=5, breakpoints=cuts_large)
    assert abs(ew["weight_share"].sum() - 1.0) < 1e-12 and abs(vw["weight_share"].sum() - 1.0) < 1e-12
    assert ew["counts"].sum() == N and ew["ls"] < 0.0 < vw["ls"]
    empty = quantile_sort(factor, ret, breakpoints=np.array([-2.0, -1.5, -1.2, -1.1]))
    assert empty["counts"][0] == 0 and math.isnan(empty["ls"])
    print("[1] EW group_ret:", np.round(ew["group_ret"], 4), "LS=%.4f" % ew["ls"])
    print("    VW group_ret:", np.round(vw["group_ret"], 4), "LS=%.4f" % vw["ls"])
    print("    VW/NYSE cuts counts:", vw_nyse["counts"], "LS=%.4f" % vw_nyse["ls"])
    T, N, K = 120, 80, 2
    Z = rng.normal(0.0, 1.0, size=(T, N, K))
    true_gamma = np.array([0.01, 1.2, -0.4])
    R = (true_gamma[0] + Z[..., 0] * true_gamma[1] + Z[..., 1] * true_gamma[2]
         + rng.normal(0.0, 0.05, size=(T, N)))
    fm = fm_two_pass(Z, R)
    # 直接特征回归不乘 Shanken：SE 严格等于系数序列标准差 / sqrt(T)，不做 sqrt(1+c) 放大
    assert np.allclose(fm["se_fm"], fm["gamma_path"].std(axis=0, ddof=1) / math.sqrt(T), rtol=1e-12)
    print("[2] FM gamma_mean:", np.round(fm["gamma_mean"], 4), "SE:", np.round(fm["se_fm"], 4))
    print("    SE_FM == std(ddof=1)/sqrt(T) (no Shanken for feature regression): True")
    T2, N2 = 240, 60
    f = rng.normal(0.02, 0.04, size=T2)
    beta_true = rng.uniform(0.5, 1.5, size=N2)
    R_bp = beta_true[None, :] * f[:, None] + rng.normal(0.0, 0.05, size=(T2, N2))
    beta_hat = np.linalg.lstsq(np.column_stack([np.ones(T2), f]), R_bp, rcond=None)[0][1]
    bp = fm_two_pass(np.repeat(beta_hat[None, :, None], T2, axis=0), R_bp)
    gamma_slope, sigma_f = bp["gamma_mean"][1], float(np.var(f, ddof=1))
    mult = shanken_multiplier(np.array([gamma_slope]), sigma_f)
    assert mult > 1.0 and np.isclose(mult, 1.0 + gamma_slope ** 2 / sigma_f, rtol=1e-12)
    print("[3] beta-pricing gamma=%.4f, sigma_f=%.5f, Shanken mult=%.4f" % (gamma_slope, sigma_f, mult))
    T3, e = 200, rng.normal(0.0, 1.0, 200)
    ar = np.empty(T3)
    ar[0] = e[0]
    for t in range(1, T3):
        ar[t] = 0.5 * ar[t - 1] + e[t]
    naive = ar.std(ddof=1) / math.sqrt(T3)
    nw = nw_hh_se(ar, lags=5)
    ma2 = e[2:] + 0.6 * e[1:-1] + 0.3 * e[:-2]
    hh = nw_hh_se(ma2, lags=2, kernel="uniform")
    bad = nw_hh_se(np.tile([1.0, -1.0], 50), lags=1, kernel="uniform")
    assert nw["valid"] and nw["se"] > naive
    assert np.isclose(nw_hh_se(2.0 * ar, lags=5)["se"], 2.0 * nw["se"], rtol=1e-12)
    assert hh["valid"] and (not bad["valid"]) and bad["se"] is None and bad["lrv"] <= 0.0
    assert nw_hh_se([1.0, float("nan"), 2.0], lags=1)["valid"] is False
    print("[4] AR(1) naive SE=%.4f, NW SE=%.4f; HH(MA2) valid=%s; alt LRV=%.2f valid=%s"
          % (naive, nw["se"], hh["valid"], bad["lrv"], bad["valid"]))
    mono = monotonicity_summary(np.array([0.010, 0.015, 0.012, 0.020, 0.030]))
    assert mono["top_minus_bottom"] > 0 and not mono["monotone_up"] and mono["positive_steps"] == 3
    print("[5] monotonicity: diffs=", np.round(mono["diffs"], 4), "up=", mono["monotone_up"],
          "rank_corr=%.3f" % mono["rank_corr"], "top-bottom=%.3f" % mono["top_minus_bottom"])
```

脚本实际输出：

```text
[1] EW group_ret: [0.3998 0.0077 0.0202 0.0322 0.0447] LS=-0.3550
    VW group_ret: [0.0075 0.0077 0.0202 0.0322 0.0447] LS=0.0373
    VW/NYSE cuts counts: [28 18 18 18 18] LS=0.0393
[2] FM gamma_mean: [ 0.0103  1.2009 -0.3996] SE: [0.0005 0.0005 0.0005]
    SE_FM == std(ddof=1)/sqrt(T) (no Shanken for feature regression): True
[3] beta-pricing gamma=0.0156, sigma_f=0.00196, Shanken mult=1.1244
[4] AR(1) naive SE=0.0872, NW SE=0.1423; HH(MA2) valid=True; alt LRV=-0.98 valid=False
[5] monotonicity: diffs= [ 0.005 -0.003  0.008  0.01 ] up= False rank_corr=0.900 top-bottom=0.020
```

## 7. 失效方式与边界

- **断点与加权口径混淆**：用全样本断点配 EW，却把结果与 NYSE 断点配 VW 的文献比较；微盘股的极端收益会让同一因子在两种口径下符号相反。报告必须同时写明断点样本、分档数、加权方式与再平衡频率。
- **只看顶底价差**：顶底显著但中间分档非单调很常见（短期反转、动量、规模等）；只报多空价差会掩盖非线性与分档噪音，Patton 与 Timmermann（2010）的 MR/Up-Down 检验正是针对这一点。
- **成本、Shanken 与 HAC 误用**：换手率、单边/往返成本、融券费与冲击成本未扣或口径不统一；对直接特征回归乘 $\sqrt{1+c}$、对滚动时变 $\hat\beta$ 机械套用固定样本公式、或忽略因子协方差项 $\hat\Sigma_f/T$ 都会给出错误标准误；NW 滞后阶小于重叠期 $h-1$ 会漏掉正自协方差，HH 在 LRV 非正时不能开方，把 NW 修正的 FM 当成同时处理横截面与时间序列依赖也会过度自信（Gow 等，2010）。Shanken（1992）Theorem 1 完整推导未逐页核读，落地前需核对原文与实现。
- **误设与数据挖掘**：遗漏因子时风险溢价可有偏且 $t$ 值发散（Jagannathan 与 Wang，1998）；在大量候选因子中只报最优结果会放大假阳性，需按 [交易者的统计学](statistics.md) 与 [6 层反过拟合与跨标的零重调审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md) 做多重检验与 DSR/PBO 约束。
- **跨市场外推**：Hou、Xue 与 Zhang（2020）的 452 个异象失败率来自美股特定口径，不能直接当作 A 股或其他资产的普适比例；A 股需按主板断点、市值加权与本地定价模型另行复核。

## 关联卡片

- [面板标准误：Petersen 误差结构、双向聚类与 Driscoll-Kraay 时空 HAC](panel-standard-errors-clustering-and-driscoll-kraay.md)
- [交易者的统计学](statistics.md)
- [重叠标签 IC 序列自相关、VIF 推导与 HAC 检验](overlapping-horizon-ic-hac-and-hansen-hodrick.md)
- [因子预处理、再标准化与中性化流水线：Qlib / AlphaLens 实现对照与顺序陷阱](../09-indicators-factors/factor-preprocessing-neutralization-and-composite-pipeline.md)
- [回测核心评估指标体系与解读陷阱](../03-backtesting-validation/backtest-metrics.md)
- [案例拆解：A 股异象复现——469 个异象在市值加权下 83%–87% 不显著与 CH-3 / CH-4 定价](../07-postmortems-cases/case-anomaly-replication-in-china-a-shares.md)
- [股票市场中性（EMN）：因子中性化与特质波动率定仓](../02-strategies/equities/market-neutral-factor-neutralization-and-idiosyncratic-sizing.md)
- [横截面机器学习的资产定价：零基准样本外 R²、IPCA 与无套利 SDF](../02-strategies/equities/ml-empirical-asset-pricing-and-cross-sectional-models.md)
- [6 层反过拟合与跨标的零重调审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
