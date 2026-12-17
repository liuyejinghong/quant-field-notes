---
id: found-local-rough-and-local-stochastic-volatility
title: "粗糙波动率、Dupire 局部波动率与 LSV 曲面动态"
domain: 01-foundations
subdomain: derivatives-pricing
kind: concept
markets: [options, equities, crypto]
tags: [local-volatility, dupire, lsv, rough-volatility, bergomi, rough-heston, gyongy, smile-dynamics]
evidence: peer-reviewed
sources:
  - "Dupire (1994), Pricing with a smile, Risk 7(1), pp. 18-20."
  - "Hagan, Kumar, Lesniewski & Woodward (2002), Managing smile risk, Wilmott Magazine, pp. 84-108."
  - "Gyongy (1986), Mimicking the one-dimensional marginal distributions of processes having an Ito differential, Probability Theory and Related Fields 71, pp. 501-516, DOI 10.1007/BF00699039."
  - "Gatheral, Jaisson & M. Rosenbaum (2018), Volatility is rough, Quantitative Finance 18(6), pp. 933-949, DOI 10.1080/14697688.2017.1393551, arXiv:1410.3394."
  - "Bayer, Friz & Gatheral (2016), Pricing under rough volatility, Quantitative Finance 16(6), pp. 887-904, DOI 10.1080/14697688.2015.1099717."
  - "El Euch & M. Rosenbaum (2019), The characteristic function of rough Heston models, Mathematical Finance 29(1), pp. 3-38, DOI 10.1111/mafi.12173, arXiv:1609.02108."
  - "Abi Jaber & El Euch (2019), Multifactor approximation of rough volatility models, SIAM Journal on Financial Mathematics 10(2), pp. 309-349, DOI 10.1137/18M1170236."
  - "Bennedsen, Lunde & Pakkanen (2017), Hybrid scheme for Brownian semistationary processes, Finance and Stochastics 21(4), pp. 931-965, DOI 10.1007/s00780-017-0335-5, arXiv:1507.03004."
  - "McCrickerd & Pakkanen (2018), Turbocharging Monte Carlo pricing for the rough Bergomi model, Quantitative Finance 18(11), pp. 1877-1886, DOI 10.1080/14697688.2018.1459812."
  - "Cont & Das (2024), Rough volatility: fact or artefact?, Sankhya B 86(1), pp. 191-223, DOI 10.1007/s13571-024-00322-2, arXiv:2203.13820."
  - "Guyon & Henry-Labordere (2012), Being particular about calibration, Risk Magazine, January 2012."
  - "Caruso (2026), Pricing and Calibration of Bitcoin Inverse Options via the Rough Bergomi Model, arXiv:2608.27575."
  - "Hiraki & Shinozaki (2024), A Survey of Rough Volatility, Bank of Japan IMES Discussion Paper 2024-E-6, July 2024."
updated: 2026-12-17
summary: "Dupire 局部波动率能完美拟合静态微笑，却因 wrong-way 微笑动态与有限一维边际匹配在障碍、远期起始与自动赎回上失效；rough volatility 用短端偏斜幂律补上动态，但 H 估计、分数阶求解与 LSV 杠杆函数爆破都必须设边界。"
---

# 粗糙波动率、Dupire 局部波动率与 LSV 曲面动态

> **核心判断**：把当日期权微笑拟合到零误差，只证明模型复现了**当前一维边际分布**，并不证明它对未来现货联动、障碍触发与路径依赖收益的定价正确。Dupire 局部波动率（LV）在静态拟合上几乎无敌，却在微笑动态方向上系统性出错；Rough Volatility 用短端偏斜的幂律衰减补上了这一动态缺口，而 LSV 试图用杠杆函数把两者缝合成可校准的联合模型——三者各自能解决什么、在哪里爆破，是曲面建模选型的分水岭。

---

## 1. Dupire 局部波动率：静态拟合完美，动态方向出错

设无套利风险中性测度下的标的扩散服从

$$
\frac{dS_t}{S_t} = (r_t - q_t)\,dt + \sigma_{\mathrm{loc}}(S_t,t)\,dW_t
$$

