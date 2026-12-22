---
id: risk-volatility-drag-and-leverage-decay
title: "波动率拖累 Volatility Drag、杠杆 ETF 复利损耗与再平衡溢价 / 波动率收割"
domain: 05-risk-portfolio
subdomain: leverage
kind: concept
markets: [equities, crypto-perp, multi-asset]
tags: [volatility-drag, leverage-decay, compounding, kelly, path-dependence, rebalancing-premium, volatility-harvesting]
evidence: peer-reviewed
sources:
  - "Murray, C. & Sammon, M. (2026-10). *Measuring Longer-Horizon Leveraged ETF Performance.* Working Paper, SSRN 7679821 (47 pages, posted 2026-10-29; author manuscript dated 2026-10-28)（原文未读）"
  - "Alpha Architect (2026-12-07). *A Positive Average Daily Return Can Hide a Loss.* https://alphaarchitect.com/leveraged-etf-performance/（2026-12-22 经 r.jina.ai 读全文核验，直连 403）"
  - "Belobrad, D. & Kalus, F. (2026-10-23). *Shorting Leveraged ETFs: The Role of Borrowing Costs and Rebalancing in Volatility-Decay Strategies.* Quantpedia, https://quantpedia.com/shorting-leveraged-etfs-the-role-of-borrowing-costs-and-rebalancing-in-volatility-decay-strategies/（2026-12-22 读全文核验）"
  - "Edward O. Thorp (2006), The Kelly Criterion in Blackjack, Sports Betting, and the Stock Market"
  - "Cheng & Madhavan (2009), The Dynamics of Leveraged and Inverse Exchange-Traded Funds"
  - "Robert Carver (2015), Systematic Trading"
updated: 2026-12-22
summary: "几何复利增长率等于算术收益减去一半方差（g ≈ μ - σ²/2），加 L 倍杠杆会把方差拖累放大 L² 倍；同一恒等式反过来读就是再平衡溢价：常数权重组合比成分几何增长的加权平均多出 ½·Σ w_i w_j·var(r_i − r_j)。"
---

# 波动率拖累 Volatility Drag、杠杆 ETF 复利损耗与再平衡溢价 / 波动率收割

> **核心判断**：投资者的真实财富增长取决于**几何平均收益**而非算术平均收益；加 $L$ 倍杠杆只把期望收益放大 $L$ 倍，却把方差拖累放大 $L^2$ 倍——在震荡市中，即使标的最终回到原点，高倍杠杆组合也会因为**每日再平衡的复利损耗（Volatility Drag）** 而严重缩水。同一恒等式反过来读就是**再平衡溢价（Rebalancing Premium）**：分散并定期调回目标权重的组合，几何增长比成分几何增长的加权平均多出一项与“成分间收益差方差”成正比的溢价。

---

## 1. 波动率拖累的连续时间数学

设资产价格服从几何布朗运动 $\frac{dS_t}{S_t} = \mu\, dt + \sigma\, dW_t$，由伊藤引理（Itô's Lemma）可得对数财富的期望增长率 $g$：

$$g = \mathbb{E}\left[\frac{1}{T}\ln\frac{S_T}{S_0}\right] = \mu - \frac{1}{2}\sigma^2$$

其中 $\frac{1}{2}\sigma^2$ 即为**波动率拖累（Variance Drain / Volatility Drag）**。

若对组合施加固定杠杆倍数 $L$（每日按净值再平衡维持 $L$ 倍名义敞口），则杠杆后的对数增长率为：

$$g(L) = L\mu - \frac{1}{2}L^2\sigma^2$$

- **最优增长杠杆（连续凯利解）**：对 $g(L)$ 求导并令其为 0，得 $L^* = \frac{\mu}{\sigma^2} = \frac{\text{Sharpe}}{\sigma}$。
- **破产与负复利边界**：当 $L > 2 L^* = \frac{2\mu}{\sigma^2}$ 时，$g(L) < 0$——即便策略拥有正的算术期望收益 $\mu > 0$，长期复利依然必然亏光。

---

## 2. 杠杆 ETF 与路径依赖损耗（Beta Slippage）

以 $L$ 倍日度再平衡杠杆 ETF（如 3x 纳指 ETF、2x 半导体 ETF）或固定杠杆永续合约定投为例：

