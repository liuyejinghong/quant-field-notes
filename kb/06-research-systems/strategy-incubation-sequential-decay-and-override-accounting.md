---
id: sys-strategy-incubation-decay-and-override-accounting
title: "策略四阶段孵化、序贯衰减检验（SPRT/CUSUM）与人工干预双账本"
domain: 06-research-systems
subdomain: reliability
kind: architecture
markets: [multi-asset, equities, futures, crypto-perp, crypto-spot]
tags: [strategy-incubation, canary, psr, mintrl, sprt, cusum, override-ledger, alpha-decay]
evidence: peer-reviewed
sources:
  - "Lo, A. W. (2002), The Statistics of Sharpe Ratios, Financial Analysts Journal, 58(4), 36-52 (DOI: 10.2469/faj.v58.n4.2453)"
  - "Bailey, D. H. & Lopez de Prado, M. (2012), The Sharpe Ratio Efficient Frontier, Journal of Risk, 15(2), 3-44 (SSRN 1821643)"
  - "Wald, A. (1945), Sequential Tests of Statistical Hypotheses, Annals of Mathematical Statistics, 16(2), 117-186"
  - "Page, E. S. (1954), Continuous Inspection Schemes, Biometrika, 41(1/2), 100-115; Siegmund in-control ARL0 approximation for unit-normal tabular CUSUM"
  - "Standard Normal-Normal conjugate Bayesian update for mean Sharpe shrinkage (closed-form precision weighting)"
  - "Dietvorst, B. J., Simmons, J. P. & Massey, C. (2015), Algorithm Aversion: People Erroneously Avoid Algorithms After Seeing Them Err, Journal of Experimental Psychology: General, 144(1), 114-126 (DOI: 10.1037/xge0000033)"
  - "Harvey, C. R., Rattray, S., Sinclair, A. & Van Hemert, O. (2017), Man vs. Machine: Comparing Discretionary and Systematic Hedge Fund Performance, Journal of Portfolio Management, 43(4), 55-69"
  - "Canary execution-slippage power calculation: n = ceil(((z_alpha + z_beta) * sigma / delta)^2), known-sigma one-sided alpha=0.05, power=0.80"
  - "Stage thresholds (Shadow/Paper/Canary/Scaling numbers): heuristic starting values for practitioner calibration, not peer-reviewed constants"
  - "RobotWealth, Why You Can't Tell if Your Strategy Stopped Working (Statistically Speaking), https://robotwealth.com/why-you-cant-tell-if-your-strategy-stopped-working-statistically-speaking/"
updated: 2026-12-20
summary: "孵化期的资金加码必须由执行层指标与序贯统计检验驱动，而不是由短期 Sharpe 驱动；人工干预则必须用双账本把“纯系统反事实”与“实际成交”分离，否则永远无法判断干预是护栏还是漏洞。"
---

# 策略四阶段孵化、序贯衰减检验（SPRT/CUSUM）与人工干预双账本

> **核心判断**：新策略的失败大多不是“信号不行”，而是**用错误的统计量在错误的阶段做晋级决定**——用 3 个月的 Canary 去判断夏普、用夏普去判断执行质量、用人工干预后的净值去判断系统是否该继续跑。三者需要的统计量、样本长度和账本结构完全不同，混用必然导致“该砍的没砍、该放的放不大”。

---

## 1. 四阶段孵化状态机

晋级不是“跑一段时间看起来不错”，而是状态机上的迁移，每次迁移都有**不可变审计记录**（谁批、依据哪份报告、生效配置哈希、退出条件）。注意区分：[实盘策略升级、参数热切换与灰度回滚变更规范](../08-agent-workflows/production-strategy-change-control.md) 规范的是**已上线策略的代码/参数发布变更**，本节规范的是**全新策略从 0 到 100% 目标容量的统计孵化**（下表窗口与敞口阶梯为从业者启发式初始参数，须按自身换手率标定）。