Dupire (1994) 表明，若存在连续、足够稠密的欧式看涨期权价格曲面 $C(K,T)$，则唯一能复现全部欧式期权价格的局部波动率满足

$$
\sigma_{\mathrm{loc}}^2(K,T) = \frac{\partial_T C + (r_T-q_T)K\,\partial_K C + q_T C}{\frac{1}{2}K^2\,\partial_{KK}C}
$$

其中 $C(K,T)$ 为以报价币计价的欧式看涨期权现值，$r_T,q_T$ 分别为到期时刻 $T$ 的瞬时无风险利率与股息率，$\partial_{KK}C>0$ 是蝶式无套利（风险中性密度非负）的必要条件，分子则对应日历方向的方差增量。**两个正性条件缺一不可**：分母 $\partial_{KK}C\le0$ 说明曲面本身已有蝶式套利；分子 $<0$ 说明隐含总方差随到期倒挂。量纲检查：分子为报价币/年，分母为报价币，所以 $\sigma_{\mathrm{loc}}^2$ 为 $\text{年}^{-1}$，$\sigma_{\mathrm{loc}}$ 为 $\text{年}^{-1/2}$。

数值自检（$S=K=100$、$r=q=0$、$T=1$、常数 $\sigma=0.20$ 的 BSM 看涨）：$C=7.9656$，$\partial_{KK}C=0.019848$，分子 $\partial_T C=3.9695$，分母 $\frac12 K^2\partial_{KK}C=99.2381$，比值 $=0.040000$，开方精确还原 $\sigma_{\mathrm{loc}}=0.2000$。这说明公式在平坦 BSM 曲面上的归一与符号正确。

真正的问题在**动态**。Hagan, Kumar, Lesniewski & Woodward (2002) 系统论证：局部波动率预测的微笑动态方向与市场经验相反（wrong-way smile dynamics）。在 LV 中，权益负偏斜曲面意味着现货上涨时微笑相对固定行权价向低行权价方向平移、固定行权价隐含波动率下行（$\partial_S \sigma_{\mathrm{imp}}<0$）；而市场常见的粘性行权价（Sticky-Strike）近似 $\partial_S\sigma_{\mathrm{imp}}\approx0$，粘性 Delta（Sticky-Delta）下权益左偏微笑甚至给出 $\partial_S\sigma_{\mathrm{imp}}>0$。方向错了，最小方差 Delta 修正项 $\mathcal{V}_{\mathrm{BS}}\,\partial_S\sigma_{\mathrm{imp}}$ 的符号与大小就都会错，Delta 对冲与障碍型产品估值随即失真。更致命的是，Dupire 公式要求连续行权价与到期日；对离散、带买卖点差的报价做数值二阶微分，会把报价噪声直接放大为局部波动率曲面的剧烈抖动。该机制与曲面动态修正见 [动态对冲的影子希腊字母与 RV 估计器](../02-strategies/options-volatility/dynamic-hedging-shadow-greeks-and-rv-estimators.md) 及 [波动率曲面无套利与做市商 Gamma 流向](../02-strategies/options-volatility/vol-surface-rv-forward-vol-vvix-and-dealer-flows.md)。

---

## 2. Rough Volatility：短端偏斜幂律与两类代表模型

Gatheral, Jaisson & M. Rosenbaum (2018) 使用 Oxford-Man 高频数据发现：对数波动率近似呈 Hurst 指数 $H\approx0.1$ 的粗糙过程（数量级结论，不是所有资产的普适常数），且在 SPX 2013-06-20 的拟合中，平值（ATM）偏斜 $\psi(\tau)$ 满足幂律

$$
\psi(\tau) = \left|\partial_k \sigma_{\mathrm{BS}}(k,\tau)\right|_{k=0} = A\,\tau^{H-1/2}
$$

