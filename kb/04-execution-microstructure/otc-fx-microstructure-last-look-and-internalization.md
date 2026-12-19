---
id: exec-otc-fx-microstructure-last-look-and-internalization
title: "OTC 外汇微结构：Last Look 期权、聚合器泄漏与做市商内部化"
domain: 04-execution-microstructure
subdomain: fx-microstructure
kind: concept
markets: [currencies]
tags: [fx, otc-microstructure, last-look, internalization, aggregator, liquidity-fragmentation, adverse-selection, fx-global-code]
evidence: peer-reviewed
updated: 2026-12-17
summary: "OTC 外汇碎片化于 75+ 场所：Last Look 是持有窗口拒单期权，聚合器扫单会泄漏足迹并引发赢家诅咒，做市商在客户流内部化与主场所外部化间权衡。"
sources:
  - "Oomen, R. C. (2017a). Execution in an aggregator. Quantitative Finance, 17(3), 383-404."
  - "Oomen, R. C. (2017b). Last look. Quantitative Finance, 17(7), 1057-1070."
  - "Butz, M. & Oomen, R. C. (2019). Internalisation by electronic FX spot dealers. Quantitative Finance, 19(1), 35-56."
  - "Cartea, A., Jaimungal, S. & Walton, J. (2019). Foreign Exchange Markets with Last Look. Mathematics and Financial Economics, 13(1), 1-30."
  - "Evans, M. D. D. & Lyons, R. K. (2002). Order Flow and Exchange Rate Dynamics. Journal of Political Economy, 110(1), 170-180."
  - "GFXC (2021, 2024/2025 updates). FX Global Code Principle 17 & Disclosure Cover Sheets."
  - "Schrimpf, A. & Sushko, V. (2019). FX trade execution: complex and highly fragmented. BIS Quarterly Review, Dec 2019, 39-51; & BIS Markets Committee (Oct 2020), FX execution algorithms and market functioning, Markets Committee Papers No. 13."
---

# OTC 外汇微结构：Last Look 期权、聚合器泄漏与做市商内部化

> **核心判断**：OTC 外汇是 75+ 个报价场所与银行内部化账簿叠加的分层市场，**报价价差不再等于真实执行成本**。Last Look 本质是流动性提供方（LP）在持有窗口内免费持有的拒单期权；聚合器同时向多个 LP 发单会留下扫单足迹并触发赢家诅咒；大型做市商则用客户流内部化替代主场所外部化对冲。执行质量必须按“报价价差 + 拒单概率 × 拒单后逆向变动”审计，不能被窄报价价差迷惑。

---

## 1. OTC 外汇碎片化拓扑：Primary CLOB、Dealer Streams 与内部化格局

OTC 外汇没有一个统一中央限价簿，而是由三层报价与撮合结构拼成的碎片化网络：

| 层级 | 参与主体与报价方式 | 可见性 | 主要执行风险 |
| :--- | :--- | :--- | :--- |
| **Primary CLOB** | 银行间电子中央限价簿上的公开可成交报价 | 成交与部分深度可见 | 延迟套利、扫单足迹扩散、流动性瞬时抽离 |
| **Dealer Streams** | 单家做市商对客户的连续双边流式报价 | 仅双边可见 | 拒单/Last Look、报价滞后、非对称滑点 |
| **Internalisation Book** | 做市商以自有客户流与库存互相抵消 | 不公开 | 内部化阈值与库存风险、对客户流毒性的选择偏差 |

Schrimpf & Sushko (2019, *BIS Quarterly Review*, Dec 2019, 39–51) 基于 2019 年 BIS 三年期调查指出，全球外汇日均成交额约 **\$6.6T/日**、报价与执行分布于 **75+** 个场所，同时银行间电子即期成交占比已**跌破 1/3**。份额下降并非因为电子化倒退，而是两个结构性迁移：一是做市商把大量客户单在自己的内部化账簿中相互抵消，不再把每笔客户流都送到银行间主场所；二是非银行自营交易商（non-bank PTFs）在电子即期流中占据更重要位置。BIS Markets Committee (Oct 2020, Markets Committee Papers No. 13) 进一步把执行算法、风险向买方转移、扫单足迹泄漏与 2020 年 3 月压力场景纳入同一分析框架：当流动性提供高度依赖算法与分层场所时，压力期的流动性会被迅速重新定价与撤回。

