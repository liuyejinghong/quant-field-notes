---
id: ind-smart-money-concepts-fvg-ob
title: "ICT/SMC 量化形式化：FVG、PD Array、Killzone 与重绘审计"
domain: 09-indicators-factors
subdomain: price-action
kind: indicator
markets: [crypto-perp, fx, futures, equities]
tags: [smc, ict, fvg, order-block, pd-array, killzone, silver-bullet, liquidity-sweep, repainting, stop-cascade, dst-pitfall, bos-choch]
evidence: empirical
sources:
  - "Osler, C. L. (2003). Currency Orders and Exchange Rate Dynamics: An Explanation for the Predictive Success of Technical Analysis. Journal of Finance, 58(5), 1791-1819."
  - "Osler, C. L. (2005). Stop-Loss Orders and Price Cascades in Currency Markets. Journal of International Money and Finance, 24(2), 219-241."
  - "Brunnermeier, M. K. & Pedersen, L. H. (2005). Predatory Trading. Journal of Finance, 60(4), 1825-1863."
  - "Andersen, T. G. & Bollerslev, T. (1998). Deutsche Mark-Dollar Volatility: Intraday Activity Patterns, Macroeconomic Announcements, and Longer Run Dependencies. Journal of Finance, 53(1), 219-265."
  - "Ranaldo, A. (2009). Segmentation and time-of-day patterns in foreign exchange markets. Journal of Banking & Finance, 33(12), 2199-2206."
  - "Breedon, F. & Ranaldo, A. (2013). Intraday Patterns in FX Returns and Order Flow. Journal of Money, Credit and Banking, 45(5), 953-965."
  - "Tsinaslanidis, P. E., Guijarro, F. & Voukelatos, N. (2022). Automatic identification and evaluation of Fibonacci retracements: Empirical evidence from three equity markets. Expert Systems with Applications, 187, 115893."
  - "ICT practitioner taxonomy definitions (public documentation; Killzone/Silver Bullet/NWOG/NDOG/PD Array/BSL-SSL/Displacement/Volume Imbalance/Liquidity Void/Judas Swing variants cross-checked, boundary ambiguity noted)."
  - "joshyattridge/smart-money-concepts (MIT, commit 1b62fd6, smartmoneyconcepts/smc.py v0.0.27)."
  - "cantolab/forever-model (commit 5a41211; GitHub API license=null，无 LICENSE 文件，仅 README 口头声明 MIT，本文零源码摘录)."
updated: 2026-12-17
summary: "将 30 余个 ICT 术语压缩为 5 个基础原语；揭示 PD Array 与 OTE 的区带覆盖率膨胀及斐波那契实证质疑、Killzone/DST 日内微结构证据，并审计开源实现的前视重绘与删失效块。"
---

# ICT/SMC 量化形式化：FVG、PD Array、Killzone 与重绘审计

> **核心判断**：ICT/SMC 的 30 余个术语可压缩为 5 个基础原语；FVG 本身因果，但开源实现普遍把确认回标到中间 K 线或使用未来窗口，PD Array 则靠叠加区带把覆盖率推向必然命中。日内时段确有波动率与订单流季节性，但这只支持“何时更活跃”，不支持“扫荡必反转”或 IPDA 定向叙事；所有盈利宣称必须通过零前视重建与全试验池扣费检验。

---

## 1. 概念降维：30 余个 ICT 术语如何压缩为 5 个基础原语

七阶段课程体系覆盖 30 余个术语，剔除命名差异后只有 5 类可严格形式化的基础原语（含 3 类纯 OHLC 原语、1 类带时钟的区间/参考锚原语与 1 类跨品种对照原语）：

1. **因果波段极值**：Swing High/Low 加容差聚类 EQH/EQL；枢轴只能在 $t+L$ 确认，或分形 $L=2$ 时在 $t$ 确认 $t-2$。
2. **突破/翻转状态机**：BOS / MSS / CHoCH 共用“已确认枢轴被收盘价突破”的同一事件，仅按当前趋势方向区分；MSS/CHoCH 表示逆势结构切换。
3. **价格缺口与单边失衡**：FVG/BISI/SIBI、IFVG、Volume Imbalance、Liquidity Void、NWOG/NDOG，均是相邻 K 线或时段边界之间未成交的价格区间及其极性翻转。
4. **区间分位与参考锚**：Dealing Range 的 50% Premium/Discount、OTE 62%–79%、FVG 的 CE 50%、00:00 NY Midnight Open，都是把价格映射到参考区间的标量分位。
5. **跨品种极值背离**：SMT 比较两个相关品种在同一时间锚点的极值是否同步创新，是二元对照原语。

