---
id: bt-nav-smoothing-unsmoothing-sharpe-inflation
title: "低频估值的 NAV 平滑、去平滑与夏普虚高"
domain: 03-backtesting-validation
subdomain: metrics
kind: pitfall
markets: [multi-asset, hedge-funds, private-markets]
tags: [nav, smoothing, unsmoothing, sharpe, autocorrelation, illiquidity, hedge-funds, private-equity]
evidence: peer-reviewed
sources:
  - "Getmansky, M., Lo, A. W. & Makarov, I. (2004), An econometric model of serial correlation and illiquidity in hedge fund returns, Journal of Financial Economics 74(3), 529-610"
  - "Bollen, N. P. B. & Pool, V. K. (2008), Conditional Return Smoothing in the Hedge Fund Industry, Journal of Financial and Quantitative Analysis 43(2), 267-298, DOI 10.1017/S0022109000003525"
  - "Dimson, E. (1979), Risk measurement when shares are subject to infrequent trading, Journal of Financial Economics 7(2), 197-226"
  - "Asness, C., Krail, R. & Liew, J. (2001), Do Hedge Funds Hedge?, The Journal of Portfolio Management 28(1), 6-19, DOI 10.3905/jpm.2001.319819"
  - "Ang, A., Chen, B., Goetzmann, W. N. & Phalippou, L. (2018), Estimating Private Equity Returns from Limited Partner Cash Flows, Journal of Finance 73(4), 1751-1783, DOI 10.1111/jofi.12688"
  - "FSOC (2024), Annual Report"
  - "Couts, S. J., Gonçalves, A. S. & Rossi, A. (2024), Unsmoothing Returns of Illiquid Funds, Review of Financial Studies 37(7), 2110-2155, DOI 10.1093/rfs/hhae006"
  - "Geltner, D. (1993), Estimating market values from appraised values without assuming an efficient market, Journal of Real Estate Research 8, 325-345; Geltner, D. (1991), Smoothing in appraisal-based returns, Journal of Real Estate Finance and Economics 4, 327-345"
updated: 2026-12-20
summary: "低频或滞后估值会把真实收益做移动平均：期望不变、方差被压缩、自相关为正，夏普与 t 值被系统性放大；必须报告去平滑结果与滞后阶数、噪声放大的敏感性，不能只凭报告夏普或 t 值判断超额收益。"
---

# 低频估值的 NAV 平滑、去平滑与夏普虚高

> **核心判断**：当基金按季度、滞后或模型估值报告 NAV 时，观测收益不是当期真实收益，而是若干期真实收益的加权移动平均：期望不变、方差压缩到 $\sum_j\theta_j^2$ 倍、序列相关为正，于是**夏普比率与 t 值按 $1/\sqrt{S}$ 被系统性放大**、用 $\sqrt{12}$ 由月度数据年化的波动率被压低。Couts、Gonçalves 与 Rossi (2024) 摘要指出，投资于 illiquid assets 的基金报告的收益带有虚假的序列相关（spurious autocorrelation），投资者必须对收益去平滑；处理时必须同时报告去平滑前后的指标与对滞后阶数/噪声放大的敏感性。

> **证据边界**：本卡的书目、卷期页码与主题来自核验过的锚点；MA 平滑模型形式、自相关与方差公式是通用推导；所有带“示意/算例”字样的具体数字均为**自造演算**（已用 Python 验算），不是任何论文的实证统计。Getmansky–Lo–Makarov (2004)、Bollen–Pool (2008)、Dimson (1979)、Asness 等 (2001)、Ang 等 (2018)、Couts 等 (2024)、Geltner (1991/1993) 的具体模型形式、系数、平滑阶数与收益/alpha 数字均不引用；FSOC 2024 只核验到“讨论 private credit（具体内容/措辞未核验，本卡不引其数字与结论）”。

---

## 1. 平滑机制：从低频估值到观测收益

设真实（不可观测的）经济收益为 $R^t_t$，报告的 NAV 收益为 $R^o_t$。估值滞后、评估值平滑或按模型 mark 的共同结果是：本期冲击只有一部分进入本期 NAV，其余被延后计入。用一个一般的移动平均（MA）观测方程表示：