Gatheral, Jaisson & M. Rosenbaum (2018) 原文对 SPX 负偏斜的偏斜定义不带绝对值；本卡为便于比较不同到期的发散幅度取绝对值。其中对数行权价 $k=\ln(K/F_\tau)$ 无量纲，$\tau$ 以年计。经典随机波动率（如 Heston）在小 $\tau$ 极限下 $\psi(\tau)$ 趋于常数（对应 $H=1/2$），而 rough 情形 $H<1/2$ 时偏斜随到期缩短按 $\tau^{H-1/2}$ 发散。取 $H=0.1$ 时指数为 $-0.4$，相对 1 天的偏斜缩放如下：

| 到期 $\tau$ | 相对 1 日偏斜 $\psi(\tau)/\psi(1\mathrm{d})$，$H=0.1$ | 经典 SV 极限 $H=0.5$ |
| :--- | ---: | ---: |
| 1 日 | 1.0000 | 1.0000 |
| 7 日 | 0.4592 | 1.0000 |
| 30 日 | 0.2565 | 1.0000 |
| 180 日 | 0.1253 | 1.0000 |

这组数字说明短端偏斜对 $H$ 的敏感性呈幂律而非线性：从 1 日到 180 日，$H=0.1$ 的偏斜相对 1 日已经衰减到 12.53%，而经典 SV 保持常数。把这一偏差硬塞进单因子 Heston 校准，通常会被迫抬高 vol-of-vol，进一步扭曲远月与奇异期权价格。

两类常用 rough 参数模型：

- **rBergomi**（Bayer, Friz & Gatheral 2016）：令 $W$ 与 $Z$ 为相关性 $\rho$ 的布朗运动，$d\langle Z,W\rangle_t=\rho\,dt$，价格过程为

$$
\frac{dS_t}{S_t}=\sqrt{v_t}\,dZ_t
$$

方差过程为

$$
v_t = \xi_0(t)\exp\!\left(\eta\sqrt{2H}\int_0^t (t-s)^{H-1/2}\,dW_s - \frac12\eta^2 t^{2H}\right)
$$

$\xi_0(t)$ 为初始远期方差曲线（量纲 $\text{年}^{-1}$），$\eta$ 量纲为 $\text{年}^{-H}$；积分项方差为 $\eta^2 t^{2H}$，负指数项正好保证 $\mathbb{E}[v_t]=\xi_0(t)$。该模型以少量结构参数复现粗糙短端偏斜，但非马尔可夫、无半闭式解，实务主要依赖蒙特卡洛仿真。

- **rHeston**（El Euch & M. Rosenbaum 2019）：方差满足 Volterra 型方程

$$
V_t = V_0 + \frac{1}{\Gamma(\alpha)}\int_0^t (t-s)^{\alpha-1}\lambda(\theta-V_s)\,ds + \frac{1}{\Gamma(\alpha)}\int_0^t (t-s)^{\alpha-1}\nu\sqrt{V_s}\,dB_s
$$

其中 $\alpha=H+\tfrac12\in(\tfrac12,1)$（$H=0.1$ 时 $\alpha=0.6$），$\alpha=1$ 退化为经典 Heston（$H=1/2$）。其特征函数满足分数阶 Riccati 方程，无闭式解，需数值求解；近似必须谨慎。Bennedsen, Lunde & Pakkanen (2017) 的 Hybrid 方案在核函数趋零区间用幂函数、其余区间用阶梯函数逼近，相对普通前向黎曼和显著降低均方误差而复杂度不变；Abi Jaber & El Euch (2019) 用有限多因子马尔可夫模型逼近 rough vol / rough Heston 并求解分数阶 Riccati，其核被有限个指数和 $\sum c_i e^{-\gamma_i t}$ 平滑后在零点不再奇异，故由构造可知 $\tau\to0$ 的渐近发散阶不再保持（原文聚焦 $[0,T]$ 上依分布收敛与核 $L^1/L^2$ 误差界，未将其列为局限）。

---

## 3. LSV：Gyöngy 定理与杠杆函数的三重边界

局部随机波动率（LSV）模型写成

$$
\frac{dS_t}{S_t} = (r_t-q_t)\,dt + \lambda(S_t,t)\sqrt{V_t}\,dW_t
$$

