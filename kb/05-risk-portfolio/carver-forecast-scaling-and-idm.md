---
id: risk-carver-forecast-scaling-and-idm
title: "Rob Carver 信号标准化、封顶与分散乘数 FDM/IDM 框架"
domain: 05-risk-portfolio
subdomain: position-sizing
kind: concept
markets: [futures, multi-asset, crypto-perp, equities]
tags: [carver, forecast-scaling, idm, fdm, volatility-targeting, sizing]
evidence: practitioner
sources:
  - "Robert Carver (2015), Systematic Trading & Leveraged Trading"
  - "pst-group/pysystemtrade (GPL-3.0)"
  - "Lempérière, Y., Deremble, C., Seager, P., Potters, M. & Bouchaud, J.-P. (2014). *Two Centuries of Trend Following.* Journal of Investment Strategies, 3(3), 41-61 (arXiv:1404.3274)."
updated: 2026-12-11
summary: "Carver 框架将任意策略信号统一标准化为均值绝对值 10、上限 ±20 的 Forecast，再通过 FDM 与 IDM 把分散化红利精确转化为风险预算乘数。"
---

# Rob Carver 信号标准化、封顶与分散乘数 FDM/IDM 框架

> **核心判断**：多策略、多品种组合最容易犯的错误是“信号量纲混杂”与“分散后未同步放大杠杆导致风险利用率过低”；Rob Carver 在 PySystemTrade 中建立的 **Forecast 标准化（均值 10 / 封顶 20）+ FDM/IDM 分散乘数**体系，实现了策略信号与品种仓位的彻底解耦。

---

## 1. 信号标准化（Forecast Scaling）与封顶（Capping）

不同策略输出的原始信号量纲完全不同（如均线差值是价格点数、Carry 是年化基差、RSI 是 0–100）。Carver 规定所有策略输出必须先标准化为 **Forecast**：

1. **均值绝对值标准化**：
   $$\text{Forecast}_t = \text{RawSignal}_t \times \text{Scalar}, \quad \mathbb{E}[|\text{Forecast}|] \approx 10$$
   - $+10$ 代表“标准强度的做多信号”，$-10$ 代表“标准强度的做空信号”，$0$ 代表空仓。
   - **重要原则**：`Scalar` 应按策略族跨全品种池（Pooled）或用扩展窗口估计，避免针对单一品种过拟合。
2. **硬封顶（Capping at $\pm 20$）**：
   $$\text{Forecast}_{\text{capped}} = \text{clip}(\text{Forecast}, -20, +20)$$
   - 防止极端异常值（如暴涨暴跌时的巨额均线偏离）触发失控的满仓甚至爆仓杠杆。
   - **不仅是防爆仓，而是预测力本身会饱和**：Lempérière et al. (2014) 在 1960–2013 年的 27 个期货合约上把下月价格变化对趋势信号 $s_n$ 做回归，线性拟合斜率 $b=0.038\pm0.002$，但三次拟合的 $s_n^3$ 系数显著为负；改用 $\Delta(t)=a+b\,s^*\tanh(s_n/s^*)+\xi(t)$ 拟合后同时优于线性与三次（小信号斜率 $b\approx0.075$、$s^*\approx0.89$，饱和平台 $\approx b s^*\approx 0.067$），且回看期 $n$ 从 2.5 月变到 10 月时参数几乎不动。也就是说，价格偏离均线超过约 $0.89$ 倍 $\sigma_n$（即 $|s_n|>0.89$）后，边际预测力趋于饱和，超出部分加仓只是放大噪声。
   - **两套标度不可换算**：$s_n$ 是按 $\sigma_n$（月度绝对价格变化的 EMA）归一化的无量纲偏离（饱和点 $s^*\approx0.89$），而 Forecast 的标度由“均值绝对值 $=10$”这一人为归一化定义；两者之间不存在可直接换算的常数。能对齐的只有结论本身——封顶点应落在预测力饱和之后，而不是把封顶当成纯粹的爆仓保险。完整推导与 200 年证据见 [趋势凸性卡](../02-strategies/multi-asset/trend-following-convexity-variance-and-signal-saturation.md)。

---

## 2. 组合加权与预测分散乘数（FDM）

假设单品种上运行 $M$ 个交易规则，规则权重为 $w_1, \dots, w_M$（$\sum w_i = 1$），相关矩阵为 $\rho_f$。若直接加权求和，由于信号之间不完全相关，合并信号的绝对均值会小于 10（被“平均掉”了）。

因此需要乘以 **预测分散乘数（Forecast Diversification Multiplier, FDM）**：

$$\text{FDM} = \frac{1}{\sqrt{w^\top \rho_f w}} \ge 1$$

$$\text{CombinedForecast} = \text{clip}\left( \text{FDM} \times \sum_{i=1}^{M} w_i \cdot \text{Forecast}_i,\ -20,\ +20 \right)$$

