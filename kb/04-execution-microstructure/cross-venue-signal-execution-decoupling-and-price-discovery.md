---
id: exec-cross-venue-signal-execution-decoupling-and-price-discovery
title: "信号所与执行所分离：跨所价格发现（IS/CS）、瞬时基差跳脱与解耦净滑点"
domain: 04-execution-microstructure
subdomain: execution
kind: concept
markets: [crypto-perp, crypto-spot, equities, futures]
tags: [price-discovery, information-share, component-share, cross-venue, execution, basis, slippage]
evidence: peer-reviewed
sources:
  - "Hasbrouck, J. (1995), One Security, Many Markets: Determining the Contributions to Price Discovery, The Journal of Finance, 50(4), 1175–1199"
  - "Gonzalo, J. & Granger, C. (1995), Estimation of Common Long-Memory Components in Cointegrated Systems, Journal of Business & Economic Statistics, 13(1), 27–35"
  - "Yan, B. & Zivot, E. (2010), A structural analysis of price discovery measures, Journal of Financial Markets, 13(1), 1–19"
  - "Makarov, I. & Schoar, A. (2020), Trading and arbitrage in cryptocurrency markets, Journal of Financial Economics, 135(2), 293–319"
  - "Alexander, C. & Heck, D. F. (2020), Price discovery in Bitcoin: The impact of unregulated markets, Journal of Financial Stability, 50, 100776"
updated: 2026-12-20
summary: "跨所价格发现由 IS/CS 与订单流共同成分度量；主所出信号、副所执行时，净损益须以信号所滞后漂移校正基差并扣滑点与资金费，不能把副所旧报价当成交基准。"
---

# 信号所与执行所分离：跨所价格发现（IS/CS）、瞬时基差跳脱与解耦净滑点

> **核心判断**：“在价格发现最强的场所算信号，在费率最低的场所执行”并非免费套利。信号所与执行所的时间差会把主所新息转化为副所报价撤单、基差收敛与吃单劣价；基差项必须相对信号所 $t_0$ 成交价与 $t_0\to t_1$ 滞后漂移 $\Delta p^A_{(t_0,t_1]}$ 核算，而非拿副所 $t_0$ 陈旧报价作基准。只有把费率差、校正后的基差项、滑点差与资金费差放进同一个期望净损益方程，才能判断解耦是否真的省钱。


## 1. 跨所价格发现计量骨架：VECM、CS 与 IS

同一资产在多个场所交易时，若价格存在稳定协整关系，可用二元向量误差修正模型（VECM）刻画：

$$\Delta p_t = \alpha \beta^\top p_{t-1} + \sum_{k=1}^{K}\Gamma_k \Delta p_{t-k} + \epsilon_t,\qquad \alpha=(\alpha_1,\alpha_2)^\top,\ \beta=(1,-1)^\top .$$

其中 $z_{t-1}=p_{1,t-1}-p_{2,t-1}$ 是跨所价差，$\alpha_i$ 度量场所 $i$ 向长期均衡修正的速度。Gonzalo & Granger (1995, *JBES* 13(1):27–35) 的共同长记忆成分分解给出二元 Component Share（CS）：在 $\alpha_2-\alpha_1>0$ 的常规误差修正符号下，

$$\text{CS}_1=\frac{\alpha_2}{\alpha_2-\alpha_1},\qquad \text{CS}_2=\frac{-\alpha_1}{\alpha_2-\alpha_1},\qquad \text{CS}_1+\text{CS}_2=1.$$

若 $\alpha_i=0$，该场所不对价差做修正，因而 $\text{CS}_i=1$。CS 刻画的是共同有效价格中由哪个场所的持久冲击驱动，仅适用于存在稳定协整关系的同质资产；协整断裂时 CS 无定义。

Hasbrouck (1995, *JF* 50(4):1175–1199) 基于 VECM 与共同隐含有效价格定义 Information Share（IS）。设新息协方差 $\Sigma=FF^\top$ 为 Cholesky 分解，$\boldsymbol{\psi}$ 为长期共同因子载荷向量（满足 $\boldsymbol{\psi}^\top\boldsymbol{\alpha}=0$ 与归一化 $\boldsymbol{\psi}^\top\mathbf{1}=1$），则场所 $i$ 的 IS 为：

