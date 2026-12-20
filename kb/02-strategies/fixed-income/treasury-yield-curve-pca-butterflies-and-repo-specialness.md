---
id: strat-treasury-yield-curve-pca-butterflies-repo-specialness
title: "国债收益率曲线量化：NS/NSS 拟合、PCA 蝶式与 Repo Specialness"
domain: 02-strategies
subdomain: fixed-income
kind: strategy
markets: [fixed-income, futures, repo]
tags: [treasury, yield-curve, pca, butterfly-trade, nelson-siegel, repo-specialness, carry, fixed-income]
evidence: peer-reviewed
sources:
  - "Diebold, F. X. & Li, C. (2006). Forecasting the Term Structure of Government Bond Yields. Journal of Econometrics, 130(2), 337-364."
  - "Gurkaynak, R. S., Sack, B. & Wright, J. H. (2007). The U.S. Treasury Yield Curve: 1961 to the Present. Journal of Monetary Economics, 54(8), 2291-2304 (Federal Reserve FEDS 2006-28)."
  - "Hu, G. X., Pan, J. & Wang, J. (2013). Noise as Information for Illiquidity. Journal of Finance, 68(6), 2341-2382."
  - "Litterman, R. & Scheinkman, J. (1991). Common Factors Affecting Bond Returns. The Journal of Fixed Income, 1(1), 54-61."
  - "Cochrane, J. H. & Piazzesi, M. (2005). Bond Risk Premia. American Economic Review, 95(1), 138-160."
  - "Duffie, D. (1996). Special Repo Rates. Journal of Finance, 51(2), 493-526."
  - "Krishnamurthy, A. (2002). The Bond/Old-Bond Spread. Journal of Financial Economics, 66(2-3), 463-506."
  - "Direct GitHub API source audit (2026-12-12). lballabio/QuantLib, QuantLib modified BSD, nonlinearfittingmethods.hpp and fittedbonddiscountcurve.hpp."
updated: 2026-12-20
summary: "用平滑曲线定位券级偏离，以 PCA 配平蝶式的水平与斜率风险，再用逐券回购和凸性损益检验收敛能否兑现。"
---

# 国债收益率曲线量化：NS/NSS 拟合、PCA 蝶式与 Repo Specialness

> **核心判断**：中段收益率偏高可以来自曲线弯曲，也可以来自两翼新券的融资便利。先用同一条除去特殊券的曲线逐券重定价，再决定交易形状还是新老券价差。两笔交易的退出条件不同。

## 核心机制与经济逻辑

假设 5 年券看似便宜。先把观测拆成期限结构、单券残差、可借券成本三层。若同期限多只老券都偏高，检查曲线形状。若只有某只新券偏贵，先问能否借到它、借多久、要放弃多少回购利息。

### 动态 NS 与静态截面 NSS

按 Diebold & Li（2006）的记号，$y_t(\tau)$ 为年化连续复利零息率，$\tau$ 以月计，衰减率 $\lambda$ 以每月计。定义两个无量纲载荷

$$
L(x)=\frac{1-e^{-x}}{x},\qquad H(x)=L(x)-e^{-x}.
$$

$$
y_t(\tau)=\beta_{1,t}+\beta_{2,t}L(\lambda\tau)+\beta_{3,t}H(\lambda\tau)+\epsilon_t(\tau).
$$

- 短端拟合极限为 $\beta_{1,t}+\beta_{2,t}$，长端为 $\beta_{1,t}$。这里 $\beta_{2,t}$ 取短减长，常用的长减短斜率与它反号。
- 固定 $\lambda=0.0609$，曲率载荷在 $\tau\approx30$ 月附近达峰。正的 $\beta_{3,t}$ 抬高中段收益率，对中段债价不利。
- 每个截面用同一载荷矩阵做 OLS，再沿时间轴预测三个系数。禁止用预测期数据回调衰减率或重估当日因子。

Gürkaynak、Sack 与 Wright（2007）的美联储日度基准采用六参数 NSS。用同一参数方向表示为

$$
\widehat y(\tau)=b_0+b_1L(\lambda_1\tau)+b_2H(\lambda_1\tau)+b_3H(\lambda_2\tau).
$$

四个 $b$ 具有年化利率量纲，两个正衰减率须与期限单位配套。拟合时剔除新券（on-the-run）和次新券（first-off-the-run），另存它们相对基准的价差。两个衰减率接近时，即使价格拟合好，单个曲率系数也可能很不稳定。

### 从零息曲线到可交易残差

对券 $i$ 的每笔现金流 $CF_{ij}$ 按剩余月数 $\tau_{ij}$ 折现至同一结算日，得到与现金流同币种的模型全价

$$
\widehat P_i=\sum_j CF_{ij}\exp[-\widehat y(\tau_{ij})\tau_{ij}/12].
$$