- 若两策略完全不相关（$\rho=0$）且等权，则 $\text{FDM} = \sqrt{2} \approx 1.414$；
- 实盘中 Carver 建议将 FDM 封顶在 **2.5** 以内，防止相关性估计偏低导致过度杠杆。

---

## 3. 品种分散乘数（IDM）与最终头寸公式

同理，组合持有 $N$ 个品种，品种权重为 $v_1, \dots, v_N$（$\sum v_j = 1$），品种收益相关矩阵为 $\rho_r$。为使整个组合达到目标年化波动率 $\sigma_{\text{target}}$，需引入 **品种分散乘数（Instrument Diversification Multiplier, IDM）**：

$$\text{IDM} = \frac{1}{\sqrt{v^\top \rho_r v}} \ge 1$$

最终单个品种的目标合约手数（Subsystems Position $\times v_j \times \text{IDM}$）为：

$$\text{Position}_{j,t} = \frac{\text{Capital} \times \sigma_{\text{target}}}{\text{ContractValue}_j \times \sigma_{j,t}} \times \frac{\text{CombinedForecast}_{j,t}}{10} \times v_j \times \text{IDM}$$

其中 $\text{ContractValue}_j = \text{Price}_j \times \text{Multiplier}_j \times \text{FX}_j$，$\sigma_{j,t}$ 为品种近期年化波动率（通常用指数加权移动平均 EWMA 结合长期均值混合估计）。

---

## 4. 工程取舍与适用场景

- **彻底解耦**：信号研发者只需输出期望绝对值为 10 的时间序列，无需关心账户资金量、合约乘数或品种波动率；风控与仓位层统一由 $\sigma_{\text{target}}$、IDM 和手数取整接管。
- **动态平滑**：对相关性矩阵 $\rho_f, \rho_r$ 采用长窗口（如 1–3 年）低频更新，并对 IDM 设上限（如 2.5），避免短期相关性下降诱导组合在牛市尾部加满杠杆。
- **适用场景**：多品种期货 CTA、多币种永续合约趋势/套息组合、多子策略信号聚合。
- **相关性向单位阵收缩的轻量替代**：`tschm/TinyCTA` 不维护手工 IDM 表，而是用 EWMA 估计相关矩阵后按 `shrink` 向单位阵收缩（并对相关 / 波动率窗口施加 `corr ≥ vola` 约束），再把单位范数风险仓位除以 EWMA 波动率得到现金仓位。好处是 IDM 随样本自动更新、不会因手调表而过时；代价是分散化乘数随 `shrink` 增大趋近 1（系统性保守），且不区分同类与跨类品种。它是 IDM 公式 $1/\sqrt{v^\top \rho_r v}$ 的"在线估计"版，与[管理期货 CTA 基金层架构](../02-strategies/multi-asset/managed-futures-cta-architecture.md)的多层缩放思路一致。

---

## 5. 失效方式与局限边界

1. **危机时 IDM 反向失效**：IDM 假设历史相关性在未来维持；一旦发生流动性危机导致全市场相关性趋 1（真实 IDM 瞬间跌回 1.0），按历史 IDM=2.5 持仓的组合实际波动率会暴涨至目标的 2.5 倍。
2. **连续调仓带来高换手**：Forecast 随价格逐日波动，若直接按公式调仓会产生大量零碎手数交易；必须配合**调仓缓冲区（Buffering）** 使用。
3. **小资金离散化误差**：对于高面值期货合约（如股指期货），小账户无法精确表达 $0.3$ 手或 Forecast 从 10 变到 12 的微调。

---

## 关联卡片

- [PySystemTrade 架构评析：Rob Carver 模块化期货 CTA 研究到生产全链路](../06-research-systems/pysystemtrade-architecture.md)
- [趋势跟踪的凸性引擎：方差差恒等式、单日跳空盲区与信号饱和](../02-strategies/multi-asset/trend-following-convexity-variance-and-signal-saturation.md)
- [调仓缓冲区 No-Trade Band 与交易成本“限速规则”](buffering-and-turnover-speed-limit.md)
- [危机中的相关性趋 1 陷阱与真正低相关多策略组合构建](correlation-breakdown-and-diversification.md)
- [期货与永续合约保证金仓位计算：名义杠杆、维持保证金缓冲与跨币种联合保证金](futures-and-margin-sizing.md)
- [True Backtesting 与组合估计](../03-backtesting-validation/true-backtesting-and-portfolio-estimation.md)
- [概率凯利、定期提款与偏度定价](probabilistic-kelly-withdrawals-and-skew-pricing.md)
- [Carver 动态整数仓位优化（Dynamic Optimisation）与跟踪误差缓冲](carver-dynamic-integer-optimisation-and-te-buffering.md)
- [Rob Carver 手工分层配权法（Handcrafting Portfolio Weights）](carver-handcrafting-portfolio-weights.md)
