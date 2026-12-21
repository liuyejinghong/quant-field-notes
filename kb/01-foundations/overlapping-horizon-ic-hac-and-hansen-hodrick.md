---
id: found-overlapping-horizon-ic-hac-and-hansen-hodrick
title: "重叠标签 IC 序列自相关、VIF 推导与 HAC 检验"
domain: 01-foundations
subdomain: statistics
kind: concept
markets: [crypto-perp, multi-asset]
tags: [foundations, math, statistics, hypothesis-testing, overlapping-labels, hac, newey-west, hansen-hodrick]
evidence: peer-reviewed
sources:
  - "Hansen, L. P., & Hodrick, R. J. (1980). Forward Exchange Rates as Optimal Predictors of Future Spot Rates: An Econometric Analysis. Journal of Political Economy 88(5), 829-853. DOI: 10.1086/260910."
  - "Newey, W. K., & West, K. D. (1987). A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix. Econometrica 55(3), 703-708. DOI: 10.2307/1913610."
  - "Newey, W. K., & West, K. D. (1994). Automatic Lag Selection in Covariance Matrix Estimation. Review of Economic Studies 61(4), 631-653. DOI: 10.2307/2297912."
  - "Hodrick, R. J. (1992). Dividend Yields and Expected Stock Returns: Alternative Procedures for Inference and Measurement. Review of Financial Studies 5(3), 357-386. DOI: 10.1093/rfs/5.3.351."
  - "Richardson, M., & Stock, J. H. (1989). Drawing Inferences from Statistics Based on Multiyear Asset Returns. Journal of Financial Economics 25(2), 323-348. DOI: 10.1016/0304-405X(89)90086-X."
  - "Boudoukh, J., Richardson, M., & Whitelaw, R. F. (2008). The Myth of Long-Horizon Predictability. Review of Financial Studies 21(4), 1577-1605. DOI: 10.1093/rfs/hhl042."
  - "Boudoukh, J., Israel, R., & Richardson, M. (2022). Biases in Long-Horizon Predictive Regressions. Journal of Financial Economics 145(3), 937-969. DOI: 10.1016/j.jfineco.2021.09.013."
  - "StepOneAi (2026-12-20). Public X/Twitter Note Tweet, https://x.com/StepOneAi/status/2134726056053764559 (practitioner simulation: 50 assets, 8760 hours, i.i.d. normal returns, 10,000 two-sided 5% tests)."
  - "Britten-Jones, M., Neuberger, A., & Nolte, I. (2011). Improved Inference in Regression with Overlapping Observations. Journal of Business Finance & Accounting 38(5-6), 657-683. DOI: 10.1111/j.1468-5957.2011.02244.x."
  - "Stambaugh, R. F. (1999). Predictive Regressions. Journal of Financial Economics 54(3), 375-421. DOI: 10.1016/S0304-405X(99)00041-0."
  - "statsmodels source audit (main branch fetched 2026-12-21): statsmodels/stats/sandwich_covariance.py, statsmodels/base/covtype.py, statsmodels/regression/linear_model.py."
updated: 2026-12-21
summary: "重叠 h 期标签使慢因子 IC 序列呈 MA(h-1) 自相关，VIF 闭式放大朴素 t 方差，误报率可超 60%；应改用 Bartlett HAC 或带负方差守卫的 Hansen-Hodrick。"
---

# 重叠标签 IC 序列自相关、VIF 推导与 HAC 检验

> **核心判断**：用未来 $h$ 期收益计算逐期 IC 时，相邻 $IC_t$ 的收益窗口重叠 $h-1$ 期；只要因子有持续性 $\rho$，IC 序列就呈 MA($h-1$) 正自相关，朴素 $t$ 检验与滞后阶过小的 Newey-West 会系统性低估方差，把误报率抬高到 56%–69%（慢因子可超 60%）。应先按 $\gamma_k^{\mathrm{IC}}=\rho^k(1-k/h)$ 推导 VIF，再选择 Bartlett HAC 或带负方差守卫的 Hansen-Hodrick 检验，并权衡非重叠抽样 $IC[::h]$ 的样本损失。

## 1. 设定：重叠标签下的 IC 序列

设因子在 $t$ 时刻的横截面取值为 $f_t$，未来 $h$ 期重叠收益为 $R_{t,h}=\sum_{j=1}^{h}r_{t+j}$，逐期 Pearson 信息系数为