对量化研究而言，这一拓扑决定了**订单流与汇率的映射不是恒定弹性**。Evans & Lyons (2002, *Journal of Political Economy*, 110(1), 170–180) 在 1996 年欧元前的银行间 DM/USD 样本中发现，日度银行间订单流对日收益方差的 $R^2$ 超过 $60\%$，而纯宏观变量回归不足 $10\%$；样本中约 \$1B 的净美元买单对应 DM/USD 约 0.5%（50 bps）的变动。该数量级只属于 1996 年欧元前、电子化早期、银行间集中传递的特定样本：它证明了订单流是汇率短期价格发现的核心载体，但**不能**把“每 \$1B 推动 50 bps”直接外推到现代高度内部化、场所分散、非银行参与度更高的外汇市场，也不能套用到其他货币对。

碎片化拓扑对研究设计有三点直接约束：

- **成交场所来源必须标注**：同一货币对在 Primary CLOB、Dealer Streams 与内部化账簿上的成交只是同一总订单流的不同切片，把其中之一当作全市场流量会低估或扭曲价格冲击估计；
- **内部化造成选择偏差**：做市商优先内部化低毒性或可抵消的客户流，送到 Primary CLOB 的剩余流平均毒性更高，因此用公开 CLOB 成交估计的逆向选择系数不能直接代表全部客户流的平均成本；
- **压力期流动性弹性会变**：当市场承压时，做市商扩大内部化保留、减少主场所报价深度，按平静期校准的滑点与冲击模型会低估尾部成本，BIS Markets Committee (Oct 2020) 对 2020 年 3 月压力与执行算法足迹的讨论正是针对这一机制。

---

## 2. Last Look 经济学：持有窗口期权定价与双场所均衡

Last Look 指 LP 收到可成交报价请求后，在成交前保留一段短暂持有时间（hold time）$\tau_{\text{LL}}$，并可在最终成交前拒绝该笔订单的规则。若只把它理解为“防范陈旧报价”，会漏掉它的核心金融属性：**拒绝权是 LP 免费获得的一份期权**。

### 2.1 统一符号与买方发起交易的拒单期权

固定符号约定：考虑一笔**买方发起**的即期交易，taker 在 $t_0$ 以 LP 的卖价报价 $P_{\text{quote}}$ 买入基础货币；LP 在 $t_0+\tau_{\text{LL}}$ 观察参考价格 $S_{t_0+\tau_{\text{LL}}}$ 并决定接受或拒绝。定义 LP 方向的不利变动为：

$$
\Delta S(\tau_{\text{LL}}) = S_{t_0+\tau_{\text{LL}}} - P_{\text{quote}}
$$

当 $\Delta S > 0$ 时，市场价格已高于 LP 的卖价，LP 按原报价成交将亏损；因此**非对称 Last Look** 在 $\Delta S > \delta_r$ 时拒单，LP 获得的拒单期权价值为：

$$
V_{\text{LL}}^{\text{asym}}(\tau_{\text{LL}}, \delta_r) = \mathbb{E}\left[\left(\Delta S(\tau_{\text{LL}}) - \delta_r\right)^+\right]
$$

其中 $\delta_r \ge 0$ 为 LP 允许的价格容忍阈值（与价格同单位，通常以 bps 表示），$(x)^+ = \max(x, 0)$。若卖方发起交易，符号方向相反：LP 在 $\Delta S = P_{\text{quote}} - S_{t_0+\tau_{\text{LL}}} > \delta_r$ 时拒单，推导完全对称。

在**零漂移高斯近似** $\Delta S(\tau_{\text{LL}}) \sim \mathcal{N}(0, \sigma^2 \tau_{\text{LL}})$ 下，令 $s = \sigma\sqrt{\tau_{\text{LL}}}$、$d = \delta_r / s$，标准正态下尾积分给出：

$$
V_{\text{LL}}^{\text{asym}}(\tau_{\text{LL}}, \delta_r) = s\left[\phi(d) - d\left(1-\Phi(d)\right)\right]
$$