- **离散两日震荡实例**：标的先涨 $+10\%$、次日跌 $-9.09\%$，标的净值回到 $1.10 \times 0.9091 = 1.000$（不亏不赚）。
- **3x 杠杆组合**：首日 $+30\%$（净值 $1.30$）、次日 $-27.27\%$（净值 $1.30 \times 0.7273 = 0.9455$），净亏损 **$-5.45\%$**！
- **多期精确公式**：
  $$\frac{E_T}{E_0} = \left(\frac{S_T}{S_0}\right)^L \cdot \exp\left( -\frac{1}{2} L(L-1)\sigma^2 T \right)$$
  可见当 $L > 1$（或反向杠杆 $L < 0$）时，只要市场存在波动 $\sigma^2 > 0$，相对基准 $L$ 次方的衰减项 $\exp(-\frac{1}{2}L(L-1)\sigma^2 T)$ 严格小于 1，且**持仓时间 $T$ 越长、波动率 $\sigma$ 越高，损耗呈指数级扩大**。
  这里的复利损耗与日度再平衡交易流同源：Cheng & Madhavan (2009) 的尾盘再平衡净额 $\delta=A_{t_n}(x^2-x)r$ 中系数 $x^2-x$ 与杠杆损耗中的 $L(L-1)$ 同为杠杆倍数的同型二次项，且反向 $-1\times$ 与正向 $+2\times$ 系数相同，说明杠杆与反向产品的再平衡流同向叠加而非抵消。跨资产耦合、申赎抵消与单股 2x 产品边界见 [杠杆 / 反向 ETF 尾盘再平衡流与跨资产耦合增益](../04-execution-microstructure/leveraged-etf-rebalancing-flows-and-inelastic-markets.md)。

---

## 3. 工程取舍与适用场景

| 场景 | 正确做法 | 常见误区 |
| :--- | :--- | :--- |
| **策略仓位缩放** | 采用**半凯利**（Half-Kelly，$0.5 L^*$）或波动率目标（$\sigma_{\text{target}}$ 随 $\sigma_t$ 动态缩放） | 在高波动期维持固定高名义杠杆 $L$ |
| **单边低波趋势 vs 高波震荡** | 仅在趋势明朗且实现了**波动率控制**时短中期持有杠杆工具 | 长期死拿 3x 杠杆 ETF 或高倍定投“等解套” |
| **多策略杠杆叠加** | 用实盘净方差 $\sigma_p^2$（含策略间相关性）核对 $L\mu_p - \frac{1}{2}L^2\sigma_p^2$ | 按回测算术年化收益线性外推翻倍收益 |

---

## 4. 对偶面：再平衡溢价 / 波动率收割（Shannon's Demon / Diversification Return）

第 1 节的 $g = \mu - \tfrac{1}{2}\sigma^2$ 对组合同样成立：常数权重 $w_i$ 的组合满足 $\mu_p = \sum_i w_i\mu_i$、$\sigma_p^2 = \sum_i\sum_j w_i w_j\sigma_{ij}$，于是

$$g_p = \sum_i w_i g_i + \frac{1}{2}\left(\sum_i w_i\sigma_i^2 - \sigma_p^2\right) = \sum_i w_i g_i + \frac{1}{2}\sum_{i<j} w_i w_j\,\mathrm{var}(r_i - r_j)$$

第二项就是再平衡溢价（也叫 diversification return 或 volatility harvesting）：

- **两资产等权、等 $\sigma$、相关系数 $\rho$**：溢价 $= \tfrac{1}{4}\sigma^2(1-\rho)$，相关性越低溢价越大，$\rho = 1$ 时为零；
- **单资产 + 现金、风险资产权重 $w$**：买入持有的拖累是 $w\cdot\tfrac{1}{2}\sigma^2$，定期调回 $w$ 后降为 $w^2\cdot\tfrac{1}{2}\sigma^2$，差额 $\tfrac{1}{2}w(1-w)\sigma^2$ 即溢价；
- **Shannon's Demon**：50/50 股票 / 现金，股票先跌 50% 再涨 100% 回到原点，调回 50/50 两次的组合净值为 $1 \to 0.75 \to 1.125$，而买入持有仍是 1——价格零净变动、组合却赚了 12.5%，赚的是“跌时买、涨时卖”的再平衡流。

溢价成立的三个前提必须说清：