$$
IC_t = \operatorname{Corr}\left(f_t, R_{t,h}\right)
$$

本卡基准设定：因子为平稳高斯 AR(1)，截面独立且小时自相关为 $\rho\in[0,1)$，并与零均值 i.i.d. 正态收益独立（真实 $IC=0$）；半衰期 $H$（小时）与 $\rho$ 的映射为 $\rho=2^{-1/H}$。在这一设定下，$IC_t$ 的方差约为 $\sigma_{\mathrm{IC}}^2\approx 1/(N-1)$（$N$ 为截面资产数），而相邻 $IC_t$ 的协方差来自两处：因子跨期持续性 $\rho^k$，以及两个 $h$ 期收益窗口共享 $h-k$ 期收益。

需要区分两种直觉：

- **只有标签重叠、因子无持续性**（$\rho=0$）：相邻 $IC_t$ 使用独立重抽的因子，收益窗口虽重叠，但两个 IC 的乘积协方差为零；重叠本身不放大 IC 序列的长期方差。StepOneAi（2026-12-20）的 practitioner 模拟中，i.i.d. 因子下朴素双边 5% 检验误报率为 4.7%，接近名义水平。
- **慢因子 × 重叠标签**（$\rho>0$）：同一个慢因子的高值与相邻重叠收益窗口同时出现，正自相关才被放大；这是 ICIR 与 $t$ 统计量虚高的主因。

## 2. 闭式自协方差与方差膨胀因子

对 $1\le k<h$，因子跨 $k$ 小时的相关系数为 $\rho^k$，两个 $h$ 期收益窗口重叠比例为 $(h-k)/h$，线性化后的 IC 协方差为

$$
\gamma_k^{\mathrm{IC}} = \operatorname{Cov}\left(IC_t, IC_{t+k}\right) = \sigma_{\mathrm{IC}}^2\,\rho^k\left(1-\frac{k}{h}\right), \qquad 1\le k<h
$$

当 $k\ge h$ 时收益窗口不再共享任何小时，在 i.i.d. 收益下 $\gamma_k^{\mathrm{IC}}=0$。因此 $IC_t$ 在二阶/渐近意义上呈 MA($h-1$) 协方差结构：自相关在 $h-1$ 阶截断，但截断内的持续性可以非常高。

在大样本 $T\gg h$ 渐近近似下（省略有限样本 $(1-k/T)$ 与 $O(1/T)$ 抽样偏差项），由 $\mathrm{Var}(\bar{IC})=\frac{\sigma_{\mathrm{IC}}^2}{T}\left[1+2\sum_{k=1}^{h-1}\frac{\gamma_k^{\mathrm{IC}}}{\sigma_{\mathrm{IC}}^2}\right]$，定义方差膨胀因子

$$
\mathrm{VIF}(h,\rho) = 1 + 2\sum_{k=1}^{h-1}\rho^k\left(1-\frac{k}{h}\right)
$$

两个极限可直接核对：$\rho\to0$ 时 $\mathrm{VIF}\to1$；$\rho\to1$ 时 $\sum_{k=1}^{h-1}(1-k/h)=(h-1)/2$，故 $\mathrm{VIF}\to h$。也就是说，最强持续性下有效样本量从 $T$ 坍缩到约 $T/h$，与非重叠抽样 $IC[::h]$ 的样本数同阶。

忽略自相关、直接用 $\sqrt{T}\bar{IC}/s_{\mathrm{IC}}$ 做双边检验时，真实 $t$ 统计量的方差约为 $\mathrm{VIF}$，朴素误报率为

$$
\mathrm{FPR}_{\mathrm{naive}} = 2\left[1-\Phi\left(\frac{z_{0.975}}{\sqrt{\mathrm{VIF}}}\right)\right]
$$

其中 $z_{0.975}\approx1.96$。取 $h=24$、$N=50$，四个半衰期的闭式结果如下（闭式 VIF 与误报率由上述公式计算，模拟列为 StepOneAi（2026-12-20）的 10,000 次 practitioner 模拟对照）：

| 半衰期 $H$ | $\rho=2^{-1/H}$ | 闭式 VIF | 闭式朴素误报率 | 模拟对照 |
|---:|---:|---:|---:|---:|
| 6h | 0.8909 | 11.48 | 56.3% | 56% |
| 24h | 0.9715 | 19.30 | 65.5% | 65%（模拟 VIF 19.5） |
| 168h（7d） | 0.9959 | 23.23 | 68.4% | 69%（模拟 VIF 23.9） |
| 720h（30d） | 0.9990 | 23.82 | 68.8% | 69% |

