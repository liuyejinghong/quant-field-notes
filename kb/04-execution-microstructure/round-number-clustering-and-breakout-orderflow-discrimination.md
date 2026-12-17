---
id: exec-round-number-clustering-and-breakout-orderflow-discrimination
title: "整数关口止损簇与真假突破盘口辨别：补单率、OFI 衰减与 OI 分解"
domain: 04-execution-microstructure
subdomain: order-flow
kind: concept
markets: [equities, futures, currencies, crypto-perp]
tags: [round-numbers, price-clustering, order-flow, breakout, liquidity-sweep, replenishment, ofi, open-interest]
evidence: empirical
sources:
  - "Harris, L. (1991). Stock Price Clustering and Discreteness. The Review of Financial Studies, 4(3), 389-415."
  - "Bhattacharya, U., Holden, C. W. & Jacobsen, S. (2012). Penny Wise, Dollar Foolish: Buy-Sell Imbalances On and Around Round Numbers. Management Science, 58(2), 413-431."
  - "Kuo, W.-Y., Lin, T.-C. & Zhao, J. (2015). Cognitive Limitation and Investment Performance: Evidence from Limit Order Clustering. The Review of Financial Studies, 28(3), 838-875."
  - "Biais, B., Hillion, P. & Spatt, C. (1995). An Empirical Analysis of the Limit Order Book and the Order Flow in the Paris Bourse. Journal of Finance, 50(5), 1655-1689."
  - "Large, J. (2007). Measuring the resiliency of an electronic limit order book. Journal of Financial Markets, 10(1), 1-25."
  - "Cont, R., Kukanov, A. & Stoikov, S. (2014). The Price Impact of Order Book Events. Journal of Financial Econometrics, 12(1), 47-88."
  - "Osler, C. L. (2003). Currency Orders and Exchange Rate Dynamics. Journal of Finance, 58(5), 1791-1819; Osler, C. L. (2005). Stop-Loss Orders and Price Cascades in Currency Markets. Journal of International Money and Finance, 24(2), 219-241（既有卡已审计，本文仅作交叉引用）"
updated: 2026-12-17
summary: "整数关口存在跨市场订单聚类与左位效应；突破瞬间用补单率、OFI 衰减、吸收效率与永续 Delta OI/强平占比四维可观测指标区分真突破与流动性扫荡，阈值须分场所校准。"
---

# 整数关口止损簇与真假突破盘口辨别：补单率、OFI 衰减与 OI 分解

> **核心判断**：整数关口不是玄学支撑阻力，而是可观测的订单聚类与左位效应；真假突破的分野不在“是否刺破”，而在突破后买卖盘与主动流能否延续。真突破表现为买盘上移补单、同向 OFI 延续、吸收效率正常或走强、永续合约 $\Delta\text{OI}$ 净增且强平占比低；流动性扫荡或挤空衰竭则表现为旧关口卖盘迅速重挂、OFI 衰减甚至反向、主动买盘被吸收墙吞没、以及 $\Delta\text{OI}$ 净减叠加高强平占比。四项指标是微观结构可观测假设，不是同行评审的普适胜率保证。

---

## 1. 整数关口聚类的跨市场顶刊实证

### 1.1 价格聚类为何存在：报价成本与认知左位效应

**Harris（1991，*RFS* 4(3)，389–415）**：价格聚类在粗粒度网格上降低谈判与报价成本；
当价格水平更高、波动率更大时，把价格离散到较粗网格能节省的交流与报价成本上升，因此聚类程度随价格水平与波动率提高。
这条机制解释了为什么整数关口在大盘中价股、股指期货与主要货币对上具有普遍性，但它只说明报价习惯与流动性为何聚集，**不能直接当作盈利信号**。

**Bhattacharya、Holden 与 Jacobsen（2012，*Management Science* 58(2)，413–431）**：在美股小数化时代抽取超过 1 亿笔随机股票交易，发现整数关口下方 1 美分（如 `.99`）存在超额买入、上方 1 美分（如 `.01`）存在超额卖出，且这种买卖不平衡随数字“整数程度”（roundness）单调增强。
作者将其归因于三类机制：左位效应（从 `1.99` 跨到 `2.00` 时首位数字跳变带来的感知断点）、阈值触发（止损、止盈与心理价位挂在整数附近）以及聚类截胡（cluster undercutting，抢在整数关口挂单簇前面 1 分钱成交）。
**外推边界**：`.99`/`.01` 的 1 美分偏移是美股小数化 tick 结构的产物，不能把同一幅度直接套到 tick size、最小跳价与合约乘数完全不同的期货或加密永续合约上；在这些市场应先按本地 tick 重新估计聚类半径与不平衡形态。