| 术语族 | 精确 OHLC/数学形式化（多头情形，空头对称） | 微观结构与审计注记 |
|---|---|---|
| **Swing High / Low** | 已确认枢轴 $S_H(t_0;L)$：$H_{t_0} = \max_{k \in [-L,L]} H_{t_0+k}$（等高平局规则须外生约定：非严格 `=` 允许等高双峰，严格 `>` 要求唯一极值）；因果上只能在 $t = t_0+L$ 使用（分形 $L=2$ 则在 $t$ 确认 $t-2$） | 结构锚点；`swing_length=50` 的窗口含未来 50 根 K 线 |
| **BSL / SSL** | 买方流动性 BSL 为已确认 Swing High 上方止损/突破单簇；SSL 为 Swing Low 下方簇 | 止损聚集区；Osler (2003) 显示止损单聚集在整数关口略外侧 |
| **EQH / EQL** | 两个枢轴 $H_{t_i},H_{t_j}$ 满足 $\lvert H_{t_i}-H_{t_j}\rvert \le \epsilon$（$\epsilon$ 为价格或 ATR 比例） | 等值高低点流动性池；容差 $\epsilon$ 是自由参数，事后聚类易过拟合 |
| **IRL / ERL** | 内部流动性 IRL 为区间内未回补 FVG/OB 的 $[L,H]$；外部流动性 ERL 为区间外旧高低点或 EQH/EQL | 分别对应内部回踩目标与突破扫荡目标，属分类标签而非独立信号 |
| **DOL** | Draw on Liquidity：把下一个未触及的 ERL 或未回补 IRL 设为价格目标集合 $\{Z_j\}$ | 叙事性目标选择；需预先固定选择规则与失效条件才可检验 |
| **BOS / MSS / CHoCH** | 设趋势状态 $d_t\in\{+1,-1\}$：$d=+1$ 且 $C_t>S_H^{\text{conf}}$ 为 BOS；$d=+1$ 且 $C_t<S_L^{\text{conf}}$ 为逆势 MSS/CHoCH（空头对称） | 三者共用同一枢轴突破原语；信号须盖在突破 K 线 $t$ 而非枢轴 |
| **Displacement** | 单根动量推进：$C_t-O_t > \kappa\,\mathrm{ATR}_t$（阈值 $\kappa$ 外生）且常伴 FVG | 用来过滤弱突破；阈值需样本外固定 |
| **FVG / BISI & SIBI / CE** | 看多 FVG：$H_{t-2}<L_t$ 且 $C_{t-1}>O_{t-1}$，缺口 $Z=[H_{t-2},L_t]$，中点 $\mathrm{CE}=(H_{t-2}+L_t)/2$；BISI 为看多 FVG、SIBI 为看空 FVG（$L_{t-2}>H_t$） | 三 K 线失衡；在 $t$ 收盘即确定，把信号盖到 $t-1$ 就是 1 根 K 线前视 |
| **IFVG** | 原缺口 $Z=[a,b]$ 被收盘穿越（看多 FVG 失效：$C_t<a$），回测 $Z$ 时按反向极性区间处理 | 标准支撑/阻力极性翻转；不改变原缺口定价机制 |
| **Volume Imbalance** | 相邻阳线实体跳空但影线重叠：$C_{t-1}>O_{t-1}$、$O_t>C_{t-1}$、$C_t>O_t$ 且 $L_t\le H_{t-1}$ | 比 FVG 更小的实体失衡；单独使用时出现频率极高 |
| **Liquidity Void** | 相邻 K 线连影线也不重叠：$L_t>H_{t-1}$（可跨多根 K 线累加） | 流动性真空区；“必回补”无统计保证，常与趋势延续并存 |
| **NWOG / NDOG** | 周末缺口 NWOG 为周五 17:00 NY 收盘至周日 18:00 NY 重开的价格跳空区间；NDOG 为每日 17:00 至 18:00 NY 的日度同类缺口 | 时段边界缺口；本质仍是两个价格锚点的差 |
| **Premium / Discount & OTE** | 区间 $[L_R,H_R]$、$R=H_R-L_R$，分位 $x=(P-L_R)/R$：$x>0.5$ 溢价、$x<0.5$ 折价；看多脉冲回撤 $f=(H_R-P)/R = 1-x$，OTE 回撤区 $f\in[0.62,0.79]$（即落在折价区 $x\in[0.21,0.38]$），宽度 $0.17R$ | OTE 单区即占区间 17%；区带越宽越易视觉命中 |
| **OB** | 引发位移并突破枢轴前的最后一根反向 K 线区间 $[L_{t'},H_{t'}]$（看多 OB 为最后一根阴线） | 机构建仓或供给区叙事；无订单流证据时只是几何支撑阻力 |
| **Breaker / Mitigation / Rejection / Propulsion** | Breaker 为扫流动性加 MSS 后失效 OB 极性翻转；Mitigation 为未扫前极值的失败 OB 回测；Rejection 为极端下影线拒绝区间 $[L_t,\min(O_t,C_t)]$（空头对称取上影线）；Propulsion 为父 OB 内嵌套的顺趋势子 OB | 均为 OB 的失效/翻转变体；与 IFVG 同属支撑阻力极性翻转家族 |
| **AMD / PO3** | 吸筹段为已确认 Swing 区间内震荡，Manipulation 为破区间后收回（未收回即失败），Distribution 为反向 BOS/MSS 后的趋势段 | 假突破三段组合命名；不引入独立统计假设 |
| **MMXM** | Market Maker Buy/Sell Model：吸筹 → 工程化曲线 → Smart Money Reversal（扫外部流动性加结构翻转）→ 派发 | 与 AMD/PO3 同构的叙事顺序；未定义唯一算法参数 |
| **SMT** | 相关品种 $(X,Y)$ 在同一时间锚点比较极值：$(H^X_t-H^X_0)(H^Y_t-H^Y_0)<0$（高点背离，低点对称） | 跨品种极值不同步；日内噪声高，需固定相关性与锚点定义 |