模拟 VIF 略高于闭式（19.5 对 19.30、23.9 对 23.23），来自闭式 $1/N$ 首阶线性化与有限样本抽样误差。

该公式的边界：依赖 i.i.d. 正态收益、大截面与高斯近似、Pearson IC；Rank IC、共同因子、波动聚集、肥尾与非平稳体制都会改变协方差结构，不能把表中的 VIF 当成普适常数。

## 3. Bartlett / Newey-West 的有限滞后向下偏差

Newey-West（1987）的 Bartlett 核 HAC 估计为

$$
\hat S_L = \hat\gamma_0 + 2\sum_{k=1}^{L}w_k\hat\gamma_k, \qquad w_k = 1 - \frac{k}{L+1}
$$

常见实现（包括 statsmodels 的 `weights_bartlett(L)`）在 $k=0,\dots,L$ 上取 $w_k=1-k/(L+1)$，因此最后一阶权重为 $1/(L+1)$ 而非 0；另一种教材约定用 $1-k/L$ 使末阶权重归零，二者在有限 $L$ 下有差异，写代码时必须固定口径。Bartlett 核按构造保证协方差矩阵半正定（Newey & West, 1987），但半正定不等于有限样本无偏：所有权重 $w_k<1$，且 $L<h-1$ 时截断漏掉的正自协方差，都会压低估计的长期方差。

在基准设定下，以 $\gamma_0$ 归一化的 Bartlett 期望方差比为

$$
\mathbb{E}\left[V_B(L)\right] = 1 + 2\sum_{k=1}^{L}\left(1-\frac{k}{L+1}\right)\rho^k\left(1-\frac{k}{h}\right)_+
$$

其中 $(x)_+=\max(x,0)$；该式同样是大样本 $T\gg h$ 渐近近似，省略有限样本 $(1-k/T)$ 与 $O(1/T)$ 抽样偏差项。只要 $L$ 有限且 $\rho>0$，该比值严格小于 $\mathrm{VIF}$；只有 $L\to\infty$ 且 $L/T\to0$ 时才一致。真实 IC 均值方差按 $\mathrm{VIF}$ 缩放，Bartlett 估计方差按 $\mathbb{E}[V_B]$ 缩放，因此闭式渐近误报率为

$$
\mathrm{FPR}_{B} = 2\left[1-\Phi\left(z_{0.975}\sqrt{\frac{\mathbb{E}[V_B]}{\mathrm{VIF}}}\right)\right]
$$

不能把 $\mathbb{E}[V_B]$ 直接代入朴素误报率公式。表中两列区间方向相反：半衰期越长，$\mathbb{E}[V_B]/\mathrm{VIF}$ 越低、误报率越高。

取 $h=24$，在 $H=6/24/168/720$h 上计算：

| 滞后阶 $L$ | 期望方差比 $\mathbb{E}[V_B]/\mathrm{VIF}$ | 闭式渐近误报率 | practitioner 模拟误报率 |
|---|---:|---:|---:|
| 10（自动规则默认） | 0.391–0.577 | 13.7%–22.1% | 13.7%–23.0% |
| 24（$=h$） | 0.682–0.799 | 8.0%–10.6% | 8.0%–11.2% |
| 48（$=2h$） | 0.838–0.897 | 6.3%–7.3% | 6.5%–7.9% |

- **自动滞后规则的错配**：$L=\lfloor4(T/100)^{2/9}\rfloor$ 是 Newey & West（1994）自动选择思路下常见实现的默认值；对 $T=8760$ 它给出 $L=10$，不是为重叠 $h$ 期标签设计的专用最优规则。在 $h=24$ 的慢因子下，$L=10$ 只保留了约四到六成的长期方差，闭式误报率 14%–22%（模拟可至 23.0%）。
- **加大 $L$ 不是免费午餐**：$L=24$ 与 $L=48$ 虽降低偏差，但估计量方差随 $L$ 增大而上升，且 $L=48$ 的期望方差比仍只有 0.84–0.90，并非无偏；在 $T=8760$ 的样本长度下也无法靠把 $L$ 无限加大来逼近一致估计。
- **statsmodels 实现细节**（基于 2026-12-21 拉取的 main 分支源码 `statsmodels/stats/sandwich_covariance.py`、`statsmodels/base/covtype.py`、`statsmodels/regression/linear_model.py`）：`cov_hac`/`cov_hac_simple` 在 `nlags=None` 时默认 $\lfloor4(T/100)^{2/9}\rfloor$；`weights_bartlett(L)` 为 $1-k/(L+1)$（$k=0,\dots,L$，末阶非零）；`weights_uniform(L)=1`；直接调用 `cov_hac` 默认 `use_correction=True`（按 `nobs / (nobs - k_params)` 缩放，满秩 OLS 下才等于 `nobs/df_resid`），而 `OLS.fit(cov_type='HAC')` 默认 `use_correction=False`；`kernel='uniform'` 经 `cov_kwds` 映射到 `weights_uniform`，直接调用 `cov_hac` 的对应参数名是 `weights_func`。上述行为只代表该核验日期的 main 分支，不保证适用于所有历史版本。

