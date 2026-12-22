---
id: strat-cta-schools-pure-trend-vs-alternative-markets
title: "CTA 流派分岔：纯价格趋势 vs 多策略另类市场，与最大夏普/最大危机凸性的取舍"
domain: 02-strategies
subdomain: multi-asset
kind: concept
markets: [futures, multi-asset]
tags: [cta, managed-futures, crisis-alpha, divergent-convergent, alternative-markets, diversification]
evidence: practitioner
sources:
  - "Seager, P. (2026-11-25). *Should stop losses really be known as start losses?* CFM (The Edge), https://www.cfm.com/should-stop-losses-really-be-known-as-start-losses/（2026-12-22 读全文核验）"
  - "Greyserman, A. & Kaminski, K. (2014). *Trend Following with Managed Futures: The Search for Crisis Alpha.* Wiley."
  - "Fung, W. & Hsieh, D. A. (2001). *The Risk in Hedge Fund Strategies: Theory and Evidence from Trend Followers.* Review of Financial Studies, 14(2), 313-341."
  - "Kaufman, P. J. (1995). *Smarter Trading.* McGraw-Hill."
  - "Clenow, A. F. (2013). *Following the Trend.* Wiley."
  - "Carver, R. (2025-10), Is degradation of trend following a cohort effect, instrument decay, or environment?, qoppac, https://qoppac.blogspot.com/2025/10/is-degradation-of-trend-following.html"
  - "Carver, R. (2025-01), Do less liquid assets trend better or just more diversified?, qoppac, https://qoppac.blogspot.com/2025/01/do-less-liquid-assets-trend-better-or.html"
  - "Quantica Capital (2025-03), When Trend-Following Hits Capacity: A Case Study on Commodities, Quarterly Insights 2025Q1 (PDF #21 MARCH 2025)"
updated: 2026-12-22
summary: "CTA 并非单一物种：机构研究普遍指出，纯价格趋势侧重危机凸性，多策略加另类市场侧重正交收益流与长期夏普，两者在组合配置中存在显式取舍。"
---

# CTA 流派分岔：纯价格趋势 vs 多策略另类市场，与最大夏普/最大危机凸性的取舍

> **核心判断**：把 CTA 当单一物种，会在两层同时犯错。分类学上先要分清“发散型 vs 收敛型”（谁在错位持续期赚钱），再要分清“纯价格趋势 vs 多策略 + 另类市场”（同一份发散收益被扩成多少条正交收益流）。多家机构研究共同指向一个显式组合权衡：**最大长期夏普与最大危机凸性难以同时最大化**——另类市场通常用于抬高长期夏普，传统流动性宏观期货则承载更强的股灾危机凸性。

| 分类轴 | 取值 | 决定什么 |
|---|---|---|
| 轴一：策略逻辑 | 收敛型（均值回归 / 套利 / Carry） vs 发散型（趋势跟踪） | 危机里的收益符号与偏度 |
| 轴二：收益来源结构 | 纯价格趋势 vs 多策略 + 另类市场 | 长期夏普与危机凸性各占多少 |

## 1. 轴一：发散型 vs 收敛型

Greyserman & Kaminski (2014) 的这一层区分值得当作第一道筛子：

| 维度 | 收敛型（Convergent） | 发散型（Divergent） |
|---|---|---|
| 代表策略 | 均值回归、套利、Carry | 趋势跟踪 |
| 收益来源 | 价格回归均衡 | 价格突破旧均衡并持续 |
| 胜率 | 高 | 低 |
| 偏度 | 负 | 正 |
| 真实脆弱点 | 错位继续扩大且杠杆被迫平仓 | 长期无趋势震荡 |

收敛型的高胜率加负偏度，在正常期看起来像稳定 alpha；它真正怕的不是波动率上升本身，而是**错位继续扩大、同时杠杆被迫平仓**——止损与追加保证金把价格推得更远，亏损与“回归”的假设一起反向。发散型是它的镜像：多数月份小亏（震荡期反复止损），少数错位持续期大赚。

危机 Alpha（Crisis Alpha）因此有一个容易被误读的定义：它不是“股市跌就赚”，而是“跨资产错位的持续时间与趋势滤波器时间尺度匹配（且不短于再平衡间隔）时赚”。[趋势凸性卡](trend-following-convexity-variance-and-signal-saturation.md) 给出的方差差恒等式说明这个条件有多硬——位移若集中在单日，趋势 PnL 恰为 0；同一个恒等式还说明正偏度与正期望是两件事，低胜率是结构而非缺陷。