需要明确：**BOS / MSS / CHoCH** 共享同一枢轴突破原语，MSS 与 CHoCH 只是逆势结构切换的不同命名；**IFVG / Breaker / Mitigation** 也不引入新机制，都是标准的支撑阻力极性翻转（旧支撑失守变阻力、旧阻力突破变支撑）。把它们当作独立信号会重复计数并放大过拟合风险。

### 1.1 状态机与确认时点

- 每个结构原语都应显式建模为带时间戳的状态机：`active`、`mitigated`、`invalidated`（或翻转为 `breaker`/`IFVG`）；状态转移只能使用转移时刻及之前已收盘的 K 线。
- 枢轴确认存在固定滞后 $L$：$S_H(t;L)$ 在 $t+L$ 才可用；$L$ 越小越灵敏但噪声越多，$L$ 越大确认越慢且回测“提前知道”的诱惑越强。
- 三根 K 线 FVG 的确认时刻是第三根收盘 $t$；若把标签盖在中间 K 线 $t-1$，等价于把决策提前 1 根 K 线。
- 事后扫描得到的 `MitigatedIndex`、`BrokenIndex`、`Swept` 属于结果标签，只能用于统计评估或监督标签，不能作为实时特征输入。
- 未定义状态转移与失效阈值的“结构破坏”“流动性扫荡”仍只是叙事，不是可回测规则。
- 跨流派 `(pivot_time, confirmed_time)` 与 FVG 生命周期 Parity 契约见[流式指标 O(1) 数值稳定性与无重绘市场结构原语](streaming-indicators-numerical-stability-and-structure-primitives.md)。

---

## 2. PD Array 矩阵、区带覆盖率膨胀与 OTE 实证质疑

PD Array 把多周期、多类型的 FVG/OB/Breaker/OTE/NWOG 叠到同一张图。设交易区间跨度 $R = H_{\text{range}} - L_{\text{range}} > 0$，取 $K$ 类活跃区带与区间的交集，其相对宽度为 $w_1,\dots,w_K \in (0,1)$。无论区带如何重叠，并集测度满足精确上界：

$$
\frac{\mu\!\left(\bigcup_{i=1}^K Z_i\right)}{R} \le \min\!\left(1, \sum_{i=1}^K w_i\right).
$$

该不等式不依赖独立性：当 $K=6$ 且每类区带宽度 $w_i=0.10$ 时，右端为 0.60，仅说明最多 60% 区间被覆盖，实际覆盖可能因重叠更少。

若进一步假设价格点固定、各区带相互独立且在允许越界或环绕对称的简化基准下以边际覆盖概率 $w_i$ 均匀随机放置，每类区带至少命中该点的随机概率基准为（若强制各区带完全落于区间内部不越界，则内点被单带覆盖的概率按端点约束升至 $w_i/(1-w_i)$，故下式偏保守）：

$$
P_{\text{hit}} = 1 - \prod_{i=1}^K (1 - w_i).
$$