$$
R^o_t = \sum_{j=0}^{k}\theta_j\,R^t_{t-j} + \varepsilon_t,\qquad \sum_{j=0}^{k}\theta_j = 1,\quad \theta_j \ge 0,
$$

其中 $\theta_j$ 为平滑权重（资金/估值滞后的比例），$k$ 为滞后阶数，$\varepsilon_t$ 为观测噪声（先设 $\varepsilon_t=0$）。权重非负且和为 1：没有“凭空创造收益”，只是把同一笔真实收益在时间上挪动。

机制在不同资产上的对应：

| 资产/载体 | 低频估值来源 | 锚点内的主题表述 |
| :--- | :--- | :--- |
| 对冲基金 | 自报 NAV、非同期报价、管理人裁量 | Getmansky, Lo & Makarov (2004) 研究对冲基金收益的序列相关与 illiquidity 的计量模型；Bollen & Pool (2008) 研究对冲基金的**条件**收益平滑 |
| 不动产基金 | 评估值（appraisal）滞后于市价 | Geltner (1991) 研究 appraisal-based returns 中的平滑；Geltner (1993) 研究不假设有效市场时从评估值估计市值 |
| 私募股权 | 季度 NAV、缺乏连续交易 | Ang 等 (2018) 用有限合伙人（LP）现金流估计 PE 收益 |
| 私募信贷/私募基金 | 标记模型与低频估值 | FSOC (2024) 年报讨论 private credit（具体内容/措辞未核验，本卡不引其数字与结论） |

**同构性**：不论底层是自报收益、评估值还是模型 mark，只要“观测值不等于当期可交易的市场出清价”，就会产生同一种可检验的统计指纹——收益的滞后项、压缩的方差与偏高的夏普。Couts 等 (2024) 的摘要将其一般化：把既有去平滑技术推广到对冲基金与商业地产基金。

---

## 2. 矩与夏普膨胀：一阶公式

假设 $R^t_t$ 独立同分布，均值 $\mu$、方差 $\sigma^2$，噪声 $\varepsilon_t=0$。定义

$$
S \equiv \sum_{j=0}^{k}\theta_j^2 \le 1,\qquad
c_m \equiv \sum_{j=0}^{k-m}\theta_{j+m}\,\theta_j\quad (m\ge 1).
$$

则有（$m\ge 1$）：

$$
\mathbb{E}[R^o_t]=\mu,\qquad
\mathrm{Var}(R^o_t)=\sigma^2 S,\qquad
\mathrm{Cov}(R^o_t,R^o_{t-m})=\sigma^2 c_m,\qquad
\rho_m=\frac{c_m}{S}.
$$

1. **均值不变**：$\sum_j\theta_j=1$ 保证长期累计收益不被平滑改变。
2. **方差压缩**：因 $\theta_j\ge0$，展开 $\bigl(\sum\theta_j\bigr)^2=\sum\theta_j^2+2\sum_{i<j}\theta_i\theta_j$ 含非负交叉项，故 $S=\sum\theta_j^2\le\bigl(\sum\theta_j\bigr)^2=1$，等号仅在某个 $\theta_j=1$ 时成立。观测波动率是真实值的 $\sqrt{S}$ 倍。
3. **夏普膨胀**：

$$
\frac{\mathrm{SR}^o}{\mathrm{SR}^t}=\frac{\mu/(\sigma\sqrt S)}{\mu/\sigma}=\frac{1}{\sqrt S}\ge 1.
$$

同样的倍数也作用到 t 值（$t\approx \mathrm{SR}\cdot\sqrt{T}$）——**平滑造成的夏普与显著性膨胀是乘性的**，对杠杆缩放不变（$\mu$ 与 $\sigma$ 同比例变化时比值不变）。
4. **多期方差与年化失真**：$n$ 期累计收益的方差为

$$
\mathrm{Var}\!\left(\sum_{i=1}^{n}R^o_i\right)=\sigma^2\left[nS+2\sum_{m=1}^{k}(n-m)\,c_m\right].
$$

正的自协方差使累计方差大于 $n$ 倍的月度观测方差，因此直接用月度观测标准差乘 $\sqrt{12}$ 会系统性低估年化波动。