**Kuo、Lin 与 Zhao（2015，*RFS* 28(3)，838–875）**：使用台湾期货交易所（TAIFEX）账户级限价单数据，发现认知受限的散户投资者更倾向把限价单集中在整数关口，并且这些受限投资者的投资绩效系统性更差。
这说明整数关口的挂单簇不全是知情做市商的库存管理，也包含行为偏差驱动的可预测损失流；对做突破的执行者而言，这些挂单既是可扫的流动性，也是潜在的“接盘方”。

### 1.2 与 FX 止损簇证据的衔接

已有 [ICT/SMC 量化形式化：FVG、PD Array、Killzone 与重绘审计](../09-indicators-factors/smart-money-concepts-fvg-ob.md) 已完整审计 **Osler（2003，*JF* 58(5)，1791–1819；2005，*JIMF* 24(2)，219–241）** 关于止损单聚集在整数关口略外侧、触发后引发价格级联的证据，此处不重复展开。两者的分工是：Harris/Bhattacharya/Kuo 解释“为什么整数关口会有订单簇”，Osler 解释“簇被触发后为何出现级联”，而下一节讨论真正可操作的问题——**当价格瞬间刺破关口时，如何在盘口上区分真突破与流动性扫荡**。

| 研究 | 市场与数据 | 核心发现 | 外推边界 |
| :--- | :--- | :--- | :--- |
| Harris（1991） | 股票报价离散度 | 粗价格网格降低谈判/报价成本；聚类随价格水平与波动率上升 | 机制解释，不构成方向性交易信号 |
| Bhattacharya, Holden & Jacobsen（2012） | 美股小数化时代 >1 亿笔随机交易 | 整数下方 `.99` 超额买入、上方 `.01` 超额卖出，随 roundness 单调增强；左位效应、阈值触发、聚类截胡 | 1 美分偏移不可直接外推到不同 tick 的市场 |
| Kuo, Lin & Zhao（2015） | TAIFEX 账户级限价单 | 认知受限散户在整数关口聚集限价单，绩效系统性更差 | 不能推断所有机构在整数关口挂单均亏损 |
| Osler（2003/2005） | 外汇订单流与止损单 | 止损簇位于整数关口外侧，触发后产生价格级联 | 详见既有 SMC/FX 微结构卡，本文不重复 |

### 1.3 从整数聚类到突破判别的机制链条

把文献与盘口指标串成一条可检验的事件链，可避免把“整数关口”直接当方向信号：

1. **挂单聚集**：报价成本（Harris）与左位效应（Bhattacharya 等）让限价单、止损单与突破单在整数关口附近形成可观测簇。
2. **触发与扫单**：价格触及关口时，止损与突破市价单集中释放，瞬间消耗关口一侧的挂单并造成脉冲式成交与 OFI。
3. **信息 vs 流动性分叉**：信息驱动订单流让买卖两侧报价整体上移（Biais 等），流动性冲击则在成交后出现旧价位重挂与吸收墙（Large）。
4. **主动流与仓位验证**：突破后的 OFI 与 TFI 检验主动流是否延续，永续合约的 $\Delta\text{OI}$ 与强平占比检验这是新开仓推动还是空头回补/去杠杆。
5. **分类而非预测**：上述链条只把突破瞬间划分为“真突破 / 扫荡或挤空衰竭 / 不可判”，阈值与胜率必须在具体场所样本外标定。

---

## 2. 突破瞬间的四维可观测盘口判别体系（真突破 vs 流动性扫荡）

以下四项指标是**建立在 Biais et al. (1995)、Large (2007)、Cont et al. (2014) 与期货持仓量会计恒等式之上的可观测微观结构假设**，不是同行评审给出的突破胜率或阈值保证。
统一设定：向上突破关口 $P^*$ 的时刻为 $t_0$，突破耗用的卖盘成交量为 $V_{\text{consumed}}(t_0) > 0$，观测后窗为 $(t_0, t_0 + \Delta_{\text{post}}]$，突破前脉冲窗为 $(t_0 - \Delta_{\text{break}}, t_0]$。
事件顺序必须先固定：$t_0$ 的突破成交先消耗 $P^*$ 及上方挂单，随后才累计后窗的补单、OFI、吸收与 $\Delta\text{OI}$；后窗严格从 $t_0$ 之后起算，避免把突破当笔重复计入。向下突破时下述方向全部镜像（$R_{\text{ask}}$ 与 $R_{\text{bid}}$ 角色互换、TFI 与 OFI 取反、强平占比改用多头强平量），公式结构不变。

