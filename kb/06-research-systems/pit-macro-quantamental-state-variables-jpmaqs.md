---
id: sys-pit-macro-quantamental-state-variables-jpmaqs
title: "宏观时点状态变量：双时态 Vintage 矩阵、顺序标准化与 JPMaQS 工程边界"
domain: 06-research-systems
subdomain: data-engineering
kind: architecture
markets: [multi-asset, fx, fixed-income, futures]
tags: [point-in-time, macro, vintage, sequential-normalization, jpmaqs, data-engineering, revision-lookahead, regime-overfitting]
evidence: practitioner
sources:
  - "Ralph Sueppel & Lasse Simonsen (2025-04), The Macro-Quantamental Handbook, Macrosynergy, https://macrosynergy.com/wp-content/uploads/2025/04/Macrosynergy-Macro-Quantimental-Investment-Handbook.pdf"
  - "Macrosynergy Research / Lasse de la Porte Simonsen (2026-10-24), Macroeconomic power factors for investors（5 个宏观 Power Factors 公开免费，覆盖 31–32 个货币区并回溯至 2000 年，底层数百个 JPMaQS 指标需订阅）, https://macrosynergy.com/research/free-and-easy-macroeconomic-power-factors-for-investors/"
  - "macrosynergy/macrosynergy（BSD-3-Clause）源码结构：develop 分支 macrosynergy/ 下含 8 个子包（download、learning、management、panel、pnl、securities、signal、visuals；master 仅前 7 个）；management/simulate 提供 make_qdf 与 VintageData 构造历史版本面板；panel/make_zn_scores.py 的 sequential 默认 True、min_obs 默认 261、iis 默认 True（初始 min_obs 窗口默认用窗口内样本内估计回填，仅设 iis=False 才舍弃初始预热期实现严格冷启动无前视），neutral level 与 mean absolute deviation（MAD）顺序估计；signal 子包含 SignalReturnRelations 与 target_positions, https://github.com/macrosynergy/macrosynergy"
  - "J.P. Morgan DataQuery 为 JPMaQS 商用数据接入渠道（J.P. Morgan Macrosynergy Quantamental System, 2023 年推出），开源库只提供方法与流程外壳，不含完整 PIT 数据"
  - "Sueppel & Swandel (2026-12-12), Hierarchical machine learning for global macro trading strategies, Macrosynergy Research, https://macrosynergy.com/research/hierarchical-machine-learning-for-global-macro-trading-strategies/（primary 研究文章，非同行评审）"
updated: 2026-12-21
summary: "宏观回测的前视不在信号里，而在数据版本里：必须用 X(t_obs, t_pub) 双时态矩阵按实际发布时刻截断，再做顺序标准化；即便完全 PIT，2000 年至今仅约 2–3 个利率周期，低频小样本仍会吃掉高维模型的自由度。"
---

# 宏观时点状态变量：双时态 Vintage 矩阵、顺序标准化与 JPMaQS 工程边界

> **核心判断**：宏观策略的"未来函数"极少写在代码里，它藏在数据版本里。用 FRED 或终端上的最新序列做回测，等于让 2015 年的模型知道 2024 年才修订出来的 GDP 终值；而这类前视不会让曲线变形，只会让它在样本内变得更平滑、更懂周期拐点。真正可用的宏观特征必须是**当日实际可得的版本集合**算出来的量，并且标准化参数也只能用当日之前的信息估计。做完这些，你会得到一条诚实的曲线，以及一个更难的坏消息：诚实的宏观样本只有两三个完整周期，自由度从来不在日频观测数里。

---

## 1. 修订前视：最新序列为什么不能直接回测

宏观统计的原始形态是"多次发布、逐步逼近"，而不是"一次公布、永不改变"。三个机制足够解释大部分回测污染：