$$\text{IS}_i=\frac{\big([\boldsymbol{\psi}^\top F]_i\big)^2}{\boldsymbol{\psi}^\top\Sigma\boldsymbol{\psi}}.$$

Hasbrouck 用道指 30 只成分股的 NYSE 与区域市场数据得到 NYSE 的中位数信息份额为 `92.7%`；该数字属于 Hasbrouck (1995) 样本的美股市场结构，不能外推为 2020s 加密场所排名。由于 Cholesky 分解依赖变量排序，重排场所顺序会给出每个场所 IS 的上界与下界；当同期残差相关较高时，一个市场的上界可高于另一市场的下界，单次排序下的点估计不足以证明主导权。

Yan & Zivot (2010, *JFM* 13(1):1–19) 的结构性分析进一步指出：IS 仅反映一期即时响应，高频估计易受暂时摩擦扭曲；IS 与 CS 都混有相对规避噪声/流动性冲击的成分，但只有 IS 直接刻画相对信息含量。因此两者应联用而不是互相替代：CS 高说明持久修正权重集中，IS 高说明新息方差贡献集中，联用才能区分“信息领先”与“流动性/噪声扰动”。

| 指标 | 回答的问题 | 主要盲区 | 使用边界 |
| :--- | :--- | :--- | :--- |
| **CS** | 共同有效价格由哪个场所的持久成分主导 | 不直接度量新息方差占比 | 依赖稳定协整与误差修正符号约定 |
| **IS** | 各场所新息对共同有效价格方差贡献多少 | 受 Cholesky 排序与高频暂时摩擦影响 | 必须报告上下界，不能只报单次点估计 |
| **IS + CS 联用** | 区分信息冲击与流动性/噪声冲击 | 仍需高频数据质量与协整检验 | 跨市场、跨时期不可静态沿用 |


## 2. 加密跨所价格发现实证与演化边界

Makarov & Schoar (2020, *JFE* 135(2):293–319) 研究跨国、跨所加密套利价差，发现套利价差反复出现且受资本管制约束；把带符号订单流分解为共同成分与各所特质成分后，共同成分按日频口径解释约 `80%` 的比特币收益（高频 5 分钟/小时频约 `50%`），各所特质订单流解释跨所套利价差。该样本以 2017–2018 年现货跨法币溢价为主，不能直接外推到 2020s 稳定币永续的常态基差幅度。

Alexander & Heck (2020, *JFS* 50:100776) 用分钟级多维模型覆盖比特币现货与衍生品，发现样本期内未受监管的离岸交易所（Huobi、OKEx、BitMEX）永续与期货是价格发现最强工具，受监管的 CME 期货与美国现货价格跟随而非领先离岸市场。论文成稿于 2020 年 4 月（聚焦 Huobi/OKEx/BitMEX 等离岸衍生品，样本不含 BTC 现货 ETF 时代）；BTC ETF 后时代的市场结构不能静态沿用该排序。对执行者的含义是：**价格发现场所与最优成交场所可以分离，但分离会产生可度量的基差时序风险**。


## 3. 信号所与执行所分离：期望净损益分解与事件时序

设方向 $d_{t_0}\in\{+1,-1\}$（买入 $+1$、卖出 $-1$），信号所 $A$ 为定价基准、执行所 $B$ 为成交场所。定义以信号所 $t_0$ 价格为基准的执行所折价基差与信号所滞后漂移（单位 bps）：

$$b_t^{\text{exec}}\equiv \frac{P_t^A-P_t^B}{P_{t_0}^A}\times 10^4,\qquad \Delta p^A_{(t_0,t_1]}\equiv \frac{P_{t_1}^A-P_{t_0}^A}{P_{t_0}^A}\times 10^4 .$$

在 $t_0$ 依据 $A$ 发出信号、在 $t_1$ 于 $B$ 成交，持有至退出的期望净损益差（$B$ 相对 $A$，bps）为：

$$\Delta R_{B-A}=(c_{\text{fee}}^A-c_{\text{fee}}^B)+d_{t_0}\!\left(b^{\text{exec}}_{t_1}-\Delta p^A_{(t_0,t_1]}\right)-(\text{Slip}_B-\text{Slip}_A)-\sum_\tau d_{t_0}(f_\tau^B-f_\tau^A).$$