其中 $\phi$ 与 $\Phi$ 分别为标准正态密度与分布函数。量纲检查：$s$ 与 $\delta_r$ 同为价格单位，$d$ 无量纲，因此期权价值与瞬时波动幅度 $\sigma\sqrt{\tau_{\text{LL}}}$ 成线性缩放。**数值核验（Check 0）**：取 $\delta_r = 0$，则 $d = 0$、$\phi(0) = 1/\sqrt{2\pi} \approx 0.399$、$1-\Phi(0)=0.5$，故 $V_{\text{LL}}^{\text{asym}} = s/\sqrt{2\pi} \approx 0.399\,\sigma\sqrt{\tau_{\text{LL}}}$；再取具体值 $s = 4$ bps、$\delta_r = 2$ bps（$d=0.5$），有 $\phi(0.5) \approx 0.3521$、$1-\Phi(0.5) \approx 0.3085$，代入得 $V \approx 4 \times (0.3521 - 0.5 \times 0.3085) \approx 0.79$ bps，低于零阈值下的 $1.60$ bps，方向与“阈值越高、期权价值越低”一致。该式是机制标定而非实证常数：真实市场存在漂移、跳跃、随机波动率与 LP 在持有窗口内获得的信息，不能直接把高斯公式当作成交数据拟合。

### 2.2 对称与非对称拒单规则

若采用**对称**拒单规则 $|\Delta S(\tau_{\text{LL}})| > \delta_r$，LP 在不利方向（$\Delta S > \delta_r$，规避亏损）与有利方向（$\Delta S < -\delta_r$，放弃盈利）越过阈值时均拒单。在零漂移高斯近似 $\Delta S \sim \mathcal{N}(0, s^2)$ 与相同阈值下，双边拒单概率翻倍：

$$
P_{\text{reject}}^{\text{sym}}(\tau_{\text{LL}}, \delta_r) = \mathbb{P}\!\left(|\Delta S| > \delta_r\right) = 2\left(1 - \Phi(d)\right) = 2\,P_{\text{reject}}^{\text{asym}}(\tau_{\text{LL}}, \delta_r)
$$

但 LP 规避上尾亏损与放弃下尾盈利恰好抵消，因此对称规则下 LP 的净期权期望值为零（$\mathbb{E}[\Delta S \cdot \mathbf{1}_{|\Delta S| > \delta_r}] = 0$），本质从“单边免费期权”转为**双边尾部方差截断**。但在真实协议比较中，不能只停留在零漂移假设：Oomen (2017b, *Quantitative Finance*, 17(7), 1057–1070) 指出，一旦 taker 订单流本身对 LP 施加显著逆向选择（成交到达条件下的价格漂移倾向于 $\Delta S > 0$），上尾拒单发生频率远高于下尾，对称与非对称 Last Look 之间的执行成本差距会迅速收窄，真正主导执行成本的是**协议结构与持有时间**。换言之，LP 只要保留足够长的持有窗口观察市场变动，即使名义上采用对称校验，taker 面临的拒单与追单成本仍可能很高。

### 2.3 双场所均衡：Last Look 何时是“诚实陈旧报价保护”

Cartea, Jaimungal & Walton (2019, *Mathematics and Financial Economics*, 13(1), 1–30) 用双场所均衡模型刻画了两类交易者与两类场所的互动：延迟套利者（latency arbitrageurs, LA）追逐陈旧报价，慢速交易者（slow traders, ST）提供流动性需求。其事件顺序与机制为：

1. 公共参考价格先变动，非 Last Look 场所上的旧报价尚未更新；
2. LA 抢先击中旧报价，在非 Last Look 场所上赚取无风险价差；
3. 非 Last Look 场所的做市商为覆盖 LA 的逆向选择，被迫**系统性拉宽报价价差**；
4. Last Look 场所的 LP 可在持有窗口内拒绝已被证明陈旧的报价，受 LA 冲击更小，因而可报出更窄价差；
5. 当 Last Look 被用于诚实的陈旧报价保护时，慢速交易者会被更窄价差吸引到 Last Look 场所。

这一均衡的边界同样清楚：若 LP 把 Last Look 变成针对慢速交易者的单边拒单期权，窄价差会被拒单成本抵消甚至倒挂；模型中的均衡点差倍数不能被当作真实 ECN 或银行平台的实测统计。

### 2.4 GFXC FX Global Code Principle 17：自愿行业准则而非法律强制