## 4. Hansen-Hodrick、Hodrick 替代与变换回归

Hansen & Hodrick（1980）针对重叠远期汇率回归误差的 MA($h-1$) 结构，提出在 $h-1$ 阶以内使用等权截断自协方差：

$$
\hat S_{\mathrm{HH}} = \hat\gamma_0 + 2\sum_{k=1}^{h-1}\hat\gamma_k
$$

在精确的 MA($h-1$) 基准下，HH 对渐近长期方差是**渐近无偏**的：截断内的真实自协方差全部以权重 1 进入，没有被 Bartlett 核压低，截断外自协方差为零；这一无偏性依赖精确的 MA($h-1$) 结构，不能外推到任意持续性因子或误设的自相关结构。因此不能把 HH 描述成“保守”：它的有限样本问题反而是可能轻微过拒，StepOneAi（2026-12-20）的 practitioner 模拟在 $h=24$ 下给出 5.1%–5.6% 的双边 5% 误报率；同时，uniform 核不是半正定核，有限样本下 $\hat S_{\mathrm{HH}}$ 可能为负（该 practitioner 模拟中未出现负值），直接取平方根会得到无效标准误。工程实现必须显式守卫：一旦长期方差估计 $\le0$，应返回无效标记或抛出错误，回退到 Bartlett HAC、块自助抽样或非重叠变换回归，严禁静默截断为 0 或强行开方。

Hodrick（1992）提出避免直接依赖重叠因变量的替代推断与度量程序，用于长周期预测回归。Britten-Jones、Neuberger & Nolte（2011）的非重叠等价变换保留原 OLS 系数，变换后 OLS/White 推断渐近有效，Monte Carlo 有限样本表现优于在原回归上直接使用 HH/NW。关于该变换在面板/Fama-MacBeth 等场景的扩展及其局限，文献亦有讨论（未逐式核读原文页码），不宜据此作通用外推。

其他相关结论需要分清适用对象：

- Richardson & Stock（1989）系统讨论了多年期重叠资产收益统计量的推断问题；其结论不能未经检验直接外推到横截面 IC 设定。
- Boudoukh、Richardson & Whitelaw（2008）指出，在持续性回归元与“无预测性”原假设下，各期限估计量高度相关，OLS 系数与 $R^2$ 大致随期限成比例，共同抽样误差会夸大长周期显著性；文中的具体相关系数与实证结果不是 IC 序列的普适数值。
- Boudoukh、Israel & Richardson（2022）类比 Stambaugh（1999）推导 $J$ 期预测回归的小样本偏差闭式解：偏差对大 $J$ 随 $J/T$ 线性增长，斜率依赖预测变量持续性；文中专门考察 HH 与 NW 重叠标准误的小样本偏差并给出偏差调整。回归斜率偏差不能直接等同于 IC 均值偏差，二者需要分别论证。
- Stambaugh（1999）的偏差来自持续性预测变量与其新息相关的设定；不要把长周期回归的小样本问题都归咎于标签重叠。

## 5. 检验功效与非重叠抽样的代价

非重叠抽样 $IC[::h]$ 直接跳过相邻窗口，使用于检验的子序列不再共享收益区间。在零均值 i.i.d. 收益基准下，间隔 $h$ 的两个 IC 的收益窗口互不重叠（$k \ge h \Rightarrow \gamma_k = 0$），故子序列无一阶及以上自相关，双边 5% 检验误报率回到名义水平：StepOneAi（2026-12-20）模拟为 5.0%–5.5%，与 $h=24$ 时 HH 的 5.1%–5.6% 接近。代价是只保留约 $T/h$ 个观测，丢弃 $(h-1)/h$ 的样本；HH 使用全部 $T$ 期，在同样名义水平下功效更高。

