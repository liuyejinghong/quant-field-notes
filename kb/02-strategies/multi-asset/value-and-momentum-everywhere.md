---
id: strat-value-and-momentum-everywhere
title: "价值 + 动量无处不在"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset]
tags: [multi-asset, value-and-momentum, cross-asset, factor-investing, separate-sleeves, trade-netting]
evidence: peer-reviewed
sources:
  - "Asness, C. S., Moskowitz, T. J. & Pedersen, L. H. (2013). *Value and Momentum Everywhere.* Journal of Finance, 68(3), 929–985."
  - "Moskowitz, T. J., Ooi, Y. H. & Pedersen, L. H. (2012). *Time Series Momentum.* Journal of Financial Economics, 104(2)."
  - "Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. & Vrugt, E. B. (2018). *Carry.* Journal of Financial Economics, 127(2), 197-225."
  - "Brooks, J. (2017). *A Half Century of Macro Momentum.* AQR Capital Management White Paper, August 2017."
  - "Baz, J., Granger, N., Harvey, C. R., Le Roux, N. & Rattray, S. (2015). *Dissecting Investment Strategies in the Cross Section and Time Series.* Man Group / SSRN Working Paper 2695101."
  - "Ilmanen, A. (2011). *Expected Returns: An Investor's Guide to Harvesting Market Rewards.* Wiley; Ilmanen, A. (2022). *Investing Amid Low Expected Returns.* Wiley."
  - "Carlos Morales (2026), Don't Mix What Should Be Separated: Why Combining Value and Momentum Signals Destroys Alpha, SSRN 6255159（secondary 摘要；未读全文）"
  - "Quantpedia (2026-12-08), Don't Mix What Should Be Separated: Why Combining Value and Momentum Signals Destroys Alpha, https://quantpedia.com/dont-mix-what-should-be-separated-why-combining-value-and-momentum-signals-destroys-alpha/（secondary）"
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-21
summary: "在八大市场横截面上同步构建市场中性价值与动量多空组合，利用二者约 -0.4 至 -0.6 的结构性负相关实现低相关性风险对冲，但受共同流动性冲击与跨资产因子自由度约束。"
---

# 价值 + 动量无处不在

> **核心判断**：价值与动量并非仅属于股票的局部异象，而是横跨股票、国家股指、主权债、外汇与商品的全球共同因子结构；单看任一风格都存在数年级漫长回撤，真正的机构级红利来自二者约 $-0.4$ 到 $-0.6$ 的深度负相关——50/50 风险等权组合在不牺牲期望收益的前提下大幅压缩尾部回撤并提升夏普比率。

| 维度 | 机构实务画像 |
|---|---|
| 难度与定位 | 🟡 中高阶 / 机构级多资产替代风险溢价（ARP）核心底座 |
| 调仓频率 | 月度再平衡（动量年化换手约 1.5–2.5 倍，价值约 0.4–0.8 倍，合并组合因内部轧差换手显著降低） |
| 覆盖资产池 | 4 个个股市场（美、英、欧、日）+ 4 个宏观跨资产市场（国家股指、G10 利率债、G10 外汇、大宗商品期货） |
| 典型容量 | 百亿美元级（宏观期货腿容量极大，个股多空腿受融券与小盘流动性约束） |

## 核心机制与经济逻辑

Asness, Moskowitz & Pedersen (2013) 在 8 个迥异市场中证实了两大统一事实：第一，价值与动量在每个资产类别内部均具有显著正溢价；第二，**跨资产的同类风格高度正相关**（股票价值与商品价值、债券价值同向波动），而**资产内外的价值与动量高度负相关**（平均相关系数约 $-0.45$）。

这种结构性负相关源于清晰的微观经济学互补机制：
- **反向价格机制**：动量买入过去 12 个月上涨的资产（推高其估值倍数），价值买入过去 3–5 年下跌变便宜的资产；在趋势延续期动量盈利、价值承压，而在拐点与估值修复期价值暴涨、动量崩盘。
- **共同流动性因子暴露相反**：实证表明全球价值因子对**资金流动性（Funding Liquidity）** 呈负向或弱相关暴露，而动量因子对流动性冲击呈相反符号的敏感度；二者等风险组合天然对冲了大部分宏观流动性风险与风格择时风险，并可在组合层面实现**交易内部轧差（Internal Crossing）**；本卡引用的“削减 20%–35%”是无引用经验估计，实际幅度取决于两腿持仓重叠率。

