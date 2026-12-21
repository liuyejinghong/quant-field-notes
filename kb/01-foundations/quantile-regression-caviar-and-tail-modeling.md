---
id: found-quantile-regression-caviar-and-tail-modeling
title: "分位数回归与 CAViaR：Pinball 损失、动态 VaR、分位交叉修正与 (VaR, ES) 联合评分"
domain: 01-foundations
subdomain: tail-risk
kind: concept
markets: [multi-asset, equities, futures, crypto-perp]
tags: [quantile-regression, caviar, pinball-loss, var, expected-shortfall, conformal, elicitability, tail-risk]
evidence: peer-reviewed
sources:
  - "Koenker, R. & Bassett, G. (1978). Regression Quantiles. Econometrica 46(1), 33-50."
  - "Engle, R. F. & Manganelli, S. (2004). CAViaR: Conditional Autoregressive Value at Risk by Regression Quantiles. JBES 22(4), 367-381."
  - "Adrian, T., Boyarchenko, N. & Giannone, D. (2019). Vulnerable Growth. American Economic Review 109(4), 1263-1289."
  - "Chen, L., Dolado, J. J. & Gonzalo, J. (2021). Quantile Factor Models. Econometrica 89(2), 875-910."
  - "Chernozhukov, V., Fernández-Val, I. & Galichon, A. (2010). Quantile and Probability Curves Without Crossing. Econometrica 78(3), 1093-1125."
  - "Romano, Y., Patterson, E. & Candès, E. J. (2019). Conformalized Quantile Regression. NeurIPS 32."
  - "Fissler, T. & Ziegel, J. F. (2016). Higher Order Elicitability and Osband's Principle. Annals of Statistics 44(4), 1680-1707."
  - "Gneiting (2011)（ES 单独不可引出的前人结果，转述见 §4.4）"
  - "Patton, A. J., Ziegel, J. F. & Chen, R. (2019). Dynamic Semiparametric Models for Expected Shortfall (and Value-at-Risk). Journal of Econometrics 211(2), 388-413."
updated: 2026-12-11
summary: "OLS 只看条件均值且对单调变换不等变；分位数回归用 Pinball 损失直接估计任意条件分位（含尾部），对数收益分位可无损映射回价格，但极端分位样本稀疏，须交给 EVT 或共形校正。"
---

# 分位数回归与 CAViaR：Pinball 损失、动态 VaR、分位交叉修正与 (VaR, ES) 联合评分

> **核心判断**：均值回归回答“平均会怎样”，分位数回归回答“最坏的 1%、5% 会怎样”。它用线性的 Pinball 损失把任意条件分位变成线性规划问题，天然适合对数收益到价格的映射、对响应端离群值稳健；但极端分位的数据稀疏性决定了它只负责 0.01–0.2 的“可控尾部”，再往外必须交给 EVT；而尾部预测的评分必须用 (VaR, ES) 联合损失，单看一个 ES 数字在统计上没有唯一正确解。

---

## 1. Pinball 损失：把“求一个条件分位”变成线性规划

Koenker & Bassett (1978) 的核心一步，是把第 $\tau$ 个条件分位定义为 Check（Pinball）损失的最小化子。记残差 $u = y - \mathbf{x}^\top\boldsymbol\beta$：

$$
\rho_\tau(u) = u\,\bigl(\tau - \mathbf{1}\{u < 0\}\bigr) = \begin{cases}\tau\,\lvert u\rvert, & u \ge 0,\\ (1-\tau)\,\lvert u\rvert, & u < 0,\end{cases}
$$

$$
\hat{\boldsymbol\beta}(\tau) = \arg\min_{\boldsymbol\beta}\ \sum_{i=1}^{n}\rho_\tau\bigl(y_i - \mathbf{x}_i^\top\boldsymbol\beta\bigr)
$$

- **不对称惩罚**：残差为正（预测偏低）每单位罚 $\tau$，残差为负（预测偏高）每单位罚 $1-\tau$。$\tau = 0.95$ 时每单位代价之比是 19:1，最优解自然被“顶”到条件分布的 95% 位置；$\tau = 0.5$ 退化为最小绝对偏差（LAD，即条件中位数回归）。
- **线性规划等价形式**：令 $y_i - \mathbf{x}_i^\top\boldsymbol\beta = u_i - v_i$，$u_i, v_i \ge 0$，问题变为带 $2n + p$ 个决策变量的标准 LP，Interior Point / Simplex 均可解：