---

## 3. 示意算例（自造数字，Python 验算）

取两组权重：$\theta=(0.5,0.5)$（一阶平滑的临界情形）与 $\theta=(0.6,0.3,0.1)$（二阶、权重递减）。

| 指标 | 公式 | $\theta=(0.5,0.5)$ | $\theta=(0.6,0.3,0.1)$ |
| :--- | :--- | :---: | :---: |
| $S$ | $\sum_j\theta_j^2$ | 0.5000 | 0.4600 |
| 波动率比 $\sigma_o/\sigma_t$ | $\sqrt{S}$ | 0.7071 | 0.6782 |
| 夏普放大 $\mathrm{SR}^o/\mathrm{SR}^t$ | $1/\sqrt{S}$ | 1.4142 | 1.4744 |
| 一阶自相关 $\rho_1$ | $c_1/S$ | 0.5000 | 0.4565 |
| 二阶自相关 $\rho_2$ | $c_2/S$ | — | 0.1304 |
| 12 期累计方差 / $\sigma^2$ | $nS+2\sum_{m=1}^{k}(n-m)c_m$ | 11.50 | 11.34 |
| 朴素年化 $12S$ | $12S$ | 6.00 | 5.52 |
| 年化波动低估比 | $\sqrt{12S}/\sqrt{\mathrm{Var}_{12}/\sigma^2}$ | 0.722 | 0.698 |

读法（算例含义）：

- $\theta=(0.5,0.5)$ 时观测月度波动只有真实值的 70.7%，夏普被放大 1.414 倍；用月度观测标准差乘 $\sqrt{12}$ 得到的年化波动只有观测口径 12 个月累计标准差的 72.2%（相对未平滑真值 $\sigma\sqrt{12}$ 的比值为 $\sqrt{S}=0.7071$）。
- $\theta=(0.6,0.3,0.1)$ 时方差压缩到 0.46 倍，夏普放大 1.474 倍，一阶自相关 0.4565、二阶仍 0.1304。**平滑阶数或权重稍有不同，放大倍数就会变化**（1.414 vs 1.474）——所以不能拿单一固定系数去“修正”所有基金。
- 蒙特卡洛核对（自造参数：月度真实均值 1%、月度真实波动 2%，20 万期，$R^t$ 为 iid 正态）：观测/真实方差比 0.4600（理论 0.46）、观测 $\rho_1=0.4563$（理论 0.4565）、$\mathrm{SR}^o/\mathrm{SR}^t=1.4744$。

---

## 4. 去平滑：反演、稳定性条件与噪声放大

### 4.1 递归反演

若 $\theta_0>0$，由 $R^o_t=\sum_{j=0}^k\theta_j R^t_{t-j}$ 可逐期解出真实收益：

$$
R^t_t = \frac{1}{\theta_0}\left(R^o_t - \sum_{j=1}^{k}\theta_j\,R^t_{t-j}\right).
$$

把它写成以观测收益表示的无穷维逆滤波 $R^t_t=\frac{1}{\theta_0}\sum_{m\ge0}\psi_m R^o_{t-m}$，其中 $\psi_0=1$、

$$
\psi_m = -\sum_{j=1}^{\min(k,m)}\frac{\theta_j}{\theta_0}\,\psi_{m-j}.
$$

### 4.2 稳定条件：单位圆

令 $H(L)=\sum_{j=0}^{k}\theta_j L^j$ 为滞后多项式。逆滤波绝对可和的充要条件是 **$H(z)=0$ 的所有根 $z$ 都位于单位圆外（$|z|>1$）**。两个示例（Python 验算）：

| 权重 $\theta$ | $H(z)=0$ 的根 | 逆滤波表现 |
| :--- | :--- | :--- |
| $(0.5,0.5)$ | $z=-1$，$\lvert z\rvert=1$（恰在单位圆上） | 逆权重 $2,-2,2,-2,\dots$ 不衰减、正负振荡；60 阶截断的噪声方差倍数 $\sum w_m^2=240$ |
| $(0.6,0.3,0.1)$ | $\lvert z\rvert=\sqrt{6}\approx2.449>1$ | 逆权重衰减：$w_0=1.667$，$\lvert w_{10}\rvert\approx1.54\times10^{-4}$，$\lvert w_{39}\rvert\approx1.3\times10^{-15}$ |