| 阶段 | 资金敞口 | 观察窗口（启发式起步） | 晋级门槛（核心） | 降级/退出触发 |
| :--- | :--- | :--- | :--- | :--- |
| Shadow | 0 | ≥ 1 个完整调仓周期 × 20 | 与回测同源信号逐 bar 对账通过；状态快照可复现 | 信号漂移/对账不平 |
| Paper / Sim | 0（仿真账户） | ≥ 20 个交易日 | 真实行情 + 注入延迟与部分成交后，成交率、滑点分布、拒单率在预期带内 | 仿真成交率与实盘可交易性不符 |
| Canary | 1%–5% | ≥ 40 笔实际成交 | 执行层指标（见第 2 节）通过；孤儿单 = 0；P0 事件 = 0 | 任何 P0、CUSUM 报警、执行指标越带 |
| Scaling | 5% → 15% → 35% → 70% → 100% | 每档 ≥ 1 个衰减检验周期 | 成本随规模的实际衰减曲线在容忍带内，且**孵化后累计样本的 PSR** 达阈值 | 任一档回撤熔断或衰减检验报警 |

关键设计点：

1. **Canary 的唯一不可替代价值是暴露运行时危险**：权限越界、限频、签名失败、部分成交、交易所侧死人开关未生效、清算所拒单、受保护止损与撤单冲突——这些在仿真里永远测不出来，因为它们取决于真实对手方和真实撮合。
2. **规模阶梯必须与容量证据绑定**：每档记录“实际成交均价 vs 到达价”的滑点分解，若从 15% 加到 35% 时冲击成本跳升超出线性外推的容忍带，说明已触及容量边界，应停在上一档而不是“加到 100% 再观察”。
3. **降级优先于退出**：一次 CUSUM 报警应触发“减半敞口 + 加密监控”，连续两次同向报警才进入停跑复核，避免单次噪声直接砍掉仍在工作的策略。

---

## 2. 为什么 Canary 判不了夏普：PSR / MinTRL 与自相关

### 2.1 短样本的夏普几乎没有信息量

Bailey 与 López de Prado（2012，*Journal of Risk* 15(2)）给出概率化夏普比（PSR）：

$$\mathrm{PSR}(SR^*) = \Phi\!\left(\frac{(\hat{SR} - SR^*)\sqrt{T-1}}{\sqrt{1 - \gamma_3 \hat{SR} + \frac{\gamma_4 - 1}{4}\hat{SR}^2}}\right)$$

其中 $\gamma_3$ 为偏度、$\gamma_4$ 为 Pearson（原始）峰度（正态时 $\gamma_4 = 3$）。分母是**收益分布形状对估计不确定性的放大项**：负偏（$\gamma_3 < 0$）使 $- \gamma_3 \hat{SR}$ 为正、尖峰厚尾（$\gamma_4 > 3$）继续放大分母，于是同样的 $\hat{SR}$ 与 $T$ 得到更低的置信度。最小跟踪长度：

$$\mathrm{MinTRL} = 1 + \left(1 - \gamma_3 \hat{SR} + \frac{\gamma_4 - 1}{4}\hat{SR}^2\right)\left(\frac{Z_\alpha}{\hat{SR} - SR^*}\right)^2$$

取 $SR^* = 0$、$Z_{0.05} = 1.6449$、$\gamma_3 = -1$、$\gamma_4 = 5$：

| 年化目标 $SR$ | 日频 $SR$ | MinTRL（偏度 -1 / 峰度 5） | MinTRL（正态 $\gamma_3=0,\gamma_4=3$） |
| ---: | ---: | ---: | ---: |
| 1.5 | 0.0945 | 335.4 → **336 个交易日**（1.33 年） | 305.4 → **306 个交易日** |
| 1.0 | 0.0630 | 728.5 → **729 个交易日**（2.89 年） | 684.2 → **685 个交易日** |

也就是说：**即便策略真实年化夏普确实是 1.5，且收益完全独立**，要在 5% 显著性下宣称“夏普显著大于 0”也需要约 336 个交易日。把这套公式套到 60–90 天的 Canary 上，算出来的 PSR 只有 0.755 / 0.802——远达不到 0.95 的判定线。任何“Canary 跑了一个季度，夏普 2.0，可以加仓”的决策，本质是在读噪声。

