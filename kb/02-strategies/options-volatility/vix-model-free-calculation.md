---
id: strat-vix-model-free-calculation
title: "CBOE 无模型 VIX 指数计算与方差互换复制"
domain: 02-strategies
subdomain: options-volatility
kind: concept
markets: [options, equities]
tags: [vix, variance-swap, model-free, implied-volatility, replication]
evidence: peer-reviewed
sources:
  - "CBOE (2019). *The CBOE Volatility Index — VIX White Paper*."
  - "Cboe (2026). *Cboe Volatility Index Methodology*, Version 6.0, Sections 3.1-3.4."
  - "Demeterfi, K., Derman, E., Kamal, M., & Zou, J. (1999). More Than You Ever Wanted to Know About Volatility Swaps."
  - "Carr, P. & Madan, D. (1998). Towards a Theory of Volatility Trading."
updated: 2026-12-11
summary: "VIX 并非某一个平值期权的隐含波动率，而是利用全行权价虚值期权以 1/K^2 加权静态复制 30 天方差互换的无模型隐含方差平方根。"
---

# CBOE 无模型 VIX 指数计算与方差互换复制

> **核心判断**：CBOE VIX 指数完全脱离了 Black-Scholes 恒定波动率假设，通过将全市场虚值 Call 与虚值 Put 按 $1/K^2$ 权重加总，静态复制出一份 30 天期「对数收益方差互换」的公允报价。

## 核心公式与直觉

### 1. 静态复制方差的数学基础（Carr-Madan 定理）

任何二阶可微的到期收益函数 $f(S_T)$ 都可以用债券、期货及全行权价的虚值期权静态复制。对于方差互换所需的对数合约 $f(S_T) = \ln(S_T/F)$：

$$\frac{2}{T}\mathbb{E}^{\mathbb{Q}}\left[\ln\frac{F}{S_T}\right] = \frac{2 e^{rT}}{T}\left(\int_0^F \frac{P(K)}{K^2}\,\mathrm{d}K + \int_F^\infty \frac{C(K)}{K^2}\,\mathrm{d}K\right)$$

**为什么权重是 $1/K^2$？**
因为期权的 Dollar Gamma 为 $\frac{1}{2} \Gamma S^2$，在固定名义本金下要使组合在所有价格水平上的方差敞口保持恒定（即 $\Gamma(K) \cdot K^2 = \text{const}$），就必须按 $1/K^2$ 的比例配置不同行权价的期权。深度虚值 Put（$K$ 较小）因此获得比虚值 Call 更高的权重，使 VIX 天然对左尾暴跌极度敏感。

### 2. CBOE 离散化计算公式

对于近月（$T_1$）与次近月（$T_2$）两个到期日，分别计算无模型隐含方差 $\sigma_1^2$ 与 $\sigma_2^2$：

$$\sigma^2 = \frac{2}{T}\sum_i \frac{\Delta K_i}{K_i^2} e^{RT} Q(K_i) - \frac{1}{T}\left[\frac{F}{K_0} - 1\right]^2$$

其中：
- $F$ 为由平值附近 Call-Put 平价反推的远期指数水平；$K_0$ 为低于 $F$ 的最近行权价。
- $Q(K_i)$ 为对应行权价虚值期权（$K_i < K_0$ 取 Put，$K_i > K_0$ 取 Call，$K_i = K_0$ 取均值）的买卖中间价；遇到连续两个行权价买价为零时截断停止累加。
- 随后按时间权重线性插值到恒定 30 天窗口（$N_{30} = 43200$ 分钟，$N_{365} = 525600$ 分钟）：
  $$\text{VIX} = 100 \times \sqrt{\left\{T_1\sigma_1^2\left[\frac{N_{T_2} - N_{30}}{N_{T_2} - N_{T_1}}\right] + T_2\sigma_2^2\left[\frac{N_{30} - N_{T_1}}{N_{T_2} - N_{T_1}}\right]\right\} \times \frac{N_{365}}{N_{30}}}$$

### 3. 方差互换 vs 波动率互换：凸性调整

由 Jensen 不等式，$\mathbb{E}^{\mathbb{Q}}\big[\sqrt{\sigma^2}\big] \le \sqrt{\mathbb{E}^{\mathbb{Q}}[\sigma^2]}$。二阶 delta 展开给出可用的量级：

$$\mathbb{E}^{\mathbb{Q}}\big[\sqrt{\sigma^2}\big] \approx \sqrt{\mathbb{E}^{\mathbb{Q}}[\sigma^2]} - \frac{\operatorname{Var}^{\mathbb{Q}}(\sigma^2)}{8\left(\mathbb{E}^{\mathbb{Q}}[\sigma^2]\right)^{3/2}}$$

