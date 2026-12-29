---
id: strat-trend-convexity-variance-and-saturation
title: "趋势跟踪的凸性引擎：方差差恒等式、单日跳空盲区与信号饱和"
domain: 02-strategies
subdomain: multi-asset
kind: concept
markets: [futures, multi-asset]
tags: [trend-following, convexity, variance-swap, tail-hedging, signal-saturation, cta]
evidence: peer-reviewed
sources:
  - "Dao, T.-L., Nguyen, T.-T., Deremble, C., Lempérière, Y., Bouchaud, J.-P. & Potters, M. (2017). *Tail Protection for Long Investors: Trend Convexity at Work.* Journal of Investment Strategies, 7(1), 61-84 (arXiv:1607.02410)."
  - "Lempérière, Y., Deremble, C., Seager, P., Potters, M. & Bouchaud, J.-P. (2014). *Two Centuries of Trend Following.* Journal of Investment Strategies, 3(3), 41-61 (arXiv:1404.3274)."
  - "Fung, W. & Hsieh, D. A. (2001). *The Risk in Hedge Fund Strategies: Theory and Evidence from Trend Followers.* Review of Financial Studies, 14(2), 313-341."
  - "Artur Sepp & Lucic, V. (2026), The Science and Practice of Trend-Following Systems, arXiv:2607.19497 (2026-07-21，工作论文); GitHub ArturSepp/TrendFollowingSystems (MIT，自 v1.3.1.post1 起), docs/closed_form_analytics, docs/sharpe_ratio_closed_form, docs/aggregated_skewness, docs/futures_universe_and_costs, docs/case_study_futures_evidence"
  - "Carver, R. (2019-02-28), Skew and Trend following, qoppac blog"
  - "Aspect Capital (2026-11-11), Trend following delivers a positively skewed return distribution - Fact or Fiction?, Insight Paper"
updated: 2026-12-21
summary: "趋势跟踪的累计盈亏恒等于长期已实现方差减短期已实现方差，因此只对冲持续时间与滤波器尺度匹配的趋势，对单日跳空几乎零收益。"
---

# 趋势跟踪的凸性引擎：方差差恒等式、单日跳空盲区与信号饱和

> **核心判断**：趋势跟踪不是“跌了就赚”，而是**用短期已实现方差去买长期已实现方差**。取持仓 $\Pi_t=\lambda(S_t-S_0)$，累计盈亏精确等于 $G_T=\frac{\lambda}{2}\left[(S_T-S_0)^2-\sum_t D_t^2\right]$：同样的 10% 跌幅，摊到十天值 45 点利润，集中在一天只值 0 点。这条恒等式既解释了 CTA 的危机凸性与正偏度，也一次性划死了它的对冲边界——它保的是持续时间与趋势尺度匹配（且不短于再平衡间隔）的错位，不是跳空。

## 1. 从价格路径到累计盈亏：一个恒等式

设价格为加性随机游走 $S_t = S_0 + \sum_{u=1}^{t} D_u$，$D_u$ 为第 $u$ 日价格变化（原论文说明乘性情形改用对数价格即可，在本文关注的时间尺度上差别可忽略）。趋势仓位取“至今累计位移”：

$$\Pi_t = \lambda\left(S_t - S_0\right), \qquad \Pi_0 = 0$$

第 $t$ 日盈亏为 $G_t = \Pi_{t-1}D_t$，因此 $G_1=0$：期初没有仓位，第一天的变化一分钱也吃不到。累计到第 $T$ 天：

$$G_T = \sum_{t=1}^{T}\Pi_{t-1}D_t = \lambda\sum_{t=1}^{T}D_t\sum_{u=1}^{t-1}D_u = \lambda\sum_{1\le u<t\le T}D_uD_t$$

利用 $\left(\sum_t D_t\right)^2 = \sum_t D_t^2 + 2\sum_{u<t}D_uD_t$ 消去交叉项和，交叉项即 $\frac{1}{2}\left[(S_T-S_0)^2-\sum_t D_t^2\right]$，代回得到

