---
id: found-panel-standard-errors-clustering-and-driscoll-kraay
title: "面板标准误：Petersen 误差结构、双向聚类与 Driscoll-Kraay 时空 HAC"
domain: 01-foundations
subdomain: statistics
kind: concept
markets: [equities, multi-asset]
tags: [panel-data, clustered-standard-errors, two-way-clustering, driscoll-kraay, petersen, newey-west, fama-macbeth, cluster-bootstrap]
evidence: peer-reviewed
sources:
  - "Petersen, M. A. (2009). Estimating Standard Errors in Finance Panel Data Sets: Comparing Approaches. The Review of Financial Studies 22(1), 435-480. DOI: 10.1093/rfs/hhn053."
  - "Cameron, A. C., Gelbach, J. B., & Miller, D. L. (2011). Robust Inference With Multiway Clustering. Journal of Business & Economic Statistics 29(2), 238-249. DOI: 10.1198/jbes.2010.07136."
  - "Thompson, S. B. (2011). Simple Formulas for Standard Errors That Cluster by Both Firm and Time. Journal of Financial Economics 99(1), 1-10. DOI: 10.1016/j.jfineco.2010.08.016."
  - "Driscoll, J. C., & Kraay, A. C. (1998). Consistent Covariance Matrix Estimation with Spatially Dependent Panel Data. The Review of Economics and Statistics 80(4), 549-560. DOI: 10.1162/003465398557825."
  - "Hoechle, D. (2007). Robust Standard Errors for Panel Regressions with Cross-Sectional Dependence. The Stata Journal 7(3), 281-312. DOI: 10.1177/1536867X0700700301."
  - "Gow, I. D., Ormazabal, G., & Taylor, D. J. (2010). Correcting for Cross-Sectional and Time-Series Dependence in Accounting Research. The Accounting Review 85(2), 483-512. DOI: 10.2308/accr.2010.85.2.483."
  - "Cameron, A. C., Gelbach, J. B., & Miller, D. L. (2008). Bootstrap-Based Improvements for Inference with Clustered Errors. The Review of Economics and Statistics 90(3), 414-427. DOI: 10.1162/rest.90.3.414."
  - "Newey, W. K., & West, K. D. (1987). A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix. Econometrica 55(3), 703-708. DOI: 10.2307/1913610."
  - "Hansen, L. P., & Hodrick, R. J. (1980). Forward Exchange Rates as Optimal Predictors of Future Spot Rates: An Econometric Analysis. Journal of Political Economy 88(5), 829-853. DOI: 10.1086/260910."
updated: 2026-12-21
summary: "金融面板残差常同时有公司序列相关与时间共同冲击；先定固定效应，再按误差结构选公司/时间/双向聚类或 DK，小簇数与非正定必须守卫。"
---

# 面板标准误：Petersen 误差结构、双向聚类与 Driscoll-Kraay 时空 HAC

> **核心判断**：金融面板残差常同时有公司内序列相关与截面共同冲击；忽略任一维度都会让 OLS、White 或单向聚类标准误严重低估。先按经济设定写清固定效应与误差结构，再选聚类维度；小簇数或双向容斥非正定时必须回退到自助抽样、合适临界值或更保守的聚类口径。

## 1. Petersen 四类误差结构与 42% 调查比例

面板回归写成

$$
y_{it}=\beta'x_{it}+\alpha_i+\lambda_t+\varepsilon_{it}
$$

按误差中是否存在公司效应 $\alpha_i$ 与时间效应 $\lambda_t$，分成四类结构：i.i.d.（两者皆无）、仅公司效应（同公司跨期相关）、仅时间效应（同一期跨公司共同冲击）、两者并存。Petersen（2009）的模拟与调查给出四条核心结论：仅公司效应时 OLS、White 与 Fama-MacBeth（FM）标准误均向下偏，按公司聚类无偏；仅时间效应时 FM 标准误无偏；两者并存时需双向聚类；公司固定效应只在效应为固定常数时消除偏差，临时公司效应下仍会低估。该文调查 2001–2004 年 JF/JFE/RFS 207 篇含面板回归论文，其中 42% 未调整面板标准误；这个比例只代表其调查样本，不应外推到所有领域或当前年份。