此外 Lo（2002，*Financial Analysts Journal* 58(4)）证明：**正自相关下，朴素的 $\sqrt{q}$ 时间聚合会系统性高估年化夏普与其显著性**。策略收益在实盘中常因持仓重叠、流动性聚集、止损串行触发而呈正自相关，于是短窗口估出的“高夏普”被双重放大：样本本来就短，聚合公式又把方差压得比真实更小。

### 2.2 Canary 该测的是执行滑点

执行侧的问题尺度完全不同。在已知单笔滑点标准差 $\sigma = 5$ bps 假设下，对“单笔滑点均值是否从 0 上移到 $\Delta$”做单侧 z 检验（$\alpha = 0.05$、power $1-\beta = 0.80$，故 $z_\alpha + z_\beta = 2.4865$；若 $\sigma$ 需从样本估计改用非中心 $t$ 检验，样本需求略增至 41 / 156 笔）：

$$n = \left\lceil \left(\frac{(z_\alpha + z_\beta)\,\sigma}{\Delta}\right)^2 \right\rceil$$

| 待检测的滑点恶化 | 所需成交笔数 |
| :--- | ---: |
| $+2$ bps | **39 笔** |
| $+1$ bp | **155 笔** |

结论清晰：**执行层的 2 bps 恶化只需约 39 笔成交就能以 80% 功效检出，而夏普的显著性需要数百个交易日**。因此 Canary 的晋级门槛应写成“滑点均值与分布、成交率、拒单率、部分成交占比”，而不是“Canary 夏普 > X”；夏普相关的判定全部推迟到 Scaling 档位，用 MinTRL 作为最低观察期。

---

## 3. 在线衰减检测：SPRT 与向下 CUSUM

### 3.1 Wald SPRT

Wald（1945，*Annals of Mathematical Statistics* 16(2)）的序贯概率比检验在给定错误率 $(\alpha, \beta)$ 下最小化期望样本量，阈值：

$$B = \ln\frac{\beta}{1-\alpha} < 0 < A = \ln\frac{1-\beta}{\alpha}$$

$\alpha = 0.05$、$\beta = 0.10$ 时 $A = \ln(0.90/0.05) = +2.8904$、$B = \ln(0.10/0.95) = -2.2513$。单位方差高斯的对数似然增量：

$$\Delta\Lambda_n = (\mu_1 - \mu_0)\left(z_n - \frac{\mu_0 + \mu_1}{2}\right)$$

**符号自检**：设 $H_0{:}\ \mu_0 = 0$（策略有效），$H_1{:}\ \mu_1 = -0.5$（衰减，单位标准差）。若真实已在 $H_1$，取 $z_n = \mu_1 = -0.5$，则

$$\Delta\Lambda_n = (-0.5)\left(-0.5 - \frac{0 + (-0.5)}{2}\right) = (-0.5)(-0.25) = +0.125 > 0$$

增量为正，$\Lambda_n$ 被推向 $A > 0$，从而**拒绝 $H_0$（判定衰减）**——方向与直觉一致。在 $H_1$ 下每观测（日度收益）期望增量为 $+0.125$，需 $2.8904 / 0.125 = 23.12$，即期望上在**第 24 个观测**越过 $A$；而在 $H_0$ 下期望增量为 $-0.125$，单次检验误判概率严格受 $\alpha$ 约束。**工程边界**：SPRT 是到达 $A$ 或 $B$ 即终止的一次性序贯检验（在 $H_0$ 下约 18 个观测触达 $B$）；若把它当作长期在线监控、每次触 $B$ 就立即重启（一年约重启十余次），累计年度误报率会膨胀至 $1 - (1-\alpha)^m$ 量级。因此**SPRT 适合事前注册的固定评估窗口**，而持续运行监控应交由 Page CUSUM。

### 3.2 Page 向下 CUSUM

Page（1954，*Biometrika* 41(1/2)）的单侧向下表格 CUSUM（持续在线监控主力）：