全球外汇市场委员会（GFXC）发布的 *FX Global Code* 第 17 条（Principle 17）专门约束 Last Look：2021 年 7 月更新、2024 年 12 月与 2025 年 1 月更新及配套 Disclosure Cover Sheets 要求签署方把 Last Look 限定于**有效性检查与价格检查**，不鼓励非对称检查，禁止 LP 在持有窗口内利用客户订单信息交易，并要求明确披露**持有时间、对称/非对称安排与拒单指标**。必须强调：FX Global Code 是**自愿行业准则**，不是具有法律强制力与罚则的监管规则；签署或声明遵守不等于自动合规，也不能替代逐 LP 的实测 TCA。

### 2.5 持有时间与拒单阈值的比较静态

从 §2.1 的零漂移高斯近似可以读出两个清晰方向：

- **持有时间越长，期权价值越高**：$V_{\text{LL}}^{\text{asym}}$ 与 $\sigma\sqrt{\tau_{\text{LL}}}$ 成正比；若持有时间变为原来的 4 倍，期权价值按 $\sqrt{4}=2$ 倍放大。这个平方根缩放只在零漂移高斯近似下成立，真实市场存在均值回归、跳跃与漂移，不能把该缩放当作实测定律；但它足以说明不同持有窗口的 LP 报价不能直接横向比较，也解释了 GFXC 为何强制披露持有时间。
- **拒单阈值越高，期权价值越低**：$d = \delta_r / s$ 增大时 $\phi(d) - d(1-\Phi(d))$ 单调下降，LP 若提高容忍阈值，就必须通过更宽报价价差补偿或承担更多逆向选择；反之，LP 可通过压低名义价差并设置低拒单阈值，把成本转移到拒单外部性中。
- **对称与非对称的成本差距依赖 taker 订单流**：Oomen (2017b) 指出，当 taker 自身流具有逆向选择时，对称与非对称规则的成本差会收窄，持有时间与协议细节更关键；因此比较两类协议必须在同一 taker 订单流、同一持有时间下做模拟或实测，不能只比较规则名称。
- **买卖方向需分别核算**：卖方发起的交易把 $\Delta S$ 换成 $P_{\text{quote}} - S_{t_0+\tau_{\text{LL}}}$，期权形式相同但触发方向相反；双边询价时不能把买方发起场景的拒单率直接套用到卖方发起场景。

---

## 3. 聚合器扫单信息泄漏与做市商内部化/外部化决策

### 3.1 聚合器扫单：同时询价如何变成足迹泄漏与赢家诅咒

OTC 外汇 taker 常通过聚合器（aggregator）把一张市价单同时路由给多个 LP，希望获得最优报价。Oomen (2017a, *Quantitative Finance*, 17(3), 383–404) 的聚合器执行模型揭示了这种“并发询价”的副作用：

- **成交率并非独立**：多个 LP 各自只看到订单的一部分或同一请求，先成交的 LP 会推动市场价格，后到的 LP 面对已经移动的价格，倾向于拒单或给出更差成交；
- **赢家诅咒（winner's curse）**：最终成交的 LP 往往是对手流毒性判断最乐观、或报价更新最慢的一方，taker 成交的价格因此系统性包含逆向选择；
- **扫单足迹（footprint）泄漏**：多 LP 同时收到同一方向的询价，会让市场参与者推断还有未完成的大单，后续流动性报价会撤回或提前移动，形成“扫单越急、成本越高”的反馈；
- **碎片化代价**：把一张单拆成多个场所可降低单点冲击，但会增加同时暴露意图的场所数量，成交率、逆向选择与泄漏三者的权衡取决于场所数量、单笔规模与报价机制。

因此，聚合器上的“最优报价”只是发出询价时的表面价格，真实成本必须包含拒单、成交延迟与后续冲击；把聚合器成交率或逆向选择系数当成通用常数，会忽略场所结构与订单流毒性的变化。

### 3.2 做市商内部化 vs 外部化：客户流抵消、报价偏斜与库存时间尺度

Butz & Oomen (2019, *Quantitative Finance*, 19(1), 35–56) 的电子即期做市商库存模型把做市商处理客户订单的选择拆成两条路径：

| 路径 | 机制 | 收益 | 代价与约束 |
| :--- | :--- | :--- | :--- |
| **内部化（Internalisation）** | 用后续客户反向流抵消库存，并通过**报价偏斜（quote skewing）** 引导客户流向有利于平仓的方向 | 省去主场所外部化的价差、费用与冲击，避免向主场所暴露订单足迹 | 承担库存价格风险与客户流逆向选择；需要足够密集的反向流 |
| **外部化（Externalisation）** | 到 Primary CLOB 等主场所主动对冲净库存 | 快速转移库存风险，不依赖后续客户流 | 支付主场所价差、显性费用与市场冲击，并泄漏库存/订单信息 |