代入 $K=6$、$w=0.10$ 得 $1-0.9^6=1-0.531441\approx 46.9\%$；再叠加一个宽度 $0.79-0.62=0.17$ 的 OTE 区带，得 $1-0.83\times 0.9^6\approx 55.9\%$。即使完全没有任何预测能力，半数以上价格位置也会落在某个区带内；增加区带类型只会单调提高命中率。

区带宽度幻觉并非 ICT 独有。**Tsinaslanidis, Guijarro & Voukelatos (2022)**（*Expert Systems with Applications*, Vol. 187, 115893）对 1968-01 至 2019-03 的 Dow Jones、NASDAQ、DAX 日线做算法化检验：38.2%/50%/61.8% 斐波那契回撤相对随机非斐波那契控制位没有统计优势，交易规则未跑赢基准；把回撤区带调宽会机械性提高反弹命中率（zone width illusion），但交易表现无论宽度均差。详见 [艾略特波浪与斐波那契比率的数学不可证伪性与实证否定证据](elliott-wave-and-fibonacci-empirical-falsification.md)。该样本为日频股指而非日内 FX，不能直接当作 ICT 日内规则的收益回测；它直接质疑的是同一结构机制：把 OTE 设为 62%–79%（宽 17%）或叠加多层 FVG/OB，机械提高触碰率却不自动产生扣费后正期望。PD Array 矩阵若没有预注册的区带优先级、失效规则与全样本统计，就不可证伪。

### 2.1 独立性边界与命中率算例

- 当所有区带等宽 $w$ 时，精确并集上界为 $\min(1,Kw)$，独立随机放置基准为 $1-(1-w)^K$；两者仅在 $(K-1)w \ll 1$（稀疏小宽度）且几乎不重叠时近似相等，重叠越严重，实际并集越小。
- 边界反例：若 6 个宽 0.10 的区带完全重合，实际并集仅 0.10（10%），而独立随机基准仍为 46.9%；若强制两两不交，并集为 0.60（60%）。因此报告“命中率”必须同时交代区带放置与重叠规则，否则数字无法比较。
- 对单一区带 $K=1$，随机命中率就是其宽度：OTE 为 $0.79-0.62=0.17$（17%），并不构成窄带精确性；把单一区带宽度从 $w$ 增至 $w+\Delta$ 会使随机命中率精确增加 $\Delta$，多区带独立基准下将第 $i$ 带增宽 $\Delta$ 则使总命中率增加 $\Delta\prod_{j\neq i}(1-w_j)$，均为机械几何效应，与条件收益无关。
- 可证伪检验应锁定区带宽度、优先级、失效规则与交易成本，并报告全部触碰样本的条件收益分布，而不是只报总命中率。

---

## 3. 时间框架拆解：Killzones、Silver Bullet、Judas Swing 与夏令时陷阱

以下时间窗均为 ICT 公开从业者分类，全部以纽约本地时间 `America/New_York` 表示（EST 为 UTC-5、EDT 为 UTC-4）。变体边界不唯一，表中保留冲突；日内季节性证据只说明何时更活跃，不证明方向性规则有效。

| 窗口/概念 | 纽约本地时间（EST/EDT） | UTC 换算（EDT / EST） | 说明与变体 |
|---|---|---|---|
| **Asian Killzone** | 20:00–00:00 | 次日 00:00–04:00 / 次日 01:00–05:00 | 亚洲时段流动性积累；硬编码 UTC 在 EST 月份提前 1 小时 |
| **Midnight Open** | 00:00 | 04:00 / 05:00 | 日内参考锚，不是交易窗口 |
| **London Killzone** | 02:00–05:00 | 06:00–09:00 / 07:00–10:00 | 伦敦盘初；Judas Swing 假突破标签挂于此段，但无独立统一定义 |
| **Silver Bullet — London** | 03:00–04:00 | 07:00–08:00 / 08:00–09:00 | 1 小时观察窗 |
| **NY AM Killzone** | 07:00 或 08:30–11:00 | EDT 11:00–15:00 / EST 12:00–16:00；08:30 变体：EDT 12:30–15:00 / EST 13:30–16:00 | 起点存在 07:00 与 08:30 变体；08:30 与美国预定宏观公告时点重合 |
| **Silver Bullet — NY AM** | 10:00–11:00 | 14:00–15:00 / 15:00–16:00 | 1 小时观察窗 |
| **NY PM / London Close Killzone** | 13:30–16:00（部分变体 10:00–12:00） | 13:30 变体：EDT 17:30–20:00 / EST 18:30–21:00；10:00–12:00 变体：EDT 14:00–16:00 / EST 15:00–17:00 | 边界变体冲突；`smc.py` 硬编码 London close kill zone 14:00–16:00 UTC 恰等于 EDT 下 10:00–12:00 |
| **Silver Bullet — NY PM** | 14:00–15:00 | 18:00–19:00 / 19:00–20:00 | 1 小时观察窗 |
| **NWOG** | 周五 17:00 至周日 18:00 | 周五 21:00/22:00 UTC 至周日 22:00/23:00 UTC | 周末跳空参考带；周五收盘与周日重开均按纽约时区 |