## 精确信号与跨资产定义

### 1. 跨资产价值与动量统一指标矩阵

| 资产类别 | 价值信号 $V_i(t)$（越高越便宜） | 动量信号 $M_i(t)$（12-1 跳过近 1 月） | 底层交易工具 |
|---|---|---|---|
| 个股（美/英/欧/日） | 账面市值比 $B_i(t) / ME_i(t)$（滞后 6 月财务数据防前视） | 过去 12 至 1 月累计收益 $r_{i,t-12:t-2}$ | 现金股票多空 / 掉期（Swap） |
| 国家股指 | 周期调整盈利收益率或指数账面市值比（MSCI B/P） | 股指期货过去 12-1 超额收益 | 股指期货（MSCI 国家合约） |
| 主权国债 | 5 年期实际收益率（10Y 名义收益率减通胀预期）或 5 年收益率变化 | 10Y 国债期货过去 12-1 超额收益 | G10 国债期货（持续久期调整） |
| 外汇（G10） | 5 年实际汇率负变化（相对 PPP 偏离）：$-\ln(S_{t}/S_{t-60}) + \Delta\text{CPI}_{t-60:t}$ | 含利差即远期过去 12-1 总收益 | 1M FX 远期 / 期货 |
| 大宗商品 | 5 年现货价格对数负变化：$\ln(\bar{P}_{t-54:t-66} / P_t)$ | 展期调整期货过去 12-1 超额收益 | 流动性主力商品期货 |

### 2. 秩标准化权重与 50/50 风险预算组合

在每个资产类别 $c$ 与风格 $s \in \{V, M\}$ 内部，Asness 等人采用**无极端值影响的横截面秩加权（Rank-Weighted Zero-Cost Portfolio）**。设资产 $i$ 在当期横截面共 $N_c$ 个标的中的信号排名为 $\text{rank}(S_{i,t}) \in \{1, \dots, N_c\}$，横截面均值为 $\bar{r}_c = (N_c + 1)/2$：

$$w_{i,t}^{(c,s)} = c_t \left(\text{rank}(S_{i,t}) - \bar{r}_c\right), \qquad \sum_{w_i > 0} w_i = +1,\quad \sum_{w_i < 0} w_i = -1$$

先在各资产类别内将价值与动量按目标波动率（或等波动率倒数）缩放至相同风险水平 $\sigma_{\text{target}}$，再合成跨资产 50/50 组合：

$$r_{t}^{\text{COMBO},c} = 0.5\,\frac{\sigma_{\text{target}}}{\hat{\sigma}_{V,t-1}^c}\,r_t^{V,c} + 0.5\,\frac{\sigma_{\text{target}}}{\hat{\sigma}_{M,t-1}^c}\,r_t^{M,c}, \qquad r_t^{\text{EVERYWHERE}} = \sum_{c} \omega_c\, r_t^{\text{COMBO},c}$$

其中 $\hat{\sigma}_{s,t-1}^c$ 为滚动 36 个月（或日频 EWMA）实现的因子波动率，跨资产权重 $\omega_c$ 按各资产类别组合的逆波动率设定，使股票、利率、外汇与商品四条线贡献近似相等的风险预算。

## 四风格 ARP 扩展：把 Carry 与宏观动量接进同一风险预算

价值与动量的 50/50 组合解决的是“两个负相关风格互相减震”，但风格数量本身不是风险预算的终点。把横截面扩展到四类信号后，同一套风险预算框架能吸收更多正交收益流：