用期权式因子度量这条非线性收益的做法，来自 Fung & Hsieh (2001) 的原始趋势跟踪策略（Primitive Trend-Following Strategy，PTFS）：把 CTA 收益投影到回望跨式上，剥离线性股债因子解释不了的部分。

## 2. 轴二：纯价格趋势 vs 多策略 + 另类市场

第二层分岔发生在“发散型”阵营内部：趋势信号之外要不要加别的袖套，市场池要不要向流动性更差的地方下沉。

| 维度 | 纯价格趋势 CTA | 多策略 + 另类市场量化 CTA |
|---|---|---|
| 信号集 | 只有价格趋势（突破、均线、通道） | 趋势 + Carry、季节性、宏观基本面、现金股票等多袖套 |
| 市场池 | 约 50 个流动性最好的传统期货 | 传统期货 + 小众商品、特殊外汇交叉盘、电力/排放/信用/场外市场 |
| 组织形态 | 少量参数、长持有期、几乎不做主观覆盖 | 多研究线并行、按袖套分配风险预算 |
| 收益结构 | 把正偏度与危机凸性做到最大 | 用更多正交收益流换更高长期夏普 |
| 代表谱系 | Seykota；Dennis & Eckhardt 的海龟；Jerry Parker / Chesapeake Capital | David Harding（1987 年联合创立 AHL，后售予 Man Group；1997 年创立 Winton）、Man AHL、CFM |
| 主要失效 | 多年无趋势震荡下的净值停滞与赎回 | 另类市场容量小、点差宽、危机中可能停止报价 |

纯价格趋势这一支的共同信条是**不为提高胜率而牺牲偏度**：机械价格趋势、宽品种广度、不设固定盈利目标、容忍多年回撤，换来的是最大正偏度与最强危机凸性。任何为了“压低回撤、抬高胜率”而叠加的止盈或均值回归过滤，都会把发散型收益结构向收敛型拉偏，代价直接写在偏度上（而单纯加快趋势速度仍属发散型，只是换手更高、对应更短时间尺度）。

多策略这一支的扩张方向是从约 50 个拥挤的传统流动性期货出发，向两侧外扩：一侧是非趋势袖套（Carry、季节性、宏观基本面、现金股票），另一侧是另类与小众市场（小众商品、特殊外汇交叉盘、电力、排放、信用、场外）。这一步买到的是分散化，卖出的是**风险预算的位置**——预算从“危机中会大幅单向移动的宏观合约”挪到了“危机中未必动、流动性还更差的局部供需合约”。

## 3. 核心取舍：最大夏普 vs 最大危机凸性

把两支放进同一个机构组合，取舍是显式的：

- **提高另类市场权重**通常抬高长期预期夏普：更多正交收益流意味着同样组合波动下有更多独立赌注，分散化红利直接转成风险调整后收益。
- **传统流动性宏观期货**（股指、国债、短端利率、主要货币对）往往带来更高的危机防御性与股票凸性：它们的驱动因子就是宏观风险本身，股灾与流动性危机时最容易出现持续数周的单向行情。

两者难以同时最大化，因为凸性不是“品种数量”的函数，而是“危机时组合对股票风险的暴露结构”的函数。一个已持有大量股票 beta 的配置者需要的是危机凸性；一个已有若干条低相关收益流的配置者，最大化夏普更划算。**同一个 CTA 篮子在不同投资者的账本里有不同最优解**，这也是“哪家 CTA 更好”这个问题在缺少投资者约束时无解的原因。

工程上可操作的中间路线是把凸性预算与夏普预算分开记账：先用传统宏观期货锁定危机防御的风险预算下限，再用剩余预算配置另类市场袖套换取夏普，而不是把两类资产混进一个优化器按历史夏普排序。[趋势凸性卡](trend-following-convexity-variance-and-signal-saturation.md) 的 $R^2=0.18$ 与风险平价下界提示了凸性的正确测量尺度；[CTA 基金层架构](managed-futures-cta-architecture.md) 的四层结构说明袖套、速度与缩放必须分层管理。

## 4. 独立/零售建设者的结构边界