Judas Swing 不是独立可检验窗口，只是 London Killzone 盘初假突破的从业者标签；Silver Bullet 也仅指定三个 1 小时观察窗，未附可验证的方向、入场价与失效规则。

剥离 IPDA（Interbank Price Delivery Algorithm）神秘叙事：**Andersen & Bollerslev (1998)**（*Journal of Finance*, 53(1), 219–265）将 5 分钟 DM-USD 收益波动率分解为三部分：日内活动季节性（含欧美重叠时段峰值）、美国预定宏观公告（尤其 8:30 AM EST 造成局部急剧且快速衰减的波动尖峰）与长期 ARCH 持续性。它证明的是波动率与信息到达的时段周期性，并非 Silver Bullet 方向性 Alpha；08:30 AM EST 也恰好与 NY AM Killzone 的 08:30 变体边界重合。

**Ranaldo (2009)**（*Journal of Banking & Finance*, 33(12), 2199–2206）与 **Breedon & Ranaldo (2013)**（*Journal of Money, Credit and Banking*, 45(5), 953–965）记录主要货币对中本币在本地营业时段系统性贬值、在外国工作时间升值，且日内订单流镜像该模式（本地参与者在本币时段净买入外币，形成交易商库存与组合平衡报价压力）。这解释的是市场分割与时段订单流，而不是任何可观察的银行间定向算法（IPDA）。

### 3.1 时段微结构证据的可检验含义

- **Andersen & Bollerslev (1998)** 的证据支持“何时波动更大、流动性更厚或更薄”的预测：欧美重叠时段与 8:30 AM EST 宏观公告窗口的波动率尖峰可用于波动率缩放、点差与滑点预算及事件过滤，但不提供方向性入场信号。
- **Ranaldo (2009)** 与 **Breedon & Ranaldo (2013)** 的证据支持“本地营业时段本币偏弱、外国时段偏强”的日内漂移与订单流解释；它依赖市场分割与交易商库存，不能推出存在统一 IPDA 或每次扫荡的反转义务。
- 对 Judas Swing 或 Silver Bullet 的诚实零假设是“与同一时段随机入场相同”：必须预先固定方向、入场价、止损、止盈与所有场次，再做样本外扣费比较。
- 任何把亏损归因于“算法未交付流动性”的解释都无法被数据反驳，只能视作叙事而不是风控或回测假设。

### 夏令时与硬编码 UTC 陷阱

- 纽约本地时区在 EST（UTC-5）与 EDT（UTC-4）之间切换，美英夏令时切换存在**春季约 2–3 周、秋季恰 1 周**（分别 14–21 天与 7 天）的不同步窗口（美国为 3 月第二个周日与 11 月第一个周日，英国为 3 月与 10 月最后一个周日）；任何硬编码 UTC 的 Killzone 在切换后都会整体偏移 1 小时。
- 典型漂移：`smc.py` 的 `sessions` 将 Asian kill zone 硬编码为 00:00–04:00 UTC，只在 EDT 等于 20:00–00:00 NY，EST 下变为 19:00–23:00 NY；London open kill zone 6:00–9:00 UTC 只在 EDT 等于 02:00–05:00 NY，EST 下变为 01:00–04:00 NY；New York kill zone 11:00–14:00 UTC 在 EDT 下已是 07:00–10:00 NY（结束早 1 小时），EST 下更是 06:00–09:00 NY。
- 正确做法：存储 tz-aware UTC 时间戳，切窗时转换到 `America/New_York`，用交易所时区日历而不是字符串替换处理 DST。

---

## 4. 开源实现源码审计与零前视因果改造

本节只记录基于公开源码实读核实过的实现行为，不对盈利能力或实盘可用性下结论；`cantolab/forever-model` 因无正式 `LICENSE` 文件零源码摘录。

### 4.1 `joshyattridge/smart-money-concepts`（MIT，commit `1b62fd6`，`smc.py` v0.0.27）