1. **同一观测期的多版本**。GDP 先出初值，再出第二、第三次估计；就业、零售、工业产出同样有初次发布与后续修订。终值与初值之间的差异不是舍入误差，而是新增样本与口径调整的结果。
2. **基准年重算与口径变更**。统计机构会周期性重算基准年、更新权重与分类，历史序列随之整体改写。一次基准修订可以让十年前某年的增速变动几十个基点。
3. **季节调整的全样本重估**。季节因子通常在每次修订时对整条历史重新估计，于是"某年某月的季节调整后数值"本身是一个随发布批次变化的量。原始未调整序列不变，但加工后的序列会变。

关键在于：**修订方向不是随机噪声**。它往往与周期状态相关（转折点附近的初值更难估计），因此用修订后序列训练的信号会系统性地更贴近事后已知的拐点。这类偏差的危险性在于它在样本内的表现是"宏观择时非常准"，而不是"结果异常"，所以任何基于绩效的排查都发现不了。

把机制落到工程上只有一个动作：**数据表里必须同时存两个时间轴**，而不是只存观测期。

---

## 2. 双时态矩阵与严格因果的状态变量

设宏观序列的元素为 $X(t_{\text{obs}}, t_{\text{pub}})$：$t_{\text{obs}}$ 是经济事件所属期（如 2024Q1），$t_{\text{pub}}$ 是该数值真正向公众发布的时刻（含日期与时区）。在任意交易日 $\tau$，市场可见的信息集是

$$\mathcal{V}_\tau = \left\{\, X(t_{\text{obs}}, t_{\text{pub}}) \;\middle|\; t_{\text{pub}} \le \tau \,\right\}$$

对每个观测期取"当时最新版本"，得到一个单值曲面：

$$X^{*}(t_{\text{obs}}, \tau) = X\!\left(t_{\text{obs}},\, \max\left\{t_{\text{pub}} \le \tau\right\}\right)$$

这一步等价于在双时态表上做一次以 $(t_{\text{obs}}, t_{\text{pub}})$ 为键的 as-of 截断，与[双时态 Feature Store 的 PIT 契约](pit-feature-store-asof-join-and-scheduling-dag.md)是同一套机制，区别只是这里的"实体"是"国家 × 指标"而不是"证券"。

在此之上构造日频的宏观量化状态变量 $Q_c(\tau) = f(\mathcal{V}_\tau)$（$c$ 为国家/货币区），再做**顺序标准化（sequential normalization）**：

$$Z_c(\tau) = \frac{Q_c(\tau) - \mu_{\text{seq}}(\tau)}{\sigma_{\text{seq}}(\tau)}$$

