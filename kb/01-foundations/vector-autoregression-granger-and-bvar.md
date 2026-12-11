---
id: found-vector-autoregression-granger-and-bvar
title: "VAR / BVAR 与 Granger 因果：伴随矩阵稳定性、Toda–Yamamoto、Cholesky 脉冲响应、Minnesota 先验与价格发现"
domain: 01-foundations
subdomain: time-series
kind: concept
markets: [multi-asset, equities, futures, fx, crypto-perp]
tags: [var, bvar, granger-causality, impulse-response, fevd, minnesota-prior, price-discovery, toda-yamamoto]
evidence: peer-reviewed
sources:
  - "Sims, C. A. (1980). Macroeconomics and Reality. Econometrica 48(1), 1-48."
  - "Granger, C. W. J. (1969). Investigating Causal Relations by Econometric Models and Cross-spectral Methods. Econometrica 37(3), 424-438."
  - "Toda, H. Y. & Yamamoto, T. (1995). Statistical Inference in Vector Autoregressions with Possibly Integrated Processes. Journal of Econometrics 66(1-2), 225-250."
  - "Litterman, R. B. (1986). Forecasting with Bayesian Vector Autoregressions: Five Years of Experience. JBES 4(1), 25-38."
  - "Doan, T., Litterman, R. & Sims, C. (1984). Forecasting and Conditional Projection Using Realistic Prior Distributions. Econometric Reviews 3(1), 1-100."
  - "Bańbura, M., Giannone, D. & Reichlin, L. (2010). Large Bayesian Vector Auto Regressions. Journal of Applied Econometrics 25(1), 71-92."
  - "Bernanke, B., Boivin, J. & Eliasz, P. (2005). Measuring the Effects of Monetary Policy: A Factor-Augmented Vector Autoregressive (FAVAR) Approach. QJE 120(1), 387-422."
  - "Koop, G. & Korobilis, D. (2010). Bayesian Multivariate Time Series Methods for Empirical Macroeconomics. Foundations and Trends in Econometrics 3(4), 267-358."
  - "Hasbrouck, J. (1991). Measuring the Information Content of Stock Trades. Journal of Finance 46(1), 179-207."
  - "Hasbrouck, J. (1995). One Security, Many Markets: Determining the Contributions to Price Discovery. Journal of Finance 50(4), 1175-1199."
updated: 2026-12-11
summary: "VAR 让 k 个序列互为滞后回归，参数量 k²p+k 随维度爆炸；Granger 因果只是预测先后而非结构因果，Cholesky 识别依赖排序，BVAR 用 Minnesota 先验收缩换取大系统的样本外稳定性。"
---

# VAR / BVAR 与 Granger 因果：伴随矩阵稳定性、Toda–Yamamoto、Cholesky 脉冲响应、Minnesota 先验与价格发现

> **核心判断**：VAR 是多变量时间序列的“通用容器”：不预设谁是因、谁是果，所有变量互为滞后。代价是均值参数量 $k^2 p + k$ 随维度平方爆炸；收益是可以直接读出预测先行关系（Granger 因果）、动态传播（脉冲响应）与价格发现贡献（信息份额）。但它给出的是预测结构而非经济结构——要变成“因果”，必须额外施加识别假设（如 Cholesky 排序），而结论对这些假设的敏感程度往往大于对数据本身的敏感程度。

---

## 1. 简约式 VAR(p) 与伴随矩阵稳定性

Sims (1980) 的简约式 VAR 把 $k$ 个变量对彼此的 $p$ 阶滞后一起回归：

$$
\mathbf{y}_t = \mathbf{c} + \sum_{l=1}^{p}\mathbf{A}_l\,\mathbf{y}_{t-l} + \boldsymbol\varepsilon_t,
\qquad \mathbb{E}[\boldsymbol\varepsilon_t] = \mathbf{0},\quad
\mathbb{E}[\boldsymbol\varepsilon_t\boldsymbol\varepsilon_t^\top] = \boldsymbol\Sigma_\varepsilon,\quad \mathbf{y}_t \in \mathbb{R}^k
$$