| 函数 | 源码行为（实读核实） | 前视/重绘/失真后果 |
|---|---|---|
| `fvg(ohlc, join_consecutive=False)` | 条件 `high.shift(1) < low.shift(-1)` 且 `close > open`（看空对称），使用下一根 `low/high.shift(-1)` 却把 FVG 标在当前中间 K 线索引；`MitigatedIndex` 对 `i+2:` 全未来扫描；`join_consecutive` 向前合并相邻缺口 | 需下一根收盘才成立却回标到 $t-1$，提前 1 根 K 线；`MitigatedIndex` 是事后结果标签，回测不可当已知特征 |
| `swing_highs_lows(ohlc, swing_length=50)` | 内部 `swing_length *= 2`；比较 `high == high.shift(-(swing_length//2)).rolling(swing_length).max()`，以当前 K 线为中心的 100 根窗口 | 需要未来 50 根 K 线确认，是明确前视与重绘：当前 bar 就“知道”未来 50 根内是否最高 |
| `bos_choch(ohlc, swing_highs_lows, close_break=True)` | 信号盖在 `last_positions[-2]`（枢轴索引而非突破 K 线）；对 `i+2:` 未来扫描 `BrokenIndex`；事后剔除未突破及被后续重叠覆盖的信号 | 时间戳回填到枢轴加事后剪枝；回测会保留“曾经有效”的信号并错置触发时刻 |
| `ob(ohlc, swing_highs_lows, close_mitigation=False)` | `OBVolume`/`Percentage` 使用未来 `close_index` 及前 1/2 根成交量；当 breaker 且价格越过 OB 时把 OB 字段清零删除 | 未来成交量泄漏加历史失效块被删除，制造幸存者偏差 |
| `liquidity(ohlc, swing_highs_lows, range_percent=0.01)` | `pip_range = (high.max() - low.min()) * range_percent` 使用全样本全局高低差；未来扫描 `i+1:` 生成 `Swept`；仅至少 2 个相近波段点成组 | 全样本极差泄漏未来信息；`Swept` 是事后标签；分组依赖波段识别器 |
| `previous_high_low(ohlc, time_frame='1D')` | 对全序列 `resample(time_frame).dropna()`；`prev_period_idx = periods_before - 2`；`BrokenHigh/Low` 用组内 `cummax`/`cummin` | 重采样边界与索引偏移需逐 bar 对齐；全序列重采样不能直接用于因果回测 |
| `sessions(ohlc, session, start_time='', end_time='', time_zone='UTC')` | 硬编码 UTC 窗口（Sydney 21:00–06:00、Tokyo 00:00–09:00、London 07:00–16:00、New York 13:00–22:00、Asian kill zone 00:00–04:00、London open kill zone 6:00–9:00、New York kill zone 11:00–14:00、london close kill zone 14:00–16:00），无 DST 调整；`time_zone.replace('UTC','Etc/GMT')` 将 UTC+5 映射为 `Etc/GMT+5`（POSIX 符号反转等于 UTC-5） | 无 DST 导致固定漂移 1 小时；UTC+N 被映射到 UTC−N，例如 UTC+5 变成 UTC-5，偏差 10 小时 |
| `retracements(ohlc, swing_highs_lows)` | 依赖 `swing_highs_lows`（继承 50 根未来窗口）；输出经 `np.roll(...,1)` 后移一根；剔除前 3 次方向切换 | 继承波段前视；`np.roll` 后移还会在边界首尾回绕 |

### 4.2 `cantolab/forever-model`（commit `5a41211`，GitHub API `license=null`，无 LICENSE 文件，仅 README 口头声明 MIT，本文零源码摘录）

仓库仅含 `README.md`、`foreverModel.pine`（1383 行）、`foreverByHDJ.pine`（2237 行）两个 Pine v6 指标，无回测引擎；GitHub API `license=null` 且仓库无 `LICENSE` 文件，README 的 License 节仅文字声明 “MIT. Do whatever you want with it”，不能当作已核验 SPDX 许可。`foreverModel.pine` 第 1013–1034 行与 `foreverByHDJ.pine` 第 1294–1311、2184 行在 `request.security` 中启用了 `barmerge.lookahead_on`：其中多数已加 `[1]`–`[3]` 历史偏移的元组项遵循 TradingView 官方防重绘惯例（详见 [TradingView Pine Script 回测引擎失真与重绘陷阱](../03-backtesting-validation/tradingview-pinescript-backtest-and-repaint-pitfalls.md)），**真正的历史前视泄漏**来自同一调用里未做历史偏移的序列（SMT 对照标的 `high`/`low` 与未偏移高周期枢轴函数）。此外，`foreverByHDJ.pine` 第 13 行开关 `discardInvalid` 默认 `true`（第 1076–1085 行将已止损失败交易从历史记录中彻底移除）；`foreverModel.pine` 第 789–794 行在价格触及止损时调用 `ob.deleteOB()` 从列表移除失效块，第 12 行 `showHistory=1` 仅保留止盈冻结历史；第 66–72 行默认过滤时段为 0200–0500、0800–1100、1330–1615、1800–2100（源码未显式标注目标时区）。作者 README 自述不建议照搬交易，并承认 FVG 极常见、日内 SMT 噪声高、OB 只是入场工具而非模型本身，未提供任何回测统计；未运行或复现该 Pine 指标。