上式默认退出时基差回归至 0；若退出时仍保留基差 $b^{\text{exec}}_{t_{\text{exit}}}$，再补一项 $-d_{t_0}b^{\text{exec}}_{t_{\text{exit}}}$。它等价于 $+d_{t_0}b^{\text{exec}}_{t_0}-d_{t_0}\Delta p^B_{(t_0,t_1]}$（其中 $\Delta p^B_{(t_0,t_1]}=(P_{t_1}^B-P_{t_0}^B)/P_{t_0}^A\times 10^4$）；旧式 $-d_{t_0}(b_{t_0}^{\text{exec}}-b_{t_1}^{\text{exec}})$ 实际比较的是「$t_1$ 在 $B$ 成交 vs $t_0$ 在 $B$ 陈旧盘口成交」，而非相对 $A$ 在 $t_0$ 成交。

- $c_{\text{fee}}^A-c_{\text{fee}}^B$：执行所相对信号所的费率节省；$c_{\text{fee}}$ 为正成本口径。
- $+d_{t_0}(b^{\text{exec}}_{t_1}-\Delta p^A_{(t_0,t_1]})$：相对信号所 $t_0$ 成交价的基差收敛与信号所滞后漂移项。以买入 $d=+1$ 为例：若 $A$ 横盘（$\Delta p^A=0$）而 $B$ 在 $t_1$ 追平（$b^{\text{exec}}_{t_1}=0$），该项为 `0`；只有 $A$ 在 $t_0\to t_1$ 继续上行（$\Delta p^A>0$）且幅度超过 $t_1$ 时 $B$ 相对 $A$ 的折价（$b^{\text{exec}}_{t_1}>0$）时，才形成显著逆向拖累；若 $B$ 在 $t_1$ 出现相对 $A$ 的顺向溢价（$b^{\text{exec}}_{t_1}<0$）则拖累更大，反之折价足够大时该项可转正。
- $-(\text{Slip}_B-\text{Slip}_A)$：执行所相对信号所的额外滑点；$\text{Slip}$ 以不利成交为正。
- $-\sum_\tau d_{t_0}(f_\tau^B-f_\tau^A)$：持有期内各结算时点资金费差；$f_\tau$ 为多头支付的单期费率，空头方向自动反向。

事件时序必须按真实撮合顺序追踪：**主所 $A$ 突破/新息到达 → 副所 $B$ 做市商撤单或报价滞后 → 基差 $b_t^{\text{exec}}$ 收敛或跳脱 → 在 $B$ 吃单成交 → 信息扩散、基差回归**。把“信号所涨幅”和“执行所成交价”当作同一时刻价格，或把 $t_0$ 的 $B$ 陈旧报价当成可成交基准，都会系统性歪曲基差项。

```mermaid
sequenceDiagram
    participant A as 信号所 A
    participant B as 执行所 B
    participant M as 做市商 B
    A->>A: 新息到达并突破
    A->>M: 价格信号扩散
    M->>B: 撤单/抬价或压价
    B->>B: 基差 b_exec 顺向跳脱
    A->>B: 在 B 吃单成交于劣价
    B->>A: 信息扩散后基差回归
```

教学算例：信号所 $A$ 费率 `5.0 bps`、执行所 $B$ 费率 `2.5 bps`，名义节省 `2.5 bps`；$B$ 滑点 `3.0 bps`、$A$ 滑点 `1.0 bps`；持有两期，$f^B=1.0$ bps、$f^A=0.5$ bps。