1. **对照基准是成分几何增长的加权平均 $\sum_i w_i g_i$**，既不是最佳资产，也不是同一篮子的买入持有（后者长期由增长最快的成分主导）；强趋势中持续卖出领先者，再平衡组合跑输买入持有是常态而非失效。
2. **溢价是 $\sigma^2$ 量级的二阶项**，必须盖过换手成本；网格、缓冲带、限速规则都是在“收割多少波动”与“付多少费用”之间取平衡，见[缓冲与换手限速](buffering-and-turnover-speed-limit.md)与[网格交易卡](../02-strategies/crypto/crypto-grid-trading.md)——后者是再平衡溢价在单资产、价格维度上的离散化实现。
3. **崩盘接刀**：溢价假设“跌了会回来”，结构性下跌（信用破产、退市）时再平衡只是纪律性地持续买入归零资产，见[LUNA / UST 尸检](../07-postmortems-cases/case-defi-luna-ust-depeg-2022.md)。

## 5. 失效方式与局限边界

1. **厚尾与跳空修正**：$\mu - \frac{1}{2}\sigma^2$ 仅在连续扩散（高斯）假设下成立；真实市场存在负偏度（$S < 0$）与高峰度（$K > 3$）跳空，实际拖累远大于 $\frac{1}{2}L^2\sigma^2$，且单日跌幅超过 $1/L$ 时固定杠杆组合直接爆仓归零。
2. **融资成本与资金费率叠加**：公式中的 $\mu$ 必须扣除 $(L-1)r_{\text{borrow}}$（借贷利息或永续多头资金费率）；在高利率或高正资金费率环境下，即使标的横盘低波，杠杆持仓也会被融资成本持续放血。
3. **再平衡溢价不是免费午餐**：它只在“波动 + 多个不完全相关的正漂移资产 + 低换手成本”同时满足时为正；把单资产网格或马丁格尔摊平当成“波动率收割”，忽略的是成分只有一个是负漂移调整后的资产，$\sum_i w_i g_i$ 本身就可能是负的，见[马丁格尔 / DCA / 反马丁仓位卡](martingale-dca-anti-martingale-sizing.md)。

---

## 6. 2026 增量：算术日均复利幻觉与做空杠杆 ETF 的借券费

- **Murray & Sammon（2026-10，SSRN 7679821；Alpha Architect 2026-12-07 转述）**：把杠杆 ETF 多日偏离拆为凸性红利、波动率拖拽与产品成本；算术日均收益复利会制造幻觉（XIV 2011-11–2018-02 日均 +0.234% 复利出 \$40.25，而实际终值仅 \$0.94），应以事后已实现终值财富（realized terminal wealth）与事前对数收益评估。具体恒等式与韩国杠杆基金案例数字未逐表核对原文。
- **Quantpedia（2026-10-23，Belobrad & Kalus）** 对 50/50 做空 TQQQ + SQQQ（2015-07-13–2026-08-08）：日频 EOD 无借券费年化 3.92%、Sharpe 0.77；计入真实借券费后降至 2.09%、SR 0.41；改为收盘前 10 分钟市价成交直接翻负 −1.30%、SR −0.57；10 日分批调仓 2.19%、SR 0.34。收益集中在少数高波动时期，普通行情基本中性。

## 关联卡片

- [凯利公式（以及为什么不该用全凯利）](kelly-criterion.md)
- [单仓位状态机的零路径偏移条件缩仓与最小名义占位单](path-preserving-conditional-sizing.md)
- [平台无关的量化策略 7 步研究流水线](../08-agent-workflows/quant-research-pipeline.md)
- [回撤与崩盘：回撤数学与恢复代价](drawdown-circuit-breakers-and-exit.md)
- [期货与永续合约保证金仓位计算：名义杠杆、维持保证金缓冲与跨币种联合保证金](futures-and-margin-sizing.md)
- [马丁格尔、定投 DCA 与反马丁加仓](martingale-dca-anti-martingale-sizing.md)
- [网格交易与马丁格尔的数学本质](../02-strategies/crypto/crypto-grid-trading.md)
- [缓冲区与换手限速](buffering-and-turnover-speed-limit.md)
- [杠杆 / 反向 ETF 尾盘再平衡流、跨资产耦合增益与非弹性市场边界](../04-execution-microstructure/leveraged-etf-rebalancing-flows-and-inelastic-markets.md)
- [高波动杠杆 ETF 路径非对称、跨资产聚类风险平价与联合保证金并发安全缓冲](cluster-risk-parity-letf-reversion-and-shared-margin-concurrency.md)
- [多策略资金池复利分叉与非复利回撤口径](capital-pool-compounding-and-noncompounding-drawdown.md)