$$G_T = \frac{\lambda}{2}\left[\left(S_T-S_0\right)^2 - \sum_{t=1}^{T}D_t^2\right]$$

量纲核对：$\lambda$ 是“每单位价格位移的持仓量”，括号内为价格平方，故右边是货币单位，与 $\sum_t \Pi_{t-1}D_t$ 一致。取期望时要注意两边都是 $T$ 天累计口径——按 $\sigma^2(\tau):=\frac{1}{\tau}\mathbb{E}\left[(S_{t+\tau}-S_t)^2\right]$ 的定义有 $T\sigma^2(T)=\mathbb{E}\left[(S_T-S_0)^2\right]$ 与 $T\sigma^2(1)=\mathbb{E}\left[\sum_t D_t^2\right]$，于是

$$\left\langle G_T\right\rangle = \frac{\lambda T}{2}\left[\sigma^2(T)-\sigma^2(1)\right]$$

含义一句话：长期方差高于短期方差（正自相关）则期望为正，反之（均值回归）期望为负。**这条结论与趋势本身赚不赚钱无关**——即使收益完全不相关、长期方差等于短期方差，$G_T$ 仍是 $\chi^2$ 型变量，期望为零但偏度为正，所以趋势跟踪者天然“输的次数多于赢的次数”，胜率低于 $50\%$ 是结构，不是缺陷。

## 2. 多尺度方差与 signature plot

多尺度方差由自相关函数唯一决定。设 $\left\langle D_uD_v\right\rangle=C(|u-v|)$、$\sigma^2(1)=\sigma^2$，则

$$\sigma^2(\tau) = \sigma^2 + \frac{2}{\tau}\sum_{u=1}^{\tau}(\tau-u)\,C(u)$$

正自相关 $C(u)>0$ 抬高长期方差、趋势获利；负自相关反之。这条式子与 [赫斯特指数与方差比检验](../../01-foundations/hurst-exponent-and-variance-ratio.md) 的多尺度方差标度律同源：方差比 $VR(q)=\sigma^2(q)/\sigma^2(1)$ 就是本式的归一化版本，$VR(q)>1$ 等价于 $\sigma^2(q)>\sigma^2(1)$。它同时是 [无模型方差互换复制](../options-volatility/vix-model-free-calculation.md) 的对偶命题：那边用一篮子虚值期权静态复制某一个 $\sigma^2(\tau)$，这边问 $\sigma^2(\tau)$ 随 $\tau$ 怎么走。

## 3. 三条路径的数值核验

取 $\lambda=1$、$S_0=100$、$T=10$，把逐日循环 $\Pi_{t-1}D_t$ 的累加结果与闭式解对照，两者在机器精度内完全一致：

| 路径 | 每日变化 | 终点 | 长期方差项 | 短期方差项 | 累计盈亏 |
|---|---|---|---|---|---|
| 单日跳空暴跌 | 第 1 日 -10，其余 0 | 90 | 100 | 100 | 0 |
| 持续十日阴跌 | 每日 -1 | 90 | 100 | 10 | +45 |
| 震荡来回打脸 | 交替 -1 / +1，起点为 -1 | 100 | 0 | 10 | -5 |

第一行是全部要点：**单日跳空式崩盘，趋势一分钱都赚不到**。因为 $\Pi_0=0$，崩盘发生在建仓之前；崩完之后信号才变成 -10 并翻空，而价格已经不再变动。期权组合则因为买入价在崩盘前就锁定而大赚——这个不对称是趋势与期权最本质的差别，不是参数问题。

第二行说明危机 Alpha 为什么看起来那么可靠：同样 10% 的跌幅摊到十天就是 45 点利润，等于用 10 单位的短期已实现方差换到了 100 单位的长期方差。

第三行是震荡的代价：长期方差为 0，趋势仍要按短期方差付费，-5 就是这 10 天 10 单位已实现方差的半价。震荡越剧烈（$\sum_t D_t^2$ 越大）亏得越多，且与价格是否回到原点无关。