- 情形①：$A$ 横盘（$\Delta p^A_{(t_0,t_1]}=0$）而 $B$ 在 $t_1$ 追平（$b^{\text{exec}}_{t_1}=0$）。买入方向 $d=+1$ 的基差项为 `0`，$\Delta R_{B-A}=2.5+0-2.0-1.0=-0.5$ bps；卖出方向 $d=-1$ 因资金费差反向，$\Delta R_{B-A}=2.5+0-2.0+1.0=+1.5$ bps。旧算例把 $b_{t_0}^{\text{exec}}=15$、$b_{t_1}^{\text{exec}}=0$ 代入旧式得到 `-15 bps` 基差项与 `-15.5 bps`，实际是回测按 $t_0$ 时刻 $B$ 陈旧报价成交的幻觉偏差。
- 情形②：$A$ 在 $t_0\to t_1$ 继续顺势上行 $\Delta p^A_{(t_0,t_1]}=+15$ bps，且 $B$ 在 $t_1$ 已追至 $b^{\text{exec}}_{t_1}=0$（若 $B$ 出现相对 $A$ 的顺向溢价则 $b^{\text{exec}}_{t_1}<0$、拖累更大），买入基差项 $=1\times(0-15)=-15$ bps，$\Delta R_{B-A}=2.5-15.0-2.0-1.0=-15.5$ bps。对称地，卖出方向若 $A$ 继续顺势下行 $\Delta p^A_{(t_0,t_1]}=-15$ bps、$b^{\text{exec}}_{t_1}=0$，则 $\Delta R_{B-A}=2.5-15.0-2.0+1.0=-13.5$ bps：省下的 `2.5 bps` 费率被信号所滞后漂移 `15 bps` 与滑点/资金费差吞噬。


## 4. Python 数值验算

```python
import math

def cs(alpha1, alpha2):
    return alpha2 / (alpha2 - alpha1), -alpha1 / (alpha2 - alpha1)

def chol2(S):
    l11 = math.sqrt(S[0][0])
    l21 = S[1][0] / l11
    l22 = math.sqrt(S[1][1] - l21 * l21)
    return [[l11, 0.0], [l21, l22]]

def is_bounds(w, rho, s1=1.0, s2=1.0):
    out = []
    for perm in ((0, 1), (1, 0)):
        ww = (w[perm[0]], w[perm[1]])
        S = [[s1*s1, rho*s1*s2], [rho*s1*s2, s2*s2]]
        if perm == (1, 0):
            S = [[S[1][1], S[1][0]], [S[0][1], S[0][0]]]
        F = chol2(S)
        psiF = (ww[0]*F[0][0] + ww[1]*F[1][0], ww[0]*F[0][1] + ww[1]*F[1][1])
        den = psiF[0]**2 + psiF[1]**2
        out.append((perm, (psiF[0]**2/den, psiF[1]**2/den)))
    return out

def delta_r(fee_a, fee_b, d, b1, dp_a, slip_b, slip_a, funding, b_exit=0.0):
    return ((fee_a - fee_b), d*(b1 - dp_a), -(slip_b - slip_a),
            -sum(d*(fb - fa) for fb, fa in funding), -d*b_exit)

cs1, cs2 = cs(-0.2, 0.1)
print("CS", round(cs1, 4), round(cs2, 4), "alpha1=0 ->", cs(0.0, 0.1)[0])
print("IS rho=0.6", is_bounds((cs1, cs2), 0.6))
print("IS rho=0", is_bounds((cs1, cs2), 0.0))
f = [(1.0, 0.5), (1.0, 0.5)]
print("case1 buy flat", delta_r(5.0, 2.5, 1, 0.0, 0.0, 3.0, 1.0, f),
      "sum", sum(delta_r(5.0, 2.5, 1, 0.0, 0.0, 3.0, 1.0, f)))
print("case1 sell flat", delta_r(5.0, 2.5, -1, 0.0, 0.0, 3.0, 1.0, f),
      "sum", sum(delta_r(5.0, 2.5, -1, 0.0, 0.0, 3.0, 1.0, f)))
print("case2 buy drift", delta_r(5.0, 2.5, 1, 0.0, 15.0, 3.0, 1.0, f),
      "sum", sum(delta_r(5.0, 2.5, 1, 0.0, 15.0, 3.0, 1.0, f)))
print("case2 sell drift", delta_r(5.0, 2.5, -1, 0.0, -15.0, 3.0, 1.0, f),
      "sum", sum(delta_r(5.0, 2.5, -1, 0.0, -15.0, 3.0, 1.0, f)))
```