Gyöngy (1986) 证明：在漂移与扩散有界且扩散矩阵一致正定的条件下，对任意具有 Itô 微分的随机过程，都可构造一个马尔可夫过程，以条件期望漂移和扩散系数精确模仿其**一维边际分布**。把该定理套用到 $S_t$ 上，就得到杠杆函数（leverage function）

$$
\lambda(S,t) = \frac{\sigma_{\mathrm{loc}}(S,t)}{\sqrt{\mathbb{E}[V_t\mid S_t=S]}}
$$

$\lambda$ 无量纲且要求 $>0$。数值自检：若某点局部波动率 $\sigma_{\mathrm{loc}}=0.30$、条件方差平方根 $\sqrt{\mathbb{E}[V_t\mid S_t=S]}=0.25$，则 $\lambda=1.20$；若翼部条件方差平方根降到 $0.05$，同样 $\sigma_{\mathrm{loc}}=0.30$ 会要求 $\lambda=6.00$——分母趋零时杠杆函数迅速爆破。实务中通过前向 McKean–Vlasov PDE 或粒子法校准（Guyon & Henry-Labordere 2012），粒子数与核带宽选择不当都会产生校准噪声。

三条边界必须写清：

1. **只匹配一维边际，不匹配联合与路径分布**：Gyöngy 定理保证每个交易日到期截面的期权价格一致，不保证障碍触发概率、远期起始期权联合微笑或 autocal/reverse 结构的路径依赖收益正确。障碍与自动赎回产品必须单独检验屏障附近的联合动态，见 [自动赎回 / 雪球交易商对冲与跨市场踩踏](../02-strategies/options-volatility/autocallable-snowball-dealer-hedging-and-crashes.md)。
2. **尾部条件方差趋零会让 $\lambda$ 爆破**：深虚值翼部若随机方差过程的条件期望趋于零，而局部波动率曲面仍有正斜率，杠杆函数会被推成极大值；必须做正下界截断、正则化与校准稳定性检查，否则对冲 Greeks 在翼部失真。
3. **相关性与多资产耦合不由一维定理保证**：LSV 只保证单标的一维边际，Worst-of 篮子、跨资产协方差与多资产障碍必须显式建模相关性，否则会系统性低估尾部联动亏损。

---

## 4. 学术争论、加密实证与工程选型

**Cont & Das (2024)** 用归一化 $p$-变差检验指出：即使瞬时波动率本身是扩散过程（理论 $H=0.5$），带微结构噪声的高频已实现波动率（RV）序列仍会呈现显著 $\hat H<0.5$。因此 rough volatility 的核心经验证据——P 测度下 RV 的粗糙度——可能部分来自估计误差（含微结构噪声），而非瞬时波动率本身。但必须区分测度：该质疑主要针对 P 测度 RV 时间序列证据，**并未否定 Q 测度期权短端 ATM 偏斜的经验事实**；不能据此断言 rough 模型无用，也不能把 $H\approx0.1$ 当作无争议物理定律。

加密期权实证给出一个有用边界。Caruso (2026) 使用 Deribit 2022-05 至 2025-03 的 30 个隐含波动率曲面（7 个压力情景、9 个基准 regime）比较校准方法：Hybrid + Mixed（混合离散化配 McCrickerd–Pakkanen (2018) 混合估计器）的 RMSE 为 22.83 个百分点，对比 Cholesky + Euler 基准的 41.76 个百分点；平均单快照 17 秒、约 20 倍加速；多数 regime 估计 $H$ 约 0.01–0.06，且校准误差与 ATM IV 水平近似线性（Pearson $r=0.89$）。注意其局限：$H$ 贴近区间下界可能是在吸收跳跃与微结构噪声，不能直接等同纯分数扩散的物理参数。Hiraki & Shinozaki (2024) 的日本央行 IMES 综述也强调，rough volatility 的理论、实证争议与校准挑战仍未收敛。