$$C_t^- = \max\left(0,\ C_{t-1}^- + (\mu_0 - k - z_t)\right),\quad C_0^- = 0,\quad k = \frac{\mu_0 - \mu_1}{2}$$

**符号自检与误报间隔**：$\mu_0 = 0$、$\mu_1 = -0.5$ 时 $k = 0.25$。若 $z_t = \mu_1 = -0.5$，每观测期望漂移为 $+0.25 > 0$，$C_t^-$ 单调上升直至越过 $h > 0$（纯漂移尺度 $h=4/5$ 约 16/20 个观测）；若 $z_t = 0$（无衰减），漂移为 $-0.25$，被 $\max(0,\cdot)$ 压回 0。但按 Siegmund 近似，单位正态下 $k=0.25$ 取 $h=4 / 5$ 时无故障平均误报间隔 $\text{ARL}_0$ 仅约 **77 / 142 个观测**（日频下每年易误报数次）；若需更低年误报率，可取 $k = 0.5, h = 5$（$\text{ARL}_0 \approx 938$ 个观测，参见 [市场体制识别与结构断点检验：HMM、CUSUM 与波动率分层](../03-backtesting-validation/regime-detection-and-structural-breaks.md)）。每次触发报警并降档后，须将 $C_t^-$ 显式重置为 0，在降低后的敞口档位重新累积证据。

工程约束（两条都容易踩）：

- **先标准化再喂检验**：$z_t = r_t / \hat{\sigma}_t$，波动率用因果估计（$t-1$ 及之前的样本），否则波动率骤升会被误判为均值下移；
- **SPRT 的 $(\alpha,\beta)$ 与 CUSUM 的 $h$ 必须在孵化期之前写死**，不能看到报警频率后再调——那等于用同一批数据既拟合又验证。

### 3.3 短窗统计盲区：21 天 t/KS 检验为何检不出衰减

> **核心判断**：用一个月（21 个交易日）对五年数据做 t 检验或 KS 检验，检不出真实衰减是统计功效不足的高概率结果（原文参数下双侧 5% 功效约 5%，未拒绝概率约 95%），不是衰减不存在的证据；把 21 天二元检验当开关，一型/二型错误极不对称。

以下为模拟口径而非市场实证：设策略真实年化漂移 10%、年化波动 20%，先模拟约 5 年（1,260 个交易日）日收益，随后 21 个交易日漂移降为 0、波动仍为 20%。

| 量 | 数值 |
| :--- | :--- |
| 样本量对比 | $n_1 \approx 1260$ vs $n_2 \approx 21$ |
| 日噪声 | $20\%/\sqrt{252} \approx 1.26\%$ |
| 日漂移（10% 年化） | $0.10/252 \approx 0.04\%$ |
| 日 Sharpe | $0.04/1.26 \approx 0.03$ |
| Welch t 检验 | $p = 0.12$（$t \approx -1.6$），不显著 |
| Kolmogorov–Smirnov 检验 | $p = 0.37$，比 t 检验更无功效 |
| 样本翻倍（约两个月） | $p \approx 0.06$，仍不显著 |
| 同一模拟中“死月”实际收益 | $+7.5\%$，仍击败前五年 93% 的月份 |
| 月度波动换算 | 约 $5.8\%$ 标准差（$+7.5\% \approx 1.3\sigma$） |
| 好月期望收益（漂移 10%） | 约 $+0.8\%$ |
| 3,000 次模拟中位收益 | 约 $-0.06\%$，P90 约 $+7.4\%$ |
| 3,000 次模拟击败历史月份比例 | 50% 的模拟击败 45% 历史月；16% 击败 80%；7.5% 击败 90% |

机制解读：漂移 0.04%/日相对 ±1% 级日噪声过小，KS 检验只看分布形状差异、对小均值平移功效低于 t 检验；而 20% 年化波动对应约 5.8% 月度标准差，零漂移月份也能凭随机波动跑出 +7.5% 的“第二好月份”。二型错误（真实已失效却当噪声继续持有）比一型错误更贵，因为资本按几何级数衰减而非线性。

工程结论：