在 i.i.d. 正态收益与截面 Pearson IC 假设下，$\mathrm{Var}(IC_t)\approx\sigma_{\mathrm{IC}}^2\approx1/(N-1)$。对真实均值 $\mu$ 与双边 $\alpha=0.05$（$z_{0.975}\approx1.96$），HH 的渐近功效为

$$
\text{Power}_{\text{HH}} \approx \Phi\!\left(\frac{\mu\sqrt{T}}{\sigma_{\text{IC}}\sqrt{\mathrm{VIF}}} - z_{0.975}\right) + \Phi\!\left(-z_{0.975} - \frac{\mu\sqrt{T}}{\sigma_{\text{IC}}\sqrt{\mathrm{VIF}}}\right)
$$

非重叠 $IC[::h]$ 的功效为

$$
\text{Power}_{\text{non}} \approx \Phi\!\left(\frac{\mu\sqrt{T/h}}{\sigma_{\text{IC}}} - z_{0.975}\right) + \Phi\!\left(-z_{0.975} - \frac{\mu\sqrt{T/h}}{\sigma_{\text{IC}}}\right)
$$

注意两个公式都含截面方差项 $\sigma_{\text{IC}}$（或 $1/\sqrt{N-1}$）；漏掉它会系统性高估检验功效。两式均采用原假设下的 $\mathrm{VIF}$ 与 $\sigma_{\text{IC}}$；在 $\mu=0.015$ 弱信号下，该近似与 StepOneAi（2026-12-20）模拟吻合。以 $N=50$、$T=8760$、$h=24$、$H=24$h（VIF $=19.30$）、$\mu=0.015$ 为例，$\sigma_{\text{IC}}=1/\sqrt{49}\approx0.1429$：

- HH：$\delta=\mu\sqrt{T}/(\sigma_{\text{IC}}\sqrt{\mathrm{VIF}})\approx2.237$，渐近功效约 60.90%；
- 非重叠：$\delta_{\text{non}}=\mu\sqrt{T/h}/\sigma_{\text{IC}}\approx2.006$，渐近功效约 51.84%。

StepOneAi（2026-12-20）的 practitioner 模拟给出 HH 检出率 60.8%、非重叠 51.5%，与闭式结果一致。这里的功效优势成立的前提是 HH 方差估计有效且检验规模受控；如果用滞后阶过小的 Bartlett 检验，虽然 $t$ 值更“显著”、表面功效更高，但那是误报率膨胀换来的，不能当作真实功效。

## 6. 可复现 Python 实现

下面的纯 numpy/stdlib 函数覆盖本卡的四种口径：naive $t$、Bartlett HAC（任意 $L$ 与默认 $\lfloor4(T/100)^{2/9}\rfloor$）、Hansen-Hodrick uniform 核 $L=h-1$（负方差显式守卫）以及非重叠 $IC[::h]$。以下实现仅依赖 numpy/stdlib，无需 statsmodels。

```python
import math
import numpy as np

def ic_tstat(ic, kernel="bartlett", lags=None):
    """IC 均值 t 统计量：naive / bartlett (Newey-West) / uniform (Hansen-Hodrick)。
    uniform 核非半正定，lrv <= 0 时返回 se=None, t=None（调用方不得静默开方）。
    """
    x = np.asarray(ic, dtype=float)
    T = x.size
    xc = x - x.mean()
    g0 = float(xc @ xc / T)
    if kernel == "naive":
        lrv = g0
    elif kernel in ("bartlett", "uniform"):
        if lags is None:
            if kernel == "uniform":
                raise ValueError("uniform 核须显式传 lags=h-1")
            lags = int(math.floor(4.0 * (T / 100.0) ** (2.0 / 9.0)))
        L = min(int(lags), T - 1)
        lrv = g0
        for k in range(1, L + 1):
            w = 1.0 - k / (L + 1.0) if kernel == "bartlett" else 1.0
            lrv += 2.0 * w * float(xc[:T - k] @ xc[k:] / T)
    else:
        raise ValueError(f"unknown kernel: {kernel}")
    if lrv <= 0.0:
        return {"mean": float(x.mean()), "lrv": float(lrv), "se": None, "t": None}
    se = math.sqrt(lrv / T)
    return {"mean": float(x.mean()), "lrv": float(lrv), "se": se, "t": float(x.mean() / se)}

def hh_tstat(ic, h):
    if h < 1:
        raise ValueError("h must be >= 1")
    res = ic_tstat(ic, kernel="uniform", lags=h - 1)
    if res["lrv"] <= 0.0:
        raise ValueError(f"Hansen-Hodrick 方差非正: lrv={res['lrv']:.4g}")
    return res

def nonoverlap_tstat(ic, h):
    if h < 1:
        raise ValueError("h must be >= 1")
    return ic_tstat(np.asarray(ic, dtype=float)[::h], kernel="naive")

# 用法：ic_tstat(ic)["t"]；ic_tstat(ic, lags=24)["t"]；hh_tstat(ic, 24)["t"]；nonoverlap_tstat(ic, 24)["t"]
```