一个容易忽略的设定差异：若回归元在时间上完全 i.i.d.、误差只是加性随机截距，OLS 未必低估；金融面板中回归元与误差往往同时具有公司或时间持续性，本卡仿真因此让 $x_{it}$ 同时含公司、时间与特质成分，以匹配真实面板的持续性结构。

## 2. 四类标准误与双向聚类容斥

记 $X$ 为 $n\times K$ 设计矩阵，$e_{it}$ 为残差，$x_{it}$ 为对应行向量，$s^2=e'e/(n-K)$。四类协方差估计为：

$$
\hat V_{\mathrm{OLS}}=s^2(X'X)^{-1},
\qquad
\hat V_{\mathrm{White}}=c_{\mathrm{HC1}}(X'X)^{-1}\left(\sum_{i,t}x_{it}x_{it}'e_{it}^2\right)(X'X)^{-1},
\qquad c_{\mathrm{HC1}}=\frac{n}{n-K}
$$

$$
\hat V_g=c_g(X'X)^{-1}\left[\sum_{g=1}^{G}\left(\sum_{(i,t)\in g}x_{it}e_{it}\right)\left(\sum_{(i,t)\in g}x_{it}e_{it}\right)'\right] (X'X)^{-1},
\qquad c_g=\frac{G}{G-1}\frac{n-1}{n-K}
$$

双向聚类由公司聚类、时间聚类与 White 三项容斥得到（Thompson，2011；Cameron 等，2011）：

$$
\hat V_{\mathrm{firm,time}}=\hat V_{\mathrm{firm}}+\hat V_{\mathrm{time}}-\hat V_{\mathrm{White}}
$$

三项各自带有限样本修正。这个减法在有限样本中不保证半正定：可能出现负方差或负特征值。实现必须显式守卫，例如检查每个系数的方差为正且对称化后最小特征值不低于容差；不通过时标记无效，回退到公司或时间聚类、wild cluster bootstrap 或块自助，严禁把负方差静默截断为 0 后开方。Thompson（2011）只给出容斥结构，不保证有限样本必然半正定；Cameron 等（2011）强调小簇数时需要有限样本修正与合适临界值。

小簇数警戒线：$G<30$–$50$ 是实务经验警戒线，$G$ 是簇数而非观测数；Cameron、Gelbach 与 Miller（2008）的模拟聚焦 5–30 个簇，指出该区间标准渐近检验过拒，cluster bootstrap-t 可把 10% 过拒率降到名义 5% 左右；小样本可用 $t(G-1)$ 或双向的 $t(\min(G,H)-1)$ 临界值，并优先配合 cluster bootstrap-t。本卡仿真中 $G=10$ 时正态临界值拒绝率 8.5%，$t(9)$ 为 5.5%，cluster bootstrap-t 为 6.0%；6.0% 与 5.5% 的差异属 200 次 MC 噪声，未显示 bootstrap-t 优于 $t(G-1)$。

## 3. Driscoll-Kraay 时空 HAC 与非平衡扩展

Driscoll 与 Kraay（1998）先对每期得分做截面加总，再对得分序列做 Newey-West HAC。记 $I_t$ 为第 $t$ 期观测到的公司集合，$h_t=\sum_{i\in I_t}x_{it}e_{it}$，则

$$
\hat\Omega_l=\sum_{t=l+1}^{T}h_t h_{t-l}',
\qquad
\hat S_T=\hat\Omega_0+\sum_{l=1}^{m}w(l,m)(\hat\Omega_l+\hat\Omega_l'),
\qquad
\hat V_{\mathrm{DK}}=c_{\mathrm{DK}}(X'X)^{-1}\hat S_T(X'X)^{-1}
$$

其中 $w(l,m)=1-l/(m+1)$ 为 Bartlett 核（Newey 与 West，1987），$c_{\mathrm{DK}}=\frac{T}{T-1}\frac{n-1}{n-K}$ 是本卡脚本采用的有限样本口径；不同软件实现可能不同，不能把它当作通用默认。若改用截面平均 $\bar h_t=\frac{1}{N_t}\sum_i x_{it}e_{it}$，需配套相应缩放。DK 的一致性依赖时间维度 $T$ 增大，可同时稳健于一般形式的横截面/空间依赖与时间依赖；它处理的是共同冲击与时空相关，不替代固定效应设定。

Hoechle（2007）的 `xtscc` 把 DK 扩展到非平衡面板，并报告 Monte Carlo：横截面依赖下 OLS、White、Rogers 聚类与 Newey-West 的覆盖率远低于名义水平，DK 更稳健但略偏乐观；空间独立时 Rogers 聚类更优；因此横截面依赖预检验仅作依赖诊断标记，仍应全口径并行报告多种标准误，不能据此只报单一口径。若使用重叠 $h$ 期误差的 Hansen-Hodrick 等权截断核，有限样本下长期方差可能非正，必须像 [重叠标签 IC 序列自相关、VIF 推导与 HAC 检验](overlapping-horizon-ic-hac-and-hansen-hodrick.md) 那样做负方差守卫；本卡 DK 脚本使用半正定的 Bartlett 核。

## 4. 实务决策树

| 情形 | 首选 | 备选与警戒 |
| :--- | :--- | :--- |
| 仅公司效应，$G$ 足够 | 公司聚类 | 小 $G$ 用 wild cluster bootstrap 与 $t(G-1)$；不要用时间聚类替代 |
| 仅时间效应 | 时间聚类或 FM | FM 在纯时间效应下无偏；时间聚类在 $T$ 小簇少时同样过拒 |
| 公司与时间效应并存 | 双向聚类 | $G$ 或 $H$ 小则 bootstrap；$T$ 大且横截面依赖强时用 DK 作补充 |
| $T$ 小、$N$ 大 | 双向聚类或 FM 回退 | 不要用 DK；DK 依赖 $T$ 增大 |
| 横截面依赖强、$T$ 大 | DK | 预检验仅作依赖诊断标记，仍全口径并行报告多种标准误；空间独立时聚类更优，DK 略偏乐观 |
| 固定效应设定 | 先写清公司/时间固定效应 | 固定效应只吸收加性常数效应，不自动解决临时效应与残差相关 |

落地时至少报告 OLS、White、公司聚类、时间聚类、双向聚类与 DK 的敏感性对照，并注明簇数与临界值口径；预检验仅作依赖诊断标记，仍全口径并行报告多种标准误，不能只报告最有利的一种。

## 5. 与 FM+NW 的对比边界

FM 先逐期做横截面回归，再对系数序列取均值与标准误；Newey-West 修正的 FM 只对系数序列做时间序列 HAC。Petersen（2009）显示：纯时间效应下 FM 标准误无偏；公司效应下 FM 标准误向下偏。Gow、Ormazabal 与 Taylor（2010）进一步指出，Z2 统计量与 NW 修正的 FM 标准误不能同时修正横截面与时间序列依赖，同时修正两类依赖会实质改变会计研究中的推断结论。NW/HAC 只吸收时间序列自相关，时间不变的固定公司效应成分会被均值吸收，任何滞后阶的 HAC 都无法恢复，也不能替代对面板残差横截面相关的处理。FM 的设定、Shanken 修正与重叠 NW/HH 细节见 [横截面因子检验：分层组合排序、Fama-MacBeth 两步回归与 Shanken 修正](cross-sectional-factor-testing-quantile-sort-and-fama-macbeth.md)。

## 6. 可运行纯 numpy/stdlib 面板仿真

以下脚本生成 $N=100,T=50$ 的面板，比较各标准误均值与系数跨重复 Monte Carlo 标准差之比（理想值 1），并检查双向守卫、$T$ 敏感性与小簇数拒绝率。FM 比值用 FM 估计量自身的 Monte Carlo 标准差作分母。

```python
import math
import numpy as np
def two_way_cov(Vf, Vt, Vw, tol=1e-12):
    Vf, Vt, Vw = np.asarray(Vf, float), np.asarray(Vt, float), np.asarray(Vw, float)
    V = (Vf + Vt - Vw)
    V = (V + V.T) / 2.0
    if not np.all(np.isfinite(V)):
        return V, False, float("nan")
    eigmin = float(np.linalg.eigvalsh(V).min())
    ok = bool(np.all(np.diag(V) > 0.0) and eigmin >= -tol * max(1.0, float(np.trace(V))))
    return V, ok, eigmin
def nw_se(series, lags):
    z = np.asarray(series, float) - float(np.mean(series))
    T = z.size
    lrv = float(z @ z) / T
    for lag in range(1, min(lags, T - 1) + 1):
        lrv += 2.0 * (1.0 - lag / (lags + 1.0)) * float(z[: T - lag] @ z[lag:]) / T
    return math.sqrt(lrv / T) if lrv > 0.0 else float("nan")
def panel_se(x, y, dk_lags=2):
    N, T = x.shape
    n, K = N * T, 2
    X = np.column_stack([np.ones(n), x.ravel()])
    yv = y.ravel()
    bread = np.linalg.inv(X.T @ X)
    beta = bread @ (X.T @ yv)
    e = yv - X @ beta
    V_ols = (float(e @ e) / (n - K)) * bread
    V_white = bread @ (X.T @ (X * (e ** 2)[:, None])) @ bread * n / (n - K)
    Xe = (X * e[:, None]).reshape(N, T, K)
    def cluster(meat, G):
        return G / (G - 1.0) * (n - 1.0) / (n - K) * bread @ meat @ bread
    fs, ts = Xe.sum(axis=1), Xe.sum(axis=0)
    V_firm = cluster(fs.T @ fs, N)
    V_time = cluster(ts.T @ ts, T)
    V_two, two_ok, _ = two_way_cov(V_firm, V_time, V_white)
    S = ts.T @ ts
    for lag in range(1, dk_lags + 1):
        w = 1.0 - lag / (dk_lags + 1.0)
        G_l = ts[lag:].T @ ts[:-lag]
        S += w * (G_l + G_l.T)
    V_dk = (T / (T - 1.0)) * ((n - 1.0) / (n - K)) * bread @ S @ bread
    xc = x - x.mean(axis=0, keepdims=True); yc = y - y.mean(axis=0, keepdims=True)
    bp = (xc * yc).sum(axis=0) / (xc ** 2).sum(axis=0)
    se = lambda V: math.sqrt(float(V[1, 1]))
    return {"beta": float(beta[1]), "fm_beta": float(bp.mean()),
            "OLS": se(V_ols), "White": se(V_white), "Firm": se(V_firm),
            "Time": se(V_time), "Two": se(V_two) if two_ok else float("nan"),
            "DK": se(V_dk) if V_dk[1, 1] > 0.0 else float("nan"),
            "FM": float(bp.std(ddof=1) / math.sqrt(T)),
            "FM_NW": nw_se(bp, 3), "two_ok": two_ok}
def simulate(structure, N=100, T=50, reps=200, seed=20261221):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(reps):
        x = (rng.normal(0, 1, N)[:, None] + rng.normal(0, 1, T)[None, :]
             + rng.normal(0, 0.7, (N, T)))
        alpha = rng.normal(0, 0.8, N) if structure in ("firm", "both") else np.zeros(N)
        lam = rng.normal(0, 0.8, T) if structure in ("time", "both") else np.zeros(T)
        y = x + alpha[:, None] + lam[None, :] + rng.normal(0, 0.5, (N, T))
        out.append(panel_se(x, y))
    mc_sd = np.std([r["beta"] for r in out], ddof=1)
    fm_sd = np.std([r["fm_beta"] for r in out], ddof=1)
    ratio = {k: float(np.nanmean([r[k] for r in out]) / mc_sd)
             for k in ["OLS", "White", "Firm", "Time", "Two", "DK"]}
    ratio["FM"] = float(np.mean([r["FM"] for r in out]) / fm_sd); ratio["FM_NW"] = float(np.mean([r["FM_NW"] for r in out]) / fm_sd)
    return ratio, sum(not r["two_ok"] for r in out)
def cluster_se(x, y, G):
    n = x.size
    assert G > 1 and n % G == 0  # 要求平衡簇且观测按簇排序（reshape 按块求和）
    X = np.column_stack([np.ones(n), x])
    bread = np.linalg.inv(X.T @ X)
    beta = bread @ (X.T @ y)
    e = y - X @ beta
    S = (X * e[:, None]).reshape(G, -1, 2).sum(axis=1)
    V = (G / (G - 1.0)) * ((n - 1.0) / (n - 2.0)) * bread @ (S.T @ S) @ bread
    return float(beta[1]), math.sqrt(float(V[1, 1]))
def small_g_rejection(G=10, T=50, reps=200, B=99, seed=20261221):
    rng = np.random.default_rng(seed)
    x = rng.normal(0, 1, G * T)
    rej = [0, 0, 0]
    for _ in range(reps):
        y = rng.normal(0, 1, G * T)
        b, se = cluster_se(x, y, G)
        t_obs = abs(b / se)
        rej[0] += t_obs > 1.96
        rej[1] += t_obs > 2.262
        e0, ybar, hits = y - y.mean(), y.mean(), 0
        for _ in range(B):
            # 残差乘 Rademacher 权重的 wild cluster bootstrap；未做杠杆调整的简化近似
            e_star = e0 * np.repeat(rng.choice([-1.0, 1.0], size=G), T)
            bs, ss = cluster_se(x, ybar + e_star, G)
            hits += (ss > 0.0 and abs(bs / ss) >= t_obs)
        rej[2] += (hits + 1) / (B + 1) <= 0.05
    return tuple(r / reps for r in rej)
if __name__ == "__main__":
    _, ok_bad, eig_bad = two_way_cov(np.eye(2), np.eye(2), 3.0 * np.eye(2))
    _, ok_good, eig_good = two_way_cov(np.eye(2), np.eye(2), np.eye(2))
    _, ok_nan, eig_nan = two_way_cov(np.array([[np.nan, 0.0], [0.0, 1.0]]), np.eye(2), np.eye(2))
    assert (not ok_bad) and eig_bad < 0.0 and ok_good and abs(eig_good - 1.0) < 1e-12
    assert (not ok_nan) and math.isnan(eig_nan)
    print("[1] guard: bad_ok=%s eigmin=%.2f | good_ok=%s eigmin=%.2f"
          % (ok_bad, eig_bad, ok_good, eig_good))
    print("[2] SE / MC SD ratios (N=100, T=50, reps=200, dk_lags=2)")
    print("    structure   OLS White  Firm  Time   Two    DK    FM  FM_NW invalid")
    for s in ["iid", "firm", "time", "both"]:
        r, inv = simulate(s)
        print("    %-9s %5.2f %5.2f %5.2f %5.2f %5.2f %5.2f %5.2f %6.2f %3d/200"
              % (s, r["OLS"], r["White"], r["Firm"], r["Time"], r["Two"], r["DK"],
                 r["FM"], r["FM_NW"], inv))
        if s == "firm":
            assert r["OLS"] < 0.5 and r["Firm"] > 0.85 and r["FM"] < 0.5
        if s == "time":
            assert r["Time"] > 0.8 and r["FM"] > 0.85 and r["OLS"] < 0.5
        if s == "both":
            assert r["Two"] > 0.9 and r["Two"] > r["OLS"] and r["Two"] > r["Firm"]
    _, inv10 = simulate("iid", N=100, T=10)
    _, inv200_iid = simulate("iid", N=100, T=200)
    rb10, invb10 = simulate("both", N=100, T=10)
    rb200, inv200 = simulate("both", N=100, T=200)
    print("[3] T= 10: iid invalid_two=%d/200; both Two=%.2f DK=%.2f OLS=%.2f invalid=%d/200"
          % (inv10, rb10["Two"], rb10["DK"], rb10["OLS"], invb10))
    print("[3] T=200: iid invalid_two=%d/200; both Two=%.2f DK=%.2f OLS=%.2f invalid=%d/200"
          % (inv200_iid, rb200["Two"], rb200["DK"], rb200["OLS"], inv200))
    rn, rt, rb = small_g_rejection()
    assert rb <= rn
    print("[4] small-G G=10 T=50 reps=200 B=99: normal=%.3f t(G-1)=%.3f boot-t=%.3f"
          % (rn, rt, rb))
```

脚本实际输出：

```text
[1] guard: bad_ok=False eigmin=-1.00 | good_ok=True eigmin=1.00
[2] SE / MC SD ratios (N=100, T=50, reps=200, dk_lags=2)
    structure   OLS White  Firm  Time   Two    DK    FM  FM_NW invalid
    iid        1.06  1.06  1.05  1.05  1.04  1.02  1.03   0.97   0/200
    firm       0.25  0.25  0.95  0.18  0.93  0.18  0.14   0.14   0/200
    time       0.17  0.17  0.13  0.89  0.88  0.87  1.01   0.95   0/200
    both       0.20  0.20  0.59  0.82  0.99  0.80  0.15   0.14   0/200
[3] T= 10: iid invalid_two=7/200; both Two=0.83 DK=0.69 OLS=0.23 invalid=0/200
[3] T=200: iid invalid_two=0/200; both Two=0.96 DK=0.56 OLS=0.14 invalid=0/200
[4] small-G G=10 T=50 reps=200 B=99: normal=0.085 t(G-1)=0.055 boot-t=0.060
```

读法与边界：i.i.d. 下各标准误约为 1；仅公司效应时 OLS/White 仅 0.25，时间聚类与 DK 也只有 0.18，公司聚类 0.95、双向聚类 0.93，FM 与 FM+NW 均仅 0.14；仅时间效应时公司聚类仅 0.13，时间聚类 0.89、双向 0.88、DK 0.87，FM 1.01；两者并存时双向聚类 0.99，DK 0.80，OLS/White 0.20。DK 在纯公司随机效应与持续回归元下无法靠截面平均恢复公司效应：`both` 结构中的永久公司分量经持续回归元进入得分后形成时间不变成分，被截距正规方程去均值移除；其方差 $\propto 1/N$ 不随 $T$ 衰减，而时间成分 $\propto 1/T$。$N=100$ 固定时 $T$ 从 50 增至 200 反而让公司分量占比上升，故 DK 相对覆盖率从约 0.80 降至约 0.56（解析近似约 0.58）；且本仿真 $\lambda_t$ 为白噪声，`dk_lags=2` 在此无关，增大 $T$ 不修复永久公司效应，双向聚类在 $T=200$ 时仍为 0.96。$T=10$ 的 i.i.d. 情形出现 7/200 次双向方差不正定，正好说明守卫不可省，且 $T=10$ 下各比值含有限样本向下偏差。小簇数 $G=10$ 的拒绝率从正态临界值的 8.5% 降到 $t(9)$ 的 5.5% 与 cluster bootstrap-t 的 6.0%，但 6.0% 与 5.5% 的差异在 200 次 MC 噪声内，未显示 bootstrap-t 优于 $t(G-1)$。200 次重复下 MC SD 的 $1\sigma$ 噪声约为 $1/\sqrt{2\times200}\approx5\%$，表内两位小数只作量级参考。

## 7. 失效方式与边界

- **小簇数**：聚类数 $G$ 小（实务经验警戒 $G<30$–$50$；Cameron 等（2008）的模拟聚焦 5–30 个簇）时渐近检验过拒，有限样本修正只能缓解；用 $t(G-1)$ 或 $t(\min(G,H)-1)$ 临界值并配合 cluster bootstrap-t。$G$ 是簇数，不是 $N\times T$ 观测数。
- **双向容斥负方差**：$\hat V_{\mathrm{firm}}+\hat V_{\mathrm{time}}-\hat V_{\mathrm{White}}$ 在有限样本可能非半正定；必须显式检查方差与最小特征值，失败时回退或做 bootstrap，不能静默开方。
- **DK 小 $T$ 与纯公司效应**：DK 的一致性依赖 $T$ 增大，$T$ 小 $N$ 大时不可靠；`both` 结构中的永久公司分量经持续回归元进入得分后形成时间不变成分，被截距正规方程去均值移除；其方差 $\propto 1/N$ 不随 $T$ 衰减，而时间成分 $\propto 1/T$。$N=100$ 固定时 $T$ 从 50 增至 200 反而让公司分量占比上升，故 DK 相对覆盖率从约 0.80 降至约 0.56（解析近似约 0.58）；且本仿真 $\lambda_t$ 为白噪声，`dk_lags=2` 在此无关，增大 $T$ 不修复永久公司效应，不能替代公司聚类或双向聚类。Hoechle（2007）也提示 DK 略偏乐观。
- **非平衡面板与实现口径**：非平衡面板需按 Hoechle（2007）的 `xtscc` 扩展处理各期截面数；有限样本修正、滞后阶与核函数在不同软件中口径不同，报告必须写明，不能把本卡脚本的 $c_{\mathrm{DK}}$ 当作通用默认。
- **固定效应与聚类层级误选**：时间固定效应只吸收加性共同冲击，残余横截面相关（如因子暴露差异）仍可能存在；公司固定效应只消除常数公司效应，临时公司效应下仍低估。仅按公司聚类在时间效应下只有 0.13，仅按时间聚类在公司效应下只有 0.18。
- **FM+NW 的局限**：Newey-West 修正的 FM 不能同时吸收横截面与时间序列依赖（Gow 等，2010）；公司效应下 FM 与 FM+NW 在本卡仿真中均仅 0.14，不能把“加了 NW”当作面板双向依赖已处理。
- **重叠与核函数**：若把 DK 或 FM 的 HAC 换成 Hansen-Hodrick 等权截断核，有限样本长期方差可能非正，必须做负方差守卫；Bartlett 核半正定但仍有有限样本向下偏差。
- **预检验与选择性报告**：预检验仅作依赖诊断标记，仍应全口径并行报告多种标准误；先检验再选标准误或只报告显著的那一种口径会引入选择偏差，报告需同时给出多口径敏感性与簇数、滞后阶。
- **证据边界**：Petersen（2009）的 42% 来自 2001–2004 年 JF/JFE/RFS 207 篇含面板回归论文的调查样本，不外推到所有领域或当前年份；本卡仿真使用特定合成 DGP 与 200 次重复（MC SD 的 $1\sigma$ 噪声约 5%，$T=10$ 存在有限样本向下偏差），只用于验证误差结构的定性排序与量级，不代表真实市场覆盖率；Hoechle（2007）的覆盖率结论只作定性引用，未复写其具体数值。

## 关联卡片

- [横截面因子检验：分层组合排序、Fama-MacBeth 两步回归与 Shanken 修正](cross-sectional-factor-testing-quantile-sort-and-fama-macbeth.md)
- [交易者的统计学](statistics.md)
- [重叠标签 IC 序列自相关、VIF 推导与 HAC 检验](overlapping-horizon-ic-hac-and-hansen-hodrick.md)
- [因子预处理、再标准化与中性化流水线：Qlib / AlphaLens 实现对照与顺序陷阱](../09-indicators-factors/factor-preprocessing-neutralization-and-composite-pipeline.md)
- [回测核心评估指标体系与解读陷阱](../03-backtesting-validation/backtest-metrics.md)
- [案例拆解：A 股异象复现——469 个异象在市值加权下 83%–87% 不显著与 CH-3 / CH-4 定价](../07-postmortems-cases/case-anomaly-replication-in-china-a-shares.md)
- [股票市场中性（EMN）：因子中性化与特质波动率定仓](../02-strategies/equities/market-neutral-factor-neutralization-and-idiosyncratic-sizing.md)
- [横截面机器学习的资产定价：零基准样本外 R²、IPCA 与无套利 SDF](../02-strategies/equities/ml-empirical-asset-pricing-and-cross-sectional-models.md)
- [6 层反过拟合与跨标的零重调审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