1. **不做 21 天二元 t/KS 检验**：短窗证据不应被用来宣布“策略死/没死”。
2. **改用序贯/贝叶斯视角**：按日更新漂移信念（原文口径）；短窗止血靠 3.2 节 CUSUM 规则化减半，贝叶斯后验用于跨季资金权重（见第 4 节），而非一次检验后的开关。
3. **模拟限定**：以上数值均为演示性模拟参数，不能反过来当作市场实证，也不能说“证明策略不会失效”。

---

## 4. 贝叶斯收缩：把“衰减证据”转成仓位，而非二元开关

把策略年化夏普视为待估参数，先验 $\mu \sim N(\mu_0, \tau^2)$，观测 $\hat{SR} \sim N(\mu, s^2)$（$s$ 为样本标准误），正态-正态共轭给出：

$$\mu \mid \hat{SR} \sim N\!\left(\frac{\mu_0/\tau^2 + \hat{SR}/s^2}{1/\tau^2 + 1/s^2},\ \frac{1}{1/\tau^2 + 1/s^2}\right)$$

代入 $\mu_0 = 1.5$、$\tau = 0.8$（$\tau^2 = 0.64$）、$\hat{SR} = 0.2$、$s = 0.5$（$s^2 = 0.25$）：

- 后验均值 $= (1.5/0.64 + 0.2/0.25) / (1/0.64 + 1/0.25) = 3.1438 / 5.5625 \approx 0.565$
- 数据权重 $= (1/0.25) / 5.5625 \approx 0.719$，后验标准差 $\approx 0.424$

含义：在多年实盘尺度下（$s = 0.5$ 对应年化夏普估计约需 4 年、1,000+ 交易日样本），低迷观测把估计从 1.5 拉到 0.565 而非直接砸到 0.2；按 $\text{size} \propto \max(0, \mu_{\text{post}})$ 缩放（低于 0 即清零），敞口降至先前的约 38%。注意时间尺度区分：**在 16–24 个日度观测的短窗 CUSUM 报警时刻，数据精度权重仅约 4%–5%，不足以单靠贝叶斯后验完成大幅缩仓**——因此短窗快速止血靠第 3 节 CUSUM 规则化减半，跨季/跨年长期资金权重再交由贝叶斯收缩平滑调整，避免“再看看”式拖延或单次错杀。

---

## 5. 人工干预双账本

### 5.1 为什么必须记账：算法厌恶是被实验证实的人性

Dietvorst、Simmons 与 Massey（2015，*Journal of Experimental Psychology: General* 144(1)）在 5 个有偿预测实验中一致发现：决策者在**看到算法出错之后**，对算法的信心下降速度远快于对人类的信心下降，并宁愿改用表现更差的人类判断。将其映射到交易台的行为假设是：系统连续亏损几天后，操作员的手动干预冲动会显著上升，而临时主观判断所掌握的增量信息未必优于系统。

### 5.2 “系统 vs 人”的可得证据与误读边界

Harvey、Rattray、Sinclair 与 Van Hemert（2017，*Journal of Portfolio Management* 43(4)）用 HFR 数据库中 1996–2014 年的 9,137 只基金（净费后）比较系统化与主观基金：

- **宏观基金**：系统化基金年化**原始**均值收益 **4.9%**（年化波动 10.9%），主观宏观基金为 **1.6%**（年化波动 5.1%）；
- **股票基金**：主观基金更高的**原始**收益主要来自更高的被动股票市场 beta 暴露，系统化基金的风险调整后 appraisal ratio 与之相当或略高。

必须写清的两点：

1. 4.9% 与 1.6% 是**原始年化均值收益**，不是因子调整后的 alpha；波动差异（10.9% 对 5.1%）说明两者风险预算完全不同，直接比较原始收益是误导；
2. HFR 存在自愿报送与生存者偏差，且该研究比较的是**基金类别**，不是单只基金内部的日内干预账本——因此它既不能证明“系统化必然更优”，也不该被用来支持任何关于“人工干预拖累 XX bps”的具体数字。这类数字若无法追溯到一手账本，就应当从决策材料里删掉。