**最小数据前提**（任一缺失都会让对应维度退化为 N/A，而不是可以默认填 0）：

- 带交易所时间戳与序列号的 L2 盘口快照：用于计算 $\Delta Q_{\text{add}}$、$\bar{D}_{\text{top}}$ 与盘口事件 OFI，并核对是否存在丢包/缺口。
- 带主动方（aggressor side）标记的逐笔成交：用于计算 $V_{\text{consumed}}$、$\text{TFI}$ 与真实成交吸收，不能只用 K 线成交量替代。
- 同口径的持仓量快照与带方向标记的强平事件：用于计算 $\Delta\text{OI}$、$r_{\text{OI}}$ 与 $S_{\text{liq}}$；必须确认 OI 时间戳落在观测窗内。
- 统一的 UTC 事件时间与窗口定义：成交、盘口、OI、强平四类流按同一事件时间对齐，且窗口不重叠计数。

### 2.1 维度一：盘口补单率与弹性

Biais、Hillion 与 Spatt（1995，*JF* 50(5)，1655–1689）对巴黎证券交易所限价订单簿与订单流的研究区分了两类冲击：信息驱动的订单流会让**买卖两侧报价整体向成交方向移动**；流动性驱动的冲击则表现为成交后挂单向原价位回补。Large（2007，*JFM* 10(1)，1–25）进一步把电子订单簿的弹性度量为冲击后的补单过程与恢复时滞。把这一区分落成可观测比率：

$$R_{\text{bid}}(\Delta_{\text{post}}) = \frac{\Delta Q_{\text{add}}^{\text{bid}}(P \ge P^*)}{V_{\text{consumed}}(t_0)}, \qquad R_{\text{ask}}^{\text{reload}}(\Delta_{\text{post}}) = \frac{\Delta Q_{\text{add}}^{\text{ask}}(P \le P^* + k\cdot\text{tick})}{V_{\text{consumed}}(t_0)}.$$

量纲检查：分子分母都是同一数量单位（合约/股数），两个比率都无量纲；分母必须有 $V_{\text{consumed}}(t_0) > 0$，否则指标记为缺失而不做除零外推。$R_{\text{bid}}$ 衡量突破后是否有真实买盘把挂单上移到 $P^*$ 及以上形成新支撑；$R_{\text{ask}}^{\text{reload}}$ 衡量旧关口上方 $k$ 个 tick 内卖盘被吃掉后多快重新挂回。若价格只在关口上方停留瞬间、买盘不往上补而卖盘在 $P^*+k\cdot\text{tick}$ 持续重挂形成压单，则更像是把突破买单扫进止损/突破单簇后的流动性扫荡；若买卖两侧报价整体上移且补上的卖盘继续被主动买盘吃掉，则符合 Biais 等所述的信息效应。注意“重挂”不等价于“真实承接”：冰山单补量与一闪即撤的幌骗单在 $\Delta Q_{\text{add}}$ 上可能相同，必须结合后文的成交吸收与撤单活跃度一起看。

### 2.2 维度二：突破后 OFI / TFI 衰减比

Cont、Kukanov 与 Stoikov（2014，*JFEC* 12(1)，47–88）用订单簿事件构造的订单流不平衡（OFI）建立了线性价格冲击框架：价格变化主要由买卖报价端的净订单流推动，而不是由成交量本身推动。把突破前与突破后的 OFI 相除，可得到一个无量纲的持续性指标：

$$\rho_{\text{OFI}} = \frac{\text{OFI}(t_0, t_0 + \Delta_{\text{post}})}{\max\!\left(\lvert \text{OFI}(t_0 - \Delta_{\text{break}}, t_0) \rvert,\; \varepsilon\right)}.$$