结论：只要随机方差 $\sigma^2$ 非退化（$\operatorname{Var}^{\mathbb{Q}}(\sigma^2) > 0$），波动率互换的公允执行价便**严格低于**方差互换公允执行价的平方根，折价随 vol-of-vol 增大而扩大。数值例（对数正态假设，$\mathbb{E}[\sigma^2]=0.04$、$\operatorname{Std}(\sigma^2)=0.02$）：$\sqrt{\mathbb{E}[\sigma^2]}=0.2000$，而 $\mathbb{E}[\sqrt{\sigma^2}]$ 为 $0.1945$（delta 近似 $0.1938$），折价约 $0.0055$。实务中需同时区分两件事：一是**量纲差异**（$\text{VIX}^2 / 100^2$ 为方差量纲，VIX 点数本身为波动率量纲，不可直接混用），二是**凸性折价**（把方差互换报价开根号当作波动率互换公允价会系统性高估，高估量级即上述凸性项）。

跳跃残差（三阶项，已数值复核）：对含对数跳幅 $J = \ln(S_t/S_{t-})$ 的路径，按 $1/K^2$ 静态期权条带（复制对数合约）结合动态标的调整后的单次跳跃赔付为

$$2\left(e^{J} - 1 - J\right) = J^2 + \frac{1}{3}J^3 + \frac{1}{12}J^4 + \dots$$

故它与纯对数收益二次变差 $\frac{1}{T}\big(\int\sigma^2\mathrm{d}t + \sum J^2\big)$ 之差的主导项是 $+\frac{1}{3T}\sum J^3$。负跳跃（$J<0 \implies J^3<0$）使对数合约的静态复制值**低于**真实对数收益二次变差。数值例：$J=-0.20$ 时 $2(e^J-1-J)=0.037462$、$J^2=0.040000$，差额 $-0.002538$ 与 $J^3/3=-0.002667$ 同量级。这个偏差**无法**靠加密行权价网格消除——它是复制式本身的三阶性质，不是离散化误差。

## 实战应用

1. **理解 VIX 与 ATM IV 的差异**：
   - 当左尾偏度（Skew）急剧陡峭时，即便 ATM 期权隐含波动率变动不大，虚值 Put 涨价也会显著推高 VIX。
2. **VIX 期货基差与复制对冲**：
   - VIX 期货的最终结算价是到期日的 SOQ（而非到期日盘中的现货 VIX），复制对冲必须对齐这一结算口径；VIX 期货价格还受预期方差与凸性调整（Convexity Adjustment）影响，通常呈现 Contango 结构（见 [VIX 期货基差](vix-futures-basis.md)）。远期方差与事件方差的剥离方法见 [波动率曲面、远期方差与做市商 Gamma 流向](vol-surface-rv-forward-vol-vvix-and-dealer-flows.md)。
3. **离散度与方差溢价基准**：
   - 将 VIX 平方与 SPX 30 天实际已实现方差对比，即可精确度量隐含减已实现方差溢价（$\sigma_{\text{VIX}}^2 - \text{RV}^2$；与[波动率风险溢价](volatility-risk-premium.md)中以 $\mathrm{VRP} = \mathrm{RV}^2 - \mathrm{IV}^2 < 0$ 定义的口径符号相反、绝对值等价）。
4. **无模型算法实现要点（复现 CBOE 白皮书）**：
   - **利率 $R$ 选择**：分别对应近月与次近月到期日的美国国债恒定期限收益率（CMT 曲线有界三次样条插值），不能直接用单一隔夜利率代替。
   - **远期价格 $F$ 确定**：寻找 Call 与 Put 中间价差值 $|C - P|$ 最小的行权价 $K^*$，计算 $F = K^* + e^{RT}(C(K^*) - P(K^*))$。
   - **虚值篮子截断（现货 VIX）**：从 $K_0$ 分别向低行权价（Put）和高行权价（Call）遍历，一旦遇到连续两个行权价的买价为 0 即停止，后续即便有报价也不再计入，避免深度虚值噪音污染。
   - **现货 VIX 的过滤机制**（Cboe, 2026, v6.0 §3.2）：为避免报价展宽或零买价截断引发虚假跳点，指数采用 Index Level Filtering Algorithm；RTH（常规交易时段）阈值为 0.50 个波动率点、持续 2 分钟（GTH 同样采用 0.50 个波动率点，具体持续窗口以 Cboe 最新公告为准）。
   - **结算口径完全不同**：SOQ 的行权价区间与报价规则见下节，不要把现货 VIX 的连续两档零买价规则套到结算价上。