### 5.3 双账本协议

| 账本 | 内容 | 用途 |
| :--- | :--- | :--- |
| `Ledger_Shadow_Pure` | 纯系统信号在**相同延迟模型与实际可成交量**下应下的单、应得的成交与盈亏（反事实） | 提供可比的“无干预基线” |
| `Ledger_Live_Actual` | 实际下单、实际成交、实际盈亏（含所有人工干预） | 真实业绩与风控依据 |

干预必须开**预登记工单**：时间戳、操作员、`reason_code`（数据异常/风控触发/主观判断/客户指令）、期望方向与幅度、失效时间（自动过期回收权限）。分析时按 `reason_code` 与市场状态分层，计算

$$
\text{Override PnL} = \text{Live\_Actual} - \text{Shadow\_Pure}
$$

并对该差值做与第 3 节相同的序贯检验（把每次干预视作一次独立事件观测）。三条治理规则：

1. **同类干预累计为负且通过 CUSUM 阈值 → 收回该类干预权限**，而不是“下次注意”；
2. **同类干预累计为正也要条件化**：若只在崩盘周为正，不得把结论外推到常态周；
3. **禁止把干预收益与调仓收益混算**：当干预与计划调仓落在同一时间窗，必须先在 `Shadow_Pure` 里复现“若不干预，计划调仓会怎样成交”，再做差，否则会把计划收益算成干预功劳（或反之）。

---

## 6. 失效模式与边界

1. **用 Canary 判夏普**：60–90 天的 PSR 只有 0.75–0.80，把噪声当能力，加仓过快。
2. **用 $\sqrt{q}$ 聚合未经自相关校正**：持仓重叠型策略的年化夏普被系统性高估，MinTRL 被低估。
3. **门槛事后调参**：SPRT 的 $A/B$、CUSUM 的 $h$ 在看到报警频率后修改，等价于用同一份数据既拟合又检验。
4. **$\mu_0$ 被污染**：参考均值取自孵化期同一批数据（甚至同一段回测），衰减检验从一开始就偏向“无衰减”。
5. **报警即清仓**：跳过后验收缩档位，把一次可恢复的衰减变成永久性错杀；反之“再看看”式拖延会把可减半的敞口拖成满仓亏损。
6. **干预记账口径错误**：干预与调仓重叠时不做反事实复现，归因符号可能整体反号。
7. **把类别级研究当单策略证据**：用 HFR 的宏观基金原始收益差去论证“我们该不该允许手动减仓”，属于证据层级错配。

边界：本卡给出的是**决策结构**，不是收益承诺。所有阈值（1%–5% 的 Canary 敞口、40 笔、$h = 4\text{–}5$、PSR 门槛）都是需要按自身换手率、成本结构与风险预算标定的工程参数；标定过程本身要留档，否则它会变成下一轮过拟合的入口。

---

## 关联卡片

- [回测上线前检查清单](../03-backtesting-validation/preflight-checklist.md)
- [分层回撤熔断机制 vs 净值曲线择时陷阱](../05-risk-portfolio/drawdown-circuit-breakers-and-exit.md)
- [超越夏普：Sortino、Calmar、Omega、Ulcer Index 与盈亏期望拆解](../03-backtesting-validation/risk-adjusted-metrics-deep-dive.md)
- [市场体制识别与结构断点检验：HMM、CUSUM 与波动率分层](../03-backtesting-validation/regime-detection-and-structural-breaks.md)
- [实盘策略升级、参数热切换与灰度回滚变更规范](../08-agent-workflows/production-strategy-change-control.md)
- [滚动前推 WFO 与组合清除交叉验证 CPCV](../03-backtesting-validation/walk-forward-and-cpcv.md)
- [案例拆解：Nefedov (2026) 加密因子夏普幻觉、消融阶梯与容量冲击](../07-postmortems-cases/case-nefedov-2026-illusory-sharpe.md)
- [Alpha 工厂因子池治理：全生命周期状态机、拥挤衰减检测与动态合成的过拟合边界](alpha-factory-factor-lifecycle-and-dynamic-weighting.md)