量纲与边界检查：分子分母同量纲（净订单量），$\rho_{\text{OFI}}$ 无量纲；分母用绝对值加小常数 $\varepsilon$ 防止突破前 OFI 接近零时爆炸。实际计算前还应要求突破前脉冲的同向绝对值不低于最小样本门槛，否则比值不可解释。方向核对：向上突破通常伴随正 OFI 脉冲，若突破前 $\text{OFI}=+100$，后窗 $\text{OFI}=-20$，则 $\rho_{\text{OFI}}=-20/100=-0.20$，表示买盘瞬间耗尽并转为核心卖压（衰竭/反转）；若后窗 $\text{OFI}=+60$，则 $\rho_{\text{OFI}}=+60/100=+0.60$，表示同向需求仍在延续。向下突破时符号对称定义，核心是看后窗 OFI 相对突破方向是否保持同号与量级。

### 2.3 维度三：主动成交吸收比（Price Impact Efficiency）

仅有 OFI 不足以判断价格是否真的被推动，还要看单位主动成交流带来的价格位移。定义主动成交流不平衡 $\text{TFI}$（主动买成交量减主动卖成交量）与突破时刻盘口一档深度 $\bar{D}_{\text{top}}$：

$$\text{Efficiency} = \frac{P(t_0 + \Delta_{\text{post}}) - P^*}{\text{TFI}(t_0, t_0 + \Delta_{\text{post}}) / \bar{D}_{\text{top}}}.$$

量纲检查：$\text{TFI}$ 与 $\bar{D}_{\text{top}}$ 都是数量单位，比值为“一档深度倍数”，因此 Efficiency 的单位是“每倍一档深度的价格位移”（价格单位 / 深度倍数）；等比放大 $\text{TFI}$ 与 $\bar{D}_{\text{top}}$ 不改变比值。定义域：仅在 $\text{TFI} > 0$ 且 $\bar{D}_{\text{top}} > 0$ 时有效；若 $\text{TFI} \le 0$（主动卖盘占优）或深度数据缺失，直接标记 N/A，不要拿负分母翻转符号。数值核对：若 $\text{TFI}=500$ 手、$\bar{D}_{\text{top}}=100$ 手、价格从 $P^*$ 上涨 0.2，则深度倍数为 5，Efficiency $=0.2/5=0.04$；若 $\text{TFI}=500$ 手但价格仍停在 $P^*$（位移约 0），Efficiency $\approx 0$，说明主动买盘虽多却被同价位被动卖单（吸收墙/冰山补单）吞掉，这正是流动性扫荡后常见的失败突破特征。反之，若价格推进幅度随 $\text{TFI}$ 同步扩大，说明卖盘吸收薄、突破更接近真实供需失衡。

### 2.4 维度四：加密永续合约 $\Delta\text{OI}$ 净增 vs 强平单占比分解

期货与永续合约的持仓量（OI）提供现货不具备的第二信息轴，但必须先统一口径：**采用单边合约/名义口径**——1 张多单 + 1 张空单合计为 1 张 OI，且成交量 $V_{\text{total}}$ 也只记单边张数（每笔撮合记 $q$ 张，而不是买卖各记一次变成 $2q$）。在这一口径下，把后窗成交分解为双方开新仓 $V_{\text{oo}}$、开平互转 $V_{\text{oc}}$ 与双方平仓 $V_{\text{cc}}$，恒等式严格成立：

$$V_{\text{total}} = V_{\text{oo}} + V_{\text{oc}} + V_{\text{cc}}, \qquad \Delta\text{OI} = V_{\text{oo}} - V_{\text{cc}}, \qquad r_{\text{OI}} = \frac{\Delta\text{OI}}{V_{\text{total}}} \in [-1, +1].$$

Check 0 数值核对：若后窗全部是双方开新仓，$(V_{\text{oo}},V_{\text{oc}},V_{\text{cc}})=(1000,0,0)$，则 $\Delta\text{OI}=+1000$、$r_{\text{OI}}=+1$；若全部是开平互转，$(0,1000,0)$，则 $\Delta\text{OI}=0$、$r_{\text{OI}}=0$；若全部是双方平仓/强平，$(0,0,1000)$，则 $\Delta\text{OI}=-1000$、$r_{\text{OI}}=-1$。混合例：$(100,600,300)$ 时 $\Delta\text{OI}=100-300=-200$、$r_{\text{OI}}=-200/1000=-0.20$，处于 $[-1,1]$ 内。上下界来自 $\lvert V_{\text{oo}} - V_{\text{cc}} \rvert \le V_{\text{oo}} + V_{\text{cc}} \le V_{\text{total}}$；若实算 $r_{\text{OI}}$ 越界，说明成交量与 OI 混用了双边/单边或合约/名义口径，应先换算再解释。