用递归式反演 $\theta=(0.6,0.3,0.1)$ 的模拟数据（已知 $\theta$ 与前两期真实初值），可**精确**恢复真实收益序列（最大绝对误差约 $2.8\times10^{-17}$）——只要模型与权重已知，反演本身没有代数误差。

### 4.3 噪声放大：去平滑不是免费修复

若观测含噪声 $\varepsilon_t$（方差 $\sigma_\varepsilon^2$），去平滑后的噪声方差为 $\sigma_\varepsilon^2\sum_{m} w_m^2$。

- 在 $(0.5,0.5)$ 的临界情形，$\sum_{m=0}^{K-1} w_m^2 = 4K$：截断 60 阶即把噪声方差放大 240 倍；
- 在 $(0.6,0.3,0.1)$ 的良好情形，逆权重快速衰减，噪声放大有限，但仍需按实际权重计算。

另外，$\theta$ 本身必须从数据估计，估计误差会被同一个逆滤波放大——**去平滑在放大信号的同时也放大噪声与模型误差**。因此报告去平滑结果时必须给出对 $k$、$\theta$ 估计与截断长度的敏感性区间。

---

## 5. 相关文献线索：低频交易的风险测量与暴露

| 文献（已核验书目） | 主题（核验范围内） | 本卡不引用 |
| :--- | :--- | :--- |
| Dimson (1979), JFE 7(2), 197–226 | 低频交易下风险计量主题线索（本卡滞后模型为自造示意，非原文设定） | 具体公式与系数 |
| Asness, Krail & Liew (2001), JPM 28(1), 6–19 | 对冲基金是否真正对冲：beta 与滞后暴露检验 | beta、$R^2$、滞后系数等实证数字 |
| Bollen & Pool (2008), JFQA 43(2), 267–298 | 对冲基金的条件收益平滑 | 平滑比例、模型系数与样本 |
| Getmansky, Lo & Makarov (2004), JFE 74(3), 529–610 | 对冲基金收益序列相关与 illiquidity 的计量模型 | 模型具体形式、阶数与参数估计 |
| Ang 等 (2018), JF 73(4), 1751–1783 | 用 LP 现金流估计 PE 收益 | 收益率/alpha 水平与样本期 |
| Couts, Gonçalves & Rossi (2024), RFS 37(7), 2110–2155 | 将去平滑技术一般化并用于对冲基金与房地产基金 | 具体系数与百分比 |
| Geltner (1991), JREFE 4, 327–345；Geltner (1993), JRER 8, 325–345 | 评估值收益的平滑与去平滑、从评估值估计市值 | 具体公式、参数与数字 |

### 5.1 滞后暴露的示意模型（自造示意，仅借用 Dimson 主题线索）

低频估值还会隐藏对市场因子的暴露：若组合对市场收益 $r^M$ 的真实 beta 为 $\beta$，而价格/估值反应分两期进入报告收益，可写成

$$
r^o_t = \beta_0 r^M_t + \beta_1 r^M_{t-1} + u_t,\qquad \beta_0+\beta_1=\beta.
$$

**示意算例**（自造：真 $\beta=1$、两期各半 0.5/0.5、噪声标准差 1%、市场收益标准差 4%，20 万期模拟）：只用当期市场收益回归得到 $\hat\beta_0\approx0.499$，把当期与滞后项一起回归并加总得到 $\hat\beta_0+\hat\beta_1\approx1.000$。也就是说，**只看当期 beta 会把真实暴露低估约一半**；Asness 等 (2001) 的主题正是“对冲基金是否真正对冲”。

### 5.2 现金流法（PE/不动产的替代口径）

- Ang 等 (2018) 的核心方法是**用 LP 的现金流**（缴款与分配）而不是报告的 NAV 收益率序列来估计 PE 收益。示意写法：给定基金现金流 $c_t$，内部收益率 $r$ 满足

$$
\sum_{t}\frac{c_t}{(1+r)^{t-t_0}}=0,
$$