| 信号族 | 排序变量 | 信号来源 | 与价格趋势的关系 |
|---|---|---|---|
| 价值（Value） | 价格相对长期锚的偏离 | 价格历史加基本面锚 | 逆向 |
| 动量（Momentum） | 过去 12-1 个月收益 | 价格历史 | 同向 |
| 套息（Carry） | 当前价格曲线隐含的持有收益 | 曲线、基差、利差、Theta | 与趋势不同源 |
| 宏观动量（Macro Momentum） | 宏观基本面趋势的变化方向 | 增长与通胀预测、出口加权汇率、前端利率 | 与趋势同源但不同信号 |

口径上要分清两件事。Ilmanen (2011, 2022) 给出的四大系统性风格溢价是 Value、Momentum、Carry、Defensive，其中 Defensive 是低 beta 防御风格，更接近风险预算内部的偏斜调整；宏观动量不属于这四类价格型风格，而是一条独立的**基本面信号族**。本卡把 Carry 与宏观动量接进来，理由是二者在横截面上与价值、动量不同源。

### 1. Carry：第三类价格型风格

Koijen et al. (2018) 的无模型定义是“若价格不变，持有期内能拿到的收益”。落到横截面风格上，每个资产类别都有自己的 carry 观测口径：股票用股息率减短期融资利率，债券用零息曲线的斜率加滚降，商品用期货基差，外汇用远期贴水，信用用信用利差加信用曲线滚降，期权用有限到期的 Theta 项。做多高 carry、做空负 carry，并沿用本卡同一套秩标准化零净敞口权重。

它与价值的关键区别：价值回答“价格相对长期锚贵不贵”，carry 回答“今天的曲线愿意付我多少持有收益”。两者在商品上最容易混淆——5 年价格反转（价值）与近远月基差（carry）高度相关但不相同：前者是长期均值回归，后者是库存与便利收益的即时读数。单资产类别 carry 的年化夏普典型落在约 $0.5\text{–}0.9$（商品约 $0.63$），跨资产合成的全球套息因子夏普可越过 $1.0$；符号约定与八类资产的映射见 [跨资产套息与全球套息因子](cross-asset-carry-and-global-carry-factor.md)。

### 2. 宏观动量：第四类信号族

宏观动量不读价格，读基本面趋势：增长与通胀预测变化、出口加权汇率贬值、前端收益率变化、股票超额收益。每个“主题 × 资产类别”单元同时建多空与方向性组合，32 个子组合等权合成，在 Brooks (2017) 1970–2016 假设性毛收益回测中与趋势跟踪相关性约 $0.4$、与分散风格溢价约 $0.2$；50/50 宏观动量加趋势把最大回撤从 $-23.5\%$ / $-21.6\%$ 压到 $-12.8\%$。细节见 [系统宏观与宏观动量](systematic-global-macro-and-macro-momentum.md)。

把它接进本卡的风险预算时必须接受一个口径事实：宏观动量的方向性腿保留净方向暴露，而本卡的价值与动量腿是纯多空市场中性。直接把两者的夏普并列比较会高估宏观动量的“风格溢价”成分（Brooks 2017 的 Footnote 19 对此有明确提示）。

### 3. CS 与 TS：同一风格的两种实现

Baz et al. (2015) 把 Carry、Momentum、Value 三种 ARP 风格各拆成两种实现：横截面（CS，市场中性相对价值）与时间序列（TS，方向性、保留净暴露），覆盖股票、债券、外汇与商品。两条结论对组合构建直接有用：

- **市场级共同风险因子（主导主成分）决定 CS 与 TS 何时占优**：不同市场结构与共同因子强度会改变相对价值（CS）与方向性（TS）的相对表现；
- **跨资产组合 CS 与 TS 可改善分散化**：两类实现承担的风险结构不同，跨资产合并后的分散化优于任一单一口径。

对本卡的含义是：价值与动量同样有 CS 与 TS 两个版本，回测里的夏普必须先说清是哪一个。本卡上面的 50/50 组合是 CS 口径，而 [时间序列动量](time-series-momentum.md) 卡里的趋势是 TS 口径——两者的“夏普”不可直接相减。

### 4. 同一风险预算下的合成

设第 $s$ 个信号族的组合收益为 $r_t^s$、事前波动率为 $\hat{\sigma}_{s,t-1}$、风险预算为 $b_s$：