再看强平单占比。向上突破时定义空头强平（被动买入平空）成交量占单边总成交的比例：

$$S_{\text{liq}} = \frac{V_{\text{liq}}^{\text{short\_cover}}}{V_{\text{total}}} \in [0, 1].$$

事件顺序与恒等式联动核对：空头强平是“买入平空”，被强平一方在平仓；它的对手盘若是开空的新空头，则属于开平互转，$\Delta\text{OI}=0$；对手盘若是平多的老多头，则属于双方平仓，$\Delta\text{OI}=-q$。因此空头强平本身绝不可能贡献正向 $\Delta\text{OI}$。若后窗 $r_{\text{OI}}>0$ 且 $S_{\text{liq}}$ 不高，说明上涨由新开多空资金推动（真突破的资金特征）；若 $r_{\text{OI}}=-0.20$ 且 $S_{\text{liq}}$ 相对该品种/时段基线明显抬升（如 $S_{\text{liq}}=0.25$），才同时确认“净去杠杆 + 强平驱动”，对应挤空衰竭；若 $\Delta\text{OI}\approx 0$ 且 $S_{\text{liq}}$ 很高，则是强平头寸被新开空头接手，空头并未净离场，但也没有新多净增。**只有 $\Delta\text{OI}<0$ 与高 $S_{\text{liq}}$ 同时出现，才指向净去杠杆/挤空衰竭。**

### 2.5 有效域与量纲速查

| 指标 | 量纲与范围 | 有效计算条件 | 主要失效方式 |
| :--- | :--- | :--- | :--- |
| $R_{\text{bid}}$、$R_{\text{ask}}^{\text{reload}}$ | 无量纲；$\ge 0$ | $V_{\text{consumed}}(t_0)>0$ | 幌骗挂单、冰山不可见、扫单跨多档 |
| $\rho_{\text{OFI}}$ | 无量纲；可正可负 | $\lvert \text{OFI}_{\text{pre}} \rvert \ge \varepsilon_{\min}$ | 分母接近零、窗口过短、多档扫单低估 |
| Efficiency | 价格单位 / 深度倍数 | $\text{TFI}>0$ 且 $\bar{D}_{\text{top}}>0$ | TFI 符号错、吸收墙、深度失真 |
| $r_{\text{OI}}$、$S_{\text{liq}}$ | 无量纲；$[-1,1]$ 与 $[0,1]$ | 单边合约口径 + 窗口内 OI 快照 + 带方向强平流 | 单双边混用、OI 滞后、强平流不完整 |

### 2.6 四维信号对照与 2×2 判别矩阵

| 观测维度 | 真突破（信息驱动） | 流动性扫荡 / 挤空衰竭 | 混合 / 无交易（判据不足） |
| :--- | :--- | :--- | :--- |
| 补单率与弹性 | $R_{\text{bid}}$ 强：买盘向 $P \ge P^*$ 上移补单；重挂卖单被持续吃掉 | $R_{\text{ask}}^{\text{reload}}$ 高且形成持续压单，$R_{\text{bid}}$ 稀薄 | 两侧补单均弱、窗口太短或数据缺失 |
| OFI 衰减比 $\rho_{\text{OFI}}$ | 同向延续（如 $+0.60$） | 衰减或反向（如 $-0.20$） | 接近 0、分母不足或方向冲突 |
| 主动成交吸收效率 | 价格随 $\text{TFI}$ 推进，Efficiency 为正且稳定 | $\text{TFI} \gg 0$ 但 Efficiency $\approx 0$（吸收墙） | $\text{TFI} \le 0$、$\bar{D}_{\text{top}}$ 异常，指标 N/A |
| 永续 $\Delta\text{OI}$ 与 $S_{\text{liq}}$ | $r_{\text{OI}}>0$ 且 $S_{\text{liq}}$ 不高（新开仓主导） | $\Delta\text{OI}<0$ 且 $S_{\text{liq}}$ 抬升（净去杠杆） | $\Delta\text{OI}\approx 0$ 且 $S_{\text{liq}}$ 高（强平换手），或 OI 更新滞后 |