- **估计**：逐方程 OLS 等价于高斯极大似然（同 $p$ 阶滞后、同回归元），同期相关全部被吸收进 $\boldsymbol\Sigma_\varepsilon$，所以简约式本身不识别任何同期因果。
- **伴随形式与稳定性**：令 $\mathbf{Y}_t = (\mathbf{y}_t^\top,\dots,\mathbf{y}_{t-p+1}^\top)^\top$，则 $\mathbf{Y}_t = \boldsymbol\mu + \mathbf{A}\mathbf{Y}_{t-1} + \mathbf{U}_t$，$kp\times kp$ 伴随矩阵 $\mathbf{A}$ 的首块行是 $(\mathbf{A}_1,\dots,\mathbf{A}_p)$、下方是单位块。协方差平稳 $\iff$ $\mathbf{A}$ 的全部特征值落在单位圆内（谱半径 $\rho(\mathbf{A}) < 1$），等价于 $\det(\mathbf{I}_k - \mathbf{A}_1 z - \cdots - \mathbf{A}_p z^p) = 0$ 的根全在单位圆外。
- **MA(∞) 表示**：$\mathbf{y}_t = \boldsymbol\mu^* + \sum_{j\ge 0}\Phi_j\boldsymbol\varepsilon_{t-j}$，$\Phi_0 = \mathbf{I}_k$，$\Phi_j = \sum_{l=1}^{\min(j,p)}\mathbf{A}_l\Phi_{j-l}$——这是后面 IRF / FEVD 的全部原料。
- **维度诅咒**：均值参数 $k^2 p + k$，再加 $\tfrac{k(k+1)}{2}$ 个协方差参数。$k = 20$、$p = 5$ 时仅均值参数就有 **2,020** 个（协方差再 +210）；2 年日线（约 500 个观测）平均每个观测要估 4 个以上参数，OLS 方差爆炸，样本外预测往往还不如单变量 AR——这正是 Litterman 转向 BVAR 的动因。
- **滞后阶选择**：以 $\ln\lvert\hat{\boldsymbol\Sigma}\rvert$ 为拟合项，$\text{AIC} = \ln\lvert\hat{\boldsymbol\Sigma}\rvert + \tfrac{2}{T}n_{par}$，$\text{BIC} = \ln\lvert\hat{\boldsymbol\Sigma}\rvert + \tfrac{\ln T}{T}n_{par}$，$\text{HQIC} = \ln\lvert\hat{\boldsymbol\Sigma}\rvert + \tfrac{2\ln\ln T}{T}n_{par}$（$n_{par} = k^2 p + k$）。BIC 一致但偏欠拟合，AIC 偏过度；金融月度 / 日线样本短，BIC 更稳妥，再用残差 Ljung–Box 确认没有残留序列相关。

---

## 2. Granger 因果与 Toda–Yamamoto 滞后增广检验

**定义**：$x$ Granger-cause $y$，当且仅当在 $y$ 方程里加入 $x$ 的 1 至 $p$ 阶滞后能显著降低 $y$ 的预测误差，即 $\mathbf{A}_l$ 的 $(y, x)$ 元不全为 0。检验用只选这些系数的 Wald 或 F 统计量：

$$
W = T\,\bigl(\mathbf{R}\hat{\boldsymbol\beta}_{y}\bigr)^\top\bigl[\mathbf{R}\hat{\mathbf{V}}\mathbf{R}^\top\bigr]^{-1}\bigl(\mathbf{R}\hat{\boldsymbol\beta}_{y}\bigr)\ \sim\ \chi^2_{p}
$$

其中 $\mathbf{R}$ 挑出 $y$ 方程中 $x$ 的滞后系数，$\hat{\mathbf{V}}/T$ 是 $\hat{\boldsymbol\beta}_y$ 的协方差估计（残差异方差或自相关时必须换成 HAC / Newey–West 版本），否则厚尾金融数据下的 $p$ 值严重失真。

**预测先行不是结构因果**，四条最常见的错位来源：

1. **遗漏共同驱动**：两个资产都被同一个宏观 / 市场因子驱动，只是传导速度不同，于是“快的”Granger-cause“慢的”，但对“快的”做干预不会改变“慢的”。
2. **测量时点**：$x$ 的记录时点系统性早于 $y$（期货结算价 vs 现货收盘价、不同交易所的服务器时钟、异步行情快照）会制造出纯人造的领先关系。
3. **同期效应不可见**：真正的同期相互作用全部落在 $\boldsymbol\Sigma_\varepsilon$ 里，简约式 Granger 检验对它视而不见。
4. **它只关乎预测**：Granger 因果是关于条件分布的陈述，不是对干预效果的陈述；“因果”二字是历史命名，不是承诺。