$$r_t^{\text{ARP}} = \sum_{s} b_s \frac{\sigma_{\text{target}}}{\hat{\sigma}_{s,t-1}}\, r_t^{s}, \qquad \sum_s b_s = 1$$

风险预算 $b_s$ 应基于相关性矩阵与回撤容忍度校准，而不是各风格的样本内夏普——后者会把权重推向近年表现最好的那一条腿，等价于隐性的风格择时。

## 信号层合成：混合排名 vs 独立组合（Separate Sleeves）

上面的风险预算回答了“给价值与动量各分多少风险”，但没有回答更前一步的问题：**两个信号应先合成一个分数再选股（混合排名），还是各自独立选股定权（独立组合，Separate Sleeves）？** Carlos Morales (2026, SSRN 6255159；Quantpedia 2026-12-08 摘要) 在美股 Top 1000 上比较了这两种做法：2000–2026，美元中性、月度调仓、每边 100 只。口径边界必须先说清：**未读论文全文，仅据 Quantpedia 二手摘要；摘要未明说成本口径（仅提示持仓与交易更频繁）；仅美股样本；独立组合每边最多 200 只（推定），持仓更多、空头动量腿的尾部风险更高。**

| 组合 | 年化收益 | 年化波动 | Sharpe | 最大回撤 |
|---|---|---|---|---|
| 单价值 | 4.07% | 6.97% | — | — |
| 单动量 | 0.61% | 11.47% | — | $-51.29\%$ |
| 合并排名 | 3.01% | 7.71% | 0.157 | $-26.61\%$ |
| 独立组合（Separate Sleeves） | 2.73% | 5.51% | 0.168 | $-17.48\%$ |
| 波动率匹配后的合并排名 | 2.21% | 5.51% | — | — |

要点：

- 价值与动量两条独立腿的收益相关性约 $-0.349$；独立组合把两条腿的负相关完整保留下来，波动降到 $5.51\%$、最大回撤压到 $-17.48\%$（合并排名为 $-26.61\%$）；
- 合并排名的绝对收益更高（$3.01\%$ vs $2.73\%$），但波动与回撤也更大，Sharpe 反而略低（$0.157$ vs $0.168$）；
- 在波动率匹配到同一水平后，独立组合年化 $2.73\%$、合并排名 $2.21\%$，**独立组合多出约 52bp/年**——但这只是零现金收益缩放口径（$3.01 \times 5.51/7.71 = 2.15\%$，与 $2.21\%$ 接近）；按 27 年复利，\$100 变为约 \$207 vs \$180；
- 由报告数字反推，Sharpe 按约 $1.80\%$ 的无风险利率计超额收益（$2.73-0.168\times5.51\approx1.80$，$3.01-0.157\times7.71\approx1.80$）。若按一致的 $rf$ 口径，合并排名降杠杆至 $5.51\%$ 波动时应给释放的约 $28.5\%$ 现金计 $rf$：$1.80 + 0.7147 \times (3.01 - 1.80) = 2.67\%$，而非 $2.21\%$；此时真实风险调整差约 **+6bp**（$\Delta\text{Sharpe}=0.011 \times 5.51\% \approx 6\text{bp}$），且在 27 年样本内远不显著（Sharpe 标准误约 $0.19$）。

### 信号层 Separate Sleeves 与执行层内部轧差不是一回事

这是最容易混淆的地方，必须分开：

| 层次 | 做什么 | 对持仓/成本的影响 |
|---|---|---|
| **信号层：混合排名** | 先把价值分与动量分加权成一个综合分，再按综合分选每边 100 只 | 改变选股与暴露结构，丢掉两条腿的独立尾部与负相关 |
| **信号层：独立组合** | 价值腿单独选 100 多/100 空并定权 $w_i^V$；动量腿单独选 100 多/100 空并定权 $w_i^M$ | 最终持仓是两条腿的并集，保留各自暴露与负相关；每边最多 200 只 |
| **执行层：内部轧差** | 两腿已经各自定权后，汇总净目标 $w_i^{\text{net}}=w_i^V+w_i^M$，只交易相对当前持仓的净变动 $\Delta w_i^{\text{net}}=\Delta w_i^V+\Delta w_i^M$ | 净权重不变，但毛敞口从 2.2 降至 0.8（若按毛敞口定波动目标会触发再缩放）；同一股票上两腿反向订单互相抵消，换手与冲击成本下降 |