```python
lam, S0 = 1.0, 100.0

def pnl(D):
    S, g = S0, 0.0
    for d in D:                      # 第 t 天用第 t-1 天收盘的仓位
        g += lam * (S - S0) * d      # G_t = Pi_{t-1} * D_t
        S += d
    return g, 0.5 * lam * ((S - S0) ** 2 - sum(d * d for d in D))

pnl([-10.0] + [0.0] * 9)                  # (0.0, 0.0)
pnl([-1.0] * 10)                          # (45.0, 45.0)
pnl([(-1.0) ** t for t in range(1, 11)])  # (-5.0, -5.0)
```

## 4. 与期权组合对照：趋势 = 裸宽跨式条带减对冲后组合

取行权价铺满全档、等权买入的**裸宽跨式条带**（naked strangle strip，按[跨式与宽跨式期权组合](../options-volatility/options-straddle-and-strangle.md)口径区分：跨式 = Straddle，宽跨式 = Strangle），到期盈亏为

$$G^{\text{naked}}_T = \frac{1}{2}\left[\left(S_T-S_0\right)^2 - T\bar\sigma^2_{0,T}\right]$$

因为 $\int_0^{S_0}(K-S_T)^+dK + \int_{S_0}^{\infty}(S_T-K)^+dK = \frac{1}{2}(S_T-S_0)^2$，而两份积分之和的期初价格正是 $\frac{T}{2}\bar\sigma^2_{0,T}$。它收长期已实现方差，付一笔期初就锁死的隐含方差。

这份组合要保持 Delta 中性，就得随价格动态对冲到 $S_t$：涨了卖出、跌了买入，卖出量恰为 $S_t-S_0$——这正是趋势模型的镜像。该对冲腿的累计盈亏为

$$G^{\text{hedge}}_T = \frac{1}{2}\sum_{t=1}^{T}D_t^2 - \frac{1}{2}\left(S_T-S_0\right)^2$$

两者相加得到对冲后宽跨式组合 $G^{\text{hedged-strangle}}_T := G^{\text{naked}}_T + G^{\text{hedge}}_T$，给出与方差互换同形的结果，但这一步是精确的、不依赖 Black-Scholes：

$$G^{\text{hedged-strangle}}_T = G^{\text{naked}}_T + G^{\text{hedge}}_T = \frac{1}{2}\sum_{t=1}^{T}D_t^2 - \frac{T}{2}\bar\sigma^2_{0,T}$$

把裸宽跨式条带减去对冲后组合，隐含方差项直接抵消：

$$G^{\text{naked}}_T - G^{\text{hedged-strangle}}_T = -G^{\text{hedge}}_T = \frac{1}{2}\left[\left(S_T-S_0\right)^2-\sum_{t=1}^{T}D_t^2\right] = G_T\Big|_{\lambda=1}$$

**趋势跟踪 = 裸宽跨式条带减对冲后宽跨式组合**。它和宽跨式吃的是同一块长期方差，区别只在用什么付账：期权组合付期初锁定的隐含方差，趋势付自融资的短期已实现方差。三条推论：

1. 长波动率组合除 2008 外过去二十年持续亏钱，而趋势长期赚钱，说明隐含方差系统性高于短期已实现方差——趋势是更便宜的对冲，不是更好的对冲。
2. 单日冲击主导全程时，裸宽跨式因买入价固定而赚钱，趋势 PnL 约为 0（第 3 节第一行）。对冲质量上期权组合严格占优，这与其价格更贵并不矛盾。
3. 再平衡频率决定你收哪一档方差：五分钟再平衡收五分钟已实现方差，日频收日频；期权价格却始终由期初隐含波动率决定。频率是这条链上最容易被忽略的隐藏参数。

## 5. CTA 指数层面的凸性：可测、但被分散化削弱

Dao et al. (2017) 用最朴素的做法检验上述机制能否解释整个行业：等风险权重、每个合约一条 $\tau=180$ 交易日（约 6 个月）的单 EMA 未饱和趋势信号，标的取四大板块最流动的期货合约，样本 2000 年 1 月至 2015 年 10 月，成本假设为 2% 固定交易成本加 1% 管理费 / 20% 业绩报酬，无风险利率取 3–6 月美国国库券指数。相关性对 $\tau$ 在 180 附近有宽峰，峰值**超过 80%**，且复现器的夏普与 SG CTA 指数接近。