### 4.3 零前视因果参考片段

以下片段把确认严格锁定在信息可用时刻；`index` 必须为 tz-aware UTC 时间戳，`ZoneInfo("America/New_York")` 自动处理 EST/EDT。示例 Killzone 采用 07:00 的 NY AM 变体；改用 08:30 只需把 420 改为 510。

```python
from zoneinfo import ZoneInfo
import pandas as pd

NY = ZoneInfo("America/New_York")

def add_causal_features(df: pd.DataFrame) -> pd.DataFrame:
    h, l = df["high"], df["low"]
    # 5-bar fractal: at close t confirm pivot t-2 from t-4..t only
    df["swing_high"] = (h.shift(2) > h.shift(4)) & (h.shift(2) > h.shift(3)) & (h.shift(2) > h.shift(1)) & (h.shift(2) > h)
    df["swing_low"] = (l.shift(2) < l.shift(4)) & (l.shift(2) < l.shift(3)) & (l.shift(2) < l.shift(1)) & (l.shift(2) < l)
    # Bullish FVG known at t close: low[t] > high[t-2]; stamp at t, never t-1
    df["bull_fvg"] = (l > h.shift(2)) & (df["close"].shift(1) > df["open"].shift(1))
    return df

def ny_session_masks(index: pd.DatetimeIndex) -> pd.DataFrame:
    ny = index.tz_convert(NY)  # input must be tz-aware UTC
    hm = ny.hour * 60 + ny.minute
    windows = {"sb_london": (180, 240), "sb_am": (600, 660), "sb_pm": (840, 900),
               "kz_asia": (1200, 1440), "kz_london": (120, 300), "kz_ny_am": (420, 660)}
    return pd.DataFrame({k: (hm >= a) & (hm < b) for k, (a, b) in windows.items()}, index=index)
```

### 4.4 前视审计最小检查清单

- 时间戳纪律：任何特征只能使用决策时刻已收盘的数据；逐 bar 重算并在下单前断言特征可用时间不晚于决策时间。
- 滚动窗口方向：把中心化 `rolling` 与 `shift(-k)` 改为尾随窗口，或把确认标签显式后移到可用 bar；用扰动未来数据的因果测试验证历史输出不变。
- 结果标签隔离：`MitigatedIndex`、`BrokenIndex`、`Swept`、`BrokenHigh/Low` 等事后列不得进入实时特征；监督标签需按事件实际可知时刻对齐。
- 全样本统计禁令：`high.max()`、`low.min()`、`resample().dropna()`、全样本分位数必须改为扩展窗或 as-of 计算，并检查未完成周期。
- 时区与日历：统一 tz-aware UTC 存储、以 `ZoneInfo("America/New_York")` 转换，单测 EST/EDT 切换与美英错位周。
- 回测一致性：加入确认滞后与下一根可成交价假设，把删失效块、默认过滤时段和 `lookahead_on` 与实盘逻辑逐项对齐后重跑。

---

## 5. 失效方式、风控边界与反面证据