两者不仅不矛盾，一个可行的工程范式是**信号层分离 + 执行层轧差**（仍须权衡更高持仓数与换手代价）：先在信号层用独立组合保留两条腿各自的选股与负相关性，再在下单前把两腿的目标权重相加、按净额交易来降低换手。混合排名则是在信号层就把两条腿揉成一个分数，不能用执行层轧差补救。本卡“摩擦与容量现实”里的 $w_i^{\text{net}}=w_i^V+w_i^M$ 说的是后一层——执行层轧差，不是信号层混合排名。

玩具算例（3 只股票，目标权重占组合净值）：

```python
import numpy as np
V = np.array([0.6, -0.4, -0.2])   # 价值腿目标权重
M = np.array([-0.3, 0.5, -0.2])   # 动量腿目标权重
net = V + M                       # 执行层净目标权重
print(net)                        # [ 0.3  0.1 -0.4]
print(abs(V).sum() + abs(M).sum(), abs(net).sum())  # 2.2 0.8
# 下一期两腿反向微调、净目标不变：V2=(0.5,-0.3,-0.2), M2=(-0.2,0.4,-0.2)
V2 = np.array([0.5, -0.3, -0.2]); M2 = np.array([-0.2, 0.4, -0.2])
print(abs(V2 - V).sum() + abs(M2 - M).sum(), abs((V2 + M2) - net).sum())  # 0.4 0.0
```

从空仓建仓时，两腿分别下单的绝对名义额为 $1.2+1.0=2.2$，执行层轧差后只需交易 $|0.3|+|0.1|+|-0.4|=0.8$，节省约 $63.6\%$ 的成交名义额（玩具示例重叠率高，远高于真实股票组合，仅作机制演示，不能外推到实盘降本比例）；下一期两腿各自换手 $0.4$，但净目标完全没变，轧差后成交为 $0$。这就是“信号层分离保留 Alpha、执行层轧差降低成本”的直观含义。

## 摩擦与容量现实

- **内部轧差降本（Netting Advantage）**：实盘切忌将价值与动量放在两个独立子账户分别下单。当某标的处于动量买单、价值卖单时，在组合层先汇总净权重 $w_i^{\text{net}} = w_i^V + w_i^M$ 再执行，可降低个股腿年化换手与冲击成本（经验估计区间约 20%–35%，无引用；玩具算例 63.6% 高于真实股票重叠率，不能直接外推）。注意这里的轧差发生在**执行层**：信号层仍应先分别选股定权（见上节“信号层合成”），不要把执行层净额化误当成信号层混合排名。
- **跨资产摩擦分层**：宏观腿（股指、G10 国债、FX 远期、主流商品期货）买卖价差仅 1–4 bps、无融券难题、保证金效率高，容量可达数十至上百亿美元；个股多空腿的空头融券费率（小盘高波动股特殊费率可达 2%–10%+）与市场冲击是收益折损主因，实务中通常限定在各市场市值前 17%–30% 的高流动性股票池内运行。
- **宏观期货展期与期限结构耦合**：商品的“5 年价格反转价值”与期限结构升贴水高度相关，若不剥离展期收益（Roll Yield），在深度贴水/升水期可能承担非预期的基差风险。

## 失效方式与反面证据