| 判别矩阵 | 仓位结构：$\Delta\text{OI}>0$ 且 $S_{\text{liq}}$ 不高 | 仓位结构：$\Delta\text{OI}<0$ 或 $S_{\text{liq}}$ 抬升 |
| :--- | :--- | :--- |
| 订单流延续：$\rho_{\text{OFI}}>0$、Efficiency 正常、买盘补单强 | **真突破**：新开仓主导，按突破延续管理 | 空头回补挤空：可延续但脆弱，按衰竭风险处理 |
| 订单流衰竭：$\rho_{\text{OFI}}<0$ 或 $\approx 0$、Efficiency $\approx 0$、卖盘重挂强 | 流动性扫荡 / 假突破：不追多，等待收回确认 | 挤空衰竭 / 去杠杆反转：禁止追多，观察反抽失败 |

当四项指标任一为 N/A（$\text{TFI}\le 0$、深度缺失、OI 快照滞后）或矩阵两轴信号互相冲突时，归入 **Mixed/No-Trade**：不强行给出突破方向，等下一确认窗或改用更低频确认。该矩阵只定义状态分类逻辑，不包含普适阈值、胜率或盈亏比。

**判读顺序（对应 Check 0 的事件顺序与有效域）**：

1. **数据完整性门禁**：检查 $V_{\text{consumed}}>0$、$\text{TFI}>0$、$\bar{D}_{\text{top}}>0$、OI 快照时间戳落在后窗内、强平事件带方向；任一不满足即标记 Mixed/No-Trade。
2. **计算脉冲与后窗 OFI**：确认突破前同向 OFI 绝对值超过最小样本门槛，再算 $\rho_{\text{OFI}}$；分母接近零时不硬除。
3. **计算补单与吸收**：先算 $R_{\text{bid}}$ 与 $R_{\text{ask}}^{\text{reload}}$ 的持久补单量，再算 Efficiency，并核验价格位移方向与突破方向一致。
4. **计算仓位结构**：由单边成交分解得到 $\Delta\text{OI}$、$r_{\text{OI}}$，并计算 $S_{\text{liq}}$ 相对该品种/时段的基线分位，确认是否同时满足 $\Delta\text{OI}<0$ 与高 $S_{\text{liq}}$。
5. **输出分类与数据质量标签**：落到 2×2 矩阵并附带数据完整性、窗口长度与是否处于公告窗；不要输出未经校准的胜率或固定盈亏比。

### 2.7 样本外验证与事件研究设计要点

把上述四维指标变成可用判别器，验证过程本身必须避免引入新的前视与选择偏差：

- **事件定义前置**：在样本开始前固定关口识别规则（如整数网格与 tick 倍数）、突破定义（成交价穿越或收盘价站上 $P^*$）、冷却窗与前后窗长度，不能根据事后走势回头调整事件集。
- **标签与特征分离**：突破后的收益、最大逆向位移（MAE）只用于事后评估分类器质量，绝不能作为实时特征参与阈值选择或过滤当日事件。
- **按场所与时段分层报告**：同一组阈值在不同 tick size、不同交易所、开盘/午盘/尾盘与宏观公告窗内表现会系统性不同；应输出各层的条件分布与样本量，而不是一个全样本胜率。
- **显著性考虑事件聚类**：同一整数关口可能短时间内反复假突破，同一宏观事件也会同时触发多个品种；重采样/显著性检验应按交易日或事件簇分块，避免把相关样本当成独立观测。
- **参数敏感性**：至少对 $\Delta_{\text{break}}$、$\Delta_{\text{post}}$、$k$ 与 $\bar{D}_{\text{top}}$ 的深度档位做网格敏感性检查，若分类结论只在单一窗口成立，则更可能是数据挖掘而非稳定微结构关系。
- **成本与延迟纳入**：真实突破追单须扣除价差、手续费与信号到下单延迟；若策略依赖 1–10 秒窗口的盘口指标，必须按实际采集与计算链路延迟重演，否则回测里的“即时判别”无法复现。

---

## 3. 失效边界与实盘微结构陷阱