## 最终结算（SOQ）与现货 VIX 的三大结构性差异

VIX 衍生品的最终结算值（Special Opening Quotation，SOQ）与同日的现货 VIX 走的是两套规则（Cboe, 2026, v6.0 §3.4）：

1. **单一到期、不做插值**：SOQ 只用距结算日 30 个自然日的那一个到期的 SPX/SPXW 期权，不做近月/次近月插值。
2. **行权价区间预先确定并公告**：最高 Call 行权价与最低 Put 行权价由 Cboe 算法事先确定并公布，**不采用连续两档零买价截断规则**；区间内买价为 0 的期权仍具计入资格。
3. **用开盘成交价而非中间价**：使用特殊开盘集合竞价的开盘成交价（opening trade price）；只有当某档没有开盘成交时，才回退到开盘时点的最优买卖（BBO）中间价。计算远期指数价格所用的中间价同样基于 BBO。

推论：SOQ 与同日现货 VIX 的差异不是“计算误差”，而是**制度性设计**。用现货 VIX 口径给 VIX 期货与期权的结算价建模会引入结构性口径偏差（偏差方向取决于到期日集合竞价与尾部档位分布；基差公式见 [VIX 期货基差](vix-futures-basis.md)）。

## 失效方式与常见误区

- **把 VIX 当成可线性对冲的标的**：VIX 是平方根量纲（波动率），而期权篮子复制的是方差（$\sigma^2$）；用 VIX 期货直接对冲方差互换会引入 Jensen 不等式凸性偏差（$\mathbb{E}[\sqrt{\sigma^2}] < \sqrt{\mathbb{E}[\sigma^2]}$）。
- **低估极端行情下的截断误差与流动性失真**：当市场闪崩或行权价离散网格不够密时，虚值 Put 买价为零截断规则及买卖价差扩大可能导致指数瞬时跳变或被操纵。
- **忽略跳跃风险对静态复制的破坏**：Carr-Madan 方差复制在连续扩散假设下精确成立，但存在大幅价格跳跃时，复制组合与真实对数收益方差之间会出现三阶矩以上的高阶残差。
- **混淆 VIX 现货与 VIX 期货（UX1/UX2）**：现货 VIX 暴涨时，远月期货往往反应更温和；直接拿现货 VIX 历史均值回归规律去交易 VIX 期货或反向 ETF，会忽视展期损耗（Roll Yield）带来的巨大长期偏差。
- **忽略周末与节假日日历效应**：CBOE 公式按精确分钟数计算 $T$，而市场实际波动集中在交易时段，导致周五尾盘与周一早盘的 VIX 读数存在结构性日历偏移。
- **把现货 VIX 的截断规则套用到结算价**：区间内零买价的期权在 SOQ 里仍然有效，用现货口径重算结算价会系统性偏移（方向取决于尾部档位分布）；复现 SOQ 必须同时实现“预公告行权价区间”与“开盘成交价优先”两条。
- **忽略封顶方差互换（Capped Variance Swap）惯例**：危机中无封顶空头方差互换的损失没有上界，场外市场普遍对已实现方差设封顶（2008 年危机后更趋全覆盖，具体封顶倍数属合约市场惯例并因对手方而异，本卡不列固定倍数），导致场外可交易公允方差与“理论无限尾”静态复制报价之间存在结构性差异。

## 关联卡片

- [趋势跟踪的凸性引擎：裸跨式与方差差恒等式](../multi-asset/trend-following-convexity-variance-and-signal-saturation.md)
- [VIX 期货基差](vix-futures-basis.md)
- [波动率风险溢价](volatility-risk-premium.md)
- [波动率偏度与尾部保护](options-skew-and-tail-hedging.md)
- [随机微积分核心](../../01-foundations/stochastic-calculus-ito-gbm.md)
- [GARCH 与 HAR-RV](../../01-foundations/garch-and-har-rv-volatility.md)
- [波动率曲面、远期方差与做市商 Gamma 流向](vol-surface-rv-forward-vol-vvix-and-dealer-flows.md)
- [SPX 0DTE 微结构：VIX1D 时钟、到期奇异性与做市商对冲流](spx-0dte-microstructure-and-dealer-hedging-flows.md)
- [动态对冲的影子希腊字母与 RV 估计器](dynamic-hedging-shadow-greeks-and-rv-estimators.md)