1. **2018–2020“价值寒冬”与同步回撤（Simultaneous Drawdown）**：尽管长期相关性为负，但在 2018–2020 年间，全球股票价值因子遭遇自 1926 年以来最深回撤（多空回撤超 40%–50%），且在 2020 年 3 月疫情流动性枯竭与 2020 年 11 月疫苗反转等节点，价值与动量出现短周期相关性向正跳变或单边亏损幅度远超另一腿对冲能力，导致 50/50 组合仍录得显著亏损。
2. **宏观价值定义的隐性自由度与数据窥探（Hidden Degrees of Freedom）**：个股价值有清晰会计锚（B/P、E/P、FCF/P），但商品与外汇缺乏内在现金流，以“5 年价格负收益”充当价值代理实质是**长期均值回归**。在结构性通胀中枢迁移、技术替代（如页岩油革命重塑原油均衡价）或央行长期汇率干预下，5 年反转信号会持续逆势接刀，且不同学者对商品/债券价值定义差异巨大，回测存在显著规格挖掘风险。
3. **资金流动性枯竭与拥挤平仓（2007 量化地震式去杠杆）**：由于价值+动量是全球大型量化多策略基金（AQR、Two Sigma 等 ARP 产品）的标配底座，当主经纪商收紧融资保证金或风险平价/多策略基金被迫统一去杠杆时，原本负相关的价值与动量会因**持仓拥挤度（Crowding）** 在极端周度内同时遭遇流动性踩踏。
4. **结构性估值范式迁移（Intangibles & Book Value Decay）**：传统个股账面市值比（B/P）未计入研发与无形资产资本化，在科技轻资产主导的近 15 年美股中有效性显著弱化；若不将单一 B/P 升级为含无形资产调整的综合价值（B/P + E/P + FCF/P + EV/EBITDA），股票价值腿会持续做空高盈利科技龙头并拖累全组合。
5. **四风格叠加不等于四倍分散**：即便宏观动量与分散风格溢价的全样本相关性低至约 $0.2$，四条腿仍非完全独立，且在流动性危机中可能同时受损——carry 崩盘、动量反转、价值接刀、宏观动量在基本面与价格背离期亏损。按“四条腿各 25% 风险预算”叠加得到的分散化收益，小于“四条独立收益流”的算术直觉；风险预算必须按相关性矩阵与尾部相关性校准，而不是按风格数量平均。

## 原始研究与文献

- Asness, C. S., Moskowitz, T. J. & Pedersen, L. H. (2013). *Value and Momentum Everywhere.* Journal of Finance, 68(3), 929–985.
- Asness, C. S., Frazzini, A., Israel, R. & Moskowitz, T. J. (2015). *Fact, Fiction, and Value Investing.* Journal of Portfolio Management, 42(1), 34–52.
- Arnott, R., Harvey, C. R., Kalesnik, V. & Linnainmaa, J. T. (2021). *Reports of Value's Death May Be Greatly Exaggerated.* Financial Analysts Journal, 77(1), 44–67.
- Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. & Vrugt, E. B. (2018). *Carry.* Journal of Financial Economics, 127(2), 197-225.
- Brooks, J. (2017). *A Half Century of Macro Momentum.* AQR Capital Management White Paper, August 2017.
- Baz, J., Granger, N., Harvey, C. R., Le Roux, N. & Rattray, S. (2015). *Dissecting Investment Strategies in the Cross Section and Time Series.* Man Group / SSRN Working Paper 2695101.
- Ilmanen, A. (2011). *Expected Returns: An Investor's Guide to Harvesting Market Rewards.* Wiley.
- Ilmanen, A. (2022). *Investing Amid Low Expected Returns: Making the Most When Markets Offer the Least.* Wiley.

## 关联卡片

[时间序列动量（趋势跟踪）](time-series-momentum.md) · [双动量](dual-momentum.md) · [风险平价](risk-parity.md) · [跨资产套息与全球套息因子](cross-asset-carry-and-global-carry-factor.md) · [系统宏观与宏观动量](systematic-global-macro-and-macro-momentum.md) · [横截面动量](../equities/cross-sectional-momentum.md) · [因子动量与择时标尺](../equities/factor-momentum-and-timing-rulers.md) · [价值（账面市值比）](../equities/value-book-to-market.md) · [外汇价值](../currencies/currency-value.md) · [外汇动量](../currencies/currency-momentum.md) · [商品动量](../commodities/commodity-momentum.md) · [相关性崩塌与分散化失效](../../05-risk-portfolio/correlation-breakdown-and-diversification.md)
- [股息率、总派息率与股东回报率：口径、回购替代与 A 股税后检验](../equities/dividend-payout-and-shareholder-yield.md)