模型的关键比较静态结论是：**内部化可行的时间窗口与客户流到达率 $\lambda_c$ 成反比**（量级上 $\propto 1/\lambda_c$）。给定需要消化的库存规模，客户流越密（$\lambda_c$ 越大），等待后续反向客户流抵消库存的期望时间越短，做市商可更少地付外部化成本；客户流越稀，库存暴露时间越长，越容易被迫在 Primary CLOB 外部化对冲。做市商同时用报价偏斜调节客户流方向与库存，而不是被动等待流自然反向。

### 3.3 拒单调整后的有效成本核算

把 §2 的 Last Look 与 §3.1 的聚合器现实合起来，taker 评估单个 LP 时不能只看报价价差。以发单时刻中间价 $\text{mid}(t_0)$ 为锚，将所有项统一到 **bps** 量纲。若将拒单后替代成交时刻 $t_{\text{repl}}$ 的中间价不利变动定义为 $\text{AdverseMove}(t_{\text{repl}}) := \text{mid}(t_{\text{repl}}) - \text{mid}(t_0)$（买方发起方向，卖方取反），并在两条简化假设下——① 替代成交支付的半价差与原报价 $s_{\text{quoted}}$ 近似相等；② 暂忽略成交腿的短期 Markout（完整口径为 $(1-P_{\text{reject}})\,[s_{\text{quoted}} + \mathbb{E}[\text{Markout}\mid\text{fill}]] + P_{\text{reject}}\,\mathbb{E}[\text{ReplCost vs mid}(t_0)\mid\text{reject}]$）——则有效成本可近似写为：

$$
\text{EffectiveCost} \approx s_{\text{quoted}} + P_{\text{reject}} \cdot \mathbb{E}\left[\text{AdverseMove}(t_{\text{repl}}) \mid \text{reject}\right]
$$

其中 $s_{\text{quoted}} > 0$ 是报价价差隐含的基准半价差成本（bps），$P_{\text{reject}} \in [0, 1]$ 是拒单概率。在非对称 Last Look 或带逆向选择流的对称 Last Look 下，$\mathbb{E}[\text{AdverseMove}(t_{\text{repl}}) \mid \text{reject}] > 0$（而在零漂移对称 Last Look 下，由 §2.2 知上下尾对称抵消、该期望趋近 0，但买方仍承担有利方向被拒的机会成本）。**数值核验（Check 0）**：若某 LP 报 $s_{\text{quoted}} = 1$ bp，但 $P_{\text{reject}} = 0.2$、拒单条件下的平均中间价不利变动为 $5$ bps（且替代成交半价差仍约 $1$ bp），则有效成本约 $1 + 0.2 \times 5 = 2$ bps，高于另一家报价价差 $1.5$ bps 但几乎不拒单的 LP。这也解释了为什么“窄报价价差”可能是吸引 taker 的诱饵：LP 用窄价差提高询价命中率，再用拒单把逆向选择成本转回 taker。实际 TCA 核算必须直接使用完整的两腿口径，避免把替换价差与中间价变动重复计入。

---

## 4. 失效边界、实盘执行陷阱与审计清单

- **虚假窄价差 + 高拒单成本的螺旋**：只看报价面板上的 $s_{\text{quoted}}$ 选择 LP，会系统性奖励拒单率高的做市商；taker 越集中打向窄价差，LP 越有动机在持有窗口内拒掉不利成交，最终有效成本与成交等待时间双升。
- **多 LP 同时扫单的足迹暴露**：聚合器并行询价会让多个 LP 同时看到同一方向意图；在流动性偏薄时段，即使每家 LP 单独看都不大，合并足迹也足以推动价格并在后续报价中撤回流动性。大单应比较顺序执行、限价挂单与分时段拆分，而不是默认并发扫单。
- **LP 滥用持有窗口**：若 LP 在 $\tau_{\text{LL}}$ 内观察客户订单后调整报价或抢先交易，Last Look 就从陈旧报价保护退化为信息窃取；这正是 GFXC Principle 17 禁止在持有窗口内利用客户信息交易的原因。审计时应把“拒单率”和“拒单后价格路径”分开看，而不能只看平均成交价。
- **小型做市商照搬头部内部化阈值**：Butz & Oomen (2019) 的机制依赖客户流到达率 $\lambda_c$ 与流结构；头部做市商客户流密集、方向多元，期望抵消时间（$\propto 1/\lambda_c$）更短，因而可承受更高的内部化比例；小型做市商流稀薄且单边化，照搬其内部化比例会在压力期积累无法抵消的库存，最终被迫以最差价格外部化。
- **把自愿准则当作强制执行**：FX Global Code 的 Principle 17 与 Disclosure Cover Sheets 提供披露框架，但它是自愿行业准则；签约方仍可能在非对称性、拒单指标口径与持有时间披露上留下解释空间，taker 必须用自身订单数据做逐 LP 实测。
- **跨市场误用**：本卡的 Last Look、聚合器与内部化机制以 OTC 外汇的做市商—客户流结构为前提；美股 PFOF/Wholesaler 的规则约束、加密 CEX 的撮合与费率结构均不同，不能直接套用同一拒单模型或同一成本公式。