Perry Kaufman 的效率比 / KAMA 与 Clenow 的公开方法论把经典趋势机制桥接给了独立建设者（KAMA 见 [自适应均线](../../09-indicators-factors/adaptive-moving-averages.md)），但这一支能复刻的只有纯价格趋势，结构差距是硬的：

- **无场外/小众市场准入**：电力、排放、信用、特殊外汇交叉盘不在零售可及范围，“另类市场抬夏普”这条路对独立建设者直接关闭，只剩纯趋势一条。
- **离散手数**：小账户无法在几十个市场上做精细的波动率缩放，广度不足又直接压低分散化乘数（见 [Carver IDM](../../05-risk-portfolio/carver-forecast-scaling-and-idm.md)）。
- **无展期择时与大宗执行能力**：只能按日历展期，roll alpha 归零，费用节省会被跟踪差吃掉。

因此独立建设者的现实目标是“在小池子上把纯趋势做对”——速度分档、成本缓冲、风险预算，而不是模仿多策略机构的收益结构。

## 5. 趋势退化归因与低流动性期货（practitioner）

以下数字来自 Carver 的作者自述回测/样本分析，非同行评审：

- **趋势长期退化**：回测从 1972 年的 11 个品种（7 农产品、2 外汇、2 金属）起步，如今常用流动性品种约百余个。作者转述 AFTS 的口径：1970 年代非复利累计收益超过 500%，随后三个十年各超过 200%，2010 年后平均收益大约减半。跨 EWMAC 2,8 到 64,256 的 cohort 检验未见 cohort 效应支持，只有个别证据指向品种衰减（1991 cohort 仅约 7 个品种，存疑）；总体更像环境效应加噪声。Carry 略偏向品种衰减。作者仍选择继续跑多品种、多因子，押注环境会回归。
- **低流动性期货没有明显稳健溢价**：205 个期货、约 12 年成交量数据（2013 年起），以 EWMAC16,64 在扣成本前 SR 观测；流动性度量为 30 日均成交量（百万美元年化风险单位，取对数）。按该度量分组后，低于 \$1m/日的组扣成本后 SR 相对其余品种的差值：中位约 +0.04、均值 +0.12，统计上不显著；成本随流动性下降而上升，约到 \$20m/日 后趋平。低成交量与高成交量组 IDM 几乎无差（等权 2.30 vs 2.28，手工权重 2.10 vs 2.14）。因此 alt-CTA 的优势更可能来自非期货市场/分散化或运气，而不是“低流动性期货趋势更好”；被引用 alt 基金近 5 年跟踪记录也并不突出。

**并列证据（Quantica Capital 2025-03，PDF #21 MARCH 2025，secondary）**：样本 2015-01 至 2024-12，采用季度半衰期 EWMA、12% 目标波动，并剔除中国商品期货；业绩为假设性、未经第三方审计。69 个商品期货中，前 10 大流动性品种约占全池流动性的 70%，能源占 55%–65%。扣成本后，Quantica 同样未发现流动性-历史盈利的清晰关系（与 Carver 在“无流动性溢价”上同向）；但低流动性市场的趋势收益相关性更低，使 69 个市场的理论夏普接近前 10 大流动性市场的 2 倍（原文另给单市场平均夏普约 0.15–0.2±0.1）。容量侧，原文报告 \$1B 商品配置（对应约 \$3–4B 全分散项目，以单市场夏普 0.2 为前提且不含规模带来的额外交易成本）的夏普估计下降约 17%，在 12% 目标波动下年化拖累约 -1.6%；趋势 ETF 的 4% 费前结构性拖累是“少于 10 个商品”的 ETF 相对 \$1B 容量最优组合的差值。两项数字均为原文口径，本卡只并列、不自行推导或断言矛盾。

**口径差异**：Quantica 的分散化渠道是嵌套宇宙（前 10 → 69 个商品）的理论夏普比较，Carver 是按成交量分组的 IDM（等权 2.30 对 2.28）；两文设计不同，只在“低流动性无稳健溢价”上同向，不能把分散化乘数互相套用。

证据边界：Carver 段为单一速度（EWMAC16,64）、税前/抽样买卖价差成本口径、样本内估计的 IDM；Quantica 段为管理人自述、假设性未审计业绩，依赖其专有流动性模型假设，且样本剔除中国商品期货；两项均非同行评审，不能把 17% / -1.6% 外推到所有 CTA。