凸性本身必须按趋势的时间尺度去测，否则会被时间聚合抹平：

| 测量口径 | 具体做法 | 二次拟合 $R^2$ |
|---|---|---|
| 月度原始散点 | SG CTA 与 BTOP 50 的月度收益对 S&P 500 月度收益 | 0.02 |
| 约 90 日聚合 | $\tau'L_{\tau'}[G^{CTA}]$ 对 S&P 500 的 180 日趋势信号 | 0.18 |

从 0.02 到 0.18 不是换了数据，只是换了平均窗口：单资产的凸性在 $\tau$ 尺度上是一条抛物线 $\left\langle G\mid z\right\rangle=\frac{\lambda\tau}{2}(z^2-1)$（$z$ 为标准化趋势信号，原文记作 $T$，与天数同名但含义不同），在日频或月频上被噪声与聚合压得看不见。剩下的 $R^2$ 缺口有结构性解释——趋势跑在一篮子合约上，参照物只有 S&P 500 一个。**分散化会削掉凸性**：单资产的抛物线在组合层面被平均成更平的一条。

对多头组合的对冲价值仍有严格下界。取等风险多头组合 $G^{RP}_t=\sum_k\omega_kR_{k,t}$（与 J.P. Morgan 风险平价指数——17 只日频报告的风险平价基金——相关性 89%），记 $T^{RP}=\sqrt{\tau}L_\tau[G^{RP}]$，则