### 执行与 TCA 审计清单

- [ ] **逐 LP 拆分报价价差与拒单率**：按 LP、货币对、时段、订单规模分桶统计 $s_{\text{quoted}}$、$P_{\text{reject}}$ 与条件拒单后的价格路径，而不是只看全局平均成交价。
- [ ] **计算拒单后 Markout**：以拒单时刻参考价为锚，追踪替代成交或拒单后数秒至数分钟的价格变动，验证 $\mathbb{E}[\text{AdverseMove} \mid \text{reject}]$ 是否为正且稳定；拒单率低但拒单后 Markout 极差的 LP 同样在收取隐性期权费。
- [ ] **记录持有时间与对称性披露**：对照 GFXC Disclosure Cover Sheets 核对每个 LP 的 $\tau_{\text{LL}}$、检查类型与拒单统计口径，检查报价面板显示的价差是否与实测有效成本一致。
- [ ] **回放扫单足迹**：对聚合器并发询价与顺序询价做 A/B 回放，比较成交率、实现价差、拒单率与后续 1 分钟至 5 分钟冲击，确认并发询价是否在自身订单规模上制造了额外足迹。
- [ ] **内部化/外部化分账监控**：做市商侧按货币对与客户流方向监控内部化库存的年龄与外部化对冲触发器，确保内部化等待上限与自身 $\lambda_c$、库存限额匹配，而非照搬行业头部参数。
- [ ] **区分样本与市场边界**：引用 Evans & Lyons (2002) 的订单流弹性时注明 1996 年欧元前银行间样本；引用 Cartea et al. (2019) 的均衡点差时注明模型设定，不把理论倍数当作实盘统计。

---

## 关联卡片

- [FX 基准定盘微结构：东京 Nakane、ECB 与伦敦 WMR 16:00 的三定盘日内节律](../02-strategies/currencies/fx-benchmark-fixings-gotobi-and-wmr.md)
- [伦敦开盘区间突破与跨时区流动性释放](../02-strategies/currencies/london-session-breakout.md)
- [跨资产日内季节性、宏观公告盘口抽离与周末跳空边界](../02-strategies/multi-asset/intraday-seasonality-macro-withdrawal-and-weekend-gaps.md)
- [整数关口止损簇与真假突破盘口辨别：补单率、OFI 衰减与 OI 分解](round-number-clustering-and-breakout-orderflow-discrimination.md)
- [Markout 曲线与逆向选择实证审计](markout-and-adverse-selection-audit.md)
- [美股订单路由、Wholesaler 内部化与 PFOF：价格改善、Make-Take 利益冲突与 Rule 605 审计](us-equity-order-routing-pfof-and-internalization.md)
- [ICT/SMC 量化形式化：FVG、PD Array、Killzone 与重绘审计](../09-indicators-factors/smart-money-concepts-fvg-ob.md)
- [暗池（ATS）与加密 Block RFQ 微结构](dark-pools-ats-pinging-and-crypto-rfq-adverse-selection.md)
- [做市商侧 RFQ 定价引擎：五态删失 Hit-Ratio、赢家诅咒与聚合器晋升门控](rfq-dealer-pricing-engine-hit-ratio-and-winners-curse.md)
- [做市引擎在线校准、队列价值与内部化带：强度拟合、改单迟滞与跨所对冲](mm-online-calibration-queue-value-and-internalization.md)