## 失效方式与反面证据

1. **把低胜率当缺陷去修**：为了提高胜率而加固定止盈或均值回归过滤，都会直接削弱正偏度。用胜率或短周期卡玛比率筛选趋势系统，容易系统性筛出已经向收敛型退化的版本。
2. **纯趋势的多年停滞是结构性的，不是执行失误**：夏普 0.7 的策略回撤典型时长约 2 年、4 年并不异常；把 4 年横盘解读为策略失效，会让人恰好卖在底部（量化依据见 [趋势凸性卡](trend-following-convexity-variance-and-signal-saturation.md)）。
3. **另类市场的夏普优势并非无条件成立**：小众市场容量小、点差宽，危机中可能流动性枯竭或大幅提高保证金；同时，随着更多机构拥入另类市场，其与传统宏观资产的低相关性与夏普溢价同样可能随拥挤度上升而衰减。
4. **流派谱系不能当业绩证据**：本卡引用的机构谱系是行业公认的组织事实，只用于说明策略取向。管理规模、基金级年化、费率与夏普不在本卡范围内，任何用这些数字反推“哪一流派更优”的论证都缺少一手披露支撑。
5. **分类学本身是连续谱**：现实中的管理人绝大多数是混合体，两端只是标记而不是互斥国籍。用二分法给人贴标签再排序，是本卡最容易被误用的地方。
6. **危机 Alpha 的时间尺度失配与流派无关**：无论哪一支，V 型冲击（位移持续时间远短于趋势滤波器尺度或短于再平衡周期）都会削弱甚至反转对冲效果；约束在速度与时间尺度，不在流派。

## 6. 2026 增量：拥挤多空与另类市场流动性（CFM 2026-11-25）

CFM（2026-11-25）指出：2026-10 高盛数据（路透转述）显示基本面多空与系统化股票对冲基金自 2016 年以来首次同时单月亏损 >3%，随后 Walleye 缩减内部股票多空业务、Engineers Gate 裁减股票投资团队；当许多经理持有重叠仓位并面临相似止损约束时，一家强制卖出会推低价格并触发另一家去杠杆，风控本身成为行业级亏损放大器。本卡推断（CFM 原文仅讨论股票多空 Pod，不涉及 CTA / 另类市场）：低流动性市场的历史超额可能混杂资金流自冲击，容量与退出设计比回测夏普更重要。

## 关联卡片

- [趋势跟踪的凸性引擎：方差差恒等式、单日跳空盲区与信号饱和](trend-following-convexity-variance-and-signal-saturation.md)
- [管理期货 CTA 基金层架构：多资产 × 多速度趋势集成、波动率目标、危机 Alpha 与 Carry+趋势互补](managed-futures-cta-architecture.md)
- [CTA 机构图谱、权威基准指数、CFTC COT 拥挤度与数据库偏差治理](cta-industry-landscape-benchmarks-cot-and-database-biases.md)
- [CTA 资金与产品机制：Notional Funding、Collateral Yield 与复制 ETF](cta-notional-funding-collateral-yield-and-replication-etfs.md)
- [时间序列动量（TSMOM / 跨资产趋势跟踪）](time-series-momentum.md)
- [海龟交易法则：唐奇安通道突破与 ATR 风险单位](turtle-donchian-breakout.md)
- [Rob Carver EWMAC 多速度均线差趋势预测](ewmac-trend-forecast.md)
- [EMA/HMA/KAMA/VWMA/SuperTrend 等自适应均线](../../09-indicators-factors/adaptive-moving-averages.md)
- [Rob Carver 信号标准化、封顶与 FDM/IDM 框架](../../05-risk-portfolio/carver-forecast-scaling-and-idm.md)
- [中低频策略容量上限估算：平方根冲击律、净夏普衰减曲线与最薄腿瓶颈](../../06-research-systems/strategy-capacity-ceiling-and-sqrt-impact-decay.md)
- [风险平价（Risk Parity / Equal Risk Contribution）](risk-parity.md)
- [波动率管理组合](volatility-targeting.md)
- [True Backtesting 与组合估计：对称、只写、输入收缩、池化与成本](../../03-backtesting-validation/true-backtesting-and-portfolio-estimation.md)