$$G \mid T^{RP} \ \ge\ \Upsilon(\tau)\left[\left(T^{RP}\right)^2-1\right], \qquad \Upsilon(\tau)=\frac{\lambda\tau\tau'}{\tau-1}$$

即趋势复现器的盈亏不低于“把同一条趋势直接跑在风险平价组合上”的期望值。这是把 CTA 当作风险平价组合尾部保险的定量依据，而不是“股灾时 CTA 会涨”这类叙事。

## 6. Fung-Hsieh 的期权式因子：PTFS

Fung & Hsieh (2001) 给趋势跟踪的非线性凸收益提供了一个可回归的期权式载体：原始趋势跟踪策略（Primitive Trend-Following Strategy，PTFS）。它以**回望跨式**（lookback straddle：回望看涨按区间最低价买入、回望看跌按区间最高价卖出）作为资产基准风格（Asset-Based Style，ABS）因子，把 CTA 收益中线性股债因子解释不了的非线性部分单独剥离出来。需要注意收益形状的区别：单个回望跨式对区间极差呈**分段线性 V 型**（对应仓位封顶的符号趋势模型），而第 4 节的**抛物线（二次）收益**对应无穷档宽跨式条带与未封顶线性趋势。

本卡只采用其框架判断：**趋势的非线性凸收益需要一个期权式因子来度量，线性因子模型在结构上就会漏掉它**。具体回归系数与样本区间不在本卡的引用范围内。

## 7. 两百年独立证据与信号饱和

Lempérière et al. (2014) 提出第二重检验：这条收益是否真的长期存在。信号取 $s_n(t)=\left[p(t-1)-\mathrm{EMA}_n\{p\}(t-1)\right]/\sigma_n(t-1)$，$\sigma_n$ 为月度绝对价格变化的指数移动平均，基准 $n=5$ 月，PnL 按 $\mathrm{sign}(s_n)/\sigma_n$ 下注。

| 样本 | 序列 | 夏普 | $t$ | 去漂移 $t^*$ |
|---|---|---|---|---|
| 1960–2013 | 27 个期货（7 商品 + 7 十年期国债 + 7 股指 + 6 外汇） | 0.78（Table 1；Fig. 1 报 0.8） | 5.7（Table 1；Fig. 1 报 5.9） | 5.0 |
| 1800–2013 | 现货序列（商品与股指回溯至 1800，债券自 1918） | 0.72 | 10.5 | 9.8 |

- **不是股票 beta 的伪装**：趋势 PnL 与 long-only 仅 +15% 相关，去漂移只把 Fig. 1 报告的 $t$ 从 5.9 降到 5.0。
- **板块与年代不掉链**：商品 / 外汇 / 债券 / 股指的夏普分别为 0.80 / 0.57 / 0.49 / 0.41，去漂移 $t^*$ 为 5.0 / 3.4 / 1.6 / 2.1，全为正（股指 $t^*=2.1$ 在 $5\%$ 双边水平仍显著，仅债券 $t^*=1.6$ 略低于 $5\%$ 显著门槛）。四个 50 年分块（1800–1850 / 1850–1900 / 1900–1950 / 1950 后）夏普 0.60 / 0.57 / 0.81 / 0.99 全为正。
- **现货代理的成色**：1982 年起现货与期货的趋势 PnL 相关性 91%，商品分项仅 65%，因为现货序列不含展期收益而商品 carry 最波动。

信号饱和是本卡第二个可操作结论。把下月价格变化对 $s_n$ 回归，线性拟合斜率 $b=0.038\pm0.002$（截距 $a=0.018\pm0.003$）；三次拟合的 $s_n^3$ 系数显著为负（暗示大信号处强烈均值回归，作者指出这一反转推断可疑）；改用双曲正切 $\Delta(t)=a+b\,s^*\tanh(s_n/s^*)+\xi(t)$ 拟合后同时优于线性与三次——此处 $b\approx 0.075$ 为小信号斜率、$s^*\approx 0.89$（饱和平台幅度 $\approx b s^*\approx 0.067$），且 $n$ 从 2.5 月变到 10 月时参数几乎不变。

工程含义：**价格偏离均线超过约 $0.89$ 倍 $\sigma_n$（即 $|s_n|>0.89$）后，边际预测力趋于平台饱和而非线性放大**。把 $|s_n|=3$ 当 $|s_n|=1$ 的三倍去下注，是在为一个不存在的线性外推付风险预算——这正是 [Carver Forecast 封顶](../../05-risk-portfolio/carver-forecast-scaling-and-idm.md) 与 [TSMOM 截断](time-series-momentum.md) 的实证理由。作者提出的一种可能解释是：价格明显偏离后基本面交易者开始进场，从而抵消趋势追随者的进一步推升（但表现为预测力**拉平饱和**，而非必然反转）。

## 8. 回撤时长：$1/S^2$ 律

夏普为 $S$ 的策略，回撤的典型持续时间约为 $1/S^2$ 年。$S=0.7$ 对应约 2 年，4 年横盘并不异常。原文据此否定了“长趋势已被拥挤交易消灭”的流行判断，并指出 CTA 只占市场成交量的几个百分点；同时也给出反方向的一条证据：3 日级别的短周期趋势自 1990 年代起持续衰减、2003 年后基本消失，而约 5 个月级别的长趋势没有统计显著的衰减。**短周期在消失、长周期在存活**，是本卡最需要持续跟踪的一条分叉。

## 9. 闭式夏普、成本最优跨度与白噪声偏度（Sepp & Lucic 2026）

Sepp & Lucic (2026, arXiv:2607.19497，**工作论文、未同行评审**；GitHub `ArturSepp/TrendFollowingSystems`, MIT，许可证仅自 v1.3.1.post1 起) 把趋势系统分为 European / American / TSMOM 三类，在 EWMA 权重下给出闭式矩与成本优化。以下为原文口径，数值仅用于说明量级：

- **EWMA 参数化**：平滑常数 $\nu=1-\frac{2}{\text{span}+1}$，方差保持权重 $\ell=\sqrt{\frac{1+\nu}{1-\nu}}$（span $=100$ 时 $\nu=99/101\approx0.9802$、$\ell=10$）。
- **谱摘要量**：$\Psi_\nu=\sum_{m\ge1}\nu^m\rho(m)$，$A_\nu=\frac{(1-\nu)\Psi_\nu}{\nu}$，$B_\nu=\frac{1-\nu}{1+\nu}(1+2\Psi_\nu)$。对 AR(1) 相关 $\rho(m)=\varphi^m$、$\varphi=0.05$、span $=100$：$\Psi_\nu\approx0.0515$、$A_\nu\approx0.00104$、$B_\nu\approx0.0110$。
- **毛夏普闭式 (5.12)**：

$$\text{SR}_{\text{gross}}=\frac{\sqrt{a}\,A_\nu+(\mu^z_{an})^2/\sqrt{a}}{\sqrt{B_\nu+A_\nu^2+\kappa K_\nu+(\mu^z_{an})^2/a\,(1+B_\nu+2A_\nu)}}$$

其中 $\mu^z_{an}$ 为年化漂移参数、$a$ 为年化尺度参数（算例取 $a=260$），$\kappa K_\nu$ 项按原文保留、本卡不展开。**净夏普 (5.13)** 在毛夏普基础上按单位波动率归一化换手成本 $c$ 扣除。
- **零漂移条件**：定义 Poisson 核加权谱质量参数 $\Phi_\nu$（核加权谱质量写作 $2\Phi_\nu-1$）；零漂移下要获得正盈利需满足 $2\Phi_\nu-1>1$（等价于 $\Phi_\nu>1$）。
- **白噪声（含漂移，首阶近似）**：以下为小 $\mu^z_{an}$、短 span 首阶近似：$\text{SR}\approx(\mu^z_{an})^2\sqrt{\text{span}/a}$，净夏普再减单位波动率归一化换手成本项（$c$ 定义见下条）：

$$\text{SR}_{\text{net}}\approx(\mu^z_{an})^2\sqrt{\frac{\text{span}}{a}}-2ac\sqrt{\frac{2}{\pi\,\text{span}}}$$

例如 $a=260$、span $=100$、$c=20\text{bp}$ 时首阶近似给出成本项约 0.083；若 $\mu^z_{an}=1$，毛夏普约 0.620、净夏普约 0.537。这两值是**首阶近似值，高估约 18%**。按精确闭式 (5.12)/(5.13) 复算（白噪声下 $A_\nu=0$、$B_\nu=1/\text{span}$）：**毛夏普 0.526、成本拖累 0.070、净夏普 0.456**。
- **AR(1) 与盈亏平衡成本**：$\text{SR}\approx2\varphi\sqrt{a/\text{span}}$；一阶近似置零得 $\varphi\sqrt{\pi/(2a)}\approx38.9\text{bp}$，而带 $1/(1-\varphi)$ 的 $c^*_\infty=\frac{\varphi}{1-\varphi}\sqrt{\frac{\pi}{2a}}\approx40.9\text{bp}$ 来自精确 AR(1) 闭式（Appendix C）。当 $\varphi=0.05$、$a=260$ 时原文报告 37–41bp；这里的现实常见 40–60bp 摩擦是**每单位波动率归一化换手成本** $c=k/\sigma_{\text{annual}}$（如股指名义 $6\text{bp}/16\%=37.5\text{bp}$、商品 $10\text{bp}/25\%=40\text{bp}$），不是同节下一段的名义 bp。$c^*_\infty$ 贴近/低于 40–60bp 区间下沿——AR(1) 趋势在这组参数下几乎没有安全边际。
- **ARFIMA 长记忆**：大成本下最优 span $\propto c^{1/(2d)}$，净/毛夏普趋近 $\frac{4d}{1+2d}$（$d$ 为 ARFIMA 记忆参数）。
- **白噪声聚合偏度 (D.2)**：

$$\varsigma(T)=\frac{6\nu\left[T(1-\nu^2)-(1-\nu^{2T})\right]}{(1-\nu^2)^{3/2}T^{3/2}}$$

$T=1$ 时为 0，$T\ge2$ 为正，峰值靠近 $\text{span}/2$。用 span $=100$ 验算：$T=55$ 得 2.354、$T=56$ 达峰 2.354，与原文“100 日 span 实证偏度中位 2.33（55 日）对闭式 2.35”一致；100bp 成本对偏度的影响小于 0.002。
- **84 个期货的费后实证（1959–2026，资产/时期名义成本如股指 34→11→6bp、商品 58→19→10bp，注意不同于上段的单位波动率归一化 $c$）**：1999-12-31 至 2026-07-10，扣除成本与 2%/20% 费用后夏普为 European 0.47、American 0.50、TSMOM 0.55，对比 SG Trend 0.47；原文 $p=0.96/0.82/0.62$ 为对 SG Trend 的 Ledoit–Wolf 差异检验（截至 2026-06-30），未拒绝不等于等价，且 SG Trend 含利息收入。European 与 American 相关性 95%，三者与 SG Trend 平均相关 80%；European 250/20 口径年化成本 1.7%，American 换手低约 50%。
- **样本内 ACF 归因（非样本外预测）**：原文的样本内 ACF 归因显示 European 合并相关 0.99/斜率 0.96、TSMOM 0.89/0.73、American 0.92/0.61（>1 月）；EWMA 滞后 1 自相关从 1990 年代约 0.04 降至 2010 年后约 0.01。**这些是样本内拟合归因，不能当作样本外预测或可交易信号。**

## 10. 正偏度依赖测量周期（Carver 2019 / Aspect 2026）

> **口径**：以下两条均为 practitioner / 机构研究（secondary）——Carver 为博客、Aspect 仅作说明——不是同行评审独立实证，不能把单数据集偏度值当普适常数。

- **Carver (2019-02-28, qoppac, secondary)**：约 40 个期货、EWMAC 2,8 至 64,256、5 年子期。**日度偏度中位**依次为 `2_8 -0.04`、`4_16 -0.07`、`8_32 -0.51`、`16_64 -0.73`、`32_128 -0.94`、`64_256 -0.82`；把测量周期从日→周→月→年拉长，偏度转为正：快规则在月度是甜蜜点，慢规则要到年度才显正偏。机制解释是慢规则持有期长、继承标的资产本身偏度（偏多负偏资产），快规则则因偏度均值回归而反向。3 个月日度偏度可预测未来 3 个月年化夏普：负偏组 +0.33 对正偏组 -0.016（$p=0.01$）。回撤算例（SR 0.5、25% 波动、10% 最坏回撤）：零偏 9.3%、+1 偏 11%、-2 偏 3.7%；成本主要左移均值、对偏度影响小。
- **Aspect Capital (2026-11-11, secondary)**：偏度随测量窗口拉长而上升；日度收益看不到正偏，只有测量窗口与策略反应时间相当或更长时才显强正偏；股票等传统资产历史负偏；前景理论可解释持有体验。原文正文未给出 Figure 3 的具体偏度数值，本卡不编造。

**与凸性/偏度机制的衔接**：第 1 节的方差差恒等式说明累计趋势盈亏 $G_T$ 在同尺度上天然正偏；但日度收益继承标的偏度、快慢规则的反应时间不同，所以“正偏度”必须绑定测量周期来谈。同一策略在日度看是负偏、在月度/年度看可能正偏；拿日度偏度否定趋势凸性，或拿组合分散后的单滤波偏度当普适常数，都是口径错误。Sepp & Lucic (2026) 另给出偏度的理论值与实证值：白噪声闭式下 LS(250,20) 的偏度 1.7 低于单滤波的 2.3；实证口径下则是 2000 年后 0.5 对全历史 1.8。

## 失效方式与反面证据

1. **单日跳空与隔夜跳变是结构性盲区**：$\Pi_0=0$ 加“必须在 $t-1$ 日收盘前建仓”这两件事决定趋势吃不到建仓前的冲击。原文措辞值得抄下来：期待一个 6–9 个月趋势、周频再平衡的系统去对冲只持续几天的崩盘，是错的。
2. **再平衡频率是隐藏死穴**：$\tau$ 日趋势每隔 $n$ 日实施时，短于 $n$ 日的振荡对它完全不可见；频率既决定交易成本，也决定你收哪一档已实现方差。
3. **震荡期按短期方差持续付费**：$C(u)<0$ 使 $\sigma^2(\tau)<\sigma^2(1)$，期望为负；第 3 节第三行就是最小可复现例子，亏损幅度与 $\sum_t D_t^2$ 同阶。
4. **组合分散化会削掉凸性**：单资产的抛物线在 CTA 指数层面只剩 $R^2=0.18$。拿单资产回测出的凸性去承诺组合层的危机保护，是量级错误。
5. **正偏度不等于正期望**：即使收益完全不相关，$G_T$ 依然正偏、期望为零——“多数月份小亏、少数月份大赚”本身不构成优势，必须叠加长期方差高于短期方差这个条件。
6. **成本与样本口径**：1960 年起的期货部分是名义 PnL，不含任何交易成本；1960 年前的现货序列不含展期收益与融资成本，因此 1800–1950 的夏普不能当可交易净收益读。
7. **样本截止与外推边界**：CTA 复现（$>80\%$ 相关性、$R^2=0.18$）止于 2015 年 10 月，复现器不含展期择时、执行 alpha 与另类市场；不得把这些结论外推为当前的实盘 CTA 夏普。
8. **短周期趋势的结构性消失**：Lempérière et al. (2014) 记录 3 日级别短周期期货趋势自 1990 年代起持续衰减、2003 年后基本消失，不能把数月尺度的两百年稳健性直接外推到超短周期趋势策略。
9. **闭式夏普的样本内归因与成本阈值不可外推**：Sepp & Lucic (2026) 为工作论文，其 ACF 归因 0.99/0.96 等是样本内拟合，不是样本外预测；AR(1) 盈亏平衡成本约 41bp 按每单位波动率归一化换手成本 $c=k/\sigma_{\text{annual}}$ 计，贴近/低于现实常见的 40–60bp 区间下沿（不能把 37–41bp 与名义成本 bp 直接比较，也不能当普适成本阈值）；84 个流动期货的费后夏普也不能外推到所有市场。
10. **正偏度不是日度属性**：Carver (2019) 显示偏度随测量周期由负转正；Aspect (2026) 仅指出日度看不到正偏、测量窗口与策略反应时间相当或更长时才显强正偏。只引用日度偏度会误判趋势凸性；二者分别为博客与机构说明，均非同行评审，具体偏度值不能当普适常数。

## 关联卡片

- [短周期 CTA、STTI 与反趋势策略谱系](short-term-cta-stti-and-counter-trend.md)
- [CTA 组合层动态相关性、有效独立押注数（ENB）与趋势速度配置边界](../../05-risk-portfolio/cta-dynamic-correlation-enb-and-speed-allocation.md)
- [管理期货 CTA 基金层架构：多资产 × 多速度趋势集成、波动率目标、危机 Alpha 与 Carry+趋势互补](managed-futures-cta-architecture.md)
- [CTA 流派分岔：纯价格趋势 vs 多策略另类市场](cta-schools-pure-trend-vs-diversified-and-alternative-markets.md)
- [时间序列动量（TSMOM / 跨资产趋势跟踪）](time-series-momentum.md)
- [趋势信号等价性与 Trend Signature Plot：线性滤波的同一张脸](trend-signal-equivalence-and-signature-plots.md)
- [Rob Carver 信号标准化、封顶与 FDM/IDM 框架](../../05-risk-portfolio/carver-forecast-scaling-and-idm.md)
- [赫斯特指数、方差比检验与趋势/均值回归体制判别](../../01-foundations/hurst-exponent-and-variance-ratio.md)
- [CBOE 无模型 VIX 计算与方差互换复制](../options-volatility/vix-model-free-calculation.md)
- [跨式与宽跨式期权组合](../options-volatility/options-straddle-and-strangle.md)
- [风险平价（Risk Parity / Equal Risk Contribution）](risk-parity.md)
- [波动率管理组合](volatility-targeting.md)
- [趋势跟踪与期权伽马/凸性对照](../options-volatility/trend-following-vs-options-gamma-convexity.md)
- [加密反向杠杆、Carver 混合波动率与双滤波换手偏差](../../09-indicators-factors/crypto-inverse-leverage-mixed-vol-and-kase-devstop.md)