**Toda–Yamamoto (1995)**：当序列可能单位根或协整时，对水平 VAR 的系数直接做 Wald 检验，统计量不再服从标准 $\chi^2$（协整系统的估计量超一致但分布非标准）。TY 的解法是“多估 $d_{\max}$ 阶、只检验前 $p$ 阶”：

1. 用 ADF 等确定最大单整阶数 $d_{\max}$（通常为 1）；
2. 用信息准则为**水平** VAR 选定 $p$，忽略非平稳性；
3. 估计带 $p + d_{\max}$ 阶滞后的水平 VAR；
4. 仅对前 $p$ 阶滞后系数做修正 Wald 检验，渐近 $\chi^2(p)$，无论平稳、单位根还是协整都成立。

代价是损失 $d_{\max}$ 阶自由度、检验功效下降，且 $d_{\max}$ 的预检本身可能出错；对 explosive 根或结构断点并不适用。

---

## 3. SVAR、Cholesky 正交化、脉冲响应与方差分解

结构式 VAR 引入同期影响矩阵 $\mathbf{A}_0$ 与正交冲击 $\mathbf{u}_t$：

$$
\mathbf{A}_0\mathbf{y}_t = \mathbf{c} + \sum_{l=1}^{p}\mathbf{A}_0\mathbf{A}_l\,\mathbf{y}_{t-l} + \mathbf{u}_t,
\qquad \mathbb{E}[\mathbf{u}_t\mathbf{u}_t^\top] = \mathbf{I}_k,
\qquad \boldsymbol\varepsilon_t = \mathbf{A}_0^{-1}\mathbf{u}_t = \mathbf{B}\mathbf{u}_t,\quad \boldsymbol\Sigma_\varepsilon = \mathbf{B}\mathbf{B}^\top
$$

- **识别问题**：$\mathbf{B}$ 有 $k^2$ 个未知数，$\boldsymbol\Sigma_\varepsilon = \mathbf{B}\mathbf{B}^\top$ 只提供 $k(k+1)/2$ 个方程，必须再加 $k(k-1)/2$ 个约束。
- **Cholesky 正交化**：取下三角 $\mathbf{B}$，等价于递归排序假设——排在第 1 的变量只对自身冲击同期响应，第 $j$ 个变量对前 $j$ 个冲击同期响应。$k$ 个变量有 $k!$ 种排序，IRF 与 FEVD 都随之变化；变量越多，“排序先验”越像在用假设代替证据。
- **脉冲响应（IRF）**：$\partial\mathbf{y}_{t+j}/\partial u_{i,t} = \Phi_j\mathbf{B}_{\cdot i}$，第 $i$ 个正交冲击对 $j$ 步后各变量的影响路径。
- **预测误差方差分解（FEVD）**：

$$
\theta_{j\leftarrow i}(h) = \frac{\sum_{s=0}^{h-1}\bigl[\Phi_s\mathbf{B}_{\cdot i}\bigr]_j^2}{\sum_{s=0}^{h-1}\bigl[\Phi_s\boldsymbol\Sigma_\varepsilon\Phi_s^\top\bigr]_{jj}},
\qquad \sum_{i=1}^{k}\theta_{j\leftarrow i}(h) = 1
$$

  分母与识别无关，分子完全依赖 $\mathbf{B}$；换一套 Cholesky 排序，FEVD 可以从“市场主导”变成“货币主导”。
- **替代识别**：长期约束（如某冲击对某变量长期影响为零）、符号约束、叙事 / 高频事件识别。它们并没有消除假设，只是把假设换到更容易辩护的地方，并应当报告多套识别下的结果带。

---

## 4. 贝叶斯 VAR 与 Minnesota 先验

Litterman (1986) 与 Doan–Litterman–Sims (1984) 的 Minnesota（Litterman）先验把 $k^2 p + k$ 个系数各自向一个“温和的随机游走”世界收缩：

$$
\bar\beta_{ij,1} = \mathbf{1}\{i = j\},\qquad \bar\beta_{ij,l} = 0\ (l \ge 2),\qquad
\text{sd}(\beta_{ij,l}) = \frac{\lambda_0}{l}\cdot\begin{cases}1, & i = j,\\ \lambda_2\, s_i / s_j, & i \ne j,\end{cases}
$$