用该券自身票息、日历和报价惯例反解模型到期收益率 $\widehat Y_i$。若市场与模型收益率均用年化小数，定义

$$
e_i=10^4(Y_i-\widehat Y_i),\qquad \mathrm{Noise}=\sqrt{\frac{1}{N}\sum_{i=1}^{N}e_i^2}.
$$

$e_i$ 与 RMSE 均以 bp 计。$e_i>0$ 表示市价低于模型价。直接用附息券到期收益率减同期限零息率会把票息差混入信号。

Hu、Pan 与 Wang（2013）把横截面拟合噪声与套利资本稀缺联系起来。单券偏离扩大而全市场 RMSE 平稳，值得查券。大量偏离同步扩大，优先压缩杠杆，检查报价陈旧与融资共振。

## 精确规则与蝶式配权

Litterman & Scheinkman（1991）报告前三因子平均解释美债回报方差的 98.4%。Level、Slope、Curvature 的分解为 89.5%、8.5%、2.0%。后一组数字合计 100%，不能再相加解释总方差，也不能当成仓位权重。

### 2s5s10s 的两个不同目标

实作对同步的收益率变动（bp）做滚动协方差 PCA。记第 $j$ 个扰动在腿 $i$ 的收益率载荷为 $u_{ij}$，$d_i$ 为每单位面值的正 DV01，$q_i$ 为带符号面值。若直接对回报做 PCA，应改用市值权重，避免重复乘久期。

把 5 年腹部（Belly）做多，设 $B=q_5d_5>0$，单位为货币/bp。两翼（Wings）分别卖空 $aB$ 和 $bB$ 的 DV01。对以 bp 计的利率冲击，一阶毛损益为

$$
\Delta\Pi_1=B(a\Delta y_2-\Delta y_5+b\Delta y_{10}).
$$

**50-50 配权**取 $a=b=1/2$。平移损益为零，但只要 $u_{5j}\ne(u_{2j}+u_{10j})/2$，就会残留该主成分的敞口。真实 PC1 未必平坦，PC2 的中点也未必在 5 年。

**双因子正交**要求前两个冲击各自产生零损益，解

$$
\begin{pmatrix}u_{2,1}&u_{10,1}\\u_{2,2}&u_{10,2}\end{pmatrix}
\begin{pmatrix}a\\b\end{pmatrix}=
\begin{pmatrix}u_{5,1}\\u_{5,2}\end{pmatrix},\qquad
(q_2,q_5,q_{10})=B\left(-\frac{a}{d_2},\frac{1}{d_5},-\frac{b}{d_{10}}\right).
$$

若 $a+b\ne1$，平行 DV01 仍为 $B(1-a-b)$。矩阵病态、任一翼翻成多头或取整后突破限额时放弃交易。三个约束通常无法靠给定腹部后的两个自由度同时满足。

### 收敛收入与波动率税

开仓前固定配权。只有当腹部相对加权两翼收益率偏高，且预期 $\Delta y_5<a\Delta y_2+b\Delta y_{10}$ 时，做多腹部才有正的一阶预期。每日换权产生的损益另记为再平衡。

用连续复利零息债隔离平移方向。期限 $T$ 年的单位 DV01 对应的二阶金额随 $T$ 增长。平行移动 $z$ bp 时，二阶毛损益为

$$
\Delta\Pi_2\approx\tfrac12 B\,10^{-4}z^2(T_5-aT_2-bT_{10}).
$$

等分两翼时 $5-(2+10)/2<0$，上下大幅平移都侵蚀收益。这是该方向的 Short Gamma，或称波动率税。PC3 的线性曲率交易与价格的二阶凸性须分开看。实券和 PCA 配权按各方向重估，不能预设所有形变都损失。

## 持有收益与远期利率

改用年为单位。设 $P(T)=e^{-Ty(T)}$ 为单位本金零息价格，持有 $0<h<T$ 年，假设按剩余期限观察的曲线不变。把持有期对数毛回报拆为原收益率累积和滚降重估

$$
\log\frac{P(T-h)}{P(T)}
=\underbrace{hy(T)}_{\mathrm{Carry}}+\underbrace{(T-h)[y(T)-y(T-h)]}_{\text{Roll-down}}
=h f(0;T-h,T).
$$

这里 $f$ 是曲线尾段 $[T-h,T]$ 的连续复利年化远期。减去同期融资累积 $hr_{\rm fund}$ 后才有融资后利差。附息券逐笔计息与再投资，若已用全价变化加票息，就不能再加一遍静态 Carry。

Cochrane & Piazzesi（2005）研究的是未来一年超额回报的条件预测。令 $f_t^{(j)}$ 为起点距今 $j-1$ 年的一年远期，$rx_{t+12}^{(n)}$ 为期限 $n$ 的一年持有对数回报减同期一年无风险对数回报，$t$ 按月计。