$$
\min_{\boldsymbol\beta,\,\mathbf{u},\,\mathbf{v}}\ \ \tau\,\mathbf{1}^\top\mathbf{u} + (1-\tau)\,\mathbf{1}^\top\mathbf{v}
\qquad\text{s.t.}\qquad \mathbf{y} = \mathbf{X}\boldsymbol\beta + \mathbf{u} - \mathbf{v},\quad \mathbf{u},\,\mathbf{v} \ge \mathbf{0}
$$

- **一阶条件与样本分位的回归版**：

$$
\sum_{i=1}^{n}\mathbf{x}_i\Bigl(\tau - \mathbf{1}\bigl\{y_i < \mathbf{x}_i^\top\hat{\boldsymbol\beta}(\tau)\bigr\}\Bigr) = \mathbf{0}
$$

  含截距时恰有约 $\lfloor n\tau\rfloor$ 个观测落在拟合面之下；解是 $L_1$ 型的，至多 $p$ 个观测恰好压在拟合面上，目标函数不可微但凸，对响应方向的离群值具有有界影响。梯度提升框架（LightGBM / XGBoost）的 `objective="quantile"` 正是把同一损失塞进树模型：次梯度恒为 $\tau - \mathbf{1}\{u<0\}$，只在符号上变化。

**等变性（Equivariance）** 是分位回归相对 OLS 最大的结构性优势。对单调递增函数 $h$ 有 $Q_\tau(h(Y)\mid X) = h\bigl(Q_\tau(Y\mid X)\bigr)$；对递减函数则翻到 $1-\tau$ 分位；另有尺度与平移等变 $Q_\tau(aY + \mathbf{x}^\top\boldsymbol\gamma\mid X) = a\,Q_\tau(Y\mid X) + \mathbf{x}^\top\boldsymbol\gamma$（$a > 0$）。直接后果：对数收益的 $\tau$ 分位 $q_\tau$ 可以**精确**映射为价格分位 $P_{t+h}^{(\tau)} = P_t\,e^{q_\tau}$，而 OLS 均值不满足 $\mathbb{E}[e^{r}] = e^{\mathbb{E}[r]}$（Jensen 偏差约 $\tfrac{1}{2}\sigma^2$ 量级，高波动标的上不可忽略）。

**渐近分布与尾部稀疏**：

$$
\sqrt{n}\,\bigl(\hat{\boldsymbol\beta}(\tau) - \boldsymbol\beta(\tau)\bigr)\ \xrightarrow{\ d\ }\ \mathcal{N}\!\left(\mathbf{0},\ \tau(1-\tau)\,\mathbf{H}(\tau)^{-1}\mathbf{D}_0\mathbf{H}(\tau)^{-1}\right)
$$

其中 $\mathbf{D}_0 = \lim_{n\to\infty}\frac{1}{n}\sum_{i=1}^{n}\mathbf{x}_i\mathbf{x}_i^\top$，$\mathbf{H}(\tau) = \lim_{n\to\infty}\frac{1}{n}\sum_{i=1}^{n} f_{Y_i\mid \mathbf{x}_i}\bigl(\mathbf{x}_i^\top\boldsymbol\beta(\tau)\bigr)\,\mathbf{x}_i\mathbf{x}_i^\top$；在同方差 IID 误差（$f_{Y_i\mid \mathbf{x}_i} \equiv f$）特例下化简为 $\frac{\tau(1-\tau)}{f^2}\,\mathbf{D}_0^{-1}$。方差 $\propto \tau(1-\tau)/f^2$：越靠尾部，$\tau(1-\tau)$ 变小，但条件密度 $f$ 在尾部更小，净效果通常是方差急剧放大；若 $f$ 在分位处为 0（离散、截断、平台型数据），根号 $n$ 渐近失效。$f$ 需用 Powell 型高斯核估计，带宽选择直接影响标准误与 Wald 检验。