1. **隐性前视与事后重绘**：`smc.py` 的 `fvg` 把依赖 $t$ 收盘的条件回标到 $t-1$（提前 1 根 K 线），`swing_highs_lows` 需要未来 50 根 K 线，`liquidity` 用全样本高低差缩放，`bos_choch`/`fvg` 还输出事后 `BrokenIndex`/`MitigatedIndex`；`forever-model` 则在未做历史偏移的序列上使用 Pine `lookahead_on`。原样回测会系统性高估胜率并制造并未发生的入场时点。
2. **幸存者幻觉与 PD Array 不可证伪性**：`ob()` 在价格越过 breaker 时把失效 OB 字段清零删除，`forever-model` 默认 `discardInvalid=true` 删除已止损交易、`deleteOB()` 删除失效 OB、`showHistory=1` 只冻结止盈单，图表只剩“成功案例”。叠加多周期 FVG/OB/OTE 矩阵后，如第 2 节所示覆盖率单调上升，任何结果都能事后指认某个区带“命中”；把亏损归因于 IPDA 未触发也让叙事不可证伪。
3. **同行评审订单流证据反驳“扫荡必反转”**：
   - **Osler (2003, Journal of Finance)**：基于专有外汇做市商订单簿，止盈单与止损单均聚集在整数关口附近（如 `.00`、`.50`）；止盈单聚集在关口上起负反馈（稳定或反映趋势），止损单聚集在关口略外侧，触发后起正反馈并加速趋势。
   - **Osler (2005, Journal of International Money and Finance)**：止损单成交触发正反馈价格瀑布（price cascades），冲击幅度更大、持续更久（数小时级统计显著，通常不延续到次日），非知情订单流可解释高频外汇收益厚尾。把 Manipulation 腿当必反转去反手，是站在正反馈对面接刀。
   - **Brunnermeier & Pedersen (2005, Journal of Finance)**：掠夺性交易（predatory trading）需要同时具备被迫平仓的困境大额交易者与同向交易对手方，造成价格过冲后部分回补；单凭 OHLC 影线形态不构成“猎杀止损”证据，必须有订单流、强平或困境交易证据。
   - 适用边界：这些证据来自外汇做市商与订单流研究，不能直接验证零售 OB/FVG/Breaker 规则，也不能用无订单流的 K 线臆测替代。
4. **高盈亏比与窄止损叙事陷阱**：把止损紧贴 OB/FVG 边缘以博取 3R–5R，表面提高名义盈亏比，实质把止损塞进日内噪声与止损聚集带（Osler 2003 止损聚集在整数关口略外侧；Osler 2005 触发后正反馈加速），抬高 whipsaw 扫损率；盈亏比并不免费创造正期望，需与触发概率、点差、滑点和尾部损失联合检验。参见 [止损几何学：固定百分比、ATR 止损、时间止损与追踪锁利的收益分布权衡](../05-risk-portfolio/stop-loss-geometry-and-tail-cost.md)。
5. **变体漂移与单场次右尾晒单偏差**：Killzone 边界存在从业者变体（London Close 13:30–16:00 NY 对比 10:00–12:00 NY；NY AM 07:00 对比 08:30 起），不同边界对应不同 UTC 换算与回测结果；单场次盈利截图只是未公开全试验池的右尾，未包含从未回收的扫荡与已止损场次。检验必须预注册唯一时间窗、把全部场次计入并扣除交易成本。

---

## 关联卡片

- [江恩摆动图（Gann Swing Chart）、HiLo Activator 与波段突破陷阱](gann-swing-chart-and-pivot-breakout.md)
- [平均 K 线 Heikin-Ashi、砖形图 Renko 与回测成交价幻觉](heikin-ashi-and-renko-bars.md)
- [主动买卖差 Delta、累积成交量差 CVD 与背离陷阱](cvd-and-order-flow-delta.md)
- [指标计算的 6 大工程坑](technical-indicator-computation-pitfalls.md)
- [回测十二大陷阱](../03-backtesting-validation/twelve-backtest-pitfalls.md)
- [止损几何学：固定百分比、ATR 止损、时间止损与追踪锁利的收益分布权衡](../05-risk-portfolio/stop-loss-geometry-and-tail-cost.md)
- [加密永续合约强平瀑布与去杠杆后流动性反弹](../02-strategies/crypto/crypto-liquidation-cascade-reversal.md)
- [日本蜡烛图形态：跨市场同行评审实证、TA-Lib 源码陷阱与连续 OHLC 重构](japanese-candlestick-patterns-empirical-and-engineering.md)
- [缠论形式化审计：六级递归状态机、确认滞后重绘与开源实现对照](chan-theory-formalization-and-repainting-audit.md)
- [威科夫方法论的量化形式化：三大定律、无前视事件与 Phase 标签隔离](wyckoff-methodology-quantitative-formalization.md)
- [艾略特波浪与斐波那契比率的数学不可证伪性与实证否定证据](elliott-wave-and-fibonacci-empirical-falsification.md)
- [伦敦开盘区间突破与跨时区流动性释放](../02-strategies/currencies/london-session-breakout.md)
- [流式指标 O(1) 数值稳定性与无重绘市场结构原语](streaming-indicators-numerical-stability-and-structure-primitives.md)
- [TradingView 头部开源指标源码级审计：Lorentzian / SMC / Squeeze / UT Bot / WaveTrend 与 PineCoders 原语](tradingview-top-scripts-source-audit.md)
- [FX 基准定盘微结构：东京 Nakane、ECB 与伦敦 WMR 16:00 的三定盘日内节律](../02-strategies/currencies/fx-benchmark-fixings-gotobi-and-wmr.md)