1. **幌骗与闪烁报价伪造补单率**：$\Delta Q_{\text{add}}^{\text{ask}}$ 只看新增挂单量，不看存活时间与是否成交。做市商或幌骗者可以在 $P^*+k\cdot\text{tick}$ 快速挂出大额卖单制造“重挂压单”假象，再在下游成交前撤单。生产指标应使用持续存活时间加权补单量、真实成交吸收量或撤单/成交比，并剔除短命挂单；否则 $R_{\text{ask}}^{\text{reload}}$ 会被空挂单污染。
2. **CEX 公开强平流节流/聚合与 OI 更新滞后**：中心化交易所公开强平事件流存在节流与聚合，OI 快照也可能滞后于逐笔成交；在 1–10 秒突破窗口内，用不同时间戳粒度的成交、强平与 OI 直接对齐会把 $\Delta\text{OI}$ 与 $S_{\text{liq}}$ 算错窗。必须记录交易所事件时间，统一在相同收盘窗口聚合，并检查 OI 时间戳是否落在观测窗内；窗口过短时宁可将维度四标为 N/A，而不是外推未经验证的毫秒级延迟假设。
3. **多档扫单低估一档 OFI**：突破若一次吃掉多个价位，仅用一档最优报价变化计算的 OFI 会低估真实冲击，突破时的一档深度 $\bar{D}_{\text{top}}$ 在扫单后也迅速失真。应改用多档 OFI 或用扫单前后多档深度归一化，并明确是否把被吃的档位计入 $\text{TFI}$。
4. **宏观公告期间的双向扫荡假信号**：非农、CPI、央行决议等公告前后，买卖价差瞬间扩大、上下两侧止损簇被依次扫掉，同一套四维指标可能在数秒内先给出“向上真突破”再翻转成“向下扫荡”。公告窗口应单独隔离或扩大确认窗，不能把两次流动性抽离造成的来回扫荡当成干净的突破形态。
5. **阈值不可跨场所硬编码**：同行评审文献支持整数聚类、左位效应与订单流冲击框架，但没有给出适用于所有资产的 $\rho_{\text{OFI}}$、Efficiency、$r_{\text{OI}}$、$S_{\text{liq}}$ 通用胜率阈值。任何阈值必须在具体交易所、合约 tick size、时段与费率结构下做样本外校准，并按事件聚类与多重检验修正；不要用样本内挑出的固定数值宣称普适突破胜率。
6. **口径与样本外推陷阱**：把美股 `.99`/`.01` 左位效应直接套到不同 tick size 的期货/加密合约会误判挂单簇位置；把双边成交量与单边 OI 混算会让 $r_{\text{OI}}$ 越界或整体翻倍；把公开强平流当作全量强平（忽略未推送部分）会低估 $S_{\text{liq}}$ 并错把去杠杆判成中性换手。
7. **主动方标记错误翻转 TFI 符号**：若数据源没有交易所提供的 aggressor 标记，只能用 tick rule 或 Lee-Ready 类规则推断，在快速跳价、中间价频繁变动或集合竞价成交中容易把主动买卖标反；$\text{TFI}$ 符号一旦翻转，Efficiency 与 $\rho_{\text{OFI}}$ 的解释会同时反向。应优先使用带成交方向的逐笔数据并抽样对账。
8. **跨所/跨合约 OI 与名义口径不可直接加总**：不同交易所的合约乘数、结算币种、OI 单双边报送与强平事件口径可能不同；跨所聚合前必须统一到同一名义单位与同一单边合约口径，否则 $r_{\text{OI}}$ 与 $S_{\text{liq}}$ 不可跨场所比较。

---

## 关联卡片

- [限价订单簿 LOB 机制、队列优先规则与微价格 Microprice](lob-queue-priority-and-microprice.md)
- [OTC 外汇微结构：Last Look 期权、聚合器泄漏与做市商内部化](otc-fx-microstructure-last-look-and-internalization.md)
- [知情交易概率 PIN/VPIN 与订单流毒性预警](vpin-and-order-flow-toxicity.md)
- [Markout 曲线与逆向选择实证审计：做市商与限价执行的生死诊断](markout-and-adverse-selection-audit.md)
- [加密永续合约强平瀑布与去杠杆后流动性反弹](../02-strategies/crypto/crypto-liquidation-cascade-reversal.md)
- [ICT/SMC 量化形式化：FVG、PD Array、Killzone 与重绘审计](../09-indicators-factors/smart-money-concepts-fvg-ob.md)
- [主动买卖差 Delta、累积成交量差 CVD 与背离陷阱](../09-indicators-factors/cvd-and-order-flow-delta.md)
- [多周期重采样因果契约、全球交易日历与时区/DST 工程防线](../06-research-systems/mtf-resampling-causality-trading-calendars-and-dst.md)