| 维度 | OLS（条件均值） | 分位数回归（条件分位） | EVT / POT-GPD |
|---|---|---|---|
| 目标统计量 | $\mathbb{E}[Y\mid X]$ | $Q_\tau(Y\mid X)$ | 超阈值条件分布 $P(Y - u > y\mid Y > u)$ |
| 损失 / 估计准则 | 平方损失 $L_2$ | Pinball 损失（$L_1$ 型） | GPD 极大似然 |
| 单调变换等变性 | 否（Jensen 偏差） | 是 | 仅线性变换等变，非线性需重估形状参数 |
| 响应端离群值 | 无稳健性 | 有界影响（设计端杠杆点除外） | 以极值为样本，天然面向离群值 |
| 能否外推到样本极值之外 | 能，但靠函数形式假设 | 否，无外推机制（位置模型下夹在样本次序统计量之间） | 能，尾部分析外推是专长 |
| 合适用途 | 均值预测、因子检验 | 0.01–0.2 的尾部、区间、仓位 / 止损校准 | 0.005 以内的极端分位、保证金缓冲 |

---

## 2. CAViaR：不做分布假设的动态尾部分位

Engle & Manganelli (2004) 让 $\text{VaR}_t$ 直接成为滞后收益与自身滞后的函数，再用 $\alpha$ 分位的 Check 损失估计参数。约定 $\text{VaR}_t > 0$ 为亏损阈值，违约事件为 $r_t < -\text{VaR}_t$，目标违约率为 $\alpha$（如 1%）：

$$
\hat{\boldsymbol\theta} = \arg\min_{\boldsymbol\theta}\ \sum_{t}\rho_\alpha\bigl(r_t + f_t(\boldsymbol\theta)\bigr),\qquad \text{VaR}_t = f_t(\boldsymbol\theta)
$$

| 规格 | 递推式 | 机制与适用 |
|---|---|---|
| 对称绝对值 SAV | $\text{VaR}_t = \beta_0 + \beta_1\,\lvert r_{t-1}\rvert + \beta_2\,\text{VaR}_{t-1}$ | 类 GARCH 持续性 $\beta_2$，对涨跌对称，参数最少 |
| 非对称斜率 AS | $\text{VaR}_t = \beta_0 + \beta_1\,r_{t-1}^{+} + \beta_2\,r_{t-1}^{-} + \beta_3\,\text{VaR}_{t-1}$ | $r^{+} = \max(r, 0)$，$r^{-} = \max(-r, 0)$；刻画杠杆效应（下跌抬升 VaR 多于上涨） |
| 间接 GARCH(1,1) | $\text{VaR}_t = \sqrt{\beta_0 + \beta_1\,r_{t-1}^2 + \beta_2\,\text{VaR}_{t-1}^2}$ | 把 GARCH 的 $\sigma_t$ 当作 VaR 代理，再按分位校准 |
| 自适应 Adaptive | $\text{VaR}_t = \text{VaR}_{t-1} + \beta_0\bigl(\mathbf{1}\{r_{t-1} < -\text{VaR}_{t-1}\} - \alpha\bigr)$ | 违约后跳升、无违约时缓慢衰减；违约率恰为 $\alpha$ 时增量均值为 0（此处按违约概率 $\alpha$ 等价改写） |

**估计陷阱**：SAV 与 AS 对给定的滞后 VaR 系数是线性的（一维网格搜索 + LP 即可），Indirect GARCH 与 Adaptive 对参数非线性，Check 损失曲面非凸、存在多个局部极小，不同初值会给出不同的 VaR 路径。1% 日 VaR 在 10 年样本里也只有约 25 次违约事件可用来“定位”分位，参数不确定性极大，必须多起点并报告参数敏感性。

**动态分位数（DQ）回测检验**：记 $\text{Hit}_t = \mathbf{1}\{r_t < -\text{VaR}_t\}$，把 $\text{Hit}_t - \alpha$ 对常数、$\text{Hit}_{t-1},\dots,\text{Hit}_{t-q}$（可再加 VaR 滞后）做辅助回归，则

$$
\text{DQ} = \frac{\hat{\boldsymbol\delta}^\top(\mathbf{X}^\top\mathbf{X})\hat{\boldsymbol\delta}}{\alpha(1-\alpha)}\ \sim\ \chi^2_{q+1}\quad\text{under } H_0
$$

原假设为“违约率正确且违约互不相关”。实务中 DQ 被拒绝时常来自违约聚类而非平均违约率偏差，提示递推式对波动率体制变化反应偏慢。CAViaR 输出的是 VaR 而非 ES，ES 的动态建模要用第 4.4 节的 FZ0 联合损失。

---

## 3. 宏观与横截面：分位模型揭示的“脆弱增长”与尾部因子