$$
CP_t=\gamma_0+\sum_{j=1}^{5}\gamma_j f_t^{(j)},\qquad
rx_{t+12}^{(n)}=a_n+b_n CP_t+\varepsilon_{t+12}^{(n)}.
$$

先用跨期限平均超额回报估计帐篷形组合，再估各期限暴露。样本内 $R^2=0.35$，使用滞后三个月移动平均可达 $0.44$。这是拟合度，未给出扣费净收益。逐月滚动时只能纳入持有期已经结束的标签。

相邻 12 个月回报窗口重叠，独立样本数远少于月数。用非重叠起点和分段样本外预测复核，并单列 2008 年后零利率下限（ZLB）附近的信号衰减。

## 新老券与 Repo Specialness

Duffie（1996）的机制从借券需求出发。对稀缺新券，借券者愿意以低于一般抵押品利率 $r_{GC}$ 的特券利率 $r_{SC}$ 贷出现金。持券人能以更低利率融入现金，便利价值进入现价。

令 $s_u=r_{GC,u}-r_{SC,u}$ 为年化小数，$A_u$ 为可融资现金，$\delta_u$ 为计息年分数，$D_{0,u}$ 为贴现因子。忽略其他流动性差异，融资便利的现值可近似写为

$$
V_{\rm special}\approx\mathbb E^{Q}\!\left[\sum_u D_{0,u}A_us_u\delta_u\right].
$$

1. 拍卖后观察老券减新券的收益率差。借新券卖出、买入老券，按逐券利率锁定可行持有期。
2. 每次续借都重算 $s_u$。若老券按 GC 融资且两端现金匹配，净回购收入约为 $-A_us_u\delta_u$。按两腿实际利息记账时不再另扣 specialness。
3. 价差缩窄时卖老券、回补新券并归还。Krishnamurthy（2002）的 30 年券价差在拍卖后见顶，下次拍卖前趋零，空新券的负 Carry 平均吃掉收敛毛利，融资后收益接近零。

**毛收益**（Gross）按买卖前中价的全价变化加净票息计算。**净收益**（Net）再计入实际融资、借券、双边成交冲击与再平衡成本。融资后接近零不代表全成本净收益有保底。

## 失效边界与实盘红线

- **现金争夺**（Dash-for-Cash）要区分两条因果链：既可能是基差仓位先遭追保、平仓卖出现券冲击市场，也可能是外部抛压先耗尽中介承接能力、融资恶化后再由基差平仓放大冲击（2020 年 3 月基差平仓实证见关联国债基差卡片）。仅凭期末仓位下降无法裁定起因。
- **融资短于收敛期**时，分别模拟新券更贵、续借中断、老券买价消失。若只能靠下一次拍卖前顺利续作才能支付当日追保，拒绝建仓。LTCM 的相关性与强平风险见关联案例。
- **估计漂移**时，冻结旧载荷重放损益，与新载荷归因并列。若收益依赖事后更换主成分方向，或扣除波动率税后不足以覆盖退出价差，关闭信号。

## 数据需求与实战检查清单

- [ ] 按结算日对齐票息表、应计、拍卖序列、逐券双边报价及 GC/SC 报价期限，保留当时可见的样本资格。
- [ ] 用剔除目标券后的曲线复算残差，记录截面 RMSE、PC1/PC2 金额敞口、平行与扭曲情景全价损益。
- [ ] 逐日对账票息、回购和借券，模拟提前召回与两翼无法同步成交，按压力现金缺口限制 $B$。
- [ ] 在 `lballabio/QuantLib`（QuantLib modified BSD）查 `ql/termstructures/yield/nonlinearfittingmethods.hpp` 的 `NelsonSiegelFitting`、`SvenssonFitting`，配合同目录 `fittedbonddiscountcurve.hpp` 核对拟合接口。
- [ ] 用同一组现金流交叉验证折现价格、反解收益率及短长端极限。将自定义的固定衰减 OLS 与债券价格拟合分开验收。

## 关联卡片

- [DV01、KRD 与凸性残差](../../05-risk-portfolio/fixed-income-risk-units-dv01-krd-convexity.md)
- [国债现券-期货基差与资金套利（CTD、IRR 与杠杆基差交易）](../multi-asset/treasury-cash-futures-basis-and-fi-arbitrage.md)
- [跨资产套息与全球套息因子](../multi-asset/cross-asset-carry-and-global-carry-factor.md)
- [LTCM 1998 收敛套利与流动性枯竭](../../07-postmortems-cases/case-ltcm-1998.md)
- [美国国债一级拍卖：Concession、Tail 与 Treasury Buyback 项目](us-treasury-auctions-concession-tails-and-buybacks.md)