- **先验均值**：水平序列（价格、对数价格）自身一阶滞后取 1，其余为 0；收益率、增速等平稳序列自身一阶滞后取 0。差分后的金融收益千万不要套“随机游走先验”，否则先验会系统性高估持续性。
- **方差结构**：标准差按 $1/l$ 调和衰减（方差 $\propto 1/l^2$），越远的滞后越紧；跨变量滞后额外乘以 $\lambda_2 \in (0, 1)$ 收得更紧；$s_i/s_j$ 是单变量 AR 残差标准差之比，用来统一量纲；截距给松散（近似扩散）先验。
- **超参数**：$\lambda_0$ 是整体紧度，经验起点约 0.2、$\lambda_2$ 约 0.5（启发式，非原文结论）。Bańbura–Giannone–Reichlin (2010) 在自然共轭（Normal–Wishart）版本下用边际似然自动选紧度，发现变量越多、最优 $\lambda_0$ 越小（大系统可比小系统低一个数量级），并把“系数和先验”与“初始观测 / 协整持续先验”两条虚拟观测先验加回来，使 BVAR 能容纳单位根与协整。
- **计算**：原始 Minnesota 先验（带 $s_i/s_j$ 缩放）不是自然共轭，后验需数值积分或 MCMC（Koop & Korobilis 2010）；共轭近似换来闭式后验与可用于选超参的边际似然，代价是先验形态略偏离原意。

| 模型 | 数据前提 | 参数 / 先验 | 优势 | 典型失效 |
|---|---|---|---|---|
| 无约束 OLS VAR | 平稳（或差分后）序列 | $k^2 p + k$ 个均值参数 | 简单透明，IRF / FEVD 现成 | 小样本过参数化；对协整序列直接差分丢掉误差修正项 |
| VECM | 协整的 $I(1)$ 序列 | 短期 $k^2(p-1)$ 个 + 载荷与协整向量 $2kr$ 个 | 保留长期均衡信息，可做信息份额分解 | 协整秩 $r$ 与滞后选择敏感；结构断点破坏协整向量 |
| BVAR（Minnesota 族） | 平稳或带单位根 | 同 OLS VAR 参数量但全部收缩 | 大系统样本外预测稳健，可容纳非平稳 | 先验超参决定一切；IRF 解释仍受识别假设支配 |
| FAVAR / PCA 降维 | 大面板 $N \gg k$ | 因子数 $r$ 个共同因子 + 少数观测变量 | 压缩维度，吸收数百序列的广谱信息 | 因子经济含义模糊；因子数估计不稳 |

Bernanke–Boivin–Eliasz (2005) 的 FAVAR 是“VAR + 因子”的范式：用主成分从上百个宏观序列提取 $\mathbf{f}_t$，与政策利率一起进 VAR，再把 IRF 映射回每个序列。对交易研究的含义是：当 $k$ 超过十几个，要么收缩（BVAR），要么降维（FAVAR），不要硬估。

---

## 5. 微结构与跨市场应用：Hasbrouck 的信息含量与信息份额

- **Hasbrouck (1991)，成交的信息含量**：对中价变动 $r_t$ 与带方向的成交指标 $x_t$（买方发起为正、卖方发起为负，可用笔数或带号成交量）建二元 VAR，一笔成交冲击对价格的累积脉冲响应 $\sum_{j=0}^{h}\Phi_j\mathbf{B}_{\cdot x}$ 就是“永久价格冲击”的估计；价格随机游走成分的新息方差 $e_r^\top\bigl(\sum_j\Phi_j\bigr)\boldsymbol\Sigma_\varepsilon\bigl(\sum_j\Phi_j\bigr)^\top e_r$ 可拆成“成交相关”与“非成交相关”两部分。实证规律：原文报告累积脉冲响应呈凹形，价格冲击的大部分在成交后很快建立、后续漂移很小——这是“母单信息含量”类模型的 VAR 版本。
- **Hasbrouck (1995)，信息份额（Information Share）**：同一证券在 $k$ 个市场交易，价格向量共享 1 个公共有效价格（协整秩 $k-1$）。由 VECM 展开为 Beveridge–Nelson 永久–暂态分解，长期冲击矩阵 $\boldsymbol\Psi(1)$ 的各行完全相同，记为公共行向量 $\boldsymbol\psi^\top$（满足 $\boldsymbol\psi^\top\boldsymbol\alpha = \mathbf{0}$，即对调整系数矩阵正交的永久冲击权重，**而非**提取价差的协整向量 $(1,-1)$）。有效价格新息为 $w_t = \boldsymbol\psi^\top\boldsymbol\varepsilon_t$，方差 $\sigma_w^2 = \boldsymbol\psi^\top\boldsymbol\Omega\boldsymbol\psi$。取 Cholesky $\boldsymbol\Omega = \mathbf{F}\mathbf{F}^\top$，则