输出校验：二元 CS 为 `(0.3333, 0.6667)`，$\alpha_1=0$ 时 `CS1=1.0`。$\rho=0.6$ 时排序 `(1,2)` 给出 `IS1=0.6541, IS2=0.3459`，排序 `(2,1)` 给出 `IS1=0.0865, IS2=0.9135`；故 `IS1` 上下界为 `[0.0865, 0.6541]`、`IS2` 为 `[0.3459, 0.9135]`，区间重叠，验证 Cholesky 排序边界；$\rho=0$ 时 IS 退化为 `(0.2000, 0.8000)`，与 CS 不相等，验证两者不能互相替代。情形①（$A$ 横盘、$B$ 追平）买入四项为 `+2.5, 0, -2.0, -1.0 bps`，合计 `-0.5 bps`；卖出因资金费差反向，合计 `+1.5 bps`。情形②（$A$ 继续上行 $\Delta p^A=+15$ bps、$b_1=0$）买入基差项 `-15.0 bps`，合计 `-15.5 bps`；对称卖出（$\Delta p^A=-15$ bps）合计 `-13.5 bps`，符号与方向约定一致。


## 5. 失效方式与边界

1. **把历史价格发现排名当永久结构**：Hasbrouck 的 `92.7%` 属于 Hasbrouck (1995) 样本的美股，Alexander & Heck 的离岸主导结论成稿于 2020 年 4 月、样本不含 BTC 现货 ETF 时代；监管、ETF 与场所迁移会改变 IS/CS 排序，实盘应按当前滚动窗口重估。
2. **只报单次 Cholesky 排序的 IS 点估计**：高同期相关时上下界很宽甚至重叠，单点估计会把“无法区分主导权”误报成“某所领先”。
3. **混淆 IS 与 CS**：两者都含噪声/流动性冲击成分，仅 IS 直接度量相对信息含量；只看 CS 会把“修正速度慢”误当成“信息领先”。
4. **用信号所滑点代替执行所滑点**：信号所若仅作定价参考、无法按同等规模成交，$\text{Slip}_A$ 不可观测，必须用可成交影子组合或直接放弃该对比口径。
5. **误用旧式基差项并低估资金费差**：把 $t_1$ 在 $B$ 的成交与 $t_0$ 在 $B$ 的陈旧盘口比较（旧式 $-d(b_0-b_1)$），会把回测按 $t_0$ 旧价成交的幻觉当成真实收益，或把 $A$ 横盘、$B$ 追平的正常收敛误判成 `15 bps` 损失。正确做法是按 $+d_{t_0}(b^{\text{exec}}_{t_1}-\Delta p^A_{(t_0,t_1]})$ 核算并叠加资金费差结算窗口；事件时序上副所做市商先撤单、基差先收敛/跳脱再成交。
6. **协整断裂与资产异质性**：跨所需要稳定协整关系；若执行所出现脱锚、提币暂停或抵押品折价变化，CS 无定义，基差项也不再均值回归，应切换为场所信用风险处置。

## 关联卡片

- [被动追价执行微结构与 Maker-to-Taker 最优切换：非成交机会成本、脉冲控制与队列竞态](limit-chasing-and-maker-to-taker-optimal-switching.md)
- [跨市场领先-滞后（Lead-Lag）套利与防御：价格发现层级、延迟悬崖与毒流博弈](../02-strategies/market-microstructure/cross-venue-lead-lag-arbitrage.md)
- [跨场所智能订单路由（SOR）：费率修正合并簿、延迟均衡化与抵押品影子成本路由](multi-venue-sor-latency-equalization-and-collateral-routing.md)
- [永续合约标记价触发止损的双刃剑：EMA 滞后穿仓、指数成分钳位与触发源切换](perp-mark-price-stop-loss-lag-overshoot-and-trigger-selection.md)
- [单笔极值主导收益的统计审计：区分真实右尾结构与单笔运气过拟合](../03-backtesting-validation/outlier-dominated-returns-and-right-tail-verification.md)
- [中低频策略容量上限估算：平方根冲击律、净夏普衰减曲线与最薄腿瓶颈](../06-research-systems/strategy-capacity-ceiling-and-sqrt-impact-decay.md)
- [VAR / BVAR 与 Granger 因果：伴随矩阵稳定性、Toda–Yamamoto、Cholesky 脉冲响应、Minnesota 先验与价格发现](../01-foundations/vector-autoregression-granger-and-bvar.md)：本卡仅取其中 VECM / Cholesky 脉冲响应推导 IS/CS，完整 VAR 稳定性、Granger 与 BVAR 见该卡。