其中 $\mu_{\text{seq}}$ 与 $\sigma_{\text{seq}}$ 只能由 $\{\tau' \le \tau\}$ 的信息估计。这一条比看起来严格得多：如果标准化用了全样本均值与标准差，即使 $Q_c$ 本身完全 PIT，$Z_c$ 也已经含未来信息——截面上"这个国家的通胀是不是异常高"的判定标准，会被未来二十年的数据校准。对以阈值触发（$|Z| > 1$）的规则策略，这种泄露直接改变交易次数。

顺序估计还有一个极易踩中的冷启动默认坑：Macrosynergy 的 `make_zn_scores` 虽然默认 `sequential=True`、`min_obs=261`（约一个交易年，并用中性值与平均绝对偏差 MAD 估计尺度），但其 `iis`（initial in-sample）参数**默认为 `True`**——源码明确把初始 `min_obs` 窗口用该窗口自身的样本内估计向前回填以避免丢失历史，这意味着**默认配置下第一年仍含窗口内轻微前视**。只有显式设置 **`iis=False`**，前 261 个观测才真正不给值、回测起点推迟约一年——这才是用样本长度换严格无前视的显式定价；把 `min_obs` 调小或保留默认 `iis=True` 来保住首年历史，等于把前视重新买回来。同样的默认值风险也适用于分层宏观 ML：Macrosynergy 2026-12-12 的分层机器学习全球宏观研究未明确声明是否显式设 `iis=False`，复用 JPMaQS 面板与 `make_zn_scores` 时必须逐项核查，详见 [分层机器学习全球宏观](hierarchical-ml-global-macro.md)。

---

## 3. 工程落地：八个子包与关键默认值

`macrosynergy/macrosynergy`（BSD-3-Clause）提供的是完整的方法与流程外壳，其模块划分基本对应"从数据到信号到损益"的链条：

| 子包 | 职责 | 与 PIT 相关的关键点 |
| :--- | :--- | :--- |
| `download` | 从 J.P. Morgan DataQuery 拉取 JPMaQS 面板 | 拉取层就要保留发布时点，不能只留观测期 |
| `management` | 面板校验、频率与工作日对齐、交易日历 | `simulate` 提供 `make_qdf` 与 `VintageData`，可在无商业数据时构造版本面板做流程自测 |
| `panel` | 标准化与横截面派生指标 | `make_zn_scores` 默认 `sequential=True`、`min_obs=261`、**`iis=True`**（严格无前视须显式设 `iis=False`）；另有相对价值与线性合成工具 |
| `signal` | 信号与收益关系、目标仓位 | 以信号—收益关系诊断替代直接拟合收益 |
| `pnl` | 回测、损益归因与成本 | 默认假设需与实际执行成本对账 |
| `learning` | 学习/映射类工具 | 特征筛选在此发生，仍需沿用 PIT 面板 |
| `securities` | 证券指数/验证辅助（仅 develop 分支新增） | 含 `analyse`/`index`/`misc`/`validate` 模块，master 分支尚未包含 |
| `visuals` | 可视化 | 便于人工检查版本切换处的断裂 |

值得强调 `management` 里的版本模拟能力：`VintageData` 与 `make_qdf` 让团队在没有商业订阅的情况下，也能用合成版本面板验证"截断是否真的生效"。工程上这是必须做的自测——因为在真实数据上，PIT 失效的表现不是报错，而是曲线变好看。

---

## 4. 开源与商业的接入边界

必须把两件事分开：**方法开源，底层全量面板不开源**。仓库以 BSD-3-Clause 发布，代码可以自由使用与修改；Macrosynergy 公开免费开放了 **5 个宏观 Power Factors**（覆盖 31–32 个货币区、回溯至 2000 年，可通过 Bloomberg `JPEX#JPMAQS<GO>` 或 DataQuery 获取），但底层的数百个细粒度 JPMaQS 指标与资产收益序列仍需通过 J.P. Morgan DataQuery 商业订阅接入。因此"用开源库免费复现全套 JPMaQS"是不成立的——你能免费复现的是流程与 5 个聚合因子，细分原始 vintage 数据要自己攒或订阅。

自建 vintage 存储的可行路径：

1. 以官方发布日历与统计机构的历史发布档案为准，逐次抓取并落库，保留 `t_pub` 到小时粒度；
2. 对每次修订追加新行而非原地更新（与[证券主数据与历史标识](security-master-and-historical-identifiers.md)的不可变版本原则一致）；
3. 建一张"发布事件表"，记录计划发布日与实际发布日，二者不一致时以实际为准；
4. 用合成数据注入已知修订，验证截断逻辑（例如人为把某期 GDP 改成"三个月后才公布的更高值"，检查信号在公布前是否完全不变）。

第 4 条是最容易被跳过、也最能救命的一步。

---

## 5. 四大失效边界：PIT 解决前视，不解决信息量

### 5.1 低频小样本：自由度不在日频观测里

JPMaQS 自 2000 年起提供日频状态序列，看起来有二十六年、约数千个交易日观测，但宏观信号的独立信息量由**周期数**决定：2000 年至今大约只有两到三个完整的全球利率与衰退周期。日频重采样不增加独立信息，只增加自相关。把几十个跨国宏观状态变量喂进高维模型，等于用个位数的体制样本去拟合一间屋子的参数——PIT 让这件事变得诚实，但没有让它变得可行。任何宏观 ML 模型都必须报出"有效体制样本数"，而不是"观测数"。

### 5.2 季节调整与口径重估的隐性泄露

需要精确区分两种情形。若你保存的是**真实版本**（每次发布当时的数值），季节调整重估不会带来前视——2015 年发布的那一版本来就只含当时的信息。危险出现在另一种情形：数据源只提供"最新重估后的完整历史 + 当期值"，此时你无法重建 vintage，用这条序列回测就同时继承了全部修订、基准年重算与季节因子重估的信息。判断标准很简单：**这条历史序列在你下载之前有没有被覆盖过？** 若答案是"不知道"，那就当作已被覆盖。

### 5.3 跨国统计口径不可比

同一 $Z$ 值在不同国家不代表同一件事：GDP 口径（支出法/生产法）、财政年度起止、通胀篮子权重、就业调查的抽样与季节性、发布延迟分布都不同。横截面面板必须先对齐频率、发布日历与口径，再做标准化；否则"跨国宏观动量"里混进的很大一部分是"哪个国家的统计机构发布更快"。这类偏差在横截面上与制度质量相关，因此看起来像可解释的 Alpha。

### 5.4 发布日历与交易日不对齐

计划发布日不等于实际发布日。把"计划日"写进回测，等于提前一两天知道数据；把"实际日"记成日期而不记时刻，则可能在数据于收盘后发布的那天，让当日收盘决策用上了盘后才有的数值。此外月末/季末与交易日错位、各国节假日、以及数据落库时区（本地时间与 UTC 混淆）都会造成 1 天的系统性偏差——恰好是宏观策略最敏感的量级。防线是：`t_pub` 存到小时、统一 UTC、并把"发布后第一个可交易时点"显式定义为下一个开盘或下一根 K 线。

---

## 失效边界与反面证据

1. **PIT 不等于无偏**。它消除的是修订前视，不消除样本选择、生存偏差与发布延迟带来的信息不对称。
2. **顺序标准化不能事后修补**。用全样本 $\mu$、$\sigma$ 计算的 $Z$ 在截面排序上可能与顺序版本高度相似，但阈值触发型规则的交易次数会显著不同；相似不等于等价。
3. **`min_obs` 与回测长度是硬权衡**。把最小观测数压到几十个点来换取更长样本，等于让标准化参数在信息不足时被少数几期主导，回测会重新变得好看而不可信。
4. **修订本身是信号，但需要完整版本**。修订方向（初值偏低、后续上修）包含真实信息，可构造"修订动量"类特征；前提是版本完整，用最新序列倒推修订只会得到零方差或虚假信号。
5. **宏观因子的日频相关性是伪精度**。日频重采样制造出成千上万个"观测"，掩盖了真正独立的周期样本只有个位数；任何以日频 $t$ 统计量论证宏观显著性的结论都需要按周期数折减。
6. **合成版本面板只能验证流程**。`VintageData` 一类工具能证明截断逻辑正确，不能替代真实数据的口径与延迟特性；用它调出来的参数不可直接迁移。
7. **5 个免费 Power Factors 不等于全套底层 JPMaQS**。公开免费的 5 个 Power Factors 足以做方法演示与基础宏观配置，但底层的数百个细粒度国家宏观指标仍受商业订阅门控。

---

## 关联卡片

- [Point-in-Time 与公司行动调整](../03-backtesting-validation/point-in-time-and-corporate-actions.md)
- [双时态 Feature Store 与定时调度 DAG](pit-feature-store-asof-join-and-scheduling-dag.md)
- [系统化全球宏观与宏观动量](../02-strategies/multi-asset/systematic-global-macro-and-macro-momentum.md)
- [跨资产 Carry 与全球 Carry 因子](../02-strategies/multi-asset/cross-asset-carry-and-global-carry-factor.md)
- [量化数据源、交易所 API 与数据卫生核查清单](data-sources-and-brokers.md)
- [体制识别与结构断点](../03-backtesting-validation/regime-detection-and-structural-breaks.md)
- [证券主数据与历史标识映射](security-master-and-historical-identifiers.md)
- [行情接入、LOB 同步与交易日历](market-data-ingestion-lob-sync-and-trading-calendars.md)
- [分层机器学习全球宏观：国家/国家组/全球三层收缩](hierarchical-ml-global-macro.md)