- **Vulnerable Growth（Adrian, Boyarchenko & Giannone 2019）**：对未来 4 个季度 GDP 增长做分位回归 $Q_\tau(g_{t+1:t+4}\mid \text{FCI}_t)$，下尾分位（$\tau = 0.05$）对金融条件收紧的系数显著为负，上尾分位（$\tau = 0.95$）几乎平坦。于是收紧金融条件并不显著移动均值，而是把条件分布压成左偏——这正是均值回归“看不见”的下行风险，也是宏观版 growth-at-risk 的统计基础。
- **Quantile Factor Models（Chen, Dolado & Gonzalo 2021）**：把近似因子模型推广到分位层面 $y_{it} = \boldsymbol\lambda_i(\tau)^\top\mathbf{f}_t(\tau) + \varepsilon_{it}(\tau)$，$Q_\tau(\varepsilon_{it}(\tau)\mid\mathbf{f}_t(\tau)) = 0$，载荷与因子都随 $\tau$ 变化，用逐 $\tau$ 的 Check 损失最小化估计（非凸，常用均值 PCA 因子做初值），论文同时给出了检验分位因子是否随分位变化的统计量。对组合风控的含义：均值 PCA 提取的“市场因子”可能只解释中间分位，暴跌共振由另一组分位特有因子驱动，基于均值因子的中性化不等于尾部中性化。

---

## 4. 分位数机器学习、分位交叉修正、共形区间与联合评分

### 4.1 分位数 GBDT

XGBoost 的 `reg:quantileerror` 与 LightGBM 的 `objective="quantile"` 对每个 $\tau$ 训练一组提升树（前者直接把叶内残差的 $\tau$ 经验分位作为叶输出，后者按次梯度更新）。三件事最值钱：(a) 同时预测 $\tau = 0.1/0.5/0.9$ 得到分布形状，用比值 $Q_{0.90}/\lvert Q_{0.10}\rvert$ 度量条件偏度，而不是只盯一个均值预测；(b) 仓位按 $\hat\mu^{+}/\lvert Q_{0.10}\rvert$ 这类“下注价值 ÷ 不利分位”缩放，代替固定百分比；(c) 用不利偏移分布的条件分位校准止损 / 止盈距离，使止损落在 $Q_{0.10}$ 之外而非拍脑袋的固定百分比（见[止损几何学](../05-risk-portfolio/stop-loss-geometry-and-tail-cost.md)与[三重屏障](triple-barrier-and-meta-labeling.md)）。树模型的过拟合与样本权重问题原样继承；低信噪比下尾部分位预测的排序能力往往比点预测更弱，先验证 $\tau = 0.5$ 是否稳定再往尾部走。

### 4.2 分位交叉与单调重排

逐 $\tau$ 独立拟合时，$\hat Q_{\tau_2}(x) < \hat Q_{\tau_1}(x)$（$\tau_1 < \tau_2$）会出现在协变量的部分区域，尾部样本越稀疏越常见。Chernozhukov, Fernández-Val & Galichon (2010) 的单调重排（Rearrangement）把 $\hat Q$ 视为 $U\sim U(0,1)$ 上的随机变量并取其分位函数：

$$
\tilde Q(u) = \inf\left\{y:\ \int_0^1 \mathbf{1}\bigl\{\hat Q(v) \le y\bigr\}\,\mathrm{d}v \ge u\right\}
$$

重排后的曲线单调，且在积分平方误差意义下不差于原曲线。替代方案是联合估计时直接施加单调约束，或采用永不交叉的位置–尺度漂移设定 $Q_\tau(x) = \mathbf{x}^\top\boldsymbol\beta + \bigl(\mathbf{x}^\top\boldsymbol\gamma\bigr)\,\Phi^{-1}(\tau)$。

### 4.3 共形化分位数回归（CQR）

Romano, Patterson & Candès (2019)：用任意分位回归器拟合 $\hat q_{\mathrm{lo}}(\cdot)$、$\hat q_{\mathrm{hi}}(\cdot)$，在校准集上计算不合规分数 $E_i = \max\{\hat q_{\mathrm{lo}}(x_i) - y_i,\ y_i - \hat q_{\mathrm{hi}}(x_i)\}$，取其 $\lceil (n+1)(1-\alpha)\rceil/n$ 经验分位 $\hat Q$，预测区间为 $[\hat q_{\mathrm{lo}}(x) - \hat Q,\ \hat q_{\mathrm{hi}}(x) + \hat Q]$。在可交换性下，无论分位模型对错，有限样本覆盖率 $\ge 1-\alpha$；模型越准区间越窄。金融序列的非平稳与波动聚集破坏可交换性，覆盖率会漂移，需要滚动校准或在线自适应地更新分位水平。