实现中方差按 $\hat\gamma_k=\frac{1}{T}\sum_{t=1}^{T-k}(x_t-\bar x)(x_{t+k}-\bar x)$ 计算，$t$ 统计量使用 $\sqrt{\hat S/T}$；若改用无偏分母 $T-k$，需与所对照实现的约定保持一致。

## 7. 失效方式与适用边界

- **共同因子与截面相关**：多资产共享市场、行业或风格因子时，IC 序列的相关结构不再只是 MA($h-1$)，单变量 HAC 无法吸收横截面共同冲击；需要时间聚类、面板 HAC 或块自助抽样。
- **波动聚集与厚尾**：i.i.d. 正态假设不成立时，Pearson IC 对极端值敏感，HAC 标准误在有限样本下偏差更大；应先检查异常值处理与稳健 IC，但 Rank IC 的自相关结构不同，不能直接套用本卡的 $\rho^k(1-k/h)$ 公式。
- **非平稳体制**：$\rho$、因子方差与收益波动随时间漂移时，全样本 MA($h-1$) 近似和固定 $L$ 的 HAC 都会失真；滚动窗口或分段检验更合适，且每次切分都要计入多重检验。
- **多重检验**：修正 IC 自相关只解决单个因子 $t$ 统计量的规模问题；在因子池中搜索候选时仍需 $t>3$ 与 DSR/PBO 门槛，重叠标签导致的方差低估与选择偏差是两类独立问题。
- **长周期预测回归的额外偏差**：Stambaugh（1999）与 Boudoukh 等（2022）讨论的是持续性预测变量下回归斜率的小样本偏差，与 IC 均值偏差不是同一对象；HH/NW 重叠标准误本身也有小样本偏差与负方差风险。
- **实现与对齐陷阱**：核对滞后约定（$1-k/(L+1)$ 末阶非零，还是 $1-k/L$ 末阶为零）、`use_correction` 默认值、标签对齐是否使用未来 $h$ 期收益、样本末端是否丢掉最后 $h-1$ 个标签；用 `uniform` 核时必须处理负方差，不得静默开方。
- **证据边界**：StepOneAi（2026-12-20）的结果仅限 practitioner 模拟对照：50 个资产、8760 小时、i.i.d. 正态收益、真实 IC 为 0 或 0.015、Pearson IC；未模拟共同因子、波动聚集、肥尾、Rank IC 与非平稳体制，也不是实盘或全市场实证结论。

## 关联卡片

- [交易者的统计学](statistics.md)
- [重叠标签并发度、样本唯一性与序列自助抽样](sample-weights-and-uniqueness.md)
- [回测核心评估指标体系与解读陷阱](../03-backtesting-validation/backtest-metrics.md)
- [因子预处理、再标准化与中性化流水线：Qlib / AlphaLens 实现对照与顺序陷阱](../09-indicators-factors/factor-preprocessing-neutralization-and-composite-pipeline.md)
- [公式化因子自动挖掘（GP / RL / LLM）：搜索空间、奖励设计与多重检验陷阱](../09-indicators-factors/formulaic-alpha-mining-gp-rl-pitfalls.md)
- [横截面因子检验：分层组合排序、Fama-MacBeth 两步回归与 Shanken 修正](cross-sectional-factor-testing-quantile-sort-and-fama-macbeth.md)
- [面板标准误：Petersen 误差结构、双向聚类与 Driscoll-Kraay 时空 HAC](panel-standard-errors-clustering-and-driscoll-kraay.md)