工程选型不要走极端。中小团队生产环境应优先选择经过验证的有限因子马尔可夫近似、Hybrid 方案或成熟的 rBergomi / rHeston 数值实现，而不是实时校准全曲面 LSV；全曲面 LSV 的粒子法成本与参数不稳定性只有在有严格监控与回退模型时才可接受。静态曲面插值、参数化（如 SABR/SVI）与动态模型的职责必须分开：报价与风控 Greeks 用曲面与无套利约束，路径依赖定价用能匹配动态与相关性的模型，并显式测试校准噪声下的对冲稳定性。

---

## 失效方式与反面证据

1. **把 Dupire LV 当成“完整模型”**：静态拟合残差为零不代表动态正确；Hagan et al. (2002) 的 wrong-way 微笑动态会使 LV 的对冲 Delta 与障碍产品估值在方向或量级上出错。
2. **直接对离散期权报价数值二阶微分**：Dupire 公式要求连续曲面；离散买卖价差会被放大成非正密度或极端局部波动率，必须先做无套利平滑与报价清洗。
3. **把 rough $H\approx0.1$ 外推成所有资产、所有期限的普适常数**：Gatheral et al. (2018) 是特定样本的数量级结果，Cont & Das (2024) 又指出 P 测度 RV 估计伪影，必须在 Q 测度期权偏斜与 P 测度 RV 两条证据链之间分别验证。
4. **把有限因子马尔可夫逼近当作真 rough 模型**：Abi Jaber & El Euch (2019) 用有限个指数和 $\sum c_i e^{-\gamma_i t}$ 平滑粗糙核，核在零点不再奇异，由构造可知 $\tau\to0$ 的渐近发散阶不再保持（原文聚焦 $[0,T]$ 上依分布收敛与核 $L^1/L^2$ 误差界，未将其列为局限）；期限越短，误差越不可忽略。
5. **LSV 尾部杠杆函数爆破**：条件方差在翼部趋零而 $\sigma_{\mathrm{loc}}$ 不趋零时，$\lambda$ 会异常放大；不做正则化会把对冲比率推至不可执行水平。
6. **把 Gyöngy 定理误用于路径依赖产品**：LSV 只匹配一维边际，障碍触发、远期起始与 Worst-of 相关性仍需独立校验；一维校准完美与路径定价正确不是同一件事。
7. **忽略离散校准噪声**：粒子数、核带宽与正则化选择会显著改变杠杆函数；校准结果没有置信区间或稳定性测试，不应直接用于实盘对冲。
8. **拿局部波动率去定价远期偏斜**：LV 的远期微笑动态与市场通常相反，自动赎回、障碍与远期起始产品会系统性错价。

---

## 缩写与术语对照

| 缩写 | 全称 | 中文 |
| :--- | :--- | :--- |
| LV / LSV | Local Volatility / Local Stochastic Volatility | 局部波动率 / 局部随机波动率 |
| SV | Stochastic Volatility | 随机波动率 |
| rBergomi / rHeston | Rough Bergomi / Rough Heston | 粗糙 Bergomi / 粗糙 Heston 模型 |
| ATM | At-The-Money | 平值 |
| RV | Realized Volatility | 已实现波动率 |
| PDE | Partial Differential Equation | 偏微分方程 |

---

## 关联卡片

- [随机波动率：Heston / SABR 与 QuantLib 核心架构](stochastic-volatility-heston-sabr-and-quantlib.md)
- [随机微积分、Itô 引理与几何布朗运动](stochastic-calculus-ito-gbm.md)
- [动态对冲的影子希腊字母与 RV 估计器](../02-strategies/options-volatility/dynamic-hedging-shadow-greeks-and-rv-estimators.md)
- [波动率曲面无套利、远期方差、VVIX 与做市商 Gamma 流向](../02-strategies/options-volatility/vol-surface-rv-forward-vol-vvix-and-dealer-flows.md)
- [自动赎回 / 雪球交易商对冲与跨市场踩踏](../02-strategies/options-volatility/autocallable-snowball-dealer-hedging-and-crashes.md)
- [波动率偏度交易与尾部对冲](../02-strategies/options-volatility/options-skew-and-tail-hedging.md)