### 4.4 (VaR, ES) 联合可引出性与 FZ0 损失

Gneiting (2011) 证明期望损失 ES 单独不可引出（不存在以真 ES 为唯一最小值点的严格一致评分函数）；Fissler & Ziegel (2016) 证明 $(\mathrm{VaR}_\alpha, \mathrm{ES}_\alpha)$ 在温和条件下联合可引出。常用的 FZ0 损失（损益约定：$y$ 为损益，$v$ 为 VaR，$e$ 为 ES，$e \le v < 0$）：

$$
S(v, e, y) = -\frac{1}{\alpha e}\,\mathbf{1}\{y \le v\}\,(v - y) + \frac{v}{e} + \log(-e) - 1
$$

实践含义：(a) 任何“单独优化或回测 ES”的单指标做法没有统计上的唯一正确解，必须与 VaR 联合评分；(b) Patton, Ziegel & Chen (2019) 用 FZ0 做联合 M 估计，把 $\text{ES}_t$ 写成 $\text{VaR}_t$ 的函数（如 $\text{ES}_t = \phi_0 + \phi_1\,\text{VaR}_t$），正好接在第 2 节的动态 VaR 之后。

---

## 5. 失效方式与反面证据

1. **极端分位的数据稀疏**：$\tau \le 0.01$ 时一年日线只有 2–3 个样本点落在目标分位附近，渐近方差 $\tau(1-\tau)/f^2$ 失去意义，估计完全由少数几个观测决定——这是 EVT / POT-GPD 的地盘，分位回归只负责 0.01–0.2 的“可控尾部”（见 [EVT 与 Copula](extreme-value-theory-and-copulas.md)）。
2. **非线性 CAViaR 的非凸目标与局部极小**：Indirect GARCH 与 Adaptive 规格的 Check 损失曲面非凸，不同初值给出不同的 $\hat{\boldsymbol\theta}$ 与 VaR 路径；不多起点、不报参数敏感性，“模型比较”就只是在比较优化器运气。
3. **分位交叉**：逐 $\tau$ 独立估计的 $\hat Q_\tau(x)$ 在部分协变量区域交叉，会出现“99% VaR 小于 95% VaR”的荒谬输出；不修正就无法用于止损 / 保证金分层。
4. **共形区间的可交换性失守**：CQR 的有限样本保证在非平稳、波动聚集与体制切换下失效，校准集与测试集分布漂移时覆盖率系统性偏离 $1-\alpha$；必须用滚动窗口或自适应保形，并在报告里给出滚动覆盖率曲线。
5. **把条件下行分位误当方向性 alpha**：$Q_{0.10}(r\mid X)$ 下移只说明左尾变厚，$Q_{0.5}(r\mid X)$ 与 $\mathbb{E}[r\mid X]$ 完全可以仍为正；用分位风险模型择时方向是把风险模型用成了收益模型，样本外多半换来更差的夏普和更厚的尾部。
6. **响应端稳健不等于设计端稳健**：Check 损失对 $y$ 的离群值有界影响，但对杠杆点（异常的 $\mathbf{x}$，如极端成交量、停牌零收益）没有免疫力；先用稳健 Z 分数去极值再进分位回归（见[因子预处理流水线](../09-indicators-factors/factor-preprocessing-neutralization-and-composite-pipeline.md)）。

---

## 关联卡片

- [极值理论 EVT、肥尾分布与 Copula 尾部相依](extreme-value-theory-and-copulas.md)
- [交易者的统计学](statistics.md)
- [交易者的机器学习（不自欺版）](machine-learning.md)
- [GARCH 族模型、EWMA 与 HAR-RV 已实现波动率预测](garch-and-har-rv-volatility.md)
- [三重屏障标签与元标签](triple-barrier-and-meta-labeling.md)
- [VaR 的次可加性缺陷、CVaR/ES 与压力测试框架](../05-risk-portfolio/var-cvar-and-stress-testing.md)
- [止损几何学：固定百分比、ATR 止损与收益分布权衡](../05-risk-portfolio/stop-loss-geometry-and-tail-cost.md)