$$
\text{IS}_j = \frac{\bigl(\boldsymbol\psi^\top\mathbf{F}_{\cdot j}\bigr)^2}{\boldsymbol\psi^\top\boldsymbol\Omega\boldsymbol\psi},
\qquad \sum_{j=1}^{k}\text{IS}_j = 1
$$

  IS 依赖排序：把市场 $j$ 排在首位得上界、排在末位得下界；$k=2$ 时两个方向恰为精确界，市场数增多后界间距迅速变宽，区间重叠时“谁主导价格发现”的结论并不成立。对跨所 lead-lag 策略的含义见[跨市场领先-滞后套利](../02-strategies/market-microstructure/cross-venue-lead-lag-arbitrage.md)，冲击传导的成本侧见[市场冲击 Kyle / Amihud / 平方根](../04-execution-microstructure/market-impact-kyle-amihud-sqrt.md)。

---

## 6. 失效方式与反面证据

1. **$k^2 p$ 过参数化**：$k = 10$、$p = 4$ 已有 410 个均值参数；样本内拟合漂亮、样本外预测劣于随机游走或单变量 AR 是常态，而非例外。补救只有两条：收缩（BVAR）或降维（FAVAR / PCA）。
2. **伪 Granger 因果**：遗漏共同宏观 / 市场因子；异步行情（不同交易所收盘时点、A/H 两地 15:00 与 16:00 的收盘错位、现货 vs 期货结算价）；买卖价差弹跳让价格序列带上人为的负自相关，使“领先”序列在回归中显得解释力更强。高频下若 VAR 的采样粒度粗于真实传导延迟，领先滞后会坍缩进同期协方差，Granger 检验反而“看不见”它。
3. **Cholesky 排序任意**：IRF / FEVD / IS 全部随排序变化，只报一种排序等于只报一种先验。
4. **结构断点与时变参数**：危机、监管切换、品种换月后 $\mathbf{A}_l$ 整体漂移，固定参数 VAR 的预测与脉冲响应同时失准，应转交[卡尔曼状态空间](kalman-filter-state-space.md)或[体制识别与结构性断点](../03-backtesting-validation/regime-detection-and-structural-breaks.md)框架（TVP-VAR / 区制切换）。
5. **协整序列盲目差分**：对协整的价格直接一阶差分再估 VAR，等于扔掉误差修正项，短期动态有偏且无法做信息份额；正确入口是 [Engle–Granger / Johansen](cointegration-engle-granger-johansen.md) → VECM。
6. **检验层面的技术失守**：滞后阶选择在 AIC / BIC 间摇摆；残差带 ARCH 与厚尾时非 HAC 的 Wald $p$ 值过度拒绝；TY 的 $d_{\max}$ 预检出错会让“稳健检验”失去稳健性。报告 VAR 结论时必须同时给出滞后准则、协方差估计方式与排序敏感性。

---

## 关联卡片

- [交易者的时间序列](time-series.md)
- [协整检验：ADF、Engle-Granger 两步法与 Johansen 检验](cointegration-engle-granger-johansen.md)
- [卡尔曼滤波与状态空间模型](kalman-filter-state-space.md)
- [赫斯特指数与方差比检验](hurst-exponent-and-variance-ratio.md)
- [体制识别与结构性断点](../03-backtesting-validation/regime-detection-and-structural-breaks.md)
- [跨市场领先-滞后（Lead-Lag）套利与防御](../02-strategies/market-microstructure/cross-venue-lead-lag-arbitrage.md)
- [市场冲击理论：Kyle's Lambda、Amihud 非流动性与平方根冲击定律](../04-execution-microstructure/market-impact-kyle-amihud-sqrt.md)