但本卡不引其估计量细节、样本或收益率水平。
- Geltner (1991/1993) 处理的是评估值滞后：先刻画评估值相对市值的平滑，再反演估计市值，不假设市场有效。

---

## 6. 诊断与修复清单

- [ ] **看自相关**：计算月度/季度收益的 $\rho_1,\rho_2,\dots$；显著为正说明存在平滑或流动性滞后，先别急着把夏普当结论。
- [ ] **报平滑前后两组数**：同一窗口报告 $\mathrm{SR}^o$、去平滑后 $\hat{\mathrm{SR}}^t$ 与其敏感性（不同 $k$、不同 $\theta$ 估计、去平滑截断长度），而不是只报一个数。
- [ ] **年化波动用自协方差校正**：用 $\mathrm{Var}\bigl(\sum_{i=1}^{n}R^o_i\bigr)$ 折算年化，而不是月度观测标准差乘 $\sqrt{12}$。
- [ ] **先定 $k$ 再谈 alpha**：滞后阶数 $k$ 与权重来自数据或事先约定；事后为抬高/压低夏普而调 $k$ 本身就是数据窥探。
- [ ] **PE/信贷用现金流法**：有 LP 现金流时以现金流估计器复核 NAV 收益；只有公开 NAV 时如实说明无法重建真实收益。
- [ ] **beta 暴露加总滞后项**：对低频资产把当期与滞后市场收益一起回归并加总，避免低估 beta 与高估 alpha。
- [ ] **指标缩放不变性检查**：Sharpe 对杠杆缩放不变（分子分母同乘），因此“更高夏普”无法用“更低波动”辩解，必须解释收益来源。

---

## 7. 常见误区与失效边界

1. **只凭夏普判超额**：$\mathrm{SR}^o=\mathrm{SR}^t/\sqrt S$；$\theta=(0.5,0.5)$ 时把 0.7 提高到约 1.0，$\theta=(0.6,0.3,0.1)$ 时放大 1.47 倍（示意）。t 值与夏普同倍放大，所以“t 值很高”同样可能只是平滑的产物。
2. **把朴素 $\sqrt{12}$ 年化当真实年化波动**：正的自协方差使月内观测方差低估累计方差；示例中低估比为 0.72 与 0.70（示意）。
3. **去平滑噪声与模型误差放大**：逆滤波在 $\theta=(0.5,0.5)$ 处恰在单位圆边界，权重不衰减、振荡；观测噪声的方差按 $\sum w_m^2$ 流入，“去平滑后的夏普”同样可以有巨大的误差棒。
4. **$\theta$ 与 $k$ 的模型风险**：平滑权重必须估计，估计误差被逆滤波放大；Bollen & Pool (2008) 的条件平滑主题提示平滑可能是状态依赖的，单一常数 $\theta$ 会设定错（模型误设）。
5. **“去平滑后”也不是真值**：去平滑结果是带噪声的估计量，只能作为与报告值并列的一个视角，不是可交易的真实收益。
6. **数据缺乏时不能硬做**：现金流法（Ang 等 2018 的主题）需要 LP 现金流；仅有公开 NAV 序列时无法重建真实收益，这时应降低结论强度而不是补一个未核验的修正系数。
7. **相似机制不等于同数据问题**：对冲基金自报收益、PE/不动产/私募信贷的 NAV 平滑机制相似，但数据频率、可得性与披露激励不同；FSOC (2024) 年报只核验到讨论 private credit，本卡不引其数字、结论或措辞。
8. **文献外推红线**：上述论文的模型具体形式、平滑阶数、系数、夏普/alpha 倍数、betas 与滞后系数均未核验——不得把任何“某倍数”“某百分比”写成事实，只能用公式与自造算例说明数量级。

---

## 关联卡片

- [超越夏普：Sortino、Calmar、Omega、Ulcer Index 与盈亏期望拆解](risk-adjusted-metrics-deep-dive.md)
- [现金流口径下的净值会计：TWR、MWR 与份额化 NAV](../05-risk-portfolio/cash-flow-and-nav-accounting-twr-mwr.md)
- [交易者的统计学](../01-foundations/statistics.md)
